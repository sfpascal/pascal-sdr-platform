"""Generate the Pascal SDR hierarchical schematic frame.

Root (00 overview) -> module sheets (M1..M6) -> page sheets (01..14, 05b).
Inter-module signals are bus groups defined by bus aliases (net = BUS.MEMBER).

  py gen_frame.py --out <project dir> [--force] [--selftest]
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kisch import Sheet, uid  # noqa: E402
from frame_data import BUSES, MODULES, PAGES, ROOT_UUID, USES  # noqa: E402
from pagekit import MARK  # noqa: E402
from pages import DRAWN  # noqa: E402

G = 1.27


def g(n):
    return round(n * G, 4)


def pin_name(bus):
    members, _ = BUSES[bus]
    return bus if members is None else f"{bus}{{{bus}}}"


def page_module(page):
    for m in MODULES:
        if page in m[5]:
            return m[0]
    raise KeyError(page)


def bus_modules(bus):
    return sorted({page_module(p) for p in BUSES[bus][1]})


def page_buses(page):
    return [b for b, (_, pages) in BUSES.items() if page in pages]


def module_buses(mod):
    out = []
    for b in BUSES:
        mods = bus_modules(b)
        if mod in mods and len(mods) > 1:
            out.append(b)
    return out


def module_shape(bus, mod):
    shapes = {s for p, s in BUSES[bus][1].items() if page_module(p) == mod}
    if shapes == {"output"}:
        return "output"
    if shapes == {"input"}:
        return "input"
    if BUSES[bus][0] is None and "output" in shapes:
        return "output"
    return "bidirectional"


def add_aliases(sheet, buses):
    for b in buses:
        if BUSES[b][0] is not None:
            sheet.alias(b, BUSES[b][0])


def connect_stub(sheet, bus, x, y, side, kind):
    """Draw a stub from a sheet pin at (x, y) and terminate it with a label of type kind."""
    is_bus = BUSES[bus][0] is not None
    dx = g(6) if side == "R" else -g(6)
    (sheet.bus if is_bus else sheet.wire)([(x, y), (x + dx, y)])
    ang = 0 if side == "R" else 180
    name = pin_name(bus)
    if kind == "hier":
        shape = "bidirectional"
        sheet.hlabel(name, x + dx, y, shape=shape, angle=ang)
    else:
        sheet.label(name, x + dx, y, angle=ang)


def wrap(words, width=90):
    lines, cur = [], ""
    for w in words:
        if len(cur) + len(w) + 1 > width:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    return lines


def _sheet_max_y(sheet):
    """Largest Y among placed items (so hierarchical stubs sit below drawn content)."""
    ymax = 0.0
    for item in sheet.items:
        for m in re.finditer(r"\((?:at|xy|start|end) [-\d.]+ ([-\d.]+)", item):
            ymax = max(ymax, float(m.group(1)))
    return ymax


# ---------------------------------------------------------------- pages
def build_page(key, inst_path, selftest):
    name, file, title, notes = PAGES[key]
    drawn = key in DRAWN
    comments = [f"Page {key}", "Interface contract: docs/specs/schematic-hierarchy-2026-10-09.md"] + ([MARK] if drawn else [])
    s = Sheet(f"page-{key}", title, paper="A3", comments=comments)
    buses = page_buses(key)
    add_aliases(s, buses)
    s.text(title, g(16), g(13), size=3.0, bold=True)
    if drawn:
        DRAWN[key](s, inst_path)
        # Keep interface / selftest clear of circuit (dense pages exceed the old g(198) band).
        y = max(g(198), g(int(round(_sheet_max_y(s) / G)) + 10))
        lx = g(36)
    else:
        s.text("本页待画：", g(16), g(21), size=1.8, bold=True)
        y = g(24)
        for n in notes:
            s.text("· " + n, g(16), y, size=1.5)
            y += g(2)
        y = g(max(int(round(y / G)) + 4, 44))
        lx = g(80)
    if buses:
        s.text("层次接口（网络名 = 总线.成员；在本页导线上贴“总线.成员”标签即接入）：", g(16), y - g(3), size=1.5, bold=True)
    row = 0
    for b in buses:
        members, shapes = BUSES[b]
        shape = shapes[key]
        ly = y + row
        if members is None:
            s.hlabel(b, lx, ly, shape=shape, angle=180)
            s.wire([(lx, ly), (lx + g(6), ly)])
            s.label(b, lx + g(6), ly)
            used = [b]
        else:
            s.hlabel(pin_name(b), lx, ly, shape=shape, angle=180)
            s.bus([(lx, ly), (lx + g(6), ly)])
            used = USES.get((b, key), members)
        # a single-wire net is already named by its label; listing it again stacks the same text
        lines = wrap([f"{b}.{m}" for m in used]) if members else []
        for i, ln in enumerate(lines):
            s.text(ln, lx + g(8), ly + i * g(1.6) + g(0.5), size=1.1)
        row += g(max(4, int(round(1.6 * len(lines) + 2.5))))
        if selftest:
            selftest_resistors(s, b, used if members else [None], lx + g(80), ly, inst_path, key)
    return s


_rcount = {}


def selftest_resistors(s, bus, members, x, y, inst_path, page):
    """Hierarchy probe tokens. Pin 1 ties the net; pin 2 is intentionally open (NC).

    Not BOM/board parts. ERC must not treat pin 2 as a real defect — place no_connect.
    """
    r_half = 3.81  # Device:R pin offset from symbol origin
    for i, m in enumerate(members):
        n = _rcount.get(page, 0) + 1
        _rcount[page] = n
        ref = f"RT{page}_{n}"
        px = x + i * g(4)
        sy = y + g(3)
        # power=True → in_bom/on_board no (probe only; sync must not place on PCB)
        s.symbol(
            "Device:R",
            px,
            sy,
            ref,
            "test",
            inst_path,
            pin_numbers=("1", "2"),
            fields={"TEST_NET": f"{bus}.{m}" if m else bus},
            power=True,
        )
        # Pin 1 at (px, sy - r_half) == (px, y); label attaches the hierarchy net.
        s.label(f"{bus}.{m}" if m else bus, px, y, angle=90)
        # Pin 2 deliberately unused — NC clears pin_not_connected ERC noise.
        s.no_connect(px, sy + r_half)


# ---------------------------------------------------------------- modules
def build_module(mod, root_inst, sheet_uuid, out, selftest, force):
    key, name, file, pno, title, pages, desc = mod
    s = Sheet(f"mod-{key}", title, paper="A3", comments=[f"Module {pno}"])
    mbuses = module_buses(key)
    all_b = sorted({b for p in pages for b in page_buses(p)})
    add_aliases(s, all_b)
    s.text(title, g(16), g(16), size=3.5, bold=True)
    s.text(desc, g(16), g(20), size=1.8)
    s.text("子页：" + "、".join(PAGES[p][2] for p in pages), g(16), g(23), size=1.5)
    my_inst = f"{root_inst}/{sheet_uuid}"
    x, y = g(30), g(36)
    w = g(40)
    for p in pages:
        pb = page_buses(p)
        h = max(g(16), g(4) * (len(pb) + 1))
        if y + h > g(220):
            x += g(120)
            y = g(36)
        pins = [(pin_name(b), BUSES[b][1][p], "R", g(4) * (i + 1)) for i, b in enumerate(pb)]
        pu = uid("page-sheet", p)
        pname, pfile, ptitle, _ = PAGES[p]
        s.sheet(x, y, w, h, pname, pfile, pins, my_inst, p, sheet_uuid=pu)
        s.text(ptitle, x, y + h + g(2.5), size=1.5)
        for i, b in enumerate(pb):
            connect_stub(s, b, x + w, y + g(4) * (i + 1), "R", "hier" if b in mbuses else "local")
        page_sheet = build_page(p, f"{my_inst}/{pu}", selftest)
        write_page(page_sheet, os.path.join(out, pfile), force)
        y += h + g(10)
    return s, mbuses


def write_page(sheet, path, force):
    if os.path.exists(path) and not force:
        t = open(path, encoding="utf-8").read()
        if re.search(r'^\t\(symbol\b', t, re.M) and MARK not in t:
            raise SystemExit(f"refusing to overwrite hand-drawn page {path} (use --force)")
    sheet.write(path)


# ---------------------------------------------------------------- root
ROOT_POS = {  # module key -> (x, y, pin side)
    "PWR": (g(40), g(50), "R"),
    "CLK": (g(40), g(120), "R"),
    "SOC": (g(190), g(50), "LR"),
    "RF": (g(350), g(50), "L"),
    "PER": (g(350), g(105), "L"),
    "MECH": (g(40), g(190), "R"),
}


def build_root(out, selftest, force):
    root = Sheet("root", "Pascal SDR 主板 — 00 总图", paper="A2", file_uuid=ROOT_UUID,
                 comments=["XAZU4EV-1SFVC784Q + ADRV9009BBCZ + AD9528 / AD9545",
                           "Hierarchy & interface contract: docs/specs/schematic-hierarchy-2026-10-09.md"])
    root.root_page = "00"
    add_aliases(root, [b for b in BUSES if len(bus_modules(b)) > 1])
    root.text("Pascal SDR 手持主板 — 00 总图（模块框图）", g(16), g(16), size=4.0, bold=True)
    root.text("总图 → 模块（M1–M6）→ 子页（01–14、05b）。模块之间只走总线接口；电源轨用全局电源符号，不经总图引脚。",
              g(16), g(21), size=1.8)
    root.text("网络命名：总线.成员（如 JESD.TX0_P、I2C0.SCL）；同名总线标签在本页按名称相连。", g(16), g(24), size=1.8)
    sheets = [[ROOT_UUID, "Root"]]
    for mod in MODULES:
        key, name, file, pno, title, pages, desc = mod
        su = uid("module-sheet", key)
        x, y, side = ROOT_POS[key]
        mb = module_buses(key)
        if side == "LR":
            left = [b for b in mb if set(bus_modules(b)) & {"PWR", "CLK"} and not set(bus_modules(b)) & {"RF", "PER"}
                    or b in ("ADRV_SPI", "GNSS_PPS", "M2")]
            right = [b for b in mb if b not in left]
        elif side == "L":
            left, right = mb, []
        else:
            left, right = [], mb
        h = max(g(16), g(4) * (max(len(left), len(right)) + 1))
        w = g(44)
        pins = [(pin_name(b), module_shape(b, key), "L", g(4) * (i + 1)) for i, b in enumerate(left)]
        pins += [(pin_name(b), module_shape(b, key), "R", g(4) * (i + 1)) for i, b in enumerate(right)]
        root.sheet(x, y, w, h, name, file, pins, f"/{ROOT_UUID}", pno, sheet_uuid=su)
        root.text(title, x, y + h + g(2.5), size=1.8, bold=True)
        root.text(desc, x, y + h + g(4.5), size=1.27)
        for i, b in enumerate(left):
            connect_stub(root, b, x, y + g(4) * (i + 1), "L", "local")
        for i, b in enumerate(right):
            connect_stub(root, b, x + w, y + g(4) * (i + 1), "R", "local")
        msheet, _ = build_module(mod, f"/{ROOT_UUID}", su, out, selftest, force)
        msheet.write(os.path.join(out, file))
        sheets.append([su, name])
        for p in pages:
            sheets.append([uid("page-sheet", p), PAGES[p][0]])
    # interface table
    ty = g(230)
    root.text("模块间接口总表", g(16), ty, size=2.5, bold=True)
    col = [g(16), g(150), g(290)]
    i = 0
    for b, (members, pages) in BUSES.items():
        mods = bus_modules(b)
        if len(mods) < 2:
            continue
        mtxt = " / ".join(m for m in mods)
        n = "单线" if members is None else f"{len(members)} 线"
        root.text(f"{b}（{n}）：{mtxt}；页 {'、'.join(sorted(pages))}", col[i % 3], ty + g(4) + g(2.2) * (i // 3), size=1.27)
        i += 1
    ty2 = ty + g(4) + g(2.2) * ((i + 2) // 3) + g(4)
    root.text("电源轨（全局电源符号）", g(16), ty2, size=2.5, bold=True)
    rails = [
        "M1 入口：VIN、SYS、3.3V_ALWAYS、1V8_AON",
        "M1 数字：5V_DIG、5V_BIAS、1.1V、1.8V_DIG、3.3V_DIG、VCCO_HD_3V3、PG_PU、VCCINT、VCCINT_VCU、MGTAVCC、MGTAVTT、PS_MGTRAVCC、VCC_PSINTFP、VCC_PSINTLP、VCCINT_IO、VCC_PSPLL",
        "M1 射频 / 时钟：1P3_RF → VDDD1P3_DIG、1V65_PRE → VDDA1P3_ANLG（+ 12 个 9009 模拟 1.3 V 子域）、2V5_PRE、3V6_PRE、3V3_SSD、1.8V_TX、1.8V_BB、VDD_INTERFACE、1.8V_AD9545、3P3V_CLK1、3P3V_VCXO、3P3V_OCXO",
        "单模块内部：SYS_PG、ILM（M1 内 01 → 02 / 03）",
    ]
    for k, r in enumerate(rails):
        root.text(r, g(16), ty2 + g(3.5) + k * g(2.2), size=1.27)
    root.write(os.path.join(out, "pascal-sdr-min.kicad_sch"))
    return sheets


def update_project(out, sheets):
    pro = os.path.join(out, "pascal-sdr-min.kicad_pro")
    d = json.load(open(pro, encoding="utf-8"))
    d["sheets"] = sheets
    d.setdefault("schematic", {})["bus_aliases"] = {b: list(m) for b, (m, _) in sorted(BUSES.items()) if m is not None}
    json.dump(d, open(pro, "w", encoding="utf-8", newline="\n"), indent=2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    sheets = build_root(a.out, a.selftest, a.force)
    if os.path.exists(os.path.join(a.out, "pascal-sdr-min.kicad_pro")):
        update_project(a.out, sheets)
    print("sheets:", len(sheets))


if __name__ == "__main__":
    main()
