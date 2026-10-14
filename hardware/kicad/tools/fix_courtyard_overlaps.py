"""Clear same-side courtyard overlaps by nudging soft parts only.

Protected (never move): BGA/GPPO/Type-C/J0601/J1303/MH*/FID*/R0110/Y0402…
Uses full same-side collision (soft+hard). Fast 1 mm grid, few rounds.

  python fix_courtyard_overlaps.py           # audit only
  python fix_courtyard_overlaps.py --write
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
OUT = Path(r"D:/pascal-build/pcb/courtyard_overlaps.json")
RF_Y = 130.5
GAP = 0.15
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

    # Restore R0110 Kelvin pose (must not sit on U0102)
    r0110 = by["R0110"]
    set_pose(r0110, 114.0, 180.0, False, 0.0)
    print("R0110 locked (114,180) F")

    def pairs():
        out = []
        for back in (False, True):
            refs = [r for r, f in by.items() if f.IsFlipped() == back]
            bbs = {r: box(by[r]) for r in refs}
            rl = list(bbs)
            for i in range(len(rl)):
                for j in range(i + 1, len(rl)):
                    a, c = rl[i], rl[j]
                    if a.startswith("FID") and c.startswith("FID"):
                        continue
                    if hit(bbs[a], bbs[c]):
                        out.append((back, a, c))
        return out

    def stats(ps):
        ss = hs = hh = mh = 0
        for _b, a, c in ps:
            if a.startswith("MH") or c.startswith("MH"):
                mh += 1
            elif SOFT.match(a) and SOFT.match(c):
                ss += 1
            elif (not SOFT.match(a)) and (not SOFT.match(c)):
                hh += 1
            else:
                hs += 1
        return {"total": len(ps), "soft_soft": ss, "hard_soft": hs, "hard_hard": hh, "mh": mh}

    # Cached courtyards per side for speed
    cache = {False: {}, True: {}}

    def rebuild_cache():
        cache[False].clear()
        cache[True].clear()
        for r, f in by.items():
            cache[f.IsFlipped()][r] = box(f)

    rebuild_cache()

    def free(bb, back, ignore):
        if bb[0] < limits[0] or bb[1] < limits[1] or bb[2] > limits[2] or bb[3] > limits[3]:
            return False
        for r2, b2 in cache[back].items():
            if r2 in ignore:
                continue
            if hit(bb, b2):
                return False
        return True

    def rehome(ref: str) -> bool:
        if PROTECTED.match(ref) or not SOFT.match(ref):
            return False
        f = by[ref]
        ox, oy = nm(f.GetPosition().x), nm(f.GetPosition().y)
        oa, ob = float(f.GetOrientationDegrees()), f.IsFlipped()
        best = None
        for back in (ob, not ob):
            for ang in (oa, 0.0, 90.0):
                for dx in range(-14, 15):
                    for dy in range(-14, 15):
                        if math.hypot(dx, dy) > 14:
                            continue
                        x, y = ox + dx, oy + dy
                        if y < RF_Y and oy >= RF_Y:
                            continue
                        set_pose(f, float(x), float(y), back, ang)
                        bb = box(f)
                        if free(bb, back, {ref}):
                            cand = (0 if back == ob else 1, math.hypot(dx, dy), float(x), float(y), back, ang, bb)
                            if best is None or cand[:2] < best[:2]:
                                best = cand
                if best and best[1] <= 6:
                    break
            if best and best[1] <= 6:
                break
        if best is None:
            for k in range(120):
                x = 105.0 + (k % 12) * 2.2
                y = 142.0 + (k // 12) * 2.2
                if y > 193:
                    break
                for ang in (0.0, 90.0):
                    for back in (True, False):
                        set_pose(f, float(x), float(y), back, ang)
                        bb = box(f)
                        if free(bb, back, {ref}):
                            best = (2, 99, float(x), float(y), back, ang, bb)
                            break
                    if best and best[0] == 2:
                        break
                if best and best[0] == 2:
                    break
        if best is None:
            set_pose(f, ox, oy, ob, oa)
            return False
        set_pose(f, best[2], best[3], best[4], best[5])
        # update cache: remove from old side, add to new
        for side in (False, True):
            cache[side].pop(ref, None)
        cache[best[4]][ref] = best[6]
        return True

    rebuild_cache()
    before = pairs()
    print("BEFORE", stats(before))
    moved = []

    # Clear softs that overlap R0110 after lock
    rb = box(r0110)
    for r, f in list(by.items()):
        if r == "R0110" or f.IsFlipped() or not SOFT.match(r) or PROTECTED.match(r):
            continue
        if hit(rb, cache[False].get(r, box(f))):
            if rehome(r):
                moved.append(r)
                print("  clear R0110:", r)

    for rnd in range(6):
        ps = pairs()
        # soft to move: softs in hard_soft or high soft_soft degree
        deg = defaultdict(int)
        must = set()
        for _b, a, c in ps:
            if a.startswith("MH") or c.startswith("MH"):
                continue
            sa, sc = bool(SOFT.match(a)), bool(SOFT.match(c))
            if sa and not sc and not PROTECTED.match(a):
                must.add(a)
            if sc and not sa and not PROTECTED.match(c):
                must.add(c)
            if sa and sc:
                deg[a] += 1
                deg[c] += 1
        # add top soft-soft offenders
        for r, d in sorted(deg.items(), key=lambda kv: -kv[1]):
            if PROTECTED.match(r) or not SOFT.match(r):
                continue
            must.add(r)
            if len(must) > 120 + rnd * 40:
                break
        print(f"round {rnd+1}: pairs={len(ps)} movers={len(must)}")
        n = 0
        for ref in sorted(must):
            if rehome(ref):
                n += 1
                moved.append(ref)
        print(f"  rehomed {n}")
        if n == 0:
            break

    after = pairs()
    st = stats(after)
    print("AFTER", st)
    for a, c in (("R0301", "C0448"), ("C0219", "U0603"), ("R0110", "U0102")):
        still = any({x, y} == {a, c} for _b, x, y in after)
        print(f"  {a}/{c}: {'STILL' if still else 'clear'}")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(
        json.dumps(
            {
                "before": stats(before),
                "after": st,
                "moved_n": len(set(moved)),
                "remaining_hard_soft": [
                    [a, c]
                    for _b, a, c in after
                    if (bool(SOFT.match(a)) ^ bool(SOFT.match(c)))
                    and not (a.startswith("MH") or c.startswith("MH"))
                ][:60],
                "remaining_soft_soft_n": st["soft_soft"],
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print("wrote", OUT)

    if write:
        pcbnew.ZONE_FILLER(b).Fill(b.Zones())
        b.Save(str(BOARD))
        print("saved")
        # emit unique moved poses
        seen = set()
        for ref in moved:
            if ref in seen:
                continue
            seen.add(ref)
            f = by[ref]
            print(
                f'    "{ref}": ({nm(f.GetPosition().x):.3f}, {nm(f.GetPosition().y):.3f}, '
                f"{f.IsFlipped()}, {f.GetOrientationDegrees():.1f}),"
            )
        f = by["R0110"]
        print(
            f'    "R0110": ({nm(f.GetPosition().x):.3f}, {nm(f.GetPosition().y):.3f}, '
            f"{f.IsFlipped()}, {f.GetOrientationDegrees():.1f}),"
        )
    else:
        print("dry-run; --write to save")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
