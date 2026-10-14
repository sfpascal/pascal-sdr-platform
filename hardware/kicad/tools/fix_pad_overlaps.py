"""Clear same-side pad bounding-box overlaps (real copper interference).

Moves SOFT parts only; R0110 locked; PROTECTED frozen.

  python fix_pad_overlaps.py --write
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
OUT = Path(r"D:/pascal-build/pcb/pad_overlaps.json")
RF_Y = 130.5
GAP = 0.10  # pad clearance target
CELL = 1.5
SOFT = re.compile(r"^(TP|C|R|D|FB)\d")
PROTECTED = re.compile(
    r"^(U0501|U0701|U0901|U0101|U0102|R0110|J0101|J0102|J0103|J0601|J110[1-8]|"
    r"J1201|J1202|J1301|J1302|J1303|MH\d|FID\d+|SW\d+|BT\d+|Y0402|T0401)$"
)


def nm(v):
    return pcbnew.ToMM(v)


def pad_box(fp):
    xs, ys = [], []
    for p in fp.Pads():
        pb = p.GetBoundingBox()
        xs += [nm(pb.GetLeft()), nm(pb.GetRight())]
        ys += [nm(pb.GetTop()), nm(pb.GetBottom())]
    if not xs:
        bb = fp.GetBoundingBox(False, False)
        return nm(bb.GetLeft()), nm(bb.GetTop()), nm(bb.GetRight()), nm(bb.GetBottom())
    return min(xs), min(ys), max(xs), max(ys)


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

    boxes = {False: {}, True: {}}
    grid = {False: defaultdict(set), True: defaultdict(set)}
    half = {}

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
        put_ref(r, f.IsFlipped(), pad_box(f))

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
                for c in refs[i + 1 :]:
                    if hit(boxes[back][a], boxes[back][c]):
                        out.append((back, a, c))
        return out

    before = pairs()
    print("BEFORE pad pairs", len(before), flush=True)
    for _b, a, c in before:
        print(f"  {a}/{c}", flush=True)

    movers = []
    for _b, a, c in before:
        for r in (a, c):
            if SOFT.match(r) and not PROTECTED.match(r) and r not in movers:
                movers.append(r)
            elif (
                not SOFT.match(r)
                and not PROTECTED.match(r)
                and r.startswith(("U0", "Q", "L0", "Y0"))
            ):
                if r not in movers:
                    movers.append(r)

    moved = []
    slots = []
    for back in (True, False):
        for y in [RF_Y + 1.0 + j * 1.1 for j in range(58)]:
            if y > limits[3] - 0.4:
                break
            for x in [limits[0] + 0.7 + i * 1.1 for i in range(90)]:
                if x > limits[2] - 0.4:
                    break
                slots.append((x, y, back))

    for ref in movers:
        f = by[ref]
        ox, oy = nm(f.GetPosition().x), nm(f.GetPosition().y)
        oa, ob = float(f.GetOrientationDegrees()), f.IsFlipped()
        # still overlapping?
        if not any(hit(boxes[ob][ref], boxes[ob][r2]) for r2 in boxes[ob] if r2 != ref):
            continue
        hx, hy = half[ref]
        best = None
        # local first
        for back in (ob, not ob):
            for ang in (oa, 0.0, 90.0, 180.0):
                ahx, ahy = (hy, hx) if abs(ang % 180) > 45 and abs(ang % 180) < 135 else (hx, hy)
                for dx in range(-20, 21):
                    for dy in range(-20, 21):
                        if math.hypot(dx, dy) > 20:
                            continue
                        x, y = ox + dx * 0.5, oy + dy * 0.5
                        if y < RF_Y and oy >= RF_Y:
                            continue
                        bb = (x - ahx, y - ahy, x + ahx, y + ahy)
                        if free(bb, back, {ref}):
                            cand = (0 if back == ob else 1, math.hypot(dx, dy) * 0.5, x, y, back, ang)
                            if best is None or cand[:2] < best[:2]:
                                best = cand
                if best and best[1] <= 4:
                    break
            if best and best[1] <= 4:
                break
        if best is None:
            for x, y, back in slots:
                for ang in (0.0, 90.0):
                    ahx, ahy = (hy, hx) if abs(ang % 180) > 45 and abs(ang % 180) < 135 else (hx, hy)
                    bb = (x - ahx, y - ahy, x + ahx, y + ahy)
                    if free(bb, back, {ref}):
                        best = (3, 99, x, y, back, ang)
                        break
                if best and best[0] == 3:
                    break
        if best is None:
            print(f"  FAIL {ref}", flush=True)
            continue
        set_pose(f, float(best[2]), float(best[3]), best[4], best[5])
        rbb = pad_box(f)
        if not free(rbb, best[4], {ref}):
            set_pose(f, ox, oy, ob, oa)
            print(f"  REJECT {ref}", flush=True)
            continue
        clear_ref(ref)
        put_ref(ref, best[4], rbb)
        moved.append(ref)
        print(f"  moved {ref} -> ({best[2]:.2f},{best[3]:.2f}) back={best[4]}", flush=True)

    after = pairs()
    print("AFTER pad pairs", len(after), flush=True)
    for _b, a, c in after:
        print(f"  {a}/{c}", flush=True)

    OUT.write_text(
        json.dumps(
            {
                "before": [[a, c] for _b, a, c in before],
                "after": [[a, c] for _b, a, c in after],
                "moved": moved,
            },
            indent=2,
        ),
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
        f = by["R0110"]
        print(
            f'    "R0110": ({nm(f.GetPosition().x):.3f}, {nm(f.GetPosition().y):.3f}, '
            f"{f.IsFlipped()}, {f.GetOrientationDegrees():.1f}),",
            flush=True,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
