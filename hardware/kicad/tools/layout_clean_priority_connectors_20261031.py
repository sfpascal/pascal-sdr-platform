# -*- coding: utf-8 -*-
"""Clean leftover HMI clutter off board; place USB/power/fan/AMOLED first."""
from __future__ import annotations

import json
import re
import shutil
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import pcbnew

ROOT = Path(r"C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform")
BOARD = ROOT / "hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb"
ASM_DIR = ROOT / "hardware/kicad/pascal-sdr-min/assembly"
DOC = ROOT / "docs/specs/layout-clean-priority-connectors-2026-10-31.md"
BAK_DIR = Path(r"D:/pascal-build/pcb")
OUT_JSON = BAK_DIR / "layout_clean_priority_connectors_20261031.json"
SCRIPT_DST = ROOT / "hardware/kicad/tools/layout_clean_priority_connectors_20261031.py"

KEEP_MECH_RE = re.compile(r"^(MH\d+|FID\d+)$")

# Priority edge connectors
PRIORITY = {
    "J0101",  # USB-C PD #1 (power+USB)
    "J0102",  # USB-C PD #2
    "J0103",  # Nano-Fit power
    "J1201",  # AMOLED FPC 33FXZT
    "J1202",  # Fan ACES 50207
}

# Tightly coupled locals (sides preserved; may be repositioned near their connector)
AMOLED_LOCAL = {"U1201", "L1201", "L1202", "L1203"}
FAN_LOCAL = {"U1203", "Q1202", "FB1201"}

# Target poses from pre-park / HMI floorplan (board mm, KiCad absolute)
# USB/power: bottom-edge panel line-up. Fan/AMOLED: keep proven anchors.
PLACE = {
    "J0101": (112.0, 193.7, 180.0),
    "J0102": (125.0, 193.7, 180.0),
    "J0103": (136.0, 182.57, -90.0),
    "J1201": (163.16, 190.3, 0.0),
    "J1202": (103.5, 120.3, 90.0),
    # AMOLED power cluster near J1201 (historical U1201/L1203; L1201/L1202 pulled in, no flip)
    "U1201": (157.995, 174.645, 180.0),
    "L1203": (154.555, 174.645, 90.0),
    "L1201": (160.5, 184.5, 90.0),   # F near J1201
    "L1202": (151.5, 178.5, 90.0),   # B near U1201
    # Fan locals near J1202 left edge (clear MH1 at 103.6,103.6)
    "U1203": (110.5, 126.0, 90.0),   # B
    "Q1202": (110.5, 116.5, 90.0),   # F
    "FB1201": (110.5, 130.5, 0.0),   # B
}

EDGE_GASKET = 1.5  # mm


def log(*a):
    print(*a, flush=True)


def nm(v):
    return pcbnew.ToMM(v)


def pose(fp):
    p = fp.GetPosition()
    return (
        round(nm(p.x), 3),
        round(nm(p.y), 3),
        bool(fp.IsFlipped()),
        round(fp.GetOrientationDegrees(), 1),
    )


def body_wh(fp):
    bb = fp.GetBoundingBox(False, False)
    return max(nm(bb.GetWidth()), 0.8), max(nm(bb.GetHeight()), 0.8)


def board_bbox_from_edge(board):
    xs, ys = [], []
    for d in board.GetDrawings():
        try:
            if d.GetLayer() != pcbnew.Edge_Cuts:
                continue
        except Exception:
            continue
        bb = d.GetBoundingBox()
        xs += [nm(bb.GetLeft()), nm(bb.GetRight())]
        ys += [nm(bb.GetTop()), nm(bb.GetBottom())]
    if not xs:
        return 100.0, 100.0, 182.0, 196.0
    return min(xs), min(ys), max(xs), max(ys)


def strip_copper_sexpr(path: Path):
    """Reuse park-script style strip if any copper reappeared."""
    text = path.read_text(encoding="utf-8", errors="replace")
    before_seg = len(re.findall(r"\(segment\b", text))
    before_via = len(re.findall(r"\(via\b", text))
    if before_seg == 0 and before_via == 0:
        # still strip zone fills if present
        if "filled_polygon" not in text and "fill_polygons" not in text:
            return {"segments_before": 0, "vias_before": 0, "removed": {"segment": 0, "via": 0, "filled_polygon": 0}, "skipped": True}
    # import helpers from park script via exec of needed pieces — inline minimal
    from importlib.machinery import SourceFileLoader
    park = SourceFileLoader(
        "park_mod",
        str(ROOT / "hardware/kicad/tools/layout_park_modules_outside_20261031.py"),
    ).load_module()
    return park.strip_copper_sexpr(path)


def pack_group(fps, origin_x, origin_y, max_h=220.0, gap=1.5):
    placements = []
    sides = {False: [], True: []}
    for fp in fps:
        sides[bool(fp.IsFlipped())].append(fp)
    cur_x = origin_x
    max_x = origin_x
    for flipped in (False, True):
        group = sorted(sides[flipped], key=lambda f: f.GetReference())
        if not group:
            continue
        x = cur_x
        y = origin_y
        col_w = 0.0
        side_tag = "B" if flipped else "F"
        for fp in group:
            w, h = body_wh(fp)
            pitch_x = w + gap
            pitch_y = h + gap
            if y + pitch_y > origin_y + max_h:
                y = origin_y
                x += max(col_w, 8.0) + 2.0
                col_w = 0.0
            old = pose(fp)
            fp.SetPosition(pcbnew.VECTOR2I_MM(x + w / 2.0, y + h / 2.0))
            new = pose(fp)
            placements.append(
                {"ref": fp.GetReference(), "side": side_tag, "old": old, "new": new, "val": fp.GetValue()}
            )
            y += pitch_y
            col_w = max(col_w, pitch_x)
            max_x = max(max_x, x + pitch_x)
        cur_x = max_x + 6.0
        max_x = cur_x
    return max_x, placements


def add_label(board, text, x, y, size=1.6):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(text)
    t.SetPosition(pcbnew.VECTOR2I_MM(x, y))
    t.SetLayer(pcbnew.Dwgs_User)
    try:
        t.SetTextSize(pcbnew.VECTOR2I_MM(size, size))
    except Exception:
        pass
    try:
        t.SetTextThickness(pcbnew.FromMM(0.2))
    except Exception:
        pass
    board.Add(t)


def write_assembly(board, stamp_name):
    ASM_DIR.mkdir(parents=True, exist_ok=True)
    lines = ["Ref,Val,Package,Side,X_mm,Y_mm,Rot"]
    n = 0
    for f in sorted(board.GetFootprints(), key=lambda x: x.GetReference()):
        r = f.GetReference()
        if r.startswith("TW") or f.GetValue() == "ThermalWindow":
            continue
        x, y, fl, ang = pose(f)
        side = "B" if fl else "F"
        lines.append(
            "%s,%s,%s,%s,%s,%s,%s"
            % (r, f.GetValue().replace(",", ";"), f.GetFPIDAsString().replace(",", ";"), side, x, y, ang)
        )
        n += 1
    text = "\n".join(lines) + "\n"
    (ASM_DIR / "fp-positions.csv").write_text(text, encoding="utf-8")
    (ASM_DIR / f"fp-positions-{stamp_name}.csv").write_text(text, encoding="utf-8")
    return n


def fp_pad_bbox_mm(fp):
    """Axis-aligned bbox of pads only (mm)."""
    xs, ys = [], []
    for pad in fp.Pads():
        bb = pad.GetBoundingBox()
        xs += [nm(bb.GetLeft()), nm(bb.GetRight())]
        ys += [nm(bb.GetTop()), nm(bb.GetBottom())]
    if not xs:
        bb = fp.GetBoundingBox(False, False)
        return nm(bb.GetLeft()), nm(bb.GetTop()), nm(bb.GetRight()), nm(bb.GetBottom())
    return min(xs), min(ys), max(xs), max(ys)


def overlap(a, b, clearance=0.2):
    ax0, ay0, ax1, ay1 = a
    bx0, by0, bx1, by1 = b
    return not (ax1 + clearance <= bx0 or bx1 + clearance <= ax0 or ay1 + clearance <= by0 or by1 + clearance <= ay0)


def main():
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    BAK_DIR.mkdir(parents=True, exist_ok=True)
    bak = BAK_DIR / f"pascal-sdr-min.before-clean-priority-{stamp}.kicad_pcb"
    shutil.copy2(BOARD, bak)
    log("backup", bak)

    copper = strip_copper_sexpr(BOARD)
    log("copper", copper)

    board = pcbnew.LoadBoard(str(BOARD))
    xmin, ymin, xmax, ymax = board_bbox_from_edge(board)
    log("outline", xmin, ymin, xmax, ymax)

    keep_refs = set(PRIORITY) | set(AMOLED_LOCAL) | set(FAN_LOCAL)
    by_ref = {}
    park_list = []
    kept_mech = []
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        if ref.startswith("#"):
            continue
        by_ref[ref] = fp
        if KEEP_MECH_RE.match(ref):
            kept_mech.append(ref)
            continue
        if ref in keep_refs:
            continue
        # everything else that is ON or overlapping board gets parked;
        # also park any keep-set? no. Outside already-parked stay unless priority.
        x, y, fl, ang = pose(fp)
        on = (xmin - 2.0) <= x <= (xmax + 2.0) and (ymin - 2.0) <= y <= (ymax + 2.0)
        if on:
            park_list.append(fp)

    log("to_park_leftovers", len(park_list))
    log("keep_priority_local", sorted(keep_refs))
    log("mech", len(kept_mech))

    # Park beyond current max X of all footprints
    max_x_all = xmax
    for fp in board.GetFootprints():
        x, y, fl, ang = pose(fp)
        w, h = body_wh(fp)
        max_x_all = max(max_x_all, x + w)

    park_x = max_x_all + 12.0
    park_y0 = ymin
    max_h = ymax - ymin + 40.0
    add_label(board, "12_hmi_clutter_park", park_x + 2.0, park_y0 - 4.0, size=2.0)
    park_max_x, park_placements = pack_group(park_list, park_x, park_y0, max_h=max_h, gap=1.5)
    log("parked", len(park_placements), "park_x0", round(park_x, 2), "park_max_x", round(park_max_x, 2))

    # Place priority + locals (no flip)
    placed = []
    for ref, (tx, ty, trot) in PLACE.items():
        fp = by_ref.get(ref)
        if fp is None:
            log("MISSING", ref)
            continue
        old = pose(fp)
        # never flip
        fp.SetPosition(pcbnew.VECTOR2I_MM(tx, ty))
        try:
            fp.SetOrientationDegrees(trot)
        except Exception:
            fp.SetOrientation(pcbnew.EDA_ANGLE(trot, pcbnew.DEGREES_T))
        new = pose(fp)
        if new[2] != old[2]:
            raise SystemExit(f"FLIPPED {ref} old_side={old[2]} new_side={new[2]}")
        placed.append({"ref": ref, "old": old, "new": new, "val": fp.GetValue()})
        log("placed", ref, new)

    # Overlap check among on-board keep set + mech
    on_check = []
    for ref in list(keep_refs) + kept_mech:
        fp = by_ref.get(ref)
        if fp is None:
            continue
        on_check.append((ref, fp_pad_bbox_mm(fp), pose(fp)))

    overlaps = []
    for i in range(len(on_check)):
        for j in range(i + 1, len(on_check)):
            ra, ba, pa = on_check[i]
            rb, bb, pb = on_check[j]
            # same-side pad overlap only roughly — pads on opposite sides OK
            if pa[2] != pb[2]:
                continue
            if overlap(ba, bb, clearance=0.15):
                overlaps.append((ra, rb, ba, bb))
    if overlaps:
        log("WARN pad overlaps", len(overlaps))
        for o in overlaps[:20]:
            log("  ", o[0], o[1])

    # Edge gasket note: connectors may break gasket; locals should stay ≥1.5 from edge if possible
    gasket_hits = []
    for ref in AMOLED_LOCAL | FAN_LOCAL:
        fp = by_ref[ref]
        x0, y0, x1, y1 = fp_pad_bbox_mm(fp)
        hit = False
        if x0 < xmin + EDGE_GASKET or x1 > xmax - EDGE_GASKET:
            hit = True
        if y0 < ymin + EDGE_GASKET or y1 > ymax - EDGE_GASKET:
            hit = True
        if hit:
            gasket_hits.append(ref)
    log("gasket_local_hits", gasket_hits)

    tmp = BOARD.with_suffix(".kicad_pcb.tmp_cleanpri")
    board.Save(str(tmp))
    tmp.replace(BOARD)
    log("saved", BOARD)

    b2 = pcbnew.LoadBoard(str(BOARD))
    tracks_left = len(list(b2.GetTracks()))
    asm_n = write_assembly(b2, "clean-priority-connectors-20261031")

    xmin, ymin, xmax, ymax = board_bbox_from_edge(b2)
    on_board, outside = [], []
    by2 = {}
    for f in b2.GetFootprints():
        r = f.GetReference()
        if r.startswith("#"):
            continue
        by2[r] = f
        x, y, fl, ang = pose(f)
        if xmin - 0.5 <= x <= xmax + 0.5 and ymin - 0.5 <= y <= ymax + 0.5:
            on_board.append(r)
        else:
            outside.append(r)

    # Classify on-board
    stray = []
    for r in on_board:
        if KEEP_MECH_RE.match(r) or r in keep_refs:
            continue
        stray.append(r)

    priority_final = {}
    for r in sorted(PRIORITY | AMOLED_LOCAL | FAN_LOCAL):
        f = by2[r]
        x, y, fl, ang = pose(f)
        priority_final[r] = {
            "x": x, "y": y, "rot": ang, "side": "B" if fl else "F", "val": f.GetValue()
        }

    summary = {
        "timestamp_cst": datetime.now().strftime("%Y-%m-%d %H:%M:%S CST"),
        "backup": str(bak),
        "outline": {"xmin": xmin, "ymin": ymin, "xmax": xmax, "ymax": ymax},
        "copper": copper,
        "tracks_left": tracks_left,
        "parked_leftovers": len(park_placements),
        "parked_refs": [p["ref"] for p in park_placements],
        "park_x0": round(park_x, 2),
        "placed": placed,
        "priority_final": priority_final,
        "on_board_count": len(on_board),
        "on_board": sorted(on_board),
        "outside_count": len(outside),
        "stray_on_board": stray,
        "overlaps": [{"a": a, "b": b} for a, b, _, _ in overlaps],
        "gasket_local_hits": gasket_hits,
        "assembly_rows": asm_n,
    }
    OUT_JSON.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    log("json", OUT_JSON)
    log("on_board", len(on_board), "outside", len(outside), "stray", len(stray), "tracks", tracks_left)

    # Memo
    lines = [
        "# 清残留 + USB/电源/风扇/AMOLED 优先布局 — 2026-10-31",
        "",
        "> **Authority:** Fei t83u — 板上器件未清干净；清干净后优先布局 USB、电源接插件、风扇、AMOLED",
        "> **时区：** Asia/Shanghai（CST，UTC+8）",
        "> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`",
        f"> **Backup:** `{bak.as_posix()}`",
        f"> **JSON:** `{OUT_JSON.as_posix()}`",
        "> **Status:** EXECUTED — 本地提交不推送；tracks=0；未开 P0",
        "",
        "## 0. 一句话",
        "",
        "板内非优先人机杂件外置到 `12_hmi_clutter_park` 列；双 USB-C + Nano-Fit + 风扇座 + AMOLED FPC（及紧耦本地件）按历史锚点回板。",
        "",
        "## 1. 位号认定",
        "",
        "| 角色 | Ref | Value |",
        "|---|---|---|",
        "| USB-C / 电源入口 #1 | J0101 | UT12113-1240H-7H |",
        "| USB-C / 电源入口 #2 | J0102 | UT12113-1240H-7H |",
        "| 电源 Nano-Fit | J0103 | 105314-1204 |",
        "| 风扇接口 | J1202 | ACES 50207-00471-001 |",
        "| AMOLED FPC | J1201 | JST 33FXZT-SM1-GAN-TF |",
        "| AMOLED PMIC | U1201 | SGM3833BYTQ16G |",
        "| AMOLED 电感 | L1201/L1202/L1203 | — |",
        "| 风扇负载开关 | U1203 | TPS22918DBVR |",
        "| 风扇 PWM MOSFET | Q1202 | Si2302CDS |",
        "| 风扇磁珠 | FB1201 | BLM18KG121TN1D |",
        "",
        "说明：BT1201 为扣式电池，**不是**风扇；风扇板端为 **J1202**。",
        "",
        "## 2. 清理",
        "",
        f"- 备份：`{bak.name}`",
        f"- copper strip: {copper}",
        f"- tracks left: **{tracks_left}**",
        f"- 外置残留（原板内非优先）: **{len(park_placements)}** → 列原点 X≈{park_x:.1f}（`12_hmi_clutter_park`）",
        f"- MH/FID 保留: **{len(kept_mech)}**",
        "",
        "## 3. 优先件最终位姿",
        "",
        "| Ref | Side | X | Y | Rot | Value |",
        "|---|---|---:|---:|---:|---|",
    ]
    for r in sorted(priority_final):
        p = priority_final[r]
        lines.append(f"| {r} | {p['side']} | {p['x']} | {p['y']} | {p['rot']} | {p['val']} |")
    lines += [
        "",
        "## 4. 板上剩余 vs 外置",
        "",
        f"- on-board footprints: **{len(on_board)}**",
        f"- outside (parked): **{len(outside)}**",
        f"- stray non-priority still on board: **{len(stray)}**"
        + (f" → {', '.join(stray)}" if stray else "（应为空）"),
        f"- pad-overlap warnings (same-side keep set): **{len(overlaps)}**",
        f"- local parts touching 1.5 mm edge gasket band: {gasket_hits or 'none'}",
        "",
        "### on-board list",
        "",
        ", ".join(sorted(on_board)),
        "",
        "## 5. Assembly",
        "",
        f"- `assembly/fp-positions.csv` + `fp-positions-clean-priority-connectors-20261031.csv`（{asm_n} rows）",
        "",
        "## 6. 约束 / 下一步",
        "",
        "- 未推送；未开 P0；高速/RF/入口铜仍 NO-GO。",
        "- **请 Reload Pcbnew** 核对 USB/电源底边、风扇左边、AMOLED 人机边；可手微调。",
        "- 板边 ≥1.5 mm 屏蔽带：连接器断口处允许，其余勿占。",
        "- SW/LED/传感器等人机外设已外置，待优先连接器确认后再拖回。",
        "",
    ]
    DOC.write_text("\n".join(lines) + "\n", encoding="utf-8")
    log("doc", DOC)

    try:
        shutil.copy2(Path(__file__).resolve(), SCRIPT_DST)
    except Exception as e:
        # when run as written file under tools already
        log("script_copy", e)

    if tracks_left != 0:
        raise SystemExit(f"FAIL tracks_left={tracks_left}")
    if stray:
        raise SystemExit(f"FAIL stray_on_board={stray}")
    if overlaps:
        raise SystemExit(f"FAIL overlaps={overlaps}")
    log("OK")


if __name__ == "__main__":
    main()
