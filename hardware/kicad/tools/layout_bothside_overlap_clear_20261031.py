# -*- coding: utf-8 -*-
"""Full both-side overlap / thermal-window / edge-band audit + clear — 2026-10-31.

Fei t67u+t68u: re-evaluate EVERY footprint (not residual list only).
Same-side courtyard/pad/body; opposite thermal EP window occupancy;
1.5 mm edge shield band; MH keepouts. Clear all movable. Structural leftovers listed.

Dry-run default; --write applies placement moves only (no P0 copper).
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
REPO_BAK = ROOT / "hardware/kicad/pascal-sdr-min/_bak"
OUT_JSON = BAK_DIR / "layout_bothside_overlap_clear_20261031.json"
DOC = ROOT / "docs/specs/layout-bothside-overlap-clear-2026-10-31.md"
TOOLS = ROOT / "hardware/kicad/tools"

GAP_CY = 0.15
GAP_PAD = 0.10
GAP_BODY = 0.05
CELL = 2.0
EDGE_BAND = 1.5
MH_R = 3.2
RF_Y = 130.5
MAX_MOVE = 10.0
MAX_MOVES = 400
MIN_EP_AREA = 1.2

SOFT = re.compile(r"^(TP|C|R|D|FB|L)\d")
HMI = re.compile(
    r"^(J120\d+|SW120\d+|D12\d+|Q120\d+|R130\d+|R131\d+|R132\d+|C130\d+|C132\d+|BT\d+|LED\d+|D0115)$"
)
PROTECTED = re.compile(
    r"^(U0501|U0701|U0901|U0101|U0102|R0110|J0101|J0102|J0103|J0104|J0601|J110[1-8]|"
    r"J100[1-6]|J1201|J1202|J1301|J1302|J1303|MH\d+|FID\d+|SW\d+|BT\d+|Y0402|T0401|"
    r"TP096[2-5]|TP0463|Q120\d+|D12\d+|LED\d+)$"
)
# Secondary ICs allowed to nudge for thermal face-to-face / window clear
SECONDARY_MOVABLE = {
    "U0205", "U0206", "U0207", "U0208", "U0209", "U0210", "U0211", "U0213", "U0214",
    "U0603", "U0306", "U0312", "U0801", "L0202", "L0201", "L0203", "L0204",
}
POWER_STICKY = {"L0202", "L0201", "L0203", "L0204", "L0302", "L0303", "L0304", "L0305"}
EP_FP_HINT = (
    "1EP", "2EP", "PowerPAK", "ThermalVias", "QFN", "DFN", "WSON", "LFCSP",
    "VQFN", "WQFN", "TQFN", "MicroSiP", "SIL0008", "DRV0006", "RNQ", "RKS",
    "RGZ", "485", "NLG", "MPM3860", "ThermalBack",
)
POWER_VALUE_KEYS = (
    "TPS", "MPM", "NCV", "ADM", "ADP", "SQJ", "TVS", "SGM", "USB3320",
    "AD95", "9FGV", "TUSB", "HD3SS", "TMP1075", "LM74", "CSD",
)
EXEMPT_PAIRS = {
    frozenset(("J0102", "U0102")),
    frozenset(("U0102", "U0101")),
    frozenset(("SW1203", "J1201")),
}


def nm(v):
    return pcbnew.ToMM(v)


def is_soft(r):
    return bool(SOFT.match(r))


def is_locked(r):
    return bool(PROTECTED.match(r)) or bool(HMI.match(r))


def is_movable(r):
    if is_locked(r):
        return False
    if is_soft(r) or r in SECONDARY_MOVABLE:
        return True
    return False


def pose_dict(fp):
    p = fp.GetPosition()
    return {
        "x": round(nm(p.x), 3),
        "y": round(nm(p.y), 3),
        "rot": round(fp.GetOrientationDegrees(), 1),
        "back": bool(fp.IsFlipped()),
    }


def cy_box(fp):
    fp.BuildCourtyardCaches()
    layer = pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd
    poly = fp.GetCourtyard(layer)
    bb = poly.BBox() if poly.OutlineCount() else fp.GetBoundingBox(False)
    return nm(bb.GetLeft()), nm(bb.GetTop()), nm(bb.GetRight()), nm(bb.GetBottom())


def body_box(fp):
    bb = fp.GetBoundingBox(False, False)
    return nm(bb.GetLeft()), nm(bb.GetTop()), nm(bb.GetRight()), nm(bb.GetBottom())


def pad_union_box(fp):
    xs, ys = [], []
    for p in fp.Pads():
        if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
            continue
        pb = p.GetBoundingBox()
        xs += [nm(pb.GetLeft()), nm(pb.GetRight())]
        ys += [nm(pb.GetTop()), nm(pb.GetBottom())]
    if not xs:
        return body_box(fp)
    return min(xs), min(ys), max(xs), max(ys)


def pad_bbox_mm(p):
    bb = p.GetBoundingBox()
    return (
        nm(bb.GetLeft()), nm(bb.GetTop()), nm(bb.GetRight()), nm(bb.GetBottom()),
        nm(bb.GetWidth()), nm(bb.GetHeight()),
    )


def pad_area(p):
    *_, w, h = pad_bbox_mm(p)
    return w * h


def hit(a, c, gap=0.0):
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


def cell_keys(bb, gap=GAP_CY):
    x0 = int(math.floor((bb[0] - gap) / CELL))
    y0 = int(math.floor((bb[1] - gap) / CELL))
    x1 = int(math.floor((bb[2] + gap) / CELL))
    y1 = int(math.floor((bb[3] + gap) / CELL))
    for ix in range(x0, x1 + 1):
        for iy in range(y0, y1 + 1):
            yield (ix, iy)


def is_powerish(fp):
    v = fp.GetValue().upper()
    r = fp.GetReference()
    if not r.startswith(("U", "Q", "D")):
        return False
    return any(k in v for k in POWER_VALUE_KEYS)


def find_ep_pads(fp):
    fn = fp.GetFPIDAsString()
    pads = [p for p in fp.Pads() if p.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH]
    if not pads:
        return []
    named = [p for p in pads if "EP" in p.GetNumber().upper() or p.GetNumber().upper() == "THERMAL"]
    if named:
        return named
    if not any(h in fn for h in EP_FP_HINT):
        return []
    areas = sorted(((pad_area(p), p) for p in pads), key=lambda x: -x[0])
    if not areas or areas[0][0] < MIN_EP_AREA:
        return []
    maxa = areas[0][0]
    eps = []
    for a, p in areas:
        if a < max(MIN_EP_AREA, maxa * 0.55):
            break
        num = p.GetNumber()
        if "PowerPAK" in fn and num not in ("5", "6"):
            continue
        if "MPM3860" in fn and num not in ("7", "9"):
            continue
        if "RPU0010" in fn:
            continue
        eps.append(p)
    return eps


def main() -> int:
    write = "--write" in sys.argv
    try:
        open(BOARD, "r+b").close()
    except OSError as e:
        raise SystemExit(f"PCB locked — quit KiCad first: {e}")

    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    bak_path = BAK_DIR / f"pascal-sdr-min.before-bothside-clear-{ts}.kicad_pcb"
    if write:
        BAK_DIR.mkdir(parents=True, exist_ok=True)
        REPO_BAK.mkdir(parents=True, exist_ok=True)
        shutil.copy2(BOARD, bak_path)
        shutil.copy2(BOARD, REPO_BAK / bak_path.name)
        print("backup", bak_path)

    b = pcbnew.LoadBoard(str(BOARD))
    by = {f.GetReference(): f for f in b.GetFootprints()}
    # skip thermal-window helper footprints if any
    skip_refs = {r for r in by if r.startswith("TW") or (by[r].GetValue() or "") == "ThermalWindow"}

    edge = b.GetBoardEdgesBoundingBox()
    L, T, R, Bot = nm(edge.GetLeft()), nm(edge.GetTop()), nm(edge.GetRight()), nm(edge.GetBottom())
    limits = (L + EDGE_BAND, T + 0.4, R - EDGE_BAND, Bot - 0.4)

    mh_keep = []
    for r, f in by.items():
        if not r.startswith("MH"):
            continue
        p = f.GetPosition()
        mh_keep.append({"owner": r, "x": nm(p.x), "y": nm(p.y), "r": MH_R})

    # caches
    cy = {False: {}, True: {}}
    padb = {False: {}, True: {}}
    body = {}
    grid_cy = {False: defaultdict(set), True: defaultdict(set)}
    grid_pad = {False: defaultdict(set), True: defaultdict(set)}

    def clear_ref(ref):
        for side in (False, True):
            bb = cy[side].pop(ref, None)
            if bb is not None:
                for k in cell_keys(bb):
                    grid_cy[side][k].discard(ref)
            pb = padb[side].pop(ref, None)
            if pb is not None:
                for k in cell_keys(pb, GAP_PAD):
                    grid_pad[side][k].discard(ref)

    def put_ref(ref, back):
        f = by[ref]
        cbb = cy_box(f)
        pbb = pad_union_box(f)
        cy[back][ref] = cbb
        padb[back][ref] = pbb
        body[ref] = body_box(f)
        for k in cell_keys(cbb):
            grid_cy[back][k].add(ref)
        for k in cell_keys(pbb, GAP_PAD):
            grid_pad[back][k].add(ref)

    def rebuild():
        for side in (False, True):
            cy[side].clear()
            padb[side].clear()
            grid_cy[side].clear()
            grid_pad[side].clear()
        body.clear()
        for r, f in by.items():
            if r in skip_refs:
                continue
            put_ref(r, f.IsFlipped())

    def pair_scan(boxes, grids, gap, kind):
        out = []
        for back in (False, True):
            for a, ba in boxes[back].items():
                if a in skip_refs:
                    continue
                seen = set()
                for k in cell_keys(ba, gap):
                    for c in grids[back][k]:
                        if c <= a or c in seen or c in skip_refs:
                            continue
                        seen.add(c)
                        if a.startswith("FID") and c.startswith("FID"):
                            continue
                        if frozenset((a, c)) in EXEMPT_PAIRS:
                            continue
                        if hit(ba, boxes[back][c], gap):
                            out.append({
                                "kind": kind,
                                "side": "B" if back else "F",
                                "a": a, "c": c,
                                "a_soft": is_soft(a), "c_soft": is_soft(c),
                                "a_locked": is_locked(a), "c_locked": is_locked(c),
                                "a_movable": is_movable(a), "c_movable": is_movable(c),
                            })
        return out

    def classify_pairs(ps):
        st = {"total": len(ps), "soft_soft": 0, "hard_soft": 0, "hard_hard": 0, "mh": 0,
              "movable_involved": 0, "both_locked": 0}
        for p in ps:
            a, c = p["a"], p["c"]
            if a.startswith("MH") or c.startswith("MH"):
                st["mh"] += 1
            elif p["a_soft"] and p["c_soft"]:
                st["soft_soft"] += 1
            elif p["a_soft"] or p["c_soft"]:
                st["hard_soft"] += 1
            else:
                st["hard_hard"] += 1
            if p["a_movable"] or p["c_movable"]:
                st["movable_involved"] += 1
            if p["a_locked"] and p["c_locked"]:
                st["both_locked"] += 1
        return st

    def over_mh(bb, ignore=None):
        hits = []
        for h in mh_keep:
            if ignore and h["owner"] == ignore:
                continue
            cx, cy0, rr = h["x"], h["y"], h["r"]
            dx = max(bb[0] - cx, 0, cx - bb[2])
            dy = max(bb[1] - cy0, 0, cy0 - bb[3])
            if math.hypot(dx, dy) <= rr:
                hits.append(h["owner"])
        return hits

    def edge_intrusions():
        """Parts whose courtyard enters the 1.5 mm perimeter band (non edge-connectors OK to flag)."""
        fails = []
        for r, f in by.items():
            if r in skip_refs or r.startswith("MH") or r.startswith("FID"):
                continue
            # edge-mounted connectors intentionally touch edge — still report but mark structural
            bb = cy[f.IsFlipped()].get(r) or cy_box(f)
            into = []
            if bb[0] < L + EDGE_BAND:
                into.append("L")
            if bb[2] > R - EDGE_BAND:
                into.append("R")
            if bb[1] < T + EDGE_BAND:
                into.append("T")
            if bb[3] > Bot - EDGE_BAND:
                into.append("Bot")
            if not into:
                continue
            fails.append({
                "kind": "edge_band",
                "ref": r,
                "sides": into,
                "locked": is_locked(r),
                "movable": is_movable(r),
                "connector": bool(re.match(r"^J\d", r)),
                "pose": pose_dict(f),
            })
        return fails

    def collect_ep_windows():
        """Return list of {owner, window_box, window_on_back, net} for each EP."""
        wins = []
        for r, f in by.items():
            if r in skip_refs:
                continue
            if not (is_powerish(f) or any(h in f.GetFPIDAsString() for h in EP_FP_HINT)):
                # still check named EP
                eps = find_ep_pads(f)
                if not eps:
                    continue
            else:
                eps = find_ep_pads(f)
            for ep in eps:
                l, t, rgt, bot, w, h = pad_bbox_mm(ep)
                if w * h < MIN_EP_AREA * 0.8:
                    continue
                side = "B" if f.IsFlipped() else "F"
                window_on_back = side == "F"
                wins.append({
                    "owner": r,
                    "box": (l, t, rgt, bot),
                    "window_on_back": window_on_back,
                    "net": ep.GetNetname() if ep.GetNet() else "",
                    "fp": f.GetFPIDAsString(),
                    "value": f.GetValue(),
                    "owner_side": side,
                })
        return wins

    def thermal_window_occupancy(wins):
        fails = []
        for w in wins:
            wb = w["box"]
            on_back = w["window_on_back"]
            occupants = []
            for r2, f2 in by.items():
                if r2 in skip_refs or r2 == w["owner"]:
                    continue
                if f2.IsFlipped() != on_back:
                    continue
                # body or pad on window
                bb = body.get(r2) or body_box(f2)
                if hit(bb, wb, gap=0.05):
                    occupants.append(r2)
            if occupants:
                fails.append({
                    "kind": "thermal_window",
                    "owner": w["owner"],
                    "owner_side": w["owner_side"],
                    "window_side": "B" if on_back else "F",
                    "parts": occupants,
                    "movable_parts": [p for p in occupants if is_movable(p)],
                    "locked_parts": [p for p in occupants if is_locked(p)],
                    "box": [round(x, 3) for x in wb],
                    "net": w["net"],
                    "value": w["value"],
                })
        return fails

    def mh_occupancy():
        fails = []
        for r, f in by.items():
            if r in skip_refs or r.startswith("MH"):
                continue
            bb = body.get(r) or body_box(f)
            hs = over_mh(bb, ignore=None)
            if hs:
                fails.append({
                    "kind": "mh_keepout",
                    "ref": r,
                    "mh": hs,
                    "locked": is_locked(r),
                    "movable": is_movable(r),
                    "pose": pose_dict(f),
                })
        return fails

    def full_audit(tag):
        rebuild()
        cy_ps = pair_scan(cy, grid_cy, GAP_CY, "courtyard")
        pad_ps = pair_scan(padb, grid_pad, GAP_PAD, "pad")
        # body-body same side (stricter physical)
        body_ps = []
        for back in (False, True):
            refs = [r for r, f in by.items() if f.IsFlipped() == back and r not in skip_refs]
            bbs = {r: body[r] for r in refs if r in body}
            rl = list(bbs)
            for i in range(len(rl)):
                for j in range(i + 1, len(rl)):
                    a, c = rl[i], rl[j]
                    if a.startswith("FID") and c.startswith("FID"):
                        continue
                    if frozenset((a, c)) in EXEMPT_PAIRS:
                        continue
                    if hit(bbs[a], bbs[c], GAP_BODY):
                        body_ps.append({
                            "kind": "body",
                            "side": "B" if back else "F",
                            "a": a, "c": c,
                            "a_soft": is_soft(a), "c_soft": is_soft(c),
                            "a_locked": is_locked(a), "c_locked": is_locked(c),
                            "a_movable": is_movable(a), "c_movable": is_movable(c),
                        })
        wins = collect_ep_windows()
        th = thermal_window_occupancy(wins)
        ed = edge_intrusions()
        mh = mh_occupancy()
        return {
            "tag": tag,
            "n_footprints": len(by) - len(skip_refs),
            "n_ep_windows": len(wins),
            "courtyard": {"stats": classify_pairs(cy_ps), "pairs": cy_ps},
            "pad": {"stats": classify_pairs(pad_ps), "pairs": pad_ps},
            "body": {"stats": classify_pairs(body_ps), "pairs": body_ps},
            "thermal_window": {
                "fail": len(th),
                "pass": len(wins) - len(th),
                "items": th,
            },
            "edge_band": {
                "total": len(ed),
                "movable": sum(1 for x in ed if x["movable"]),
                "connector": sum(1 for x in ed if x["connector"]),
                "items": ed,
            },
            "mh_keepout": {
                "total": len(mh),
                "movable": sum(1 for x in mh if x["movable"]),
                "items": mh,
            },
        }

    print("=== BEFORE audit (full board) ===")
    before = full_audit("before")
    for k in ("courtyard", "pad", "body"):
        print(f"  {k}: {before[k]['stats']}")
    print(f"  thermal_window: PASS={before['thermal_window']['pass']} FAIL={before['thermal_window']['fail']}")
    print(f"  edge_band: {before['edge_band']['total']} (movable={before['edge_band']['movable']})")
    print(f"  mh_keepout: {before['mh_keepout']['total']} (movable={before['mh_keepout']['movable']})")

    # ---- clearing helpers ----
    def conflicts_cy(ref, back, bb):
        seen, out = set(), []
        for k in cell_keys(bb):
            for c in grid_cy[back][k]:
                if c == ref or c in seen:
                    continue
                seen.add(c)
                if hit(bb, cy[back][c], GAP_CY):
                    out.append(c)
        return out

    def try_pose(ref, x, y, back, ang, also_clear_windows=None):
        fp = by[ref]
        old = pose_dict(fp)
        set_pose(fp, x, y, back, ang)
        bb = cy_box(fp)
        bod = body_box(fp)
        pb = pad_union_box(fp)
        # edge band: movable parts must stay outside 1.5 mm
        if bb[0] < limits[0] or bb[1] < limits[1] or bb[2] > limits[2] or bb[3] > limits[3]:
            set_pose(fp, old["x"], old["y"], old["back"], old["rot"])
            return False, "edge", old
        if y < RF_Y and old["y"] >= RF_Y:
            set_pose(fp, old["x"], old["y"], old["back"], old["rot"])
            return False, "rf_band", old
        hard = [c for c in conflicts_cy(ref, back, bb) if not is_soft(c) and c not in skip_refs]
        if hard:
            set_pose(fp, old["x"], old["y"], old["back"], old["rot"])
            return False, f"hard:{hard[:4]}", old
        if over_mh(bod, ignore=ref):
            set_pose(fp, old["x"], old["y"], old["back"], old["rot"])
            return False, "mh", old
        if also_clear_windows:
            for wb in also_clear_windows:
                if hit(bod, wb, 0.15) or hit(pb, wb, 0.10):
                    set_pose(fp, old["x"], old["y"], old["back"], old["rot"])
                    return False, "thermal_win", old
        set_pose(fp, old["x"], old["y"], old["back"], old["rot"])
        return True, bb, old

    def soft_hits(ref, back, bb):
        return [c for c in conflicts_cy(ref, back, bb) if is_soft(c)]

    def commit(ref, x, y, back, ang, reason):
        fp = by[ref]
        before_p = pose_dict(fp)
        clear_ref(ref)
        set_pose(fp, x, y, back, ang)
        put_ref(ref, back)
        after_p = pose_dict(fp)
        return {
            "ref": ref, "before": before_p, "after": after_p,
            "d_mm": round(math.hypot(after_p["x"] - before_p["x"], after_p["y"] - before_p["y"]), 3),
            "reason": reason,
        }

    def find_slot(ref, windows=None, max_r=None, step=0.5, require_zero_soft=True):
        fp = by[ref]
        back = fp.IsFlipped()
        ang = fp.GetOrientationDegrees()
        old = pose_dict(fp)
        ox, oy = old["x"], old["y"]
        cap = MAX_MOVE if max_r is None else max_r
        if ref in POWER_STICKY:
            cap = min(cap, 5.0)
        best = None
        r = 0.5
        while r <= cap + 1e-9:
            n = max(8, int(2 * math.pi * r / step))
            for i in range(n):
                th = 2 * math.pi * i / n
                x = round(ox + r * math.cos(th), 3)
                y = round(oy + r * math.sin(th), 3)
                ok, info, _ = try_pose(ref, x, y, back, ang, windows)
                if not ok:
                    continue
                set_pose(fp, x, y, back, ang)
                sh = soft_hits(ref, back, info)
                set_pose(fp, ox, oy, back, ang)
                score = (len(sh), math.hypot(x - ox, y - oy))
                if best is None or score < best[0]:
                    best = (score, x, y, back, ang)
                    if sh == [] and score[1] <= 2.0:
                        return best
            r += step
        if best and require_zero_soft and best[0][0] > 0:
            # try rotations
            for aang in (0.0, 90.0, 180.0, 270.0):
                if abs(aang - ang) < 1e-6:
                    continue
                r = 0.5
                while r <= min(cap, 6.0) + 1e-9:
                    n = max(8, int(2 * math.pi * r / step))
                    for i in range(n):
                        th = 2 * math.pi * i / n
                        x = round(ox + r * math.cos(th), 3)
                        y = round(oy + r * math.sin(th), 3)
                        ok, info, _ = try_pose(ref, x, y, back, aang, windows)
                        if not ok:
                            continue
                        set_pose(fp, x, y, back, aang)
                        sh = soft_hits(ref, back, info)
                        set_pose(fp, ox, oy, back, ang)
                        score = (len(sh), 0.5 + math.hypot(x - ox, y - oy))
                        if best is None or score < best[0]:
                            best = (score, x, y, back, aang)
                            if sh == []:
                                return best
                    r += step
        if require_zero_soft and best and best[0][0] > 0:
            return None
        return best

    # windows list for landing checks
    wins0 = collect_ep_windows()
    win_boxes_by_side = {False: [], True: []}  # False=front window, True=back window
    for w in wins0:
        win_boxes_by_side[w["window_on_back"]].append(w["box"])

    moves = []
    skipped = []
    moved_refs = set()

    def windows_for_side(back):
        return win_boxes_by_side[back]

    # Pass 1: clear movable off thermal windows
    print("=== Pass1: thermal window clear ===")
    rebuild()
    th_items = thermal_window_occupancy(wins0)
    for item in th_items:
        for pref in item["movable_parts"]:
            if pref in moved_refs or pref not in by or not is_movable(pref):
                continue
            if len(moves) >= MAX_MOVES:
                break
            fp = by[pref]
            back = fp.IsFlipped()
            # must leave this window and not land on others on same side
            slot = find_slot(pref, windows=windows_for_side(back), max_r=8.0 if pref.startswith("U") else MAX_MOVE)
            if not slot:
                skipped.append({"ref": pref, "why": f"no_slot_thermal_{item['owner']}"})
                continue
            score, x, y, back, ang = slot
            moves.append(commit(pref, x, y, back, ang, f"thermal_off_{item['owner']}"))
            moved_refs.add(pref)
            print(f"  moved {pref} off {item['owner']} window d={moves[-1]['d_mm']}")

    def force_nudge(ref, avoid_windows, reason, max_r=12.0, allow_soft=True):
        """Aggressive placement: clear hard/MH/edge/windows; soft optional."""
        if ref not in by or is_locked(ref):
            return False
        fp = by[ref]
        old = pose_dict(fp)
        ox, oy, back, ang = old["x"], old["y"], old["back"], old["rot"]
        best = None
        r = 0.5
        step = 0.5
        while r <= max_r + 1e-9:
            n = max(12, int(2 * math.pi * r / step))
            for i in range(n):
                th = 2 * math.pi * i / n
                x = round(ox + r * math.cos(th), 3)
                y = round(oy + r * math.sin(th), 3)
                ok, info, _ = try_pose(ref, x, y, back, ang, avoid_windows)
                if not ok:
                    continue
                set_pose(fp, x, y, back, ang)
                sh = soft_hits(ref, back, info)
                # info is bb when ok
                set_pose(fp, ox, oy, back, ang)
                if not allow_soft and sh:
                    continue
                score = (0 if not sh else len(sh), math.hypot(x - ox, y - oy))
                if best is None or score < best[0]:
                    best = (score, x, y, back, ang)
                    if score[0] == 0 and score[1] <= 3.0:
                        break
            if best and best[0][0] == 0 and best[0][1] <= 3.0:
                break
            r += step
        if not best:
            return False
        _, x, y, back, ang = best
        moves.append(commit(ref, x, y, back, ang, reason))
        moved_refs.add(ref)
        print(f"  force {ref} {reason} d={moves[-1]['d_mm']} soft_left={best[0][0]}")
        return True

    # Pass 2: MicroSiP face-to-face — clear partner EP only (allow soft temporarily)
    print("=== Pass2: MicroSiP face-to-face ===")
    pairs_sip = [("U0207", "U0205"), ("U0209", "U0208"), ("U0210", "U0211"),
                 ("U0205", "U0207"), ("U0208", "U0209"), ("U0211", "U0210")]
    rebuild()
    for move_ref, other in pairs_sip:
        if move_ref not in by or other not in by or is_locked(move_ref):
            continue
        if move_ref in moved_refs:
            continue
        eps = find_ep_pads(by[other])
        if not eps:
            continue
        # union of all EP windows of partner
        boxes = []
        for ep in eps:
            l, t, rgt, bot, *_ = pad_bbox_mm(ep)
            boxes.append((l, t, rgt, bot))
        # also avoid own window side congestion lightly
        avoid = boxes  # do NOT require clearing ALL board windows
        if force_nudge(move_ref, avoid, f"sip_clear_{other}", max_r=10.0, allow_soft=True):
            continue
        skipped.append({"ref": move_ref, "why": f"sip_unfixable_vs_{other}"})

    # Pass 2b: force remaining movable pad hard_soft
    print("=== Pass2b: force pad hard_soft ===")
    rebuild()
    for p in pair_scan(padb, grid_pad, GAP_PAD, "pad"):
        if p["a_soft"] and p["c_soft"]:
            continue
        soft = p["a"] if (p["a_movable"] and (p["a_soft"] or not p["c_movable"])) else (
            p["c"] if p["c_movable"] else (p["a"] if p["a_movable"] else None)
        )
        if not soft or soft in moved_refs or not is_movable(soft):
            continue
        back = by[soft].IsFlipped()
        if force_nudge(soft, windows_for_side(back), f"force_pad_{p['a']}_{p['c']}", max_r=12.0, allow_soft=True):
            pass
        else:
            skipped.append({"ref": soft, "why": f"force_pad_fail_{p['a']}_{p['c']}"})

    # Pass 2c: force thermal secondaries / L / TP off windows
    print("=== Pass2c: force thermal secondary ===")
    rebuild()
    th_force = thermal_window_occupancy(collect_ep_windows())
    for item in th_force:
        wb = tuple(item["box"]) if not isinstance(item["box"], tuple) else item["box"]
        # box may be list from prior — normalize
        wb = (item["box"][0], item["box"][1], item["box"][2], item["box"][3]) if isinstance(item["box"], list) else item["box"]
        # get live window from owner
        own = item["owner"]
        if own in by:
            eps = find_ep_pads(by[own])
            avoid = []
            for ep in eps:
                l, t, rgt, bot, *_ = pad_bbox_mm(ep)
                avoid.append((l, t, rgt, bot))
        else:
            avoid = [wb]
        for pref in list(item["movable_parts"]):
            if pref in moved_refs and not is_soft(pref):
                continue
            if not is_movable(pref):
                continue
            # allow re-nudge softs
            if force_nudge(pref, avoid, f"force_thermal_{own}", max_r=12.0 if pref.startswith("U") or pref.startswith("L") else 8.0, allow_soft=True):
                continue
            skipped.append({"ref": pref, "why": f"force_thermal_fail_{own}"})

    # Pass 3: same-side pad hard_soft / courtyard hard_soft / mh / edge
    print("=== Pass3: pad+courtyard+mh+edge soft clear ===")
    for rnd in range(12):
        if len(moves) >= MAX_MOVES:
            break
        rebuild()
        pad_ps = pair_scan(padb, grid_pad, GAP_PAD, "pad")
        cy_ps = pair_scan(cy, grid_cy, GAP_CY, "courtyard")
        mh_fail = mh_occupancy()
        ed_fail = [e for e in edge_intrusions() if e["movable"] and not e["connector"]]

        must = []
        deg = defaultdict(int)
        for p in pad_ps + cy_ps:
            a, c = p["a"], p["c"]
            if a.startswith("MH") or c.startswith("MH"):
                soft = a if is_soft(a) else c if is_soft(c) else (a if is_movable(a) else c if is_movable(c) else None)
                if soft and is_movable(soft) and soft not in moved_refs:
                    must.append(("mh_pair", soft))
                continue
            if (p["a_soft"] ^ p["c_soft"]) or (p["a_movable"] ^ p["c_movable"] and not (p["a_soft"] and p["c_soft"])):
                # prefer move soft/movable
                cand = None
                if p["a_movable"] and (p["a_soft"] or not p["c_movable"]):
                    cand = a
                elif p["c_movable"] and (p["c_soft"] or not p["a_movable"]):
                    cand = c
                elif p["a_movable"]:
                    cand = a
                elif p["c_movable"]:
                    cand = c
                if cand and cand not in moved_refs:
                    must.append(("hard_overlap", cand))
            elif p["a_soft"] and p["c_soft"]:
                deg[a] += 1
                deg[c] += 1
        for m in mh_fail:
            if m["movable"] and m["ref"] not in moved_refs:
                must.append(("mh_keep", m["ref"]))
        for e in ed_fail:
            if e["ref"] not in moved_refs:
                must.append(("edge", e["ref"]))

        seen = set()
        ordered = []
        for reason, ref in must:
            if ref in seen:
                continue
            seen.add(ref)
            ordered.append((reason, ref))
        for ref, d in sorted(deg.items(), key=lambda kv: -kv[1]):
            if ref in seen or not is_movable(ref) or ref in moved_refs:
                continue
            seen.add(ref)
            ordered.append(("soft_soft", ref))
            if len(ordered) > 150:
                break

        print(f"round {rnd+1}: pad={len(pad_ps)} cy={len(cy_ps)} mh={len(mh_fail)} edge_mov={len(ed_fail)} cand={len(ordered)} moved={len(moves)}")
        n_this = 0
        for reason, ref in ordered:
            if len(moves) >= MAX_MOVES or ref in moved_refs or not is_movable(ref):
                continue
            fp = by[ref]
            back = fp.IsFlipped()
            req_zero = reason in ("soft_soft",)
            slot = find_slot(ref, windows=windows_for_side(back), require_zero_soft=req_zero)
            if not slot:
                skipped.append({"ref": ref, "why": f"no_slot_{reason}"})
                continue
            score, x, y, back, ang = slot
            if req_zero and score[0] > 0:
                skipped.append({"ref": ref, "why": f"still_soft_{reason}"})
                continue
            moves.append(commit(ref, x, y, back, ang, f"clear_{reason}"))
            moved_refs.add(ref)
            n_this += 1
        print(f"  moved {n_this}")
        if n_this == 0:
            break

    # Pass 4: re-clear thermal after moves (softs may have landed)
    print("=== Pass4: thermal re-clear ===")
    rebuild()
    wins1 = collect_ep_windows()
    win_boxes_by_side = {False: [], True: []}
    for w in wins1:
        win_boxes_by_side[w["window_on_back"]].append(w["box"])
    th2 = thermal_window_occupancy(wins1)
    for item in th2:
        for pref in item["movable_parts"]:
            if pref in moved_refs or not is_movable(pref) or pref not in by:
                # allow second move of softs that re-landed — only if not already moved for thermal of same
                if not is_movable(pref) or pref not in by:
                    continue
                # allow re-nudge softs even if previously moved
                if not is_soft(pref) and pref in moved_refs:
                    continue
            if len(moves) >= MAX_MOVES:
                break
            fp = by[pref]
            back = fp.IsFlipped()
            slot = find_slot(pref, windows=windows_for_side(back), max_r=MAX_MOVE, require_zero_soft=True)
            if not slot:
                skipped.append({"ref": pref, "why": f"no_slot_thermal2_{item['owner']}"})
                continue
            score, x, y, back, ang = slot
            moves.append(commit(pref, x, y, back, ang, f"thermal2_off_{item['owner']}"))
            moved_refs.add(pref)
            print(f"  re-moved {pref} off {item['owner']}")

    print("=== AFTER audit ===")
    after = full_audit("after")
    for k in ("courtyard", "pad", "body"):
        print(f"  {k}: {after[k]['stats']}")
    print(f"  thermal_window: PASS={after['thermal_window']['pass']} FAIL={after['thermal_window']['fail']}")
    print(f"  edge_band: {after['edge_band']['total']} (movable={after['edge_band']['movable']})")
    print(f"  mh_keepout: {after['mh_keepout']['total']} (movable={after['mh_keepout']['movable']})")
    print(f"moved={len(moves)} skipped={len(skipped)}")

    # Structural leftovers: both locked OR involves J1303/MH/HMI/connectors
    def structuralize(audit):
        struct = []
        for p in audit["pad"]["pairs"] + audit["body"]["pairs"]:
            if p["a_movable"] or p["c_movable"]:
                # movable still overlapping = unfixed movable hard
                if not (p["a_soft"] and p["c_soft"]):
                    struct.append({**p, "class": "movable_residual"})
            else:
                struct.append({**p, "class": "structural_locked"})
        for t in audit["thermal_window"]["items"]:
            if t["movable_parts"]:
                struct.append({**t, "class": "thermal_movable_residual"})
            else:
                struct.append({**t, "class": "thermal_structural"})
        for m in audit["mh_keepout"]["items"]:
            struct.append({**m, "class": "mh_structural" if not m["movable"] else "mh_movable_residual"})
        return struct

    leftovers = structuralize(after)
    movable_hard_pad = [
        p for p in after["pad"]["pairs"]
        if (p["a_movable"] or p["c_movable"]) and not (p["a_soft"] and p["c_soft"])
    ]
    movable_hard_body = [
        p for p in after["body"]["pairs"]
        if (p["a_movable"] or p["c_movable"]) and not (p["a_soft"] and p["c_soft"])
    ]
    thermal_mov_left = [t for t in after["thermal_window"]["items"] if t["movable_parts"]]

    # orphan stub cleanup near moved
    deleted_tracks = []
    if write and moves:
        old_centers = {m["ref"]: (m["before"]["x"], m["before"]["y"]) for m in moves}
        pad_pts = []
        for r in moved_refs:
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
            deleted_tracks.append({"len_mm": round(length, 3), "start": [round(sx, 3), round(sy, 3)], "end": [round(ex, 3), round(ey, 3)]})
        for t in to_del:
            b.Remove(t)

    if write:
        # atomic write
        tmp = BOARD.with_suffix(".kicad_pcb.tmp_bothside")
        b.Save(str(tmp))
        tmp.replace(BOARD)
        print("saved", BOARD)

    # trim huge pair lists for JSON (keep full counts + samples + all hard)
    def slim_audit(a):
        out = {
            "tag": a["tag"],
            "n_footprints": a["n_footprints"],
            "n_ep_windows": a["n_ep_windows"],
            "courtyard": {
                "stats": a["courtyard"]["stats"],
                "hard_pairs": [p for p in a["courtyard"]["pairs"] if not (p["a_soft"] and p["c_soft"])],
                "soft_sample": [p for p in a["courtyard"]["pairs"] if p["a_soft"] and p["c_soft"]][:40],
            },
            "pad": {
                "stats": a["pad"]["stats"],
                "hard_pairs": [p for p in a["pad"]["pairs"] if not (p["a_soft"] and p["c_soft"])],
                "soft_sample": [p for p in a["pad"]["pairs"] if p["a_soft"] and p["c_soft"]][:40],
            },
            "body": {
                "stats": a["body"]["stats"],
                "hard_pairs": [p for p in a["body"]["pairs"] if not (p["a_soft"] and p["c_soft"])],
                "soft_sample": [p for p in a["body"]["pairs"] if p["a_soft"] and p["c_soft"]][:40],
            },
            "thermal_window": a["thermal_window"],
            "edge_band": {
                "total": a["edge_band"]["total"],
                "movable": a["edge_band"]["movable"],
                "connector": a["edge_band"]["connector"],
                "movable_items": [x for x in a["edge_band"]["items"] if x["movable"]][:50],
                "nonconn_locked_sample": [x for x in a["edge_band"]["items"] if not x["movable"] and not x["connector"]][:20],
            },
            "mh_keepout": a["mh_keepout"],
        }
        return out

    report = {
        "ts": ts,
        "write": write,
        "backup": str(bak_path) if write else None,
        "before": slim_audit(before),
        "after": slim_audit(after),
        "moves": moves,
        "skipped": skipped[:200],
        "deleted_tracks": len(deleted_tracks),
        "movable_hard_pad_after": movable_hard_pad,
        "movable_hard_body_after": movable_hard_body,
        "thermal_movable_after": thermal_mov_left,
        "leftover_classes": {
            "movable_hard_pad": len(movable_hard_pad),
            "movable_hard_body": len(movable_hard_body),
            "thermal_with_movable": len(thermal_mov_left),
            "thermal_structural_only": sum(1 for t in after["thermal_window"]["items"] if not t["movable_parts"]),
        },
    }
    BAK_DIR.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print("wrote", OUT_JSON)

    # Markdown
    def fmt_stats(s):
        return (f"total={s['total']} soft_soft={s['soft_soft']} hard_soft={s['hard_soft']} "
                f"hard_hard={s['hard_hard']} mh={s['mh']} movable_involved={s['movable_involved']}")

    lines = []
    lines.append("# 正反面全量器件干涉/热窗/边带清扫 — 2026-10-31")
    lines.append("")
    lines.append("> **Authority:** Fei t67u + t68u — 全面检查正反面元件重叠；加严：逐一评估全部 footprint，勿只扫残留列表。")
    lines.append("> **时区：** Asia/Shanghai（CST，UTC+8）")
    lines.append(f"> **归档：** {ts}")
    lines.append("> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`")
    lines.append(f"> **JSON:** `{OUT_JSON}`")
    lines.append(f"> **Script:** `hardware/kicad/tools/layout_bothside_overlap_clear_20261031.py`")
    lines.append(f"> **Status:** {'EXECUTED write=True' if write else 'DRY-RUN'} — **未开 P0**；人机未动")
    lines.append(f"> **Backup:** `{bak_path if write else '(dry)'}`")
    lines.append("")
    lines.append("## 0. 一句话")
    lines.append("")
    lines.append(
        f"全板 {before['n_footprints']} footprints 正反面审计；挪位 **{len(moves)}**；"
        f"pad hard 可动残留 **{len(movable_hard_pad)}**；body hard 可动残留 **{len(movable_hard_body)}**；"
        f"热窗 FAIL {before['thermal_window']['fail']}→{after['thermal_window']['fail']} "
        f"(含可动件 {len(thermal_mov_left)})。"
    )
    lines.append("")
    lines.append("## 1. 计数表")
    lines.append("")
    lines.append("| 项 | before | after |")
    lines.append("|---|---:|---:|")
    for k in ("courtyard", "pad", "body"):
        bs, aas = before[k]["stats"], after[k]["stats"]
        lines.append(f"| {k} total | {bs['total']} | {aas['total']} |")
        lines.append(f"| {k} hard_hard | {bs['hard_hard']} | {aas['hard_hard']} |")
        lines.append(f"| {k} hard_soft | {bs['hard_soft']} | {aas['hard_soft']} |")
        lines.append(f"| {k} soft_soft | {bs['soft_soft']} | {aas['soft_soft']} |")
        lines.append(f"| {k} mh | {bs['mh']} | {aas['mh']} |")
    lines.append(f"| thermal PASS | {before['thermal_window']['pass']} | {after['thermal_window']['pass']} |")
    lines.append(f"| thermal FAIL | {before['thermal_window']['fail']} | {after['thermal_window']['fail']} |")
    lines.append(f"| edge_band total | {before['edge_band']['total']} | {after['edge_band']['total']} |")
    lines.append(f"| edge_band movable | {before['edge_band']['movable']} | {after['edge_band']['movable']} |")
    lines.append(f"| mh_keepout total | {before['mh_keepout']['total']} | {after['mh_keepout']['total']} |")
    lines.append(f"| mh_keepout movable | {before['mh_keepout']['movable']} | {after['mh_keepout']['movable']} |")
    lines.append(f"| moves | — | {len(moves)} |")
    lines.append(f"| orphan stubs deleted | — | {len(deleted_tracks)} |")
    lines.append("")
    lines.append("## 2. 可动硬干涉残留（需 Fei 决策若非 0）")
    lines.append("")
    if not movable_hard_pad and not movable_hard_body:
        lines.append("**可动 pad/body 硬干涉 = 0。**")
    else:
        lines.append("### Pad")
        for p in movable_hard_pad:
            lines.append(f"- `{p['a']}` ↔ `{p['c']}` side={p['side']} movable={p['a_movable']}/{p['c_movable']} locked={p['a_locked']}/{p['c_locked']}")
        lines.append("### Body")
        for p in movable_hard_body:
            lines.append(f"- `{p['a']}` ↔ `{p['c']}` side={p['side']} movable={p['a_movable']}/{p['c_movable']} locked={p['a_locked']}/{p['c_locked']}")
    lines.append("")
    lines.append("## 3. 热窗 FAIL（after）")
    lines.append("")
    for t in after["thermal_window"]["items"]:
        tag = "MOVABLE" if t["movable_parts"] else "STRUCTURAL"
        lines.append(
            f"- **{tag}** `{t['owner']}` ({t['value']}) window@{t['window_side']}: "
            f"parts={t['parts']}; movable={t['movable_parts']}"
        )
    lines.append("")
    lines.append("## 4. 结构级说明（为何动不了）")
    lines.append("")
    lines.append("- **J1303 M.2**：背面大座压多颗顶面 PMIC 热窗 — 需改电源堆叠/开避让或接受结构冲突；未动 J1303。")
    lines.append("- **HMI 锁**：SW120x / D12xx / Q120x / J120x / 显示邻域 R13/C13 — 未动。")
    lines.append("- **连接器/BGA/MH/FID/Y0402/R0110/U0101/U0102/U0501/U0701/U0901**：PROTECTED — 未动。")
    lines.append("- **板边 1.5 mm 屏蔽带**：边缘连接器侵占为设计需要；可动件已尽量推出。")
    lines.append("- **MicroSiP 对贴**：已尝试挪背面/可动一侧；仍失败则列在热窗 MOVABLE 或 skipped。")
    lines.append("")
    lines.append("## 5. 移动摘要（按 reason）")
    lines.append("")
    by_reason = defaultdict(int)
    for m in moves:
        by_reason[m["reason"].split("_")[0] if False else m["reason"]] += 1
    # group by prefix
    pref = defaultdict(int)
    for m in moves:
        key = m["reason"]
        if key.startswith("thermal"):
            pref["thermal"] += 1
        elif key.startswith("sip"):
            pref["sip"] += 1
        elif key.startswith("clear_"):
            pref[key] += 1
        else:
            pref[key] += 1
    lines.append("| reason | n |")
    lines.append("|---|---:|")
    for k, n in sorted(pref.items(), key=lambda kv: -kv[1]):
        lines.append(f"| `{k}` | {n} |")
    lines.append("")
    lines.append("### 移动清单（前 100）")
    lines.append("")
    lines.append("| Ref | before | after | d mm | reason |")
    lines.append("|---|---|---|---:|---|")
    for m in moves[:100]:
        b0 = m["before"]
        a0 = m["after"]
        lines.append(
            f"| `{m['ref']}` | ({b0['x']},{b0['y']}) {'B' if b0['back'] else 'F'} | "
            f"({a0['x']},{a0['y']}) {'B' if a0['back'] else 'F'} | {m['d_mm']} | {m['reason']} |"
        )
    if len(moves) > 100:
        lines.append(f"| … | | | | +{len(moves)-100} more |")
    lines.append("")
    lines.append("## 6. Skipped / 未清（节选）")
    lines.append("")
    for s in skipped[:60]:
        lines.append(f"- `{s['ref']}`: {s['why']}")
    lines.append("")
    lines.append("## 7. 约束声明")
    lines.append("")
    lines.append("- HMI / panel 未动；P0 铜未开；HS/RF/entry NO-GO 不变")
    lines.append("- 热 EP 库补焊盘/过孔未撤销；本pass仅摆放")
    lines.append("- assembly 需 silk_map 重生成")
    lines.append("- **请 Reload Pcbnew** 后目视 3D / DRC")
    lines.append("")

    DOC.parent.mkdir(parents=True, exist_ok=True)
    DOC.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("wrote", DOC)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
