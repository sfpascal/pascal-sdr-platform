"""Add No-Connect on RT* selftest probe pin 2; exclude from BOM/board.

Clears pin_not_connected ERC noise from hierarchy probe tokens.
Does not change real circuit connectivity. selftest.py still uses TEST_NET.

  python fix_rt_selftest_nc.py           # dry-run
  python fix_rt_selftest_nc.py --write
"""
from __future__ import annotations

import re
import sys
import uuid
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SCH_DIR = ROOT / "hardware/kicad/pascal-sdr-min"
R_HALF = 3.81


def nc_uuid(ref: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"pascal-rt-nc:{ref}"))


def patch_text(text: str) -> tuple[str, int, int]:
    n_nc = 0
    n_flag = 0
    positions: list[tuple[str, float, float]] = []
    out_lines: list[str] = []
    lines = text.splitlines(keepends=True)
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("\t(symbol") and i + 8 < len(lines):
            peek = "".join(lines[i : i + 12])
            if 'lib_id "Device:R"' in peek and '(property "Reference" "RT' in peek:
                j = i
                depth = 0
                sym: list[str] = []
                while j < len(lines):
                    sym.append(lines[j])
                    depth += lines[j].count("(") - lines[j].count(")")
                    j += 1
                    if depth == 0:
                        break
                block = "".join(sym)
                mref = re.search(r'\(property "Reference" "(RT[^"]+)"', block)
                mat = re.search(r"\(at ([-0-9.]+) ([-0-9.]+) \d+\)", block)
                if mref and mat:
                    ref = mref.group(1)
                    x, y = float(mat.group(1)), float(mat.group(2))
                    positions.append((ref, x, y))
                    if "(in_bom yes)" in block:
                        block = block.replace("(in_bom yes)", "(in_bom no)", 1)
                        n_flag += 1
                    if "(on_board yes)" in block:
                        block = block.replace("(on_board yes)", "(on_board no)", 1)
                        n_flag += 1
                    out_lines.append(block)
                    i = j
                    continue
        out_lines.append(line)
        i += 1

    text2 = "".join(out_lines)
    have = {
        (round(float(a), 2), round(float(b), 2))
        for a, b in re.findall(r"\(no_connect \(at ([-0-9.]+) ([-0-9.]+)\)", text2)
    }
    inserts: list[str] = []
    for ref, x, y in positions:
        px, py = round(x, 2), round(y + R_HALF, 2)
        if (px, py) in have:
            continue
        inserts.append(
            f'\t(no_connect (at {x:g} {y + R_HALF:g}) (uuid "{nc_uuid(ref)}"))\n'
        )
        n_nc += 1
        have.add((px, py))

    if inserts:
        # ONLY the schematic trailing token. "\t(embedded_fonts no)" is also a
        # substring of lib-symbol "\t\t\t(embedded_fonts no)"; replace(..., 1)
        # used to inject NCs into lib_symbols and break hierarchical load.
        marker = "\t(embedded_fonts no)\n)"
        idx = text2.rfind(marker)
        if idx >= 0:
            text2 = text2[:idx] + "".join(inserts) + text2[idx:]
        else:
            idx = text2.rfind("\t(embedded_fonts no)")
            if idx >= 0:
                text2 = text2[:idx] + "".join(inserts) + text2[idx:]
            else:
                text2 = text2.rstrip() + "\n" + "".join(inserts)
    return text2, n_nc, n_flag


def main() -> int:
    write = "--write" in sys.argv
    total_nc = total_flag = 0
    files = 0
    for path in sorted(SCH_DIR.glob("*.kicad_sch")):
        if path.name.startswith("_autosave") or path.name.startswith("~"):
            continue
        raw = path.read_text(encoding="utf-8")
        if "TEST_NET" not in raw:
            continue
        new, n_nc, n_flag = patch_text(raw)
        if n_nc or n_flag or new != raw:
            files += 1
            total_nc += n_nc
            total_flag += n_flag
            print(f"{path.name}: +nc {n_nc} flag-touches {n_flag}", flush=True)
            if write and new != raw:
                tmp = path.with_suffix(path.suffix + ".tmp")
                tmp.write_text(new, encoding="utf-8", newline="\n")
                os.replace(tmp, path)
    print(f"files {files} nc {total_nc} flag-touches {total_flag}", flush=True)
    if not write:
        print("dry-run", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
