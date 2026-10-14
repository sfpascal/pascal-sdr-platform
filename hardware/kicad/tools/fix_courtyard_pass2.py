"""Clear remaining courtyard overlaps (fast size-estimate search).

SOFT movers + optional small U/Q/L nudge. R0110 locked. PROTECTED frozen.

  python fix_courtyard_pass2.py --write
"""
from __future__ import annotations

import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parents[3]
BOARD = ROOT / "hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb"
OUT = Path(r"D:/pascal-build/pcb/courtyard_pass2.json")
RF_Y = 130.5
GAP = 0.15
CELL = 2.0
SOFT = re.compile(r"^(TP|C|R|D|FB)\d")
NUDGE_HARD = re.compile(r"^(U0[2-4]\d{2}|U06\d{2}|U08\d{2}|Q\d+|L0[2-3]\d{2})$")
PROTECTED = re.compile(
    r"^(U0501|U0701|U0901|U0101|U0102|R0110|J0101|J0102|J0103|J0601|J110[1-8]|"
    r"J1201|J1202|J1301|J1302|J1303|MH\d|FID\d+|SW\d+|BT\d+|Y0402|T0401)$"
)


def nm(v):
    return pcbnew.ToMM(v)


def box(fp):
    fp.BuildCourtyardCaches()
    layer = pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd
    poly = fp.GetCourtyard(layer)
    bb = poly.BBox() if poly.OutlineCount() else fp.GetBoundingBox(False)
    return nm(bb.GetLeft()), nm(bb.GetTop()), nm(bb.GetRight()), nm(bb.GetBottom())


def hit(a, c, gap=GAP):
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


def cell_keys(bb):
    x0 = int(math.floor((bb[0] - GAP) / CELL))
    y0 = int(math.floor((bb[1] - GAP) / CELL))
    x1 = int(math.floor((bb[2] + GAP) / CELL))
    y1 = int(math.floor((bb[3] + GAP) / CELL))
    for ix in range(x0, x1 + 1):
        for iy in range(y0, y1 + 1):
            yield (ix, iy)


def main() -> int:
    write = "--write" in sys.argv
    b = pcbnew.LoadBoard(str(BOARD))
    by = {f.GetReference(): f for f in b.GetFootprints()}
    edge = b.GetBoardEdgesBoundingBox()
    limits = (
        nm(edge.GetLeft()) + 0.4,
        nm(edge.GetTop()) + 0.4,
        nm(edge.GetRight()) - 0.4,
        nm(edge.GetBottom()) - 0.4,
    )

    set_pose(by["R0110"], 114.0, 180.0, False, 0.0)

    # Footprint half-size at 0° (from current courtyard)
    half = {}
    for r, f in by.items():
        bb = box(f)
        cx = (bb[0] + bb[2]) * 0.5
        cy = (bb[1] + bb[3]) * 0.5
        # undo current rotation for size: use axis-aligned extents as conservative
        hx = max(0.2, (bb[2] - bb[0]) * 0.5)
        hy = max(0.2, (bb[3] - bb[1]) * 0.5)
        half[r] = (hx, hy)

    def est_bb(ref, x, y, ang):
        hx, hy = half[ref]
        if abs(ang % 180) > 45 and abs(ang % 180) < 135:
            hx, hy = hy, hx
        return (x - hx, y - hy, x + hx, y + hy)

    boxes = {False: {}, True: {}}
    grid = {False: defaultdict(set), True: defaultdict(set)}

    def clear_ref(ref):
        for side in (False, True):
            bb = boxes[side].pop(ref, None)
            if bb is None:
                continue
            for k in cell_keys(bb):
                grid[side][k].discard(ref)

    def put_ref(ref, back, bb):
        boxes[back][ref] = bb
        for k in cell_keys(bb):
            grid[back][k].add(ref)

    def rebuild():
        boxes[False].clear()
        boxes[True].clear()
        grid[False].clear()
        grid[True].clear()
        for r, f in by.items():
            put_ref(r, f.IsFlipped(), box(f))
            # refresh half from true box
            bb = boxes[f.IsFlipped()][r]
            half[r] = (max(0.2, (bb[2] - bb[0]) * 0.5), max(0.2, (bb[3] - bb[1]) * 0.5))

    rebuild()

    def free_est(bb, back, ignore):
        if bb[0] < limits[0] or bb[1] < limits[1] or bb[2] > limits[2] or bb[3] > limits[3]:
            return False
        seen = set()
        for k in cell_keys(bb):
            for r2 in grid[back][k]:
                if r2 in ignore or r2 in seen:
                    continue
                seen.add(r2)
                if hit(bb, boxes[back][r2]):
                    return False
        return True

    def pairs():
        out = []
        for back in (False, True):
            refs = list(boxes[back])
            for i, a in enumerate(refs):
                ba = boxes[back][a]
                for c in refs[i + 1 :]:
                    if hit(ba, boxes[back][c]):
                        out.append((back, a, c))
        return out

    def stats(ps):
        st = {"total": len(ps), "soft_soft": 0, "hard_soft": 0, "hard_hard": 0, "mh": 0}
        for _b, a, c in ps:
            if a.startswith("MH") or c.startswith("MH"):
                st["mh"] += 1
            elif SOFT.match(a) and SOFT.match(c):
                st["soft_soft"] += 1
            elif SOFT.match(a) or SOFT.match(c):
                st["hard_soft"] += 1
            else:
                st["hard_hard"] += 1
        return st

    def commit(ref, x, y, back, ang):
        f = by[ref]
        set_pose(f, x, y, back, ang)
        bb = box(f)
        clear_ref(ref)
        put_ref(ref, back, bb)
        half[ref] = (max(0.2, (bb[2] - bb[0]) * 0.5), max(0.2, (bb[3] - bb[1]) * 0.5))
        return True

    def rehome(ref: str, allow_hard: bool = False, park: bool = False) -> bool:
        if PROTECTED.match(ref):
            return False
        soft = bool(SOFT.match(ref))
        if not soft and not (allow_hard and NUDGE_HARD.match(ref)):
            return False
        f = by[ref]
        ox, oy = nm(f.GetPosition().x), nm(f.GetPosition().y)
        oa, ob = float(f.GetOrientationDegrees()), f.IsFlipped()
        best = None
        for rad, step in ((14, 1), (24, 2)):
            for back in (ob, not ob):
                for ang in (oa, 0.0, 90.0):
                    for dx in range(-rad, rad + 1, step):
                        for dy in range(-rad, rad + 1, step):
                            if math.hypot(dx, dy) > rad:
                                continue
                            x, y = ox + dx, oy + dy
                            if y < RF_Y and oy >= RF_Y:
                                continue
                            if oy < RF_Y and y >= RF_Y and soft:
                                continue
                            ebb = est_bb(ref, x, y, ang)
                            if free_est(ebb, back, {ref}):
                                cand = (0 if back == ob else 1, math.hypot(dx, dy), x, y, back, ang)
                                if best is None or cand[:2] < best[:2]:
                                    best = cand
                    if best and best[1] <= 5:
                        break
                if best and best[1] <= 5:
                    break
            if best is not None:
                break
        if best is None and park:
            for y in [133.0 + j * 1.5 for j in range(42)]:
                if y > 194:
                    break
                for x in [102.0 + i * 1.5 for i in range(14)]:
                    for ang in (0.0, 90.0):
                        for back in (True, False):
                            ebb = est_bb(ref, x, y, ang)
                            if free_est(ebb, back, {ref}):
                                best = (3, 200, x, y, back, ang)
                                break
                        if best and best[0] == 3:
                            break
                    if best and best[0] == 3:
                        break
                if best and best[0] == 3:
                    break
        if best is None:
            return False
        # verify with real courtyard once
        set_pose(f, float(best[2]), float(best[3]), best[4], best[5])
        rbb = box(f)
        if not free_est(rbb, best[4], {ref}):
            # reject and restore
            set_pose(f, ox, oy, ob, oa)
            return False
        clear_ref(ref)
        put_ref(ref, best[4], rbb)
        half[ref] = (max(0.2, (rbb[2] - rbb[0]) * 0.5), max(0.2, (rbb[3] - rbb[1]) * 0.5))
        return True

    before = pairs()
    print("BEFORE", stats(before), flush=True)
    moved = []

    for rnd in range(12):
        ps = pairs()
        deg = defaultdict(int)
        must = set()
        hard_nudge = set()
        for _b, a, c in ps:
            if a.startswith("MH") or c.startswith("MH"):
                continue
            sa, sc = bool(SOFT.match(a)), bool(SOFT.match(c))
            if sa and not PROTECTED.match(a):
                must.add(a)
                if sc:
                    deg[a] += 1
            if sc and not PROTECTED.match(c):
                must.add(c)
                if sa:
                    deg[c] += 1
            if not sa and not sc:
                if NUDGE_HARD.match(a) and not PROTECTED.match(a):
                    hard_nudge.add(a)
                if NUDGE_HARD.match(c) and not PROTECTED.match(c):
                    hard_nudge.add(c)
        order = sorted(must, key=lambda r: -deg[r])
        use_park = rnd >= 2
        print(
            f"round {rnd+1}: pairs={len(ps)} soft={len(order)} hard={len(hard_nudge)} park={use_park}",
            flush=True,
        )
        n = 0
        for ref in order:
            if rehome(ref, allow_hard=False, park=use_park):
                n += 1
                moved.append(ref)
        hn = 0
        if n < 10 and hard_nudge:
            for ref in sorted(hard_nudge):
                if rehome(ref, allow_hard=True, park=False):
                    hn += 1
                    moved.append(ref)
        print(f"  rehomed soft={n} hard={hn}", flush=True)
        if n + hn == 0:
            break

    after = pairs()
    st = stats(after)
    print("AFTER", st, flush=True)
    hh = [
        [a, c]
        for _b, a, c in after
        if not SOFT.match(a)
        and not SOFT.match(c)
        and not (a.startswith("MH") or c.startswith("MH"))
    ]
    mh = [[a, c] for _b, a, c in after if a.startswith("MH") or c.startswith("MH")]
    print("hard_hard:", len(hh), flush=True)
    for a, c in hh:
        print(f"  {a}/{c}", flush=True)
    print("mh:", len(mh), flush=True)
    for a, c in mh:
        print(f"  {a}/{c}", flush=True)
    for a, c in (("R0301", "C0448"), ("C0219", "U0603"), ("R0110", "U0102")):
        still = any({x, y} == {a, c} for _b, x, y in after)
        print(f"  {a}/{c}: {'STILL' if still else 'clear'}", flush=True)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(
        json.dumps(
            {
                "before": stats(before),
                "after": st,
                "moved_n": len(set(moved)),
                "hard_hard": hh,
                "mh": mh,
                "remaining_hard_soft": [
                    [a, c]
                    for _b, a, c in after
                    if (bool(SOFT.match(a)) ^ bool(SOFT.match(c)))
                    and not (a.startswith("MH") or c.startswith("MH"))
                ],
                "remaining_soft_soft": [
                    [a, c] for _b, a, c in after if SOFT.match(a) and SOFT.match(c)
                ][:100],
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print("wrote", OUT, flush=True)

    if write:
        # Ensure R0110 still locked
        commit("R0110", 114.0, 180.0, False, 0.0)
        pcbnew.ZONE_FILLER(b).Fill(b.Zones())
        b.Save(str(BOARD))
        print("saved", flush=True)
        seen = set()
        for ref in moved:
            if ref in seen:
                continue
            seen.add(ref)
            f = by[ref]
            print(
                f'    "{ref}": ({nm(f.GetPosition().x):.3f}, {nm(f.GetPosition().y):.3f}, '
                f"{f.IsFlipped()}, {f.GetOrientationDegrees():.1f}),",
                flush=True,
            )
        f = by["R0110"]
        print(
            f'    "R0110": ({nm(f.GetPosition().x):.3f}, {nm(f.GetPosition().y):.3f}, '
            f"{f.IsFlipped()}, {f.GetOrientationDegrees():.1f}),",
            flush=True,
        )
    else:
        print("dry-run; --write to save", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
