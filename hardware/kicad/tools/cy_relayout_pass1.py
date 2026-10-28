"""CY Pass1 — non-HMI courtyard / display R130x repark (zone-based, no auto-scatter).

Authority: Fei t40u 1.12 CY + F05 deferred R130x.
Hard locks: J1201/J1202/SW120*/U0501/U0901/U0701/J130*/J0601/J110*/MH/FID/...
Dry-run default; --write saves PCB + JSON and appends results to the Pass1 MD.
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
OUT_JSON = Path(r"D:/pascal-build/pcb/cy_relayout_pass1.json")
BAK_DIR = Path(r"D:/pascal-build/pcb")
DOC = ROOT / "docs/specs/cy-relayout-pass1-2026-10-26.md"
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
# Park IM straps first (need space), then OL_EN / related
DISPLAY_REPARK = ("R1313", "R1314", "R1315", "R1307", "R1309")
DISPLAY_KEEP = {"R1305", "R1310", "R1312"}
WEST_LEAVE = {f"R13{i:02d}" for i in range(16, 26)}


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


def main() -> int:
    write = "--write" in sys.argv
    try:
        fs = open(BOARD, "r+b")
        fs.close()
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

    before = pairs()
    before_st = stats(before)
    print("BEFORE", before_st, flush=True)
    moves = []

    def park_near_j1201(ref: str) -> bool:
        if ref not in by or PROTECTED.match(ref) or ref in DISPLAY_KEEP:
            return False
        f = by[ref]
        ox, oy = nm(f.GetPosition().x), nm(f.GetPosition().y)
        oa, ob = float(f.GetOrientationDegrees()), f.IsFlipped()
        before_pose = pose_dict(f)
        candidates = []
        for back in (True, False):
            for ang in (0.0, 90.0, oa, 180.0):
                for xi in range(0, 70):
                    x = 150.0 + xi * 0.5
                    for yi in range(0, 80):
                        y = 155.0 + yi * 0.5
                        if x > limits[2] - 0.3 or y > limits[3] - 0.3 or y < RF_Y + 1:
                            continue
                        d = math.hypot(x - jx, y - jy)
                        if d > 28:
                            continue
                        score = (0 if back else 2, d, 0 if back == ob else 1)
                        candidates.append((score, x, y, back, ang))
        candidates.sort(key=lambda c: c[0])
        tried = 0
        for _score, x, y, back, ang in candidates:
            tried += 1
            set_pose(f, float(x), float(y), back, float(ang))
            rbb = box(f)
            if not free_est(rbb, back, {ref}):
                continue
            clear_ref(ref)
            put_ref(ref, back, rbb)
            half[ref] = (max(0.2, (rbb[2] - rbb[0]) * 0.5), max(0.2, (rbb[3] - rbb[1]) * 0.5))
            after_pose = pose_dict(f)
            moves.append(
                {
                    "ref": ref,
                    "phase": "A_display_repark",
                    "before": before_pose,
                    "after": after_pose,
                    "dist_to_j1201": round(
                        math.hypot(after_pose["x"] - jx, after_pose["y"] - jy), 3
                    ),
                    "tries": tried,
                }
            )
            print(
                f"  PARK {ref}: ({before_pose['x']},{before_pose['y']}) -> "
                f"({after_pose['x']},{after_pose['y']}) "
                f"{'B' if after_pose['back'] else 'F'} "
                f"dJ={moves[-1]['dist_to_j1201']} tries={tried}",
                flush=True,
            )
            return True
        set_pose(f, ox, oy, ob, oa)
        print(f"  FAIL park {ref} (real-CY grid, tried={tried})", flush=True)
        return False

    print("Phase A: display R130x repark", flush=True)
    for ref in DISPLAY_REPARK:
        park_near_j1201(ref)

    def rehome_soft(ref: str, park: bool = False) -> bool:
        if ref not in by or PROTECTED.match(ref) or not SOFT.match(ref):
            return False
        if ref in DISPLAY_KEEP or ref in WEST_LEAVE:
            park = False
        f = by[ref]
        ox, oy = nm(f.GetPosition().x), nm(f.GetPosition().y)
        oa, ob = float(f.GetOrientationDegrees()), f.IsFlipped()
        before_pose = pose_dict(f)
        best = None
        for rad, step in ((10, 1), (18, 2)):
            for back in (ob, not ob):
                for ang in (oa, 0.0, 90.0):
                    for dx in range(-rad, rad + 1, step):
                        for dy in range(-rad, rad + 1, step):
                            if math.hypot(dx, dy) > rad:
                                continue
                            x, y = ox + dx, oy + dy
                            if y < RF_Y and oy >= RF_Y:
                                continue
                            if oy < RF_Y and y >= RF_Y:
                                continue
                            if ref in WEST_LEAVE and x > 140:
                                continue
                            if ref in DISPLAY_REPARK and x < 145:
                                continue
                            ebb = est_bb(ref, x, y, ang)
                            if free_est(ebb, back, {ref}):
                                cand = (0 if back == ob else 1, math.hypot(dx, dy), x, y, back, ang)
                                if best is None or cand[:2] < best[:2]:
                                    best = cand
                    if best and best[1] <= 4:
                        break
                if best and best[1] <= 4:
                    break
            if best is not None:
                break
        if best is None and park and ref not in WEST_LEAVE and ref not in DISPLAY_KEEP:
            for y in [135.0 + j * 1.5 for j in range(30)]:
                if y > 180:
                    break
                for x in [110.0 + i * 1.5 for i in range(40)]:
                    if x > 170:
                        break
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
        x, y, back, ang = float(best[2]), float(best[3]), best[4], float(best[5])
        set_pose(f, x, y, back, ang)
        rbb = box(f)
        if not free_est(rbb, back, {ref}):
            set_pose(f, ox, oy, ob, oa)
            return False
        clear_ref(ref)
        put_ref(ref, back, rbb)
        half[ref] = (max(0.2, (rbb[2] - rbb[0]) * 0.5), max(0.2, (rbb[3] - rbb[1]) * 0.5))
        after_pose = pose_dict(f)
        moves.append(
            {"ref": ref, "phase": "B_soft_clear", "before": before_pose, "after": after_pose}
        )
        return True

    print("Phase B: soft courtyard clearance", flush=True)
    for rnd in range(10):
        ps = pairs()
        deg = defaultdict(int)
        must = set()
        for _b, a, c in ps:
            if a.startswith("MH") or c.startswith("MH"):
                continue
            sa, sc = bool(SOFT.match(a)), bool(SOFT.match(c))
            if sa and not sc and not PROTECTED.match(a):
                must.add(a)
                deg[a] += 3
            if sc and not sa and not PROTECTED.match(c):
                must.add(c)
                deg[c] += 3
            if sa and sc:
                if not PROTECTED.match(a):
                    must.add(a)
                    deg[a] += 1
                if not PROTECTED.match(c):
                    must.add(c)
                    deg[c] += 1
        order = sorted((r for r in must if r not in DISPLAY_KEEP), key=lambda r: -deg[r])
        use_park = rnd >= 3
        n = 0
        for ref in order:
            if rehome_soft(ref, park=use_park):
                n += 1
        st = stats(ps)
        print(
            f"  round {rnd+1}: pairs={len(ps)} candidates={len(order)} moved={n} park={use_park} {st}",
            flush=True,
        )
        if n == 0:
            break

    after = pairs()
    after_st = stats(after)
    print("AFTER", after_st, flush=True)

    hh = [
        [a, c]
        for _b, a, c in after
        if not SOFT.match(a)
        and not SOFT.match(c)
        and not (a.startswith("MH") or c.startswith("MH"))
    ]
    hs = [
        [a, c]
        for _b, a, c in after
        if (bool(SOFT.match(a)) != bool(SOFT.match(c)))
        and not (a.startswith("MH") or c.startswith("MH"))
    ]

    r13_after = {}
    for ref in list(DISPLAY_REPARK) + sorted(DISPLAY_KEEP) + ["R1300", "R1306", "R1308"]:
        if ref in by:
            r13_after[ref] = pose_dict(by[ref])

    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S Asia/Shanghai")
    result = {
        "authority": "Fei t40u CY + F05 R130x",
        "timestamp_local": ts,
        "board": str(BOARD),
        "write": write,
        "limits_mm": [round(x, 3) for x in limits],
        "j1201": [round(jx, 3), round(jy, 3)],
        "before": before_st,
        "after": after_st,
        "moved_n": len(moves),
        "moved_refs": sorted({m["ref"] for m in moves}),
        "moves": moves,
        "display_after": r13_after,
        "residual_hard_hard": hh,
        "residual_hard_soft": hs[:40],
        "residual_hard_soft_n": len(hs),
        "pass2_queue": [
            "hard_hard IC-IC (U0501/U0402, U0310 cluster, Q1201/Q1202, U0602/U0801, ...) — needs Fei IC-nudge auth",
            "SoC↔J1201 QSPI corridor after soft density drops",
            "R1300/R1306 SGM west cluster zone tidy",
            "SW1203 vs J1201 courtyard (HMI lock — manual/exempt)",
            "RF-side softs north of RF_Y only under F28/F29 rules",
        ],
        "frozen_not_touched": [
            "J1201/J1202/SW120*",
            "U0501/U0901/U0701",
            "J1301-3/J0601/J110*",
            "RF/JESD/LPDDR/SYNCIN final copper",
            "placement freeze / fab",
        ],
    }

    if write:
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        bak = BAK_DIR / f"pascal-sdr-min.before-cy-pass1-write-{stamp}.kicad_pcb"
        BAK_DIR.mkdir(parents=True, exist_ok=True)
        shutil.copy2(BOARD, bak)
        REPO_BAK.mkdir(parents=True, exist_ok=True)
        shutil.copy2(BOARD, REPO_BAK / f"pascal-sdr-min.kicad_pcb.bak-cy-pass1-{stamp}")
        result["backup"] = str(bak)
        try:
            fs = open(BOARD, "r+b")
            fs.close()
        except OSError as e:
            raise SystemExit(f"PCB locked at save: {e}")
        b.Save(str(BOARD))
        print(f"saved: {BOARD}", flush=True)
        print(f"backup: {bak}", flush=True)

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"json: {OUT_JSON}", flush=True)

    # rewrite After section in MD (replace if present)
    body = DOC.read_text(encoding="utf-8")
    marker = "## After (script result)"
    if marker in body:
        body = body[: body.index(marker)].rstrip() + "\n"
    lines = [f"\n{marker}\n"]
    lines.append(f"\n- **Time:** {ts}\n")
    lines.append(f"- **Write:** {write}\n")
    lines.append(f"- **Backup:** `{result.get('backup', '(dry-run)')}`\n")
    lines.append(f"- **JSON:** `{OUT_JSON}`\n")
    lines.append(f"- Courtyard pairs: **{before_st}** → **{after_st}**\n")
    lines.append(f"- Moved refs (**{len(moves)}**): `{', '.join(result['moved_refs'])}`\n")
    lines.append("\n### Display R130x after\n\n")
    lines.append("| Ref | After (x,y) | Side | d→J1201 |\n|---|---|---|---|\n")
    for ref, p in r13_after.items():
        d = math.hypot(p["x"] - jx, p["y"] - jy)
        lines.append(
            f"| {ref} | ({p['x']},{p['y']}) | {'B' if p['back'] else 'F'} | {d:.2f} |\n"
        )
    lines.append("\n### Residual hard_hard (Pass2 / manual)\n\n")
    for a, c in hh:
        lines.append(f"- `{a}` vs `{c}`\n")
    lines.append(f"\n### Residual hard_soft count: **{len(hs)}** (sample in JSON)\n")
    lines.append("\n### Pass2 queue\n\n")
    for q in result["pass2_queue"]:
        lines.append(f"- {q}\n")
    lines.append(
        "\n### DRC notes\n\n"
        "- This pass is **placement-only** (no new tracks). Reload Pcbnew and re-run DRC.\n"
        "- Expect silk/courtyard churn near moved softs; F05 stubs may need re-aim after R1307/09/13–15 move.\n"
        "- Copper-GO / placement freeze / fab release **unchanged**.\n"
    )
    DOC.write_text(body + "".join(lines), encoding="utf-8")
    print(f"doc updated: {DOC}", flush=True)
    if not write:
        print("dry-run only (pass --write to save)", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())