"""Second pass: force-nudge parts still <1 mm from left/right edges.

  python fix_edge_band_pass2.py --write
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
OUT = Path(r"D:/pascal-build/pcb/edge_band_pass2.json")
PART_EDGE = 1.0
CY_GAP = 0.12
PAD_GAP = 0.08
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


def on_lay(p, lay):
    try:
        return p.IsOnLayer(lay)
    except Exception:
        return False


def main() -> int:
    write = "--write" in sys.argv
    b = pcbnew.LoadBoard(str(BOARD))
    edge = b.GetBoardEdgesBoundingBox()
    L, R = nm(edge.GetLeft()), nm(edge.GetRight())
    T, Bot = nm(edge.GetTop()), nm(edge.GetBottom())
    fps = list(b.GetFootprints())
    report = {"moved": [], "fail": [], "cascaded": []}

    def edge_clear(box):
        return min(box[0] - L, R - box[2])

    # caches
    cy = {f.GetReference(): cy_box(f) for f in fps}
    face = {f.GetReference(): f.IsFlipped() for f in fps}
    pads = []
    for f in fps:
        ref = f.GetReference()
        for p in f.Pads():
            pads.append((ref, pad_box(p), on_lay(p, pcbnew.F_Cu), on_lay(p, pcbnew.B_Cu)))

    def refresh(fp):
        ref = fp.GetReference()
        cy[ref] = cy_box(fp)
        face[ref] = fp.IsFlipped()
        nonlocal_pads = [row for row in pads if row[0] != ref]
        pads.clear()
        pads.extend(nonlocal_pads)
        for p in fp.Pads():
            pads.append((ref, pad_box(p), on_lay(p, pcbnew.F_Cu), on_lay(p, pcbnew.B_Cu)))

    def ok(fp, skip):
        box = cy_box(fp)
        if edge_clear(box) < PART_EDGE - 1e-6:
            return False
        if box[0] < L + 0.15 or box[2] > R - 0.15 or box[1] < T + 0.15 or box[3] > Bot - 0.15:
            return False
        same = fp.IsFlipped()
        for ref, ob in cy.items():
            if ref == skip or face.get(ref) != same:
                continue
            if hit(box, ob, CY_GAP):
                return False
        layer_f = not fp.IsFlipped()
        my = [
            pad_box(p)
            for p in fp.Pads()
            if on_lay(p, pcbnew.F_Cu if layer_f else pcbnew.B_Cu)
        ]
        for ref, pb, on_f, on_b in pads:
            if ref == skip:
                continue
            if layer_f and not on_f:
                continue
            if (not layer_f) and not on_b:
                continue
            for mp in my:
                if hit(mp, pb, PAD_GAP):
                    return False
        return True

    targets = []
    for fp in fps:
        ref = fp.GetReference()
        if PROTECTED.match(ref):
            continue
        d = edge_clear(cy[ref])
        if d < PART_EDGE - 1e-6:
            targets.append((d, ref, fp))
    targets.sort()
    print(f"targets {len(targets)}", flush=True)

    # Phase 1: pure inward translate to meet edge clearance (may overlap)
    for d0, ref, fp in targets:
        box = cy[ref]
        ox, oy = nm(fp.GetPosition().x), nm(fp.GetPosition().y)
        oa, ob = float(fp.GetOrientationDegrees()), fp.IsFlipped()
        if (box[0] - L) <= (R - box[2]):
            dx = (L + PART_EDGE + 0.05) - box[0]
        else:
            dx = (R - PART_EDGE - 0.05) - box[2]
        set_pose(fp, ox + dx, oy, ob, oa)
        refresh(fp)
        report["cascaded"].append({"ref": ref, "dx": round(dx, 3)})
        print(f"  push {ref} dx={dx:+.3f}", flush=True)

    # Phase 2: resolve courtyard/pad collisions with local search
    by = {f.GetReference(): f for f in fps}
    for _pass in range(3):
        moved_n = 0
        for fp in fps:
            ref = fp.GetReference()
            if PROTECTED.match(ref):
                continue
            if ok(fp, ref) and edge_clear(cy[ref]) >= PART_EDGE - 1e-6:
                continue
            ox, oy = nm(fp.GetPosition().x), nm(fp.GetPosition().y)
            oa, ob = float(fp.GetOrientationDegrees()), fp.IsFlipped()
            box = cy[ref]
            prefer_right = (box[0] - L) <= (R - box[2])
            best = None
            for iy in range(-20, 21):
                for ix in range(0, 41):
                    dx = (0.15 * ix) if prefer_right else (-0.15 * ix)
                    dy = 0.15 * iy
                    x, y = ox + dx, oy + dy
                    set_pose(fp, float(x), float(y), ob, oa)
                    if not ok(fp, ref):
                        continue
                    dist = math.hypot(dx, dy)
                    if best is None or dist < best[0]:
                        best = (dist, x, y)
                        if dist < 0.2:
                            break
                if best and best[0] < 0.2:
                    break
            if best:
                set_pose(fp, float(best[1]), float(best[2]), ob, oa)
                refresh(fp)
                moved_n += 1
            else:
                set_pose(fp, ox, oy, ob, oa)
                refresh(fp)
        print(f"resolve pass {_pass + 1}: adjusted {moved_n}", flush=True)
        if moved_n == 0:
            break

    # final audit
    for fp in fps:
        ref = fp.GetReference()
        if PROTECTED.match(ref):
            continue
        d = edge_clear(cy_box(fp))
        if d < PART_EDGE - 1e-6:
            report["fail"].append({"ref": ref, "clear_mm": round(d, 3)})
        else:
            # record if it was a target
            if any(r == ref for _, r, _ in targets):
                report["moved"].append(
                    {
                        "ref": ref,
                        "clear_mm": round(d, 3),
                        "xy": [
                            round(nm(fp.GetPosition().x), 3),
                            round(nm(fp.GetPosition().y), 3),
                        ],
                    }
                )

    print(f"ok {len(report['moved'])} fail {len(report['fail'])}", flush=True)
    OUT.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("wrote", OUT, flush=True)
    if write:
        pro = BOARD.with_suffix(".kicad_pro")
        pb = pro.read_bytes()
        b.Save(str(BOARD))
        pro.write_bytes(pb)
        print("saved", BOARD, flush=True)
    else:
        print("dry-run", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
