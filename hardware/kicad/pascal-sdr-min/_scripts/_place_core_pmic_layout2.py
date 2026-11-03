"""Place MPSoC / LPDDR4 / ADRV9009 / power ICs onto layout2 from min topology."""
from __future__ import annotations
import re, uuid, shutil, json
from datetime import datetime
from pathlib import Path

ROOT = Path(r"C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform")
MIN = ROOT / "hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb"
LY2 = ROOT / "hardware/kicad/pascal-sdr-min/pascal-sdr-min-layout2.kicad_pcb"
BACKUP_DIR = Path(r"D:\pascal-build\pcb")
STAMP = datetime.now().strftime("%Y%m%d-%H%M%S")

DX, DY = -36.0, 0.5

# (min_x, min_y, rot, layer) — rot as stored on min; layer F.Cu/B.Cu
# U0210 nudged on layout2 to clear J1301 B2B
PLACES = {
    "U0501": (141.000, 145.400, -90.0, "F.Cu"),
    "U0701": (121.100, 149.600, 0.0, "F.Cu"),
    "U0901": (145.920, 119.500, 0.0, "F.Cu"),
    "U0101": (122.495, 180.745, 0.0, "F.Cu"),
    "U0102": (128.495, 181.495, 90.0, "F.Cu"),
    "U0201": (135.200, 173.550, 90.0, "B.Cu"),
    "U0203": (175.989, 177.043, 0.0, "F.Cu"),
    "U0204": (166.294, 159.850, 0.0, "F.Cu"),
    "U0205": (129.200, 174.500, 0.0, "F.Cu"),
    "U0206": (118.400, 162.000, 180.0, "B.Cu"),
    "U0207": (126.419, 186.851, 180.0, "B.Cu"),
    "U0208": (124.628, 172.612, 0.0, "F.Cu"),
    "U0209": (117.295, 169.029, 180.0, "B.Cu"),
    "U0210": (118.000, 163.500, 180.0, "B.Cu"),  # nudged +3.45 X vs min 114.55
    "U0211": (118.862, 165.295, 90.0, "F.Cu"),
    "U0301": (169.050, 144.500, 90.0, "F.Cu"),
    "U0302": (173.175, 148.845, 90.0, "F.Cu"),
    "U0303": (155.000, 175.000, 0.0, "F.Cu"),
    "U0304": (175.325, 158.495, 90.0, "F.Cu"),
    "U0305": (153.425, 128.795, 180.0, "B.Cu"),
    "U0306": (166.500, 140.000, 180.0, "B.Cu"),
    "U0307": (167.303, 166.675, 0.0, "F.Cu"),
    "U0308": (157.745, 145.195, 0.0, "F.Cu"),
    "U0309": (167.000, 152.300, 0.0, "F.Cu"),
    "U0310": (163.945, 145.195, 0.0, "F.Cu"),
    "U0311": (172.575, 141.245, 90.0, "F.Cu"),
    "U0312": (169.677, 134.867, 180.0, "B.Cu"),
}

LOCKED_USB_GPPO = {"J0101", "J0102", "J1001", "J1002", "J1003", "J1004", "J1005", "J1006", "J1101", "J1102"}


def extract_footprints(text: str, refs: set[str]) -> dict[str, str]:
    out = {}
    i = 0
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
        i = j
        rm = re.search(r'\(property\s+"Reference"\s+"([^"]+)"', block)
        if not rm:
            continue
        ref = rm.group(1)
        if ref in refs:
            out[ref] = block
    return out


def rewrite_uuid_tree(block: str) -> str:
    def repl(_m):
        return f'(uuid "{uuid.uuid4()}")'
    return re.sub(r'\(uuid\s+"[^"]+"\)', repl, block)


def set_at_and_layer(block: str, x: float, y: float, rot: float, layer: str) -> str:
    # footprint header: (footprint "..." [locked] (layer "...") (uuid ...) then (at ...)
    # Replace first (layer "...") after footprint name
    def layer_repl(m):
        return f'(layer "{layer}")'
    block = re.sub(r'\(layer\s+"[^"]+"\)', layer_repl, block, count=1)

    at_str = f"(at {x:.4f} {y:.4f}" + (f" {rot:g}" if abs(rot) > 1e-9 else "") + ")"
    # first (at ...) at footprint level — usually right after layer/uuid
    block = re.sub(r"\(at\s+[-\d.]+\s+[-\d.]+(?:\s+[-\d.]+)?\)", at_str, block, count=1)
    return block


def shrink_ref_silk(block: str) -> str:
    """Ensure Reference property font ~0.6 / 0.09 if present as effects font size."""
    # property Reference ... (effects (font (size A B) (thickness T))
    def fix_ref(m):
        chunk = m.group(0)
        chunk2 = re.sub(
            r'\(font\s*\(size\s+[-\d.]+\s+[-\d.]+\)\s*\(thickness\s+[-\d.]+\)',
            "(font (size 0.6 0.6) (thickness 0.09)",
            chunk,
            count=1,
        )
        return chunk2
    return re.sub(
        r'\(property\s+"Reference"\s+"[^"]+"\s*(?:(?!\)\s*\(property|\)$).)*?\)\s*\)',
        fix_ref,
        block,
        count=1,
        flags=re.S,
    )


def ensure_locked_flags(text: str) -> str:
    """Re-apply locked on USB/GPPO footprint headers if missing."""
    i = 0
    out = []
    last = 0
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
        if ref in LOCKED_USB_GPPO:
            # header until first (layer
            hm = re.match(r'(\(footprint\s+"[^"]+"\s*)(locked\s+)?(\(layer)', block)
            if hm and not hm.group(2):
                block = hm.group(1) + "locked " + hm.group(3) + block[hm.end():]
        out.append(text[last:start])
        out.append(block)
        last = j
        i = j
    out.append(text[last:])
    return "".join(out)


def main():
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    bak = BACKUP_DIR / f"pascal-sdr-min-layout2.before-core-pmic-place-{STAMP}.kicad_pcb"
    shutil.copy2(LY2, bak)
    print("backup", bak)

    ly2_text = LY2.read_text(encoding="utf-8", errors="replace")
    # delete orphan pro if any
    orphan = LY2.with_suffix(".kicad_pro")
    if orphan.name == "pascal-sdr-min-layout2.kicad_pro" and orphan.exists():
        orphan.unlink()
        print("deleted orphan", orphan)

    existing = set(re.findall(r'\(property\s+"Reference"\s+"([^"]+)"', ly2_text))
    need = [r for r in PLACES if r not in existing]
    skip = [r for r in PLACES if r in existing]
    print("need", len(need), "skip_existing", skip)

    min_text = MIN.read_text(encoding="utf-8", errors="replace")
    blocks = extract_footprints(min_text, set(need))
    missing = [r for r in need if r not in blocks]
    if missing:
        raise SystemExit(f"missing on min board: {missing}")

    placed = []
    new_blocks = []
    for ref in sorted(need, key=lambda r: (0 if r in ("U0501", "U0701", "U0901") else 1, r)):
        mx, my, rot, layer = PLACES[ref]
        x, y = mx + DX, my + DY
        # U0210 uses absolute nudge already encoded in PLACES min coords
        block = blocks[ref]
        block = rewrite_uuid_tree(block)
        block = set_at_and_layer(block, x, y, rot, layer)
        block = shrink_ref_silk(block)
        # strip path? keep path from schematic if present
        new_blocks.append(block)
        placed.append({"ref": ref, "x": round(x, 4), "y": round(y, 4), "rot": rot, "layer": layer,
                       "value": re.search(r'\(property\s+"Value"\s+"([^"]+)"', block).group(1)})
        print(f"place {ref:6s} ({x:8.3f},{y:8.3f}) r={rot:g} {layer}")

    # Insert before final closing paren of root
    # Find last ')' of file
    insert = "\n".join(new_blocks) + "\n"
    # strip trailing whitespace and ensure single closing
    body = ly2_text.rstrip()
    if not body.endswith(")"):
        raise SystemExit("layout2 does not end with )")
    # insert before final )
    new_text = body[:-1] + "\n" + insert + ")\n"
    new_text = ensure_locked_flags(new_text)

    LY2.write_text(new_text, encoding="utf-8", newline="\n")

    # verify refs present + USB/GPPO locked
    verify = LY2.read_text(encoding="utf-8", errors="replace")
    for ref in need:
        if f'(property "Reference" "{ref}"' not in verify:
            raise SystemExit(f"verify fail missing {ref}")
    # locked check
    i = 0
    locked_ok = []
    while True:
        m = re.search(r'\(footprint\s+"([^"]+)"', verify[i:])
        if not m:
            break
        start = i + m.start()
        depth = 0
        j = start
        while j < len(verify):
            if verify[j] == "(":
                depth += 1
            elif verify[j] == ")":
                depth -= 1
                if depth == 0:
                    j += 1
                    break
            j += 1
        block = verify[start:j]
        i = j
        rm = re.search(r'\(property\s+"Reference"\s+"([^"]+)"', block)
        if not rm:
            continue
        ref = rm.group(1)
        if ref in LOCKED_USB_GPPO:
            hdr = block[: block.find("(layer")]
            locked_ok.append((ref, "locked" in hdr))
    print("USB/GPPO locked:", locked_ok)

    # orphan pro again
    if orphan.exists():
        orphan.unlink()
        print("deleted orphan again", orphan)

    report = {
        "stamp": STAMP,
        "backup": str(bak),
        "transform": {"dx": DX, "dy": DY},
        "placed": placed,
        "count": len(placed),
        "usb_gppo_locked": locked_ok,
        "notes": "U0210 X nudged vs pure transform to clear J1301 B2B courtyard; copper still NO-GO; no routing",
    }
    out_json = BACKUP_DIR / f"layout2_core_pmic_place_{STAMP}.json"
    out_json.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("json", out_json)
    print("DONE placed", len(placed))


if __name__ == "__main__":
    main()
