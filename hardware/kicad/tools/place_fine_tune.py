"""Fine placement: RF-island exits, courtyard fixes, tighten clock decaps/OCXO.

Island-exit poses validated by 2026-10-14 dry-run search; courtyard/tighten still search.
Dry-run default; --write saves PCB + JSON.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parents[3]
BOARD = ROOT / "hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb"
OUT_JSON = Path(r"D:/pascal-build/pcb/placements_fine_tune.json")
RF_Y = 130.5
GAP = 0.15
VCXO = (154.43, 141.43)

# Validated out-of-island poses (from prior search).
FIXED = {
    "C0430": (128.38, 181.50, True, 90.0),
    "C0437": (124.00, 180.50, True, 90.0),
    "C0438": (129.00, 193.50, True, 90.0),
    "C0439": (166.43, 130.50, False, 0.0),
    "C0440": (176.93, 130.50, False, 0.0),
    "C0442": (131.00, 136.50, True, 90.0),
    "C0460": (166.38, 194.50, True, 0.0),
    "C0480": (139.93, 131.50, True, 90.0),
    "C0498": (179.43, 130.50, False, 0.0),
    # C0468 searched after FIXED batch
    "FB0301": (117.93, 136.50, False, 90.0),
    "FB0304": (131.93, 142.00, True, 0.0),
    "FB0305": (131.43, 150.50, True, 90.0),
    "L0305": (117.50, 131.50, False, 90.0),
    "R0415": (158.93, 130.50, True, 90.0),
    "R0416": (137.93, 130.50, False, 0.0),
    "R0418": (132.93, 130.50, False, 90.0),
    "R0419": (131.43, 131.50, True, 0.0),
    "R0420": (150.93, 164.50, True, 0.0),
    "R0421": (130.93, 146.00, True, 0.0),
    "R0425": (128.93, 130.50, False, 90.0),
    "R0426": (163.93, 130.50, True, 90.0),
    "R0427": (129.93, 150.50, True, 90.0),
    "R0428": (148.93, 168.00, True, 90.0),
    "R0429": (161.43, 173.00, True, 0.0),
    "R0430": (179.93, 167.00, False, 0.0),
    "R0460": (130.43, 162.43, True, 90.0),
    "R0461": (130.93, 152.43, True, 0.0),
    "R0491": (156.43, 175.50, False, 0.0),
    "U0305": (114.50, 138.00, False, 90.0),
}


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


def set_pose(fp, x, y, back, ang):
    if fp.IsFlipped() != back:
        fp.Flip(fp.GetPosition(), False)
    fp.SetPosition(pcbnew.VECTOR2I_MM(x, y))
    fp.SetOrientationDegrees(ang)


def main() -> int:
    write = "--write" in sys.argv
    b = pcbnew.LoadBoard(str(BOARD))
    by = {f.GetReference(): f for f in b.GetFootprints()}
    nm = pcbnew.ToMM
    edge = b.GetBoardEdgesBoundingBox()
    limits = (
        nm(edge.GetLeft()) + 0.4,
        nm(edge.GetTop()) + 0.4,
        nm(edge.GetRight()) - 0.4,
        nm(edge.GetBottom()) - 0.4,
    )
    u0401 = (nm(by["U0401"].GetPosition().x), nm(by["U0401"].GetPosition().y))
    u0402 = (nm(by["U0402"].GetPosition().x), nm(by["U0402"].GetPosition().y))

    placements: dict[str, tuple] = {}
    orig: dict[str, tuple] = {}
    pending = set(FIXED)

    def snap(ref):
        if ref in orig or ref not in by:
            return
        fp = by[ref]
        orig[ref] = (fp.GetPosition(), fp.IsFlipped(), fp.GetOrientationDegrees())

    def restore_all():
        for ref, (pos, back, ang) in orig.items():
            fp = by.get(ref)
            if not fp:
                continue
            if fp.IsFlipped() != back:
                fp.Flip(fp.GetPosition(), False)
            fp.SetPosition(pos)
            fp.SetOrientationDegrees(ang)

    def occ(ignore=()):
        out = {False: [], True: []}
        free = set(ignore) | (pending - set(placements))
        for r, fp in by.items():
            if r in free:
                continue
            if r in placements:
                set_pose(fp, *placements[r])
                out[placements[r][2]].append(box(fp))
            else:
                out[fp.IsFlipped()].append(box(fp))
        return out

    def free(bb, back, o):
        if bb[0] < limits[0] or bb[1] < limits[1] or bb[2] > limits[2] or bb[3] > limits[3]:
            return False
        return not any(hit(bb, ob) for ob in o[back])

    def commit(ref, pose):
        snap(ref)
        o = occ(ignore={ref})
        set_pose(by[ref], *pose)
        bb = box(by[ref])
        if not free(bb, pose[2], o):
            # diagnose
            bad = []
            for r2, fp2 in by.items():
                if r2 == ref or r2 in (pending - set(placements)):
                    continue
                if r2 in placements:
                    set_pose(fp2, *placements[r2])
                if fp2.IsFlipped() != pose[2]:
                    continue
                if hit(bb, box(fp2)):
                    bad.append(r2)
            raise RuntimeError(f"{ref} conflict {pose}: {bad[:12]}")
        placements[ref] = pose
        pending.discard(ref)
        print(f"{ref}: ({pose[0]:.2f}, {pose[1]:.2f}) {'B' if pose[2] else 'F'} {pose[3]:.0f}°")

    def place_near(ref, anchor, max_dists=(12, 20, 30), min_y=RF_Y, prefer_back=None, step=1.0):
        snap(ref)
        fp = by[ref]
        _, oback, oang = orig[ref]
        backs = (oback, not oback) if prefer_back is None else (prefer_back, not prefer_back)
        best = None
        ax, ay = anchor
        for max_d in list(max_dists) + [45]:
            o = occ(ignore={ref})
            for back in backs:
                for ang in (float(oang), 0.0, 90.0, 180.0, 270.0):
                    x = max(limits[0] + 1, ax - max_d)
                    while x <= min(limits[2] - 1, ax + max_d) + 0.01:
                        y = max(min_y, ay - max_d, RF_Y if min_y >= RF_Y else ay - max_d)
                        if min_y >= RF_Y:
                            y = max(y, RF_Y)
                        while y <= min(limits[3] - 1, ay + max_d) + 0.01:
                            if math.hypot(x - ax, y - ay) > max_d:
                                y += step
                                continue
                            if back and math.hypot(x - VCXO[0], y - VCXO[1]) < 11:
                                y += step
                                continue
                            set_pose(fp, x, y, back, ang)
                            if free(box(fp), back, o):
                                cand = (math.hypot(x - ax, y - ay), x, y, back, float(ang))
                                if best is None or cand < best:
                                    best = cand
                            y += step
                        x += step
            if best:
                break
        if best is None:
            raise RuntimeError(f"place_near failed {ref}")
        pose = (best[1], best[2], best[3], best[4])
        placements[ref] = pose
        set_pose(fp, *pose)
        print(
            f"{ref}: ({pose[0]:.2f}, {pose[1]:.2f}) {'B' if pose[2] else 'F'} {pose[3]:.0f}° d={best[0]:.2f}"
        )
        return pose

    print("=== FIXED island exits ===")
    for ref, pose in FIXED.items():
        if ref not in by:
            print(f"{ref}: missing")
            continue
        commit(ref, pose)
    if "C0468" in by:
        pending.add("C0468")
        place_near("C0468", (170.0, 140.0), (12, 22, 35), prefer_back=True)
        pending.discard("C0468")

    print("=== courtyard ===")
    # Y0403 vs U0204 — search several anchors (crystal can leave MPM3860 immediate courtyard)
    if "Y0403" in by and "U0204" in by:
        # refresh Y0403 at current board pose for hit test
        y3 = by["Y0403"]
        if hit(box(y3), box(by["U0204"])):
            ok = False
            for anc in (
                (nm(by["U0204"].GetPosition().x), nm(by["U0204"].GetPosition().y) + 12),
                (175.0, 165.0),
                (120.0, 175.0),
                (155.0, 185.0),
            ):
                try:
                    place_near("Y0403", anc, (8, 16, 28), prefer_back=True)
                    ok = True
                    break
                except RuntimeError:
                    try:
                        place_near("Y0403", anc, (8, 16, 28), prefer_back=False)
                        ok = True
                        break
                    except RuntimeError:
                        continue
            if not ok:
                raise RuntimeError("Y0403 courtyard unresolved")
        else:
            print("Y0403: clear")
    else:
        print("Y0403: skip")

    if "Y0601" in by and "U0211" in by and hit(box(by["Y0601"]), box(by["U0211"])):
        ok = False
        for anc in (
            (nm(by["Y0601"].GetPosition().x) + 6, nm(by["Y0601"].GetPosition().y)),
            (110.0, 175.0),
            (125.0, 180.0),
            (105.0, 160.0),
        ):
            for pref in (False, True):
                try:
                    place_near("Y0601", anc, (8, 16, 28), prefer_back=pref)
                    ok = True
                    break
                except RuntimeError:
                    continue
            if ok:
                break
        if not ok:
            # Last resort: clear small neighbors instead of moving crystal far
            for soft in ("R0711", "C0319", "C0507"):
                if soft in by and hit(box(by["Y0601"]), box(by[soft])):
                    place_near(soft, (nm(by[soft].GetPosition().x), nm(by[soft].GetPosition().y) + 8), (6, 14, 24))
            if hit(box(by["Y0601"]), box(by["U0211"])):
                raise RuntimeError("Y0601 courtyard unresolved")
            print("Y0601: cleared by moving soft neighbors")
    else:
        print("Y0601: clear")

    if "U0102" in by and "J0102" in by and hit(box(by["U0102"]), box(by["J0102"])):
        import re as _re

        soft_re = _re.compile(r"^(TP|C|R|D|FB|L)\d")
        snap("U0102")
        fp = by["U0102"]
        # Collect soft refs once
        soft_refs = {r for r in by if soft_re.match(r)}
        best = None
        for back in (True, False):
            for ang in (0.0, 90.0):
                for x in range(int(limits[0] + 8), int(limits[2] - 8), 2):
                    for y in range(int(RF_Y + 2), int(limits[3] - 4), 2):
                        set_pose(fp, float(x), float(y), back, ang)
                        bb = box(fp)
                        if bb[0] < limits[0] or bb[1] < limits[1] or bb[2] > limits[2] or bb[3] > limits[3]:
                            continue
                        o = occ(ignore={"U0102"} | soft_refs)
                        if not free(bb, back, o):
                            continue  # hard conflict even ignoring soft
                        # list soft blockers at this pose
                        bl = []
                        for r2 in soft_refs:
                            if r2 in placements:
                                set_pose(by[r2], *placements[r2])
                            if by[r2].IsFlipped() != back:
                                continue
                            if hit(bb, box(by[r2])):
                                bl.append(r2)
                        if len(bl) > 16:
                            continue
                        # Prefer near Type-C for PD controller
                        d_j = math.hypot(x - nm(by["J0102"].GetPosition().x), y - nm(by["J0102"].GetPosition().y))
                        cand = (len(bl), d_j, float(x), float(y), back, ang, tuple(bl))
                        if best is None or cand < best:
                            best = cand
        if best is None:
            print("U0102: OPEN — keep overlap logged; Type-C not moved")
        else:
            pose = (best[2], best[3], best[4], best[5])
            placements["U0102"] = pose
            set_pose(fp, *pose)
            print(f"U0102: ({pose[0]:.2f}, {pose[1]:.2f}) {'B' if pose[2] else 'F'} soft={len(best[6])}")
            for soft in best[6]:
                try:
                    place_near(soft, (pose[0] + 10, pose[1] + 10), (12, 24, 40))
                except RuntimeError:
                    print(f"  soft {soft}: rehome OPEN")
    else:
        print("U0102: clear")

    print("=== tighten C4920-34 ===")
    for i in range(20, 35):
        ref = f"C49{i:02d}"
        if ref in by:
            place_near(ref, u0401, (10, 16, 24), prefer_back=True)

    print("=== tighten Y0401 ===")
    place_near("Y0401", u0402, (18, 24, 30), prefer_back=False)

    # Checks
    def d(a, br):
        if a in placements:
            x, y = placements[a][0], placements[a][1]
        else:
            x, y = nm(by[a].GetPosition().x), nm(by[a].GetPosition().y)
        p = by[br].GetPosition()
        return math.hypot(x - nm(p.x), y - nm(p.y))

    for ref, pose in placements.items():
        if pose[1] < RF_Y and ref.startswith(("C04", "R04", "U03", "L03", "FB03", "Y04")):
            if ref not in ("Y0402",):
                raise RuntimeError(f"{ref} in RF {pose}")
    print("CHECK Y0401-U0402", round(d("Y0401", "U0402"), 2))
    print("CHECK C4934-U0401", round(d("C4934", "U0401"), 2))
    y2 = by["Y0402"]
    print("CHECK Y0402", round(nm(y2.GetPosition().x), 2), round(nm(y2.GetPosition().y), 2), "B" if y2.IsFlipped() else "F")

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps({k: list(v) for k, v in sorted(placements.items())}, indent=2), encoding="utf-8")
    print("wrote", OUT_JSON, "count", len(placements))

    if write:
        b.Save(str(BOARD))
        print("saved", BOARD)
    else:
        restore_all()
        print("dry-run ok; re-run with --write")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
