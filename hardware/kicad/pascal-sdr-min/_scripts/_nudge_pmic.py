"""Nudge U0210 and U0306 to clear courtyard overlaps on layout2."""
import re
from pathlib import Path

LY2 = Path(r"C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform\hardware\kicad\pascal-sdr-min\pascal-sdr-min-layout2.kicad_pcb")
NUDGE = {
    "U0210": (86.000, 164.000, 180.0),  # right of U0206, clear of J1301
    "U0306": (128.500, 138.500, 180.0),  # clear of J1302 top-left corner
}

text = LY2.read_text(encoding="utf-8", errors="replace")
i = 0
parts = []
last = 0
changed = []
while True:
    m = re.search(r'\(footprint\s+"([^"]+)"', text[i:])
    if not m:
        break
    start = i + m.start()
    depth = 0
    j = start
    while j < len(text):
        if text[j] == "(":
            depth += 1
        elif text[j] == ")":
            depth -= 1
            if depth == 0:
                j += 1
                break
        j += 1
    block = text[start:j]
    rm = re.search(r'\(property\s+"Reference"\s+"([^"]+)"', block)
    ref = rm.group(1) if rm else ""
    if ref in NUDGE:
        x, y, rot = NUDGE[ref]
        at_str = f"(at {x:.3f} {y:.3f} {rot:g})"
        new_block, n = re.subn(r"\(at\s+[-\d.]+\s+[-\d.]+(?:\s+[-\d.]+)?\)", at_str, block, count=1)
        if n != 1:
            raise SystemExit(f"at replace failed for {ref}")
        block = new_block
        changed.append((ref, x, y, rot))
    parts.append(text[last:start])
    parts.append(block)
    last = j
    i = j
parts.append(text[last:])
LY2.write_text("".join(parts), encoding="utf-8", newline="\n")
print("nudged", changed)
