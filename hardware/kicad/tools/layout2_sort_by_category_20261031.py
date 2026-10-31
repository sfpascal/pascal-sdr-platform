# -*- coding: utf-8 -*-
"""layout2: re-park footprints by functional category for easier manual place."""
from __future__ import annotations

import json
import re
import shutil
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import pcbnew

ROOT = Path(r"C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform")
PROJ = ROOT / "hardware/kicad/pascal-sdr-min"
BOARD = PROJ / "pascal-sdr-min-layout2.kicad_pcb"
MAIN_REF = PROJ / "pascal-sdr-min.kicad_pcb"
HMI_SCH = PROJ / "12_hmi.kicad_sch"
ASM_DIR = PROJ / "assembly"
DOC = ROOT / "docs/specs/layout2-sort-by-category-2026-10-31.md"
BAK_DIR = Path(r"D:/pascal-build/pcb")
SCRIPT_DST = ROOT / "hardware/kicad/tools/layout2_sort_by_category_20261031.py"
KEEP_MECH_RE = re.compile(r"^(MH\d+|FID\d+)$")

CONN_PRIORITY = {"J0101", "J0102", "J0103", "J1201", "J1202"}
CONN_DEBUG = {"J0104", "J0501"}
CONN_RF = {f"J100{i}" for i in range(1, 7)} | {"J1101", "J1102"}
CONN_B2B_M2_USD = {"J1301", "J1302", "J1303", "J0601"}

CATEGORY_ORDER = [
    ("A1", "A1_conn_USB_pwr_fan_AMOLED"),
    ("A2", "A2_conn_RF_GPPO"),
    ("A3", "A3_conn_B2B_M2_uSD_TC"),
    ("B1", "B1_power_entry_IC"),
    ("B2", "B2_power_entry_passives"),
    ("C1", "C1_power_digital_IC"),
    ("C2", "C2_power_digital_passives"),
    ("D1", "D1_power_rf_clk_IC"),
    ("D2", "D2_power_rf_clk_passives"),
    ("E1", "E1_clocks_IC_Y"),
    ("E2", "E2_clocks_passives"),
    ("F1", "F1_mpsoc"),
    ("F2", "F2_ps_mio"),
    ("F3", "F3_lpddr4"),
    ("F4", "F4_gth_gtr"),
    ("G1", "G1_adrv_digital"),
    ("G2", "G2_adrv_rf"),
    ("H1", "H1_gnss"),
    ("I1", "I1_hmi"),
    ("J1", "J1_storage_m2"),
    ("K1", "K1_mechanical"),
    ("L1", "L1_aux"),
    ("M1", "M1_testpoints"),
    ("N1", "N1_thermal_windows"),
    ("Z0", "Z0_other"),
]

OLD_LABEL_PREFIXES = tuple(
    f"{a}{b}_" for a in "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ" for b in "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
)  # unused; use explicit list
OLD_LABEL_STARTS = (
    "01_", "02_", "03_", "04_", "05_", "06_", "07_", "08_", "09_", "10_", "11_", "12_", "13_", "14_", "49_",
    "A1_", "A2_", "A3_", "B1_", "B2_", "C1_", "C2_", "D1_", "D2_", "E1_", "E2_",
    "F1_", "F2_", "F3_", "F4_", "G1_", "G2_", "H1_", "I1_", "J1_", "K1_", "L1_", "M1_", "N1_", "Z0_",
    "extra_", "thermal_", "n=",
)

IC_LIKE = re.compile(r"^(U|Q|L|D|Y|T|FB|BT|SW)\d")


def log(*a):
    print(*a, flush=True)


def nm(v):
    return pcbnew.ToMM(v)


def mm_vec(x, y):
    return pcbnew.VECTOR2I(pcbnew.FromMM(float(x)), pcbnew.FromMM(float(y)))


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


def load_hmi_sheet_refs():
    if not HMI_SCH.exists():
        return set()
    text = HMI_SCH.read_text(encoding="utf-8", errors="replace")
    refs = set(re.findall(r'\(property "Reference" "([^"]+)"', text))
    out = set()
    for r in refs:
        if r.startswith("#") or re.fullmatch(r"[A-Za-z]+", r):
            continue
        out.add(r)
    return out


def is_thermal_window(fp):
    r = fp.GetReference()
    v = fp.GetValue() or ""
    return r.startswith("TW") or v == "ThermalWindow" or "ThermalWindow" in (fp.GetFPIDAsString() or "")


def sheet_digits(ref):
    m = re.match(r"^[A-Za-z]+(\d{2})", ref)
    return m.group(1) if m else None


def is_ic_like(ref):
    return bool(IC_LIKE.match(ref))


def category_for(ref, fp, hmi_refs):
    if KEEP_MECH_RE.match(ref):
        return None
    if is_thermal_window(fp):
        return "N1"
    if ref.startswith("TP"):
        return "M1"
    if ref in CONN_PRIORITY:
        return "A1"
    if ref in CONN_RF:
        return "A2"
    if ref in CONN_B2B_M2_USD or ref in CONN_DEBUG:
        return "A3"
    if ref.startswith("J"):
        return "A3"
    if ref in hmi_refs or ref.startswith(
        (
            "SW120", "D12", "Q120", "U12", "R128", "R130", "R131", "R132",
            "C128", "C130", "C131", "C132", "L120", "FB120", "BT120", "C120", "R120",
        )
    ) or ref == "D0115":
        return "I1"
    s = sheet_digits(ref)
    if s == "01":
        return "B1" if is_ic_like(ref) else "B2"
    if s == "02":
        return "C1" if is_ic_like(ref) else "C2"
    if s == "03":
        return "D1" if is_ic_like(ref) else "D2"
    if s == "04":
        return "E1" if is_ic_like(ref) else "E2"
    if s == "05":
        return "F1"
    if s == "06":
        return "F2"
    if s == "07":
        return "F3"
    if s == "08":
        return "F4"
    if s == "09":
        return "G1"
    if s == "10":
        return "G2"
    if s == "11":
        return "H1"
    if s == "12":
        return "I1"
    if s == "13":
        return "J1"
    if s == "14":
        return "K1"
    if s == "49":
        return "L1"
    return "Z0"


def sort_key_fp(fp):
    r = fp.GetReference()
    tier = 0 if is_ic_like(r) else (1 if r.startswith(("R", "C")) else 2)
    return (tier, r)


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


def add_label(board, text, x, y, size=2.0):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(text)
    t.SetPosition(mm_vec(x, y))
    t.SetLayer(pcbnew.Dwgs_User)
    try:
        t.SetTextSize(mm_vec(size, size))
    except Exception:
        pass
    try:
        t.SetTextThickness(pcbnew.FromMM(0.25))
    except Exception:
        pass
    board.Add(t)


def remove_old_park_labels(board):
    doomed = []
    for d in list(board.GetDrawings()):
        try:
            if d.GetLayer() != pcbnew.Dwgs_User:
                continue
            if d.GetClass() != "PCB_TEXT":
                continue
            txt = d.GetText() or ""
            if txt.startswith(OLD_LABEL_STARTS):
                doomed.append(d)
        except Exception:
            continue
    for d in doomed:
        board.Delete(d)
    return len(doomed)


def pack_group(fps, origin_x, origin_y, max_h=240.0, gap=1.8):
    placements = []
    sides = {False: [], True: []}
    for fp in fps:
        sides[bool(fp.IsFlipped())].append(fp)
    cur_x = origin_x
    max_x = origin_x
    for flipped in (False, True):
        group = sorted(sides[flipped], key=sort_key_fp)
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
                x += max(col_w, 8.0) + 2.5
                col_w = 0.0
            old = pose(fp)
            fp.SetPosition(mm_vec(x + w / 2.0, y + h / 2.0))
            new = pose(fp)
            if bool(fp.IsFlipped()) != flipped:
                raise RuntimeError(f"flip changed for {fp.GetReference()}")
            placements.append(
                {"ref": fp.GetReference(), "side": side_tag, "old": old, "new": new, "val": fp.GetValue()}
            )
            y += pitch_y
            col_w = max(col_w, pitch_x)
            max_x = max(max_x, x + pitch_x)
        cur_x = max_x + 7.0
        max_x = cur_x
    return max_x, placements


def write_assembly(board, stamp):
    ASM_DIR.mkdir(parents=True, exist_ok=True)
    lines = ["Ref,Val,Package,Side,X_mm,Y_mm,Rot"]
    n = 0
    for f in sorted(board.GetFootprints(), key=lambda x: x.GetReference()):
        if is_thermal_window(f):
            continue
        x, y, fl, ang = pose(f)
        side = "B" if fl else "F"
        lines.append(
            "%s,%s,%s,%s,%s,%s,%s"
            % (f.GetReference(), f.GetValue().replace(",", ";"), f.GetFPIDAsString().replace(",", ";"), side, x, y, ang)
        )
        n += 1
    text = "\n".join(lines) + "\n"
    (ASM_DIR / "fp-positions.csv").write_text(text, encoding="utf-8")
    (ASM_DIR / f"fp-positions-layout2-sort-category-{stamp}.csv").write_text(text, encoding="utf-8")
    return n


def main():
    log("START")
    BAK_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    bak = BAK_DIR / f"pascal-sdr-min-layout2.before-sort-{stamp}.kicad_pcb"
    shutil.copy2(BOARD, bak)
    log("backup", bak, bak.stat().st_size)

    main_mtime_before = MAIN_REF.stat().st_mtime
    main_size_before = MAIN_REF.stat().st_size

    hmi_refs = load_hmi_sheet_refs()
    log("hmi_sheet_refs", len(hmi_refs))

    board = pcbnew.LoadBoard(str(BOARD))
    xmin, ymin, xmax, ymax = board_bbox_from_edge(board)
    log("outline", xmin, ymin, xmax, ymax)
    log("tracks_before", len(list(board.GetTracks())))

    n_lab_rm = remove_old_park_labels(board)
    log("removed_old_labels", n_lab_rm)

    keep_mech = []
    by_cat = defaultdict(list)
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        cat = category_for(ref, fp, hmi_refs)
        if cat is None:
            keep_mech.append(ref)
            continue
        by_cat[cat].append(fp)
    log("categorized", {k: len(v) for k, v in sorted(by_cat.items())})
    log("keep_mech", len(keep_mech), sorted(keep_mech))

    park_x = xmax + 14.0
    park_y0 = ymin - 1.0
    max_h = (ymax - ymin) + 80.0
    park_map = {}
    all_placements = []
    cat_label = dict(CATEGORY_ORDER)

    for key, label in CATEGORY_ORDER:
        fps = by_cat.get(key) or []
        if not fps:
            continue
        log("packing", label, len(fps), "at", park_x)
        add_label(board, label, park_x + 1.0, park_y0 - 5.0, size=2.2)
        add_label(board, f"n={len(fps)}", park_x + 1.0, park_y0 - 2.2, size=1.4)
        max_x, placements = pack_group(fps, park_x, park_y0, max_h=max_h, gap=1.8)
        park_map[key] = {
            "label": label,
            "origin_x": round(park_x, 2),
            "origin_y": round(park_y0, 2),
            "max_x": round(max_x, 2),
            "count": len(placements),
            "refs_sample": [p["ref"] for p in placements[:8]],
        }
        all_placements.extend(placements)
        park_x = max_x + 12.0
        log(f"park {label}: {len(placements)} x0={park_map[key]['origin_x']} max_x={park_map[key]['max_x']}")

    for key, fps in sorted(by_cat.items()):
        if key in cat_label:
            continue
        label = f"extra_{key}"
        log("packing extra", label, len(fps))
        add_label(board, label, park_x + 1.0, park_y0 - 5.0, size=2.0)
        max_x, placements = pack_group(fps, park_x, park_y0, max_h=max_h, gap=1.8)
        park_map[key] = {"label": label, "origin_x": round(park_x, 2), "count": len(placements)}
        all_placements.extend(placements)
        park_x = max_x + 12.0

    log("saving...")
    tmp = BOARD.with_suffix(".kicad_pcb.tmp_sort")
    ok = board.Save(str(tmp))
    log("save_tmp", ok, tmp.stat().st_size if tmp.exists() else None)
    # close board handle before replace
    del board
    if BOARD.exists():
        BOARD.unlink()
    tmp.rename(BOARD)
    log("renamed to", BOARD)

    b2 = pcbnew.LoadBoard(str(BOARD))
    n_trk = len(list(b2.GetTracks()))
    asm_n = write_assembly(b2, stamp)
    xmin2, ymin2, xmax2, ymax2 = board_bbox_from_edge(b2)
    on_board, outside = [], []
    for f in b2.GetFootprints():
        x, y, fl, ang = pose(f)
        if xmin2 - 0.5 <= x <= xmax2 + 0.5 and ymin2 - 0.5 <= y <= ymax2 + 0.5:
            on_board.append(f.GetReference())
        else:
            outside.append(f.GetReference())

    main_untouched = (MAIN_REF.stat().st_mtime == main_mtime_before) and (MAIN_REF.stat().st_size == main_size_before)
    flip_ok = all(p["old"][2] == p["new"][2] for p in all_placements)

    summary = {
        "timestamp_cst": datetime.now().strftime("%Y-%m-%d %H:%M:%S CST"),
        "backup": str(bak),
        "board": str(BOARD),
        "main_untouched": main_untouched,
        "tracks": n_trk,
        "kept_mech": sorted(keep_mech),
        "kept_mech_count": len(keep_mech),
        "parked": len(all_placements),
        "on_board": sorted(on_board),
        "on_board_count": len(on_board),
        "outside_count": len(outside),
        "park_map": park_map,
        "assembly_rows": asm_n,
        "labels_removed": n_lab_rm,
        "flip_ok": flip_ok,
        "hmi_sheet_refs": len(hmi_refs),
    }
    out_json = BAK_DIR / f"layout2_sort_by_category_{stamp}.json"
    out_json.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    log("json", out_json)

    lines = [
        "# layout2: park by functional category for manual place — 2026-10-31",
        "",
        "> **Authority:** Fei t85u — 手摆板按分类摆放，便于手摆",
        "> **时区：** Asia/Shanghai（CST，UTC+8）",
        "> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min-layout2.kicad_pcb`",
        f"> **Backup:** `{bak.as_posix()}`",
        f"> **JSON:** `{out_json.as_posix()}`",
        "> **Reference (untouched):** `pascal-sdr-min.kicad_pcb`",
        "> **Status:** EXECUTED — 本地提交不推送",
        "",
        "## 0. 一句话",
        "",
        "手摆板 layout2 板外元件已按**功能分类**重新分列停放（连接器优先），Dwgs.User 标签+数量；"
        "板上仅 MH/FID；无铜线。便于从右侧按类拖回。",
        "",
        "## 1. Counts",
        "",
        "| 项 | 数量 |",
        "|---|---:|",
        f"| footprints total | {len(list(b2.GetFootprints()))} |",
        f"| parked outside | {len(all_placements)} |",
        f"| on board (MH/FID) | {len(on_board)} |",
        f"| tracks/vias | {n_trk} |",
        f"| old Dwgs labels removed | {n_lab_rm} |",
        f"| assembly rows | {asm_n} |",
        f"| main PCB untouched | {main_untouched} |",
        f"| flip unchanged | {flip_ok} |",
        "",
        "### On-board refs",
        "",
        ", ".join(sorted(on_board)) if on_board else "(none)",
        "",
        "## 2. Category columns (right of outline, L→R)",
        "",
        f"Outline bbox: ({xmin2:.3f}, {ymin2:.3f}) – ({xmax2:.3f}, {ymax2:.3f}) mm",
        "",
        "| Key | Label | Origin X | Count |",
        "|---|---|---:|---:|",
    ]
    for key, label in CATEGORY_ORDER:
        if key not in park_map:
            continue
        m = park_map[key]
        lines.append(f"| {key} | {m['label']} | {m['origin_x']} | {m['count']} |")
    lines += [
        "",
        "每列上方 Dwgs.User 标签 + `n=…`；列内 **F / B 分子列**，**未翻转**器件面；同列内 IC 类优先于阻容。",
        "",
        "### Category meaning",
        "",
        "- **A1** USB-C / Nano-Fit 电源 / 风扇 / AMOLED FPC",
        "- **A2** RF GPPO (ADRV+GNSS)",
        "- **A3** B2B / M.2 / microSD / Tag-Connect",
        "- **B/C/D** 电源入口 / 数字电源 / RF&时钟电源（IC 与阻容分列）",
        "- **E** 时钟树（IC/晶振 vs 阻容）",
        "- **F** MPSoC / MIO / LPDDR / GTH",
        "- **G** ADRV 数字 / ADRV 射频",
        "- **H** GNSS",
        "- **I** HMI（含 12xx 与显示相关 13xx，按 12_hmi 原理图）",
        "- **J** 存储周边（去掉 HMI 后的 13xx）",
        "- **K/L** 结构 / 辅助",
        "- **M** 全部测试点 TP*",
        "- **N** ThermalWindow",
        "",
        "## 3. How to open",
        "",
        "1. 若 Pcbnew 仍开着 layout2：**File → Revert** 或关闭不保存后重开。",
        "2. 打开 `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pro`。",
        "3. 打开 **`pascal-sdr-min-layout2.kicad_pcb`**（手摆板）。",
        "4. 从板右侧 Dwgs 分类列把器件拖回板内；参考板 `pascal-sdr-min.kicad_pcb` 勿改。",
        "",
        "## 4. Assembly",
        "",
        f"- `assembly/fp-positions.csv`",
        f"- `assembly/fp-positions-layout2-sort-category-{stamp}.csv`（{asm_n} rows）",
        "",
        "## 5. Timestamp",
        "",
        f"{stamp} Asia/Shanghai",
        "",
    ]
    DOC.write_text("\n".join(lines) + "\n", encoding="utf-8")
    log("doc", DOC)

    # persist script body
    src = Path(__file__).resolve() if "__file__" in dir() else None
    try:
        this = Path(sys.argv[0]).resolve()
        if this.exists() and this.suffix == ".py":
            shutil.copy2(this, SCRIPT_DST)
            log("script_copied", SCRIPT_DST)
    except Exception as e:
        log("script_copy_skip", e)

    if n_trk != 0:
        raise SystemExit(f"FAIL tracks={n_trk}")
    if not main_untouched:
        raise SystemExit("FAIL main reference board was modified")
    unexpected = sorted(set(on_board) - set(keep_mech))
    if unexpected:
        raise SystemExit(f"FAIL unexpected on-board: {unexpected[:20]}")
    if len(all_placements) < 500:
        raise SystemExit(f"FAIL too few parked={len(all_placements)}")
    if not flip_ok:
        raise SystemExit("FAIL flip changed")

    log("SUMMARY parked", len(all_placements), "on_board", len(on_board), "cats", len(park_map))
    log("OK")


if __name__ == "__main__":
    main()