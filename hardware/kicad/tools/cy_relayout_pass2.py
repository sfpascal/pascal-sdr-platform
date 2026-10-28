"""CY Pass2 — hard_hard directed micro-push + QSPI corridor + R1300/06 + F25-PWR.

Authority: Fei t40u 1.12 CY full non-HMI re-layout + confirmation package 2026-10-26.
Hard locks: J1201/J1202/SW120*/display HMI; prefer NOT move U0501/U0901/U0701
  (tiny nudge only if sole fix — documented).
Copper gates unchanged. Dry-run default; --write saves PCB + JSON + MD.
"""
from __future__ import annotations

import json
import math
import re
import shutil
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parents[3]
BOARD = ROOT / "hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb"
OUT_JSON = Path(r"D:/pascal-build/pcb/cy_relayout_pass2.json")
BAK_DIR = Path(r"D:/pascal-build/pcb")
DOC = ROOT / "docs/specs/cy-relayout-pass2-2026-10-26.md"
REPO_BAK = ROOT / "hardware/kicad/pascal-sdr-min/_bak"

GAP = 0.15
CELL = 2.0
RF_Y = 130.5
SOFT = re.compile(r"^(TP|C|R|D|FB)\d")
PROTECTED = re.compile(
    r"^(U0501|U0701|U0901|U0101|U0102|R0110|J0101|J0102|J0103|J0601|J110[1-8]|"
    r"J1201|J1202|J1301|J1302|J1303|MH\d+|FID\d+|SW\d+|BT\d+|Y0402|T0401|"
    r"TP096[2-5]|TP0463)$"
)
ANCHOR_PREF = {"U0501", "U0701", "U0901"}
DISPLAY_KEEP = {
    "R1305", "R1310", "R1312", "R1307", "R1309", "R1313", "R1314", "R1315",
    "R1301", "R1303", "R1308", "R1302", "R1304",
}
WEST_SGM = ("R1300", "R1306")
TPS65400 = "U0203"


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


def overlap_xy(a, c):
    """Positive = penetrating; negative = clearance on that axis."""
    ox = min(a[2], c[2]) - max(a[0], c[0])
    oy = min(a[3], c[3]) - max(a[1], c[1])
    return ox, oy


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


def pose_dict(fp):
    p = fp.GetPosition()
    return {
        "x": round(nm(p.x), 3),
        "y": round(nm(p.y), 3),
        "rot": round(fp.GetOrientationDegrees(), 1),
        "back": bool(fp.IsFlipped()),
    }


def is_soft(r):
    return bool(SOFT.match(r))


def move_priority(ref: str) -> int:
    if PROTECTED.match(ref) or ref in ANCHOR_PREF:
        return 1000
    if ref.startswith("L"):
        return 10
    if ref.startswith("Q") or ref.startswith("Y"):
        return 20
    if ref.startswith("U"):
        return 30
    return 50


def main() -> int:
    write = "--write" in sys.argv
    try:
        open(BOARD, "r+b").close()
    except OSError as e:
        raise SystemExit(f"PCB locked — quit KiCad first: {e}")

    b = pcbnew.LoadBoard(str(BOARD))
    by = {f.GetReference(): f for f in b.GetFootprints()}
    edge = b.GetBoardEdgesBoundingBox()
    limits = (
        nm(edge.GetLeft()) + 0.4,
        nm(edge.GetTop()) + 0.4,
        nm(edge.GetRight()) - 0.4,
        nm(edge.GetBottom()) - 0.4,
    )
    j1201 = by["J1201"]
    jx, jy = nm(j1201.GetPosition().x), nm(j1201.GetPosition().y)
    u0501 = by["U0501"]
    ux, uy = nm(u0501.GetPosition().x), nm(u0501.GetPosition().y)
    # SoC courtyard south edge for corridor
    u0501_bb = box(u0501)

    half = {}
    for r, f in by.items():
        bb = box(f)
        half[r] = (max(0.2, (bb[2] - bb[0]) * 0.5), max(0.2, (bb[3] - bb[1]) * 0.5))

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
            bb = box(f)
            put_ref(r, f.IsFlipped(), bb)
            half[r] = (max(0.2, (bb[2] - bb[0]) * 0.5), max(0.2, (bb[3] - bb[1]) * 0.5))

    rebuild()

    def free_est(bb, back, ignore, only_vs=None):
        """If only_vs set, only check collision vs those refs (plus always board limits)."""
        if bb[0] < limits[0] or bb[1] < limits[1] or bb[2] > limits[2] or bb[3] > limits[3]:
            return False
        seen = set()
        for k in cell_keys(bb):
            for r2 in grid[back][k]:
                if r2 in ignore or r2 in seen:
                    continue
                if only_vs is not None and r2 not in only_vs:
                    continue
                seen.add(r2)
                if hit(bb, boxes[back][r2]):
                    return False
        return True

    def free_real(ref, back, ignore):
        """Use actual courtyard after pose set."""
        f = by[ref]
        bb = box(f)
        return free_est(bb, back, ignore), bb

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
            elif is_soft(a) and is_soft(c):
                st["soft_soft"] += 1
            elif is_soft(a) or is_soft(c):
                st["hard_soft"] += 1
            else:
                st["hard_hard"] += 1
        return st

    moves = []
    anchor_nudges = []

    def commit_move(ref, f, before_pose, back, phase, note=""):
        rbb = box(f)
        clear_ref(ref)
        put_ref(ref, back, rbb)
        half[ref] = (max(0.2, (rbb[2] - rbb[0]) * 0.5), max(0.2, (rbb[3] - rbb[1]) * 0.5))
        after_pose = pose_dict(f)
        # skip no-ops
        if (
            abs(after_pose["x"] - before_pose["x"]) < 0.05
            and abs(after_pose["y"] - before_pose["y"]) < 0.05
            and after_pose["back"] == before_pose["back"]
            and abs(after_pose["rot"] - before_pose["rot"]) < 0.5
        ):
            return False
        moves.append(
            {"ref": ref, "phase": phase, "before": before_pose, "after": after_pose, "note": note}
        )
        print(
            f"  MOVE {ref} [{phase}]: ({before_pose['x']},{before_pose['y']}) -> "
            f"({after_pose['x']},{after_pose['y']}) {'B' if after_pose['back'] else 'F'} {note}",
            flush=True,
        )
        return True

    before = pairs()
    before_st = stats(before)
    print("BEFORE", before_st, flush=True)

    # ========== Phase B first: directed HH push (most pairs only need 0.05-0.5mm) ==========
    print("Phase B: directed hard_hard separation push", flush=True)

    def directed_push(mover, other, phase="B_hh_push"):
        if mover not in by or other not in by:
            return False
        if PROTECTED.match(mover) and mover not in ANCHOR_PREF:
            return False
        f = by[mover]
        g = by[other]
        if f.IsFlipped() != g.IsFlipped():
            return False
        ox, oy = nm(f.GetPosition().x), nm(f.GetPosition().y)
        oa, ob = float(f.GetOrientationDegrees()), f.IsFlipped()
        before_pose = pose_dict(f)
        ba = box(f)
        bc = boxes[ob].get(other) or box(g)
        ovx, ovy = overlap_xy(ba, bc)
        if not hit(ba, bc):
            return False

        # Axis of least penetration (most negative or smaller positive) is the separation axis
        # Push mover away from other along that axis.
        mx = (ba[0] + ba[2]) * 0.5
        my = (ba[1] + ba[3]) * 0.5
        cx = (bc[0] + bc[2]) * 0.5
        cy = (bc[1] + bc[3]) * 0.5

        # Required extra clearance on each axis to clear GAP
        need_x = ovx + GAP + 0.05  # how much more center-separation in X if we separate on X
        need_y = ovy + GAP + 0.05

        candidates = []
        # Prefer separating on the axis that already almost clears
        if ovy <= ovx:
            # separate in Y
            direction = 1.0 if my >= cy else -1.0
            # for near-miss (ovy ~ -0.1), need_y is small positive ~0.1
            dist = max(0.2, need_y) if ovy > -GAP else max(0.2, GAP + ovy + 0.05)
            # also try a few larger pushes if blocked
            for d in [dist, dist + 0.3, dist + 0.6, dist + 1.0, dist + 1.5, dist + 2.5, dist + 4.0]:
                if mover in ANCHOR_PREF and d > 1.0:
                    break
                candidates.append((ox, oy + direction * d, f"Y{direction*d:+.2f}"))
        if ovx <= ovy + 0.5:  # also try X
            direction = 1.0 if mx >= cx else -1.0
            dist = max(0.2, need_x) if ovx > -GAP else max(0.2, GAP + ovx + 0.05)
            for d in [dist, dist + 0.3, dist + 0.6, dist + 1.0, dist + 1.5, dist + 2.5, dist + 4.0]:
                if mover in ANCHOR_PREF and d > 1.0:
                    break
                candidates.append((ox + direction * d, oy, f"X{direction*d:+.2f}"))
        # diagonal fallback
        dx = mx - cx
        dy = my - cy
        nrm = math.hypot(dx, dy) or 1.0
        for d in (0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0):
            if mover in ANCHOR_PREF and d > 1.0:
                break
            candidates.append((ox + dx / nrm * d, oy + dy / nrm * d, f"diag{d:.1f}"))

        for x, y, tag in candidates:
            if y < RF_Y and oy >= RF_Y:
                continue
            if y >= RF_Y and oy < RF_Y:
                continue
            set_pose(f, float(x), float(y), ob, oa)
            ok, rbb = free_real(mover, ob, {mover})
            # Accept if: no longer hits `other`, and does not create NEW hard_hard with other hards
            # Soft collisions allowed temporarily (Phase D cleans).
            if not ok:
                # check if only softs collide
                soft_only = True
                hard_hit = False
                still_other = False
                seen = set()
                for k in cell_keys(rbb):
                    for r2 in grid[ob][k]:
                        if r2 in {mover} or r2 in seen:
                            continue
                        seen.add(r2)
                        if hit(rbb, boxes[ob][r2]):
                            if r2 == other:
                                still_other = True
                            elif is_soft(r2):
                                pass
                            else:
                                soft_only = False
                                hard_hit = True
                if still_other or hard_hit:
                    set_pose(f, ox, oy, ob, oa)
                    continue
                # soft-only collisions: accept
            else:
                soft_only = True

            # verify cleared vs other
            if hit(rbb, bc if other not in boxes[ob] else boxes[ob][other]):
                # refresh other box
                if hit(rbb, box(g)):
                    set_pose(f, ox, oy, ob, oa)
                    continue

            note = f"vs {other} {tag}"
            if mover in ANCHOR_PREF:
                anchor_nudges.append(
                    {
                        "ref": mover,
                        "before": before_pose,
                        "after": pose_dict(f),
                        "dist": round(math.hypot(x - ox, y - oy), 3),
                    }
                )
                note += " ANCHOR_TINY_NUDGE"
            if commit_move(mover, f, before_pose, ob, phase, note=note):
                return True
            set_pose(f, ox, oy, ob, oa)
            return False

        set_pose(f, ox, oy, ob, oa)
        return False

    for rnd in range(15):
        ps = pairs()
        hh_pairs = []
        for back, a, c in ps:
            if a.startswith("MH") or c.startswith("MH"):
                continue
            if is_soft(a) or is_soft(c):
                continue
            if PROTECTED.match(a) and PROTECTED.match(c):
                continue  # HMI/entry locked pair
            hh_pairs.append((back, a, c))

        def pair_key(t):
            _b, a, c = t
            return (min(move_priority(a), move_priority(c)), max(move_priority(a), move_priority(c)))

        hh_pairs.sort(key=pair_key)
        n = 0
        tried = set()
        for _b, a, c in hh_pairs:
            pa, pc = move_priority(a), move_priority(c)
            if pa <= pc:
                order = [a, c]
            else:
                order = [c, a]
            for mover in order:
                other = c if mover == a else a
                key = (mover, other)
                if key in tried:
                    continue
                tried.add(key)
                if PROTECTED.match(mover) and mover not in ANCHOR_PREF:
                    continue
                if directed_push(mover, other):
                    n += 1
                    break
        st = stats(pairs())
        print(f"  round {rnd+1}: hh={len(hh_pairs)} moved={n} {st}", flush=True)
        if n == 0:
            break

    def force_push(mover, other, phase="B2_hh_force"):
        """Push mover away from other along separation axis; allow soft collisions."""
        if mover not in by or other not in by:
            return False
        if PROTECTED.match(mover) and mover not in ANCHOR_PREF:
            return False
        f = by[mover]
        g = by[other]
        if f.IsFlipped() != g.IsFlipped():
            return False
        ox, oy = nm(f.GetPosition().x), nm(f.GetPosition().y)
        oa, ob = float(f.GetOrientationDegrees()), f.IsFlipped()
        before_pose = pose_dict(f)
        ba, bc = box(f), box(g)
        if not hit(ba, bc):
            return False
        mx = (ba[0] + ba[2]) * 0.5
        my = (ba[1] + ba[3]) * 0.5
        cx = (bc[0] + bc[2]) * 0.5
        cy = (bc[1] + bc[3]) * 0.5
        ovx, ovy = overlap_xy(ba, bc)
        cands = []
        if ovy <= ovx:
            direction = 1.0 if my >= cy else -1.0
            for d in (0.3, 0.6, 1.0, 1.5, 2.0, 3.0, 4.0, 5.0, 7.0):
                cands.append((ox, oy + direction * d))
        if ovx <= ovy + 0.5:
            direction = 1.0 if mx >= cx else -1.0
            for d in (0.3, 0.6, 1.0, 1.5, 2.0, 3.0, 4.0, 5.0, 7.0):
                cands.append((ox + direction * d, oy))
        dx, dy = mx - cx, my - cy
        nrm = math.hypot(dx, dy) or 1.0
        for d in (1.0, 2.0, 3.0, 5.0, 7.0):
            cands.append((ox + dx / nrm * d, oy + dy / nrm * d))
        for x, y in cands:
            if mover in ANCHOR_PREF and math.hypot(x - ox, y - oy) > 1.0:
                continue
            if (oy >= RF_Y and y < RF_Y) or (oy < RF_Y and y >= RF_Y):
                continue
            set_pose(f, float(x), float(y), ob, oa)
            rbb = box(f)
            if rbb[0] < limits[0] or rbb[2] > limits[2] or rbb[1] < limits[1] or rbb[3] > limits[3]:
                set_pose(f, ox, oy, ob, oa)
                continue
            # must clear other; may hit softs; must not hit other hards
            if hit(rbb, box(g)):
                set_pose(f, ox, oy, ob, oa)
                continue
            hard_hit = False
            for k in cell_keys(rbb):
                for r2 in grid[ob][k]:
                    if r2 in (mover, other):
                        continue
                    if hit(rbb, boxes[ob][r2]) and not is_soft(r2):
                        hard_hit = True
                        break
                if hard_hit:
                    break
            if hard_hit:
                set_pose(f, ox, oy, ob, oa)
                continue
            note = f"force vs {other}"
            if commit_move(mover, f, before_pose, ob, phase, note=note):
                return True
            set_pose(f, ox, oy, ob, oa)
            return False
        set_pose(f, ox, oy, ob, oa)
        return False

    # ========== Phase B2: stubborn HH with larger push ==========
    print("Phase B2: stubborn HH larger/force push", flush=True)
    for rnd in range(8):
        ps = pairs()
        hh_pairs = []
        for back, a, c in ps:
            if a.startswith("MH") or c.startswith("MH"):
                continue
            if is_soft(a) or is_soft(c):
                continue
            if PROTECTED.match(a) and PROTECTED.match(c):
                continue
            hh_pairs.append((a, c))
        n = 0
        for a, c in hh_pairs:
            pa, pc = move_priority(a), move_priority(c)
            movers = [a, c] if pa <= pc else [c, a]
            for mover in movers:
                other = c if mover == a else a
                if PROTECTED.match(mover) and mover not in ANCHOR_PREF:
                    continue
                if directed_push(mover, other, phase="B2_hh_push") or force_push(mover, other):
                    n += 1
                    break
        st = stats(pairs())
        print(f"  B2 round {rnd+1}: hh={len(hh_pairs)} moved={n} {st}", flush=True)
        if n == 0:
            break


    # ========== Phase B3: power-inductor cluster sequential unlock ==========
    print("Phase B3: L020x/L030x/U0310 cluster sequential unlock", flush=True)
    # Ordered movers: clear blockers first, then the jammed part
    seq = [
        ("L0204", "L0203", +1.0, 0.0),
        ("L0204", "L0203", +2.0, 0.0),
        ("L0304", "L0203", 0.0, -1.5),
        ("L0304", "L0202", -1.5, 0.0),
        ("L0203", "U0203", +1.5, 0.0),
        ("L0203", "U0203", +2.5, +1.0),
        ("L0202", "L0304", -2.0, 0.0),
        ("L0302", "U0310", +1.5, 0.0),
        ("L0302", "U0310", +2.5, +1.0),
        ("U0301", "L0302", +1.0, 0.0),
        ("U0310", "U0204", 0.0, -1.5),
        ("U0115", "U0214", +1.5, 0.0),
        ("U0115", "U0214", 0.0, +2.0),
        ("U0214", "U0115", -1.5, 0.0),
    ]
    for mover, other, dx, dy in seq:
        if mover not in by or other not in by:
            continue
        if PROTECTED.match(mover):
            continue
        f = by[mover]
        g = by[other]
        if f.IsFlipped() != g.IsFlipped():
            continue
        ox, oy = nm(f.GetPosition().x), nm(f.GetPosition().y)
        oa, ob = float(f.GetOrientationDegrees()), f.IsFlipped()
        before_pose = pose_dict(f)
        if not hit(box(f), box(g)) and abs(dx) + abs(dy) < 2.5:
            # only force-move if still colliding (or large planned unlock)
            continue
        x, y = ox + dx, oy + dy
        set_pose(f, float(x), float(y), ob, oa)
        rbb = box(f)
        if rbb[0] < limits[0] or rbb[2] > limits[2] or rbb[1] < limits[1] or rbb[3] > limits[3]:
            set_pose(f, ox, oy, ob, oa)
            continue
        hard_hit = False
        for k in cell_keys(rbb):
            for r2 in grid[ob][k]:
                if r2 == mover:
                    continue
                if hit(rbb, boxes[ob][r2]) and not is_soft(r2):
                    # allow still hitting `other` only if we reduced overlap — else block
                    if r2 != other:
                        hard_hit = True
                        break
            if hard_hit:
                break
        if hard_hit:
            set_pose(f, ox, oy, ob, oa)
            continue
        # accept if cleared other OR reduced total HH involving mover
        cleared = not hit(rbb, box(g))
        if not cleared and abs(dx) + abs(dy) < 2.0:
            set_pose(f, ox, oy, ob, oa)
            continue
        note = f"B3 unlock vs {other} d=({dx:+.1f},{dy:+.1f}) cleared={cleared}"
        if commit_move(mover, f, before_pose, ob, "B3_cluster", note=note):
            pass
        else:
            set_pose(f, ox, oy, ob, oa)

    # one more force_push sweep after cluster
    for rnd in range(5):
        hh_pairs = []
        for back, a, c in pairs():
            if a.startswith("MH") or c.startswith("MH") or is_soft(a) or is_soft(c):
                continue
            if PROTECTED.match(a) and PROTECTED.match(c):
                continue
            hh_pairs.append((a, c))
        n = 0
        for a, c in hh_pairs:
            for mover, other in ((a, c), (c, a)):
                if PROTECTED.match(mover) and mover not in ANCHOR_PREF:
                    continue
                if force_push(mover, other, phase="B3_force"):
                    n += 1
                    break
        print(f"  B3 sweep {rnd+1}: hh={len(hh_pairs)} moved={n} {stats(pairs())}", flush=True)
        if n == 0:
            break

    # ========== Phase A: west SGM after Q/L spread ==========
    print("Phase A: R1300/R1306 west SGM tidy", flush=True)
    q = by.get("Q1201")
    qx = nm(q.GetPosition().x) if q else 106.0
    qy = nm(q.GetPosition().y) if q else 178.5

    def place_near(ref, ax, ay, rad=6.0, step=0.5, phase="A_west_sgm", x_max=125.0):
        if ref not in by or PROTECTED.match(ref):
            return False
        f = by[ref]
        ox, oy = nm(f.GetPosition().x), nm(f.GetPosition().y)
        oa, ob = float(f.GetOrientationDegrees()), f.IsFlipped()
        before_pose = pose_dict(f)
        best = None
        for back in (True, False, ob):
            for ang in (oa, 90.0, 0.0):
                for ix in range(-int(rad / step), int(rad / step) + 1):
                    for iy in range(-int(rad / step), int(rad / step) + 1):
                        x = ax + ix * step
                        y = ay + iy * step
                        if x > x_max or x < limits[0] or y > limits[3] or y < RF_Y:
                            continue
                        if math.hypot(x - ax, y - ay) > rad:
                            continue
                        set_pose(f, float(x), float(y), back, float(ang))
                        ok, rbb = free_real(ref, back, {ref})
                        if not ok:
                            continue  # Phase A: fully free only (no soft stack)
                        score = (
                            0 if back else 1,
                            math.hypot(x - ax, y - ay),
                            math.hypot(x - ox, y - oy),
                        )
                        cand = (score, x, y, back, ang)
                        if best is None or cand[0] < best[0]:
                            best = cand
        set_pose(f, ox, oy, ob, oa)
        if best is None:
            return False
        _sc, x, y, back, ang = best
        set_pose(f, float(x), float(y), back, float(ang))
        return commit_move(
            ref, f, before_pose, back, phase, note=f"nearQ d={math.hypot(x-qx,y-qy):.2f}"
        )

    for ref in WEST_SGM:
        ok = False
        for dx, dy in [
            (0, 4),
            (-2.5, 3.5),
            (2.5, 3.5),
            (0, -4),
            (-4, 0),
            (4, 0),
            (-3, -3),
            (3, -3),
            (0, 5.5),
            (-5, 2),
        ]:
            if place_near(ref, qx + dx, qy + dy, rad=4.0):
                ok = True
                break
        if not ok:
            print(f"  SKIP {ref}", flush=True)

    # ========== Phase C: QSPI corridor — narrow strip SoC south edge → J1201 ==========
    print("Phase C: QSPI corridor soft clear", flush=True)
    # Narrow corridor: x around SoC-to-display path, y from SoC bottom+1 to J1201-3
    # Narrow QSPI channel (center band only)
    x0 = ux - 3.0
    x1 = jx + 2.0
    y0 = u0501_bb[3] + 1.0
    y1 = jy - 8.0

    def in_corridor(x, y):
        return x0 <= x <= x1 and y0 <= y <= y1

    def rehome_out(ref, phase="C_qspi_soft"):
        if ref not in by or PROTECTED.match(ref) or not is_soft(ref) or ref in DISPLAY_KEEP:
            return False
        f = by[ref]
        ox, oy = nm(f.GetPosition().x), nm(f.GetPosition().y)
        if not in_corridor(ox, oy):
            return False
        oa, ob = float(f.GetOrientationDegrees()), f.IsFlipped()
        before_pose = pose_dict(f)
        best = None
        # push to east or west flank of corridor, keep similar y
        flanks = []
        for x in [x0 - 2 - i * 1.0 for i in range(10)] + [x1 + 2 + i * 1.0 for i in range(10)]:
            for y in [oy + dy for dy in (0, -2, 2, -4, 4, -6, 6)]:
                flanks.append((x, y))
        for back in (ob, not ob):
            for ang in (oa, 0.0, 90.0):
                for x, y in flanks:
                    if not (limits[0] <= x <= limits[2] and limits[1] <= y <= limits[3]):
                        continue
                    if in_corridor(x, y):
                        continue
                    if oy >= RF_Y and y < RF_Y:
                        continue
                    ebb = est_bb(ref, x, y, ang)
                    # allow soft collisions in estimate; check hard after
                    if ebb[0] < limits[0] or ebb[2] > limits[2]:
                        continue
                    set_pose(f, float(x), float(y), back, float(ang))
                    rbb = box(f)
                    collide = False
                    for k in cell_keys(rbb):
                        for r2 in grid[back][k]:
                            if r2 == ref:
                                continue
                            if hit(rbb, boxes[back][r2]):
                                collide = True
                                break
                        if collide:
                            break
                    if collide:
                        continue
                    score = (0 if back == ob else 1, abs(y - oy), abs(x - ox))
                    cand = (score, x, y, back, ang)
                    if best is None or cand[0] < best[0]:
                        best = cand
        set_pose(f, ox, oy, ob, oa)
        if best is None:
            return False
        _sc, x, y, back, ang = best
        set_pose(f, float(x), float(y), back, float(ang))
        return commit_move(ref, f, before_pose, back, phase, note="out-of-corridor")

    for rnd in range(5):
        corridor_softs = [
            r
            for r, f in by.items()
            if is_soft(r)
            and not PROTECTED.match(r)
            and r not in DISPLAY_KEEP
            and in_corridor(nm(f.GetPosition().x), nm(f.GetPosition().y))
        ]
        n = 0
        for ref in corridor_softs[:40]:
            if rehome_out(ref):
                n += 1
                if n >= 25:
                    break
        print(f"  corridor round {rnd+1}: left={len(corridor_softs)} moved={n}", flush=True)
        if n == 0:
            break

    # ========== Phase D: soft clearance ==========
    print("Phase D: residual soft clearance", flush=True)

    def rehome_soft(ref):
        if ref not in by or PROTECTED.match(ref) or not is_soft(ref) or ref in DISPLAY_KEEP:
            return False
        f = by[ref]
        ox, oy = nm(f.GetPosition().x), nm(f.GetPosition().y)
        oa, ob = float(f.GetOrientationDegrees()), f.IsFlipped()
        before_pose = pose_dict(f)
        best = None
        for rad, step in ((8, 0.5), (14, 1.0)):
            for back in (ob, not ob):
                for ang in (oa, 0.0, 90.0):
                    for dx in range(-int(rad / step), int(rad / step) + 1):
                        for dy in range(-int(rad / step), int(rad / step) + 1):
                            if math.hypot(dx * step, dy * step) > rad:
                                continue
                            x, y = ox + dx * step, oy + dy * step
                            if oy >= RF_Y and y < RF_Y:
                                continue
                            if oy < RF_Y and y >= RF_Y:
                                continue
                            set_pose(f, float(x), float(y), back, float(ang))
                            rbb = box(f)
                            if rbb[0] < limits[0] or rbb[2] > limits[2] or rbb[1] < limits[1] or rbb[3] > limits[3]:
                                continue
                            collide = False
                            for k in cell_keys(rbb):
                                for r2 in grid[back][k]:
                                    if r2 == ref:
                                        continue
                                    if hit(rbb, boxes[back][r2]):
                                        collide = True
                                        break
                                if collide:
                                    break
                            if not collide:
                                score = (0 if back == ob else 1, math.hypot(dx * step, dy * step))
                                cand = (score, x, y, back, ang)
                                if best is None or cand[0] < best[0]:
                                    best = cand
                    if best and best[0][1] <= 3:
                        break
                if best and best[0][1] <= 3:
                    break
            if best is not None:
                break
        set_pose(f, ox, oy, ob, oa)
        if best is None:
            return False
        _sc, x, y, back, ang = best
        set_pose(f, float(x), float(y), back, float(ang))
        return commit_move(ref, f, before_pose, back, "D_soft_clear")

    for rnd in range(8):
        ps = pairs()
        deg = defaultdict(int)
        must = set()
        for _b, a, c in ps:
            if a.startswith("MH") or c.startswith("MH"):
                continue
            sa, sc = is_soft(a), is_soft(c)
            if sa and not PROTECTED.match(a) and a not in DISPLAY_KEEP:
                if (not sc) or sc:
                    must.add(a)
                    deg[a] += 3 if not sc else 1
            if sc and not PROTECTED.match(c) and c not in DISPLAY_KEEP:
                must.add(c)
                deg[c] += 3 if not sa else 1
        order = sorted(must, key=lambda r: -deg[r])
        n = 0
        for ref in order[:80]:
            if rehome_soft(ref):
                n += 1
        st = stats(pairs())
        print(f"  soft round {rnd+1}: cand={len(order)} moved={n} {st}", flush=True)
        if n == 0:
            break

    # ========== Phase E: F25-PWR ==========
    print("Phase E: F25-PWR U0203 place nudge", flush=True)
    f25_moves = []
    if TPS65400 in by:
        u = by[TPS65400]
        tx, ty = nm(u.GetPosition().x), nm(u.GetPosition().y)
        near = []
        for r, f in by.items():
            if r == TPS65400 or PROTECTED.match(r):
                continue
            if not (r.startswith("C") or r.startswith("L") or r.startswith("FB")):
                continue
            if f.IsFlipped() != u.IsFlipped():
                continue
            p = f.GetPosition()
            d = math.hypot(nm(p.x) - tx, nm(p.y) - ty)
            if 2.5 < d <= 12:
                near.append((d, r))
        near.sort()
        for d0, ref in near[:20]:
            f = by[ref]
            ox, oy = nm(f.GetPosition().x), nm(f.GetPosition().y)
            oa, ob = float(f.GetOrientationDegrees()), f.IsFlipped()
            before_pose = pose_dict(f)
            dist = math.hypot(ox - tx, oy - ty)
            if dist < 2.8:
                continue
            ux_ = (tx - ox) / dist
            uy_ = (ty - oy) / dist
            placed = False
            for step in (0.5, 1.0, 1.5, 2.0, 2.5):
                x = ox + ux_ * step
                y = oy + uy_ * step
                if math.hypot(x - tx, y - ty) < 2.5:
                    continue
                set_pose(f, float(x), float(y), ob, oa)
                rbb = box(f)
                hard = False
                for k in cell_keys(rbb):
                    for r2 in grid[ob][k]:
                        if r2 == ref:
                            continue
                        if hit(rbb, boxes[ob][r2]) and not is_soft(r2):
                            # allow hit with U0203 courtyard softly? no — keep GAP to IC
                            hard = True
                            break
                    if hard:
                        break
                if hard:
                    set_pose(f, ox, oy, ob, oa)
                    continue
                if commit_move(ref, f, before_pose, ob, "E_f25_pwr", note=f"pull→U0203 {step:.1f}mm"):
                    f25_moves.append(ref)
                    placed = True
                    break
                set_pose(f, ox, oy, ob, oa)
            if not placed:
                set_pose(f, ox, oy, ob, oa)

    after = pairs()
    after_st = stats(after)
    print("AFTER", after_st, flush=True)

    hh = [
        [a, c]
        for _b, a, c in after
        if not is_soft(a) and not is_soft(c) and not (a.startswith("MH") or c.startswith("MH"))
    ]
    hs = [
        [a, c]
        for _b, a, c in after
        if (is_soft(a) != is_soft(c)) and not (a.startswith("MH") or c.startswith("MH"))
    ]
    corridor_left = [
        r
        for r, f in by.items()
        if is_soft(r) and in_corridor(nm(f.GetPosition().x), nm(f.GetPosition().y))
    ]
    r13 = {ref: pose_dict(by[ref]) for ref in list(WEST_SGM) + sorted(DISPLAY_KEEP) if ref in by}
    u0203_pose = pose_dict(by[TPS65400]) if TPS65400 in by else None
    u0203_near = []
    if TPS65400 in by:
        u = by[TPS65400]
        tx, ty = nm(u.GetPosition().x), nm(u.GetPosition().y)
        for r, f in by.items():
            if r == TPS65400 or not (r.startswith("C") or r.startswith("L") or r.startswith("FB")):
                continue
            if f.IsFlipped() != u.IsFlipped():
                continue
            d = math.hypot(nm(f.GetPosition().x) - tx, nm(f.GetPosition().y) - ty)
            if d <= 10:
                u0203_near.append({"ref": r, "d": round(d, 2), "val": f.GetValue(), **pose_dict(f)})
        u0203_near.sort(key=lambda t: t["d"])

    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S Asia/Shanghai")
    by_phase = defaultdict(list)
    for m in moves:
        by_phase[m["phase"]].append(m["ref"])

    result = {
        "authority": "Fei t40u CY Pass2 + F25-PWR place nudge",
        "timestamp_local": ts,
        "board": str(BOARD),
        "write": write,
        "limits_mm": [round(x, 3) for x in limits],
        "j1201": [round(jx, 3), round(jy, 3)],
        "u0501": [round(ux, 3), round(uy, 3)],
        "qspi_corridor_bbox": [round(x0, 2), round(y0, 2), round(x1, 2), round(y1, 2)],
        "before": before_st,
        "after": after_st,
        "hh_delta": before_st["hard_hard"] - after_st["hard_hard"],
        "moved_n": len(moves),
        "moved_refs": sorted({m["ref"] for m in moves}),
        "moves_by_phase": {k: sorted(set(v)) for k, v in by_phase.items()},
        "moves": moves,
        "anchor_nudges": anchor_nudges,
        "r13xx_after": r13,
        "corridor_softs_after_n": len(corridor_left),
        "corridor_softs_after_sample": corridor_left[:30],
        "residual_hard_hard": hh,
        "residual_hard_soft_n": len(hs),
        "residual_hard_soft_sample": hs[:40],
        "f25_pwr": {
            "ic": TPS65400,
            "ic_value": "TPS65400QRGZRQ1",
            "pose": u0203_pose,
            "moved_refs": f25_moves,
            "near10mm": u0203_near[:20],
            "note": "Placement-only toward DS 11.2; NO power-island copper freeze lift",
        },
        "frozen_not_touched": [
            "J1201/J1202/SW120*",
            "U0501/U0901/U0701 except documented tiny nudge",
            "J1301-3/J0601/J110*",
            "RF/JESD/LPDDR/SYNCIN/GTH final copper",
            "entry/power-island freeze",
            "placement freeze / fab",
        ],
        "pass3_queue": [
            "Remaining HH needing floorplan / Fei decision",
            "F05 E2E QSPI after corridor OK",
            "F25-PWR SW/VIN copper (still NO-GO)",
            "SW1203 vs J1201 (HMI exempt)",
        ],
    }

    if write:
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        bak = BAK_DIR / f"pascal-sdr-min.before-cy-pass2-write-{stamp}.kicad_pcb"
        BAK_DIR.mkdir(parents=True, exist_ok=True)
        shutil.copy2(BOARD, bak)
        REPO_BAK.mkdir(parents=True, exist_ok=True)
        shutil.copy2(BOARD, REPO_BAK / f"pascal-sdr-min.kicad_pcb.bak-cy-pass2-{stamp}")
        result["backup"] = str(bak)
        try:
            open(BOARD, "r+b").close()
        except OSError as e:
            raise SystemExit(f"PCB locked at save: {e}")
        b.Save(str(BOARD))
        print(f"saved: {BOARD}", flush=True)
        print(f"backup: {bak}", flush=True)

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"json: {OUT_JSON}", flush=True)

    lines = []
    lines.append("# CY 非 HMI 重布局 Pass2 — 2026-10-26\n\n")
    lines.append("> **Authority:** Fei t40u `1.12 CY` full non-HMI + confirmation package\n")
    lines.append("> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`\n")
    lines.append(f"> **JSON:** `{OUT_JSON}`\n")
    lines.append(
        f"> **Status:** {'EXECUTED PASS2 (write=True)' if write else 'DRY-RUN'} — copper gates unchanged\n\n"
    )
    lines.append("## Hard locks\n\n")
    lines.append("| Ref / class | Reason |\n|---|---|\n")
    lines.append("| **J1201, J1202, SW120\\*** | HMI fixed |\n")
    lines.append("| **U0501 / U0901 / U0701** | Prefer not move; tiny nudge only if sole HH fix |\n")
    lines.append("| Copper gates | RF/JESD/LPDDR/SYNCIN/GTH final, entry/power-island, fab — **NO-GO** |\n\n")
    lines.append("## Courtyard counts\n\n")
    lines.append("| | before | after | Δ |\n|---|---:|---:|---:|\n")
    for k in ("total", "hard_hard", "hard_soft", "soft_soft", "mh"):
        lines.append(f"| {k} | {before_st[k]} | {after_st[k]} | {after_st[k]-before_st[k]} |\n")
    lines.append(f"\n- **Time:** {ts}\n- **Write:** {write}\n")
    lines.append(f"- **Backup:** `{result.get('backup', '(dry-run)')}`\n")
    lines.append(f"- **Moved ({len(moves)}):** `{', '.join(result['moved_refs'])}`\n\n")
    lines.append("### Moves by phase\n\n")
    for ph, refs in sorted(result["moves_by_phase"].items()):
        lines.append(f"- **{ph}** ({len(refs)}): `{', '.join(refs)}`\n")
    if anchor_nudges:
        lines.append("\n### Anchor tiny nudges\n\n")
        for a in anchor_nudges:
            lines.append(f"- `{a['ref']}` {a['dist']} mm — {a['before']} → {a['after']}\n")
    else:
        lines.append("\n### Anchor tiny nudges\n\n- **None**\n")
    lines.append("\n### R1300/R1306 after\n\n| Ref | (x,y) | Side | d→Q1201 |\n|---|---|---|---|\n")
    for ref in WEST_SGM:
        if ref in r13:
            p = r13[ref]
            d = math.hypot(p["x"] - qx, p["y"] - qy)
            lines.append(f"| {ref} | ({p['x']},{p['y']}) | {'B' if p['back'] else 'F'} | {d:.2f} |\n")
    lines.append(
        f"\n### QSPI corridor softs left: **{len(corridor_left)}** "
        f"(bbox x[{x0:.1f},{x1:.1f}] y[{y0:.1f},{y1:.1f}])\n"
    )
    lines.append("\n### Residual hard_hard\n\n")
    for a, c in hh:
        lines.append(f"- `{a}` vs `{c}`\n")
    lines.append(f"\n### Residual hard_soft: **{len(hs)}**\n")
    lines.append("\n## F25-PWR (U0203 TPS65400) — placement only\n\n")
    lines.append("- Target: datasheet **11.2 Layout Example**. **No** pour / freeze lift.\n")
    if u0203_pose:
        lines.append(
            f"- IC: ({u0203_pose['x']},{u0203_pose['y']}) rot={u0203_pose['rot']} "
            f"{'B' if u0203_pose['back'] else 'F'}\n"
        )
    lines.append(f"- Pulled: `{', '.join(f25_moves) if f25_moves else '(none)'}`\n\n")
    lines.append("| Ref | d(mm) | Value |\n|---|---:|---|\n")
    for t in u0203_near[:15]:
        lines.append(f"| {t['ref']} | {t['d']} | {t['val']} |\n")
    lines.append("\n## Pass3 queue\n\n")
    for q in result["pass3_queue"]:
        lines.append(f"- {q}\n")
    lines.append(
        "\n## Reload\n\n"
        "- Placement-only. **Reload Pcbnew from disk** and re-run DRC.\n"
        "- Copper-GO / placement freeze / fab **unchanged**.\n"
    )
    DOC.write_text("".join(lines), encoding="utf-8")
    print(f"doc: {DOC}", flush=True)
    if not write:
        print("dry-run only (pass --write to save)", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
