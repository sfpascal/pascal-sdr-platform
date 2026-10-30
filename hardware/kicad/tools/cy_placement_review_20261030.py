"""CY placement review 2026-10-30 — inventory + safe non-HMI moves.

HMI FIXED (never move): J1201,J1202,SW120*, D120*, Q120*, display R130x KEEP,
  panel-facing edge parts. Also locked: U0501/U0701/U0901, power-entry,
  connectors J0601/J110*/J130*, MH/FID/BT, Y0402/T0401, F04/F06 probes.

Copper gates UNCHANGED. Placement only. Dry-run default; --write applies.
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

ROOT = Path(r"C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform")
BOARD = ROOT / "hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb"
BAK_DIR = Path(r"D:/pascal-build/pcb")
OUT_JSON = BAK_DIR / "cy_placement_review_20261030.json"
DOC = ROOT / "docs/specs/cy-placement-review-2026-10-30.md"
REPO_BAK = ROOT / "hardware/kicad/pascal-sdr-min/_bak"

GAP = 0.15
CELL = 2.0
RF_Y = 130.5
MAX_SOFT_MOVE_MM = 6.0
MAX_SOFT_MOVES = 50

SOFT = re.compile(r"^(TP|C|R|D|FB)\d")
PROTECTED = re.compile(
    r"^(U0501|U0701|U0901|U0101|U0102|R0110|J0101|J0102|J0103|J0601|J110[1-8]|"
    r"J1201|J1202|J1301|J1302|J1303|MH\d+|FID\d+|SW\d+|BT\d+|Y0402|T0401|"
    r"TP096[2-5]|TP0463|Q120\d+|D12\d+|LED\d+)$"
)
DISPLAY_KEEP = {
    "R1305", "R1310", "R1312", "R1307", "R1309", "R1313", "R1314", "R1315",
    "R1301", "R1303", "R1308", "R1302", "R1304", "R1300", "R1306",
    "R1311", "R1316", "R1317", "R1318", "R1319", "R1320", "R1321", "R1322",
    "R1323", "R1324", "R1325", "C1302", "C1322",
}
# Power bulk / SYS Cin — never yank far from island
POWER_STICKY = {
    "C0401", "C0407", "C0569", "C0390", "C0477",
}
EXEMPT_PAIRS = {
    frozenset(("J0102", "U0102")),
    frozenset(("U0102", "U0101")),
    frozenset(("SW1203", "J1201")),
}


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


def is_locked(r):
    return bool(PROTECTED.match(r)) or r in DISPLAY_KEEP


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

    rebuild()

    def pairs():
        out = []
        for back in (False, True):
            refs = list(boxes[back])
            for i, a in enumerate(refs):
                ba = boxes[back][a]
                seen = set()
                for k in cell_keys(ba):
                    for c in grid[back][k]:
                        if c <= a or c in seen:
                            continue
                        seen.add(c)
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

    def hh_list(ps):
        return [
            (a, c)
            for _b, a, c in ps
            if not (a.startswith("MH") or c.startswith("MH"))
            and not is_soft(a)
            and not is_soft(c)
        ]

    def hs_list(ps):
        return [
            (a, c)
            for _b, a, c in ps
            if (is_soft(a) ^ is_soft(c)) and not (a.startswith("MH") or c.startswith("MH"))
        ]

    def conflicts_at(ref, back, bb, ignore=frozenset()):
        hits = []
        for k in cell_keys(bb):
            for c in grid[back][k]:
                if c == ref or c in ignore:
                    continue
                if hit(bb, boxes[back][c]):
                    hits.append(c)
        return hits

    def try_pose(ref, x, y, back, ang):
        """Trial pose; ALWAYS restores original. Returns (ok, bb_or_reason, old)."""
        fp = by[ref]
        old = pose_dict(fp)
        set_pose(fp, x, y, back, ang)
        bb = box(fp)
        if bb[0] < limits[0] or bb[1] < limits[1] or bb[2] > limits[2] or bb[3] > limits[3]:
            set_pose(fp, old["x"], old["y"], old["back"], old["rot"])
            return False, "edge", old
        hard_hits = [c for c in conflicts_at(ref, back, bb) if not is_soft(c)]
        if hard_hits:
            set_pose(fp, old["x"], old["y"], old["back"], old["rot"])
            return False, f"hard:{hard_hits[:5]}", old
        # leave restored
        set_pose(fp, old["x"], old["y"], old["back"], old["rot"])
        return True, bb, old

    def soft_hits_at(ref, back, bb):
        return [c for c in conflicts_at(ref, back, bb) if is_soft(c)]

    def commit_pose(ref, x, y, back, ang, reason):
        fp = by[ref]
        before = pose_dict(fp)
        clear_ref(ref)
        set_pose(fp, x, y, back, ang)
        bb = box(fp)
        put_ref(ref, back, bb)
        after = pose_dict(fp)
        return {
            "ref": ref,
            "before": before,
            "after": after,
            "d_mm": round(math.hypot(after["x"] - before["x"], after["y"] - before["y"]), 3),
            "reason": reason,
        }

    def find_slot(ref, max_r=None, step=0.5):
        fp = by[ref]
        back = fp.IsFlipped()
        ang = fp.GetOrientationDegrees()
        old = pose_dict(fp)
        ox, oy = old["x"], old["y"]
        cap = MAX_SOFT_MOVE_MM if max_r is None else max_r
        if ref in POWER_STICKY:
            cap = min(cap, 3.0)
        best = None
        r = 0.5
        while r <= cap + 1e-9:
            n = max(8, int(2 * math.pi * r / step))
            for i in range(n):
                th = 2 * math.pi * i / n
                x = round(ox + r * math.cos(th), 3)
                y = round(oy + r * math.sin(th), 3)
                if math.hypot(x - ox, y - oy) > cap + 0.05:
                    continue
                ok, info, _old = try_pose(ref, x, y, back, ang)
                if not ok:
                    continue
                # temporarily place to count soft hits against CURRENT grid
                set_pose(fp, x, y, back, ang)
                sh = soft_hits_at(ref, back, info)
                set_pose(fp, ox, oy, back, ang)
                score = (len(sh), math.hypot(x - ox, y - oy))
                if best is None or score < best[0]:
                    best = (score, x, y, back, ang)
                    if sh == [] and score[1] <= 1.5:
                        return best
            r += step
        return best

    before_ps = pairs()
    before_st = stats(before_ps)
    before_hh = hh_list(before_ps)
    before_hs = hs_list(before_ps)

    # Key inventory
    key_parts = []
    for r, f in sorted(by.items()):
        if any(r.startswith(p) for p in ("U", "L", "Y", "Q", "J", "SW", "D12")):
            p = pose_dict(f)
            key_parts.append({
                "ref": r, **p, "value": f.GetValue(),
                "locked": is_locked(r), "in_rf": p["y"] < RF_Y,
            })

    L_in_rf = [k for k in key_parts if k["ref"].startswith("L") and k["in_rf"]]
    L_notes = []
    for k in L_in_rf:
        val = k["value"]
        if "TCCH" in val or "RF" in val.upper():
            L_notes.append({"ref": k["ref"], "ok": "RF_part_in_RF_zone", **k})
        else:
            # power L near RF — check distance to matching U
            sheet = k["ref"][1:3]
            us = [u for u in key_parts if u["ref"].startswith("U" + sheet)]
            if us:
                best = min(us, key=lambda u: math.hypot(u["x"] - k["x"], u["y"] - k["y"]))
                d = round(math.hypot(best["x"] - k["x"], best["y"] - k["y"]), 2)
                L_notes.append({
                    "ref": k["ref"], "ok": "power_L_near_RF_boundary",
                    "nearest_U": best["ref"], "d": d, **k,
                })

    soft_vs_hard = []
    for a, c in before_hs:
        soft, hard = (a, c) if is_soft(a) else (c, a)
        soft_vs_hard.append({
            "soft": soft, "hard": hard,
            "soft_locked": is_locked(soft),
            "movable": not is_locked(soft),
        })
    movable_hs = [x for x in soft_vs_hard if x["movable"]]
    actionable_hh = [
        (a, c) for a, c in before_hh
        if frozenset((a, c)) not in EXEMPT_PAIRS
        and not (is_locked(a) and is_locked(c))
    ]

    moves = []
    skipped = []
    soft_moved = set()

    # Planned rational moves (explicit)
    # L0305: 1V65_PRE SW inductor — pull toward U0311 (south, out of deep RF)
    # L0305: mild south nudge toward U0311 (max 8 mm); else Fei-eyes
    if "L0305" in by and "U0311" in by and not is_locked("L0305"):
        oldL = pose_dict(by["L0305"])
        u = pose_dict(by["U0311"])
        dx, dy = u["x"] - oldL["x"], u["y"] - oldL["y"]
        nrm = math.hypot(dx, dy) or 1.0
        ux, uy = dx / nrm, dy / nrm
        placed = False
        for dist_mm in (2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0):
            nx = round(oldL["x"] + ux * dist_mm, 3)
            ny = round(oldL["y"] + uy * dist_mm, 3)
            ok, info, _ = try_pose("L0305", nx, ny, oldL["back"], oldL["rot"])
            if ok:
                moves.append(commit_pose("L0305", nx, ny, oldL["back"], oldL["rot"],
                                         "L0305_nudge_to_U0311"))
                soft_moved.add("L0305")
                placed = True
                break
        if not placed:
            skipped.append({"ref": "L0305", "why": "no_mild_nudge_to_U0311_Fei_eyes"})

    # Soft clear HS — local only
    for item in movable_hs:
        if len([m for m in moves if m["reason"].startswith("clear_HS")]) >= MAX_SOFT_MOVES:
            break
        soft = item["soft"]
        if soft in soft_moved or soft not in by or is_locked(soft):
            continue
        slot = find_slot(soft)
        if not slot:
            skipped.append({"ref": soft, "why": f"no_local_slot_vs_{item['hard']}"})
            continue
        _score, x, y, back, ang = slot
        # verify still clears the hard
        ok, info, old = try_pose(soft, x, y, back, ang)
        if not ok:
            skipped.append({"ref": soft, "why": f"slot_recheck_fail_vs_{item['hard']}"})
            continue
        moves.append(commit_pose(soft, x, y, back, ang, f"clear_HS_vs_{item['hard']}"))
        soft_moved.add(soft)

    # Actionable HH residual (should be ~0 after pass3)
    def priority(ref):
        if is_locked(ref):
            return 1000
        if ref.startswith("L"):
            return 10
        if ref.startswith("Y") or ref.startswith("Q"):
            return 20
        if ref.startswith("U"):
            return 40
        return 50

    for a, c in actionable_hh:
        ca, cc = priority(a), priority(c)
        mover = a if ca <= cc else c
        other = c if mover == a else a
        if is_locked(mover):
            mover, other = other, mover
        if is_locked(mover) or mover in soft_moved:
            skipped.append({"ref": f"{a}/{c}", "why": "hh_locked_or_done"})
            continue
        old = pose_dict(by[mover])
        ob = boxes[by[mover].IsFlipped()].get(other) or box(by[other])
        mb = boxes[by[mover].IsFlipped()].get(mover) or box(by[mover])
        ox = (ob[0] + ob[2]) / 2
        oy = (ob[1] + ob[3]) / 2
        mx = (mb[0] + mb[2]) / 2
        my = (mb[1] + mb[3]) / 2
        dx, dy = mx - ox, my - oy
        if abs(dx) < 1e-3 and abs(dy) < 1e-3:
            dx = 1.0
        nrm = math.hypot(dx, dy)
        ux, uy = dx / nrm, dy / nrm
        placed = False
        for dist_mm in (1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0):
            nx = round(old["x"] + ux * dist_mm, 3)
            ny = round(old["y"] + uy * dist_mm, 3)
            ok, _, _ = try_pose(mover, nx, ny, old["back"], old["rot"])
            if ok:
                moves.append(commit_pose(mover, nx, ny, old["back"], old["rot"],
                                         f"clear_HH_vs_{other}"))
                soft_moved.add(mover)
                placed = True
                break
        if not placed:
            skipped.append({"ref": f"{mover} vs {other}", "why": "no_HH_slot"})

    # Second HS pass after commits
    rebuild()
    seen_soft = set(soft_moved)
    for _b, a, c in pairs():
        if not (is_soft(a) ^ is_soft(c)):
            continue
        soft, hard = (a, c) if is_soft(a) else (c, a)
        if is_locked(soft) or soft in seen_soft:
            continue
        if len([m for m in moves if "clear_HS" in m["reason"]]) >= MAX_SOFT_MOVES:
            break
        slot = find_slot(soft)
        if not slot:
            skipped.append({"ref": soft, "why": f"no_local_slot2_vs_{hard}"})
            continue
        _score, x, y, back, ang = slot
        ok, _, _ = try_pose(soft, x, y, back, ang)
        if ok:
            moves.append(commit_pose(soft, x, y, back, ang, f"clear_HS2_vs_{hard}"))
            seen_soft.add(soft)

    rebuild()
    after_ps = pairs()
    after_st = stats(after_ps)
    after_hh = hh_list(after_ps)
    after_hs = hs_list(after_ps)
    after_actionable_hh = [
        (a, c) for a, c in after_hh if frozenset((a, c)) not in EXEMPT_PAIRS
    ]
    residual_hs = []
    for a, c in after_hs:
        soft, hard = (a, c) if is_soft(a) else (c, a)
        residual_hs.append({
            "soft": soft, "hard": hard,
            "soft_locked": is_locked(soft),
            "hard_locked": is_locked(hard),
        })

    # Fei-eyes list: tall/connector adjacency remaining + power sticky still overlapping
    fei_eyes = []
    for a, c in after_hh:
        fei_eyes.append({"pair": [a, c], "class": "HH",
                         "exempt": frozenset((a, c)) in EXEMPT_PAIRS})
    for x in residual_hs:
        if x["soft_locked"] or x["hard"].startswith("J") or x["hard"].startswith("SW"):
            fei_eyes.append({"pair": [x["soft"], x["hard"]], "class": "HS_near_HMI_or_conn"})
    for note in L_notes:
        if note.get("ok") == "power_L_near_RF_boundary":
            fei_eyes.append({"pair": [note["ref"], note.get("nearest_U")], "class": "L_RF_boundary"})

    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    bak_path = None
    if write:
        BAK_DIR.mkdir(parents=True, exist_ok=True)
        REPO_BAK.mkdir(parents=True, exist_ok=True)
        bak_path = BAK_DIR / f"pascal-sdr-min.before-cy-review-write-{ts}.kicad_pcb"
        shutil.copy2(BOARD, bak_path)
        shutil.copy2(BOARD, REPO_BAK / bak_path.name)
        if moves:
            b.Save(str(BOARD))

    report = {
        "time": datetime.now().isoformat(timespec="seconds"),
        "tz": "Asia/Shanghai",
        "write": write,
        "board": str(BOARD),
        "backup": str(bak_path) if bak_path else None,
        "before": before_st,
        "after": after_st,
        "before_hh": before_hh,
        "after_hh": after_hh,
        "after_actionable_hh": after_actionable_hh,
        "before_hs_count": len(before_hs),
        "after_hs_count": len(after_hs),
        "moves": moves,
        "moved_count": len(moves),
        "moved_refs": [m["ref"] for m in moves],
        "skipped": skipped,
        "L_in_rf_notes": L_notes,
        "residual_hs_movable": [x for x in residual_hs if not x["soft_locked"]],
        "residual_hs_locked_soft": [x for x in residual_hs if x["soft_locked"]],
        "fei_eyes": fei_eyes,
        "hmi_untouched": True,
        "gates": "NO-GO copper / placement freeze / fab unchanged; TRIAL≠GO",
    }
    BAK_DIR.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({
        "write": write,
        "before": before_st,
        "after": after_st,
        "moved": len(moves),
        "moved_refs": [m["ref"] for m in moves],
        "actionable_hh_before": len(actionable_hh),
        "actionable_hh_after": len(after_actionable_hh),
        "hs_before": len(before_hs),
        "hs_after": len(after_hs),
        "skipped": len(skipped),
        "max_move_mm": max((m["d_mm"] for m in moves), default=0),
        "backup": report["backup"],
        "json": str(OUT_JSON),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())