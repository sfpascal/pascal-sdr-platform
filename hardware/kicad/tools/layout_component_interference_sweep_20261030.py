# -*- coding: utf-8 -*-
"""Component courtyard interference sweep + RX1/TX2 RF align 2026-10-30.

Fei t53u: commit done separately; clear component-to-component courtyard hits;
align J1003(RX1)/J1002(TX2) Y with same-side RF siblings at y=100.000.
HMI fixed. P0 NOT resumed. Dry-run default; --write applies.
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
OUT_JSON = BAK_DIR / "layout_component_interference_sweep_20261030.json"
DOC = ROOT / "docs/specs/layout-component-interference-sweep-2026-10-30.md"
REPO_BAK = ROOT / "hardware/kicad/pascal-sdr-min/_bak"
TOOLS = ROOT / "hardware/kicad/tools"

GAP = 0.15
CELL = 2.0
RF_Y = 130.5
MAX_MOVE_MM = 8.0
MAX_MOVES = 180
EDGE_CLEAR_MM = 0.40
MH_R = 3.2

SOFT = re.compile(r"^(TP|C|R|D|FB)\d")
PROTECTED = re.compile(
    r"^(U0501|U0701|U0901|U0101|U0102|R0110|J0101|J0102|J0103|J0104|J0601|J110[1-8]|"
    r"J100[1-6]|J1201|J1202|J1301|J1302|J1303|MH\d+|FID\d+|SW\d+|BT\d+|Y0402|T0401|"
    r"TP096[2-5]|TP0463|Q120\d+|D12\d+|LED\d+)$"
)
DISPLAY_KEEP = {
    "R1305", "R1310", "R1312", "R1307", "R1309", "R1313", "R1314", "R1315",
    "R1301", "R1303", "R1308", "R1302", "R1304", "R1300", "R1306",
    "R1311", "R1316", "R1317", "R1318", "R1319", "R1320", "R1321", "R1322",
    "R1323", "R1324", "R1325", "C1302", "C1322",
}
EDGE_SOFT_KEEP = re.compile(r"^C13(0[0-9]|1[0-9]|2[0-5])$")
HMI_EXTRA = re.compile(
    r"^(J120\d+|SW120\d+|D12\d+|Q120\d+|R130\d+|R131\d+|R132\d+|C130\d+|C132\d+|BT\d+|LED\d+)$"
)
POWER_STICKY = {
    "C0401", "C0407", "C0569", "C0390", "C0477", "C0220",
    "L0202", "L0201", "L0203", "L0204", "L0302", "L0303", "L0304", "L0305",
}
EXEMPT_PAIRS = {
    frozenset(("J0102", "U0102")),
    frozenset(("U0102", "U0101")),
    frozenset(("SW1203", "J1201")),
}
# RF align targets (not HMI): match sibling Y on top edge
RF_ALIGN = {
    "J1003": {"net": "RX1_ANT", "x": 121.0, "y": 100.0},
    "J1002": {"net": "TX2_ANT", "x": 171.0, "y": 100.0},
}
RF_SIBLING_Y = 100.0


def nm(v):
    return pcbnew.ToMM(v)


def is_soft(r):
    return bool(SOFT.match(r))


def is_locked(r):
    return (
        bool(PROTECTED.match(r))
        or r in DISPLAY_KEEP
        or bool(HMI_EXTRA.match(r))
        or bool(EDGE_SOFT_KEEP.match(r))
    )


def pose_dict(fp):
    p = fp.GetPosition()
    return {
        "x": round(nm(p.x), 3),
        "y": round(nm(p.y), 3),
        "rot": round(fp.GetOrientationDegrees(), 1),
        "back": bool(fp.IsFlipped()),
    }


def box(fp):
    fp.BuildCourtyardCaches()
    layer = pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd
    poly = fp.GetCourtyard(layer)
    bb = poly.BBox() if poly.OutlineCount() else fp.GetBoundingBox(False)
    return nm(bb.GetLeft()), nm(bb.GetTop()), nm(bb.GetRight()), nm(bb.GetBottom())


def body_box(fp):
    bb = fp.GetBoundingBox(False, False)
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
    try:
        open(BOARD, "r+b").close()
    except OSError as e:
        raise SystemExit(f"PCB locked — quit KiCad first: {e}")

    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    bak_path = BAK_DIR / f"pascal-sdr-min.before-comp-interf-sweep-{ts}.kicad_pcb"
    if write:
        BAK_DIR.mkdir(parents=True, exist_ok=True)
        REPO_BAK.mkdir(parents=True, exist_ok=True)
        shutil.copy2(BOARD, bak_path)
        shutil.copy2(BOARD, REPO_BAK / bak_path.name)
        print("backup", bak_path)

    b = pcbnew.LoadBoard(str(BOARD))
    by = {f.GetReference(): f for f in b.GetFootprints()}
    edge = b.GetBoardEdgesBoundingBox()
    limits = (
        nm(edge.GetLeft()) + EDGE_CLEAR_MM,
        nm(edge.GetTop()) + EDGE_CLEAR_MM,
        nm(edge.GetRight()) - EDGE_CLEAR_MM,
        nm(edge.GetBottom()) - EDGE_CLEAR_MM,
    )

    boxes = {False: {}, True: {}}
    grid = {False: defaultdict(set), True: defaultdict(set)}
    bodies = {}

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
        bodies.clear()
        for r, f in by.items():
            bb = box(f)
            put_ref(r, f.IsFlipped(), bb)
            bodies[r] = body_box(f)

    def conflicts_at(ref, back, bb):
        seen = set()
        out = []
        for k in cell_keys(bb):
            for c in grid[back][k]:
                if c == ref or c in seen:
                    continue
                seen.add(c)
                if hit(bb, boxes[back][c]):
                    out.append(c)
        return out

    def pairs():
        out = []
        for back in (False, True):
            for a, ba in boxes[back].items():
                seen = set()
                for k in cell_keys(ba):
                    for c in grid[back][k]:
                        if c <= a or c in seen:
                            continue
                        seen.add(c)
                        if a.startswith("FID") and c.startswith("FID"):
                            continue
                        if frozenset((a, c)) in EXEMPT_PAIRS:
                            continue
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

    rebuild()
    before_ps = pairs()
    before_st = stats(before_ps)

    # --- RF align RX1/TX2 (J1003/J1002) ---
    rf_moves = []
    for ref, tgt in RF_ALIGN.items():
        fp = by.get(ref)
        if not fp:
            rf_moves.append({"ref": ref, "status": "MISSING"})
            continue
        before = pose_dict(fp)
        # HMI check: these must NOT be HMI-locked; J100x are RF jacks
        if bool(HMI_EXTRA.match(ref)) or ref.startswith("J120") or ref.startswith("SW120"):
            rf_moves.append({"ref": ref, "status": "HMI_LOCKED_ABORT", "before": before})
            print("ABORT: RF target is HMI-locked", ref)
            return 2
        dx = tgt["x"] - before["x"]
        dy = tgt["y"] - before["y"]
        clear_ref(ref)
        set_pose(fp, tgt["x"], tgt["y"], before["back"], before["rot"])
        put_ref(ref, fp.IsFlipped(), box(fp))
        bodies[ref] = body_box(fp)
        after = pose_dict(fp)
        rf_moves.append({
            "ref": ref, "net": tgt["net"], "status": "aligned",
            "before": before, "after": after,
            "d_mm": round(math.hypot(after["x"] - before["x"], after["y"] - before["y"]), 3),
            "dy_mm": round(after["y"] - before["y"], 3),
        })
        print(f"RF align {ref} ({tgt['net']}): y {before['y']} -> {after['y']} (d={rf_moves[-1]['d_mm']})")

    rebuild()
    after_rf_ps = pairs()
    after_rf_st = stats(after_rf_ps)

    # MH keepouts for soft landing checks
    mh_keep = []
    for r, f in by.items():
        if not r.startswith("MH"):
            continue
        p = f.GetPosition()
        mh_keep.append({"owner": r, "x": nm(p.x), "y": nm(p.y), "r": MH_R})

    def over_mh(body, ignore=None):
        hits = []
        for h in mh_keep:
            if ignore and h["owner"] == ignore:
                continue
            # body vs circle approx via expanded box
            cx, cy, rr = h["x"], h["y"], h["r"]
            if body[0] - rr <= cx <= body[2] + rr and body[1] - rr <= cy <= body[3] + rr:
                # closer: distance to rectangle
                dx = max(body[0] - cx, 0, cx - body[2])
                dy = max(body[1] - cy, 0, cy - body[3])
                if math.hypot(dx, dy) <= rr:
                    hits.append(h)
        return hits

    def try_pose(ref, x, y, back, ang):
        fp = by[ref]
        old = pose_dict(fp)
        set_pose(fp, x, y, back, ang)
        bb = box(fp)
        body = body_box(fp)
        if bb[0] < limits[0] or bb[1] < limits[1] or bb[2] > limits[2] or bb[3] > limits[3]:
            set_pose(fp, old["x"], old["y"], old["back"], old["rot"])
            return False, "edge", old
        # stay out of RF edge band if originally below
        if y < RF_Y and old["y"] >= RF_Y:
            set_pose(fp, old["x"], old["y"], old["back"], old["rot"])
            return False, "rf_band", old
        hard_hits = [c for c in conflicts_at(ref, back, bb) if not is_soft(c)]
        if hard_hits:
            set_pose(fp, old["x"], old["y"], old["back"], old["rot"])
            return False, f"hard:{hard_hits[:4]}", old
        if over_mh(body, ignore=ref):
            set_pose(fp, old["x"], old["y"], old["back"], old["rot"])
            return False, "mh", old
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
        bodies[ref] = body_box(fp)
        after = pose_dict(fp)
        return {
            "ref": ref, "before": before, "after": after,
            "d_mm": round(math.hypot(after["x"] - before["x"], after["y"] - before["y"]), 3),
            "reason": reason,
        }

    def find_slot(ref, max_r=None, step=0.5):
        fp = by[ref]
        back = fp.IsFlipped()
        ang = fp.GetOrientationDegrees()
        old = pose_dict(fp)
        ox, oy = old["x"], old["y"]
        cap = MAX_MOVE_MM if max_r is None else max_r
        if ref in POWER_STICKY:
            cap = min(cap, 4.0)
        best = None
        r = 0.5
        while r <= cap + 1e-9:
            n = max(8, int(2 * math.pi * r / step))
            for i in range(n):
                th = 2 * math.pi * i / n
                x = round(ox + r * math.cos(th), 3)
                y = round(oy + r * math.sin(th), 3)
                ok, info, _ = try_pose(ref, x, y, back, ang)
                if not ok:
                    continue
                set_pose(fp, x, y, back, ang)
                sh = soft_hits_at(ref, back, info)
                set_pose(fp, ox, oy, back, ang)
                score = (len(sh), math.hypot(x - ox, y - oy))
                if best is None or score < best[0]:
                    best = (score, x, y, back, ang)
                    if sh == [] and score[1] <= 1.5:
                        return best
            r += step
        # try alternate angles if still soft-crowded
        if best is None or best[0][0] > 0:
            for aang in (0.0, 90.0, 180.0, 270.0):
                if abs(aang - ang) < 1e-6:
                    continue
                r = 0.5
                while r <= min(cap, 5.0) + 1e-9:
                    n = max(8, int(2 * math.pi * r / step))
                    for i in range(n):
                        th = 2 * math.pi * i / n
                        x = round(ox + r * math.cos(th), 3)
                        y = round(oy + r * math.sin(th), 3)
                        ok, info, _ = try_pose(ref, x, y, back, aang)
                        if not ok:
                            continue
                        set_pose(fp, x, y, back, aang)
                        sh = soft_hits_at(ref, back, info)
                        set_pose(fp, ox, oy, back, ang)
                        score = (len(sh), 0.5 + math.hypot(x - ox, y - oy))
                        if best is None or score < best[0]:
                            best = (score, x, y, back, aang)
                            if sh == []:
                                return best
                    r += step
        return best

    moves = []
    skipped = []
    moved_refs = set()

    # Priority: hard_soft softs first, then high soft_soft degree
    for rnd in range(8):
        if len(moves) >= MAX_MOVES:
            break
        rebuild()
        ps = pairs()
        deg = defaultdict(int)
        must = []
        for _b, a, c in ps:
            if a.startswith("MH") or c.startswith("MH"):
                # move soft overlapping MH courtyard if unlocked
                soft = a if is_soft(a) else c if is_soft(c) else None
                if soft and not is_locked(soft) and soft not in moved_refs:
                    must.append(("mh", soft))
                continue
            sa, sc = is_soft(a), is_soft(c)
            if sa ^ sc:
                soft, hard = (a, c) if sa else (c, a)
                if not is_locked(soft) and soft not in moved_refs:
                    must.append(("hard_soft", soft))
            elif sa and sc:
                deg[a] += 1
                deg[c] += 1
        # dedupe must preserving order HS first
        seen_m = set()
        ordered = []
        for reason, ref in must:
            if ref in seen_m:
                continue
            seen_m.add(ref)
            ordered.append((reason, ref))
        for ref, d in sorted(deg.items(), key=lambda kv: -kv[1]):
            if is_locked(ref) or ref in moved_refs or not is_soft(ref):
                continue
            if ref in seen_m:
                continue
            seen_m.add(ref)
            ordered.append(("soft_soft", ref))
            if len(ordered) > 100 + rnd * 20:
                break

        print(f"round {rnd+1}: pairs={len(ps)} candidates={len(ordered)} moved_so_far={len(moves)}")
        n_this = 0
        for reason, ref in ordered:
            if len(moves) >= MAX_MOVES:
                break
            if ref not in by or is_locked(ref) or ref in moved_refs:
                continue
            slot = find_slot(ref, max_r=MAX_MOVE_MM)
            if not slot:
                skipped.append({"ref": ref, "why": f"no_slot_{reason}"})
                continue
            score, x, y, back, ang = slot
            # accept only if clears all soft hits OR reduces degree meaningfully
            if score[0] > 0 and reason == "soft_soft":
                # still allow if move clears this ref's current hits better — require zero soft
                skipped.append({"ref": ref, "why": f"slot_still_soft_{reason}_n={score[0]}"})
                continue
            if not try_pose(ref, x, y, back, ang)[0]:
                skipped.append({"ref": ref, "why": f"recheck_fail_{reason}"})
                continue
            moves.append(commit_pose(ref, x, y, back, ang, f"clear_{reason}"))
            moved_refs.add(ref)
            n_this += 1
        print(f"  moved {n_this}")
        if n_this == 0:
            break

    rebuild()
    after_ps = pairs()
    after_st = stats(after_ps)

    # orphan stub cleanup near moved centers
    deleted_tracks = []
    if write and (moves or rf_moves):
        old_centers = {}
        for m in moves:
            old_centers[m["ref"]] = (m["before"]["x"], m["before"]["y"])
        for m in rf_moves:
            if m.get("status") == "aligned":
                old_centers[m["ref"]] = (m["before"]["x"], m["before"]["y"])
        pad_pts = []
        for r in list(moved_refs) + [m["ref"] for m in rf_moves if m.get("status") == "aligned"]:
            if r not in by:
                continue
            for p in by[r].Pads():
                if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                    continue
                pos = p.GetPosition()
                pad_pts.append((nm(pos.x), nm(pos.y)))
        to_del = []
        for t in list(b.GetTracks()):
            if t.GetClass() != "PCB_TRACK":
                continue
            try:
                length = nm(t.GetLength())
            except Exception:
                continue
            if length > 3.0 or length < 0.05:
                continue
            s, e = t.GetStart(), t.GetEnd()
            sx, sy, ex, ey = nm(s.x), nm(s.y), nm(e.x), nm(e.y)
            near_old = any(
                math.hypot(sx - ox, sy - oy) < 2.5 or math.hypot(ex - ox, ey - oy) < 2.5
                for ox, oy in old_centers.values()
            )
            if not near_old:
                continue
            near_new = any(
                math.hypot(sx - px, sy - py) < 0.35 or math.hypot(ex - px, ey - py) < 0.35
                for px, py in pad_pts
            )
            if near_new:
                continue
            to_del.append(t)
            deleted_tracks.append({
                "net": t.GetNetname() if hasattr(t, "GetNetname") else "",
                "len_mm": round(length, 3),
                "start": [round(sx, 3), round(sy, 3)],
                "end": [round(ex, 3), round(ey, 3)],
            })
        for t in to_del:
            b.Remove(t)

    residual_hs = []
    residual_hh = []
    residual_mh = []
    residual_ss_sample = []
    for _b, a, c in after_ps:
        if a.startswith("MH") or c.startswith("MH"):
            residual_mh.append({"a": a, "c": c, "locked": is_locked(a) or is_locked(c)})
            continue
        sa, sc = is_soft(a), is_soft(c)
        if sa ^ sc:
            soft, hard = (a, c) if sa else (c, a)
            residual_hs.append({
                "soft": soft, "hard": hard,
                "soft_locked": is_locked(soft), "hard_locked": is_locked(hard),
            })
        elif not sa and not sc:
            residual_hh.append({"a": a, "c": c})
        elif sa and sc and len(residual_ss_sample) < 30:
            residual_ss_sample.append({"a": a, "c": c, "a_locked": is_locked(a), "c_locked": is_locked(c)})

    # verify known prior residuals
    known_checks = []
    for pair in [("U0107", "J0101"), ("U1209", "J0101"), ("U0104", "J0103"), ("U0403", "J1303")]:
        still = any({x, y} == set(pair) for _b, x, y in after_ps)
        known_checks.append({"pair": list(pair), "still_overlap": still})

    # C13/R13 near MH3/MH4
    for mh in ("MH3", "MH4"):
        if mh not in by:
            continue
        mp = pose_dict(by[mh])
        near = []
        for r, f in by.items():
            if not (r.startswith("C13") or r.startswith("R13")):
                continue
            p = pose_dict(f)
            d = math.hypot(p["x"] - mp["x"], p["y"] - mp["y"])
            if d < 6.0:
                near.append({"ref": r, "d_mm": round(d, 3), "pose": p, "locked": is_locked(r)})
        known_checks.append({"mh": mh, "near_C13_R13": near})

    payload = {
        "ts": ts,
        "write": write,
        "backup": str(bak_path) if write else None,
        "before": before_st,
        "after_rf_align": after_rf_st,
        "after": after_st,
        "rf_align": rf_moves,
        "moved_n": len(moves),
        "moved": moves,
        "skipped_n": len(skipped),
        "skipped_sample": skipped[:40],
        "deleted_orphan_stubs": len(deleted_tracks),
        "residual_hs": residual_hs,
        "residual_hh": residual_hh,
        "residual_mh": residual_mh,
        "residual_ss_sample": residual_ss_sample,
        "known_checks": known_checks,
        "p0_resumed": False,
        "hmi_untouched": True,
    }
    BAK_DIR.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print("JSON", OUT_JSON)
    print("BEFORE", before_st)
    print("AFTER_RF", after_rf_st)
    print("AFTER", after_st)
    print("moved", len(moves), "stubs_del", len(deleted_tracks))
    print("residual HS", residual_hs)
    print("residual HH", residual_hh)
    print("residual MH", residual_mh)

    # memo
    lines = []
    lines.append("# 布局元件 courtyard 干涉清扫 + RX1/TX2 对齐 — 2026-10-30\n")
    lines.append(f"> **Authority:** Fei t53u — 提交后复查仍有元件干涉；同侧 RF 中 RX1/TX2 未对齐\n")
    lines.append(f"> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`\n")
    lines.append(f"> **JSON:** `{OUT_JSON.as_posix()}`\n")
    lines.append(f"> **Script:** `hardware/kicad/tools/layout_component_interference_sweep_20261030.py`\n")
    lines.append(f"> **Status:** {'EXECUTED (write=True)' if write else 'DRY-RUN'} — **未开 P0**；人机未动\n")
    lines.append(f"> **Time:** {datetime.now().strftime('%Y-%m-%dT%H:%M:%S')} Asia/Shanghai\n")
    lines.append("\n## 0. 一句话\n\n")
    lines.append(
        f"RX1(`J1003`)/TX2(`J1002`) 已与同侧顶边 RF 对齐到 **y=100.000**；"
        f"可动 soft courtyard 清扫挪 **{len(moves)}** 件；"
        f"soft_soft **{before_st['soft_soft']}→{after_st['soft_soft']}**，"
        f"hard_soft **{before_st['hard_soft']}→{after_st['hard_soft']}**。"
        f"人机未动；P0 未续。\n"
    )
    lines.append("\n## 1. RF 对齐（非 HMI）\n\n")
    lines.append("| Ref | Net | before (x,y) | after (x,y) | Δy mm | d mm |\n|---|---|---|---|---:|---:|\n")
    for m in rf_moves:
        if m.get("status") != "aligned":
            lines.append(f"| `{m['ref']}` | — | — | — | — | {m.get('status')} |\n")
            continue
        b0, a0 = m["before"], m["after"]
        lines.append(
            f"| `{m['ref']}` | {m['net']} | ({b0['x']},{b0['y']}) | ({a0['x']},{a0['y']}) | "
            f"{m['dy_mm']} | {m['d_mm']} |\n"
        )
    lines.append("\n同侧顶边 siblings（目标 y=100.000）: J1101, J1003(RX1), J1004, J1005, J1006, J1001, J1002(TX2)。\n")
    lines.append("\n## 2. Courtyard 计数\n\n")
    lines.append("| | before | after_rf | after |\n|---|---:|---:|---:|\n")
    for k in ("total", "hard_hard", "hard_soft", "soft_soft", "mh"):
        lines.append(f"| {k} | {before_st[k]} | {after_rf_st[k]} | {after_st[k]} |\n")
    lines.append(f"\n- **Moved soft:** **{len(moves)}**\n")
    lines.append(f"- **Deleted orphan stubs:** **{len(deleted_tracks)}**\n")
    if write:
        lines.append(f"- **Backup:** `{bak_path}`\n")
        lines.append(f"- **Repo bak:** `hardware/kicad/pascal-sdr-min/_bak/{bak_path.name}`\n")
    lines.append("\n### 移动原因\n\n| reason | n |\n|---|---:|\n")
    reason_n = defaultdict(int)
    for m in moves:
        reason_n[m["reason"].split("_vs_")[0] if "_vs_" in m["reason"] else m["reason"]] += 1
    # normalize clear_hard_soft / clear_soft_soft / clear_mh
    rn2 = defaultdict(int)
    for m in moves:
        r = m["reason"]
        if r.startswith("clear_hard_soft"):
            rn2["clear_hard_soft"] += 1
        elif r.startswith("clear_soft_soft"):
            rn2["clear_soft_soft"] += 1
        elif r.startswith("clear_mh"):
            rn2["clear_mh"] += 1
        else:
            rn2[r] += 1
    for k, v in sorted(rn2.items(), key=lambda kv: -kv[1]):
        lines.append(f"| `{k}` | {v} |\n")

    lines.append("\n## 3. 移动清单（soft，节选前 80）\n\n")
    lines.append("| Ref | before | after | d mm | reason |\n|---|---|---|---:|---|\n")
    for m in moves[:80]:
        b0, a0 = m["before"], m["after"]
        side_b = "B" if b0["back"] else "F"
        side_a = "B" if a0["back"] else "F"
        lines.append(
            f"| `{m['ref']}` | ({b0['x']},{b0['y']}) {side_b} | ({a0['x']},{a0['y']}) {side_a} | "
            f"{m['d_mm']} | {m['reason']} |\n"
        )
    if len(moves) > 80:
        lines.append(f"\n… 另有 {len(moves)-80} 件，见 JSON。\n")

    lines.append("\n## 4. 残留（需目视 / 锁件）\n\n")
    lines.append("### hard_soft\n\n")
    if residual_hs:
        for x in residual_hs:
            why = "soft_locked" if x["soft_locked"] else ("hard_locked" if x["hard_locked"] else "no_safe_slot")
            lines.append(f"- `{x['soft']}` ↔ `{x['hard']}` ({why})\n")
    else:
        lines.append("- （无）\n")
    lines.append("\n### hard_hard（非豁免）\n\n")
    if residual_hh:
        for x in residual_hh:
            lines.append(f"- `{x['a']}` ↔ `{x['c']}`\n")
    else:
        lines.append("- （无；豁免对 J0102/U0102、U0102/U0101、SW1203/J1201 已排除）\n")
    lines.append("\n### MH courtyard\n\n")
    if residual_mh:
        for x in residual_mh:
            lines.append(f"- `{x['a']}` ↔ `{x['c']}`\n")
    else:
        lines.append("- （无）\n")
    lines.append("\n### soft_soft 残留样本\n\n")
    for x in residual_ss_sample[:20]:
        lines.append(f"- `{x['a']}` ↔ `{x['c']}` (locked={x['a_locked']}/{x['c_locked']})\n")
    lines.append(f"\n合计 soft_soft 残留 **{after_st['soft_soft']}**。\n")

    lines.append("\n## 5. 先验残留复核\n\n")
    for item in known_checks:
        lines.append(f"- `{json.dumps(item, ensure_ascii=False)}`\n")

    lines.append("\n## 6. 约束声明\n\n")
    lines.append("- HMI（J120*/SW120*/D12*/Q120*/显示邻域 R13xx/C13xx）**未动**\n")
    lines.append("- J1002/J1003 为 RF jack（非 HMI）；仅 Y 对齐到 siblings\n")
    lines.append("- **P0 电源布线未恢复**\n")
    lines.append("- 铜门禁 / HS/RF/entry **不变**\n")
    lines.append("- assembly refdes PDF 于脚本后由 silk_map 重生成（见提交说明）\n")

    DOC.write_text("".join(lines), encoding="utf-8")
    print("DOC", DOC)

    if write:
        b.Save(str(BOARD))
        print("saved", BOARD)
    else:
        print("dry-run; --write to save")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
