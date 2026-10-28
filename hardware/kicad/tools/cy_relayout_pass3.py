"""CY Pass3 — residual HH cluster group relocate + TPS65400 §11.2 placement.

Authority: Fei t40u 1.12 CY + parent CY Pass3 brief 2026-10-26.
Hard locks: J1201/J1202/SW120*; J0102/U0102/U0101; prefer not move U0501/U0701/U0901.
Copper gates / pours / freeze lift UNCHANGED. Placement only.
Dry-run default; --write saves PCB + JSON + MD.

Final poses chosen by sequential empty-slot search (see D:/pascal-build/pcb/_cy_pass3_seq7.py).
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
OUT_JSON = Path(r"D:/pascal-build/pcb/cy_relayout_pass3.json")
BAK_DIR = Path(r"D:/pascal-build/pcb")
DOC = ROOT / "docs/specs/cy-relayout-pass3-2026-10-26.md"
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
DISPLAY_KEEP = {
    "R1305", "R1310", "R1312", "R1307", "R1309", "R1313", "R1314", "R1315",
    "R1301", "R1303", "R1308", "R1302", "R1304",
}
EXEMPT_PAIRS = {
    frozenset(("J0102", "U0102")),
    frozenset(("U0102", "U0101")),
    frozenset(("SW1203", "J1201")),
}
U0203 = "U0203"

# Ordered explicit plan (x, y, rot). Helpers first, then cluster members.
ORDERED_PLAN = [
    # Preclear helpers for TPS / bay geometry
    ("Y0403", 171.0, 158.0, 90.0, "preclear_Y"),
    ("U0204", 166.0, 159.0, 0.0, "C_bay_U0204"),  # south clear of U0310
    ("U0309", 165.0, 152.0, 0.0, "preclear_U0309"),
    ("U0307", 140.0, 170.0, 0.0, "preclear_U0307"),
    ("U0303", 155.0, 175.0, 0.0, "preclear_U0303"),
    ("U0403", 157.0, 153.0, 0.0, "preclear_U0403"),
    # Cluster A: SSD L out + TPS65400 L's toward SW
    ("L0304", 176.0, 168.0, 0.0, "A_ssd_L0304"),  # near U0304, not TPS
    ("L0204", 157.0, 160.0, 0.0, "B_tps_SW4"),
    ("L0203", 157.0, 165.0, 0.0, "B_tps_SW3"),
    ("L0201", 148.0, 171.0, 0.0, "B_tps_SW1"),
    ("L0202", 164.0, 170.0, 90.0, "B_tps_SW2"),
    # Cluster B: L0302 to U0302; U0310 stays (no empty west slot without RF/U0308)
    ("L0302", 177.0, 149.0, 90.0, "C_bay_L0302"),
    # Cluster D: back U0214 west of U0115
    ("U0214", 128.0, 170.0, 90.0, "D_back_U0214"),
]

# Optional F25 Cin/Cout pulls (skipped if they create hard HH)
F25_PULL = [
    ("C0569", 158.5, 168.0, None),  # 1.8V_DIG bulk near L0203
    ("C0401", 153.5, 167.5, None),  # SYS Cin skirt
]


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

    def hh_list(ps):
        return [
            (a, c)
            for _b, a, c in ps
            if not is_soft(a)
            and not is_soft(c)
            and not (a.startswith("MH") or c.startswith("MH"))
        ]

    def hard_now(ref):
        f = by[ref]
        rbb = box(f)
        hard = []
        for r2, g in by.items():
            if r2 == ref or g.IsFlipped() != f.IsFlipped():
                continue
            if hit(rbb, box(g)) and not is_soft(r2):
                hard.append(r2)
        return hard

    moves = []
    skipped = []
    cluster_notes = []

    def commit_move(ref, f, before_pose, back, phase, note=""):
        rbb = box(f)
        clear_ref(ref)
        put_ref(ref, back, rbb)
        after_pose = pose_dict(f)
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

    def shove_softs_at(ref, rbb, phase="P3_soft_shove"):
        f = by[ref]
        back = f.IsFlipped()
        softs = []
        for r2, g in by.items():
            if r2 == ref or g.IsFlipped() != back:
                continue
            if hit(rbb, box(g)) and is_soft(r2) and not PROTECTED.match(r2) and r2 not in DISPLAY_KEEP:
                softs.append(r2)
        for s in softs[:8]:
            g = by[s]
            ox, oy = nm(g.GetPosition().x), nm(g.GetPosition().y)
            oa, ob = float(g.GetOrientationDegrees()), g.IsFlipped()
            before = pose_dict(g)
            mx = (rbb[0] + rbb[2]) * 0.5
            my = (rbb[1] + rbb[3]) * 0.5
            dx, dy = ox - mx, oy - my
            nrm = math.hypot(dx, dy) or 1.0
            placed = False
            for d in (1.5, 2.5, 3.5, 5.0, 7.0):
                x, y = ox + dx / nrm * d, oy + dy / nrm * d
                if oy >= RF_Y and y < RF_Y:
                    continue
                set_pose(g, float(x), float(y), ob, oa)
                sbb = box(g)
                if sbb[0] < limits[0] or sbb[2] > limits[2] or sbb[1] < limits[1] or sbb[3] > limits[3]:
                    set_pose(g, ox, oy, ob, oa)
                    continue
                collide = False
                for r3, g3 in by.items():
                    if r3 == s or g3.IsFlipped() != ob:
                        continue
                    if hit(sbb, box(g3)):
                        collide = True
                        break
                if collide:
                    set_pose(g, ox, oy, ob, oa)
                    continue
                if commit_move(s, g, before, ob, phase, note=f"clear for {ref}"):
                    placed = True
                    break
                set_pose(g, ox, oy, ob, oa)
            if not placed:
                set_pose(g, ox, oy, ob, oa)

    def apply_pose(ref, tx, ty, trot, phase, allow_temp_hard=True):
        if ref not in by:
            skipped.append({"ref": ref, "reason": "missing"})
            return False
        if PROTECTED.match(ref):
            skipped.append({"ref": ref, "reason": "protected"})
            return False
        f = by[ref]
        ox, oy = nm(f.GetPosition().x), nm(f.GetPosition().y)
        oa, ob = float(f.GetOrientationDegrees()), f.IsFlipped()
        before = pose_dict(f)
        ang = float(oa if trot is None else trot)
        if oy >= RF_Y and ty < RF_Y:
            skipped.append({"ref": ref, "reason": "rf_cross", "target": [tx, ty]})
            return False
        set_pose(f, float(tx), float(ty), ob, ang)
        rbb = box(f)
        if rbb[0] < limits[0] or rbb[2] > limits[2] or rbb[1] < limits[1] or rbb[3] > limits[3]:
            set_pose(f, ox, oy, ob, oa)
            skipped.append({"ref": ref, "reason": "oob", "target": [tx, ty]})
            return False
        shove_softs_at(ref, rbb)
        # refresh after shove
        set_pose(f, float(tx), float(ty), ob, ang)
        rbb = box(f)
        hard = hard_now(ref)
        fatal = [h for h in hard if PROTECTED.match(h)]
        if fatal:
            set_pose(f, ox, oy, ob, oa)
            skipped.append({"ref": ref, "reason": "hit_protected", "hard": fatal})
            print(f"  SKIP {ref}: hits protected {fatal}", flush=True)
            return False
        # Accept even with temporary hard (later plan members may clear); note it
        note = f"plan→({tx:.2f},{ty:.2f})"
        if hard:
            note += f" temp_hard={hard}"
            if not allow_temp_hard:
                set_pose(f, ox, oy, ob, oa)
                skipped.append({"ref": ref, "reason": "hard", "hard": hard})
                return False
        ok = commit_move(ref, f, before, ob, phase, note=note)
        cluster_notes.append({"ref": ref, "phase": phase, "ok": ok, "hard_at_place": hard})
        return ok

    before = pairs()
    before_st = stats(before)
    before_hh = hh_list(before)
    print("BEFORE", before_st, flush=True)
    print("BEFORE HH", before_hh, flush=True)

    watch = [
        "U0203", "L0201", "L0202", "L0203", "L0204", "L0304",
        "U0310", "L0302", "U0204", "U0214", "U0115", "U0304", "U0302",
        "U0403", "Y0403", "U0303", "U0307", "U0309",
    ]
    before_poses = {r: pose_dict(by[r]) for r in watch if r in by}

    print("Phase PLAN: ordered cluster + preclear", flush=True)
    for ref, tx, ty, trot, phase in ORDERED_PLAN:
        apply_pose(ref, tx, ty, trot, phase, allow_temp_hard=True)

    print("Phase F25: optional Cin/Cout pull", flush=True)
    for ref, tx, ty, trot in F25_PULL:
        if ref not in by:
            continue
        apply_pose(ref, tx, ty, trot, "E_f25_cin_cout", allow_temp_hard=False)

    # Final actionable HH micro-sep if any slipped
    print("Phase F: residual actionable HH", flush=True)
    for rnd in range(6):
        act = [
            (a, c)
            for a, c in hh_list(pairs())
            if frozenset((a, c)) not in EXEMPT_PAIRS
        ]
        n = 0
        for a, c in act:
            for mover, other in ((a, c), (c, a)):
                if PROTECTED.match(mover):
                    continue
                f, g = by[mover], by[other]
                if f.IsFlipped() != g.IsFlipped():
                    continue
                ox, oy = nm(f.GetPosition().x), nm(f.GetPosition().y)
                oa, ob = float(f.GetOrientationDegrees()), f.IsFlipped()
                before_pose = pose_dict(f)
                ba, bc = box(f), box(g)
                if not hit(ba, bc):
                    continue
                mx = (ba[0] + ba[2]) * 0.5
                my = (ba[1] + ba[3]) * 0.5
                cx = (bc[0] + bc[2]) * 0.5
                cy = (bc[1] + bc[3]) * 0.5
                dx, dy = mx - cx, my - cy
                nrm = math.hypot(dx, dy) or 1.0
                done = False
                for d in (0.5, 1.0, 1.5, 2.0, 3.0, 4.0):
                    x, y = ox + dx / nrm * d, oy + dy / nrm * d
                    set_pose(f, float(x), float(y), ob, oa)
                    if hard_now(mover):
                        set_pose(f, ox, oy, ob, oa)
                        continue
                    if hit(box(f), box(g)):
                        set_pose(f, ox, oy, ob, oa)
                        continue
                    if commit_move(mover, f, before_pose, ob, "F_hh", note=f"vs {other}"):
                        n += 1
                        done = True
                        break
                    set_pose(f, ox, oy, ob, oa)
                if done:
                    break
        print(f"  F round {rnd+1}: actionable={len(act)} moved={n} {stats(pairs())}", flush=True)
        if n == 0:
            break

    after = pairs()
    after_st = stats(after)
    after_hh = hh_list(after)
    print("AFTER", after_st, flush=True)
    print("AFTER HH", after_hh, flush=True)

    after_poses = {r: pose_dict(by[r]) for r in watch if r in by}
    u = by[U0203]
    ux, uy = nm(u.GetPosition().x), nm(u.GetPosition().y)
    l_dist = {}
    for r in ("L0201", "L0202", "L0203", "L0204", "L0304", "L0302"):
        if r in by:
            p = by[r].GetPosition()
            l_dist[r] = round(math.hypot(nm(p.x) - ux, nm(p.y) - uy), 2)

    actionable_after = [
        [a, c] for a, c in after_hh if frozenset((a, c)) not in EXEMPT_PAIRS
    ]

    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    result = {
        "time": datetime.now().isoformat(timespec="seconds"),
        "write": write,
        "before": before_st,
        "after": after_st,
        "before_hh": [[a, c] for a, c in before_hh],
        "after_hh": [[a, c] for a, c in after_hh],
        "actionable_after": actionable_after,
        "before_poses": before_poses,
        "after_poses": after_poses,
        "l_dist_u0203": l_dist,
        "moves": moves,
        "skipped": skipped,
        "cluster_notes": cluster_notes,
        "moved_refs": sorted({m["ref"] for m in moves}),
        "u0310_note": "U0310 left in place — no empty west slot without RF/U0308 clash; U0204 south + L0302 to U0302 cleared original bay HH",
    }

    if write:
        BAK_DIR.mkdir(parents=True, exist_ok=True)
        REPO_BAK.mkdir(parents=True, exist_ok=True)
        bak = BAK_DIR / f"pascal-sdr-min.before-cy-pass3-write-{ts}.kicad_pcb"
        shutil.copy2(BOARD, bak)
        shutil.copy2(BOARD, REPO_BAK / f"pascal-sdr-min.kicad_pcb.bak-cy-pass3-{ts}")
        pcbnew.SaveBoard(str(BOARD), b)
        result["backup"] = str(bak)
        print(f"saved: {BOARD}", flush=True)
        print(f"backup: {bak}", flush=True)

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"json: {OUT_JSON}", flush=True)

    def hh_rows(hh):
        lines = []
        for a, c in hh:
            if frozenset((a, c)) in EXEMPT_PAIRS:
                klass = "LOCKED/EXEMPT"
            else:
                klass = "actionable"
            lines.append(f"| `{a}` vs `{c}` | {klass} |")
        return "\n".join(lines) if lines else "| _(none)_ | |"

    moved = result["moved_refs"]
    md = f"""# CY — HMI 重布局 Pass3 — 2026-10-26

> **Authority:** Fei t40u `1.12 CY` + parent CY Pass3 brief (authorized non-HMI re-layout)
> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`
> **JSON:** `{OUT_JSON.as_posix()}`
> **Status:** {"EXECUTED PASS3 (write=True)" if write else "DRY-RUN"} — copper gates unchanged

## Hard locks (untouched)

| Ref / class | Reason |
|---|---|
| **J1201, J1202, SW120\\*** | HMI fixed |
| **J0102 / U0102 / U0101** | Power-entry structural |
| **U0501 / U0901 / U0701** | Prefer not move |
| Copper gates | RF/JESD/LPDDR/SYNCIN/GTH final, entry/power-island, fab → **NO-GO** |

## Courtyard counts

| | before | after | Δ |
|---|---:|---:|---:|
| total | {before_st['total']} | {after_st['total']} | {after_st['total']-before_st['total']} |
| hard_hard | {before_st['hard_hard']} | {after_st['hard_hard']} | {after_st['hard_hard']-before_st['hard_hard']} |
| hard_soft | {before_st['hard_soft']} | {after_st['hard_soft']} | {after_st['hard_soft']-before_st['hard_soft']} |
| soft_soft | {before_st['soft_soft']} | {after_st['soft_soft']} | {after_st['soft_soft']-before_st['soft_soft']} |
| mh | {before_st['mh']} | {after_st['mh']} | {after_st['mh']-before_st['mh']} |

- **Time:** {result['time']} Asia/Shanghai
- **Write:** {write}
- **Backup:** `{result.get('backup','(dry-run)')}`
- **Moved ({len(moved)}):** `{', '.join(moved) if moved else '(none)'}`
- **Actionable HH after:** **{len(actionable_after)}** (exempt locked pairs only if 0)

## Cluster results

### A — SSD inductor out of TPS bay
`L0304` nets `U0304_SW` / `3V3_SSD` — **not** TPS65400. Moved toward `U0304`.

### B — TPS65400 L0201–04 (§11.1/11.2)
U0203 **fixed**. West SW1/SW2 blocked by `U0402` (AD9545) → L0201/L0202 south/SE wrap. L0203/L0204 east of SW3/SW4.
Helpers nudged: `U0403`, `U0303`, `U0307`, `Y0403` (placement only).

| Ref | before (x,y) | after (x,y) | d(U0203) mm | role |
|---|---|---|---:|---|
"""
    for r, role in (
        ("L0201", "SW1→5V_DIG"),
        ("L0202", "SW2→1.1V"),
        ("L0203", "SW3→1.8V_DIG"),
        ("L0204", "SW4→3.3V_DIG"),
        ("L0304", "SSD→U0304 (not TPS)"),
    ):
        bp = before_poses.get(r, {})
        ap = after_poses.get(r, {})
        md += (
            f"| `{r}` | ({bp.get('x')},{bp.get('y')}) | ({ap.get('x')},{ap.get('y')}) | "
            f"{l_dist.get(r, '—')} | {role} |\n"
        )

    md += f"""
### C — U0310 / L0302 / U0204
- `L0302` → near `U0302` (3V6_PRE)
- `U0204` (MPM3860/VCCINT) → south; **placement only**, VCCINT zone **not** re-poured / freeze **not** lifted
- `U0310` **left in place** (no empty west slot without RF/`U0308` clash); bay HH cleared by U0204+L0302 moves

| Ref | before | after |
|---|---|---|
"""
    for r in ("U0310", "L0302", "U0204"):
        bp = before_poses.get(r, {})
        ap = after_poses.get(r, {})
        md += f"| `{r}` | ({bp.get('x')},{bp.get('y')}) {'B' if bp.get('back') else 'F'} | ({ap.get('x')},{ap.get('y')}) {'B' if ap.get('back') else 'F'} |\n"

    md += f"""
### D — U0214 vs U0115 (back)
`U0115` kept; `U0214` moved west.

| Ref | before | after |
|---|---|---|
"""
    for r in ("U0214", "U0115"):
        bp = before_poses.get(r, {})
        ap = after_poses.get(r, {})
        md += f"| `{r}` | ({bp.get('x')},{bp.get('y')}) {'B' if bp.get('back') else 'F'} | ({ap.get('x')},{ap.get('y')}) {'B' if ap.get('back') else 'F'} |\n"

    md += f"""
## HH before → after

### Before ({before_st['hard_hard']})
{hh_rows(before_hh)}

### After ({after_st['hard_hard']})
{hh_rows(after_hh)}

### Actionable residual
"""
    if actionable_after:
        for a, c in actionable_after:
            md += f"- `{a}` vs `{c}`\n"
    else:
        md += "- **none** (only LOCKED/EXEMPT pairs remain)\n"

    md += f"""
## Skipped

"""
    if skipped:
        for s in skipped:
            md += f"- `{s.get('ref')}`: {s.get('reason')} {s.get('hard', s.get('target', ''))}\n"
    else:
        md += "- _(none)_\n"

    md += f"""
## F25-PWR note
Placement-only inductor/Cin alignment toward datasheet **11.1 Layout Guidelines** / **11.2 Layout Example**.
West of U0203 occupied by `U0402` clock — SW1/SW2 inductors wrap south (documented compromise).
**No** copper pour, **no** power-island freeze lift, **no** entry-current GO.

## Gates unchanged
RF / JESD / LPDDR / SYNCIN / GTH final · entry大电流 · power-island final · placement freeze / 发板 → still **NO-GO**.

## Reload
Placement-only. **Reload Pcbnew from disk** and re-run DRC. Ratsnest expected after inductor/IC moves.
"""
    DOC.write_text(md, encoding="utf-8")
    print(f"doc: {DOC}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
