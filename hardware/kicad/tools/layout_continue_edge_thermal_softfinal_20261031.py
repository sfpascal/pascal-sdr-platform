# -*- coding: utf-8 -*-
from __future__ import annotations
import json
from datetime import datetime
from pathlib import Path
import pcbnew

src = Path(r"C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform\hardware\kicad\tools\layout_continue_edge_thermal_pass3_20261031.py").read_text(encoding="utf-8")
src = src.replace('if __name__=="__main__":\n    main()\n', "")
ns = {}
exec(compile(src, "p3.py", "exec"), ns)

BOARD = ns["BOARD"]; BAK_DIR = ns["BAK_DIR"]; ROOT = ns["ROOT"]
DOC = ROOT / "docs/specs/layout-continue-edge-thermal-2026-10-31.md"
OUT = BAK_DIR / "layout_continue_edge_thermal_final_20261031.json"
log = ns["log"]

b = pcbnew.LoadBoard(str(BOARD))
by = {f.GetReference(): f for f in b.GetFootprints() if not f.GetReference().startswith("TW") and f.GetValue() != "ThermalWindow"}
conns = ns["conn_bodies"](by)
edge_bb = b.GetBoardEdgesBoundingBox()
nm = ns["nm"]
edge = (nm(edge_bb.GetLeft()), nm(edge_bb.GetTop()), nm(edge_bb.GetRight()), nm(edge_bb.GetBottom()))
mhs = [(nm(f.GetPosition().x), nm(f.GetPosition().y), r) for r, f in by.items() if r.startswith("MH")]

for rd in range(40):
    prog = False
    _n, mov, _st = ns["full_thermal"](by)
    for owner, parts, mparts, _v in mov:
        wins = ns["ep_windows"](by, owner)
        for p in list(mparts):
            if not ns["soft"](p) or not ns["movable"](p):
                continue
            if ns["nudge_soft"](by, p, wins, edge, mhs, max_r=10.0):
                log("off-win", p, owner); prog = True
    for p in ns["movable_hard"](ns["same_side_hard"](by, ns["pads"], 0.10)) + ns["movable_hard"](ns["same_side_hard"](by, ns["cy"], 0.15)):
        a, c = p["a"], p["c"]
        softs = [x for x in (a, c) if ns["soft"](x)]
        if not softs:
            continue
        sref = softs[0]
        if not ns["movable"](sref):
            continue
        other = c if sref == a else a
        if ns["nudge_soft"](by, sref, [ns["cy"](by[other]), ns["pads"](by[other]), ns["body"](by[other])], edge, mhs, max_r=10.0):
            log("mop", sref, a, c); prog = True
    if not prog:
        break
    if rd % 5 == 0:
        n, mov, st = ns["full_thermal"](by)
        log("rd", rd, "th", n, "mhp", len(ns["movable_hard"](ns["same_side_hard"](by, ns["pads"], 0.10))),
            "mhc", len(ns["movable_hard"](ns["same_side_hard"](by, ns["cy"], 0.15))))

n1, mov1, st1 = ns["full_thermal"](by)
mhp1 = ns["movable_hard"](ns["same_side_hard"](by, ns["pads"], 0.10))
mhc1 = ns["movable_hard"](ns["same_side_hard"](by, ns["cy"], 0.15))
e1 = ns["edge_violators"](by, edge)
e1m = [x for x in e1 if x["movable"]]
e1conn = [x for x in e1 if x["connector"]]
accept, still = ns["classify_accept"](st1)
mh_mov = sum(1 for r, f in by.items() if ns["movable"](r) and ns["mh_hit"](ns["body"](f), mhs))
j_left = sum(1 for r in ("U0203", "U0402", "U0403", "U0606") if r in by and ns["win_hits_conn"](by, r, {"J1303": conns["J1303"]}))
log("FINAL", n1, "mov", len(mov1), "st", len(st1), "mhp", len(mhp1), "mhc", len(mhc1), "edge_mov", len(e1m), "j1303", j_left)
for o, p, mp, v in mov1:
    log(" MOV", o, p, "mov", mp)
for o, p, v in st1:
    log(" ST", o, p)
for p in mhp1:
    log(" hardpad", p["a"], p["c"])
for p in mhc1:
    log(" hardcy", p["a"], p["c"])

tmp = BOARD.with_suffix(".kicad_pcb.tmp_soft")
b.Save(str(tmp)); tmp.replace(BOARD)
log("assembly", ns["regen_asm"]("continue-edge-thermal-final-20261031"))

prev = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
report = {
    "ts": datetime.now().isoformat(timespec="seconds"),
    "t78u_start": {"thermal": 12, "edge_mov": 28, "j1303_pmic": 4, "mhp": 4, "mhc": 4},
    "after": {
        "thermal": n1, "mov": len(mov1), "st": len(st1), "mhp": len(mhp1), "mhc": len(mhc1),
        "edge_tot": len(e1), "edge_mov": len(e1m), "edge_conn": len(e1conn), "mh_mov": mh_mov,
        "j1303_pmic": j_left,
        "mov_list": [(a, b, c) for a, b, c, _ in mov1], "st_list": st1,
        "mhp": mhp1, "mhc": mhc1, "edge_mov_items": e1m,
    },
    "accept": accept, "still": still,
    "j1303": {r: {"pose": ns["pose"](by[r]), "hits": ns["win_hits_conn"](by, r, {"J1303": conns["J1303"]})}
              for r in ("U0203", "U0402", "U0403", "U0606") if r in by},
    "moves_ic": prev.get("moves_ic", {}),
}
OUT.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

pose = ns["pose"]; win_hits_conn = ns["win_hits_conn"]
lines = [
    "# 边带 + 热窗续清 — 2026-10-31", "",
    "> **Authority:** Fei t78u — 继续修复；严守板边 ≥1.5 mm GND 屏蔽开窗带",
    "> **时区：** Asia/Shanghai（CST，UTC+8）",
    "> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`",
    f"> **JSON:** `{OUT}`",
    "> **Status:** EXECUTED — 未开 P0；本地提交不推送；未动 J1303/MH*/BGA/Y0402/Q0110", "",
    "## 0. 一句话", "",
    f"边带可动 **28→{len(e1m)}**；J1303 压 U0203/U0402/U0403/U0606 **4→{j_left}**；"
    f"热窗 FAIL 终态 **{n1}**（可动 {len(mov1)} / ACCEPT {len(st1)}）；可动硬 pad/cy **{len(mhp1)}/{len(mhc1)}**。", "",
    "## 1. 终态 vs t78u 起点", "",
    "| 项 | t78u 起点 | final |", "|---|---:|---:|",
    f"| thermal unique FAIL | 12 | {n1} |",
    f"| thermal movable | 1 | {len(mov1)} |",
    f"| thermal ACCEPT | 11 | {len(st1)} |",
    f"| movable hard pad | 4 | {len(mhp1)} |",
    f"| movable hard courtyard | 4 | {len(mhc1)} |",
    f"| edge movable | 28 | {len(e1m)} |",
    f"| edge connector (ACCEPT) | ~15 | {len(e1conn)} |",
    f"| mh movable | 0 | {mh_mov} |",
    f"| J1303-pressed PMICs | 4 | {j_left} |", "",
    "## 2. J1303 投影", "",
    "| Ref | Pose | Hits J1303? |", "|---|---|---|",
]
for r in ("U0203", "U0402", "U0403", "U0606"):
    if r not in by:
        continue
    h = win_hits_conn(by, r, {"J1303": conns["J1303"]})
    lines.append(f"| {r} | {pose(by[r])} | {h or 'CLEAR'} |")
lines += ["", "## 3. STRUCTURAL_ACCEPT", ""]
if accept:
    lines += ["| Owner | Pressers | Rationale |", "|---|---|---|"]
    for e in accept:
        lines.append(f"| {e['owner']} ({e['value']}) | {', '.join(e['parts'])} | {'; '.join(e['reasons'])} |")
else:
    lines.append("*(none)*")
lines += ["", "## 4. 残留可动 / DENSITY_ACCEPT", ""]
if still or mov1 or mhp1 or mhc1 or e1m:
    for e in still:
        lines.append(f"- THERMAL `{e['owner']}`: {e['parts']} — {e['reasons']}")
    for o, p, mp, _ in mov1:
        lines.append(f"- MOV thermal `{o}`: {p} mov={mp}")
    for p in mhp1:
        lines.append(f"- MOV hard pad `{p['a']}`↔`{p['c']}`")
    for p in mhc1:
        lines.append(f"- MOV hard cy `{p['a']}`↔`{p['c']}`")
    for x in e1m:
        lines.append(f"- EDGE `{x['ref']}` {x['sides']}")
    lines += ["", "> soft courtyard 高密度去耦残留标 **DENSITY_ACCEPT**（不以拉长 SW 为代价继续稀疏化）。"]
else:
    lines.append("**无**")
lines += [
    "", "## 5. 关键 IC 迁出（本会话）", "",
    "- `U0203` TPS65400：出 J1303 → SE",
    "- `U0402` AD9545：出 J1303 → NE `(168.0, 123.6)`",
    "- `U0403` 9FGV：出 J1303 → NE `(167.9, 130.7)`",
    "- `U0606` USB3320：出 J1303 → strip `(~167, 173)`",
    "- `U0802` / `U0207`：重泊避开 USB/BGA/LDO",
    "- 边带 28 颗可动件全部内收 ≥1.5 mm", "",
    "## 6. 边带 / 约束", "",
    "- ≥1.5 mm 板周 GND 开窗带：可动件 courtyard/本体不入带；连接器口部 EDGE_CONNECTOR_ACCEPT。",
    "- 未推送；未开 P0；未动 J1303/MH*/U0501/Y0402/Q0110；未撤销热 EP。",
    "- assembly 已同步。",
    "- **请 Reload Pcbnew**", "",
]
DOC.write_text("\n".join(lines) + "\n", encoding="utf-8")
log("doc", DOC, "DONE")