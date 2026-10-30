# -*- coding: utf-8 -*-
"""Layout via/slot/interference sweep 2026-10-30 (refined).

Fei t52u: parts over vias/slots + interference. P0 STOPPED — placement only.
HMI fixed. --write applies with backup.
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
OUT_JSON = BAK_DIR / "layout_via_interference_sweep_20261030.json"
DOC = ROOT / "docs/specs/layout-via-interference-sweep-2026-10-30.md"
REPO_BAK = ROOT / "hardware/kicad/pascal-sdr-min/_bak"
TOOLS = ROOT / "hardware/kicad/tools"

GAP = 0.15
CELL = 2.0
RF_Y = 130.5
MAX_MOVE_MM = 10.0
MAX_MOVES = 100
VIA_FIELD_N = 4
EDGE_CLEAR_MM = 0.40
MH_R = 3.2
SLOT_CLEAR_MM = 0.35

SOFT = re.compile(r"^(TP|C|R|D|FB)\d")
PROTECTED = re.compile(
    r"^(U0501|U0701|U0901|U0101|U0102|R0110|J0101|J0102|J0103|J0104|J0601|J110[1-8]|"
    r"J1201|J1202|J1301|J1302|J1303|MH\d+|FID\d+|SW\d+|BT\d+|Y0402|T0401|"
    r"TP096[2-5]|TP0463|Q120\d+|D12\d+|LED\d+)$"
)
DISPLAY_KEEP = {
    "R1305", "R1310", "R1312", "R1307", "R1309", "R1313", "R1314", "R1315",
    "R1301", "R1303", "R1308", "R1302", "R1304", "R1300", "R1306",
    "R1311", "R1316", "R1317", "R1318", "R1319", "R1320", "R1321", "R1322",
    "R1323", "R1324", "R1325", "C1302", "C1322",
}
# Expand sheet-13 near-edge caps as HMI/edge-connector neighborhood — do not yank far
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
BGA_PDN = ("U0501", "U0701", "U0901", "U0101")
HMI_HOLE_OWNERS = re.compile(r"^(SW120\d+|J120\d+|J010\d+)$")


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


def expand(bb, m):
    return bb[0] - m, bb[1] - m, bb[2] + m, bb[3] + m


def pt_in_bb(x, y, bb, margin=0.0):
    return (bb[0] - margin) <= x <= (bb[2] + margin) and (bb[1] - margin) <= y <= (bb[3] + margin)


def set_pose(fp, x, y, back, ang):
    if fp.IsFlipped() != back:
        fp.Flip(fp.GetPosition(), False)
    fp.SetPosition(pcbnew.VECTOR2I_MM(x, y))
    fp.SetOrientationDegrees(ang)


def cell_keys(bb, margin=GAP):
    x0 = int(math.floor((bb[0] - margin) / CELL))
    y0 = int(math.floor((bb[1] - margin) / CELL))
    x1 = int(math.floor((bb[2] + margin) / CELL))
    y1 = int(math.floor((bb[3] + margin) / CELL))
    for ix in range(x0, x1 + 1):
        for iy in range(y0, y1 + 1):
            yield (ix, iy)


def circle_hits_bb(cx, cy, r, bb):
    qx = min(max(cx, bb[0]), bb[2])
    qy = min(max(cy, bb[1]), bb[3])
    return (cx - qx) ** 2 + (cy - qy) ** 2 <= r * r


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
        nm(edge.GetLeft()) + EDGE_CLEAR_MM,
        nm(edge.GetTop()) + EDGE_CLEAR_MM,
        nm(edge.GetRight()) - EDGE_CLEAR_MM,
        nm(edge.GetBottom()) - EDGE_CLEAR_MM,
    )

    vias = []
    for t in b.GetTracks():
        if t.GetClass() != "PCB_VIA":
            continue
        pos = t.GetPosition()
        drill = nm(t.GetDrill()) / 2.0
        try:
            copper_r = nm(t.GetWidth(pcbnew.F_Cu)) / 2.0
        except Exception:
            copper_r = drill + 0.15
        net = t.GetNetname() if hasattr(t, "GetNetname") else ""
        vias.append({
            "x": nm(pos.x), "y": nm(pos.y),
            "drill_r": drill, "copper_r": copper_r, "net": net or "",
        })
    via_grid = defaultdict(list)
    for i, v in enumerate(vias):
        ix, iy = int(math.floor(v["x"] / CELL)), int(math.floor(v["y"] / CELL))
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                via_grid[(ix + dx, iy + dy)].append(i)

    # True holes only (NPTH / slot drills) + separate MH keepouts
    holes = []
    mh_keep = []
    for fp in b.GetFootprints():
        ref = fp.GetReference()
        for p in fp.Pads():
            attr = p.GetAttribute()
            is_npth = attr == pcbnew.PAD_ATTRIB_NPTH
            try:
                drill = p.GetDrillSize()
                dw, dh = nm(drill.x), nm(drill.y)
            except Exception:
                dw = dh = 0.0
            if dw <= 0 and dh <= 0:
                continue
            is_slot = max(dw, dh) / max(min(dw, dh), 1e-9) > 1.4 and max(dw, dh) >= 0.6
            if not (is_npth or is_slot):
                continue
            pos = p.GetPosition()
            holes.append({
                "x": nm(pos.x), "y": nm(pos.y),
                "rx": max(dw, 0.3) / 2.0 + SLOT_CLEAR_MM,
                "ry": max(dh, 0.3) / 2.0 + SLOT_CLEAR_MM,
                "kind": "npth" if is_npth and not is_slot else ("slot" if is_slot else "npth"),
                "owner": ref,
            })
    for href in list(by):
        if not href.startswith("MH"):
            continue
        mh = by[href]
        mh_keep.append({
            "x": nm(mh.GetPosition().x), "y": nm(mh.GetPosition().y),
            "rx": MH_R, "ry": MH_R, "kind": "mh_keepout", "owner": href,
        })

    # BGA PDN shadows (both sides) — do not yank via-field caps out of these
    bga_shadows = []
    for br in BGA_PDN:
        if br not in by:
            continue
        bb = box(by[br])
        bga_shadows.append(expand(bb, 1.0))

    def under_bga(bb):
        cx, cy = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
        return any(pt_in_bb(cx, cy, s) for s in bga_shadows)

    zone_keepouts = []
    for z in b.Zones():
        try:
            if z.GetIsRuleArea() and z.GetDoNotAllowFootprints():
                bb = z.GetBoundingBox()
                zone_keepouts.append((
                    nm(bb.GetLeft()), nm(bb.GetTop()), nm(bb.GetRight()), nm(bb.GetBottom()),
                    "keepout",
                ))
        except Exception:
            pass

    boxes = {False: {}, True: {}}
    bodies = {}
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
        boxes[False].clear(); boxes[True].clear()
        grid[False].clear(); grid[True].clear()
        bodies.clear()
        for r, f in by.items():
            bb = box(f)
            put_ref(r, f.IsFlipped(), bb)
            bodies[r] = body_box(f)

    rebuild()

    def conflicts_at(ref, back, bb):
        hits = []
        for k in cell_keys(bb):
            for c in grid[back][k]:
                if c == ref:
                    continue
                if hit(bb, boxes[back][c]):
                    hits.append(c)
        return hits

    def vias_in_bb(bb, margin=0.0):
        out = []
        seen = set()
        for k in cell_keys(expand(bb, margin), margin=0):
            for i in via_grid.get(k, []):
                if i in seen:
                    continue
                seen.add(i)
                v = vias[i]
                if pt_in_bb(v["x"], v["y"], bb, margin=margin + v["drill_r"]):
                    out.append(i)
        return out

    def holes_hitting(bb, hole_list, ignore_owner=None):
        out = []
        for h in hole_list:
            if ignore_owner and h["owner"] == ignore_owner:
                continue
            qx = min(max(h["x"], bb[0]), bb[2])
            qy = min(max(h["y"], bb[1]), bb[3])
            if ((h["x"] - qx) / max(h["rx"], 1e-6)) ** 2 + ((h["y"] - qy) / max(h["ry"], 1e-6)) ** 2 <= 1.0:
                out.append(h)
        return out

    def pad_hits_foreign_via(fp):
        ref = fp.GetReference()
        hits = []
        for p in fp.Pads():
            if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                continue
            pos = p.GetPosition()
            px, py = nm(pos.x), nm(pos.y)
            try:
                size = p.GetSize()
                pr = max(nm(size.x), nm(size.y)) / 2.0
            except Exception:
                pr = 0.3
            try:
                pnet = p.GetNetname() or ""
            except Exception:
                pnet = ""
            ix, iy = int(math.floor(px / CELL)), int(math.floor(py / CELL))
            for i in via_grid.get((ix, iy), []):
                v = vias[i]
                dist = math.hypot(v["x"] - px, v["y"] - py)
                if dist <= pr + v["copper_r"] - 0.05:
                    if pnet and v["net"] and pnet == v["net"]:
                        continue  # same-net fanout/stitch OK
                    hits.append({
                        "pad": p.GetNumber(), "via_net": v["net"], "pad_net": pnet,
                        "dist": round(dist, 3),
                    })
        return hits

    # --- AUDIT ---
    over_true_hole = []
    over_mh = []
    over_via_field = []
    pad_via = []
    over_edge = []
    rf_power_L = []

    for r, f in by.items():
        bb = boxes[f.IsFlipped()][r]
        body = bodies[r]
        if bb[0] < limits[0] or bb[1] < limits[1] or bb[2] > limits[2] or bb[3] > limits[3]:
            over_edge.append({"ref": r, "locked": is_locked(r)})

        th = holes_hitting(body, holes, ignore_owner=r)
        if is_soft(r):
            seen = {(h["owner"], h["x"], h["y"]) for h in th}
            for h in holes_hitting(bb, holes, ignore_owner=r):
                key = (h["owner"], h["x"], h["y"])
                if key not in seen:
                    th.append(h)
        if th:
            over_true_hole.append({
                "ref": r, "locked": is_locked(r), "soft": is_soft(r),
                "hits": [{"kind": h["kind"], "owner": h["owner"], "x": round(h["x"], 3), "y": round(h["y"], 3)} for h in th[:6]],
                "n": len(th), **pose_dict(f),
            })

        mh = holes_hitting(body, mh_keep, ignore_owner=r)
        if mh and is_soft(r):
            over_mh.append({
                "ref": r, "locked": is_locked(r), "soft": True,
                "hits": [{"kind": h["kind"], "owner": h["owner"]} for h in mh[:3]],
                "n": len(mh), **pose_dict(f),
            })

        # via field: soft not under BGA PDN shadow, dense or any if courtyard covers vias suspiciously on front silk concern
        if is_soft(r) and not under_bga(body):
            vi = vias_in_bb(body, margin=0.0)
            n = len(vi)
            if n >= VIA_FIELD_N:
                over_via_field.append({
                    "ref": r, "locked": is_locked(r), "soft": True,
                    "via_n": n, "under_bga": False, **pose_dict(f),
                })

        pv = pad_hits_foreign_via(f)
        if pv and is_soft(r) and not under_bga(body):
            pad_via.append({"ref": r, "locked": is_locked(r), "n": len(pv), "hits": pv[:3], **pose_dict(f)})

        if r.startswith("L") and pose_dict(f)["y"] < RF_Y:
            val = f.GetValue() or ""
            if "TCCH" not in val.upper() and "RF" not in val.upper():
                rf_power_L.append({"ref": r, "value": val, **pose_dict(f)})

    def pairs():
        out = []
        for back in (False, True):
            refs = list(boxes[back])
            for a in refs:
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

    before_ps = pairs()
    before_st = stats(before_ps)

    # Offenders priority: true hole > mh > pad_via > via_field > hard_soft
    offenders = []
    for item in over_true_hole:
        if not item["locked"] and item["soft"]:
            offenders.append(("true_hole", item["ref"], item))
    for item in over_mh:
        if not item["locked"]:
            offenders.append(("mh", item["ref"], item))
    for item in pad_via:
        if not item["locked"]:
            offenders.append(("pad_via", item["ref"], item))
    for item in over_via_field:
        if not item["locked"]:
            offenders.append(("via_field", item["ref"], item))

    hs_list = []
    for _b, a, c in before_ps:
        if a.startswith("MH") or c.startswith("MH"):
            continue
        if is_soft(a) ^ is_soft(c):
            soft, hard = (a, c) if is_soft(a) else (c, a)
            hs_list.append((soft, hard))
            if not is_locked(soft):
                offenders.append(("hard_soft", soft, {"hard": hard}))

    rank = {"true_hole": 0, "mh": 1, "pad_via": 2, "via_field": 3, "hard_soft": 4}
    by_ref = {}
    for reason, ref, meta in offenders:
        if ref not in by_ref or rank[reason] < rank[by_ref[ref][0]]:
            by_ref[ref] = (reason, meta)
    ordered = sorted(by_ref.items(), key=lambda kv: rank[kv[1][0]])

    def try_pose(ref, x, y, back, ang):
        fp = by[ref]
        old = pose_dict(fp)
        set_pose(fp, x, y, back, ang)
        bb = box(fp)
        body = body_box(fp)
        if bb[0] < limits[0] or bb[1] < limits[1] or bb[2] > limits[2] or bb[3] > limits[3]:
            set_pose(fp, old["x"], old["y"], old["back"], old["rot"])
            return False, "edge", old
        hard_hits = [c for c in conflicts_at(ref, back, bb) if not is_soft(c)]
        if hard_hits:
            set_pose(fp, old["x"], old["y"], old["back"], old["rot"])
            return False, f"hard:{hard_hits[:4]}", old
        # must clear true holes (never land on HMI/connector holes)
        th = holes_hitting(body, holes, ignore_owner=ref)
        if th:
            set_pose(fp, old["x"], old["y"], old["back"], old["rot"])
            return False, "hole", old
        # clear MH keepout
        if holes_hitting(body, mh_keep, ignore_owner=ref):
            set_pose(fp, old["x"], old["y"], old["back"], old["rot"])
            return False, "mh", old
        # soft: avoid dense via field outside BGA
        if is_soft(ref) and not under_bga(body):
            if len(vias_in_bb(body, margin=0.0)) >= VIA_FIELD_N:
                set_pose(fp, old["x"], old["y"], old["back"], old["rot"])
                return False, "viafield", old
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
            cap = min(cap, 5.0)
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
        return best

    moves = []
    skipped = []
    moved_refs = set()

    for ref, (reason, meta) in ordered:
        if len(moves) >= MAX_MOVES:
            break
        if ref not in by or is_locked(ref) or ref in moved_refs:
            continue
        if not is_soft(ref):
            skipped.append({"ref": ref, "why": f"non_soft_{reason}_Fei_eyes"})
            continue
        slot = find_slot(ref)
        if not slot:
            skipped.append({"ref": ref, "why": f"no_slot_for_{reason}"})
            continue
        _score, x, y, back, ang = slot
        ok, _, _ = try_pose(ref, x, y, back, ang)
        if not ok:
            skipped.append({"ref": ref, "why": f"recheck_fail_{reason}"})
            continue
        moves.append(commit_pose(ref, x, y, back, ang, f"clear_{reason}"))
        moved_refs.add(ref)

    # Second pass HS
    rebuild()
    for soft, hard in hs_list:
        if len(moves) >= MAX_MOVES:
            break
        if soft in moved_refs or is_locked(soft) or soft not in by:
            continue
        side = by[soft].IsFlipped()
        if by[hard].IsFlipped() != side:
            continue
        sb = boxes[side].get(soft) or box(by[soft])
        hb = boxes[side].get(hard) or box(by[hard])
        if not hit(sb, hb):
            continue
        slot = find_slot(soft, max_r=8.0)
        if not slot:
            skipped.append({"ref": soft, "why": f"no_slot2_HS_vs_{hard}"})
            continue
        _score, x, y, back, ang = slot
        if try_pose(soft, x, y, back, ang)[0]:
            moves.append(commit_pose(soft, x, y, back, ang, f"clear_HS_vs_{hard}"))
            moved_refs.add(soft)

    rebuild()
    after_ps = pairs()
    after_st = stats(after_ps)

    def reaudit():
        hole_left, mh_left, via_left = [], [], []
        for r, f in by.items():
            body = bodies[r]
            bb = boxes[f.IsFlipped()][r]
            th = holes_hitting(body, holes, ignore_owner=r)
            if is_soft(r):
                seen = {(h["owner"], h["x"], h["y"]) for h in th}
                for h in holes_hitting(bb, holes, ignore_owner=r):
                    key = (h["owner"], h["x"], h["y"])
                    if key not in seen:
                        th.append(h)
            if th:
                hole_left.append({
                    "ref": r, "locked": is_locked(r), "soft": is_soft(r), "n": len(th),
                    "hits": [{"kind": h["kind"], "owner": h["owner"]} for h in th[:4]],
                })
            if is_soft(r):
                mh = holes_hitting(body, mh_keep, ignore_owner=r)
                if mh:
                    mh_left.append({"ref": r, "locked": is_locked(r), "n": len(mh),
                                    "hits": [{"owner": h["owner"]} for h in mh[:2]]})
                if not under_bga(body):
                    n = len(vias_in_bb(body, margin=0.0))
                    if n >= VIA_FIELD_N:
                        via_left.append({"ref": r, "locked": is_locked(r), "via_n": n})
        return hole_left, mh_left, via_left

    hole_after, mh_after, via_after = reaudit()

    deleted_tracks = []
    if write and moves:
        old_centers = {m["ref"]: (m["before"]["x"], m["before"]["y"]) for m in moves}
        pad_pts = []
        for r in moved_refs:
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
    for _b, a, c in after_ps:
        if a.startswith("MH") or c.startswith("MH"):
            continue
        if is_soft(a) ^ is_soft(c):
            soft, hard = (a, c) if is_soft(a) else (c, a)
            residual_hs.append({
                "soft": soft, "hard": hard,
                "soft_locked": is_locked(soft), "hard_locked": is_locked(hard),
            })

    fei_eyes = []
    for item in hole_after:
        if item["locked"] or not item["soft"]:
            fei_eyes.append({"ref": item["ref"], "class": "true_hole", "locked": item["locked"], "hits": item["hits"]})
        else:
            fei_eyes.append({"ref": item["ref"], "class": "true_hole_soft_residual", "hits": item["hits"]})
    for item in mh_after:
        fei_eyes.append({"ref": item["ref"], "class": "mh_keepout", "locked": item["locked"], "hits": item["hits"]})
    for item in via_after:
        if not item["locked"]:
            fei_eyes.append({"ref": item["ref"], "class": "via_field_residual", "via_n": item["via_n"]})
    for x in residual_hs:
        if x["soft_locked"] or x["hard"].startswith("J") or x["hard"].startswith("SW"):
            fei_eyes.append({"pair": [x["soft"], x["hard"]], "class": "HS_near_HMI_or_conn"})
        elif not x["soft_locked"]:
            fei_eyes.append({"pair": [x["soft"], x["hard"]], "class": "HS_movable_residual"})
    for note in rf_power_L:
        fei_eyes.append({"ref": note["ref"], "class": "L_RF_boundary", **note})
    # hard over true holes
    for item in over_true_hole:
        if not item["soft"]:
            fei_eyes.append({"ref": item["ref"], "class": "hard_over_hole", "hits": item["hits"], "locked": item["locked"]})

    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    bak_path = None
    if write:
        BAK_DIR.mkdir(parents=True, exist_ok=True)
        REPO_BAK.mkdir(parents=True, exist_ok=True)
        bak_path = BAK_DIR / f"pascal-sdr-min.before-via-interf-sweep-{ts}.kicad_pcb"
        shutil.copy2(BOARD, bak_path)
        shutil.copy2(BOARD, REPO_BAK / bak_path.name)
        b.Save(str(BOARD))

    report = {
        "time": datetime.now().isoformat(timespec="seconds"),
        "tz": "Asia/Shanghai",
        "write": write,
        "board": str(BOARD),
        "backup": str(bak_path) if bak_path else None,
        "via_count": len(vias),
        "true_hole_count": len(holes),
        "mh_keep_count": len(mh_keep),
        "before_courtyard": before_st,
        "after_courtyard": after_st,
        "audit_before": {
            "true_hole": len(over_true_hole),
            "true_hole_soft_unlocked": sum(1 for x in over_true_hole if x["soft"] and not x["locked"]),
            "mh_soft": len(over_mh),
            "via_field_soft_non_bga": len(over_via_field),
            "pad_via_soft_non_bga": len(pad_via),
            "over_edge": len(over_edge),
            "rf_power_L": rf_power_L,
        },
        "over_true_hole_before": over_true_hole,
        "over_mh_before": over_mh,
        "over_via_field_before": sorted(over_via_field, key=lambda x: -x["via_n"])[:40],
        "pad_via_before": pad_via[:30],
        "moves": moves,
        "moved_count": len(moves),
        "moved_refs": [m["ref"] for m in moves],
        "skipped": skipped[:80],
        "hole_after": hole_after,
        "mh_after": mh_after,
        "via_after": via_after[:40],
        "residual_hs_movable": [x for x in residual_hs if not x["soft_locked"]][:40],
        "deleted_tracks": deleted_tracks,
        "fei_eyes": fei_eyes[:80],
        "hmi_untouched": True,
        "p0_not_continued": True,
        "gates": "NO-GO copper / placement freeze / fab; layout fix only; TRIAL≠GO",
    }
    BAK_DIR.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    try:
        shutil.copy2(Path(__file__).resolve() if "__file__" in dir() else BAK_DIR / "layout_via_interference_sweep_20261030.py",
                     TOOLS / "layout_via_interference_sweep_20261030.py")
    except Exception:
        pass

    print(json.dumps({
        "write": write,
        "before_cy": before_st,
        "after_cy": after_st,
        "true_hole_before": len(over_true_hole),
        "true_hole_soft_unlocked_before": sum(1 for x in over_true_hole if x["soft"] and not x["locked"]),
        "mh_soft_before": len(over_mh),
        "via_field_before": len(over_via_field),
        "moved": len(moves),
        "moved_refs": [m["ref"] for m in moves],
        "hole_after": len(hole_after),
        "hole_soft_unlocked_after": sum(1 for x in hole_after if x["soft"] and not x["locked"]),
        "mh_after": len(mh_after),
        "via_after": len(via_after),
        "deleted_tracks": len(deleted_tracks),
        "skipped": len(skipped),
        "fei_eyes": len(fei_eyes),
        "backup": report["backup"],
        "json": str(OUT_JSON),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
