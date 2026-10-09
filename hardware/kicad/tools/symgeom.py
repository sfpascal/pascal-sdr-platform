"""Pin geometry of KiCad library symbols (for placing parts and attaching wires in generated pages)."""
import math
import re
import sys

import kisch

_PIN = re.compile(r'\(pin (\w+) (\w+)\s*\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)\s*\(length ([-\d.]+)\)'
                  r'(?:(?!\(pin ).)*?\(name "([^"]*)"(?:(?!\(pin ).)*?\(number "([^"]*)"', re.S)
_UNIT = re.compile(r'\(symbol "[^"]*?_(\d+)_(\d+)"')


def pins(lib_id):
    """[(number, name, etype, unit, x, y, angle, length)] in library coordinates (y up)."""
    lib, name = lib_id.split(":", 1)
    blk = kisch.extract_symbol(kisch.PASCAL_LIB if lib == "pascal" else f"{kisch.KICAD}\\{lib}.kicad_sym", name, lib)
    out = []
    # split into unit sub-symbols so each pin knows its unit
    for m in re.finditer(r'\(symbol "[^"]*?_(\d+)_(\d+)"', blk):
        unit = int(m.group(1))
        sub = kisch._block(blk, m.start())
        for p in _PIN.finditer(sub):
            etype, _shape, x, y, ang, ln, pname, num = p.groups()
            out.append((num, pname, etype, unit, float(x), float(y), float(ang or 0), float(ln)))
    return out


_RECT = re.compile(r'\(rectangle\s*\(start ([-\d.]+) ([-\d.]+)\)\s*\(end ([-\d.]+) ([-\d.]+)\)')
_TEXT = re.compile(r'\(text "[^"]*"\s*\(at ([-\d.]+) ([-\d.]+)[^)]*\)\s*\(effects\s*\(font\s*\(size ([-\d.]+)')


def graphics(lib_id):
    """[(unit, x, y)] library points bounding body rectangles and graphic text (text grown upward by its size)."""
    lib, name = lib_id.split(":", 1)
    blk = kisch.extract_symbol(kisch.PASCAL_LIB if lib == "pascal" else f"{kisch.KICAD}\\{lib}.kicad_sym", name, lib)
    out = []
    for m in re.finditer(r'\(symbol "[^"]*?_(\d+)_(\d+)"', blk):
        unit = int(m.group(1))
        sub = kisch._block(blk, m.start())
        for r in _RECT.finditer(sub):
            x1, y1, x2, y2 = map(float, r.groups())
            out += [(unit, x1, y1), (unit, x2, y2)]
        for t in _TEXT.finditer(sub):
            x, y, sz = map(float, t.groups())
            out += [(unit, x, y), (unit, x, y + sz)]
    return out


def place(px, py, sx, sy, angle=0, mirror=None):
    """Library point -> sheet point for a symbol at (sx, sy) with rotation (deg, CCW in lib) and mirror."""
    x, y = px, -py
    if mirror == "x":
        y = -y
    elif mirror == "y":
        x = -x
    a = math.radians(-angle)
    rx = x * math.cos(a) - y * math.sin(a)
    ry = x * math.sin(a) + y * math.cos(a)
    return round(sx + rx, 4), round(sy + ry, 4)


if __name__ == "__main__":
    for lid in sys.argv[1:]:
        print("==", lid)
        for num, nm, et, u, x, y, a, ln in sorted(pins(lid), key=lambda t: (t[3], t[4], -t[5])):
            print(f"  u{u} {num:>4} {nm:<22} {et:<14} ({x:7.2f},{y:7.2f}) {a:5.0f} L{ln}")
