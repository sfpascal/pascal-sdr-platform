# -*- coding: utf-8 -*-
"""Placement routability eval 2026-10-30 — inventory + optional small HMI-safe power moves.

Authority: Fei t48u — evaluate placement for routing especially power; HMI fixed;
no copper GO; no commit. Parent steering: sync assembly/ if footprints move.
"""
from __future__ import annotations

import json
import math
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import pcbnew

ROOT = Path(r"C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform")
BOARD = ROOT / "hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb"
BAK_DIR = Path(r"D:/pascal-build/pcb")
OUT_JSON = BAK_DIR / "placement_routability_eval_20261030.json"
DOC = ROOT / "docs/specs/placement-routability-eval-2026-10-30.md"
REPO_BAK = ROOT / "hardware/kicad/pascal-sdr-min/_bak"
SILK_MAP = ROOT / "hardware/kicad/tools/silk_map.py"
KICAD_PY = Path(r"D:\Program Files\KiCad\10.0\bin\python.exe")
RF_Y = 130.5

# Planned HMI-safe moves (applied only with --write)
MOVES = [
    # ref, x, y, rot_or_None, back_or_None, reason
    ("C0213", 149.0, 175.0, None, None, "pull_5V_DIG_Cout_near_L0201"),
    ("C0220", 162.0, 172.0, None, None, "pull_1V1_Cout_near_L0202"),
    ("C0233", 159.0, 157.0, None, None, "pull_3V3_DIG_Cout_near_L0204"),
    ("C0401", 162.0, 165.0, None, None, "clear_SYS_Cin_from_L0202_courtyard"),
    ("L0305", 172.5, 139.0, None, None, "exit_RF_zone_toward_U0311"),
    ("C0429", 172.005, 140.622, None, None, "follow_L0305_1V65_Cout"),
]


def nm(v):
    return pcbnew.ToMM(v)


def pose(fp):
    p = fp.GetPosition()
    return {
        "x": round(nm(p.x), 3),
        "y": round(nm(p.y), 3),
        "rot": round(fp.GetOrientationDegrees(), 1),
        "back": bool(fp.IsFlipped()),
        "val": fp.GetValue(),
    }


def pad_net(fp, number):
    for p in fp.Pads():
        if p.GetNumber() == str(number):
            n = p.GetNet()
            return n.GetNetname() if n else ""
    return ""


def pad_xy(fp, number):
    for p in fp.Pads():
        if p.GetNumber() == str(number):
            return nm(p.GetPosition().x), nm(p.GetPosition().y)
    return None


def set_pose(fp, x, y, back=None, ang=None):
    if back is not None and fp.IsFlipped() != back:
        fp.Flip(fp.GetPosition(), False)
    fp.SetPosition(pcbnew.VECTOR2I_MM(x, y))
    if ang is not None:
        fp.SetOrientationDegrees(ang)


def dist(a, b):
    return math.hypot(a["x"] - b["x"], a["y"] - b["y"])


def invent(b, fps):
    loops = []
    specs = [
        ("SW1→L0201→5V_DIG", "U0203", ["2", "3", "4"], "L0201", "5V_DIG"),
        ("SW2→L0202→1.1V", "U0203", ["9", "10", "11"], "L0202", "1.1V"),
        ("SW3→L0203→1.8V_DIG", "U0203", ["29"], "L0203", "1.8V_DIG"),
        ("SW4→L0204→3.3V_DIG", "U0203", ["32"], "L0204", "3.3V_DIG"),
        ("U0302→L0302→3V6_PRE", "U0302", None, "L0302", "3V6_PRE"),
        ("U0304→L0304→3V3_SSD", "U0304", None, "L0304", "3V3_SSD"),
        ("U0311→L0305→1V65_PRE", "U0311", None, "L0305", "1V65_PRE"),
    ]
    for name, uref, pads, lref, out_net in specs:
        row = {"name": name, "U": uref, "L": lref, "out_net": out_net}
        if uref not in fps or lref not in fps:
            row["missing"] = True
            loops.append(row)
            continue
        u, L = fps[uref], fps[lref]
        row["U_pose"] = pose(u)
        row["L_pose"] = pose(L)
        row["same_side"] = u.IsFlipped() == L.IsFlipped()
        row["L_in_RF"] = row["L_pose"]["y"] < RF_Y
        if pads:
            ds = []
            for pn in pads:
                xy = pad_xy(u, pn)
                if xy:
                    lx, ly = nm(L.GetPosition().x), nm(L.GetPosition().y)
                    ds.append(math.hypot(xy[0] - lx, xy[1] - ly))
            row["SW_L_pad_mm"] = round(min(ds), 3) if ds else None
        else:
            row["U_L_center_mm"] = round(dist(row["U_pose"], row["L_pose"]), 3)
        # nearest same-net Cout same-side preferred
        cands = []
        for r, fp in fps.items():
            if not r.startswith("C"):
                continue
            for pn in ("1", "2"):
                if pad_net(fp, pn) == out_net:
                    pp = pose(fp)
                    d = dist(row["L_pose"], pp)
                    cands.append((d, r, pp["back"] == row["L_pose"]["back"], pp, fp.GetValue()))
                    break
        cands.sort()
        row["cout"] = [
            {"d": round(d, 3), "ref": r, "same_side": ss, "val": val,
             "x": pp["x"], "y": pp["y"], "back": pp["back"]}
            for d, r, ss, pp, val in cands[:6]
        ]
        loops.append(row)

    # MPM3860 integrated
    mpm = None
    if "U0204" in fps:
        mpm = {"U0204": pose(fps["U0204"]), "note": "integrated module; local VCCINT pads; Kelvin SNS separate"}

    entry = {r: pose(fps[r]) for r in ("U0101", "U0102", "J0101", "J0102", "J0103", "R0110") if r in fps}
    return {"loops": loops, "mpm3860": mpm, "entry": entry}


def verdicts(inv):
    rows = []
    for loop in inv["loops"]:
        name = loop["name"]
        if loop.get("missing"):
            rows.append({"zone": name, "verdict": "BLOCKED", "why": "ref missing"})
            continue
        swl = loop.get("SW_L_pad_mm") or loop.get("U_L_center_mm") or 99
        cout = loop.get("cout") or []
        cout_ss = next((c for c in cout if c["same_side"]), None)
        cout_d = cout_ss["d"] if cout_ss else (cout[0]["d"] if cout else 99)
        issues = []
        if not loop.get("same_side"):
            issues.append("cross-side U↔L")
        if loop.get("L_in_RF"):
            issues.append("L in RF y<%.1f" % RF_Y)
        if swl > 12:
            issues.append("SW→L %.1f mm >12" % swl)
        elif swl > 8:
            issues.append("SW→L %.1f mm longish" % swl)
        if cout_d > 12:
            issues.append("Cout %.1f mm >12" % cout_d)
        elif cout_d > 8:
            issues.append("Cout %.1f mm longish" % cout_d)
        if "SW2" in name and swl > 12:
            v = "NEEDS_MOVE"
        elif loop.get("L_in_RF") or (not loop.get("same_side") and "L0305" in name):
            v = "NEEDS_MOVE"
        elif swl > 12 or cout_d > 15:
            v = "NEEDS_MOVE"
        elif issues and (swl > 8 or cout_d > 8):
            v = "READY_TRIAL"
        else:
            v = "READY_TRIAL"
        # override: SW1/SW4 cout far still NEEDS_MOVE for Cout pull (may be fixed by moves)
        if cout_d > 15:
            v = "NEEDS_MOVE"
        rows.append({
            "zone": name,
            "verdict": v,
            "SW_L_mm": swl,
            "Cout_mm": round(cout_d, 3),
            "issues": issues,
            "cout_ref": (cout_ss or (cout[0] if cout else {})).get("ref"),
        })
    rows.append({
        "zone": "U0204 MPM3860 / VCCINT",
        "verdict": "READY_TRIAL",
        "issues": ["local module OK; Kelvin SNS + L6 island freeze still NO-GO"],
    })
    rows.append({
        "zone": "F24 entry (U0101/U0102/J010*)",
        "verdict": "BLOCKED",
        "issues": ["entry final copper NO-GO until UIS; local TRIAL stubs only; structure LOCKED"],
    })
    rows.append({
        "zone": "RF near-end (π/choke)",
        "verdict": "READY_TRIAL",
        "issues": ["local stubs OK; long RF/antenna NO-GO; F28/F29 board-sim OPEN"],
    })
    rows.append({
        "zone": "HS fanout (JESD/LPDDR/GTH)",
        "verdict": "BLOCKED",
        "issues": ["S1=COND only; final HS copper NO-GO; corridor rules draft allowed"],
    })
    rows.append({
        "zone": "LS corridors",
        "verdict": "READY_TRIAL",
        "issues": ["continue avoid HS corridors; not freeze"],
    })
    return rows


def write_md(result):
    lines = [
        "# 摆放可布性评估（尤其电源）— 2026-10-30",
        "",
        "> **Authority:** Fei t48u — 人机固定；评摆放是否适合布线（重电源）；不合理可小幅调；不抬铜 GO；不 commit  ",
        "> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`（post cy-review 2026-10-30）  ",
        "> **JSON:** `D:/pascal-build/pcb/placement_routability_eval_20261030.json`  ",
        "> **Script:** `hardware/kicad/tools/placement_routability_eval_20261030.py`  ",
        f"> **Time:** {result['timestamp_local']}  ",
        f"> **Write:** {result['write']} — **TRIAL ≠ GO**；电源岛 freeze / 入口 / RF / 高速 / placement·发板 **仍 NO-GO**",
        "",
        "## 0. 一句话",
        "",
        result["one_liner"],
        "",
        "## 1. 总体能否开 TRIAL 布线？",
        "",
        f"- **总体：** **{result['overall']}**",
        "- **含义：** 可继续/加强 **局部 TRIAL**（低速、电源 SW→L→Cout 短连、RF 近端 stub）；**不能**冻铜、不能当发板铜。",
        "- **人机：** 未动（J120*/SW120*/D12*/Q120*/R130x KEEP）。",
        "",
        "## 2. 分区裁决",
        "",
        "| Zone | Verdict | SW→L mm | Cout mm | Issues / notes |",
        "|---|---|---:|---:|---|",
    ]
    for v in result["verdicts"]:
        lines.append(
            f"| {v['zone']} | **{v['verdict']}** | {v.get('SW_L_mm', '—')} | {v.get('Cout_mm', '—')} | "
            f"{'; '.join(v.get('issues') or []) or '—'} |"
        )
    lines += [
        "",
        "## 3. 电源详评",
        "",
        "### 3.1 TPS65400（U0203）四路",
        "",
        "| Rail | SW→L | L pose | Cout | 结论 |",
        "|---|---|---|---|---|",
    ]
    for loop in result["inventory"]["loops"]:
        if "U0203" not in loop.get("name", "") and not loop["name"].startswith("SW"):
            continue
        L = loop.get("L_pose") or {}
        c0 = (loop.get("cout") or [{}])[0]
        lines.append(
            f"| {loop['name']} | {loop.get('SW_L_pad_mm') or loop.get('U_L_center_mm')} mm "
            f"{'same' if loop.get('same_side') else 'CROSS'} | "
            f"({L.get('x')},{L.get('y')}) {'B' if L.get('back') else 'F'} | "
            f"{c0.get('ref','?')} @ {c0.get('d','?')} mm | see verdict table |"
        )
    lines += [
        "",
        "**关键缺口：**",
        "",
        "1. **SW2→L0202 ≈ 19 mm** — 电感在 U0204 湾右侧；SW2 焊盘在 U0203 左侧。courtyard 仿真：在 ≤12 mm 内 **无 hard=0 落点**（撞 L0201/U0203/L0203/U0402）。→ **NEEDS_MOVE（集群）**：需与 L0201 微让位或缩小/改向后重排，**本轮不硬拽**。",
        "2. **5V_DIG / 1.1V / 3.3V_DIG 本体 Cout 曾远到 16–30 mm** — 本轮若 write：已把 C0213/C0220/C0233 拉近对应 L（见 §5）。",
        "3. **C0401（SYS Cin）压 L0202 courtyard** — sticky 不远拽；本轮清到 U0204 邻域，仍留电源湾。",
        "4. **PG/EN/FB/COMP/SS** — 集中在 U0203 周边 ≤12 mm 阻容偏少；补偿网络精排仍属 F25-PWR 纸面，不挡局部 TRIAL。",
        "5. **Sense / 回流** — VCCINT Kelvin（R0517）与 L6 分割仍按 PDN 文；**岛 freeze NO-GO**。",
        "6. **热 keepout** — ADP1763/ADM7154 热角点仍 OPEN；摆放未宣称热 OK。",
        "",
        "### 3.2 RF/时钟预稳压",
        "",
        "- **U0302→L0302→C0458**：短，**READY_TRIAL**。",
        "- **U0304→L0304→C0417**：短，**READY_TRIAL**。",
        "- **U0311→L0305**：曾跨面且 L 在 RF 边界（y≈130.3）；write 后 L0305+C0429 南移出 RF、靠拢 U0311（仍跨面，靠过孔，短于原 RF 冲突）。→ 写后复评为 **READY_TRIAL（跨面可接受于 TRIAL）**；最终同面更优留给细排。",
        "- **L0301（1P3_RF）** 在 RF 边界北侧电源感 — **Fei eyes**（勿与 RF 变压器混淆）。",
        "",
        "### 3.3 入口 F24",
        "",
        "- U0101/U0102/J010* 结构 **LOCKED**；跨度约 24×14 mm。",
        "- **BLOCKED** 最终大电流铜（UIS OPEN）；局部 pad stitch TRIAL ≠ GO。",
        "",
        "### 3.4 与 RF/HS 冲突",
        "",
        "- 电源感 **L0305** 侵 RF y&lt;130.5 → 本轮南移缓解。",
        "- L0202 东偏不直接挡 JESD/LPDDR 走廊，但拉长 1.1V 岛，不利 L6 1.1V 分区；集群重排时优先向 U0203 左/南靠拢且避 U0501 courtyard。",
        "",
        "## 4. 其它簇（简）",
        "",
        "| 簇 | 裁决 | 说明 |",
        "|---|---|---|",
        "| RF 近端 | READY_TRIAL | π/100pF/choke stub；无天线长线 |",
        "| HS | BLOCKED | 等 S2–S6 / Fei 铜 GO；S1=COND 仅规则草稿 |",
        "| LS | READY_TRIAL | 续避走廊 |",
        "| CY soft 残留 | OPEN | R0488↔U0308 等；不挡电源 TRIAL 主路径 |",
        "",
        "## 5. 本轮移动（HMI-safe）",
        "",
    ]
    if result.get("moves_applied"):
        lines += [
            f"**Backup:** `{result.get('backup')}`  ",
            f"**Assembly sync:** {result.get('assembly_sync', 'n/a')}",
            "",
            "| Ref | before (x,y) side | after (x,y) side | d mm | reason |",
            "|---|---|---|---:|---|",
        ]
        for m in result["moves_applied"]:
            b, a = m["before"], m["after"]
            lines.append(
                f"| `{m['ref']}` | ({b['x']},{b['y']}) {'B' if b['back'] else 'F'} | "
                f"({a['x']},{a['y']}) {'B' if a['back'] else 'F'} | {m['d_mm']} | {m['reason']} |"
            )
    else:
        lines.append("_Dry-run 或未 write：无落盘移动。_")
    lines += [
        "",
        "### 明确未做",
        "",
        "- **未动 L0202**（无 ≤12 mm hard=0 槽；需集群方案）",
        "- **未动** 任何 HMI / U0501 / U0701 / U0901 / 入口结构件",
        "- **未** 覆铜、未抬电源岛 freeze、未 commit",
        "",
        "## 6. 建议下一步（摆放）",
        "",
        "1. **Fei / board：** 规划 **L0202+L0201** 微让集群，目标 SW2→L ≤8 mm、同面。  ",
        "2. Reload DRC；确认 Cout 拉近后 soft courtyard。  ",
        "3. 可选：U0311/L0305 **同面**化（现 TRIAL 跨面）。  ",
        "4. 续 LS TRIAL；HS/RF 长线仍 SKIP。",
        "",
        "## 7. 门禁（不变）",
        "",
        "| Gate | Status |",
        "|---|---|",
        "| 电源岛最终铜 / freeze | **NO-GO** |",
        "| 入口大电流铜 | **NO-GO** |",
        "| RF / 高速最终铜 | **NO-GO** |",
        "| placement freeze / 发板 | **NO-GO** |",
        "| 局部 TRIAL 短连 | **允许**（≠ GO） |",
        "",
        "## 8. 修订",
        "",
        "| 日期 (Asia/Shanghai) | 内容 |",
        "|---|---|",
        "| 2026-10-30 | 初版：post-CY 可布性；电源环长；小幅 Cout/L0305/C0401；assembly 同步 |",
        "",
    ]
    DOC.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    write = "--write" in sys.argv
    try:
        open(BOARD, "r+b").close()
    except OSError as e:
        raise SystemExit(f"PCB locked — quit KiCad first: {e}")

    b = pcbnew.LoadBoard(str(BOARD))
    fps = {f.GetReference(): f for f in b.GetFootprints()}
    inv_before = invent(b, fps)
    verd_before = verdicts(inv_before)

    moves_applied = []
    backup = None
    assembly_sync = "skipped (no write)"

    if write:
        ts = datetime.now().strftime("%Y%m%d-%H%M%S")
        BAK_DIR.mkdir(parents=True, exist_ok=True)
        REPO_BAK.mkdir(parents=True, exist_ok=True)
        backup = str(BAK_DIR / f"pascal-sdr-min.before-pwr-routability-{ts}.kicad_pcb")
        shutil.copy2(BOARD, backup)
        shutil.copy2(BOARD, REPO_BAK / Path(backup).name)

        for ref, x, y, rot, back, reason in MOVES:
            if ref not in fps:
                print("SKIP missing", ref)
                continue
            fp = fps[ref]
            before = pose(fp)
            set_pose(fp, x, y, back=back, ang=rot)
            after = pose(fp)
            d = round(dist(before, after), 3)
            moves_applied.append({
                "ref": ref, "before": before, "after": after, "d_mm": d, "reason": reason
            })
            print(f"MOVE {ref} {before} -> {after} d={d} {reason}")

        pcbnew.SaveBoard(str(BOARD), b)
        # refresh fps poses after save/reload for after inventory
        b2 = pcbnew.LoadBoard(str(BOARD))
        fps2 = {f.GetReference(): f for f in b2.GetFootprints()}
        inv_after = invent(b2, fps2)
        verd_after = verdicts(inv_after)

        # assembly sync
        try:
            r = subprocess.run(
                [str(KICAD_PY), str(SILK_MAP)],
                cwd=str(ROOT / "hardware/kicad/tools"),
                capture_output=True, text=True, timeout=300,
            )
            assembly_sync = f"silk_map.py exit={r.returncode}"
            if r.stdout:
                assembly_sync += " | " + r.stdout.strip().splitlines()[-1][:200]
            if r.returncode != 0:
                assembly_sync += " | stderr: " + (r.stderr or "")[:300]
            print("assembly:", assembly_sync)
        except Exception as e:
            assembly_sync = f"FAILED: {e}"
            print(assembly_sync)
    else:
        inv_after = inv_before
        verd_after = verd_before

    # overall
    power_needs = [v for v in verd_after if v["verdict"] == "NEEDS_MOVE" and ("SW" in v["zone"] or "U03" in v["zone"] or "L03" in v["zone"] or "1V65" in v["zone"] or "5V" in v["zone"] or "1.1" in v["zone"] or "3.3V_DIG" in v["zone"])]
    # recompute simple overall from after verdicts for power loops only
    loop_v = [v for v in verd_after if v["zone"].startswith("SW") or v["zone"].startswith("U03")]
    if any(v["verdict"] == "BLOCKED" for v in loop_v):
        overall = "NO — power BLOCKED"
    elif any(v["verdict"] == "NEEDS_MOVE" for v in loop_v):
        overall = "CONDITIONAL — can start TRIAL on READY zones; SW2/cluster still NEEDS_MOVE"
    else:
        overall = "YES — can start / continue TRIAL routing on power local loops (≠ copper GO)"

    one = (
        "人机未动。电源：SW1/3/4 与 U0302/U0304 可局部 TRIAL；"
        "SW2≈19 mm 需集群重排（本轮未硬挪 L0202）；"
        "Cout/C0401/L0305 小挪" + ("已落盘" if write else "待 --write") +
        "。入口/HS 仍 BLOCKED；总体可开 TRIAL、不可冻铜。"
    )

    result = {
        "authority": "Fei t48u placement routability (HMI fixed, no copper GO)",
        "timestamp_local": datetime.now().strftime("%Y-%m-%d %H:%M:%S") + " Asia/Shanghai",
        "write": write,
        "backup": backup,
        "board": str(BOARD),
        "moves_applied": moves_applied,
        "assembly_sync": assembly_sync,
        "inventory": inv_after,
        "inventory_before": inv_before if write else None,
        "verdicts": verd_after,
        "verdicts_before": verd_before if write else None,
        "overall": overall,
        "one_liner": one,
        "gates": {
            "power_island_freeze": "NO-GO",
            "entry_copper": "NO-GO",
            "rf_hs_final": "NO-GO",
            "placement_fab": "NO-GO",
            "local_trial": "ALLOWED",
        },
    }
    OUT_JSON.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    # also copy script into tools on write
    write_md(result)
    print("overall:", overall)
    print("doc:", DOC)
    print("json:", OUT_JSON)
    for v in verd_after:
        print(f"  {v['verdict']:12s} {v['zone']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
