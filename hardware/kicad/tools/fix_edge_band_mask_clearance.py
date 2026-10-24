"""Vertical edge bands: solder-mask open + part clearance ≥1 mm.

Left/right Edge.Cuts inward 1.5 mm:
  - GND stitch vias: front/back NOT_TENTED (no tenting)
  - F.Mask / B.Mask filled strips (绿油开窗，露出沉金铜)

Parts (courtyard): ≥1.0 mm from left/right board edges.
Protected anchors are not moved (connectors / BGA / MH / FID / …).

  python fix_edge_band_mask_clearance.py           # dry-run
  python fix_edge_band_mask_clearance.py --write
"""
from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parents[3]
BOARD = ROOT / "hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb"
OUT = Path(r"D:/pascal-build/pcb/edge_band_mask_clearance.json")

EDGE_BAND = 1.5
PART_EDGE = 1.0
CY_GAP = 0.15
PAD_GAP = 0.10
MASK_TAG = "EDGE_BAND_1P5_MASK"

SOFT = re.compile(r"^(TP|C|R|D|FB|L)\d")
PROTECTED = re.compile(
    r"^(U0501|U0701|U0901|U0101|U0102|R0110|J0101|J0102|J0103|J0601|J110[1-8]|"
    r"J1201|J1202|J1301|J1302|J1303|MH\d|FID\d+|SW\d+|BT\d+|Y0402|T0401)$"
)


def nm(v):
    return pcbnew.ToMM(v)


def cy_box(fp):
    fp.BuildCourtyardCaches()
    layer = pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd
    poly = fp.GetCourtyard(layer)
    bb = poly.BBox() if poly.OutlineCount() else fp.GetBoundingBox(False)
    return nm(bb.GetLeft()), nm(bb.GetTop()), nm(bb.GetRight()), nm(bb.GetBottom())


def pad_box(p):
    bb = p.GetBoundingBox()
    return nm(bb.GetLeft()), nm(bb.GetTop()), nm(bb.GetRight()), nm(bb.GetBottom())


def hit(a, c, gap):
    return not (
        a[2] + gap <= c[0]
        or c[2] + gap <= a[0]
        or a[3] + gap <= c[1]
        or c[3] + gap <= a[1]
    )


def set_pose(fp, x, y, back, ang):
    if fp.IsFlipped() != back:
        fp.Flip(fp.GetPosition(), False)
    fp.SetPosition(pcbnew.VECTOR2I_MM(x, y))
    fp.SetOrientationDegrees(ang)


def pad_on_layer(p, layer):
    try:
        return p.IsOnLayer(layer)
    except Exception:
        return False


def in_edge_band(x, L, R, band=EDGE_BAND):
    return x <= L + band or x >= R - band


def remove_tagged_masks(board):
    doomed = []
    for dr in board.GetDrawings():
        if dr.Type() != pcbnew.PCB_SHAPE_T:
            continue
        sh = pcbnew.Cast_to_PCB_SHAPE(dr)
        name = ""
        try:
            name = sh.GetFriendlyName() or ""
        except Exception:
            pass
        if MASK_TAG in name:
            doomed.append(sh)
            continue
        # geometry fallback: filled mask rects in L/R 1.5 mm bands
        if sh.GetLayer() not in (pcbnew.F_Mask, pcbnew.B_Mask):
            continue
        try:
            if sh.GetShape() != pcbnew.SHAPE_T_RECT:
                continue
        except Exception:
            continue
        bb = sh.GetBoundingBox()
        w = nm(bb.GetWidth())
        h = nm(bb.GetHeight())
        if 1.2 <= w <= 1.8 and h > 50:
            doomed.append(sh)
    for sh in doomed:
        board.Remove(sh)
    return len(doomed)


def add_mask_strip(board, x0, y0, x1, y1, layer, tag_suffix):
    sh = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_RECT)
    sh.SetLayer(layer)
    sh.SetFilled(True)
    try:
        sh.SetFillMode(pcbnew.ISO_FILL_MODE)  # may not exist
    except Exception:
        pass
    sh.SetStart(pcbnew.VECTOR2I_MM(x0, y0))
    sh.SetEnd(pcbnew.VECTOR2I_MM(x1, y1))
    try:
        sh.SetWidth(0)
    except Exception:
        pass
    try:
        sh.SetFriendlyName(f"{MASK_TAG}:{tag_suffix}")
    except Exception:
        pass
    board.Add(sh)


def untent_edge_vias(board, L, R):
    n = 0
    for t in board.GetTracks():
        if t.Type() != pcbnew.PCB_VIA_T:
            continue
        v = pcbnew.Cast_to_PCB_VIA(t)
        x = nm(v.GetX())
        if not in_edge_band(x, L, R):
            continue
        v.SetFrontTentingMode(pcbnew.TENTING_MODE_NOT_TENTED)
        v.SetBackTentingMode(pcbnew.TENTING_MODE_NOT_TENTED)
        try:
            v.SetHasSolderMask(True)
        except Exception:
            pass
        # enlarge local mask opening slightly past pad if API allows
        try:
            v.SetLocalSolderMaskMargin(pcbnew.FromMM(0.05))
        except Exception:
            pass
        n += 1
    return n


def edge_clearance(box, L, R):
    left, _t, right, _b = box
    return min(left - L, R - right)


def main() -> int:
    write = "--write" in sys.argv
    b = pcbnew.LoadBoard(str(BOARD))
    edge = b.GetBoardEdgesBoundingBox()
    L, R = nm(edge.GetLeft()), nm(edge.GetRight())
    T, Bot = nm(edge.GetTop()), nm(edge.GetBottom())
    report = {
        "edge": [L, R, T, Bot],
        "vias_untented": 0,
        "masks_removed": 0,
        "masks_added": 0,
        "moved": [],
        "fail": [],
        "protected_close": [],
    }

    report["vias_untented"] = untent_edge_vias(b, L, R)
    print(f"untented edge vias: {report['vias_untented']}", flush=True)

    report["masks_removed"] = remove_tagged_masks(b)
    # left / right strips, slight inset from bbox noise
    strips = [
        (L, T, L + EDGE_BAND, Bot, "L"),
        (R - EDGE_BAND, T, R, Bot, "R"),
    ]
    for x0, y0, x1, y1, side in strips:
        for layer, face in ((pcbnew.F_Mask, "F"), (pcbnew.B_Mask, "B")):
            add_mask_strip(b, x0, y0, x1, y1, layer, f"{side}_{face}")
            report["masks_added"] += 1
    print(f"mask strips: removed {report['masks_removed']} added {report['masks_added']}", flush=True)

    fps = list(b.GetFootprints())
    by_ref = {f.GetReference(): f for f in fps}
    cy_cache = {f.GetReference(): cy_box(f) for f in fps}
    face_of = {f.GetReference(): f.IsFlipped() for f in fps}
    pad_cache = []
    for fp in fps:
        ref = fp.GetReference()
        for p in fp.Pads():
            pad_cache.append(
                (ref, pad_box(p), pad_on_layer(p, pcbnew.F_Cu), pad_on_layer(p, pcbnew.B_Cu))
            )

    def refresh_fp(fp):
        ref = fp.GetReference()
        cy_cache[ref] = cy_box(fp)
        face_of[ref] = fp.IsFlipped()
        pad_cache[:] = [row for row in pad_cache if row[0] != ref]
        for p in fp.Pads():
            pad_cache.append(
                (ref, pad_box(p), pad_on_layer(p, pcbnew.F_Cu), pad_on_layer(p, pcbnew.B_Cu))
            )

    def cy_ok(fp, skip_ref):
        box = cy_box(fp)
        if edge_clearance(box, L, R) < PART_EDGE - 1e-6:
            return False
        same_back = fp.IsFlipped()
        for ref, obox in cy_cache.items():
            if ref == skip_ref or face_of.get(ref) != same_back:
                continue
            if hit(box, obox, CY_GAP):
                return False
        layer_f = not fp.IsFlipped()
        my_pads = [
            pad_box(p)
            for p in fp.Pads()
            if pad_on_layer(p, pcbnew.F_Cu if layer_f else pcbnew.B_Cu)
        ]
        for ref, pb, on_f, on_b in pad_cache:
            if ref == skip_ref:
                continue
            if layer_f and not on_f:
                continue
            if (not layer_f) and not on_b:
                continue
            for mp in my_pads:
                if hit(mp, pb, PAD_GAP):
                    return False
        return True

    candidates = []
    for fp in fps:
        ref = fp.GetReference()
        d = edge_clearance(cy_cache[ref], L, R)
        if d >= PART_EDGE - 1e-6:
            continue
        if PROTECTED.match(ref):
            report["protected_close"].append({"ref": ref, "clear_mm": round(d, 3)})
            continue
        candidates.append((d, ref, fp))
    candidates.sort()

    def try_place(fp, ref, ox, oy, oa, ob, prefer_right, max_r=4.0):
        need = max(PART_EDGE - edge_clearance(cy_box(fp), L, R) + 0.05, 0.05)
        best = None
        dirs = []
        for step in range(0, int(max_r / 0.1) + 1):
            dx = (0.1 * step) if prefer_right else (-0.1 * step)
            dirs.append((dx, 0.0))
            for dy in (-0.5, 0.5, -1.0, 1.0, -1.5, 1.5, -2.0, 2.0):
                dirs.append((dx, dy))
        for rad in [i * 0.5 for i in range(1, int(max_r / 0.5) + 1)]:
            for ang_d in range(0, 360, 45):
                dirs.append((rad * math.cos(math.radians(ang_d)), rad * math.sin(math.radians(ang_d))))
        faces = (ob,) if not SOFT.match(ref) else (ob, not ob)
        angs = (oa, 0.0, 90.0) if SOFT.match(ref) else (oa,)
        seen = set()
        for back in faces:
            for ang in angs:
                for dx, dy in dirs:
                    key = (round(dx, 2), round(dy, 2), back, round(ang, 1))
                    if key in seen:
                        continue
                    seen.add(key)
                    x, y = ox + dx, oy + dy
                    set_pose(fp, float(x), float(y), back, ang)
                    if not cy_ok(fp, ref):
                        continue
                    dist = math.hypot(dx, dy)
                    score = (dist, -edge_clearance(cy_box(fp), L, R))
                    cand = (score, x, y, back, ang)
                    if best is None or cand[0] < best[0]:
                        best = cand
                        if dist <= need + 0.2 and back == ob and abs((ang - oa + 180) % 360 - 180) < 1:
                            return best
        return best

    for d0, ref, fp in candidates:
        ox, oy = nm(fp.GetPosition().x), nm(fp.GetPosition().y)
        oa, ob = float(fp.GetOrientationDegrees()), fp.IsFlipped()
        box0 = cy_cache[ref]
        prefer_right = (box0[0] - L) <= (R - box0[2])
        best = try_place(fp, ref, ox, oy, oa, ob, prefer_right)
        if best:
            _score, x, y, back, ang = best
            set_pose(fp, float(x), float(y), back, ang)
            refresh_fp(fp)
            nd = edge_clearance(cy_cache[ref], L, R)
            report["moved"].append(
                {
                    "ref": ref,
                    "from_clear": round(d0, 3),
                    "to_clear": round(nd, 3),
                    "xy": [round(x, 3), round(y, 3)],
                }
            )
            print(f"  moved {ref} clear {d0:.3f}->{nd:.3f}", flush=True)
        else:
            set_pose(fp, ox, oy, ob, oa)
            report["fail"].append({"ref": ref, "clear_mm": round(d0, 3)})
            print(f"  FAIL {ref} clear {d0:.3f}", flush=True)

    # refresh zone fill so mask-over-copper / copper edge stay consistent
    try:
        pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    except Exception as e:
        print("zone fill skip", e, flush=True)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(
        f"moved {len(report['moved'])} fail {len(report['fail'])} "
        f"protected_close {len(report['protected_close'])}",
        flush=True,
    )
    print("wrote", OUT, flush=True)

    if write:
        pro = BOARD.with_suffix(".kicad_pro")
        pro_bytes = pro.read_bytes()
        b.Save(str(BOARD))
        pro.write_bytes(pro_bytes)
        print("saved", BOARD, flush=True)
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import pcb_rules

        pcb_rules.write_pro()
        pcb_rules.apply_netclass_patterns()
    else:
        print("dry-run", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
