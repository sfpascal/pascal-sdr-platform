"""Pre-route placement for VCXO/decap/ULPI/bulk and RF-island exits.

KiCad 10 python. Dry-run by default; pass --write to save PCB and JSON.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parents[3]
BOARD = ROOT / "hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb"
OUT_JSON = Path(r"D:/pascal-build/pcb/placements_pre_route.json")
RF_Y = 130.5
GAP = 0.15

# Validated poses from courtyard search (2026-10-14).
FIXED = {
    # Large IC parks to free VCXO pocket under U0401
    "U0213": (123.50, 136.00, False, 0.0),
    "U0802": (138.00, 155.00, True, 0.0),
    # VCXO on back of AD9528, center distance ~7.07 mm
    "Y0402": (154.43, 141.43, True, 90.0),
    "TP1435": (148.35, 142.75, True, 0.0),
    "C0506": (148.65, 135.55, True, 90.0),
    "TP0462": (147.15, 140.75, True, 0.0),
    "TP0365": (151.80, 149.85, True, 0.0),
    "C0502": (145.55, 140.15, True, 90.0),
    "TP1444": (144.00, 139.75, True, 0.0),
    "C0500": (148.70, 148.50, True, 90.0),
    # OCXO out of RF island near AD9545
    "Y0401": (161.375, 181.5, False, 0.0),
    # PSXO out of RF island
    "Y0404": (127.85, 159.95, True, 0.0),
    # AD9545 100 nF
    "C4901": (146.45, 163.25, True, 0.0),
    "C4902": (148.10, 163.65, True, 90.0),
    "C4903": (144.85, 165.75, True, 90.0),
    "C4904": (142.70, 156.45, True, 0.0),
    "C4905": (142.60, 155.25, True, 0.0),
    "C4906": (144.40, 155.95, True, 90.0),
    "C4907": (143.05, 154.05, True, 0.0),
    "C4908": (149.00, 167.85, True, 90.0),
    "C4909": (132.70, 166.40, True, 0.0),
    "C4910": (146.80, 156.45, True, 0.0),
    "C4911": (149.10, 156.35, True, 0.0),
    "C4912": (147.00, 155.20, True, 0.0),
}

SEARCH_CAPS = [f"C49{i:02d}" for i in range(20, 35)]  # C4920-C4934
SEARCH_ULPI = [f"R073{i}" for i in range(9)]
SEARCH_BULK = ["C0569", "C0570"]
SEARCH = SEARCH_CAPS + SEARCH_ULPI + SEARCH_BULK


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
    edge = b.GetBoardEdgesBoundingBox()
    limits = (
        pcbnew.ToMM(edge.GetLeft()) + 0.4,
        pcbnew.ToMM(edge.GetTop()) + 0.4,
        pcbnew.ToMM(edge.GetRight()) - 0.4,
        pcbnew.ToMM(edge.GetBottom()) - 0.4,
    )
    u0401 = (
        pcbnew.ToMM(by["U0401"].GetPosition().x),
        pcbnew.ToMM(by["U0401"].GetPosition().y),
    )
    u0501 = (
        pcbnew.ToMM(by["U0501"].GetPosition().x),
        pcbnew.ToMM(by["U0501"].GetPosition().y),
    )
    l0203 = (
        pcbnew.ToMM(by["L0203"].GetPosition().x),
        pcbnew.ToMM(by["L0203"].GetPosition().y),
    )

    movers = [r for r in list(FIXED) + SEARCH if r in by]
    orig = {
        r: (by[r].GetPosition(), by[r].IsFlipped(), by[r].GetOrientationDegrees())
        for r in movers
    }
    occupied = {False: [], True: []}
    placements: dict[str, tuple] = {}

    def free(bb, back):
        if bb[0] < limits[0] or bb[1] < limits[1] or bb[2] > limits[2] or bb[3] > limits[3]:
            return False
        return not any(hit(bb, ob) for ob in occupied[back])

    def rebuild(extra_free=()):
        occupied[False].clear()
        occupied[True].clear()
        free_refs = set(placements) | set(extra_free)
        for r2, fp2 in by.items():
            if r2 in free_refs:
                continue
            occupied[fp2.IsFlipped()].append(box(fp2))
        for r2, pose in placements.items():
            set_pose(by[r2], *pose)
            occupied[pose[2]].append(box(by[r2]))

    def restore(ref):
        pos, back, ang = orig[ref]
        fp = by[ref]
        if fp.IsFlipped() != back:
            fp.Flip(fp.GetPosition(), False)
        fp.SetPosition(pos)
        fp.SetOrientationDegrees(ang)

    def commit(ref, pose):
        rebuild(extra_free={ref})
        x, y, back, ang = pose
        set_pose(by[ref], x, y, back, ang)
        bb = box(by[ref])
        if not free(bb, back):
            restore(ref)
            raise RuntimeError(f"{ref} conflict {pose}")
        occupied[back].append(bb)
        placements[ref] = (x, y, back, ang)
        print(f"{ref}: ({x:.2f}, {y:.2f}) {'B' if back else 'F'} {ang:.0f}°")

    # Fixed poses first. Ignore other movers still at old sites.
    pending = set(movers)
    for ref, pose in FIXED.items():
        if ref not in by:
            continue
        rebuild(extra_free=pending)
        set_pose(by[ref], *pose)
        bb = box(by[ref])
        if not free(bb, pose[2]):
            # diagnose
            bad = []
            for r2, fp2 in by.items():
                if r2 in pending or r2 in placements:
                    continue
                if fp2.IsFlipped() != pose[2]:
                    continue
                if hit(bb, box(fp2)):
                    bad.append(r2)
            restore(ref)
            raise RuntimeError(f"{ref} fixed conflict {pose}: {bad[:12]}")
        occupied[pose[2]].append(bb)
        placements[ref] = pose
        pending.remove(ref)
        print(f"{ref}: ({pose[0]:.2f}, {pose[1]:.2f}) {'B' if pose[2] else 'F'} {pose[3]:.0f}°")

    def grid_search(ref, anchor, max_dist, min_y=RF_Y, angs=(0, 90), backs=(True, False), also_free=()):
        # Free this ref plus same-batch peers that will also move.
        rebuild(extra_free={ref} | set(also_free))
        fp = by[ref]
        best = None
        ax, ay = anchor
        span = int(max_dist * 2) + 1
        for back in backs:
            for ang in angs:
                for dx in [i * 0.5 for i in range(-span, span + 1)]:
                    for dy in [i * 0.5 for i in range(-span, span + 1)]:
                        x, y = ax + dx, ay + dy
                        if y < min_y:
                            continue
                        if math.hypot(dx, dy) > max_dist:
                            continue
                        set_pose(fp, x, y, back, ang)
                        bb = box(fp)
                        if not free(bb, back):
                            continue
                        d = math.hypot(dx, dy)
                        cand = (d, x, y, back, float(ang))
                        if best is None or cand < best:
                            best = cand
        restore(ref)
        return None if best is None else best[1:5]

    for ref in SEARCH_CAPS:
        if ref not in by:
            continue
        peers = [r for r in SEARCH_CAPS if r in pending and r != ref]
        pose = grid_search(ref, u0401, 22.0, also_free=peers)
        if pose is None:
            pose = grid_search(ref, u0401, 35.0, also_free=peers)
        if pose is None:
            raise RuntimeError(f"{ref} failed")
        commit(ref, pose)
        pending.discard(ref)

    for ref in SEARCH_ULPI:
        peers = [r for r in SEARCH_ULPI if r in pending and r != ref]
        pose = grid_search(
            ref,
            (u0501[0], u0501[1] + 12),
            18.0,
            min_y=132.0,
            angs=(0, 90, -90, 180),
            also_free=peers,
        )
        if pose is None:
            raise RuntimeError(f"{ref} failed")
        commit(ref, pose)
        pending.discard(ref)

    for ref in SEARCH_BULK:
        peers = [r for r in SEARCH_BULK if r in pending and r != ref]
        pose = grid_search(ref, l0203, 8.0, angs=(0, 90, 180, 270), also_free=peers)
        if pose is None:
            raise RuntimeError(f"{ref} failed")
        commit(ref, pose)
        pending.discard(ref)

    # Checks
    def dist(a, bref):
        x, y = placements[a][0], placements[a][1]
        p = by[bref].GetPosition()
        return math.hypot(x - pcbnew.ToMM(p.x), y - pcbnew.ToMM(p.y))

    print("CHECK Y0402-U0401", round(dist("Y0402", "U0401"), 2))
    print("CHECK C4901-U0402", round(dist("C4901", "U0402"), 2))
    print("CHECK C4934-U0401", round(dist("C4934", "U0401"), 2))
    print("CHECK R0730-U0501", round(dist("R0730", "U0501"), 2))
    print("CHECK C0569-L0203", round(dist("C0569", "L0203"), 2))
    if dist("Y0402", "U0401") > 10:
        raise RuntimeError("Y0402 > 10 mm")
    for ref in ("Y0402", "Y0404", "C4932", "C4933", "C4934", "R0730", "R0738"):
        if placements[ref][1] < RF_Y:
            raise RuntimeError(f"{ref} in RF island")
    print("CHECK Y0401-U0402", round(dist("Y0401", "U0402"), 2))
    if placements["Y0401"][1] < RF_Y:
        raise RuntimeError("Y0401 in RF island")

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(
        json.dumps({k: list(v) for k, v in sorted(placements.items())}, indent=2),
        encoding="utf-8",
    )
    print("wrote", OUT_JSON, "count", len(placements))

    if write:
        b.Save(str(BOARD))
        print("saved", BOARD)
    else:
        for ref in movers:
            restore(ref)
        print("dry-run ok; re-run with --write to save")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
