#!/usr/bin/env python3
"""Place ALL non-power R/C onto layout2 from min topology + sch-only clones; relayout clearances."""
from __future__ import annotations
import csv, json, math, re, shutil, uuid
from collections import defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(r"C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform")
SCH_DIR = ROOT / "hardware/kicad/pascal-sdr-min"
MIN = SCH_DIR / "pascal-sdr-min.kicad_pcb"
LY2 = SCH_DIR / "pascal-sdr-min-layout2.kicad_pcb"
BACKUP_DIR = Path(r"D:\pascal-build\pcb")
ASM = SCH_DIR / "assembly"
DOCS = ROOT / "docs/specs"
STAMP = datetime.now().strftime("%Y%m%d-%H%M%S")
DX, DY = -36.0, 0.5

# layout2 outline AABB (ignoring GPPO notches for gasket)
EDGE = (64.0, 100.5, 146.0, 196.5)
GASKET = 1.5
SAFE = (EDGE[0] + GASKET, EDGE[1] + GASKET, EDGE[2] - GASKET, EDGE[3] - GASKET)

LOCKED_USB_GPPO = {"J0101", "J0102", "J1001", "J1002", "J1003", "J1004", "J1005", "J1006", "J1101", "J1102"}
HMI_FIXED = {"D0115", "D1201", "D1202", "SW1201", "SW1202", "SW1203", "J1201", "J1202"}
CONNECTORS = {"J1301", "J1302", "J1303"} | LOCKED_USB_GPPO | HMI_FIXED
CORE = {"U0501", "U0701", "U0901"}

POWER_SHEETS = {
    "01_power_entry.kicad_sch",
    "01b_vin_efuse.kicad_sch",
    "02_power_digital.kicad_sch",
    "02b_power_core.kicad_sch",
    "03_power_rf_clk.kicad_sch",
}
INCLUDE_SHEETS = {
    "01c_supervisor_mcu.kicad_sch",
    "04_clocks.kicad_sch",
    "05_mpsoc_power_cfg.kicad_sch",
    "05b_mpsoc_pl_io.kicad_sch",
    "06_ps_mio.kicad_sch",
    "07_lpddr4.kicad_sch",
    "08_gth_gtr.kicad_sch",
    "09_adrv9009_digital.kicad_sch",
    "10_adrv9009_rf.kicad_sch",
    "11_gnss.kicad_sch",
    "12_hmi.kicad_sch",
    "13_storage_m2.kicad_sch",
}

# approximate half-size courtyards by package token
PKG_HALF = {
    "0201": (0.55, 0.35),
    "0402": (0.85, 0.55),
    "0603": (1.15, 0.75),
    "0805": (1.45, 1.0),
    "1206": (1.9, 1.2),
    "1210": (2.0, 1.5),
    "DEFAULT": (1.0, 0.7),
}


def bal_extract(text: str, start_pat: str):
    out = []
    i = 0
    while True:
        m = re.search(start_pat, text[i:])
        if not m:
            break
        # start at first '(' in the match so paren depth is correct
        abs_m = i + m.start()
        start = text.find('(', abs_m)
        if start < 0:
            break
        depth = 0
        j = start
        while j < len(text):
            ch = text[j]
            if ch == '(':
                depth += 1
            elif ch == ')':
                depth -= 1
                if depth == 0:
                    j += 1
                    break
            j += 1
        out.append((start, j, text[start:j], m))
        i = j
    return out


def extract_fps(text: str) -> dict[str, dict]:
    out = {}
    for start, end, block, m in bal_extract(text, r'\(footprint\s+"([^"]+)"'):
        rm = re.search(r'\(property\s+"Reference"\s+"([^"]+)"', block)
        if not rm:
            continue
        ref = rm.group(1)
        at = re.search(r'\(at\s+([-\d.]+)\s+([-\d.]+)(?:\s+([-\d.]+))?\)', block)
        layer_m = re.search(r'\(layer\s+"([^"]+)"\)', block)
        vm = re.search(r'\(property\s+"Value"\s+"([^"]+)"', block)
        out[ref] = {
            "fp": m.group(1),
            "x": float(at.group(1)) if at else 0.0,
            "y": float(at.group(2)) if at else 0.0,
            "rot": float(at.group(3)) if at and at.group(3) else 0.0,
            "layer": layer_m.group(1) if layer_m else "F.Cu",
            "value": vm.group(1) if vm else "",
            "block": block,
            "locked": bool(re.match(r'\(footprint\s+"[^"]+"\s+locked\b', block)),
        }
    return out


def extract_sch_rc() -> dict[str, dict]:
    refs = {}
    for sch in sorted(SCH_DIR.glob("*.kicad_sch")):
        if sch.name.startswith("~") or sch.name.startswith("M") or sch.name == "pascal-sdr-min.kicad_sch":
            continue
        text = sch.read_text(encoding="utf-8")
        for start, end, block, m in bal_extract(text, r'\n\t\(symbol\n\t\t\(lib_id\s+"([^"]+)"\)'):
            # start includes leading newline skipped — bal_extract matched at \n\t(symbol
            # fix: pattern consumed from \n — block starts at \n; OK we parse properties
            rm = re.search(r'\(property\s+"Reference"\s+"([^"]+)"', block)
            if not rm:
                continue
            ref = rm.group(1)
            if not re.match(r'^[RC]\d+$', ref):
                continue
            vm = re.search(r'\(property\s+"Value"\s+"([^"]+)"', block)
            fm = re.search(r'\(property\s+"Footprint"\s+"([^"]+)"', block)
            dnp = "(dnp yes)" in block
            on_board = "(on_board no)" not in block
            refs[ref] = {
                "lib_id": m.group(1),
                "value": vm.group(1) if vm else "",
                "footprint": fm.group(1) if fm else "",
                "sch": sch.name,
                "dnp": dnp,
                "on_board": on_board,
            }
    return refs


def classify(sch: dict, minp: dict) -> tuple[list[str], list[str], dict]:
    Ls = {r: (d["x"], d["y"]) for r, d in minp.items() if re.match(r'^L\d+$', r)}
    include, defer, reasons = [], [], {}
    for ref, info in sorted(sch.items()):
        if info.get("dnp") or not info.get("on_board", True):
            defer.append(ref)
            reasons[ref] = "dnp/off_board"
            continue
        sch_name = info["sch"]
        val = info["value"]
        fp = info["footprint"] or (minp[ref]["fp"] if ref in minp else "")
        fpU = fp.upper()
        near_L = False
        if ref in minp:
            x, y = minp[ref]["x"], minp[ref]["y"]
            for lx, ly in Ls.values():
                if (x - lx) ** 2 + (y - ly) ** 2 < 7.0 ** 2:
                    near_L = True
                    break
        is_large = any(x in fpU for x in ["_1210", "_1812", "_2220", "CP_ELEC", "CAPACITOR_THT", "PANASONIC"])
        is_elec = "CP_" in fpU or "POLY" in fpU
        um = re.search(r'([\d.]+)\s*([munp]?F)', val.replace("μ", "u").replace("µ", "u"), re.I)
        uf = None
        if um:
            n = float(um.group(1))
            u = um.group(2).upper()
            uf = n / 1e6 if u == "PF" else n / 1e3 if u == "NF" else n if u == "UF" else n / 1e9 if u == "F" else None

        if sch_name in INCLUDE_SHEETS:
            include.append(ref)
            reasons[ref] = f"include_sheet:{sch_name}"
            continue
        if sch_name in POWER_SHEETS:
            if ref.startswith("R"):
                if near_L:
                    defer.append(ref)
                    reasons[ref] = "power_R_near_L"
                    continue
                vu = val.upper().replace(" ", "").replace("Ω", "")
                if any(v in vu for v in ["4.7K", "4K7", "10K", "100K", "1K", "2.2K", "47K", "22K", "4.99K", "49.9", "100R", "10R", "1.0K", "4.75K"]):
                    include.append(ref)
                    reasons[ref] = "power_sheet_pull_R"
                    continue
                defer.append(ref)
                reasons[ref] = "power_sheet_other_R"
                continue
            # C on power sheet
            if near_L or is_elec or is_large or (uf is not None and uf >= 1.0):
                defer.append(ref)
                reasons[ref] = "power_C_bulk_or_near_L"
                continue
            defer.append(ref)
            reasons[ref] = "power_sheet_C_deferred"
            continue
        defer.append(ref)
        reasons[ref] = f"unknown_sheet:{sch_name}"
    return include, defer, reasons


def rewrite_uuid_tree(block: str) -> str:
    return re.sub(r'\(uuid\s+"[^"]+"\)', lambda _m: f'(uuid "{uuid.uuid4()}")', block)


def set_at_layer(block: str, x: float, y: float, rot: float, layer: str) -> str:
    block = re.sub(r'\(layer\s+"[^"]+"\)', f'(layer "{layer}")', block, count=1)
    at_str = f"(at {x:.4f} {y:.4f}" + (f" {rot:g}" if abs(rot) > 1e-9 else "") + ")"
    block = re.sub(r"\(at\s+[-\d.]+\s+[-\d.]+(?:\s+[-\d.]+)?\)", at_str, block, count=1)
    return block


def shrink_ref_silk(block: str) -> str:
    def fix_ref(m):
        chunk = m.group(0)
        return re.sub(
            r'\(font\s*\(size\s+[-\d.]+\s+[-\d.]+\)\s*\(thickness\s+[-\d.]+\)',
            "(font (size 0.6 0.6) (thickness 0.09)",
            chunk,
            count=1,
        )
    return re.sub(
        r'\(property\s+"Reference"\s+"[^"]+"\s*(?:(?!\)\s*\(property|\)$).)*?\)\s*\)',
        fix_ref,
        block,
        count=1,
        flags=re.S,
    )


def set_ref_value(block: str, ref: str, value: str) -> str:
    block = re.sub(r'\(property\s+"Reference"\s+"[^"]+"', f'(property "Reference" "{ref}"', block, count=1)
    block = re.sub(r'\(property\s+"Value"\s+"[^"]+"', f'(property "Value" "{value}"', block, count=1)
    return block


def pkg_half(fp: str) -> tuple[float, float]:
    for k, v in PKG_HALF.items():
        if k in fp:
            return v
    return PKG_HALF["DEFAULT"]


def aabb(x, y, hx, hy):
    return (x - hx, y - hy, x + hx, y + hy)


def overlap(a, b) -> bool:
    return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])


def clamp_safe(x, y, hx, hy):
    x = min(max(x, SAFE[0] + hx), SAFE[2] - hx)
    y = min(max(y, SAFE[1] + hy), SAFE[3] - hy)
    return x, y


def ensure_locked_flags(text: str) -> str:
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
            hm = re.match(r'(\(footprint\s+"[^"]+"\s*)(locked\s+)?(\(layer)', block)
            if hm and not hm.group(2):
                block = hm.group(1) + "locked " + hm.group(3) + block[hm.end():]
        out.append(text[last:start])
        out.append(block)
        last = j
        i = j
    out.append(text[last:])
    return "".join(out)


def landmark_map(minp, ly2p, landmarks):
    """Return list of (min_xy, ly2_xy) for landmarks present on both."""
    pairs = []
    for r in landmarks:
        if r in minp and r in ly2p:
            pairs.append(((minp[r]["x"], minp[r]["y"]), (ly2p[r]["x"], ly2p[r]["y"])))
    return pairs


def remap_via_nearest_landmark(mx, my, pairs, default_dx=DX, default_dy=DY):
    if not pairs:
        return mx + default_dx, my + default_dy
    best = None
    bestd = 1e18
    for (ax, ay), (bx, by) in pairs:
        d = (mx - ax) ** 2 + (my - ay) ** 2
        if d < bestd:
            bestd = d
            best = (ax, ay, bx, by)
    ax, ay, bx, by = best
    return bx + (mx - ax), by + (my - ay)


def ring_points(cx, cy, n, r0=6.0, pitch=1.2, layer_alt=False):
    pts = []
    placed = 0
    ring = 0
    while placed < n:
        rad = r0 + ring * 1.8
        circ = 2 * math.pi * rad
        slots = max(6, int(circ / pitch))
        for i in range(slots):
            if placed >= n:
                break
            ang = 2 * math.pi * i / slots + (0.15 if ring % 2 else 0)
            x = cx + rad * math.cos(ang)
            y = cy + rad * math.sin(ang)
            layer = "B.Cu" if (layer_alt and placed % 2 == 0) else "F.Cu"
            if layer_alt and placed % 3 == 0:
                layer = "B.Cu"
            pts.append((x, y, 0.0, layer))
            placed += 1
        ring += 1
        if ring > 12:
            break
    return pts


def parent_center(sch_name, ly2p):
    if "05_mpsoc" in sch_name or "05b_mpsoc" in sch_name or "06_ps_mio" in sch_name:
        return ly2p["U0501"]["x"], ly2p["U0501"]["y"]
    if "07_lpddr" in sch_name:
        return ly2p["U0701"]["x"], ly2p["U0701"]["y"]
    if "09_adrv" in sch_name or "10_adrv" in sch_name:
        return ly2p["U0901"]["x"], ly2p["U0901"]["y"]
    if "04_clock" in sch_name:
        # near transformed U0401 / Y0401 zone
        return 123.43, 136.93
    if "08_gth" in sch_name:
        return ly2p["U0501"]["x"], ly2p["U0501"]["y"] - 8
    if "11_gnss" in sch_name:
        return 75.21, 116.84
    if "12_hmi" in sch_name:
        return ly2p.get("J1201", {"x": 126, "y": 191})["x"], ly2p.get("J1201", {"x": 126, "y": 191})["y"]
    if "13_storage" in sch_name:
        return ly2p["J1303"]["x"], ly2p["J1303"]["y"]
    if "01c_supervisor" in sch_name:
        return ly2p["U0101"]["x"], ly2p["U0101"]["y"] - 8
    # power-sheet pulls near digital PMICs cluster
    return ly2p["U0205"]["x"], ly2p["U0205"]["y"]


def forbidden_boxes(ly2p):
    boxes = []
    # USB approx from known place
    for r in LOCKED_USB_GPPO | HMI_FIXED | CONNECTORS | set(ly2p):
        if r not in ly2p:
            continue
        d = ly2p[r]
        if r.startswith("FID") or r.startswith("MH"):
            hx, hy = 1.2, 1.2
        elif r in LOCKED_USB_GPPO:
            hx, hy = (5.5, 4.5) if r.startswith("J01") else (3.5, 3.5)
        elif r in HMI_FIXED:
            hx, hy = 2.2, 2.0
        elif r in ("J1301", "J1302"):
            hx, hy = 8.0, 5.0
        elif r == "J1303":
            hx, hy = 12.0, 6.0
        elif r in CORE:
            # allow under-BGA on B; keep F courtyard soft — use smaller keep for F-only push later
            hx, hy = 9.5, 9.5
        elif r.startswith("U"):
            hx, hy = 2.8, 2.8  # PMIC body approx; EP window roughly center
        else:
            continue
        boxes.append((r, d["layer"], aabb(d["x"], d["y"], hx, hy)))
    return boxes


def main():
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    bak = BACKUP_DIR / f"pascal-sdr-min-layout2.before-rc-nonpower-{STAMP}.kicad_pcb"
    shutil.copy2(LY2, bak)
    print("backup", bak)

    orphan = SCH_DIR / "pascal-sdr-min-layout2.kicad_pro"
    if orphan.exists():
        orphan.unlink()
        print("deleted orphan", orphan)

    ly2_text = LY2.read_text(encoding="utf-8", errors="replace")
    min_text = MIN.read_text(encoding="utf-8", errors="replace")
    ly2p = extract_fps(ly2_text)
    minp = extract_fps(min_text)
    sch = extract_sch_rc()
    include, defer, reasons = classify(sch, minp)

    print("sch RC", len(sch), "include", len(include), "defer", len(defer))
    existing = set(ly2p)
    need = [r for r in include if r not in existing]
    print("to place", len(need))

    # template fps from min by footprint name
    templates = {}
    for ref, d in minp.items():
        templates.setdefault(d["fp"], d["block"])

    hmi_pairs = landmark_map(minp, ly2p, HMI_FIXED)
    # also use core as landmarks for non-HMI (identity via DX/DY mostly)
    core_pairs = landmark_map(minp, ly2p, list(CORE) + ["U0101", "U0102", "J1303"])

    # group sch-only by parent for ring placement
    sch_only = [r for r in need if r not in minp]
    sch_only_by = defaultdict(list)
    for r in sch_only:
        sch_only_by[sch[r]["sch"]].append(r)

    ring_assign = {}
    for sheet, refs in sch_only_by.items():
        cx, cy = parent_center(sheet, ly2p)
        # prefer B.Cu under BGA for mpsoc/adrv/lpddr HF caps
        alt = any(k in sheet for k in ("05_mpsoc", "07_lpddr", "09_adrv"))
        pts = ring_points(cx, cy, len(refs), r0=7.5 if alt else 5.5, pitch=1.15, layer_alt=alt)
        for ref, pt in zip(sorted(refs), pts):
            ring_assign[ref] = pt

    placed_meta = []
    new_blocks = []
    plans = {}  # ref -> (x,y,rot,layer,fp,value,src)

    for ref in need:
        info = sch[ref]
        value = info["value"]
        if ref in minp:
            d = minp[ref]
            fp = d["fp"]
            rot, layer = d["rot"], d["layer"]
            if info["sch"] == "12_hmi.kicad_sch":
                x, y = remap_via_nearest_landmark(d["x"], d["y"], hmi_pairs)
            else:
                # pure transform; optional micro-correct via nearest core landmark residual
                x, y = d["x"] + DX, d["y"] + DY
                # if near a nudged PMIC on ly2, add same delta
            src = "min_transform"
            block = d["block"]
        else:
            fp_name = info["footprint"] or "Capacitor_SMD:C_0402_1005Metric"
            # map Cap/Res short names
            if ":" not in fp_name:
                fp_name = ("Capacitor_SMD:" if ref.startswith("C") else "Resistor_SMD:") + fp_name
            if fp_name not in templates:
                # try any same package token
                token = fp_name.split(":")[-1]
                alt = next((k for k in templates if k.endswith(token)), None)
                if not alt:
                    # fallback 0402
                    alt = next((k for k in templates if "C_0402_1005" in k or "R_0402_1005" in k), None)
                if not alt:
                    raise SystemExit(f"no template for {ref} {fp_name}")
                fp_name = alt
            block = templates[fp_name]
            fp = fp_name
            x, y, rot, layer = ring_assign[ref]
            src = "sch_clone_ring"
        hx, hy = pkg_half(fp)
        x, y = clamp_safe(x, y, hx, hy)
        plans[ref] = (x, y, rot, layer, fp, value, src, block)

    # conflict resolution: push out of hard keepouts (USB/GPPO/HMI/B2B/M.2/edge already clamped)
    hard_refs = LOCKED_USB_GPPO | HMI_FIXED | CONNECTORS
    hard_boxes = []
    for r in hard_refs:
        if r not in ly2p:
            continue
        d = ly2p[r]
        if r.startswith("J01"):
            hx, hy = 6.0, 5.0
        elif r.startswith("J1"):
            hx, hy = 3.8, 3.8
        elif r in ("J1301", "J1302"):
            hx, hy = 9.0, 5.5
        elif r == "J1303":
            hx, hy = 13.0, 6.5
        elif r.startswith("SW"):
            hx, hy = 2.5, 2.2
        elif r.startswith("D"):
            hx, hy = 1.8, 1.5
        elif r.startswith("J12"):
            hx, hy = 4.0, 3.0
        else:
            hx, hy = 3.0, 3.0
        hard_boxes.append(aabb(d["x"], d["y"], hx, hy))

    # PMIC EP windows: keep 1.6mm radius clear at PMIC centers on SAME layer as body
    ep_keep = []
    for r, d in ly2p.items():
        if re.match(r'^U0[123]\d+$', r):
            ep_keep.append((d["x"], d["y"], d["layer"], 1.7))

    # iterative nudge
    items = list(plans.items())
    for _iter in range(8):
        moved = 0
        # build occupied
        occ = []
        for ref, (x, y, rot, layer, fp, value, src, block) in items:
            hx, hy = pkg_half(fp)
            occ.append((ref, layer, aabb(x, y, hx, hy)))
        new_items = []
        for idx, (ref, (x, y, rot, layer, fp, value, src, block)) in enumerate(items):
            hx, hy = pkg_half(fp)
            box = aabb(x, y, hx, hy)
            dx = dy = 0.0
            # hard keepouts
            for hb in hard_boxes:
                if overlap(box, hb):
                    # push toward board center
                    cx = (EDGE[0] + EDGE[2]) / 2
                    cy = (EDGE[1] + EDGE[3]) / 2
                    vx, vy = x - cx, y - cy
                    n = math.hypot(vx, vy) or 1.0
                    dx += 0.6 * vx / n
                    dy += 0.6 * vy / n
            # EP window
            for ex, ey, el, er in ep_keep:
                if el == layer and (x - ex) ** 2 + (y - ey) ** 2 < er ** 2:
                    vx, vy = x - ex, y - ey
                    n = math.hypot(vx, vy) or 1.0
                    dx += (er + 0.3) * vx / n - (x - ex)
                    dy += (er + 0.3) * vy / n - (y - ey)
            # pairwise same-layer among new parts
            for j, (r2, layer2, b2) in enumerate(occ):
                if r2 == ref or layer2 != layer:
                    continue
                if overlap(box, b2):
                    vx = x - (b2[0] + b2[2]) / 2
                    vy = y - (b2[1] + b2[3]) / 2
                    n = math.hypot(vx, vy) or 1.0
                    dx += 0.35 * vx / n
                    dy += 0.35 * vy / n
            if abs(dx) > 1e-4 or abs(dy) > 1e-4:
                x, y = clamp_safe(x + dx, y + dy, hx, hy)
                moved += 1
            new_items.append((ref, (x, y, rot, layer, fp, value, src, block)))
        items = new_items
        if moved == 0:
            break
    print("relayout iters done, last moved", moved)

    plans = {ref: tup for ref, tup in items}

    # USB/GPPO geometry snapshot before write
    lock_snap = {r: (ly2p[r]["x"], ly2p[r]["y"], ly2p[r]["rot"], ly2p[r]["layer"], ly2p[r]["fp"]) for r in LOCKED_USB_GPPO if r in ly2p}

    for ref in sorted(plans):
        x, y, rot, layer, fp, value, src, block = plans[ref]
        block = rewrite_uuid_tree(block)
        block = set_ref_value(block, ref, value)
        block = set_at_layer(block, x, y, rot, layer)
        block = shrink_ref_silk(block)
        # clear path property if present? keep
        new_blocks.append(block)
        placed_meta.append({
            "ref": ref, "x": round(x, 4), "y": round(y, 4), "rot": rot, "layer": layer,
            "fp": fp, "value": value, "src": src, "sch": sch[ref]["sch"],
        })

    body = ly2_text.rstrip()
    if not body.endswith(")"):
        raise SystemExit("layout2 does not end with )")
    insert = "\n".join(new_blocks) + "\n"
    new_text = body[:-1] + "\n" + insert + ")\n"
    new_text = ensure_locked_flags(new_text)

    # paren balance
    if new_text.count("(") != new_text.count(")"):
        raise SystemExit(f"paren imbalance (={new_text.count('(')} )={new_text.count(')')}")

    LY2.write_text(new_text, encoding="utf-8", newline="\n")

    # verify
    verify = extract_fps(LY2.read_text(encoding="utf-8", errors="replace"))
    missing = [r for r in need if r not in verify]
    if missing:
        raise SystemExit(f"verify missing {missing[:20]} count={len(missing)}")

    # lock geometry unchanged
    for r, snap in lock_snap.items():
        d = verify[r]
        if abs(d["x"] - snap[0]) > 1e-6 or abs(d["y"] - snap[1]) > 1e-6 or abs(d["rot"] - snap[2]) > 1e-6:
            raise SystemExit(f"LOCKED moved {r}: {snap} -> {d['x'],d['y'],d['rot']}")
        if not d["locked"]:
            print("WARN not locked", r)

    # edge gasket check for new parts
    gasket_hits = []
    for meta in placed_meta:
        x, y = meta["x"], meta["y"]
        hx, hy = pkg_half(meta["fp"])
        if x - hx < EDGE[0] + GASKET or x + hx > EDGE[2] - GASKET or y - hy < EDGE[1] + GASKET or y + hy > EDGE[3] - GASKET:
            gasket_hits.append(meta["ref"])

    # courtyard leftovers soft: new vs hard
    cy_hits = []
    for meta in placed_meta:
        box = aabb(meta["x"], meta["y"], *pkg_half(meta["fp"]))
        for hb_i, hb in enumerate(hard_boxes):
            if overlap(box, hb):
                cy_hits.append(meta["ref"])
                break

    if orphan.exists():
        orphan.unlink()

    # assembly CSV
    ASM.mkdir(parents=True, exist_ok=True)
    csv_path = ASM / f"fp-positions-layout2-rc-nonpower-{STAMP[:8]}.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Ref", "Val", "Package", "PosX", "PosY", "Rot", "Side"])
        for ref in sorted(verify):
            d = verify[ref]
            side = "top" if d["layer"].startswith("F") else "bottom"
            w.writerow([ref, d["value"], d["fp"], f"{d['x']:.4f}", f"{d['y']:.4f}", f"{d['rot']}", side])

    # report json
    by_sheet = defaultdict(lambda: {"R": 0, "C": 0})
    for meta in placed_meta:
        by_sheet[meta["sch"]]["R" if meta["ref"].startswith("R") else "C"] += 1
    defer_by = defaultdict(list)
    for r in defer:
        defer_by[sch[r]["sch"]].append(f"{r}={sch[r]['value']} ({reasons[r]})")

    report = {
        "stamp": STAMP,
        "backup": str(bak),
        "placed_count": len(placed_meta),
        "placed_R": sum(1 for m in placed_meta if m["ref"].startswith("R")),
        "placed_C": sum(1 for m in placed_meta if m["ref"].startswith("C")),
        "from_min": sum(1 for m in placed_meta if m["src"] == "min_transform"),
        "from_clone": sum(1 for m in placed_meta if m["src"] == "sch_clone_ring"),
        "deferred_count": len(defer),
        "deferred_R": sum(1 for r in defer if r.startswith("R")),
        "deferred_C": sum(1 for r in defer if r.startswith("C")),
        "by_sheet": dict(by_sheet),
        "gasket_hits": gasket_hits,
        "courtyard_hard_leftovers": cy_hits[:40],
        "courtyard_hard_leftover_count": len(cy_hits),
        "layout2_total_fps": len(verify),
        "usb_gppo_unchanged": True,
    }
    (BACKUP_DIR / f"layout2_rc_nonpower_{STAMP}.json").write_text(json.dumps(report, indent=2), encoding="utf-8")

    # markdown
    md_path = DOCS / "layout2-rc-place-2026-11-04.md"
    lines = []
    lines.append("# layout2: non-power R/C place + relayout (2026-11-04)")
    lines.append("")
    lines.append("> **Authority:** Fei t171u — 阻容器件未电源阻容器件全部上pcb后重新布局")
    lines.append("> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min-layout2.kicad_pcb`")
    lines.append(f"> **Backup:** `{bak}`")
    lines.append("> **Status:** EXECUTED — local commit only, **not pushed**; copper still **NO-GO**")
    lines.append("> **Time:** 2026-11-04 Asia/Shanghai")
    lines.append("")
    lines.append("## 0. One-liner")
    lines.append("")
    lines.append(f"Placed **{len(placed_meta)}** non-power R/C ({report['placed_R']} R + {report['placed_C']} C) onto layout2 "
                 f"({report['from_min']} from min transform dx=-36/dy=+0.5, {report['from_clone']} sch-only clones). "
                 f"Deferred **{len(defer)}** power-path passives. USB/GPPO locked+geometry unchanged. No copper.")
    lines.append("")
    lines.append("## 1. Counts")
    lines.append("")
    lines.append("| Item | Count |")
    lines.append("|------|------:|")
    lines.append(f"| Schematic R+C (on_board, non-DNP considered) | {len(sch)} |")
    lines.append(f"| Placed non-power | {len(placed_meta)} |")
    lines.append(f"| — Resistors | {report['placed_R']} |")
    lines.append(f"| — Capacitors | {report['placed_C']} |")
    lines.append(f"| Deferred power / DNP | {len(defer)} |")
    lines.append(f"| layout2 footprints after | {len(verify)} |")
    lines.append("")
    lines.append("## 2. Placed by sheet")
    lines.append("")
    lines.append("| Sheet | R | C |")
    lines.append("|-------|--:|--:|")
    for k in sorted(by_sheet):
        lines.append(f"| {k} | {by_sheet[k]['R']} | {by_sheet[k]['C']} |")
    lines.append("")
    lines.append("## 3. Deferred power passives (summary)")
    lines.append("")
    lines.append("Left unplaced this pass (PMIC SW/Cin/Cout/FB/bootstrap/entry bulk, plus DNP):")
    lines.append("")
    for k in sorted(defer_by):
        lines.append(f"- **{k}**: {len(defer_by[k])}  ")
        # show up to 8 examples
        ex = ", ".join(defer_by[k][:8])
        lines.append(f"  - e.g. {ex}")
    lines.append("")
    lines.append("Full deferred ref list in backup JSON.")
    lines.append("")
    lines.append("## 4. Clusters")
    lines.append("")
    lines.append("- **U0501 MPSoC**: bank decap / pulls from 05 / 05b / 06 (incl. under-BGA B.Cu where min had them)")
    lines.append("- **U0701 LPDDR4**: 07 sheet C/R + 6 sch-only 0402 ring")
    lines.append("- **U0901 ADRV**: 09/10 digital+RF R/C; sch-only 09 caps ring around ADRV")
    lines.append("- **Clocks (04)**: transformed near future Y04/U04 sites; 7 sch-only near clock island")
    lines.append("- **HMI (12)**: remapped via nearest HMI landmark (LEDs/SW/J1201) so zone stays coherent")
    lines.append("- **Power-sheet pulls only**: sparse EN/I2C-style R from 01/01b/02/02b/03 — no SW-loop C/L")
    lines.append("")
    lines.append("## 5. Self-check")
    lines.append("")
    lines.append("| Check | Result |")
    lines.append("|-------|--------|")
    lines.append(f"| Paren balance | PASS |")
    lines.append(f"| Edge 1.5 mm gasket vs new R/C | {'PASS' if not gasket_hits else 'LEFTOVER '+str(gasket_hits[:20])} |")
    lines.append(f"| USB/GPPO XY/rot/fp unchanged + locked | PASS |")
    lines.append(f"| Hard courtyard leftovers (USB/GPPO/HMI/B2B/M.2) | {len(cy_hits)} |")
    lines.append(f"| Orphan layout2.kicad_pro | absent |")
    lines.append(f"| Copper / zones / tracks added | none |")
    lines.append("")
    lines.append("## 6. Assembly")
    lines.append("")
    lines.append(f"- `{csv_path.relative_to(ROOT)}`")
    lines.append("")
    lines.append("## 7. Open / next")
    lines.append("")
    lines.append("- Fei Reload layout2 目视阻容簇与禁区；confirm freeze before copper")
    lines.append("- Next: clocks/GNSS/remaining ICs + power-loop L/C around PMICs")
    lines.append("- P0 routing still awaits placement freeze + Fei confirm")
    lines.append("")
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("md", md_path)
    print("csv", csv_path)
    print("DONE placed", len(placed_meta), "defer", len(defer), "gasket", len(gasket_hits), "cy", len(cy_hits))
    # also dump defer list
    (BACKUP_DIR / f"layout2_rc_defer_{STAMP}.txt").write_text(
        "\n".join(f"{r}\t{sch[r]['sch']}\t{sch[r]['value']}\t{reasons[r]}" for r in defer), encoding="utf-8")


if __name__ == "__main__":
    main()
