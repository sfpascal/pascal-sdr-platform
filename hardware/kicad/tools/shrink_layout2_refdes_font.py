#!/usr/bin/env python3
"""Shrink all Reference/Value property fonts on a KiCad PCB (layout overlay text)."""
import re, pathlib, shutil, datetime, sys

pcb = pathlib.Path(sys.argv[1])
H = float(sys.argv[2]) if len(sys.argv) > 2 else 0.6
W = float(sys.argv[3]) if len(sys.argv) > 3 else 0.6
T = float(sys.argv[4]) if len(sys.argv) > 4 else 0.09

text = pcb.read_text(encoding='utf-8')
prop_block = re.compile(
    r'\(property\s+"(Reference|Value)"\s+"([^"]*)"([\s\S]*?)(?=\n\t\t\(property|\n\t\t\(uuid|\n\t\t\(model|\n\t\))'
)
font_block = re.compile(
    r'\(font\s*\n?\s*\(size\s+[-\d.]+\s+[-\d.]+\)\s*(?:\n?\s*\(thickness\s+[-\d.]+\)\s*)?\n?\s*\)'
    r'|\(font\s+\(size\s+[-\d.]+\s+[-\d.]+\)(?:\s+\(thickness\s+[-\d.]+\))?\)'
)

parts = []
last = 0
changed = 0
for m in prop_block.finditer(text):
    body = m.group(3)
    fm2 = font_block.search(body)
    if not fm2:
        continue
    new_font = f'(font\n\t\t\t\t\t(size {H} {W})\n\t\t\t\t\t(thickness {T})\n\t\t\t\t)'
    new_body = body[:fm2.start()] + new_font + body[fm2.end():]
    parts.append(text[last:m.start(3)])
    parts.append(new_body)
    last = m.end(3)
    changed += 1

out = ''.join(parts) + text[last:]
bak = pcb.with_suffix(pcb.suffix + f'.bak-silk-size-{datetime.datetime.now().strftime("%Y%m%d-%H%M%S")}')
shutil.copy2(pcb, bak)
pcb.write_text(out, encoding='utf-8')
print(f'changed={changed} target={H}x{W} t={T}')
print('backup', bak)
print('wrote', pcb)
