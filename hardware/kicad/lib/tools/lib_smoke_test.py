"""Place every unit of every pascal.kicad_sym symbol on one scratch sheet and run ERC.

Nothing is wired, so the EXPECTED violation types below always appear.
Anything else (pin_to_pin between stacked pins, duplicate pins, library
issues) points at a symbol bug.  The scratch project goes to --out (keep it
off C:), never into the repo.

    py -3 lib_smoke_test.py --out D:\\pascal-build\\kicad-check\\erc
"""
import argparse
import collections
import json
import os
import re
import subprocess
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, ".."))
CLI = r"D:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
NS = uuid.UUID("0b8f7d0e-4b6c-4f2a-9d55-3c1f0a7e9b21")
# Unwired sheet without a .kicad_pro: unconnected / undriven pins and "library
# 'pascal' not in current configuration" are inherent to the test setup.
EXPECTED = ("pin_not_connected", "pin_not_driven", "power_pin_not_driven", "lib_symbol_issues")


def blocks(text):
    """Top-level (symbol ...) blocks of a .kicad_sym, by bracket matching."""
    out = []
    i = text.find("(symbol ")
    while i >= 0:
        depth, j = 0, i
        while True:
            c = text[j]
            if c == '"':
                j = text.index('"', j + 1)
                while text[j - 1] == "\\":
                    j = text.index('"', j + 1)
            elif c == "(":
                depth += 1
            elif c == ")":
                depth -= 1
                if depth == 0:
                    break
            j += 1
        out.append(text[i:j + 1])
        i = text.find("(symbol ", j)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    text = open(os.path.join(LIB, "pascal.kicad_sym"), encoding="utf-8").read()
    syms = blocks(text[text.index("(symbol "):])
    root = str(uuid.uuid5(NS, "root"))
    lib_syms, inst = [], []
    x, y, col_w = 50.8, 50.8, 0.0
    ref = 0
    for b in syms:
        name = re.match(r'\(symbol "([^"]+)"', b).group(1)
        lib_syms.append(b.replace(f'(symbol "{name}"', f'(symbol "pascal:{name}"', 1))
        nunits = len(set(re.findall(rf'\(symbol "{re.escape(name)}_(\d+)_1"', b)))
        ref += 1
        for u in range(1, nunits + 1):
            unit = re.search(rf'\(symbol "{re.escape(name)}_{u}_1"(.*?)\n\t\t\)', b, re.S).group(1)
            ys = [float(v) for v in re.findall(r"\(at [-\d.]+ ([-\d.]+) \d+\)", unit)]
            xs = [float(v) for v in re.findall(r"\(at ([-\d.]+) [-\d.]+ \d+\)", unit)]
            h = (max(ys) - min(ys)) + 20.32
            w = (max(xs) - min(xs)) + 25.4
            if y + h > 1100:
                x += col_w
                y, col_w = 50.8, 0.0
            uid = str(uuid.uuid5(NS, f"{name}/{u}"))
            yy = round((y - min(ys) + 10.16) / 2.54) * 2.54
            xx = round((x - min(xs)) / 2.54) * 2.54
            inst.append(
                f'\t(symbol (lib_id "pascal:{name}") (at {xx:.2f} {yy:.2f} 0) (unit {u})'
                f' (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (uuid "{uid}")'
                f' (property "Reference" "U{ref}" (at {xx:.2f} {yy - 5:.2f} 0) (effects (font (size 1.27 1.27))))'
                f' (property "Value" "{name}" (at {xx:.2f} {yy + 5:.2f} 0) (effects (font (size 1.27 1.27))))'
                f' (instances (project "erc_smoke" (path "/{root}" (reference "U{ref}") (unit {u})))))'
            )
            y += h
            col_w = max(col_w, w)
    sch = ["(kicad_sch", "\t(version 20250610)", '\t(generator "eeschema")', '\t(generator_version "10.0")',
           f'\t(uuid "{root}")', '\t(paper "User" 2400 1200)', "\t(lib_symbols"]
    sch += ["\t\t" + s for s in lib_syms]
    sch.append("\t)")
    sch += inst
    sch += ['\t(sheet_instances (path "/" (page "1")))', "\t(embedded_fonts no)", ")"]
    path = os.path.join(a.out, "erc_smoke.kicad_sch")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(sch) + "\n")
    with open(os.path.join(a.out, "sym-lib-table"), "w", encoding="utf-8") as f:
        f.write('(sym_lib_table\n\t(version 7)\n\t(lib (name "pascal")(type "KiCad")(uri "%s")(options "")(descr ""))\n)\n'
                % os.path.join(LIB, "pascal.kicad_sym").replace("\\", "/"))
    rpt = os.path.join(a.out, "erc.json")
    subprocess.run([CLI, "sch", "erc", "--format", "json", "--severity-all", "-o", rpt, path], check=False)
    data = json.load(open(rpt, encoding="utf-8"))
    cnt = collections.Counter()
    other = []
    for sheet in data.get("sheets", []):
        for v in sheet.get("violations", []):
            cnt[v["type"]] += 1
            if v["type"] not in EXPECTED:
                other.append((v["type"], v["description"], [i.get("description") for i in v.get("items", [])][:2]))
    print("instances", len(inst), "symbols", len(syms))
    for k, n in cnt.most_common():
        print(f"  {k}: {n}")
    for o in other[:40]:
        print("  !", o)


if __name__ == "__main__":
    main()
