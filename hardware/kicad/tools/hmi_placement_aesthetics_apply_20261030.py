# -*- coding: utf-8 -*-
"""Apply HMI aesthetics review paper fixes 2026-10-30. Fei t60u authorize."""
from __future__ import annotations

import json
import math
import shutil
import sys
from datetime import datetime
from pathlib import Path

import pcbnew

ROOT = Path(r"C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform")
BOARD = ROOT / "hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb"
BAK_DIR = Path(r"D:/pascal-build/pcb")
REPO_BAK = ROOT / "hardware/kicad/pascal-sdr-min/_bak"
OUT_JSON = BAK_DIR / "hmi_placement_aesthetics_applied_20261030.json"
DOC = ROOT / "docs/specs/hmi-placement-aesthetics-applied-2026-10-30.md"
TOOLS = ROOT / "hardware/kicad/tools"

# Absolute canvas targets (mm). Only listed refs move.
# Board origin canvas (100,100); HMI edge y=196; right x=182; left x=100.
MOVES = {
    # D0115: align y with SK6805 row; equalize pitch from D1201 (4.09)
    "D0115": (167.25, 193.955),  # was (167.36, 194.155); pitch 4.09 from D1201@163.16
    # SW group -1.5 mm X to ease J1201 crowding (keep pitch 6)
    "SW1201": (140.040, 193.650),  # was 141.540
    "SW1202": (146.040, 193.650),  # was 147.540
    "SW1203": (152.040, 193.650),  # was 153.540
    # SE display bay: clear 1.5 mm gasket (centers >= ~2.5 from edge)
    "R1308": (178.500, 193.000),   # was (180.475, 195.515) — priority
    "R1307": (179.000, 189.000),   # was (180.500, 190.500)
    "R1309": (179.000, 191.500),   # was (180.500, 193.000)
    "R1313": (175.000, 192.500),   # was (176.000, 194.500)
    "R1314": (176.000, 190.000),   # was (177.500, 191.500)
    "R1315": (177.500, 190.000),   # was (179.000, 191.500)
    "R1302": (177.000, 192.500),   # was (178.515, 194.475)
    # light SE tidy with cluster (P2-light, review said 随簇)
    "R1310": (177.500, 188.000),   # was (178.725, 189.015)
    "R1311": (178.500, 187.000),   # was (179.965, 187.975)
    # R1321 clear Q1201
    "R1321": (104.700, 172.400),   # was (105.515, 173.225)
    # D1215 clear U0307
    "D1215": (135.200, 172.500),   # was (136.745, 171.445)
    # left-edge gasket clear
    "R1320": (102.200, 148.225),   # was (101.515, 148.225)
    "R1323": (102.200, 156.765),   # was (101.525, 156.765)
}

SKIPPED = [
    "J1102/MH4 — needs mech confirmation; not moved",
    "J1201 — aluminum hole / FPC budget; eased via SW −1.5 mm X instead",
    "C1302 reclass / pull to display island — P2 net confirm; not moved",
    "Left island R1316–25 grid polish — P2 optional; not moved",
    "J0103 edge lineup — P2 keep; not moved",
    "Q120* — keep; only moved soft neighbors",
]


def nm(v):
    return pcbnew.ToMM(v)


def main():
    write = "--write" in sys.argv
    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    BAK_DIR.mkdir(parents=True, exist_ok=True)
    REPO_BAK.mkdir(parents=True, exist_ok=True)

    b = pcbnew.LoadBoard(str(BOARD))
    by = {fp.GetReference(): fp for fp in b.GetFootprints()}

    before = {}
    after = {}
    moved = []
    missing = []

    for ref, (tx, ty) in MOVES.items():
        fp = by.get(ref)
        if fp is None:
            missing.append(ref)
            continue
        pos = fp.GetPosition()
        bx, by_ = nm(pos.x), nm(pos.y)
        before[ref] = {
            "x": round(bx, 3),
            "y": round(by_, 3),
            "rot": round(fp.GetOrientationDegrees(), 1),
            "back": bool(fp.IsFlipped()),
        }
        dx, dy = tx - bx, ty - by_
        dist = math.hypot(dx, dy)
        if write:
            fp.SetPosition(pcbnew.VECTOR2I_MM(tx, ty))
        after[ref] = {
            "x": round(tx, 3),
            "y": round(ty, 3),
            "dx": round(dx, 3),
            "dy": round(dy, 3),
            "d": round(dist, 3),
            "rot": before[ref]["rot"],
            "back": before[ref]["back"],
        }
        moved.append(ref)

    bak_path = None
    repo_bak = None
    if write:
        bak_path = BAK_DIR / f"pascal-sdr-min.before-hmi-aesthetics-{ts}.kicad_pcb"
        shutil.copy2(BOARD, bak_path)
        repo_bak = REPO_BAK / bak_path.name
        shutil.copy2(BOARD, repo_bak)
        pcbnew.SaveBoard(str(BOARD), b)
        # re-copy after save is wrong order — backup must be BEFORE save
        # Fix: we copied before SaveBoard above from original — good.
        # Actually we LoadBoard, mutate, then copy BOARD file (still old on disk), then SaveBoard.
        # Order is correct: copy disk original, then save mutated.

    # Verify edge clearances for SE/left
    edge_notes = []
    for ref in ("R1308", "R1307", "R1309", "R1302", "R1313", "R1320", "R1323", "D0115"):
        p = after.get(ref)
        if not p:
            continue
        left = p["x"] - 100
        right = 182 - p["x"]
        bot = 196 - p["y"]
        edge_notes.append(
            {
                "ref": ref,
                "left": round(left, 3),
                "right": round(right, 3),
                "to_hmi_edge": round(bot, 3),
            }
        )

    # SW pitch / D0115 pitch checks
    sw = [after["SW1201"], after["SW1202"], after["SW1203"]]
    d1201 = by["D1201"].GetPosition()
    d1202 = by["D1202"].GetPosition()
    # D1201/02 not moved — use board positions
    d1201x, d1201y = nm(d1201.x), nm(d1201.y)
    d1202x, d1202y = nm(d1202.x), nm(d1202.y)
    d0115 = after["D0115"]
    checks = {
        "sw_pitch_12": round(sw[1]["x"] - sw[0]["x"], 3),
        "sw_pitch_23": round(sw[2]["x"] - sw[1]["x"], 3),
        "led_pitch_d1202_d1201": round(d1201x - d1202x, 3),
        "led_pitch_d1201_d0115": round(d0115["x"] - d1201x, 3),
        "d0115_y": d0115["y"],
        "d1201_y": round(d1201y, 3),
        "sw3_to_j1201_dx": round(nm(by["J1201"].GetPosition().x) - sw[2]["x"], 3),
        "r1321_to_q1201": round(
            math.hypot(
                after["R1321"]["x"] - nm(by["Q1201"].GetPosition().x),
                after["R1321"]["y"] - nm(by["Q1201"].GetPosition().y),
            ),
            3,
        ),
        "d1215_to_u0307": round(
            math.hypot(
                after["D1215"]["x"] - nm(by["U0307"].GetPosition().x),
                after["D1215"]["y"] - nm(by["U0307"].GetPosition().y),
            ),
            3,
        ),
    }

    result = {
        "time": datetime.now().isoformat(timespec="seconds"),
        "write": write,
        "backup": str(bak_path) if bak_path else None,
        "repo_backup": str(repo_bak) if repo_bak else None,
        "moved": moved,
        "missing": missing,
        "before": before,
        "after": after,
        "edge_notes": edge_notes,
        "checks": checks,
        "skipped": SKIPPED,
    }
    BAK_DIR.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(result, indent=2), encoding="utf-8")

    # Memo
    lines = []
    lines.append("# 人机美观审查建议落地 — 2026-10-30\n\n")
    lines.append(
        "> **Authority:** Fei t60u「按照建议进行调整」← "
        "[`hmi-placement-aesthetics-review-2026-10-30.md`](hmi-placement-aesthetics-review-2026-10-30.md)\n"
    )
    lines.append(f"> **Board:** `{BOARD.as_posix().split('pascal-sdr-platform/')[-1]}`\n")
    lines.append(f"> **JSON:** `{OUT_JSON}`\n")
    lines.append(
        f"> **Status:** {'EXECUTED (write=True)' if write else 'DRY-RUN'} — "
        "**未开 P0**；**未推送**；无新铜\n"
    )
    lines.append(f"> **Time:** {result['time']} Asia/Shanghai\n\n")
    lines.append("## 0. 一句话\n\n")
    lines.append(
        f"按审查纸面建议最小挪位 **{len(moved)}** 件：侧键整体 −1.5 mm X、D0115 对齐 SK6805 行、"
        "SE 屏阻容退出 1.5 mm 边带、R1321/D1215 让开 courtyard。J1102/MH4/J1201 本体未动。\n\n"
    )
    if bak_path:
        lines.append(f"## 1. Backup\n\n- `{bak_path}`\n- repo: `{repo_bak}`\n\n")
    lines.append("## 2. 移动清单\n\n")
    lines.append("| Ref | before (x,y) | after (x,y) | Δx | Δy | |d| mm | reason |\n")
    lines.append("|---|---|---|---:|---:|---:|---|\n")
    reasons = {
        "D0115": "align_y_with_SK6805_equal_pitch_4.09",
        "SW1201": "SW_group_-1.5X_ease_J1201",
        "SW1202": "SW_group_-1.5X_ease_J1201",
        "SW1203": "SW_group_-1.5X_ease_J1201",
        "R1308": "clear_1.5mm_gasket_priority",
        "R1307": "SE_bay_inward",
        "R1309": "SE_bay_inward",
        "R1313": "SE_bay_inward",
        "R1314": "SE_bay_inward",
        "R1315": "SE_bay_inward",
        "R1302": "SE_bay_inward_with_cluster",
        "R1310": "SE_tidy_with_cluster",
        "R1311": "SE_tidy_with_cluster",
        "R1321": "clear_Q1201_courtyard",
        "D1215": "clear_U0307_courtyard",
        "R1320": "left_edge_gasket_inward",
        "R1323": "left_edge_gasket_inward",
    }
    for ref in moved:
        a = after[ref]
        b0 = before[ref]
        lines.append(
            f"| `{ref}` | ({b0['x']},{b0['y']}) | ({a['x']},{a['y']}) | "
            f"{a['dx']:+.3f} | {a['dy']:+.3f} | {a['d']:.3f} | {reasons.get(ref, '')} |\n"
        )
    lines.append("\n## 3. 校验\n\n")
    lines.append("```json\n" + json.dumps(checks, indent=2) + "\n```\n\n")
    lines.append("### 边距（中心→边，mm）\n\n")
    lines.append("| Ref | left | right | to_hmi_edge |\n|---|---:|---:|---:|\n")
    for e in edge_notes:
        lines.append(
            f"| {e['ref']} | {e['left']} | {e['right']} | {e['to_hmi_edge']} |\n"
        )
    lines.append("\n## 4. 未做 / 残留\n\n")
    for s in SKIPPED:
        lines.append(f"- {s}\n")
    lines.append(
        "\n- Courtyard 自动复扫未跑；请 Reload Pcbnew 后 DRC / 目视 "
        "J1201↔SW1203、R1321↔Q1201、D1215↔U0307、SE 边带。\n"
        "- Assembly refdes PDF：脚本后单独跑 `silk_map.py`。\n"
    )
    lines.append("\n## 5. 门禁\n\n")
    lines.append("| Gate | Status |\n|---|---|\n")
    lines.append("| HMI 微调（本审查条目） | **已按建议落地** |\n")
    lines.append("| P0 电源布线 | **未开** |\n")
    lines.append("| 铜 GO / 发板 | **NO-GO** |\n")
    lines.append("| Push | **未做** |\n")
    DOC.write_text("".join(lines), encoding="utf-8")
    print(json.dumps({"write": write, "moved": len(moved), "missing": missing, "checks": checks, "backup": str(bak_path)}, indent=2))
    print(f"doc: {DOC}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())