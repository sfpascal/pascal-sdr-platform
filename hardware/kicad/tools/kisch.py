"""Minimal KiCad 10 schematic writer (S-expression text)."""
import os
import tempfile
import re
import time
import uuid

NS = uuid.UUID("6f1c2a52-6a0e-4b7e-9d1a-0b5c1d2e3f40")
KICAD = os.environ.get("KICAD10_SYMBOL_DIR", r"D:\Program Files\KiCad\10.0\share\kicad\symbols")
PASCAL_LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib", "pascal.kicad_sym")

# 官方符号的引脚电气类型与本板方向不符时，在嵌入副本里改（只改类型，不改脚位 / 图形）。
# Bus_M.2_Socket_M 按主机侧建模，REFCLK 为 output；本板由 9FGV0241 DIF1 驱动，座子只是转接。
PIN_RETYPE = {
    "Connector:Bus_M.2_Socket_M": {"53": "passive", "55": "passive"},
}


def uid(*parts):
    return str(uuid.uuid5(NS, "/".join(str(p) for p in parts)))


def q(s):
    return '"' + str(s).replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


def f(v):
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def font(size=1.27, bold=False, italic=False):
    extra = (" (bold yes)" if bold else "") + (" (italic yes)" if italic else "")
    return f"(font (size {f(size)} {f(size)}){extra})"


class Sheet:
    """One .kicad_sch file."""

    def __init__(self, key, title, paper="A3", comments=(), file_uuid=None):
        self.key = key
        self.uuid = file_uuid or uid("file", key)
        self.title = title
        self.paper = paper
        self.comments = list(comments)
        self.items = []
        self.lib_symbols = {}
        self.aliases = {}
        self.root_page = None
        self._n = 0

    def alias(self, name, members):
        self.aliases[name] = members

    def _u(self, *p):
        self._n += 1
        return uid(self.key, self._n, *p)

    # ---------- primitives ----------
    def text(self, s, x, y, size=1.27, bold=False, justify="left bottom"):
        self.items.append(
            f'\t(text {q(s)}\n\t\t(exclude_from_sim no)\n\t\t(at {f(x)} {f(y)} 0)\n'
            f'\t\t(effects {font(size, bold)} (justify {justify}))\n\t\t(uuid {q(self._u("t"))})\n\t)')

    def wire(self, pts):
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            self.items.append(f'\t(wire (pts (xy {f(x1)} {f(y1)}) (xy {f(x2)} {f(y2)}))'
                              f' (stroke (width 0) (type default)) (uuid {q(self._u("w"))}))')

    def bus(self, pts):
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            self.items.append(f'\t(bus (pts (xy {f(x1)} {f(y1)}) (xy {f(x2)} {f(y2)}))'
                              f' (stroke (width 0) (type default)) (uuid {q(self._u("b"))}))')

    def junction(self, x, y):
        self.items.append(f'\t(junction (at {f(x)} {f(y)}) (diameter 0) (color 0 0 0 0) (uuid {q(self._u("j"))}))')

    def no_connect(self, x, y):
        self.items.append(f'\t(no_connect (at {f(x)} {f(y)}) (uuid {q(self._u("nc"))}))')

    def bus_entry(self, x, y, dx=2.54, dy=2.54):
        self.items.append(
            f'\t(bus_entry (at {f(x)} {f(y)}) (size {f(dx)} {f(dy)}) (stroke (width 0) (type default)) (uuid {q(self._u("be"))}))')

    def label(self, name, x, y, angle=0):
        just = "left bottom" if angle in (0, 90) else "right bottom"
        self.items.append(
            f'\t(label {q(name)} (at {f(x)} {f(y)} {angle}) (effects {font()} (justify {just})) (uuid {q(self._u("l"))}))')

    def hlabel(self, name, x, y, shape="bidirectional", angle=0):
        just = "left" if angle == 0 else "right"
        self.items.append(
            f'\t(hierarchical_label {q(name)} (shape {shape}) (at {f(x)} {f(y)} {angle})'
            f' (effects {font()} (justify {just})) (uuid {q(self._u("h"))}))')

    def glabel(self, name, x, y, shape="bidirectional", angle=0):
        just = "left" if angle == 0 else "right"
        self.items.append(
            f'\t(global_label {q(name)} (shape {shape}) (at {f(x)} {f(y)} {angle})'
            f' (effects {font()} (justify {just})) (uuid {q(self._u("g"))}))')

    def rect(self, x1, y1, x2, y2, width=0.254, dash="solid"):
        self.items.append(
            f'\t(rectangle (start {f(x1)} {f(y1)}) (end {f(x2)} {f(y2)}) (stroke (width {f(width)}) (type {dash}))'
            f' (fill (type none)) (uuid {q(self._u("r"))}))')

    def sheet(self, x, y, w, h, name, file, pins, inst_path, page, fill=None, sheet_uuid=None):
        """pins: list of (name, shape, side 'L'/'R', y_offset)."""
        su = sheet_uuid or uid("sheet", self.key, name)
        lines = [f'\t(sheet\n\t\t(at {f(x)} {f(y)})\n\t\t(size {f(w)} {f(h)})',
                 '\t\t(exclude_from_sim no)\n\t\t(in_bom yes)\n\t\t(on_board yes)\n\t\t(dnp no)\n\t\t(fields_autoplaced yes)',
                 '\t\t(stroke (width 0.1524) (type solid))',
                 f'\t\t(fill (color {fill or "0 0 0 0.0000"}))',
                 f'\t\t(uuid {q(su)})',
                 f'\t\t(property "Sheetname" {q(name)} (at {f(x)} {f(y - 0.7116)} 0)'
                 f' (effects {font(1.8, bold=True)} (justify left bottom)))',
                 f'\t\t(property "Sheetfile" {q(file)} (at {f(x)} {f(y + h + 0.5846)} 0)'
                 f' (effects {font()} (justify left top) (hide yes)))']
        for pn, shape, side, oy in pins:
            px, ang, just = (x, 180, "left") if side == "L" else (x + w, 0, "right")
            lines.append(f'\t\t(pin {q(pn)} {shape} (at {f(px)} {f(y + oy)} {ang})'
                         f' (uuid {q(uid("pin", su, pn))}) (effects {font()} (justify {just})))')
        lines.append(f'\t\t(instances (project "pascal-sdr-min" (path {q(inst_path)} (page {q(page)}))))')
        lines.append('\t)')
        self.items.append("\n".join(lines))
        return su

    # ---------- symbols ----------
    def add_lib_symbol(self, lib_id):
        if lib_id in self.lib_symbols:
            return
        lib, name = lib_id.split(":", 1)
        path = PASCAL_LIB if lib == "pascal" else f"{KICAD}\\{lib}.kicad_sym"
        text = extract_symbol(path, name, lib)
        for num, typ in PIN_RETYPE.get(lib_id, {}).items():
            text, n = re.subn(r'\(pin \w+ ((?:(?!\(pin ).)*?\(number "%s")' % re.escape(num),
                              lambda m: "(pin " + typ + " " + m.group(1), text, count=1, flags=re.S)
            if n != 1:
                raise RuntimeError(f"{lib_id} pin {num} not found for retype")
        self.lib_symbols[lib_id] = text

    def symbol(self, lib_id, x, y, ref, value, inst_path, unit=1, angle=0, footprint="", fields=None,
               mirror=None, pin_numbers=(), ref_at=None, val_at=None, hide_ref=False, hide_val=False,
               dnp=False, power=False):
        """ref_at / val_at: (x, y, justify) for the Reference / Value text."""
        self.add_lib_symbol(lib_id)
        # 符号 UUID 只由页 + 位号 + unit 决定：页内增删导线 / 文字不得改变 PCB 封装的关联
        self._n += 1
        su = uid(self.key, "sym", ref, unit)
        mir = f" (mirror {mirror})" if mirror else ""
        ra = ref_at or (x + 2.54, y - 2.54, None)
        va = val_at or (x + 2.54, y + 2.54, None)
        props = [("Reference", ref, ra, hide_ref), ("Value", value, va, hide_val),
                 ("Footprint", footprint, (x, y, None), True), ("Datasheet", "", (x, y, None), True)]
        board = "no" if power else "yes"
        out = [f'\t(symbol\n\t\t(lib_id {q(lib_id)})\n\t\t(at {f(x)} {f(y)} {angle}){mir}\n\t\t(unit {unit})',
               f'\t\t(exclude_from_sim no)\n\t\t(in_bom {board})\n\t\t(on_board {board})\n\t\t(dnp {"yes" if dnp else "no"})',
               f'\t\t(uuid {q(su)})']
        for k, v, (px, py, just), hide in props:
            h = " (hide yes)" if hide else ""
            j = f" (justify {just})" if just else ""
            out.append(f'\t\t(property {q(k)} {q(v)} (at {f(px)} {f(py)} {angle % 180}) (effects {font()}{j}{h}))')
        for k, v in (fields or {}).items():
            out.append(f'\t\t(property {q(k)} {q(v)} (at {f(x)} {f(y)} 0) (effects {font()} (hide yes)))')
        for pn in pin_numbers:
            out.append(f'\t\t(pin {q(pn)} (uuid {q(uid(su, "p", pn))}))')
        out.append(f'\t\t(instances (project "pascal-sdr-min" (path {q(inst_path)} (reference {q(ref)}) (unit {unit}))))')
        out.append('\t)')
        self.items.append("\n".join(out))

    # ---------- output ----------
    def render(self, date="2026-10-09", rev="A0"):
        tb = [f'\t\t(title {q(self.title)})', f'\t\t(date {q(date)})', f'\t\t(rev {q(rev)})',
              '\t\t(company "Pascal SDR")']
        for i, c in enumerate(self.comments[:9], 1):
            tb.append(f'\t\t(comment {i} {q(c)})')
        libs = "\n".join(self.lib_symbols.values())
        body = "\n".join(self.items)
        paper = self._fit_paper(body)
        return ("(kicad_sch\n\t(version 20260306)\n\t(generator \"eeschema\")\n\t(generator_version \"10.0\")\n"
                f"\t(uuid {q(self.uuid)})\n\t(paper {paper})\n\t(title_block\n" + "\n".join(tb) + "\n\t)\n"
                f"\t(lib_symbols\n{libs}\n\t)\n{body}\n" + self._tail() + "\t(embedded_fonts no)\n)\n")

    PAPERS = (("A3", 420, 297), ("A3", 297, 420), ("A2", 594, 420), ("A2", 420, 594),
              ("A1", 841, 594), ("A1", 594, 841), ("A0", 1189, 841), ("A0", 841, 1189))

    def _fit_paper(self, body):
        """Smallest paper (not below the requested one, landscape before portrait) holding all
        placed items; bottom margin clears the title block. Returns the (paper ...) argument text."""
        xs, ys = [0.0], [0.0]
        for m in re.finditer(r"\((?:at|xy|start|end) (-?[\d.]+) (-?[\d.]+)", body):
            xs.append(float(m.group(1)))
            ys.append(float(m.group(2)))
        need_w, need_h = max(xs) + 20, max(ys) + 45
        names = [p[0] for p in self.PAPERS]
        start = names.index(self.paper) if self.paper in names else 0
        for name, w, h in self.PAPERS[start:]:
            if need_w <= w and need_h <= h:
                return q(name) + (" portrait" if h > w else "")
        return q(self.PAPERS[-1][0])

    def _tail(self):
        # KiCad 10 keeps bus aliases in the project file (schematic.bus_aliases) and drops them from sheets
        out = ""
        if self.root_page is not None:
            out += f'\t(sheet_instances (path "/" (page {q(self.root_page)})))\n'
        return out

    def write(self, path, **kw):
        text = self.render(**kw)
        # Atomic replace. open(..., "w") truncates first; if KiCad reloads a sheet
        # mid-write it reports: cannot load entire schematic / hierarchical sheets.
        path = os.path.abspath(path)
        directory = os.path.dirname(path) or "."
        tmp = None
        for attempt in range(20):
            try:
                fd, tmp = tempfile.mkstemp(prefix=".kisch-", suffix=".tmp", dir=directory)
                with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
                    f.write(text)
                os.replace(tmp, path)
                tmp = None
                return
            except OSError:
                if tmp and os.path.exists(tmp):
                    try:
                        os.remove(tmp)
                    except OSError:
                        pass
                    tmp = None
                if attempt == 19:
                    raise
                time.sleep(0.75)


def _block(text, start):
    depth = 0
    i = start
    in_str = False
    while i < len(text):
        c = text[i]
        if in_str:
            if c == "\\":
                i += 1
            elif c == '"':
                in_str = False
        elif c == '"':
            in_str = True
        elif c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                return text[start:i + 1]
        i += 1
    raise ValueError("unbalanced")


_cache = {}


def extract_symbol(path, name, lib):
    if path not in _cache:
        _cache[path] = open(path, encoding="utf-8").read()
    t = _cache[path]
    m = re.search(r'\n\t\(symbol "' + re.escape(name) + r'"', t)
    if not m:
        raise KeyError(f"{lib}:{name}")
    blk = _block(t, m.start() + 2)
    ext = re.search(r'\(extends "([^"]+)"\)', blk)
    if ext:
        blk = _flatten(t, blk, name, ext.group(1))
    blk = blk.replace(f'(symbol "{name}"', f'(symbol {q(lib + ":" + name)}', 1)
    return "\t\t" + blk.replace("\n", "\n\t")


def _props(blk):
    out, i = [], 0
    while True:
        j = blk.find("(property ", i)
        if j < 0:
            return out
        p = _block(blk, j)
        out.append(p)
        i = j + len(p)


def _flatten(text, child, name, parent):
    """Inline an (extends) symbol: parent graphics/pins + child properties."""
    m = re.search(r'\n\t\(symbol "' + re.escape(parent) + r'"', text)
    pblk = _block(text, m.start() + 2)
    if re.search(r'\(extends "', pblk):
        pblk = _flatten(text, pblk, parent, re.search(r'\(extends "([^"]+)"\)', pblk).group(1))
    for p in _props(pblk):
        pblk = pblk.replace(p, "", 1)
    pblk = re.sub(r'\(symbol "' + re.escape(parent) + r'_(\d+_\d+)"', lambda mm: f'(symbol "{name}_{mm.group(1)}"', pblk)
    pblk = pblk.replace(f'(symbol "{parent}"', f'(symbol "{name}"', 1)
    head = pblk.index("\n")
    return pblk[:head] + "\n\t\t" + "\n\t\t".join(_props(child)) + pblk[head:]
