"""Park R0110 (WSL2726) near U0101 VIN path; refill zones. --write to save.

PTH connectors (e.g. J0101/J0102 shield pads) occupy both sides — courtyard
checks alone miss front-side through-holes vs back-side Kelvin sense.
"""
from __future__ import annotations

import math
import re
import sys
from pathlib import Path

import pcbnew

BOARD = Path(__file__).resolve().parents[1] / "pascal-sdr-min/pascal-sdr-min.kicad_pcb"
RF_Y = 130.5
GAP = 0.15
PTH_GAP = 0.35  # keep SMD clear of through-hole copper on either side
SOFT = re.compile(r"^(TP|C|R|D|FB)\d")


def box(fp):
    fp.BuildCourtyardCaches()
    layer = pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd
    poly = fp.GetCourtyard(layer)
    bb = poly.BBox() if poly.OutlineCount() else fp.GetBoundingBox(False)
    return (
        pcbnew.ToMM(bb.GetLeft()),
        pcbnew.ToMM(bb.GetTop()),
        pcbnew.ToMM(bb.GetRight()),
        pcbnew.ToMM(bb.GetBottom()),
    )


def hit(a, b, gap=GAP):
    return not (
        a[2] + gap <= b[0]
        or b[2] + gap <= a[0]
        or a[3] + gap <= b[1]
        or b[3] + gap <= a[1]
    )


def has_pth(fp) -> bool:
    """Connector/mounting through-holes only (not dual-copper SMD thermals)."""
    ref = fp.GetReference() or ""
    if not re.match(r"^(J|MH|H)\d", ref):
        return False
    for p in fp.Pads():
        try:
            if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
                return True
        except Exception:
            pass
    return False


def set_pose(fp, x, y, back, ang):
    if fp.IsFlipped() != back:
        fp.Flip(fp.GetPosition(), False)
    fp.SetPosition(pcbnew.VECTOR2I_MM(x, y))
    fp.SetOrientationDegrees(ang)


def main() -> int:
    write = "--write" in sys.argv
    b = pcbnew.LoadBoard(str(BOARD))
    nm = pcbnew.ToMM
    by = {f.GetReference(): f for f in b.GetFootprints()}
    edge = b.GetBoardEdgesBoundingBox()
    limits = (
        nm(edge.GetLeft()) + 0.4,
        nm(edge.GetTop()) + 0.4,
        nm(edge.GetRight()) - 0.4,
        nm(edge.GetBottom()) - 0.4,
    )
    ax = nm(by["U0101"].GetPosition().x)
    ay = nm(by["U0101"].GetPosition().y)
    fp = by["R0110"]
    placements: dict[str, tuple] = {}
    soft_refs = {r for r in by if SOFT.match(r) and r != "R0110"}
    hard = {r for r in by if r not in soft_refs and r != "R0110"}
    # Full bounding boxes of PTH parts — block both copper sides
    pth_boxes = []
    for r, f in by.items():
        if r == "R0110" or not has_pth(f):
            continue
        bb = f.GetBoundingBox(False)
        pth_boxes.append(
            (
                nm(bb.GetLeft()),
                nm(bb.GetTop()),
                nm(bb.GetRight()),
                nm(bb.GetBottom()),
            )
        )
    print(f"PTH keepouts: {len(pth_boxes)}")

    def occ_hard(ignore=()):
        out = {False: [], True: []}
        for r in hard:
            if r in ignore:
                continue
            if r in placements:
                set_pose(by[r], *placements[r])
            out[by[r].IsFlipped()].append(box(by[r]))
        for r, pose in placements.items():
            if r in ignore or r in hard:
                continue
            set_pose(by[r], *pose)
            out[pose[2]].append(box(by[r]))
        return out

    def free(bb, back, o):
        if bb[0] < limits[0] or bb[1] < limits[1] or bb[2] > limits[2] or bb[3] > limits[3]:
            return False
        if any(hit(bb, ob) for ob in o[back]):
            return False
        if any(hit(bb, pb, PTH_GAP) for pb in pth_boxes):
            return False
        return True

    # Prefer proximity to U0101 (VIN path). Soft parts may be nudged.
    MAX_D = 22.0
    MAX_SOFT = 24
    best = None
    o = occ_hard(ignore={"R0110"})
    for back in (True, False):
        for ang in (0.0, 90.0, 180.0, 270.0):
            for x in range(int(ax - MAX_D), int(ax + MAX_D) + 1):
                for y in range(int(max(RF_Y + 2, ay - MAX_D)), int(ay + MAX_D) + 1):
                    if math.hypot(x - ax, y - ay) > MAX_D:
                        continue
                    set_pose(fp, float(x), float(y), back, ang)
                    bb = box(fp)
                    if not free(bb, back, o):
                        continue
                    bl = []
                    for r in soft_refs:
                        if r in placements:
                            set_pose(by[r], *placements[r])
                        if by[r].IsFlipped() != back:
                            continue
                        if hit(bb, box(by[r])):
                            bl.append(r)
                    if len(bl) > MAX_SOFT:
                        continue
                    d = math.hypot(x - ax, y - ay)
                    # distance first, then fewer soft moves
                    cand = (d, len(bl), float(x), float(y), back, ang, tuple(bl))
                    if best is None or cand < best:
                        best = cand
            if best and best[0] <= 12:
                break
        if best and best[0] <= 12:
            break

    if best is None:
        raise RuntimeError("R0110 no pocket within %.0f mm of U0101" % MAX_D)
    pose = (best[2], best[3], best[4], best[5])
    placements["R0110"] = pose
    set_pose(fp, *pose)
    print(
        f"R0110: ({pose[0]:.2f}, {pose[1]:.2f}) {'B' if pose[2] else 'F'} "
        f"{pose[3]:.0f}° d={best[0]:.2f} soft={len(best[6])}"
    )

    # Rehome soft blockers near original-ish anchors south of PD
    def rehome(ref):
        f = by[ref]
        ox, oy = nm(f.GetPosition().x), nm(f.GetPosition().y)
        oback, oang = f.IsFlipped(), float(f.GetOrientationDegrees())
        best_r = None
        for back in (oback, not oback):
            for ang in (oang, 0.0, 90.0):
                for max_d in (10, 20, 35):
                    o = {False: [], True: []}
                    for r2, f2 in by.items():
                        if r2 == ref or r2 in set(best[6]) - set(placements):
                            continue
                        if r2 in placements:
                            set_pose(f2, *placements[r2])
                        o[f2.IsFlipped()].append(box(f2))
                    for dx in range(-max_d, max_d + 1):
                        for dy in range(-max_d, max_d + 1):
                            x, y = ox + dx, oy + dy
                            if y < RF_Y or math.hypot(dx, dy) > max_d:
                                continue
                            set_pose(f, float(x), float(y), back, ang)
                            if free(box(f), back, o):
                                cand = (math.hypot(dx, dy), float(x), float(y), back, ang)
                                if best_r is None or cand < best_r:
                                    best_r = cand
                    if best_r:
                        break
                if best_r:
                    break
            if best_r:
                break
        if best_r is None:
            set_pose(f, ox, oy, oback, oang)
            print(f"  {ref}: rehome OPEN (restored)")
            return
        placements[ref] = (best_r[1], best_r[2], best_r[3], best_r[4])
        set_pose(f, *placements[ref])
        print(f"  {ref}: ({best_r[1]:.2f}, {best_r[2]:.2f}) {'B' if best_r[3] else 'F'}")

    for ref in best[6]:
        rehome(ref)

    print("refilling zones...")
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    for z in b.Zones():
        print(
            " ",
            z.GetNetname() or "<no-net>",
            b.GetLayerName(z.GetFirstLayer()),
            "filled" if z.IsFilled() else "EMPTY",
        )

    if write:
        b.Save(str(BOARD))
        print("saved", BOARD)
        print("R0110 final", nm(by["R0110"].GetPosition().x), nm(by["R0110"].GetPosition().y))
    else:
        print("dry-run ok; --write to save")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
