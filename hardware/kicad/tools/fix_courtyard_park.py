"""Park remaining overlapping soft parts into free cells board-wide.

Only moves SOFT in soft_soft / hard_soft pairs. R0110 locked.

  python fix_courtyard_park.py --write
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
OUT = Path(r"D:/pascal-build/pcb/courtyard_park.json")
RF_Y = 130.5
GAP = 0.15
CELL = 1.5
SOFT = re.compile(r"^(TP|C|R|D|FB)\d")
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
        nm(edge.GetLeft()) + 0.5,
        nm(edge.GetTop()) + 0.5,
        nm(edge.GetRight()) - 0.5,
        nm(edge.GetBottom()) - 0.5,
    )
    set_pose(by["R0110"], 114.0, 180.0, False, 0.0)

    half = {}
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
        half[ref] = (max(0.15, (bb[2] - bb[0]) * 0.5), max(0.15, (bb[3] - bb[1]) * 0.5))

    for r, f in by.items():
        put_ref(r, f.IsFlipped(), box(f))

    def est(ref, x, y, ang):
        hx, hy = half[ref]
        if abs(ang % 180) > 45 and abs(ang % 180) < 135:
            hx, hy = hy, hx
        return (x - hx, y - hy, x + hx, y + hy)

    def free(bb, back, ignore):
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

    # Precompute candidate slots (digital only), prefer back then front
    slots = []
    for back in (True, False):
        for y in [RF_Y + 1.0 + j * 1.2 for j in range(55)]:
            if y > limits[3] - 0.5:
                break
            for x in [limits[0] + 0.8 + i * 1.2 for i in range(80)]:
                if x > limits[2] - 0.5:
                    break
                slots.append((x, y, back))

    before = pairs()
    print("BEFORE", stats(before), flush=True)

    # Softs involved in soft_soft or hard_soft, highest degree first
    deg = defaultdict(int)
    for _b, a, c in before:
        if a.startswith("MH") or c.startswith("MH"):
            continue
        sa, sc = bool(SOFT.match(a)), bool(SOFT.match(c))
        if sa and not PROTECTED.match(a):
            deg[a] += 1
        if sc and not PROTECTED.match(c):
            deg[c] += 1
    movers = [r for r, d in sorted(deg.items(), key=lambda kv: -kv[1]) if SOFT.match(r)]
    print(f"movers={len(movers)} slots={len(slots)}", flush=True)

    moved = []
    slot_i = 0
    for ref in movers:
        f = by[ref]
        ox, oy = nm(f.GetPosition().x), nm(f.GetPosition().y)
        oa, ob = float(f.GetOrientationDegrees()), f.IsFlipped()
        # Only move if still overlapping
        still = False
        bb0 = boxes[ob][ref]
        for r2, b2 in boxes[ob].items():
            if r2 == ref:
                continue
            if hit(bb0, b2):
                still = True
                break
        if not still:
            continue
        placed = False
        # try remaining slots
        for k in range(slot_i, len(slots)):
            x, y, back = slots[k]
            for ang in (0.0, 90.0):
                ebb = est(ref, x, y, ang)
                if not free(ebb, back, {ref}):
                    continue
                set_pose(f, float(x), float(y), back, ang)
                rbb = box(f)
                if free(rbb, back, {ref}):
                    clear_ref(ref)
                    put_ref(ref, back, rbb)
                    moved.append(ref)
                    slot_i = k + 1
                    placed = True
                    break
                set_pose(f, ox, oy, ob, oa)
            if placed:
                break
        if not placed:
            set_pose(f, ox, oy, ob, oa)
        if len(moved) % 20 == 0 and moved:
            print(f"  parked {len(moved)} … pairs={len(pairs())}", flush=True)

    after = pairs()
    st = stats(after)
    print("AFTER", st, flush=True)
    print(f"moved={len(moved)}", flush=True)
    for a, c in (("R0301", "C0448"), ("C0219", "U0603"), ("R0110", "U0102")):
        still = any({x, y} == {a, c} for _b, x, y in after)
        print(f"  {a}/{c}: {'STILL' if still else 'clear'}", flush=True)

    OUT.write_text(
        json.dumps({"before": stats(before), "after": st, "moved": moved}, indent=2),
        encoding="utf-8",
    )
    print("wrote", OUT, flush=True)

    if write:
        set_pose(by["R0110"], 114.0, 180.0, False, 0.0)
        pcbnew.ZONE_FILLER(b).Fill(b.Zones())
        b.Save(str(BOARD))
        print("saved", flush=True)
        for ref in moved:
            f = by[ref]
            print(
                f'    "{ref}": ({nm(f.GetPosition().x):.3f}, {nm(f.GetPosition().y):.3f}, '
                f"{f.IsFlipped()}, {f.GetOrientationDegrees():.1f}),",
                flush=True,
            )
    else:
        print("dry-run", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
