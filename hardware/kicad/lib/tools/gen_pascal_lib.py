"""Generate the Pascal SDR project library (pascal.kicad_sym + pascal.pretty).

Every pin list and land pattern comes from a datasheet file in docs/datasheet;
the source page is written into each symbol / footprint description.

Inputs
  ../src/pins/*.csv          number,name,type,side[,unit]   ("-" row = gap)
  ../src/land/TI_*.json      TI land / stencil vectors (extract_ti_land.py)
  docs/datasheet/MPSOC/xczu4evsfvc784pkg.txt   AMD package file (XAZU4EV)

Conventions
  * 2.54 mm grid, 2.54 mm pins, inputs/power left, outputs right.
  * Repeated pin names in one unit are stacked: the first keeps its electrical
    type, the rest are hidden passive pins on the same spot (hidden power_in
    pins would otherwise create implicit global nets).  no_connect pins are
    never stacked.
  * Footprints use the manufacturer's dimensions only; nothing is borrowed
    from a "similar" package.

    py -3 gen_pascal_lib.py
"""
import csv
import math
import os
import re
import uuid
import json

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, ".."))
SRC = os.path.join(LIB, "src")
REPO = os.path.abspath(os.path.join(LIB, "..", "..", ".."))
SYM_OUT = os.path.join(LIB, "pascal.kicad_sym")
FP_OUT = os.path.join(LIB, "pascal.pretty")
DS = "${KIPRJMOD}/../../../docs/datasheet/"
MODEL_DIR = "${KIPRJMOD}/../lib/pascal.3dshapes/"
STOCK3D = "${KICAD10_3DMODEL_DIR}/"
KICAD_FP = os.environ.get("KICAD10_FOOTPRINT_DIR", r"D:\Program Files\KiCad\10.0\share\kicad\footprints")
KICAD_3D = os.environ.get("KICAD10_3DMODEL_DIR", r"D:\Program Files\KiCad\10.0\share\kicad\3dmodels")
MODEL_LOCAL = os.path.join(LIB, "pascal.3dshapes")
NS = uuid.UUID("6f1c2d3e-8a4b-4c5d-9e6f-7a8b9c0d1e2f")

GRID = 2.54
FONT = 1.27
CHAR_W = 1.05


def fmt(v):
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def q(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def model_path(path, fp_name):
    """Full model path; a KiCad stock model absent from the install falls back to the
    box named after the footprint in pascal.3dshapes (gen_box_step.py); so does no model at all."""
    own = fp_name + ".step"
    if path is None:
        return MODEL_DIR + own if os.path.isfile(os.path.join(MODEL_LOCAL, own)) else None
    if not path.startswith("${"):
        return MODEL_DIR + path
    if path.startswith(STOCK3D) and not os.path.isfile(os.path.join(KICAD_3D, path[len(STOCK3D):])):
        for name in (own, path.rsplit("/", 1)[-1]):
            if os.path.isfile(os.path.join(MODEL_LOCAL, name)):
                return MODEL_DIR + name
        print(f"  ! {fp_name}: 3D model missing {path}")
    return path


# --------------------------------------------------------------------------- symbols

class Pin:
    def __init__(self, number, name, etype):
        self.number, self.name, self.type = number, name, etype


def read_csv(fname):
    units = {}
    with open(os.path.join(SRC, "pins", fname), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            u = int(r.get("unit") or 1)
            side = r["side"].strip()
            d = units.setdefault(u, {"L": [], "R": []})
            if r["number"].strip() == "-":
                d[side].append(None)
            else:
                d[side].append(Pin(r["number"].strip(), r["name"].strip(), r["type"].strip()))
    return [units[k] for k in sorted(units)]


def text_w(name):
    return len(re.sub(r"[~{}]", "", name)) * CHAR_W


def tidy(seq):
    out = []
    for p in seq:
        if p is None and (not out or out[-1] is None):
            continue
        out.append(p)
    while out and out[-1] is None:
        out.pop()
    return out


def layout_unit(unit, plen=GRID):
    """Return (pins as (Pin, x, y, rot, hidden), body rect)."""
    seen = {}
    rows = {"L": [], "R": []}
    for side in ("L", "R"):
        for p in tidy(unit[side]):
            if p is None:
                rows[side].append(None)
            elif p.type != "no_connect" and p.name in seen:
                seen[p.name][1].append(p)
            else:
                seen[p.name] = (p, [])
                rows[side].append(p)
    wl = max([text_w(p.name) for p in rows["L"] if p] or [0])
    wr = max([text_w(p.name) for p in rows["R"] if p] or [0])
    w = max(10.16, math.ceil((wl + wr + 2 * 1.016 + GRID) / (2 * GRID)) * 2 * GRID)
    n = max(len(rows["L"]), len(rows["R"]), 1)
    ytop = math.ceil((n - 1) / 2) * GRID
    out = []
    for side, x, rot in (("L", -w / 2 - plen, 0), ("R", w / 2 + plen, 180)):
        for i, p in enumerate(rows[side]):
            if p is None:
                continue
            y = ytop - i * GRID
            out.append((p, x, y, rot, False))
            dups = seen[p.name][1] if p.type != "no_connect" else []
            for d in dups:
                out.append((Pin(d.number, d.name, "passive"), x, y, rot, True))
    body = (-w / 2, ytop + GRID, w / 2, ytop - (n - 1) * GRID - GRID)
    return out, body


def sym_text(sym):
    name = sym["name"]
    plen = sym.get("pin_len", GRID)
    units = [layout_unit(u, plen) for u in sym["units"]]
    b0 = (min(u[1][0] for u in units), max(u[1][1] for u in units), 0, min(u[1][3] for u in units))
    if len(units) > 1 and sym.get("unit_titles"):
        b0 = (b0[0], b0[1] + 2.54, 0, b0[3])
    L = []
    L.append(f'\t(symbol {q(name)}')
    L.append('\t\t(pin_names (offset 1.016))')
    L.append('\t\t(exclude_from_sim no) (in_bom yes) (on_board yes) (in_pos_files yes) (duplicate_pin_numbers_are_jumpers no)')

    def prop(k, v, x=0.0, y=0.0, hide=True, justify=None):
        j = f" (justify {justify})" if justify else ""
        h = " (hide yes)" if hide else ""
        L.append(f'\t\t(property {q(k)} {q(v)} (at {fmt(x)} {fmt(y)} 0){h} (effects (font (size {FONT} {FONT})){j}))')

    prop("Reference", sym.get("ref", "U"), b0[0], b0[1] + 1.27, hide=False, justify="left bottom")
    prop("Value", sym.get("value", name), b0[0], b0[3] - 1.27, hide=False, justify="left top")
    prop("Footprint", sym.get("footprint", ""))
    prop("Datasheet", sym.get("datasheet", ""))
    prop("Description", sym.get("descr", ""))
    if len(units) > 1:
        prop("ki_locked", "")
    if sym.get("keywords"):
        prop("ki_keywords", sym["keywords"])
    if sym.get("fp_filters"):
        prop("ki_fp_filters", sym["fp_filters"])
    for ui, (pins, body) in enumerate(units, start=1):
        L.append(f'\t\t(symbol {q(f"{name}_{ui}_1")}')
        L.append(f'\t\t\t(rectangle (start {fmt(body[0])} {fmt(body[1])}) (end {fmt(body[2])} {fmt(body[3])})'
                 ' (stroke (width 0.254) (type default)) (fill (type background)))')
        if len(units) > 1 and sym.get("unit_titles"):
            L.append(f'\t\t\t(text {q(sym["unit_titles"][ui - 1])} (at 0 {fmt(body[1] + 1.27)} 0)'
                     f' (effects (font (size {FONT} {FONT})) (justify bottom)))')
        for p, x, y, rot, hidden in pins:
            h = " (hide yes)" if hidden else ""
            L.append(f'\t\t\t(pin {p.type} line (at {fmt(x)} {fmt(y)} {rot}) (length {fmt(plen)}){h}'
                     f' (name {q(p.name)} (effects (font (size {FONT} {FONT}))))'
                     f' (number {q(p.number)} (effects (font (size {FONT} {FONT})))))')
        L.append('\t\t)')
    L.append('\t\t(embedded_fonts no)')
    L.append('\t)')
    return "\n".join(L)


def pin_count(sym):
    return sum(1 for u in sym["units"] for s in ("L", "R") for p in u[s] if p)


# ---- XAZU4EV from the AMD package file

def zu_rows():
    rows, started = [], False
    with open(os.path.join(REPO, "docs", "datasheet", "MPSOC", "xczu4evsfvc784pkg.txt"), encoding="utf-8", errors="replace") as f:
        for line in f:
            if line.startswith("Pin "):
                started = True
                continue
            if started and line.strip() and not line.startswith("Total"):
                fld = line.split()
                rows.append({"pin": fld[0], "name": fld[1], "bank": fld[3], "io": fld[4]})
    assert len(rows) == 784, len(rows)
    return rows


ZU_CFG = {
    "PS_DONE": "output", "PS_ERROR_OUT": "output", "PS_ERROR_STATUS": "output", "PS_INIT_B": "bidirectional",
    "PS_JTAG_TCK": "input", "PS_JTAG_TDI": "input", "PS_JTAG_TMS": "input", "PS_JTAG_TDO": "tri_state",
    "PS_PADI": "passive", "PS_PADO": "passive", "PS_POR_B": "input", "PS_PROG_B": "input",
    "PS_REF_CLK": "input", "PS_SRST_B": "input", "PUDC_B": "input", "POR_OVERRIDE": "input",
    "PS_DDR_ZQ": "passive", "PS_DDR_ALERT_N": "input",
}


def zu_type(n):
    if n in ZU_CFG:
        return ZU_CFG[n]
    if n.startswith("PS_MODE"):
        return "input"
    if n in ("MGTRREF_R", "MGTAVTTRCAL_R", "PS_MGTRREF_505", "DXP", "DXN", "VREFP", "VREFN", "VP", "VN") or n.startswith("VREF_"):
        return "passive"
    if n.startswith("GND") or n.startswith("VCC") or n in ("MGTAVCC_R", "MGTAVTT_R", "MGTVCCAUX_R", "PS_MGTRAVCC", "PS_MGTRAVTT"):
        return "power_in"
    if re.match(r"(MGTHRX|MGTREFCLK|PS_MGTRRX|PS_MGTREFCLK)", n):
        return "input"
    if re.match(r"(MGTHTX|PS_MGTRTX)", n):
        return "output"
    if n.startswith("PS_DDR_"):
        if re.match(r"PS_DDR_(DQ|DQS|DM)", n):
            return "bidirectional"
        return "output"
    if n.startswith("IO_") or n.startswith("PS_MIO"):
        return "bidirectional"
    raise ValueError(n)


def nkey(s):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", s)]


def balance(groups, left_fixed=None):
    """Split ordered groups into L/R columns with the most even row count."""
    sizes = [len({p.name for p in g}) for g in groups]
    best, bk = None, 1
    for k in range(1, len(groups)):
        a = sum(sizes[:k]) + k - 1
        b = sum(sizes[k:]) + len(groups) - k - 1
        if best is None or max(a, b) < best:
            best, bk = max(a, b), k
    return join(groups[:bk]), join(groups[bk:])


def join(groups):
    out = []
    for g in groups:
        if out:
            out.append(None)
        out.extend(g)
    return out


def zu_symbol():
    rows = zu_rows()
    P = {}
    for r in rows:
        P.setdefault(r["bank"], []).append(Pin(r["pin"], r["name"], zu_type(r["name"])))
    used = set()

    def take(pred, src=None):
        lst = [p for p in (src if src is not None else [p for v in P.values() for p in v]) if pred(p) and p.number not in used]
        for p in lst:
            used.add(p.number)
        return sorted(lst, key=lambda p: nkey(p.name))

    units, titles = [], []

    def hp(bank):
        b = P[bank]
        pw = take(lambda p: p.name.startswith(("VCCO", "VREF")), b)
        io = take(lambda p: True, b)
        bytes_ = []
        for t in range(4):
            g = [p for p in io if re.search(rf"_T{t}[LU]?_", p.name) or re.search(rf"IO_T{t}U_", p.name)]
            g.sort(key=lambda p: int(re.search(r"_N(\d+)", p.name).group(1)))
            bytes_.append(g)
        assert sum(map(len, bytes_)) == len(io), bank
        l, r = balance([pw] + bytes_)
        units.append({"L": l, "R": r})
        titles.append(f"HP bank {bank}")

    for b in ("64", "65", "66"):
        hp(b)

    def hd_side(bank):
        b = P[bank]
        pw = take(lambda p: p.name.startswith("VCCO"), b)
        io = take(lambda p: True, b)
        io.sort(key=lambda p: (int(re.match(r"IO_L(\d+)", p.name).group(1)), "N" in p.name.split("_")[1]))
        return join([pw, io[:12], io[12:]])

    for a, c in (("43", "44"), ("45", "46")):
        units.append({"L": hd_side(a), "R": hd_side(c)})
        titles.append(f"HD banks {a} / {c}")

    mio_pw = take(lambda p: p.name.startswith("VCCO_PSIO") and p.name[-3:] in ("500", "501", "502"))
    mio = take(lambda p: p.name.startswith("PS_MIO"))
    mio.sort(key=lambda p: int(p.name[6:]))
    for k, bank in enumerate(("500", "501", "502")):
        seg = mio[26 * k:26 * k + 26]
        units.append({"L": join([[p for p in mio_pw if p.name.endswith(bank)], seg[:13]]), "R": seg[13:]})
        titles.append(f"PS MIO bank {bank} (MIO{26 * k}-{26 * k + 25})")

    names = lambda *ns: take(lambda p: p.name in ns)
    cfg_groups = [
        take(lambda p: p.name == "VCCO_PSIO3_503"),
        names("PS_REF_CLK", "PS_PADI", "PS_PADO"),
        names("PS_POR_B", "PS_SRST_B", "PS_PROG_B", "PS_INIT_B", "PS_DONE", "PS_ERROR_OUT", "PS_ERROR_STATUS"),
        take(lambda p: p.name.startswith("PS_MODE")),
        take(lambda p: p.name.startswith("PS_JTAG")),
        names("PUDC_B", "POR_OVERRIDE"),
        names("VCC_PSBATT", "VCC_PSADC", "GND_PSADC"),
        names("VCCADC", "GNDADC", "VREFP", "VREFN", "VP", "VN", "DXP", "DXN"),
    ]
    l, r = balance(cfg_groups)
    units.append({"L": l, "R": r})
    titles.append("PS config 503 / bank 0 / SYSMON")

    ddr_pw = take(lambda p: p.name.startswith("VCCO_PSDDR"))
    ddr = take(lambda p: p.name.startswith("PS_DDR_"))
    lanes = []
    for k in range(9):
        lane = [p for p in ddr if p.name in [f"PS_DDR_DQ{8 * k + i}" for i in range(8)] + [f"PS_DDR_DM{k}", f"PS_DDR_DQS_P{k}", f"PS_DDR_DQS_N{k}"]]
        lane.sort(key=lambda p: nkey(p.name))
        lanes.append(lane)
    lane_set = {p.number for g in lanes for p in g}
    ctrl = [p for p in ddr if p.number not in lane_set]
    assert sum(map(len, lanes)) == 99 and len(ctrl) == 37
    units.append({"L": join([ddr_pw] + lanes[:2]), "R": join(lanes[2:4])})
    titles.append("PS DDR 504 byte lanes 0-3 (DQ0-31)")
    units.append({"L": join(lanes[4:6]), "R": join(lanes[6:])})
    titles.append("PS DDR 504 byte lanes 4-8 (DQ32-71, unused in x32)")
    addr = [p for p in ctrl if re.match(r"PS_DDR_(A|BA|BG)\d", p.name)]
    rest = [p for p in ctrl if p not in addr]
    units.append({"L": addr, "R": rest})
    titles.append("PS DDR 504 command / address")

    gth_pw = take(lambda p: p.name in ("MGTAVCC_R", "MGTAVTT_R", "MGTVCCAUX_R"))
    gth = take(lambda p: p.name.endswith("_224"))
    gth_cal = take(lambda p: p.name in ("MGTRREF_R", "MGTAVTTRCAL_R"))
    rx = [p for p in gth if "RX" in p.name]
    tx = [p for p in gth if "TX" in p.name]
    rc = [p for p in gth if "REFCLK" in p.name]
    units.append({"L": join([gth_pw, rx, rc]), "R": join([tx, gth_cal])})
    titles.append("GTH quad 224")

    gtr_pw = take(lambda p: p.name in ("PS_MGTRAVCC", "PS_MGTRAVTT"))
    gtr = take(lambda p: p.name.endswith("_505") and p.name != "PS_MGTRREF_505")
    gtr_cal = take(lambda p: p.name == "PS_MGTRREF_505")
    rx = [p for p in gtr if "RX" in p.name]
    tx = [p for p in gtr if "TX" in p.name]
    rc = [p for p in gtr if "REFCLK" in p.name]
    units.append({"L": join([gtr_pw, rx, rc]), "R": join([tx, gtr_cal])})
    titles.append("PS-GTR bank 505")

    core = take(lambda p: p.name.startswith("VCC"))
    gnd = take(lambda p: p.name == "GND")
    order = ["VCCINT", "VCCINT_IO", "VCCBRAM", "VCCINT_VCU", "VCCAUX", "VCCAUX_IO",
             "VCC_PSINTFP", "VCC_PSINTFP_DDR", "VCC_PSINTLP", "VCC_PSAUX", "VCC_PSPLL", "VCC_PSDDR_PLL"]
    core.sort(key=lambda p: order.index(p.name))
    units.append({"L": core, "R": gnd})
    titles.append("Core power / GND")

    left = [r["pin"] for r in rows if r["pin"] not in used]
    assert not left, left
    return {
        "name": "XAZU4EV-1SFVC784Q", "ref": "U", "units": units, "unit_titles": titles, "pin_len": 2 * GRID,
        "footprint": "pascal:Xilinx_SFVC784_23x23mm_Layout28x28_P0.8mm_Pad0.4mm_NSMD",
        "datasheet": DS + "MPSOC/xczu4evsfvc784pkg.txt",
        "descr": "AMD XA Zynq UltraScale+ ZU4EV, SFVC784 (784 balls). Pins from AMD package file xczu4evsfvc784pkg.txt; 15 units by bank / function",
        "keywords": "Zynq UltraScale+ MPSoC XAZU4EV SFVC784",
        "fp_filters": "*SFVC784*",
    }


# ---- Micron D9WRW (MT53D512M32D2DS, x32 dual channel)

def d9wrw_symbol():
    with open(os.path.join(SRC, "pins", "MT53D512M32D2DS-x32-ballout.csv"), encoding="utf-8") as f:
        balls = [(r["ball"], r["name"]) for r in csv.DictReader(f)]
    assert len(balls) == 200

    def typ(n):
        if n in ("VDD1", "VDD2", "VDDQ", "VSS"):
            return "power_in"
        if n in ("NC", "DNU"):
            return "no_connect"
        if n == "ZQ0":
            return "passive"
        if re.match(r"(DQ|DQS|DMI)", n):
            return "bidirectional"
        return "input"

    pins = [Pin(b, "~{RESET}" if n == "RESET_n" else n, typ(n)) for b, n in balls]
    units = []
    for ch in ("A", "B"):
        sel = [p for p in pins if p.name.endswith("_" + ch)]
        ca = sorted([p for p in sel if not re.match(r"(DQ|DMI)", p.name)], key=lambda p: nkey(p.name))
        b0 = [p for p in sel if re.match(r"(DQ[0-7]_|DMI0|DQS0)", p.name)]
        b1 = [p for p in sel if re.match(r"(DQ([89]|1[0-5])_|DMI1|DQS1)", p.name)]
        b0.sort(key=lambda p: nkey(p.name))
        b1.sort(key=lambda p: nkey(p.name))
        assert (len(ca), len(b0), len(b1)) == (11, 11, 11) and len(sel) == 33, (ch, len(ca), len(b0), len(b1))
        units.append({"L": ca, "R": join([b0, b1])})
    rest = [p for p in pins if not p.name.endswith(("_A", "_B"))]
    pw = [p for p in rest if p.type == "power_in" and p.name != "VSS"]
    pw.sort(key=lambda p: nkey(p.name))
    units.append({
        "L": join([pw, [p for p in rest if p.name in ("ZQ0", "~{RESET}")]]),
        "R": join([[p for p in rest if p.name == "VSS"], [p for p in rest if p.type == "no_connect"]]),
    })
    return {
        "name": "MT53D512M32D2DS-053", "ref": "U", "units": units, "pin_len": 2 * GRID,
        "unit_titles": ["Channel A", "Channel B", "Power / ZQ / RESET"],
        "footprint": "pascal:Micron_WFBGA-200_10x14.5mm_Layout12x22_P0.8x0.65mm_Pad0.35mm",
        "datasheet": DS + "D9WRW/MT53D512M32D2DS-053-automotive-lpddr4.pdf",
        "descr": "Micron LPDDR4 16Gb x32 dual-channel single-rank (FBGA code D9WRW), 200-ball WFBGA. Ballout Figure 6 p22",
        "keywords": "LPDDR4 DRAM Micron D9WRW",
        "fp_filters": "*WFBGA*200*",
    }


SIMPLE = [
    # csv, symbol name (orderable code as written in current-bom-min-system-map.md), footprint, datasheet, description
    ("ADRV9009.csv", "ADRV9009BBCZ", "pascal:ADI_BC-196-13_CSP-BGA-196_12x12mm_Layout14x14_P0.8mm_Pad0.3556mm_NSMD",
     "ADRV9009/ADRV9009.pdf", "ADI ADRV9009 wideband transceiver, 196-ball CSP_BGA BC-196-13. Pin table Table 5 p17-22",
     ["RF / analog", "JESD204B / clocks", "SPI / control / GPIO", "Power / ground"]),
    ("MT25QU01GBBB.csv", "MT25QU01GBBB8E12-0AUT", "pascal:Micron_TBGA-24_6x8mm_Layout5x5_P1.0mm_Pad0.4mm",
     "MT25QU01G/mt25q_qlkt_u_01g_bbb_0.pdf", "Micron 1Gb 1.8V serial NOR flash, TBGA-24 (code 12). Ballout Fig 4 p9", None),
    ("TPS65400-Q1.csv", "TPS65400QRGZRQ1", "pascal:TI_RGZ0048B_VQFN-48-1EP_7x7mm_P0.5mm_EP4.1x4.1mm",
     "TPS65400-Q1/tps65400-q1.pdf", "TI 4-channel buck PMIC with PMBus, VQFN-48 RGZ. Pin functions p4-5; thermal pad = SW3/SW4 PGND",
     ["Control / bias", "Buck 1", "Buck 2", "Buck 3", "Buck 4"]),
    ("AD9545.csv", "AD9545", "Package_DFN_QFN:QFN-48-1EP_7x7mm_P0.5mm_EP5.6x5.6mm",
     "AD9545/ad9545.pdf", "ADI quad-input 10-output digital PLL, LFCSP-48 7x7. Pin table p37-40; EP = GND", None),
    ("AD9528.csv", "AD9528BCPZ", "Package_CSP:LFCSP-72-1EP_10x10mm_P0.5mm_EP5.3x5.3mm",
     "AD9528/AD9528.pdf", "ADI JESD204B clock generator, LFCSP-72 CP-72-6. Pin table p17-19; EP = GND",
     ["PLL / reference / control", "Outputs 0-13 + driver supplies"]),
    ("NCV59748.csv", "NCV59748MWADJTBG", "pascal:onsemi_485C_DFN-10-1EP_3x3mm_P0.5mm_EP1.9x2.64mm",
     "NCV59748/ncv59748-d.pdf", "onsemi 1.5A low-noise LDO with bias input, WDFN-10 3x3. EP to ground plane", None),
    ("NCV59744.csv", "NCV59744MNADJTBG", "pascal:onsemi_485DB_QFN-20-1EP_5x5mm_P0.65mm_EP3.3x3.3mm",
     "NCV59744/ncv59744-d.pdf", "onsemi 3A dual-rail VLDO, QFN20 5x5 case 485DB. Pin table p2; EP 21 = GND; "
     "NC may be tied to GND for heat", None),
    ("ADP1763.csv", "ADP1763ACPZ-1.3-R7", "Package_DFN_QFN:VQFN-16-1EP_3x3mm_P0.5mm_EP1.6x1.6mm",
     "ADP1763/adp1763.pdf", "ADI 3A low-VIN (1.10-1.98 V) low-noise LDO, fixed 1.3 V, LFCSP-16 3x3 CP-16-22. Pins p7; "
     "EP 17 = GND; VADJ open on fixed parts. EP 1.6x1.6 = ADRV9009-ZU11EG SOM BOM land QFN16_3X3_PAD1_6X1_6", None),
    ("ADM7154.csv", "ADM7154ACPZ-1.8-R7", "Package_DFN_QFN:DFN-8-1EP_3x3mm_P0.5mm_EP1.65x2.38mm",
     "ADM7154/adm7154.pdf", "ADI 600mA ultralow-noise high-PSRR RF LDO, fixed 1.8 V, VIN 2.3-5.5 V, LFCSP-8 3x3 CP-8-21. "
     "Pins p6; EP 9 = GND; REF_SENSE tied to REF. EP 2.39x1.65 = ADRV9009-ZU11EG carrier IPC-356 land", None),
    ("SGM3833B.csv", "SGM3833BYTQ16G", "pascal:SGMicro_TQFN-16-1EP_3x3mm_P0.5mm_EP1.7x1.7mm",
     "SGM3833/SGM3833A-B.pdf", "SG Micro triple-output AMOLED supply, TQFN-3x3-16L. EP to AGND/PGND1/PGND2", None),
    ("9FGV0241.csv", "9FGV0241AKILFT", "pascal:Renesas_NLG24P1_VFQFPN-24-1EP_4x4mm_P0.5mm_EP2.45x2.45mm",
     "9FGV0241/9fgv0241.pdf", "Renesas 2-output 1.8V PCIe clock generator, VFQFPN-24 4x4. EP = GND", None),
    ("USB3320C.csv", "USB3320C-EZK-TR", "pascal:Microchip_32QFN-5x5B_QFN-32-1EP_5x5mm_P0.5mm_EP3.3x3.3mm",
     "USB3320/usb3320.pdf", "Microchip USB 2.0 ULPI PHY, QFN-32 5x5. Table 2-1; VDD33 tied to VBAT on external 3.3V", None),
    ("ADS7953.csv", "ADS7953-Q1", "Package_SO:TSSOP-38_4.4x9.7mm_P0.5mm",
     "ADS7953-Q1/ads7953-q1.pdf", "TI 12-bit 1MSPS 16-channel SAR ADC, TSSOP-38 DBT", None),
    ("TPS70933.csv", "TPS70933DBVR", "pascal:TI_DBV0005A_SOT-23-5",
     "TPS70933/tps709.pdf", "TI 150mA 30V low-Iq LDO 3.3V fixed, SOT-23-5 DBV", None),
    ("TPS70933.csv", "TPS70918DBVR", "pascal:TI_DBV0005A_SOT-23-5",
     "TPS70933/tps709.pdf", "TI 150mA 30V low-Iq LDO 1.8V fixed, SOT-23-5 DBV (TPS709 pinout, not 709A/709B). Table 5-1 p3", None),
    ("TPS70933.csv", "TPS70930QDBVRQ1", "pascal:TI_DBV0005A_SOT-23-5",
     "TPS70930/tps709-q1.pdf", "TI 150mA 30V low-Iq LDO 3.0V fixed, AEC-Q100, SOT-23-5 DBV. Table 4-1 p3", None),
    ("TPS72012-Q1.csv", "TPS72012QDRVRQ1", "pascal:TI_DRV0006A_WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm",
     "TPS72012/tps720-q1.pdf", "TI 350mA LDO with bias rail 1.2V fixed, AEC-Q100, WSON-6 DRV0006A. VIN <= VBIAS. Pins p3; EP 7 = GND", None),
    ("TPS2552-1.csv", "TPS2552DBVR-1", "pascal:TI_DBV0006A_SOT-23-6",
     "TPS2552/tps2552-tps2553.pdf", "TI adjustable current-limited power switch, EN active low, latch-off, SOT-23-6 DBV. "
     "RILIM 15k-232k. Pin functions p5", None),
    ("TPS22918.csv", "TPS22918DBVR", "pascal:TI_DBV0006A_SOT-23-6",
     "TPS22918/tps22918.pdf", "TI 5.5V 2A 52mOhm load switch with CT and QOD, SOT-23-6 DBV. Pin functions p3", None),
    ("TPS3808.csv", "TPS3808G01DBVR", "pascal:TI_DBV0006A_SOT-23-6",
     "TPS3808/tps3808.pdf", "TI adjustable-threshold supervisor (VIT 0.405V), manual reset, open-drain RESET, SOT-23-6 DBV. "
     "Table 5-1 p4", None),
    ("REF3425.csv", "REF3425IDBVR", "pascal:TI_DBV0006A_SOT-23-6",
     "REF3425/ref34xx.pdf", "TI 2.5V series voltage reference, 0.05%, 6ppm/C, force/sense outputs, CL 0.1-10uF, SOT-23-6 DBV. "
     "Table 5-1 p4", None),
    ("SN74AXC4T774.csv", "SN74AXC4T774RSVR", "pascal:TI_RSV0016A_UQFN-16_1.8x2.6mm_P0.4mm",
     "SN74AXC4T774/sn74axc4t774.pdf", "TI 4-bit dual-supply translator, per-bit DIR (H = A to B), OE active low, "
     "Ioff, 0.65-3.6 V, UQFN-16 RSV. Table 4-1 p3", None),
    ("NXS0506GU.csv", "NXS0506GU", "pascal:Nexperia_SOT1161-1_XQFN-16_1.8x2.6mm_P0.4mm",
     "NXS0506/NXS0506-2933463.pdf", "Nexperia SD 3.0 auto-direction level translator with EMI filter and ESD, XQFN16 SOT1161-1. "
     "VCCA 1.1-1.95V host, VCCB 1.7-3.6V card. Rev 4.1 Table 3 p5; CLKFB may float", None),
    ("TUSB1044.csv", "TUSB1044RNQR", "pascal:TI_RNQ0040A_WQFN-40-1EP_6x4mm_P0.4mm_EP4.7x2.7mm",
     "TUSB1044/tusb1044.pdf", "TI USB-C 10Gbps linear redriver crosspoint switch with DP alt mode, WQFN-40 RNQ0040A. "
     "Pin functions p3-5; EP 41 = GND", None),
    ("HD3SS3212.csv", "HD3SS3212IRKSR", "pascal:TI_RKS0020A_VQFN-20-1EP_2.5x4.5mm_P0.5mm_EP1x3mm",
     "HD3SS3212/hd3ss3212.pdf", "TI 2:1 / 1:2 USB3 / PCIe passive mux, VQFN-20 RKS0020A. EP = GND", None),
    ("TPS82085.csv", "TPS82085SILR", "pascal:TI_SIL0008C_MicroSiP-8-1EP_2.8x3mm_P0.65mm_EP1.1x1.9mm_SMD",
     "TPS82085/tps82085.pdf", "TI 3A step-down module with inductor, MicroSiP-8 SIL0008C. EP 9 = GND", None),
    ("MPM3860.csv", "MPM3860GQW-Z", "pascal:MPS_MPM3860_QFN-24_4x6mm",
     "MPM3860/MPM3860.pdf", "MPS 6A 16V power module with inductor, QFN-24 4x6. Pins p3-4, land p19", None),
    ("TPS62913.csv", "TPS62913RPUR", "pascal:TI_RPU0010A_VQFN-HR-10_2x2mm",
     "TPS62913/tps62913.pdf", "TI 3A low-noise buck with NR/SS, VQFN-HR-10 RPU0010A. Pins p3, land p39, stencil p40", None),
    ("TPS62916.csv", "TPS62916QRPYRQ1", "pascal:TI_RPY0014A_VQFN-HR-14_3x2.5mm",
     "TPS62916-Q1/tps62916-q1.pdf", "TI 3A low-noise buck with NR/SS, VQFN-HR-14 RPY0014A. Pins p3, land p36, stencil p37", None),
    ("TPS259474L.csv", "TPS259474LRPWR", "pascal:TI_RPW0010A_VQFN-HR-10_2x2mm",
     "TPS25947/tps25947.pdf", "TI 2.7-23V 5.5A eFuse, latch-off, VQFN-HR-10 RPW0010A. Land p73, stencil p74", None),
    ("TPD2S300.csv", "TPD2S300YFFR", "pascal:TI_YFF0009_DSBGA-9_1.36x1.36mm_Layout3x3_P0.4mm",
     "TPD2S300/tpd2s300.pdf", "TI USB Type-C CC/SBU protection, DSBGA-9 YFF0009. Pins p3, land p35", None),
    ("SK6805-1515.csv", "SK6805-1515", "pascal:LED_SK6805-1515_1.5x1.5mm",
     "SK6805-1515/SK6805-1515-LED-Datasheet.pdf",
     "Normand SK6805-1515 (EC15) addressable RGB LED 1.5x1.5, VDD 3.5-5.5 V, VIH 0.7 VDD. Pins p3", None),
    ("ROM1490X.csv", "ROM1490X", "pascal:OCXO_ROM1490X_14.2x9.2mm",
     "ROM1490X/OCXO-ROM1490X.pdf", "ROM1490X 14x9 SMD OCXO (6.5 mm height model). Pad layout p7", None),
    ("CVHD-950.csv", "CVHD-950X-122.880", "pascal:Oscillator_Crystek_CVHD-950_14.2x9.14mm",
     "Crystek-VCXO/CVHD-950.pdf",
     "Crystek CVHD-950X 122.88 MHz ultra-low phase noise VCXO, 3.3 V HCMOS, -40~85 C, 9x14 4-pad, 5.3 mm max. "
     "VC 0-3.3 V (1.65 V centre, +25 ppm/V, Zin 51 kOhm), APR +-20 ppm min. No E/D pin. Rev Z", None),
    ("VCC1.csv", "VCC1-H3D-33M3333000", "pascal:Oscillator_Microchip_VCC1_LDFN-4_7.0x5.0mm",
     "VCC1/VCC1-DS20007124.pdf",
     "Microchip VCC1 CMOS XO 1.8 V 15 pF tri-state, +-50 ppm -40..85 C, 33.3333 MHz, LDFN-4 7x5. Pins p10, land p13", None),
    ("TCM1-83X.csv", "TCM1-83X+", "RF_Mini-Circuits:Mini-Circuits_DB1627",
     "TCM1-83X/TCM1-83X+.pdf", "Mini-Circuits 1:1 RF balun transformer 10-8000 MHz, case DB1627 (PL-395)", None),
    ("TCCH-80+.csv", "TCCH-80+", "pascal:Mini-Circuits_GU1604_TCCH-80",
     "TCCH-80/TCCH-80+.pdf",
     "Mini-Circuits 50-8200 MHz bias-tee RF choke, GU1604. Pin 1 RF+DC, pin 3 DC, pins 2/4 NC; "
     "mounting surface must be isolated from external conductors", None),
    ("V15P8HM3.csv", "V15P8HM3", "Package_TO_SOT_SMD:TO-277A",
     "V15P8HM3/v15p8.pdf", "Vishay 15A 80V TMBS Schottky rectifier, TO-277A (SMPC). Pins 1,2 = anode, tab = cathode", None),
    ("LTC4368.csv", "LTC4368IMS-2", "pascal:ADI_MS10_MSOP-10_3x3mm_P0.5mm",
     "LTC4368/LTC4368.pdf", "ADI LTC4368-2 industrial -40..85C (marking LTGTJ) 2.5-60V surge stopper / circuit breaker with UV/OV, "
     "+-100V / -40V protection, forward 50mV / reverse -3mV trip, MSOP-10 MS. Pins p7, order table p3, package p19", None),
    ("LM74700-Q1.csv", "LM74700QDBVRQ1", "pascal:TI_DBV0006A_SOT-23-6",
     "LM74700-Q1/lm74700-q1.pdf", "TI 3.2-65V ideal diode controller (marking M747), 20mV regulation, AEC-Q100, "
     "SOT-23-6 DBV. FET VGS rating >= 15V. Pins p3, land p34", None),
    ("SQJQ900E.csv", "SQJQ900E", "pascal:Vishay_PowerPAK_8x8L_Dual",
     "SQJQ900E/sqjq900e.pdf", "Vishay dual N-channel 40V 3.9mOhm @10V, VGS +-20V, AEC-Q101, PowerPAK 8x8L dual. "
     "Pins p1 (1 G1, 2 S1, 3 S2, 4 G2, D1 / D2 tabs = 5 / 6), pad pattern p9", ["Channel 1", "Channel 2"]),
    ("WSL2726.csv", "WSL2726", "pascal:R_Vishay_WSL2726_Kelvin",
     "WSL2726/wsl2726.pdf", "Vishay Power Metal Strip 3W current sense resistor 6.9x6.6 mm, Kelvin land "
     "(I1/I2 current, S1/S2 sense). 3 mOhm H = 2.79 +-0.2 mm. Dimensions p2", None),
    ("FX23L-60S.csv", "FX23L-60S-0.5SV", "pascal:Hirose_FX23L-60S-0.5SV",
     "FX23L/hirose-FX23_FX23L-catalog.pdf",
     "Hirose FX23L-60S-0.5SV floating B2B receptacle, 60 signal + 4 power + 2 MP. "
     "CL0573-2303-4-00; pinout connectors-fpc-b2b-fan §2.1",
     ["Signal 1-60", "Power P1-P4 / MP"]),
    ("FH26W-33S.csv", "FH26W-33S-0.3SHW",
     "Connector_FFC-FPC:Hirose_FH26-33S-0.3SHW_2Rows-33Pins-1MP_P0.60mm_Horizontal",
     "FH26W/hirose-FH26W-33S-0.3SHW-C424654.pdf",
     "Hirose FH26W-33S-0.3SHW(60) 0.3 mm FPC ZIF, 33P + 2 MP. AMOLED HD191001C33", None),
    ("FXZT-33S.csv", "33FXZT-SM1-GAN-TF",
     "pascal:JST_33FXZT-SM1-GAN-TF",
     "FXZT/jst-FXZT-catalog.pdf",
     "JST 33FXZT-SM1-GAN-TF vertical top-entry FPC ZIF, 33P 0.3 mm. AMOLED HD191001C33. "
     "Catalog land is a guideline; no solder tabs", None),
]


def find_ds(rel):
    if rel.startswith("repo:"):
        rel = rel[5:]
        if not os.path.exists(os.path.join(REPO, *rel.split("/"))):
            raise FileNotFoundError(rel)
        return "${KIPRJMOD}/../../../" + rel
    if not os.path.exists(os.path.join(REPO, "docs", "datasheet", *rel.split("/"))):
        raise FileNotFoundError(rel)
    return DS + rel


def all_symbols():
    syms = [zu_symbol(), d9wrw_symbol()]
    for csvf, name, fp, ds, descr, titles in SIMPLE:
        s = {"name": name, "units": read_csv(csvf), "footprint": fp, "datasheet": find_ds(ds), "descr": descr}
        if "BGA" in fp:
            s["pin_len"] = 2 * GRID
        if titles:
            s["unit_titles"] = titles
        if name.startswith("V15P8"):
            s["ref"] = "D"
        elif name.startswith("TCM1"):
            s["ref"] = "T"
        elif name.startswith("TCCH"):
            s["ref"] = "L"
        elif name.startswith("SK68"):
            s["ref"] = "D"
        elif name.startswith("SQJ"):
            s["ref"] = "Q"
        elif name.startswith("WSL"):
            s["ref"] = "R"
        elif name.startswith(("ROM1490", "CVHD", "VCC1")):
            s["ref"] = "Y"
        elif name.startswith(("FX23L", "FH26W", "33FXZT")):
            s["ref"] = "J"
        syms.append(s)
    return syms


# --------------------------------------------------------------------------- footprints

class FP:
    def __init__(self, name, descr, tags, body, pin1="tl", bga=False, attr="smd"):
        self.name, self.descr, self.tags, self.body = name, descr, tags, body
        self.pin1, self.bga, self.attr = pin1, bga, attr
        self.pads, self.gfx = [], []
        self.ext = list(body)
        self.n = 0
        self.model = None
        self.extra_models = []  # list of (path, offset, rotate)

    def uid(self):
        self.n += 1
        return str(uuid.uuid5(NS, f"{self.name}/{self.n}"))

    def grow(self, x0, y0, x1, y1):
        self.ext = [min(self.ext[0], x0), min(self.ext[1], y0), max(self.ext[2], x1), max(self.ext[3], y1)]

    def rect(self, num, x, y, w, h, layers=("F.Cu", "F.Mask", "F.Paste"), r=None, mask=None, paste=None):
        shape = "roundrect" if r else "rect"
        self.grow(x - w / 2, y - h / 2, x + w / 2, y + h / 2)
        lay = " ".join(q(l) for l in layers)
        s = f'\t(pad {q(num)} smd {shape} (at {fmt(x)} {fmt(y)}) (size {fmt(w)} {fmt(h)}) (layers {lay})'
        if r:
            s += f' (roundrect_rratio {fmt(min(0.25, r / min(w, h)))})'
        if mask is not None:
            s += f' (solder_mask_margin {fmt(mask)})'
        if paste is not None:
            s += f' (solder_paste_margin {fmt(paste)})'
        self.pads.append(s + f' (uuid {q(self.uid())}))')

    def ball(self, num, x, y, d, mask, paste):
        self.grow(x - d / 2, y - d / 2, x + d / 2, y + d / 2)
        s = (f'\t(pad {q(num)} smd circle (at {fmt(x)} {fmt(y)}) (size {fmt(d)} {fmt(d)}) (property pad_prop_bga)'
             f' (layers "F.Cu" "F.Mask" "F.Paste") (solder_mask_margin {fmt(mask)})')
        if paste:
            s += f' (solder_paste_margin {fmt(paste)})'
        self.pads.append(s + f' (uuid {q(self.uid())}))')

    def poly(self, num, pts, layers=("F.Cu", "F.Mask", "F.Paste")):
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        self.grow(min(xs), min(ys), max(xs), max(ys))
        ax, ay = anchor_point(pts)
        rel = " ".join(f"(xy {fmt(x - ax)} {fmt(y - ay)})" for x, y in pts)
        lay = " ".join(q(l) for l in layers)
        self.pads.append(f'\t(pad {q(num)} smd custom (at {fmt(ax)} {fmt(ay)}) (size 0.1 0.1) (layers {lay})'
                         f' (options (clearance outline) (anchor rect))'
                         f' (primitives (gr_poly (pts {rel}) (width 0) (fill yes))) (uuid {q(self.uid())}))')

    def line(self, layer, x0, y0, x1, y1, w):
        self.gfx.append(f'\t(fp_line (start {fmt(x0)} {fmt(y0)}) (end {fmt(x1)} {fmt(y1)})'
                        f' (stroke (width {fmt(w)}) (type solid)) (layer {q(layer)}) (uuid {q(self.uid())}))')

    def gpoly(self, layer, pts, w, fill):
        p = " ".join(f"(xy {fmt(x)} {fmt(y)})" for x, y in pts)
        self.gfx.append(f'\t(fp_poly (pts {p}) (stroke (width {fmt(w)}) (type solid)) (fill {"yes" if fill else "no"})'
                        f' (layer {q(layer)}) (uuid {q(self.uid())}))')

    def keepout(self, layer, pts):
        p = " ".join(f"(xy {fmt(x)} {fmt(y)})" for x, y in pts)
        self.gfx.append(f'\t(zone (layer {q(layer)}) (uuid {q(self.uid())}) (hatch full 0.5) (connect_pads (clearance 0))'
                        f' (min_thickness 0.25) (keepout (tracks not_allowed) (vias not_allowed) (pads allowed)'
                        f' (copperpour not_allowed) (footprints allowed)) (placement (enabled no) (sheetname ""))'
                        f' (fill (thermal_gap 0.5) (thermal_bridge_width 0.5) (island_removal_mode 0)) (polygon (pts {p})))')

    def text(self):
        x0, y0, x1, y1 = self.body
        bx0, by0, bx1, by1 = self.ext
        cl = 1.0 if self.bga else 0.25
        cx0, cy0 = math.floor((min(x0, bx0) - cl) * 100) / 100, math.floor((min(y0, by0) - cl) * 100) / 100
        cx1, cy1 = math.ceil((max(x1, bx1) + cl) * 100) / 100, math.ceil((max(y1, by1) + cl) * 100) / 100
        for a, b in (((cx0, cy0), (cx1, cy0)), ((cx1, cy0), (cx1, cy1)), ((cx1, cy1), (cx0, cy1)), ((cx0, cy1), (cx0, cy0))):
            self.line("F.CrtYd", a[0], a[1], b[0], b[1], 0.05)
        # fab: body with pin-1 chamfer
        c = min(1.0, 0.25 * min(x1 - x0, y1 - y0))
        pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        idx = {"tl": 0, "tr": 1, "br": 2, "bl": 3}[self.pin1]
        out = []
        for i, (px, py) in enumerate(pts):
            if i == idx:
                prev, nxt = pts[i - 1], pts[(i + 1) % 4]
                def towards(a, b, d):
                    L = math.dist(a, b)
                    return (a[0] + (b[0] - a[0]) * d / L, a[1] + (b[1] - a[1]) * d / L)
                out += [towards((px, py), prev, c), towards((px, py), nxt, c)]
            else:
                out.append((px, py))
        for i in range(len(out)):
            a, b = out[i], out[(i + 1) % len(out)]
            self.line("F.Fab", a[0], a[1], b[0], b[1], 0.1)
        # silk: corner marks outside copper, plus pin-1 tick
        o = 0.2
        sx0, sy0, sx1, sy1 = min(x0, bx0 - o), min(y0, by0 - o), max(x1, bx1 + o), max(y1, by1 + o)
        if self.bga:
            sx0, sy0, sx1, sy1 = x0 - 0.11, y0 - 0.11, x1 + 0.11, y1 + 0.11
        m = min(0.6, 0.3 * (sx1 - sx0), 0.3 * (sy1 - sy0))
        corners = {"tl": (sx0, sy0, 1, 1), "tr": (sx1, sy0, -1, 1), "br": (sx1, sy1, -1, -1), "bl": (sx0, sy1, 1, -1)}
        for k, (cx, cy, dx, dy) in corners.items():
            self.line("F.SilkS", cx, cy, cx + dx * m, cy, 0.12)
            self.line("F.SilkS", cx, cy, cx, cy + dy * m, 0.12)
        cx, cy, dx, dy = corners[self.pin1]
        t = 0.4
        self.gpoly("F.SilkS", [(cx, cy), (cx - dx * t, cy), (cx, cy - dy * t)], 0.12, True)
        ts = 1.0 if (x1 - x0) > 4 else 0.5
        h = []
        h.append(f'\t(property "Reference" "REF**" (at 0 {fmt(cy0 - 0.8)} 0) (layer "F.SilkS") (uuid {q(self.uid())})'
                 f' (effects (font (size 1 1) (thickness 0.15))))')
        h.append(f'\t(property "Value" {q(self.name)} (at 0 {fmt(cy1 + 0.8)} 0) (layer "F.Fab") (uuid {q(self.uid())})'
                 f' (effects (font (size 1 1) (thickness 0.15))))')
        h.append(f'\t(property "Datasheet" "" (at 0 0 0) (unlocked yes) (layer "F.Fab") (hide yes) (uuid {q(self.uid())})'
                 f' (effects (font (size 1.27 1.27) (thickness 0.15))))')
        h.append(f'\t(property "Description" "" (at 0 0 0) (unlocked yes) (layer "F.Fab") (hide yes) (uuid {q(self.uid())})'
                 f' (effects (font (size 1.27 1.27) (thickness 0.15))))')
        self.gfx.append(f'\t(fp_text user "${{REFERENCE}}" (at 0 0 0) (layer "F.Fab") (uuid {q(self.uid())})'
                        f' (effects (font (size {fmt(ts)} {fmt(ts)}) (thickness {fmt(ts * 0.15)}))))')
        return h

    def emit(self):
        pads = list(self.pads)
        props = self.text()
        s = [f'(footprint {q(self.name)}', '\t(version 20260206)', '\t(generator "pascal_gen")', '\t(generator_version "10.0")',
             '\t(layer "F.Cu")', f'\t(descr {q(self.descr)})', f'\t(tags {q(self.tags)})']
        s += props
        s.append(f'\t(attr {self.attr})')
        s.append('\t(duplicate_pad_numbers_are_jumpers no)')
        s += self.gfx + pads
        s.append('\t(embedded_fonts no)')
        models = []
        if self.model:
            models.append(self.model)
        models.extend(getattr(self, "extra_models", []) or [])
        if not models:
            models = [(None, (0, 0, 0), (0, 0, 0))]
        for path, off, rot in models:
            path = model_path(path, self.name)
            if path:
                s.append(f'	(model {q(path)} (offset (xyz {" ".join(fmt(v) for v in off)}))'
                         f' (scale (xyz 1 1 1)) (rotate (xyz {" ".join(fmt(v) for v in rot)})))')
        s.append(')')
        os.makedirs(FP_OUT, exist_ok=True)
        with open(os.path.join(FP_OUT, self.name + ".kicad_mod"), "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(s) + "\n")
        return self


def inside(pts, x, y):
    c = False
    n = len(pts)
    for i in range(n):
        (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            c = not c
    return c


def anchor_point(pts):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    best = None
    steps = 40
    for i in range(steps + 1):
        for j in range(steps + 1):
            x = min(xs) + (max(xs) - min(xs)) * i / steps
            y = min(ys) + (max(ys) - min(ys)) * j / steps
            if all(inside(pts, x + dx, y + dy) for dx in (-0.05, 0.05) for dy in (-0.05, 0.05)):
                d = (x - cx) ** 2 + (y - cy) ** 2
                if best is None or d < best[0]:
                    best = (d, round(x, 4), round(y, 4))
    if best is None:
        raise ValueError("no anchor inside polygon")
    return best[1], best[2]


ROWS = ["A", "B", "C", "D", "E", "F", "G", "H", "J", "K", "L", "M", "N", "P", "R", "T", "U", "V", "W", "Y",
        "AA", "AB", "AC", "AD", "AE", "AF", "AG", "AH"]


def ball_rc(b):
    m = re.fullmatch(r"([A-Z]+)(\d+)", b)
    return ROWS.index(m.group(1)), int(m.group(2))


def bga(name, balls, nrows, ncols, px, py, body, d, mask, paste, descr, tags):
    f = FP(name, descr, tags, (-body[0] / 2, -body[1] / 2, body[0] / 2, body[1] / 2), bga=True)
    seen = set()
    for b in balls:
        r, c = ball_rc(b)
        assert b not in seen and r < nrows and 1 <= c <= ncols, b
        seen.add(b)
        f.ball(b, (c - 1 - (ncols - 1) / 2) * px, (r - (nrows - 1) / 2) * py, d, mask, paste)
    f.emit()
    return len(seen)


def ti_json(name, js, centers, body, descr, tags, rr=0.05):
    d = json.load(open(os.path.join(SRC, "land", js + ".json"), encoding="utf-8"))
    f = FP(name, descr, tags, (-body[0] / 2, -body[1] / 2, body[0] / 2, body[1] / 2))

    def nearest(rect):
        cx, cy = (rect[0] + rect[2]) / 2, (rect[1] + rect[3]) / 2
        return min(centers, key=lambda k: (centers[k][0] - cx) ** 2 + (centers[k][1] - cy) ** 2)

    used = []

    def emit_shape(num, s, layers):
        x0, y0, x1, y1 = s["rect"]
        if s.get("poly"):
            f.poly(num, [tuple(p) for p in s["poly"]], layers)
        else:
            f.rect(num, (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, layers, r=rr)

    for s in d["copper"]:
        n = nearest(s["rect"])
        used.append(n)
        emit_shape(n, s, ("F.Cu", "F.Mask"))
    for s in d["metal_under_mask"]:
        n = nearest(s["rect"])
        used.append(n)
        emit_shape(n, s, ("F.Cu",))
    for s in d["mask_opening"]:
        emit_shape("", s, ("F.Mask",))
    for s in d["paste"]:
        emit_shape("", s, ("F.Paste",))
    assert sorted(used, key=nkey) == sorted(centers, key=nkey), (name, sorted(used, key=nkey))
    f.emit()


class EdgeFP(FP):
    """Board-edge part: origin on the board edge, +y into the board; no auto silk/courtyard."""

    def __init__(self, *a, crtyd, silk, **k):
        super().__init__(*a, **k)
        self.crtyd, self.silk = crtyd, silk

    def text(self):
        cx0, cy0, cx1, cy1 = self.crtyd
        for a, b in (((cx0, cy0), (cx1, cy0)), ((cx1, cy0), (cx1, cy1)), ((cx1, cy1), (cx0, cy1)), ((cx0, cy1), (cx0, cy0))):
            self.line("F.CrtYd", a[0], a[1], b[0], b[1], 0.05)
        x0, y0, x1, y1 = self.body
        for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
            self.line("F.Fab", a[0], a[1], b[0], b[1], 0.1)
        for seg in self.silk:
            self.line("F.SilkS", *seg, 0.12)
        h = [f'\t(property "Reference" "REF**" (at 0 {fmt(cy1 + 0.8)} 0) (layer "F.SilkS") (uuid {q(self.uid())})'
             f' (effects (font (size 1 1) (thickness 0.15))))',
             f'\t(property "Value" {q(self.name)} (at 0 {fmt(cy0 - 0.8)} 0) (layer "F.Fab") (uuid {q(self.uid())})'
             f' (effects (font (size 1 1) (thickness 0.15))))',
             f'\t(property "Datasheet" "" (at 0 0 0) (unlocked yes) (layer "F.Fab") (hide yes) (uuid {q(self.uid())})'
             f' (effects (font (size 1.27 1.27) (thickness 0.15))))',
             f'\t(property "Description" "" (at 0 0 0) (unlocked yes) (layer "F.Fab") (hide yes) (uuid {q(self.uid())})'
             f' (effects (font (size 1.27 1.27) (thickness 0.15))))']
        self.gfx.append(f'\t(fp_text user "${{REFERENCE}}" (at 0 {fmt((y0 + y1) / 2)} 90) (layer "F.Fab") (uuid {q(self.uid())})'
                        f' (effects (font (size 0.6 0.6) (thickness 0.09))))')
        return h


def gppo_jhd12():
    # Gwave GPPO-JHD12: body 3 x 3 x 5.6, sits in an edge notch 3.15 +-0.05 wide x 4.2 deep, 1.4 overhang.
    # Ground solder area (side walls + around pin channel) follows the same-body JL-SSMP-JHD02B drawing:
    # 5 min wide x 6.1 min deep, pin channel 1.3, pin pad 0.4.
    w, d, gw, gd, ch, pin = 3.15, 4.2, 5.0, 6.1, 1.3, 0.4
    f = EdgeFP("RF_GPPO_Gwave_GPPO-JHD12_EdgeNotch_3.15x4.2mm",
               "Gwave GPPO-JHD12 GPPO / Mini-SMP male end launch (also JL-SSMP-JHD02B, same body). Origin on board edge, "
               "+y into board. Edge.Cuts notch 3.15 x 4.2 (cut the board outline across the notch mouth); notch walls are "
               "solder area: order plated (castellated) notch walls. Ground area 5 x 6.1 min, pin pad 0.4 in 1.3 channel. "
               "In1.Cu keepout under the pin pad assumes L2 is the L1 reference plane",
               "GPPO Mini-SMP SSMP RF coax edge Gwave JL-SSMP",
               (-1.5, -1.4, 1.5, d), attr="smd",
               crtyd=(-gw / 2 - 0.25, -1.65, gw / 2 + 0.25, gd + 0.25),
               silk=[(-gw / 2 - 0.15, 0.2, -gw / 2 - 0.15, gd + 0.15), (gw / 2 + 0.15, 0.2, gw / 2 + 0.15, gd + 0.15),
                     (-gw / 2 - 0.15, gd + 0.15, -ch / 2 - 0.2, gd + 0.15), (ch / 2 + 0.2, gd + 0.15, gw / 2 + 0.15, gd + 0.15)])
    for a, b in (((-w / 2, 0), (-w / 2, d)), ((-w / 2, d), (w / 2, d)), ((w / 2, d), (w / 2, 0))):
        f.line("Edge.Cuts", a[0], a[1], b[0], b[1], 0.05)
    f.line("F.Fab", 0, d, 0, d + 1.4, 0.3)
    # One pad per side spans F+B. Separate B.Cu-only custom pads, and any B.Cu
    # copper on a 180°-rotated front footprint, make KiCad 10 report phantom
    # shorting_items / solder_mask_bridge against distant back pads. Library
    # default is F+B for the usual 0° RF-edge seats. J1102 (180° on the USB
    # edge) must keep pad 2 on F only after place; B.Cu ground there comes
    # from the pour to the castellated notch.
    left = [(-gw / 2, 0), (-w / 2, 0), (-w / 2, d), (-ch / 2, d), (-ch / 2, gd), (-gw / 2, gd)]
    right = [(-x, y) for x, y in left]
    for pts in (left, right):
        f.poly("2", pts, ("F.Cu", "B.Cu", "F.Mask", "B.Mask", "F.Paste"))
    for i in range(len(f.pads) - 2, len(f.pads)):
        f.pads[i] = f.pads[i].replace(" (options", " (property pad_prop_castellated) (options")
    f.rect("1", 0, (d + gd) / 2, pin, gd - d)
    f.keepout("In1.Cu", [(-ch / 2, d), (ch / 2, d), (ch / 2, gd), (-ch / 2, gd)])
    f.emit()


def ut12113_1240h():
    # FIT UT12113-1240H-7H, DWG 327-0000-3928 Rev A sheet 2 (vector PDF, 18 pt/mm in layout view).
    # Origin: along-row centre of the connector, on the locating-hole line; +y toward the mating face.
    f = FP("USB_C_Receptacle_FIT_UT12113-1240H-7H",
           "FIT (Foxconn) UT12113-1240H-7H USB Type-C receptacle, 24P SMT + 6 plated shell slots, C/H 2.42. "
           "DWG 327-0000-3928 Rev A sheet 2. Recommended PCB 1.2 mm (shell legs 1.10 +-0.15). "
           "L-shaped rear slots built from two overlapping oval slots. Mating face toward +y",
           "USB C Type-C receptacle FIT Foxconn UT12113 1240H",
           (-4.70, -0.79, 4.70, 8.36), pin1="tl", attr="smd")
    for i in range(12):
        f.rect(f"A{i + 1}", -2.625 + 0.5 * i, -0.30, 0.27, 0.90)
        f.rect(f"B{i + 1}", 2.625 - 0.5 * i, 1.33, 0.27, 0.90)

    def slot(x, y, pw, ph, dw, dh):
        f.grow(x - pw / 2, y - ph / 2, x + pw / 2, y + ph / 2)
        f.pads.append(f'\t(pad "SH" thru_hole oval (at {fmt(x)} {fmt(y)}) (size {fmt(pw)} {fmt(ph)})'
                      f' (drill oval {fmt(dw)} {fmt(dh)}) (layers "*.Cu" "*.Mask") (remove_unused_layers no)'
                      f' (uuid {q(f.uid())}))')

    for s in (-1, 1):
        slot(s * 4.10, -1.55, 1.90, 0.90, 1.50, 0.50)
        slot(s * 4.60, -0.92, 0.90, 2.16, 0.50, 1.76)
        slot(s * 4.32, 1.55, 1.00, 1.70, 0.60, 1.30)
        slot(s * 4.60, 5.15, 0.90, 2.20, 0.50, 1.80)
    f.pads.append(f'\t(pad "" np_thru_hole circle (at -3.6 0) (size 0.7 0.7) (drill 0.7) (layers "*.Cu" "*.Mask")'
                  f' (uuid {q(f.uid())}))')
    f.pads.append(f'\t(pad "" np_thru_hole oval (at 3.6 0) (size 0.85 0.7) (drill oval 0.85 0.7) (layers "*.Cu" "*.Mask")'
                  f' (uuid {q(f.uid())}))')
    f.line("F.Fab", -4.70, 8.36, 4.70, 8.36, 0.2)
    f.emit()






def wuerth_wa_smsi_9774025243r_3d():
    # PCB-only 3D helper (no copper). Place on B.Cu with J1303 orientation at STANDOFF pad.
    f = FP("Wuerth_WA-SMSI_9774025243R_3D",
           "3D-only Würth WA-SMSI 9774025243R for M.2 tip — no copper (land is TE_M.2 pad 9).",
           "Wuerth 9774025243R 3D only M2 tip",
           smd=True)
    f.gfx.append(f'\t(fp_circle (center 0 0) (end 2.9 0) (stroke (width 0.1) (type solid)) (fill no) (layer "F.Fab") (uuid {q(f.uid())}))')
    f.gfx.append(f'\t(fp_text user "3D STANDOFF" (at 0 0 0) (layer "F.Fab") (uuid {q(f.uid())})'
                 f' (effects (font (size 0.6 0.6) (thickness 0.08))))')
    f.model = ("${KIPRJMOD}/../lib/pascal.3dshapes/Wuerth_WA-SMSI_9774025243R.step", (0, 0, 0), (0, 0, 0))
    f.emit()

def wuerth_wa_smsi_9774025243r():
    # Standalone library part for BOM / optional place. M.2 board land is embedded in TE_M.2 pad STANDOFF.
    # Fei 2026-11-02: handbook NPTH D3.0 for spigot; opposite face NO copper annular ring; still NO PTH/via.
    # Land D5.3 = handbook recommended solder pad.
    f = FP("Wuerth_WA-SMSI_9774025243R",
           "Wuerth WA-SMSI 9774025243R / LCSC C22431115 — M2 SMT spacer H2.5 OD4.35. "
           "Single-side SMT circle D5.3 (handbook) + NPTH D3.0; no back Cu ring; no PTH/via. "
           "3D: Wuerth_WA-SMSI_9774025243R.step (KiCad Mounting_Wuerth WA-SMSI-M2_H2.5mm_9774025243).",
           "Wuerth WA-SMSI 9774025243R SMT standoff M2 H2.5 NPTH3.0 no-PTH LCSC C22431115",
           (-2.9, -2.9, 2.9, 2.9), pin1="tl")
    # replace default pads/courtyard from grow with explicit SMT land + NPTH
    f.pads = [f'\t(pad "1" smd circle (at 0 0) (size 5.3 5.3) (layers "F.Cu" "F.Mask" "F.Paste")'
              f' (uuid {q(f.uid())}))',
              f'\t(pad "" np_thru_hole circle (at 0 0) (size 3 3) (drill 3) (layers "*.Cu" "*.Mask")'
              f' (uuid {q(f.uid())}))']
    f.gfx.append(f'\t(fp_circle (center 0 0) (end 2.65 0) (stroke (width 0.2) (type solid)) (fill no)'
                 f' (layer "F.SilkS") (uuid {q(f.uid())}))')
    f.line("F.SilkS", -2.95, 0, 2.95, 0, 0.15)
    f.line("F.SilkS", 0, -2.95, 0, 2.95, 0.15)
    f.gfx.append(f'\t(fp_circle (center 0 0) (end 2.175 0) (stroke (width 0.1) (type solid)) (fill no)'
                 f' (layer "F.Fab") (uuid {q(f.uid())}))')
    f.gfx.append(f'\t(fp_text user "STANDOFF D5.3+NPTH3.0" (at 0 -5.2 0) (layer "F.Fab") (uuid {q(f.uid())})'
                 f' (effects (font (size 0.6 0.6) (thickness 0.09))))')
    f.model = ("${KIPRJMOD}/../lib/pascal.3dshapes/Wuerth_WA-SMSI_9774025243R.step", (0, 0, 0), (0, 0, 0))
    f.emit()

def te_m2_2199230_m():
    # TE C-2199230 Rev B3 sheet 3 (recommended PCB, top view) + sheet 1 (housing 21.9 x 7.75, peg-to-rear 2.5).
    # Origin: connector centreline on the locating-hole line. Odd row (pin 1..75) at -y, even row at +y.
    # The module extends towards +y (sheet 1 section: card enters on the 2.85 REF tail side; checked in 3D render).
    # STEP (Creo, Y up): pegs at Z = -2.5, solder tails at Y = -2.21.
    f = FP("TE_M.2_1-2199230-x_M-Key_Socket_H4.2mm",
           "TE 1-2199230-x M.2 (NGFF) M key socket, 67P 0.5 mm, H4.2, module underside 2.48 REF (double-sided modules). "
           "C-2199230 Rev B3 sheet 3: pads 0.30x1.55, odd row y -6.05..-4.5, even row y 1.5..3.05; "
           "pegs 1.2x2.75 at x+-10.35; NPTH 1.1 (pin 2 side) / 1.6 (pin 74 side) at x+-10. "
           "Module side is +y (even row); F.Fab shows the 2230 module and stand-off centre (0, 28.25) per M.2 spec r1.0 "
           "Fig 18/51. VISIBLE standoff land @ (0,+28.25) pad number 9 (=GND on Bus_M.2_Socket_M) Cu D5.3 + NPTH D3.0 (Wurth handbook) — Wuerth 9774025243R; no back Cu ring; NO PTH/via. Zoom out toward +Y / module tip. Same connector land as Foxconn AS0BC21-S40BM-7H",
           "M.2 NGFF M key socket TE 2199230 Foxconn AS0BC21",
           (-10.95, -5.25, 10.95, 2.5), pin1="tl")
    for n in range(1, 76, 2):
        if not 59 <= n <= 66:
            f.rect(str(n), -9.25 + 0.5 * (n - 1) / 2, -5.275, 0.30, 1.55)
    for n in range(2, 75, 2):
        if not 59 <= n <= 66:
            f.rect(str(n), -9.0 + 0.5 * (n - 2) / 2, 2.275, 0.30, 1.55)
    for x in (-10.35, 10.35):
        f.rect("MP", x, -4.5, 1.2, 2.75)
    for x, d in ((-10.0, 1.1), (10.0, 1.6)):
        f.pads.append(f'\t(pad "" np_thru_hole circle (at {fmt(x)} 0) (size {fmt(d)} {fmt(d)}) (drill {fmt(d)})'
                      f' (layers "*.Cu" "*.Mask") (uuid {q(f.uid())}))')
    # Type 2230 module on F.Fab: card edge on the seating plane 1.75 behind the hole line (M.2 spec r1.0
    # Fig 51), length 30 to the screw notch centre (Fig 18) -> stand-off centre (0, 28.25).
    for a, b in (((-11, -1.75), (11, -1.75)), ((11, -1.75), (11, 28.25)), ((11, 28.25), (-11, 28.25)),
                 ((-11, 28.25), (-11, -1.75))):
        f.line("F.Fab", a[0], a[1], b[0], b[1], 0.1)
    f.line("F.Fab", -0.5, 28.25, 0.5, 28.25, 0.1)
    f.line("F.Fab", 0, 27.75, 0, 28.75, 0.1)
    f.gfx.append(f'\t(fp_circle (center 0 28.25) (end 2.75 28.25) (stroke (width 0.1) (type solid)) (fill no)'
                 f' (layer "F.Fab") (uuid {q(f.uid())}))')
    f.gfx.append(f'\t(fp_text user "2230 module / stand-off (0, 28.25)" (at 0 26 0) (layer "F.Fab") (uuid {q(f.uid())})'
                 f' (effects (font (size 0.8 0.8) (thickness 0.12))))')
    # Wuerth 9774025243R WA-SMSI M2 H2.5: single-side SMT land D5.3 + handbook NPTH D3.0 (spigot).
    # Opposite face: no copper annular ring (NPTH only opens drill/mask). Still NO PTH/via array.
    # Pad appended without grow() so CrtYd does not swallow the whole 2230 keep-in (0402 under card OK).
    # Silk: short STANDOFF label only (no crosshair); pad at module tip (+Y 28.25).
    f.pads.append(f'\t(pad "9" smd circle (at 0 28.25) (size 5.3 5.3) (layers "F.Cu" "F.Mask" "F.Paste")'
                  f' (uuid {q(f.uid())}))')  # duplicate pin 9 = GND (M.2 Key-M); silk still says STANDOFF
    f.pads.append(f'\t(pad "" np_thru_hole circle (at 0 28.25) (size 3 3) (drill 3) (layers "*.Cu" "*.Mask")'
                  f' (uuid {q(f.uid())}))')
    for a, b in (((-2.9, 25.35), (2.9, 25.35)), ((2.9, 25.35), (2.9, 31.15)),
                 ((2.9, 31.15), (-2.9, 31.15)), ((-2.9, 31.15), (-2.9, 25.35))):
        f.line("F.CrtYd", a[0], a[1], b[0], b[1], 0.05)
    f.gfx.append(f'\t(fp_circle (center 0 28.25) (end 2.65 28.25) (stroke (width 0.2) (type solid)) (fill no)'
                 f' (layer "F.SilkS") (uuid {q(f.uid())}))')
    f.gfx.append(f'\t(fp_text user "STANDOFF" (at 0 33.1 0) (layer "F.SilkS") (uuid {q(f.uid())})'
                 f' (effects (font (size 1 1) (thickness 0.15))))')
    f.gfx.append(f'\t(fp_line (start 0 4.5) (end 0 24.5) (stroke (width 0.1) (type dash)) (layer "Dwgs.User")'
                 f' (uuid {q(f.uid())}))')
    for cx, cy in ((-2.55, 28.25), (2.55, 28.25), (0, 25.7), (0, 30.8)):
        f.gfx.append(f'\t(fp_circle (center {cx} {cy}) (end {cx+0.2} {cy}) (stroke (width 0.1) (type solid)) (fill no)'
                     f' (layer "F.Fab") (uuid {q(f.uid())}))')
    f.gfx.append(f'\t(fp_circle (center 0 28.25) (end 2.65 28.25) (stroke (width 0.15) (type solid)) (fill no)'
                 f' (layer "F.Fab") (uuid {q(f.uid())}))')
    f.gfx.append(f'\t(fp_text user "9774025243R SMT M2 H2.5 D5.3+NPTH3.0 no-back-Cu; glue=optional" (at 0 35.5 0) (layer "F.Fab") (uuid {q(f.uid())})'
                 f' (effects (font (size 0.55 0.55) (thickness 0.08))))')
    f.model = ("TE_1-2199230-5.step", (0, -2.5, 2.21), (-90, 0, 0))
    # Footprint Viewer: Würth on tip. KiCad 3D Y is opposite footprint +Y, so offset Y=-28.25
    # seats the centered STEP on pad 9 at (0,+28.25). Board PCB 3D uses MH5_3D only —
    # pcb_3d.py strips this second model from J1303 (B.Cu Update Footprint would break offsets).
    f.extra_models = [
        ("${KIPRJMOD}/../lib/pascal.3dshapes/Wuerth_WA-SMSI_9774025243R.step", (0, -28.25, 0), (0, 0, 0)),
    ]
    f.emit()


def jst_fxzt_33():
    # JST eFXZT catalog p1, mounting-side view. The catalog says the figure is a guideline
    # and to contact JST for the official drawing. No mounting / solder-tab pads are drawn.
    # Pad 0.30 x 1.30. Same-row pitch 0.60. Row stagger 0.30. The 3.2 dimension spans the
    # outer edges of both rows, so the row centres sit at y = ±0.95.
    # A = 0.3 x (33-1) = 9.6 (catalog p2). Pin 1 is at the left of the +y row so it stays
    # on the same end as the FH26W this connector replaces: board anchor (63.16, 92.80),
    # rotation 0, pin 1 toward -x and the human edge.
    # Body is catalog p2 for 33FXZT-SM1-GAN-TF: C 12.8 x housing width 2.85, centred.
    f = FP("JST_33FXZT-SM1-GAN-TF",
           "JST 33FXZT-SM1-GAN-TF vertical top-entry FPC ZIF, 33P, 0.3 mm staggered, slider lock. "
           "Catalog eFXZT p1 land (guideline, contact JST for the customer drawing): "
           "pads 0.3x1.3, same-row pitch 0.6, stagger 0.3, outer row span 3.2 so centres at y+-0.95; "
           "A=9.6 pin 1 at (-4.8, +0.95), pin 33 at (+4.8, +0.95). "
           "Body C 12.8 x 2.85 (catalog p2). No solder tabs on the land",
           "JST FXZT vertical FPC ZIF 33P 0.3mm",
           (-6.4, -1.425, 6.4, 1.425), pin1="bl")
    for i in range(17):
        f.rect(str(1 + 2 * i), -4.8 + 0.6 * i, 0.95, 0.3, 1.3)
    for i in range(16):
        f.rect(str(2 + 2 * i), -4.5 + 0.6 * i, -0.95, 0.3, 1.3)
    f.emit()


def aces_50207_4():
    # ACES 50207, drawing title "0.8mm Pitch WTB Header SMT S/T TYPE" (straight, mates upward).
    # 4-circuit row of the table on that drawing: A 2.40, B 3.50, C 5.38, D 4.64.
    # Land, read off the PCB LAYOUT: signal pads 0.50 x 1.00 at pitch 0.80; Circuit NO.1
    # is the left end. The dashed centreline meets the top of the signal pads, and the
    # 1.0 arrow is the pad length, so the pads occupy y = 0 to 1.0.
    # End pads are 1.70 tall and start 0.35 above the centreline. The 0.70 dimension is
    # the gap from the end-pad inner edge to the end-pin centre; the pad is drawn the
    # same 0.70 wide, which keeps its outer edge inside Dim C. Confirm with ACES before
    # a tooling order — the drawing says the figure is the series land, and the
    # orderable suffix (plating / colour / packing) is not locked here.
    f = FP("ACES_50207-004_1x04_P0.80mm_Vertical",
           "ACES 50207-004 vertical SMT wire-to-board header, 4P, 0.80 mm, mates 50375. "
           "S/T = straight, mating axis +Z. 4-ckt table: A 2.40, B 3.50, C 5.38, D 4.64. "
           "Signal pads 0.50x1.00, pitch 0.80, pin 1 at x=-1.20, pads on y=0..1.0. "
           "End pads 0.70x1.70, inner edge 0.70 from the end-pin centre, top 0.35 above the centreline. "
           "Body Dim C 5.38 x 1.70. Mated height (3.95). No 3D model",
           "ACES 50207 vertical header 4P 0.8mm",
           (-2.69, -0.85, 2.69, 0.85), pin1="bl")
    for i, num in enumerate(("1", "2", "3", "4")):
        f.rect(num, -1.2 + 0.8 * i, 0.5, 0.5, 1.0)
    f.rect("MP", -2.25, 0.5, 0.7, 1.7)
    f.rect("MP", 2.25, 0.5, 0.7, 1.7)
    f.emit()


def hirose_fx23l_60s():
    # Hirose FX23L-60S-0.5SV (CL0573-2303-4-00), EDC-358066-00-00 recommended PCB (t = 1.6), top view.
    # Origin: connector centre. Contacts 1..30 on the -y row, 31..60 on the +y row, both left to right.
    # Power contacts named from the drawing's bottom view mirrored to top view: P1/P2 on the pin-1 row.
    # STEP (Hirose, not redistributable): origin at the connector centre on the board surface, Z up;
    # its contact-1 tick mark sits at contact 60, so the model is turned 180 deg.
    f = FP("Hirose_FX23L-60S-0.5SV",
           "Hirose FX23L-60S-0.5SV floating B2B receptacle, 60 signal + 4 power, 0.5 mm, H5.8 "
           "(EDC-358066-00-00: pads 0.3x1.8 rows y+-4.75; power PTH 1.2 drill / 1.6 land at (+-9.75, +-4.675); "
           "metal fittings 2.45x3.2 at x+-14.825; note 8: no exposed copper in the hatched inner zones, F.Cu keepout). "
           "Mates FX23L-60P-0.5SV8/10/12 for 8/10/12 mm stack. Paste 1:1 for 0.12 stencil (0.25 for 0.15). "
           "3D model must be downloaded from hirose.com (licence forbids redistribution)",
           "Hirose FX23L floating board-to-board receptacle 0.5mm 60P",
           (-15.5, -5.25, 15.5, 5.25), pin1="tl", attr="smd")
    for i in range(30):
        f.rect(str(1 + i), -7.25 + 0.5 * i, -4.75, 0.3, 1.8)
        f.rect(str(31 + i), -7.25 + 0.5 * i, 4.75, 0.3, 1.8)
    for n, x, y in (("P1", -9.75, -4.675), ("P2", 9.75, -4.675), ("P3", -9.75, 4.675), ("P4", 9.75, 4.675)):
        f.grow(x - 0.8, y - 0.8, x + 0.8, y + 0.8)
        f.pads.append(f'\t(pad {q(n)} thru_hole circle (at {fmt(x)} {fmt(y)}) (size 1.6 1.6) (drill 1.2)'
                      f' (layers "*.Cu" "*.Mask") (remove_unused_layers no) (uuid {q(f.uid())}))')
    for x in (-14.825, 14.825):
        f.rect("MP", x, 0, 2.45, 3.2)
    for s in (-1, 1):
        x0, x1 = sorted((s * 7.4, s * 13.6))
        pts = [(x0, -3.85), (x1, -3.85), (x1, 3.85), (x0, 3.85)]
        f.keepout("F.Cu", pts)
        f.gpoly("Cmts.User", pts, 0.05, False)
    f.model = ("Hirose_FX23L-60S-0.5SV.step", (0, 0, 0), (0, 0, 180))
    f.emit()


def footprints():
    rep = {}
    zu = [r["pin"] for r in zu_rows()]
    rep["SFVC784"] = bga("Xilinx_SFVC784_23x23mm_Layout28x28_P0.8mm_Pad0.4mm_NSMD", zu, 28, 28, 0.8, 0.8, (23.0, 23.0),
                         0.40, 0.05, 0.05,
                         "AMD SFVC784 flip-chip BGA, 23x23 mm, 28x28, 0.8 mm (UG1075 v1.13 Fig 5-9 p254). "
                         "Land 0.40 NSMD, mask 0.50 per UG1075 Table 9-1 p297; stencil 0.50 per p298",
                         "BGA 784 0.8mm SFVC784 Zynq UltraScale+")
    with open(os.path.join(SRC, "pins", "ADRV9009.csv"), encoding="utf-8") as fh:
        adrv = sorted((r["number"] for r in csv.DictReader(fh) if r["number"] != "-"), key=ball_rc)
    rep["BC-196-13"] = bga("ADI_BC-196-13_CSP-BGA-196_12x12mm_Layout14x14_P0.8mm_Pad0.3556mm_NSMD", adrv, 14, 14, 0.8, 0.8,
                           (12.0, 12.0), 0.3556, 0.0635, None,
                           "ADI BC-196-13 CSP_BGA 12x12 mm, 14x14, 0.8 mm (ADRV9009 datasheet p127, JEDEC MO-275-GGAB-1). "
                           "Land = ADRV9009-W/PCBZ Rev B U101 (l1_primary / mask_prm / paste_prm): "
                           "copper 0.014in, mask 0.019in NSMD, paste 0.014in 1:1",
                           "BGA 196 0.8mm ADRV9009 BC-196-13")
    with open(os.path.join(SRC, "pins", "MT53D512M32D2DS-x32-ballout.csv"), encoding="utf-8") as fh:
        d9 = [r["ball"] for r in csv.DictReader(fh)]
    rep["D9WRW"] = bga("Micron_WFBGA-200_10x14.5mm_Layout12x22_P0.8x0.65mm_Pad0.35mm", d9, 22, 12, 0.8, 0.65,
                       (10.0, 14.5), 0.35, 0.05, None,
                       "Micron LPDDR4 200-ball WFBGA 10x14.5 mm, 0.8 x 0.65 mm pitch (MT53D512M32D2DS p25). "
                       "Land 0.35 = package SMD pad 1:1, NSMD",
                       "BGA 200 LPDDR4 Micron D9WRW")
    with open(os.path.join(SRC, "pins", "MT25QU01GBBB.csv"), encoding="utf-8") as fh:
        mt = [r["number"] for r in csv.DictReader(fh) if r["number"] != "-"]
    rep["TBGA24"] = bga("Micron_TBGA-24_6x8mm_Layout5x5_P1.0mm_Pad0.4mm", mt, 5, 5, 1.0, 1.0, (6.0, 8.0), 0.40, 0.05, None,
                        "Micron TBGA-24 (package code 12) 6x8 mm, 5x5 (A1 depopulated), 1.0 mm pitch (MT25Q datasheet Fig 4 p9 / package p12). "
                        "Land 0.40",
                        "BGA 24 1.0mm Micron MT25Q TBGA")

    ti_json("TI_RPY0014A_VQFN-HR-14_3x2.5mm", "TI_RPY0014A",
            {"1": (-1.39, -1.16), "2": (-1.41, -0.5), "3": (-1.41, 0), "4": (-1.41, 0.5), "5": (-1.39, 1.16),
             "6": (-0.7, 1.16), "7": (-0.2, 1.16), "8": (0.35, 1.02), "9": (1.24, 1.02), "10": (0.9, 0),
             "11": (1.24, -1.02), "12": (0.35, -1.02), "13": (-0.2, -1.16), "14": (-0.7, -1.16)},
            (3.0, 2.5),
            "TI RPY0014A VQFN-HR 3x2.5 mm (TPS62916-Q1 datasheet p35 outline, p36 land, p37 stencil; vectors via extract_ti_land.py). "
            "Pad 10 solder-mask defined",
            "VQFN-HR RPY0014A TPS62916")
    ti_json("TI_RPW0010A_VQFN-HR-10_2x2mm", "TI_RPW0010A",
            {"1": (-0.9, -0.875), "2": (-0.9, -0.225), "3": (-0.9, 0.225), "4": (-0.9, 0.875), "5": (-0.25, 0),
             "6": (0.25, 0), "7": (0.9, 0.875), "8": (0.9, 0.225), "9": (0.9, -0.225), "10": (0.9, -0.875)},
            (2.0, 2.0),
            "TI RPW0010A VQFN-HR 2x2 mm (TPS25947 datasheet p72 outline, p73 land, p74 stencil; vectors via extract_ti_land.py)",
            "VQFN-HR RPW0010A TPS25947")

    # RPU0010A (TPS62913): land p39 — top row pins 10..7, left 1..3, right 6..4; extract_ti_land
    # vertical-pitch calibrate mis-reads the 1.0 mm row gap as 0.5 mm, so pads are hand-placed from
    # the land callouts (0.5 mm pitch, side pads 0.65x0.2 / 1.0x0.2, top 0.25x0.55).
    f = FP("TI_RPU0010A_VQFN-HR-10_2x2mm",
           "TI RPU0010A VQFN-HR 2x2 mm (TPS62913 datasheet p38 outline, p39 land, p40 stencil)",
           "VQFN-HR RPU0010A TPS62913", (-1.0, -1.0, 1.0, 1.0))
    for n, x, y, w, h in (
            ("1", -0.675, -0.075, 0.65, 0.2), ("2", -0.7, 0.425, 1.0, 0.2), ("3", -0.675, 0.925, 0.65, 0.2),
            ("4", 0.7, 0.925, 1.0, 0.2), ("5", 0.675, 0.425, 0.65, 0.2), ("6", 0.7, -0.075, 1.0, 0.2),
            ("7", 0.75, -0.75, 0.25, 0.55), ("8", 0.25, -0.75, 0.25, 0.55),
            ("9", -0.25, -0.75, 0.25, 0.55), ("10", -0.75, -0.75, 0.25, 0.55)):
        f.rect(n, x, y, w, h, r=0.05)
    f.emit()

    # Mini-Circuits GU1604 Rev W: body 3.81 square; recommended lands
    # 0.76 x 1.27, columns 2.54 apart, overall vertical land extent 4.06.
    # GU1604 outline drawing numbers the mounting face 2/1 over 3/4. Mirrored
    # into KiCad's top view, pin 1 is TL and pin 3 is BR. The complete body
    # area is a copper/via keepout; lands extend beyond the body in Y so tracks
    # can enter from the package ends without copper under the ceramic base.
    f = FP(
        "Mini-Circuits_GU1604_TCCH-80",
        "Mini-Circuits GU1604 Rev W (02 Jul 2024): 3.81x3.81x3.81 mm, "
        "land KxH 0.76x1.27 mm, column pitch D 2.54 mm, overall land height J 4.06 mm. "
        "TCCH-80+ pin 1 RF+DC, pin 3 DC, pins 2/4 NC. Mounting surface isolated from external conductors",
        "Mini-Circuits GU1604 TCCH-80 bias tee RF choke",
        (-1.905, -1.905, 1.905, 1.905),
        pin1="tl",
    )
    for number, x, y in (
        ("1", -1.27, -1.395),
        ("2", 1.27, -1.395),
        ("3", 1.27, 1.395),
        ("4", -1.27, 1.395),
    ):
        f.rect(number, x, y, 0.76, 1.27)
    f.keepout(
        "F.Cu",
        [(-1.905, -1.905), (1.905, -1.905), (1.905, 1.905), (-1.905, 1.905)],
    )
    f.emit()

    # HD3SS3212 RKS0020A: p20 outline, p21 land (pads 0.6x0.25, columns (2.3) apart, EP 1x3), p22 stencil
    f = FP("TI_RKS0020A_VQFN-20-1EP_2.5x4.5mm_P0.5mm_EP1x3mm",
           "TI RKS0020A VQFN-20 2.5x4.5 mm, 0.5 mm pitch, EP 1x3 mm (HD3SS3212 datasheet p20 outline, p21 land, p22 stencil: "
           "EP paste 2x 0.95x1.31 at y=+-0.76, 83%)", "VQFN RKS0020A HD3SS3212", (-1.25, -2.25, 1.25, 2.25))
    for i in range(8):
        y = -1.75 + 0.5 * i
        f.rect(str(2 + i), -1.15, y, 0.6, 0.25, r=0.05)
        f.rect(str(19 - i), 1.15, y, 0.6, 0.25, r=0.05)
    f.rect("1", -0.25, -2.15, 0.25, 0.6, r=0.05)
    f.rect("20", 0.25, -2.15, 0.25, 0.6, r=0.05)
    f.rect("10", -0.25, 2.15, 0.25, 0.6, r=0.05)
    f.rect("11", 0.25, 2.15, 0.25, 0.6, r=0.05)
    f.rect("21", 0, 0, 1.0, 3.0, layers=("F.Cu", "F.Mask"))
    for y in (-0.76, 0.76):
        f.rect("", 0, y, 0.95, 1.31, layers=("F.Paste",), r=0.05)
    f.emit()

    # TUSB1044 RNQ0040A: p65 outline, p66 land (pads 0.6x0.2, centres x +-2.9 / y +-1.9, EP 4.7x2.7), p67 stencil
    f = FP("TI_RNQ0040A_WQFN-40-1EP_6x4mm_P0.4mm_EP4.7x2.7mm",
           "TI RNQ0040A WQFN-40 6x4 mm, 0.4 mm pitch, EP 4.7x2.7 mm (TUSB1044 datasheet p65 outline, p66 land, p67 stencil: "
           "EP paste 6x 1.3x1.19 at x=0/+-1.5, y=+-0.695, 73%)", "WQFN RNQ0040A TUSB1044", (-3.0, -2.0, 3.0, 2.0))
    for i in range(8):
        f.rect(str(1 + i), -2.9, -1.4 + 0.4 * i, 0.6, 0.2, r=0.05)
        f.rect(str(21 + i), 2.9, 1.4 - 0.4 * i, 0.6, 0.2, r=0.05)
    for i in range(12):
        f.rect(str(9 + i), -2.2 + 0.4 * i, 1.9, 0.2, 0.6, r=0.05)
        f.rect(str(29 + i), 2.2 - 0.4 * i, -1.9, 0.2, 0.6, r=0.05)
    f.rect("41", 0, 0, 4.7, 2.7, layers=("F.Cu", "F.Mask"))
    for x in (-1.5, 0.0, 1.5):
        for y in (-0.695, 0.695):
            f.rect("", x, y, 1.3, 1.19, layers=("F.Paste",), r=0.05)
    f.model = ("${KICAD10_3DMODEL_DIR}/Package_DFN_QFN.3dshapes/Texas_RNQ0040A_WQFN-40-1EP_6x4mm_P0.4mm_EP4.7x2.7mm.step",
               (0, 0, 0), (0, 0, 0))
    f.emit()

    # NXS0506GU SOT1161-1: Nexperia SOT1161-1 package information (15 June 2022) Fig 2 reflow footprint;
    # pads 0.22x0.55, pin 1 lengthened inwards to 0.65, paste -0.02 around copper (vectors scaled from the 0.4 pitch)
    f = FP("Nexperia_SOT1161-1_XQFN-16_1.8x2.6mm_P0.4mm",
           "Nexperia SOT1161-1 XQFN16 1.8x2.6 mm, 0.4 mm pitch, no EP (NXS0506 Rev 4.1 p16 outline; SOT1161-1 package "
           "information Fig 2: Cu 2.1 x 2.9 outer, 1.0 / 1.8 inner gaps, pads 0.22x0.55, pin 1 0.65 long, paste -0.02)",
           "XQFN16 SOT1161-1 NXS0506", (-0.9, -1.3, 0.9, 1.3))
    for i in range(4):
        y = -0.6 + 0.4 * i
        if i == 0:
            f.rect("1", -0.725, y, 0.65, 0.22, paste=-0.02)
        else:
            f.rect(str(1 + i), -0.775, y, 0.55, 0.22, paste=-0.02)
        f.rect(str(12 - i), 0.775, y, 0.55, 0.22, paste=-0.02)
        x = -0.6 + 0.4 * i
        f.rect(str(5 + i), x, 1.175, 0.22, 0.55, paste=-0.02)
        f.rect(str(16 - i), x, -1.175, 0.22, 0.55, paste=-0.02)
    f.model = ("Nexperia_SOT1161-1_XQFN-16_1.8x2.6mm_P0.4mm.step", (0, 0, 0), (0, 0, 0))
    f.emit()

    # TPD2S300 YFF0009: 9x 0.23 NSMD (opening <= 0.05 larger each side), 0.4 pitch (p35 land), stencil 0.25 square R0.05
    f = FP("TI_YFF0009_DSBGA-9_1.36x1.36mm_Layout3x3_P0.4mm",
           "TI YFF0009 DSBGA-9 1.36 mm, 3x3, 0.4 mm (TPD2S300 datasheet p34 outline, p35 land 0.23 NSMD with 0.28 mask "
           "opening, stencil 0.25 square)",
           "DSBGA YFF0009 TPD2S300", (-0.68, -0.68, 0.68, 0.68))
    for ri, r in enumerate("ABC"):
        for c in range(3):
            x, y = (c - 1) * 0.4, (ri - 1) * 0.4
            f.ball(f"{r}{c + 1}", x, y, 0.23, 0.025, None)
            f.pads[-1] = f.pads[-1].replace('(layers "F.Cu" "F.Mask" "F.Paste")', '(layers "F.Cu" "F.Mask")')
            f.rect("", x, y, 0.25, 0.25, layers=("F.Paste",), r=0.05)
    f.emit()

    # MPM3860 QFN-24 4x6: recommended land p19 (ordinate values, drawing not to scale)
    f = FP("MPS_MPM3860_QFN-24_4x6mm",
           "MPS MPM3860 QFN-24 4x6 mm module (MPM3860 datasheet p19 recommended land; pin map p2-4). "
           "Multi-pin lands: full copper on first pin, F.Cu-only tie pads for the others; paste 1:1",
           "MPM3860 QFN-24 power module", (-2.0, -3.0, 2.0, 3.0))
    for n, yc in zip(range(2, 7), (2.10, 1.65, 1.20, 0.75, 0.30)):
        f.rect(str(n), -1.65, -yc, 1.30, 0.20)
    for n, yc in zip(range(15, 20), (0.30, 0.75, 1.20, 1.65, 2.10)):
        f.rect(str(n), 1.65, -yc, 1.30, 0.20)
    f.rect("23", -0.275, -2.275, 0.25, 2.05)
    f.rect("22", 0.275, -2.275, 0.25, 2.05)
    f.poly("20", [(1.00, -3.30), (1.25, -3.30), (1.25, -2.80), (1.80, -2.80), (1.80, -2.65), (2.30, -2.65), (2.30, -2.45), (1.00, -2.45)])
    f.rect("21", 1.125, -3.05, 0.15, 0.15, layers=("F.Cu",))
    f.poly("1", [(-1.25, -3.30), (-1.00, -3.30), (-1.00, -2.70), (-1.25, -2.45), (-2.30, -2.45), (-2.30, -2.65),
                 (-1.80, -2.65), (-1.80, -2.80), (-1.25, -2.80)])
    f.rect("24", -1.125, -3.05, 0.15, 0.15, layers=("F.Cu",))
    f.poly("7", [(-2.30, 0.20), (2.30, 0.20), (2.30, 0.40), (1.80, 0.40), (1.80, 0.95), (2.30, 0.95), (2.30, 1.15),
                 (-2.30, 1.15), (-2.30, 0.95), (-1.80, 0.95), (-1.80, 0.40), (-2.30, 0.40)])
    for n, x, y in (("8", -2.15, 1.05), ("13", 2.15, 1.05), ("14", 2.15, 0.30)):
        f.rect(n, x, y, 0.15, 0.15, layers=("F.Cu",))
    f.poly("9", [(-2.30, 2.05), (2.30, 2.05), (2.30, 2.25), (1.80, 2.25), (1.80, 2.80), (1.25, 2.80), (1.25, 3.30),
                 (1.00, 3.30), (1.00, 2.80), (-1.00, 2.80), (-1.00, 3.30), (-1.25, 3.30), (-1.25, 2.80), (-1.80, 2.80),
                 (-1.80, 2.25), (-2.30, 2.25)])
    for n, x, y in (("10", -1.125, 3.05), ("11", 1.125, 3.05), ("12", 2.15, 2.15)):
        f.rect(n, x, y, 0.15, 0.15, layers=("F.Cu",))
    f.emit()

    f = FP("LED_SK6805-1515_1.5x1.5mm",
           "Normand SK6805-1515 1.5x1.5 mm addressable LED (SPC/EC15 Rev 02 p3 welding plate: 0.5 pads, 0.4 gap). "
           "Top view as p3 outline: 4 GND top-left, 3 DOUT top-right, 1 DIN bottom-left, 2 VDD bottom-right",
           "LED SK6805 EC15 1515", (-0.75, -0.75, 0.75, 0.75), pin1="bl")
    for n, x, y in (("4", -0.45, -0.45), ("3", 0.45, -0.45), ("1", -0.45, 0.45), ("2", 0.45, 0.45)):
        f.rect(n, x, y, 0.5, 0.5)
    f.emit()

    f = FP("LED_Kingbright_APHB1608_1.6x0.8mm",
           "Kingbright APHB1608 1.6x0.8x0.5 mm bi-color LED, two independent dies (DSAK6423 V.14A recommended "
           "soldering pattern: pads 0.5x0.4, outline 1.7x1.1). Pads 1/2 = die 1 K/A (green on CGKSURKC), "
           "3/4 = die 2 K/A (red), matching Device:LED_Dual_KAKA. Top view as p1: 4 TL, 3 TR, 2 BL, 1 BR",
           "LED dual bicolor Kingbright APHB1608 0603", (-0.8, -0.4, 0.8, 0.4), pin1="br")
    for n, x, y in (("4", -0.6, -0.35), ("3", 0.6, -0.35), ("2", -0.6, 0.35), ("1", 0.6, 0.35)):
        f.rect(n, x, y, 0.5, 0.4)
    f.emit()

    f = FP("OCXO_ROM1490X_14.2x9.2mm",
           "ROM1490X SMD OCXO 14.2x9.2 mm, 6-pad (OCXO-ROM1490X datasheet p7 pad layout: 1.6 wide, 2.54 pitch, rows +-3.75; "
           "pad 1 2.25 tall)", "OCXO ROM1490X", (-7.1, -4.6, 7.1, 4.6), pin1="bl")
    for n, x in (("1", -2.54), ("2", 0.0), ("3", 2.54)):
        if n == "1":
            f.rect(n, x, 3.525, 1.6, 2.25)
        else:
            f.rect(n, x, 3.75, 1.6, 1.8)
    for n, x in (("6", -2.54), ("5", 0.0), ("4", 2.54)):
        f.rect(n, x, -3.75, 1.6, 1.8)
    f.emit()

    f = FP("Oscillator_Crystek_CVHD-950_14.2x9.14mm",
           "Crystek CVHD-950 VCXO 14.2x9.14 mm, 4-pad, 5.3 mm max (Rev Z p3 suggested pad layout: "
           "1.27x2.28, 5.08 x 7.11 centre-to-centre)",
           "VCXO Crystek CVHD-950 9x14", (-7.1, -4.57, 7.1, 4.57), pin1="bl")
    for n, x, y in (("1", -2.54, 3.555), ("2", 2.54, 3.555), ("3", 2.54, -3.555), ("4", -2.54, -3.555)):
        f.rect(n, x, y, 1.27, 2.28)
    f.emit()

    f = FP("Oscillator_Microchip_VCC1_LDFN-4_7.0x5.0mm",
           "Microchip VCC1 LDFN-4 7.0x5.0 mm (DS20007124A p13 recommended soldering pad layout: 1.8x2.0, 5.08 x 4.0)",
           "oscillator VCC1 LDFN 7050", (-3.5, -2.5, 3.5, 2.5), pin1="bl")
    for n, x, y in (("1", -2.54, 2.0), ("2", 2.54, 2.0), ("3", 2.54, -2.0), ("4", -2.54, -2.0)):
        f.rect(n, x, y, 1.8, 2.0)
    f.emit()

    f = FP("SW_DIP_SPSTx04_Nidec_CVS-04TB_5.0x6.1mm_P1.0mm",
           "Nidec CVS-04TB 1 mm pitch SMT slide DIP switch, 4 positions, 1.45 mm high (Nidec CVS catalogue p3 "
           "recommended pads: 0.5x1.2, pitch 1.0, 4.7 between rows; earth terminals 0.7x0.7, 4.2 / 3.6 inner gaps). "
           "Switch n = pins n and 9-n, ON towards pins 5-8. MP = metal cover earth terminals",
           "DIP switch slide CVS-04TB 1mm", (-2.5, -3.05, 2.5, 3.05), pin1="bl")
    for i in range(4):
        x = -1.5 + 1.0 * i
        f.rect(str(1 + i), x, 2.95, 0.5, 1.2)
        f.rect(str(8 - i), x, -2.95, 0.5, 1.2)
    for x in (-2.45, 2.45):
        for y in (-2.15, 2.15):
            f.rect("MP", x, y, 0.7, 0.7)
    f.emit()

    gppo_jhd12()
    ut12113_1240h()
    te_m2_2199230_m()
    wuerth_wa_smsi_9774025243r()
    jst_fxzt_33()
    aces_50207_4()
    hirose_fx23l_60s()

    f = FP("Battery_ML414H_IV01E",
           "Seiko ML414H with IV01E solder tabs, cell 4.8 mm (ML414H datasheet p13 land, relative to cell centre)",
           "battery coin ML414H IV01E", (-2.4, -2.4, 2.4, 2.4), pin1="tr")
    f.poly("1", [(0.3, -2.7), (2.7, -2.7), (2.7, -0.3)])
    f.rect("2", 0.65, 1.85, 4.1, 1.7)
    f.emit()

    f = FP("Samtec_FTSH-105-01-x-DV-K_2x05_P1.27mm",
           "Samtec FTSH-105-01-x-DV-K 2x5 1.27 mm SMT header (FTSH-1xx-DV footprint Rev H Fig 1: pads 0.74x2.79, "
           "outer extent 6.86). Fab outline is nominal, not from the drawing",
           "Samtec FTSH 1.27mm 2x5 SWD JTAG", (-1.715, -3.175, 1.715, 3.175))
    for i in range(5):
        y = -2.54 + 1.27 * i
        f.rect(str(2 * i + 1), -2.035, y, 2.79, 0.74)
        f.rect(str(2 * i + 2), 2.035, y, 2.79, 0.74)
    f.emit()

    # TPS82085 SIL0008C: p21 land is solder-mask defined (opening 0.5 x 0.4, metal 0.05 larger all sides),
    # p22 stencil 8x 0.5 x 0.4 and EP 2x 1.04 x 0.85 at y +-0.525 (85 %)
    f = FP("TI_SIL0008C_MicroSiP-8-1EP_2.8x3mm_P0.65mm_EP1.1x1.9mm_SMD",
           "TI SIL0008C MicroSiP-8 (TPS82085 datasheet p20 outline, p21 land: solder mask defined 0.5x0.4 openings on "
           "0.6x0.5 metal, columns 2.2 apart, EP 1.1x1.9; p22 stencil 0.5x0.4, EP 2x 1.04x0.85). "
           "Place the three 0.2 mm EP vias of p21 in layout",
           "MicroSiP SIL0008C TPS82085", (-1.4, -1.5, 1.4, 1.5))
    for n, x, y in (("1", -1.1, -0.975), ("2", -1.1, -0.325), ("3", -1.1, 0.325), ("4", -1.1, 0.975),
                    ("5", 1.1, 0.975), ("6", 1.1, 0.325), ("7", 1.1, -0.325), ("8", 1.1, -0.975)):
        f.rect(n, x, y, 0.6, 0.5, r=0.05, mask=-0.05, paste=-0.05)
    f.rect("9", 0, 0, 1.1, 1.9, layers=("F.Cu", "F.Mask"))
    for y in (-0.525, 0.525):
        f.rect("", 0, y, 1.04, 0.85, layers=("F.Paste",), r=0.05)
    f.emit()

    def two_pad(name, descr, tags, body, w, h, cx, keepout=None, polarity=False, model=None):
        f = FP(name, descr, tags, (-body[0] / 2, -body[1] / 2, body[0] / 2, body[1] / 2), pin1="tl")
        f.rect("1", -cx, 0, w, h)
        f.rect("2", cx, 0, w, h)
        if keepout:
            kx, ky = keepout
            f.keepout("F.Cu", [(-kx, -ky), (kx, -ky), (kx, ky), (-kx, ky)])
        if polarity:
            x = -body[0] / 2 - 0.3
            f.line("F.SilkS", x, -h / 2, x, h / 2, 0.12)
        if isinstance(model, tuple):
            f.model = model
        elif model:
            f.model = (STOCK3D + model, (0, 0, 0), (0, 0, 0))
        f.emit()

    # XGL4020.STEP is Y-up with terminal bottoms at y = -0.1; coilcraft.com licence: not redistributed
    two_pad("L_Coilcraft_XGL4020",
            "Coilcraft XGL4020 molded power inductor 4.0x4.0x2.1 mm (Doc 1529 p3 recommended land 0.98x3.4, "
            "2.37 centre-to-centre). Pad 1 = start (short) lead under the body stripe: connect the high dv/dt node",
            "inductor Coilcraft XGL4020", (4.0, 4.0), 0.98, 3.4, 1.185, polarity=True,
            model=("Coilcraft_XGL4020.step", (0, 0, 0.1), (-90, 0, 0)))
    # Würth 74438356022 WE-MAPI 4020 (4.1x4.1x2.1): same land family as XGL4020; pad 1 = SW side
    two_pad("L_Wurth_WE-MAPI_4020",
            "Wurth WE-MAPI 4020 4.1x4.1x2.1 mm (74438356022; land approx 1.0x3.4, 2.4 centre-to-centre). "
            "Pad 1 = start: connect the high dv/dt node",
            "inductor Wurth WE-MAPI 4020 74438356022", (4.1, 4.1), 1.0, 3.4, 1.2, polarity=True)
    two_pad("L_Murata_DFE322520F",
            "Murata DFE322520F metal power inductor 3.2x2.5x2.0 mm (DFE3225RFD spec p4 land 0.95x2.8, gap 1.8, "
            "outer 3.7; p8 no copper or vias under the coil between the electrodes)",
            "inductor Murata DFE322520F 1210 3225", (3.2, 2.5), 0.95, 2.8, 1.375, keepout=(0.9, 1.25),
            model=("L_Murata_DFE322520F.step", (0, 0, 0), (0, 0, 0)))
    two_pad("L_Murata_LQH3NP",
            "Murata LQH3NP_JR/GR/ME wire-wound inductor 3.0x3.0x1.5 mm (O05E catalogue p139 land a 1.4 / b 3.0 / c 2.7)",
            "inductor Murata LQH3NP 1212", (3.0, 3.0), 0.8, 2.7, 1.1,
            model=("L_Murata_LQH3NP.step", (0, 0, 0), (0, 0, 0)))
    two_pad("Crystal_Abracon_ABS07_3.2x1.5mm",
            "Abracon ABS07 32.768 kHz crystal 3.2x1.5x0.9 mm (ABS07 rev 08-10-22 p4 recommended land 1.1x1.9, "
            "gap 1.4). Stock Crystal_SMD_3215 pads are 1.0x1.8",
            "crystal Abracon ABS07 3215 32.768kHz", (3.2, 1.5), 1.1, 1.9, 1.25,
            model="Crystal.3dshapes/Crystal_SMD_3215-2Pin_3.2x1.5mm.step")
    two_pad("L_Murata_BLM31KN_1206",
            "Murata BLM31KN 1206 ferrite bead (BLM31KN121SN1L spec p6 12.1: a 2.0 / b 4.3 / c 1.8). "
            "6 A needs land and trace width d >= 3.3 mm at 35 um copper (same table)",
            "ferrite bead Murata BLM31KN 1206", (3.2, 1.6), 1.15, 1.8, 1.575,
            model="Inductor_SMD.3dshapes/L_1206_3216Metric.step")
    two_pad("L_Murata_BLM18KG_0603",
            "Murata BLM18KG 0603 ferrite bead (BLM18KG471SN1D spec p9 10-1 reflow: a 0.7 / b 1.9 (1.8-2.0) / c 0.7)",
            "ferrite bead Murata BLM18KG 0603", (1.6, 0.8), 0.6, 0.7, 0.65,
            model="Inductor_SMD.3dshapes/L_0603_1608Metric.step")
    two_pad("L_TaiyoYuden_FBMJ2125_0805",
            "Taiyo Yuden FBMJ2125 0805 ferrite bead (FB M series catalogue p109 land: A 1.4 / B 1.2 / C 1.65)",
            "ferrite bead Taiyo Yuden FBMJ2125 0805", (2.0, 1.25), 1.4, 1.65, 1.3,
            model="Inductor_SMD.3dshapes/L_0805_2012Metric.step")

    # TI DRV0006A (TPS72012-Q1 p25 outline, p26 land, p27 stencil; TVS2200 p18-20 identical)
    f = FP("TI_DRV0006A_WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm",
           "TI DRV0006A WSON-6 2x2 mm, 0.65 mm pitch, EP 1x1.6 (tps720-q1 p26 land: 6x 0.45x0.3, columns (1.95); "
           "p27 stencil EP 2x 1.0x0.7, 88%). Optional 2x 0.2 mm EP vias per p26",
           "WSON DRV0006A TPS72012 TVS2200", (-1.0, -1.0, 1.0, 1.0))
    for i, y in enumerate((-0.65, 0.0, 0.65)):
        f.rect(str(1 + i), -0.975, y, 0.45, 0.3, r=0.05)
        f.rect(str(6 - i), 0.975, y, 0.45, 0.3, r=0.05)
    f.rect("7", 0, 0, 1.0, 1.6, layers=("F.Cu", "F.Mask"))
    for y in (-0.575, 0.575):
        f.rect("", 0, y, 1.0, 0.7, layers=("F.Paste",), r=0.05)
    f.model = (STOCK3D + "Package_SON.3dshapes/WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm.step", (0, 0, 0), (0, 0, 0))
    f.emit()

    # TI DQA0010A (TPD4E02B04 p23 outline, p24 land, p25 stencil): pins 3 / 8 are the wide GND leads
    f = FP("TI_DQA0010A_USON-10_2.5x1mm_P0.5mm",
           "TI DQA0010A USON-10 2.5x1.0 mm, 0.5 mm pitch (tpd4e02b04 p24 land: 8x 0.565x0.2 + pins 3/8 0.565x0.4, "
           "columns (0.835); p25 stencil pins 3/8 0.565x0.36, 90%)",
           "USON DQA0010A TPD4E02B04", (-0.5, -1.25, 0.5, 1.25))
    for i in range(5):
        y = -1.0 + 0.5 * i
        for n, x in ((str(1 + i), -0.4175), (str(10 - i), 0.4175)):
            if n in ("3", "8"):
                f.rect(n, x, y, 0.565, 0.4, layers=("F.Cu", "F.Mask"), r=0.05)
                f.rect("", x, y, 0.565, 0.36, layers=("F.Paste",), r=0.05)
            else:
                f.rect(n, x, y, 0.565, 0.2, r=0.05)
    f.model = (STOCK3D + "Package_SON.3dshapes/USON-10_2.5x1.0mm_P0.5mm.step", (0, 0, 0), (0, 0, 0))
    f.emit()

    def gullwing(name, descr, tags, body, n, pitch, w, h, cx, model):
        f = FP(name, descr, tags, body)
        half = n // 2
        for i in range(half):
            y = (i - (half - 1) / 2) * pitch
            f.rect(str(1 + i), -cx, y, w, h, r=0.05)
            f.rect(str(n - i), cx, y, w, h, r=0.05)
        f.model = (STOCK3D + model, (0, 0, 0), (0, 0, 0))
        f.emit()

    # TI DBV0005A: pin 1-3 left, 4 right-bottom, 5 right-top, nothing opposite pin 2
    f = FP("TI_DBV0005A_SOT-23-5",
           "TI DBV0005A SOT-23-5 (tps709 p34 / lp5907 p38 land: 5x 1.1x0.6, (2.6) span, 0.95 pitch)",
           "SOT-23-5 DBV0005A TPS709 LP5907", (-0.8, -1.45, 0.8, 1.45))
    for n, x, y in (("1", -1.3, -0.95), ("2", -1.3, 0.0), ("3", -1.3, 0.95), ("4", 1.3, 0.95), ("5", 1.3, -0.95)):
        f.rect(n, x, y, 1.1, 0.6, r=0.05)
    f.model = (STOCK3D + "Package_TO_SOT_SMD.3dshapes/SOT-23-5.step", (0, 0, 0), (0, 0, 0))
    f.emit()
    gullwing("TI_DBV0006A_SOT-23-6",
             "TI DBV0006A SOT-23-6 (tps2552 p42 / tps22918 p28 / tps3808 p37 / ref34xx p27 land: 6x 1.1x0.6, (2.6) span, "
             "0.95 pitch)", "SOT-23-6 DBV0006A", (-0.8, -1.45, 0.8, 1.45), 6, 0.95, 1.1, 0.6, 1.3,
             "Package_TO_SOT_SMD.3dshapes/SOT-23-6.step")
    gullwing("ADI_MS10_MSOP-10_3x3mm_P0.5mm",
             "ADI / LTC MS10 MSOP-10 3x3 mm (LTC4368 p19, DWG 05-08-1661 Rev F recommended pad: 10x 0.889x0.305, "
             "inner gap 3.20-3.45 (3.325 used), 0.5 pitch)", "MSOP-10 MS10 LTC4368", (-1.5, -1.5, 1.5, 1.5),
             10, 0.5, 0.889, 0.305, 2.107, "Package_SO.3dshapes/MSOP-10_3x3mm_P0.5mm.step")
    gullwing("TI_DCU0008A_VSSOP-8_2.3x2mm_P0.5mm",
             "TI DCU0008A VSSOP-8 2.3x2.0 mm (pca9306 p32 land: 8x 0.85x0.3, (3.1) span, 0.5 pitch)",
             "VSSOP-8 DCU0008A PCA9306", (-1.15, -1.0, 1.15, 1.0), 8, 0.5, 0.85, 0.3, 1.55,
             "Package_SO.3dshapes/VSSOP-8_2.3x2mm_P0.5mm.step")
    gullwing("TI_DCK0006A_SC-70-6",
             "TI DCK0006A SC-70-6 (sn74lvc2g17 p21 land: 6x 0.9x0.4, (2.2) span, 0.65 pitch)",
             "SC-70-6 SOT-363 DCK0006A", (-0.625, -1.0, 0.625, 1.0), 6, 0.65, 0.9, 0.4, 1.1,
             "Package_TO_SOT_SMD.3dshapes/SOT-363_SC-70-6.step")

    # Nexperia SOT353-1 (package information 15 Nov 2022, p3 Fig 2 reflow footprint): pin 1-3 left, 4 right-bottom, 5 right-top
    f = FP("Nexperia_SOT353-1_TSSOP-5_SC-88A",
           "Nexperia SOT353-1 TSSOP5 / SC-88A (SOT353-1 package information p3 reflow footprint: 5x 0.75x0.40 land, "
           "1.95 span, 0.65 pitch; paste 0.65x0.30)",
           "SOT353-1 SC-88A SC-70-5 74LVC1G125", (-0.625, -1.0, 0.625, 1.0))
    for n, x, y in (("1", -0.975, -0.65), ("2", -0.975, 0.0), ("3", -0.975, 0.65), ("4", 0.975, 0.65), ("5", 0.975, -0.65)):
        f.rect(n, x, y, 0.75, 0.4, layers=("F.Cu", "F.Mask"), r=0.05)
        f.rect("", x, y, 0.65, 0.3, layers=("F.Paste",), r=0.05)
    f.model = (STOCK3D + "Package_TO_SOT_SMD.3dshapes/SOT-353_SC-70-5.step", (0, 0, 0), (0, 0, 0))
    f.emit()

    # TI RSV0016A (sn74axc4t774 p40 outline, p41 land): 0.6 long pads, pin 1 0.7 long
    f = FP("TI_RSV0016A_UQFN-16_1.8x2.6mm_P0.4mm",
           "TI RSV0016A UQFN-16 1.8x2.6 mm, 0.4 mm pitch (sn74axc4t774 p41 land: 0.2 wide, 0.6 long, side centres "
           "+-0.8, end centres +-1.2; pin 1 0.7 long)",
           "UQFN RSV0016A SN74AXC4T774", (-0.9, -1.3, 0.9, 1.3))
    for i in range(4):
        y = -0.6 + 0.4 * i
        if i == 0:
            f.rect("1", -0.75, y, 0.7, 0.2, r=0.05)
        else:
            f.rect(str(1 + i), -0.8, y, 0.6, 0.2, r=0.05)
        f.rect(str(12 - i), 0.8, y, 0.6, 0.2, r=0.05)
        x = -0.6 + 0.4 * i
        f.rect(str(5 + i), x, 1.2, 0.2, 0.6, r=0.05)
        f.rect(str(16 - i), x, -1.2, 0.2, 0.6, r=0.05)
    f.model = ("Nexperia_SOT1161-1_XQFN-16_1.8x2.6mm_P0.4mm.step", (0, 0, 0), (0, 0, 0))
    f.emit()

    def qfn(name, descr, tags, size, per_side, w, h, c, ep, paste_n, paste_s, paste_p, model, pad_paste=None,
            pitch=0.5):
        f = FP(name, descr, tags, (-size / 2, -size / 2, size / 2, size / 2))
        n = per_side
        lay = ("F.Cu", "F.Mask") if pad_paste else ("F.Cu", "F.Mask", "F.Paste")
        for i in range(n):
            t = (i - (n - 1) / 2) * pitch
            for num, x, y, pw, ph in ((1 + i, -c, t, h, w), (n + 1 + i, t, c, w, h),
                                      (2 * n + 1 + i, c, -t, h, w), (3 * n + 1 + i, -t, -c, w, h)):
                f.rect(str(num), x, y, pw, ph, layers=lay, r=0.05)
                if pad_paste:
                    pw2, ph2 = (pad_paste[1], pad_paste[0]) if pw > ph else pad_paste
                    f.rect("", x, y, pw2, ph2, layers=("F.Paste",), r=0.05)
        epx, epy = ep
        f.rect(str(4 * n + 1), 0, 0, epx, epy, layers=("F.Cu", "F.Mask"))
        for i in range(paste_n):
            for j in range(paste_n):
                px = (i - (paste_n - 1) / 2) * paste_p
                py = (j - (paste_n - 1) / 2) * paste_p
                f.rect("", px, py, paste_s, paste_s, layers=("F.Paste",), r=0.05)
        f.model = (STOCK3D + model, (0, 0, 0), (0, 0, 0))
        f.emit()

    qfn("TI_RGZ0048B_VQFN-48-1EP_7x7mm_P0.5mm_EP4.1x4.1mm",
        "TI RGZ0048B VQFN-48 7x7 mm (tps65400-q1 p74 outline, p75 land: 48x 0.24x0.6, (6.8) span, EP 4.1; "
        "p76 stencil EP 9x 1.17 at 1.37, 73%)", "VQFN RGZ0048B TPS65400", 7.0, 12, 0.24, 0.6, 3.4, (4.1, 4.1),
        3, 1.17, 1.37, "Package_DFN_QFN.3dshapes/VQFN-48-1EP_7x7mm_P0.5mm_EP4.1x4.1mm.step")
    qfn("SGMicro_TQFN-16-1EP_3x3mm_P0.5mm_EP1.7x1.7mm",
        "SG Micro TQFN-3x3-16L (SGM3833A/B datasheet p12 recommended land: 0.24x0.7, outer 3.6 / inner 2.2, EP 1.7). "
        "EP paste 4x 0.69 (about 66%)", "TQFN SGM3833", 3.0, 4, 0.24, 0.7, 1.45, (1.7, 1.7),
        2, 0.69, 0.85, "Package_DFN_QFN.3dshapes/QFN-16-1EP_3x3mm_P0.5mm_EP1.7x1.7mm.step")
    qfn("Renesas_NLG24P1_VFQFPN-24-1EP_4x4mm_P0.5mm_EP2.45x2.45mm",
        "Renesas NLG24P1 VFQFPN-24 4x4 mm (9FGV0241 datasheet p14 recommended land: 0.25x0.55, inner 3.20 / outer 4.30, "
        "EP 2.45). EP paste 9x 0.66 (about 65%)", "VFQFPN NLG24P1 9FGV0241", 4.0, 6, 0.25, 0.55, 1.875, (2.45, 2.45),
        3, 0.66, 0.82, "Package_DFN_QFN.3dshapes/Texas_RGE0024H_VQFN-24-1EP_4x4mm_P0.5mm_EP2.7x2.7mm.step")
    qfn("Microchip_32QFN-5x5B_QFN-32-1EP_5x5mm_P0.5mm_EP3.3x3.3mm",
        "Microchip 32QFN-5x5B (USB3320 DS00001792E p64 outline, p65 land: X 0.24 / Y 0.69, GD 4.00, D2' 3.30; "
        "stencil Xs 0.23 / Ys 0.62, EP 3x3 0.80 openings)", "QFN-32 USB3320", 5.0, 8, 0.24, 0.69, 2.345, (3.3, 3.3),
        3, 0.80, 1.10, "Package_DFN_QFN.3dshapes/QFN-32-1EP_5x5mm_P0.5mm_EP3.3x3.3mm.step", pad_paste=(0.23, 0.62))
    qfn("onsemi_485DB_QFN-20-1EP_5x5mm_P0.65mm_EP3.3x3.3mm",
        "onsemi QFN20 5x5 case 485DB (ncv59744-d p11 soldering footprint: 20x 0.40x0.78 at 0.65, outer span 5.30, "
        "EP 3.30). EP paste 9x 0.90 (about 67%)", "QFN-20 485DB NCV59744", 5.0, 5, 0.40, 0.78, 2.26, (3.3, 3.3),
        3, 0.90, 1.10, "Package_DFN_QFN.3dshapes/QFN-20-1EP_5x5mm_P0.65mm_EP3.35x3.35mm.step", pitch=0.65)

    # onsemi DFN10 case 485C (NCV59748 p11 ordering -> p12 recommended mounting footprint), rows vertical
    f = FP("onsemi_485C_DFN-10-1EP_3x3mm_P0.5mm_EP1.9x2.64mm",
           "onsemi DFN10 3x3 case 485C (ncv59748-d p12 recommended footprint: 10x 0.30x0.55, outer span 3.30, "
           "EP 2.64x1.90). EP paste 4x 0.75x1.1 (about 66%)",
           "DFN-10 485C NCV59748", (-1.5, -1.5, 1.5, 1.5))
    for i in range(5):
        y = -1.0 + 0.5 * i
        f.rect(str(1 + i), -1.375, y, 0.55, 0.3, r=0.05)
        f.rect(str(10 - i), 1.375, y, 0.55, 0.3, r=0.05)
    f.rect("11", 0, 0, 1.9, 2.64, layers=("F.Cu", "F.Mask"))
    for x in (-0.475, 0.475):
        for y in (-0.66, 0.66):
            f.rect("", x, y, 0.75, 1.1, layers=("F.Paste",), r=0.05)
    f.model = (STOCK3D + "Package_SON.3dshapes/Microchip_USON-10-1EP_3x3mm_P0.5mm_EP1.8x2.5mm.step", (0, 0, 0), (0, 0, 0))
    f.emit()

    # Vishay PowerPAK SO-8L single, recommended minimum pad (sqj479ep p9, doc 63818); same origin as the KiCad stock
    # footprint (lead row x = -2.715, side tabs on x = 0)
    f = FP("Vishay_PowerPAK_SO-8L_Single_MinPad",
           "Vishay PowerPAK SO-8L single (SQJ479EP datasheet p9 recommended minimum pad: leads 0.41x0.82 at 1.27, "
           "drain 4.061x3.63 + 5.0x0.51 bar + 0.595x0.61 side tabs, 1.291 lead-to-drain gap). Drain paste 4x 1.5x1.65",
           "PowerPAK SO-8L SQJ479EP", (-3.075, -2.575, 3.075, 2.575))
    for i in range(4):
        f.rect(str(1 + i), -2.715, -1.905 + 1.27 * i, 0.82, 0.41, r=0.05)
    hw, tab = 4.061 / 2, 4.061 / 2 + 0.595
    f.poly("5", [(-1.015, -hw), (-0.305, -hw), (-0.305, -tab), (0.305, -tab), (0.305, -hw), (2.615, -hw),
                 (2.615, -2.5), (3.125, -2.5), (3.125, 2.5), (2.615, 2.5), (2.615, hw), (0.305, hw), (0.305, tab),
                 (-0.305, tab), (-0.305, hw), (-1.015, hw)], layers=("F.Cu", "F.Mask"))
    for x in (-0.1075, 1.7075):
        for y in (-1.0, 1.0):
            f.rect("", x, y, 1.5, 1.65, layers=("F.Paste",), r=0.05)
    f.model = (STOCK3D + "Package_SO.3dshapes/PowerPAK_SO-8L_Single.step", (0, 0, 0), (0, 0, 0))
    f.emit()

    # Vishay PowerPAK 8x8L dual (sqjq900e p9, doc 67489), top view: leads 1 G1, 2 S1, 3 S2, 4 G2 left to right at +y,
    # D1 tab left / D2 tab right at -y. No stock 3D model
    f = FP("Vishay_PowerPAK_8x8L_Dual",
           "Vishay PowerPAK 8x8L dual (SQJQ900E datasheet p9 pad pattern: leads 1.15x0.82 at 2.03, drain 3.05x4.09 "
           "+ 0.50 top bar to 8.00 + 1.07x0.85 side tabs to 8.25, 0.80 drain gap). Drain paste 4x 1.25x1.65 per tab (66%)",
           "PowerPAK 8x8L dual SQJQ900E", (-4.0, -4.05, 4.0, 4.05), pin1="bl")
    for i, x in enumerate((-3.045, -1.015, 1.015, 3.045)):
        f.rect(str(1 + i), x, 3.64, 1.15, 0.82, r=0.05)
    for num, s in (("5", -1), ("6", 1)):
        f.poly(num, [(s * 0.40, -4.05), (s * 4.00, -4.05), (s * 4.00, -3.55), (s * 3.45, -3.55), (s * 3.45, 0.44),
                     (s * 4.125, 0.44), (s * 4.125, 1.29), (s * 3.055, 1.29), (s * 3.055, 0.54), (s * 0.40, 0.54)],
               layers=("F.Cu", "F.Mask"))
        for dx in (-0.75, 0.75):
            for y in (-2.455, -0.555):
                f.rect("", s * 1.925 + dx, y, 1.25, 1.65, layers=("F.Paste",), r=0.05)
    f.emit()

    # Vishay WSL2726 (wsl2726 p2 solder pad a 5.71, b 2.69, c 0.89, d 0.89, w 7.62): current pads I1 / I2 with a
    # Kelvin sense pad S1 / S2 beyond the +y end of each. No stock 3D model
    f = FP("R_Vishay_WSL2726_Kelvin",
           "Vishay WSL2726 Power Metal Strip 6.9x6.6 mm, 4-pad Kelvin land (datasheet p2: current 2.69x5.71, w 7.62 "
           "outer; sense 0.89x0.89 after 0.89 gap). Body H 2.68-3.81 mm by value (3 mOhm 2.79 +-0.2)",
           "WSL2726 shunt Kelvin", (-3.45, -3.3, 3.45, 3.3))
    for num, sn, s in (("1", "3", -1), ("2", "4", 1)):
        f.rect(num, s * 2.465, -0.89, 2.69, 5.71)
        f.rect(sn, s * 2.465, 3.30, 0.89, 0.89)
    f.emit()

    f = FP("MicroCrystal_C7_SON-8_1.5x3.2mm_P0.9mm_MfrLand",
           "Micro Crystal C7 SON-8 1.5x3.2 mm (RV-3028-C7 datasheet p1 / App-Manual p107 recommended land: "
           "0.8x0.5, rows 0.4 apart, 2.0 span, 0.9 pitch)",
           "RV-3028-C7 C7 SON-8", (-0.75, -1.6, 0.75, 1.6))
    for i in range(4):
        y = -1.35 + 0.9 * i
        f.rect(str(1 + i), -0.6, y, 0.8, 0.5, r=0.05)
        f.rect(str(8 - i), 0.6, y, 0.8, 0.5, r=0.05)
    f.model = (STOCK3D + "Package_SON.3dshapes/MicroCrystal_C7_SON-8_1.5x3.2mm_P0.9mm.step", (0, 0, 0), (0, 0, 0))
    f.emit()

    f = FP("Oscillator_YXC_YSO110TR_3.2x2.5mm",
           "YXC YSO110TR 3225 oscillator (OT322524MJBA4SL datasheet p3 recommended land: 1.3x1.2, gaps 0.8 / 0.7). "
           "1 OE, 2 GND, 3 OUT, 4 VDD (p2)",
           "oscillator 3225 YXC OT3225", (-1.6, -1.25, 1.6, 1.25), pin1="bl")
    for n, x, y in (("1", -1.05, 0.95), ("2", 1.05, 0.95), ("3", 1.05, -0.95), ("4", -1.05, -0.95)):
        f.rect(n, x, y, 1.3, 1.2, r=0.05)
    f.model = (STOCK3D + "Oscillator.3dshapes/Oscillator_SMD_Abracon_ASE-4Pin_3.2x2.5mm.step", (0, 0, 0), (0, 0, 0))
    f.emit()

    f = FP("Oscillator_YXC_YSO110TR_2.0x1.6mm",
           "YXC YSO110TR 2016 oscillator (OT322524MJBA4SL datasheet p2 recommended land: 0.9x0.8, gaps 0.5 / 0.3; "
           "body 2.0x1.6x0.9 max). 1 OE, 2 GND, 3 OUT, 4 VDD (p2)",
           "oscillator 2016 YXC OT2016", (-1.0, -0.8, 1.0, 0.8), pin1="bl")
    for n, x, y in (("1", -0.7, 0.55), ("2", 0.7, 0.55), ("3", 0.7, -0.55), ("4", -0.7, -0.55)):
        f.rect(n, x, y, 0.9, 0.8, r=0.05)
    f.emit()

    tc2030_fence_pts = (
        (-3.35, -0.55), (-1.80, -1.75), (2.90, -1.75), (3.35, -1.30),
        (3.35, 1.30), (2.90, 1.75), (-1.80, 1.75), (-3.35, 0.55),
    )
    tc2030_fence = "".join(
        f'\t(fp_line (start {fmt(a[0])} {fmt(a[1])}) (end {fmt(b[0])} {fmt(b[1])})'
        f' (stroke (width 0.12) (type solid)) (layer "F.SilkS")'
        f' (uuid "{uuid.uuid5(NS, f"TC2030/fence/{i}")}"))\n'
        for i, (a, b) in enumerate(zip(tc2030_fence_pts, tc2030_fence_pts[1:] + tc2030_fence_pts[:1]))
    )
    stock_copy("Connector", "Tag-Connect_TC2030-IDC-NL_2x03_P1.27mm_Vertical",
               "Tag-Connect_TC2030-IDC-NL_2x03_P1.27mm_Vertical_Fence",
               "Pascal front silkscreen fence patterned after TC2050; fence stays inside the stock courtyard",
               [], extra_graphics=tc2030_fence)
    stock_copy("Connector", "Tag-Connect_TC2050-IDC-NL_2x05_P1.27mm_Vertical_with_bottom_clip",
               "Tag-Connect_TC2050-IDC-NL_2x05_P1.27mm_Vertical_with_bottom_clip_NoTracks",
               "TC2050-IDC-NL-FP note 1: no tracks or vias between the contact rows",
               [("(tracks allowed)", "(tracks not_allowed)")])
    stock_copy("Button_Switch_SMD", "SW_Push_1P1T-MP_NO_Horizontal_Alps_SKRTLAE010",
               "SW_Push_1P1T-MP_NO_Horizontal_Alps_SKRTLAE010_Keepout",
               "SKRTLAE010 p1 prohibited area of copper tracks as an F.Cu rule area",
               [], keepout=[(-1.0, 0.3), (1.0, 0.3), (1.0, 1.5), (-1.0, 1.5)])
    # SD-105314-100 rev H1 sheet 1: datum U peg (LAST CKT side) round 1.60 +0.05, other peg slot 1.75 +0.10 (across)
    # x 1.60 +0.05; pin holes 1.20 at 7.18 / 9.68 from the pegs already match the stock footprint
    stock_copy("Connector_Molex", "Molex_Nano-Fit_105314-xx04_2x02_P2.50mm_Horizontal",
               "Molex_Nano-Fit_105314-xx04_2x02_P2.50mm_Horizontal_SD105314",
               "SD-105314-100 H1 sheet 1 peg holes: datum U 1.625 round at pin 2/4 side, 1.625x1.80 slot at pin 1/3 side",
               [("(pad \"\" np_thru_hole circle\n\t\t(at 9.68 0)\n\t\t(size 1.7 1.7)\n\t\t(drill 1.7)",
                 "(pad \"\" np_thru_hole oval\n\t\t(at 9.68 0)\n\t\t(size 1.625 1.8)\n\t\t(drill oval 1.625 1.8)"),
                ("(pad \"\" np_thru_hole circle\n\t\t(at 9.68 2.5)\n\t\t(size 1.7 1.7)\n\t\t(drill 1.7)",
                 "(pad \"\" np_thru_hole circle\n\t\t(at 9.68 2.5)\n\t\t(size 1.625 1.625)\n\t\t(drill 1.625)")])
    testpoint_pad()
    return rep


def testpoint_pad():
    """Ø0.50 mm round probe pad. Mask opening 0.60 mm. No silk ring, no paste, not in BOM."""
    name = "TestPoint_Pad_D0.5mm"
    body = f'''(footprint "{name}"
	(version 20260206)
	(generator "pascal_gen")
	(generator_version "10.0")
	(layer "F.Cu")
	(descr "SMD circular test point, copper diameter 0.50 mm, mask opening 0.60 mm")
	(tags "test point SMD pad")
	(property "Reference" "REF**"
		(at 0 -1.15 0)
		(layer "F.SilkS")
		(uuid "{uuid.uuid5(NS, name + "/ref")}")
		(effects (font (size 0.6 0.6) (thickness 0.09)))
	)
	(property "Value" "{name}"
		(at 0 1.2 0)
		(layer "F.Fab")
		(uuid "{uuid.uuid5(NS, name + "/val")}")
		(effects (font (size 0.5 0.5) (thickness 0.08)))
	)
	(property "Datasheet" ""
		(at 0 0 0)
		(unlocked yes)
		(layer "F.Fab")
		(hide yes)
		(uuid "{uuid.uuid5(NS, name + "/ds")}")
		(effects (font (size 1.27 1.27) (thickness 0.15)))
	)
	(property "Description" ""
		(at 0 0 0)
		(unlocked yes)
		(layer "F.Fab")
		(hide yes)
		(uuid "{uuid.uuid5(NS, name + "/desc")}")
		(effects (font (size 1.27 1.27) (thickness 0.15)))
	)
	(attr exclude_from_pos_files exclude_from_bom)
	(duplicate_pad_numbers_are_jumpers no)
	(fp_circle
		(center 0 0)
		(end 0.75 0)
		(stroke (width 0.05) (type solid))
		(fill no)
		(layer "F.CrtYd")
		(uuid "{uuid.uuid5(NS, name + "/crt")}")
	)
	(fp_text user "${{REFERENCE}}"
		(at 0 0 0)
		(layer "F.Fab")
		(uuid "{uuid.uuid5(NS, name + "/fab")}")
		(effects (font (size 0.4 0.4) (thickness 0.06)))
	)
	(pad "1" smd circle
		(at 0 0)
		(size 0.5 0.5)
		(layers "F.Cu" "F.Mask")
		(solder_mask_margin 0.05)
		(uuid "{uuid.uuid5(NS, name + "/pad")}")
	)
	(embedded_fonts no)
)
'''
    os.makedirs(FP_OUT, exist_ok=True)
    with open(os.path.join(FP_OUT, name + ".kicad_mod"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(body)


def stock_copy(lib, src, dst, note, subs, keepout=None, extra_graphics=""):
    with open(os.path.join(KICAD_FP, lib + ".pretty", src + ".kicad_mod"), encoding="utf-8") as fh:
        txt = fh.read()
    txt = txt.replace(f'(footprint "{src}"', f'(footprint "{dst}"', 1)
    txt = re.sub(r'\(descr "([^"]*)"\)', lambda m: f'(descr "{m.group(1)}. Pascal copy: {note}")', txt, count=1)
    txt = re.sub(r'\(property "Value" "[^"]*"', f'(property "Value" "{dst}"', txt, count=1)
    for a, b in subs:
        if a not in txt:
            raise ValueError(f"{src}: {a} not found")
        txt = txt.replace(a, b)
    txt = re.sub(r'\(model "([^"]*)"', lambda m: f'(model {q(model_path(m.group(1), dst))}', txt)
    if extra_graphics:
        i = txt.rindex("\t(embedded_fonts")
        txt = txt[:i] + extra_graphics + txt[i:]
    if keepout:
        p = " ".join(f"(xy {fmt(x)} {fmt(y)})" for x, y in keepout)
        zone = (f'\t(zone (layer "F.Cu") (uuid "{uuid.uuid5(NS, dst + "/keepout")}") (hatch full 0.5) '
                f'(connect_pads (clearance 0)) (min_thickness 0.25) (keepout (tracks not_allowed) (vias not_allowed) '
                f'(pads allowed) (copperpour not_allowed) (footprints allowed)) (placement (enabled no) (sheetname "")) '
                f'(fill (thermal_gap 0.5) (thermal_bridge_width 0.5) (island_removal_mode 0)) (polygon (pts {p})))\n')
        i = txt.rindex("\t(embedded_fonts")
        txt = txt[:i] + zone + txt[i:]
    with open(os.path.join(FP_OUT, dst + ".kicad_mod"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(txt)


# --------------------------------------------------------------------------- main

def main():
    syms = all_symbols()
    with open(SYM_OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write('(kicad_symbol_lib\n\t(version 20251024)\n\t(generator "pascal_gen")\n\t(generator_version "10.0")\n')
        for s in syms:
            f.write(sym_text(s) + "\n")
        f.write(")\n")
    for s in syms:
        print(f"sym {s['name']:<22} units {len(s['units']):>2} pins {pin_count(s)}")
    rep = footprints()
    print("bga balls", rep)
    print("footprints", len([x for x in os.listdir(FP_OUT) if x.endswith('.kicad_mod')]))


if __name__ == "__main__":
    main()

