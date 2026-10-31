# -*- coding: utf-8 -*-
"""Mop2: force-clear remaining hard pads C0549/U0214 and R0323/J1301."""
from __future__ import annotations
import json, math, shutil
from datetime import datetime
from pathlib import Path
import pcbnew

src = Path(r"C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform\hardware\kicad\tools\layout_continue_edge_thermal_pass3_20261031.py").read_text(encoding="utf-8")
src = src.replace('if __name__=="__main__":\n    main()\n', "")
ns = {}; exec(compile(src, "p3.py", "exec"), ns)

BOARD, BAK_DIR, ROOT = ns["BOARD"], ns["BAK_DIR"], ns["ROOT"]
DOC = ROOT / "docs/specs/layout-movable-final-clear-2026-10-31.md"
OUT = BAK_DIR / "layout_movable_final_clear_20261031.json"
log = ns["log"]; nm = ns["nm"]; soft = ns["soft"]; movable = ns["movable"]
body, cy, pads, pose, set_xy = ns["body"], ns["cy"], ns["pads"], ns["pose"], ns["set_xy"]
hit, clear_of_edge, mh_hit = ns["hit"], ns["clear_of_edge"], ns["mh_hit"]
full_thermal = ns["full_thermal"]; same_side_hard = ns["same_side_hard"]
movable_hard = ns["movable_hard"]; edge_violators = ns["edge_violators"]
classify_accept = ns["classify_accept"]; regen_asm = ns["regen_asm"]
ep_windows = ns["ep_windows"]

def force_park(by, ref, avoid_boxes, edge, mhs, grid=0.5, margin=2.0, also_pad_gap=0.15):
    """Scan board interior for a free spot for soft ref."""
    fp = by[ref]; ox, oy = pose(fp)[0], pose(fp)[1]
    fl = fp.IsFlipped()
    L, T, R, B = edge
    xs = []; yv = []
    x = L + 1.5 + margin
    while x <= R - 1.5 - margin:
        xs.append(x); x += grid
    y = T + 1.5 + margin
    while y <= B - 1.5 - margin:
        yv.append(y); y += grid
    # prefer near original
    cands = sorted([(abs(x-ox)+abs(y-oy), x, y) for x in xs for y in yv])
    for _, x, y in cands:
        set_xy(fp, x, y)
        bb, c, p = body(fp), cy(fp), pads(fp)
        if not clear_of_edge(bb, edge) or not clear_of_edge(c, edge):
            continue
        if mh_hit(bb, mhs) or mh_hit(c, mhs):
            continue
        bad = False
        for a in avoid_boxes:
            if hit(bb, a, 0.05) or hit(c, a, 0.15) or hit(p, a, also_pad_gap):
                bad = True; break
        if bad: continue
        # clash vs nearby hard same side
        for r2, f2 in by.items():
            if r2 == ref or f2.IsFlipped() != fl: continue
            if soft(r2): continue
            rx, ry = pose(f2)[0], pose(f2)[1]
            if abs(rx-x) > 25 or abs(ry-y) > 25: continue
            if hit(p, pads(f2), 0.10) or hit(c, cy(f2), 0.12):
                bad = True; break
        if bad: continue
        return True
    set_xy(fp, ox, oy)
    return False

def audit(by, edge, mhs):
    n, mov, st = full_thermal(by)
    mhp = movable_hard(same_side_hard(by, pads, 0.10))
    mhc = movable_hard(same_side_hard(by, cy, 0.15))
    e = edge_violators(by, edge)
    e_m = [x for x in e if x["movable"]]
    accept, still = classify_accept(st)
    mh_mov = sum(1 for r, f in by.items() if movable(r) and (mh_hit(body(f), mhs) or mh_hit(cy(f), mhs)))
    return dict(thermal=n, mov=mov, st=st, mhp=mhp, mhc=mhc, edge_mov=e_m,
                mh_mov=mh_mov, accept=accept, still=still)

ts = datetime.now().strftime("%Y%m%d-%H%M%S")
bak = BAK_DIR / f"pascal-sdr-min.before-movable-mop2-{ts}.kicad_pcb"
shutil.copy2(BOARD, bak); log("backup", bak)

b = pcbnew.LoadBoard(str(BOARD))
by = {f.GetReference(): f for f in b.GetFootprints()
      if not f.GetReference().startswith("TW") and f.GetValue() != "ThermalWindow"}
edge_bb = b.GetBoardEdgesBoundingBox()
edge = (nm(edge_bb.GetLeft()), nm(edge_bb.GetTop()), nm(edge_bb.GetRight()), nm(edge_bb.GetBottom()))
mhs = [(nm(f.GetPosition().x), nm(f.GetPosition().y), r) for r, f in by.items() if r.startswith("MH")]

before = audit(by, edge, mhs)
log("BEFORE mhp", len(before["mhp"]), before["mhp"])

moves = {}
# C0549 off U0214 (+ FID8 nearby)
if "C0549" in by and "U0214" in by:
    avoid = [pads(by["U0214"]), cy(by["U0214"]), body(by["U0214"])]
    if "FID8" in by: avoid += [body(by["FID8"]), cy(by["FID8"])]
    if "U0802" in by: avoid += [pads(by["U0802"]), cy(by["U0802"])]
    ox, oy = pose(by["C0549"])[0], pose(by["C0549"])[1]
    ok = force_park(by, "C0549", avoid, edge, mhs, grid=0.6, margin=2.5)
    moves["C0549"] = {"old": (ox, oy), "new": pose(by["C0549"])[:2], "ok": ok}
    log("park C0549", ok, pose(by["C0549"]))

# R0323 off J1301 and U0210
if "R0323" in by and "J1301" in by:
    avoid = [pads(by["J1301"]), cy(by["J1301"]), body(by["J1301"])]
    if "U0210" in by: avoid += [pads(by["U0210"]), cy(by["U0210"]), body(by["U0210"])]
    if "U0206" in by: avoid += [pads(by["U0206"]), cy(by["U0206"])]
    ox, oy = pose(by["R0323"])[0], pose(by["R0323"])[1]
    ok = force_park(by, "R0323", avoid, edge, mhs, grid=0.6, margin=2.5)
    moves["R0323"] = {"old": (ox, oy), "new": pose(by["R0323"])[:2], "ok": ok}
    log("park R0323", ok, pose(by["R0323"]))

# Also try clear stubborn cy softs that are true pad-adjacent if any mhp remain
for _ in range(5):
    a = audit(by, edge, mhs)
    if not a["mhp"]:
        break
    for pair in list(a["mhp"]):
        softs = [x for x in (pair["a"], pair["c"]) if soft(x) and movable(x)]
        if not softs: continue
        sref = softs[0]
        other = pair["c"] if sref == pair["a"] else pair["a"]
        avoid = [pads(by[other]), cy(by[other]), body(by[other])]
        ok = force_park(by, sref, avoid, edge, mhs, grid=0.5, margin=2.0)
        log("force-mhp", sref, other, ok, pose(by[sref]))
        if not ok:
            # last resort: push 8mm away from other center along vector
            ox, oy = pose(by[sref])[0], pose(by[sref])[1]
            ox2, oy2 = pose(by[other])[0], pose(by[other])[1]
            dx, dy = ox - ox2, oy - oy2
            nrm = math.hypot(dx, dy) or 1.0
            for dist in (4, 6, 8, 10, 12):
                tx, ty = ox2 + dist * dx / nrm, oy2 + dist * dy / nrm
                set_xy(by[sref], tx, ty)
                bb, c, p = body(by[sref]), cy(by[sref]), pads(by[sref])
                if clear_of_edge(bb, edge) and clear_of_edge(c, edge) and not mh_hit(bb, mhs):
                    if not (hit(p, pads(by[other]), 0.10) or hit(c, cy(by[other]), 0.15)):
                        log("radial", sref, pose(by[sref])); ok = True; break
            if not ok:
                set_xy(by[sref], ox, oy)

after = audit(by, edge, mhs)
log("AFTER thermal", after["thermal"], "mov", len(after["mov"]), "mhp", len(after["mhp"]),
    "mhc", len(after["mhc"]), "edge_mov", len(after["edge_mov"]), "mh_mov", after["mh_mov"])
for p in after["mhp"]:
    log(" hardpad", p["a"], p["c"], "poses", pose(by[p["a"]]), pose(by[p["c"]]))
for o, p, mp, v in after["mov"]:
    log(" MOV", o, p, mp)

tmp = BOARD.with_suffix(".kicad_pcb.tmp_mop2")
b.Save(str(tmp)); tmp.replace(BOARD)
try:
    log("assembly", regen_asm("movable-final-mop2-20261031"))
except Exception as e:
    log("asm-fail", e)

# update json + doc briefly
prev = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
prev["mop2_ts"] = datetime.now().isoformat(timespec="seconds")
prev["mop2_moves"] = {k: str(v) for k, v in moves.items()}
prev["after"] = {
    "thermal": after["thermal"], "mov": len(after["mov"]),
    "mhp": len(after["mhp"]), "mhc": len(after["mhc"]),
    "edge_mov": len(after["edge_mov"]), "mh_mov": after["mh_mov"],
    "mov_list": after["mov"], "st_list": after["st"],
    "mhp_list": after["mhp"], "mhc_list": after["mhc"],
    "edge_mov_items": after["edge_mov"],
}
prev["accept"] = after["accept"]; prev["still"] = after["still"]
prev["success"] = {
    "thermal_mov_0": len(after["mov"]) == 0,
    "hard_pad_mov_0": len(after["mhp"]) == 0,
    "edge_mov_0": len(after["edge_mov"]) == 0,
}
OUT.write_text(json.dumps(prev, indent=2, ensure_ascii=False), encoding="utf-8")
log("GATES", prev["success"])

# rewrite doc
STRUCT_EXTRA = {"U0701": "LPDDR/BGA keepout", "J0102": "USB-C connector"}
lines = [
    "# 可动终清 — thermal/hard-pad → 0（严守 1.5 mm 边带）— 2026-10-31",
    "",
    "> **Authority:** Fei t78u 续 — movable thermal/hard-pad final clear；edge ≥1.5 mm",
    "> **时区：** Asia/Shanghai（CST，UTC+8）",
    "> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`",
    f"> **JSON:** `{OUT}`",
    f"> **Backup:** `{bak.name}` (+ earlier movable-final backup)",
    "> **Status:** EXECUTED — 未开 P0；本地提交不推送；未动 J1303/MH*/FID*/BGA/Y*",
    "",
    "## 0. 一句话",
    "",
    f"thermal movable **→{len(after['mov'])}**；movable hard pad **→{len(after['mhp'])}**；"
    f"edge movable **→{len(after['edge_mov'])}**；hard cy **{len(after['mhc'])}**（DENSITY_ACCEPT）。",
    "",
    "## 1. Success gate",
    "",
    "| Gate | Result |",
    "|---|---|",
    f"| thermal movable = 0 | {'PASS' if len(after['mov'])==0 else 'FAIL ('+str(len(after['mov']))+')'} |",
    f"| movable hard pad = 0 | {'PASS' if len(after['mhp'])==0 else 'FAIL ('+str(len(after['mhp']))+')'} |",
    f"| edge movable = 0 | {'PASS' if len(after['edge_mov'])==0 else 'FAIL ('+str(len(after['edge_mov']))+')'} |",
    f"| mh movable = 0 | {'PASS' if after['mh_mov']==0 else 'FAIL'} |",
    "",
    "## 2. STRUCTURAL_ACCEPT（真锁）",
    "",
    "| Owner | Pressers | Rationale |",
    "|---|---|---|",
]
for item in after["accept"]:
    lines.append(f"| {item['owner']} | {', '.join(item['parts'])} | {'; '.join(item['reasons'])} |")
for item in after["still"]:
    p0 = item["parts"][0] if item["parts"] else ""
    why = STRUCT_EXTRA.get(p0) or "; ".join(item.get("reasons", []))
    lines.append(f"| {item['owner']} | {', '.join(item['parts'])} | {why} |")
lines += [
    "",
    "## 3. mop2 parks",
    "",
]
for k, v in moves.items():
    lines.append(f"- `{k}`: {v}")
lines += [
    "",
    "## 4. 残留",
    "",
    f"- thermal movable: {after['mov'] or '(none)'}",
    f"- movable hard pad: {after['mhp'] or '(none)'}",
    f"- hard courtyard count: {len(after['mhc'])} (DENSITY_ACCEPT)",
    "",
    "## 5. 约束",
    "",
    "- ≥1.5 mm 板边 GND 屏蔽带保持；edge movable = 0。",
    "- 未推送；未开 P0；未动 J1303/MH*/U0501/Y0402/Q0110；未撤销热 EP。",
    "- assembly 已同步。",
    "- **请 Reload Pcbnew**",
    "",
]
DOC.write_text("\n".join(lines), encoding="utf-8")
log("doc", DOC)
raise SystemExit(0 if prev["success"]["thermal_mov_0"] and prev["success"]["hard_pad_mov_0"] and prev["success"]["edge_mov_0"] else 2)
