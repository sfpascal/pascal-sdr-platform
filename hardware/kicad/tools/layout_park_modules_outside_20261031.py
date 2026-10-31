# -*- coding: utf-8 -*-
"""Clear trial copper via sexpr; park non-HMI footprints outside board by module."""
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
HMI_SCH = ROOT / "hardware/kicad/pascal-sdr-min/12_hmi.kicad_sch"
ASM_DIR = ROOT / "hardware/kicad/pascal-sdr-min/assembly"
DOC = ROOT / "docs/specs/layout-park-modules-outside-2026-10-31.md"
BAK_DIR = Path(r"D:/pascal-build/pcb")
OUT_JSON = BAK_DIR / "layout_park_modules_outside_20261031.json"
SCRIPT_COPY = ROOT / "hardware/kicad/tools/layout_park_modules_outside_20261031.py"

HMI_RE = re.compile(
    r"^(SW120\d+|D12\d+|Q120\d+|J120\d+|U12\d+|R128\d+|R130\d+|R131\d+|R132\d+"
    r"|C128\d+|C130\d+|C131\d+|C132\d+|L120\d+|FB120\d+|BT120\d+|D0115)$"
)
KEEP_MECH_RE = re.compile(r"^(MH\d+|FID\d+)$")

MODULE_ORDER = [
    ("01", "01_power_entry"),
    ("02", "02_power_digital"),
    ("03", "03_power_rf_clk"),
    ("04", "04_clocks"),
    ("05", "05_mpsoc"),
    ("06", "06_ps_mio"),
    ("07", "07_lpddr4"),
    ("08", "08_gth_gtr"),
    ("09", "09_adrv_digital"),
    ("10", "10_adrv_rf"),
    ("11", "11_gnss"),
    ("13", "13_storage_m2"),
    ("14", "14_mechanical"),
    ("49", "49_aux"),
    ("TW", "thermal_windows"),
    ("XX", "other"),
]
MODULE_LABEL = dict(MODULE_ORDER)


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


def load_hmi_sheet_refs():
    text = HMI_SCH.read_text(encoding="utf-8", errors="replace")
    refs = set(re.findall(r'\(property "Reference" "([^"]+)"', text))
    out = set()
    for r in refs:
        if r.startswith("#"):
            continue
        if re.fullmatch(r"[A-Za-z]+", r):
            continue
        out.add(r)
    return out


def is_thermal_window(fp):
    r = fp.GetReference()
    v = fp.GetValue() or ""
    return r.startswith("TW") or v == "ThermalWindow" or "ThermalWindow" in (fp.GetFPIDAsString() or "")


def is_keep(ref, fp, hmi_sheet):
    if KEEP_MECH_RE.match(ref):
        return True, "MH_FID"
    if ref in hmi_sheet or HMI_RE.match(ref):
        return True, "HMI"
    return False, ""


def module_key(ref, fp):
    if is_thermal_window(fp):
        return "TW"
    m = re.match(r"^[A-Za-z]+(\d{2})", ref)
    if not m:
        return "XX"
    s = m.group(1)
    if s == "12":
        return "12"
    known = {k for k, _ in MODULE_ORDER}
    return s if s in known else "XX"


def parse_sexpr_top_items(text: str):
    """Split kicad_pcb into preamble + list of top-level item strings (each starting with '(')."""
    start = text.find("(kicad_pcb")
    if start < 0:
        raise RuntimeError("no kicad_pcb")
    # find matching close of root later; walk top-level lists inside root
    i = start
    assert text[i] == "("
    # skip to first content after "(kicad_pcb"
    depth = 0
    items = []
    item_start = None
    n = len(text)
    in_str = False
    escape = False
    root_content_start = None
    j = i
    while j < n:
        ch = text[j]
        if in_str:
            if escape:
                escape = False
            elif ch == "\\":
                escape = True
            elif ch == '"':
                in_str = False
            j += 1
            continue
        if ch == '"':
            in_str = True
            j += 1
            continue
        if ch == "(":
            depth += 1
            if depth == 2:
                item_start = j
            if depth == 1 and root_content_start is None:
                root_content_start = j + len("kicad_pcb")  # not used
            j += 1
            continue
        if ch == ")":
            if depth == 2 and item_start is not None:
                items.append((item_start, j + 1))
                item_start = None
            depth -= 1
            if depth == 0:
                root_end = j + 1
                break
            j += 1
            continue
        j += 1
    else:
        raise RuntimeError("unbalanced sexpr")
    # header = from start of file through end of first token line structure:
    # everything before first top-level item inside root
    first_item = items[0][0] if items else root_end - 1
    header = text[:first_item]
    footer = text[root_end:]  # usually empty / newline after final )
    # Actually footer should be just after root close; keep trailing
    body_items = [text[a:b] for a, b in items]
    # trailing after root
    after = text[root_end:]
    return header, body_items, after, root_end


def strip_copper_sexpr(path: Path):
    text = path.read_text(encoding="utf-8", errors="replace")
    before_seg = len(re.findall(r"\(segment\b", text))
    before_via = len(re.findall(r"\(via\b", text))
    before_arc = len(re.findall(r"\(arc\b", text))
    # careful: footprint-internal via rare; top-level via/segment/arc only
    header, items, after, _ = parse_sexpr_top_items(text)

    kept_items = []
    removed = {"segment": 0, "via": 0, "arc": 0, "filled_polygon": 0, "other": 0}
    for it in items:
        # first token
        m = re.match(r"\(\s*([A-Za-z0-9_]+)", it)
        tok = m.group(1) if m else ""
        if tok in ("segment", "via", "arc"):
            removed[tok] += 1
            continue
        if tok == "zone":
            # strip filled_polygon / fill_polygons children
            new_it, nfill = strip_zone_fills(it)
            removed["filled_polygon"] += nfill
            kept_items.append(new_it)
            continue
        kept_items.append(it)

    # rebuild: header already includes "(kicad_pcb" and version fields up to first item?
    # parse returns header = text[:first_item] which includes "(kicad_pcb\n\t(version...)\n\t"
    # and items are full sexprs; we need to close root.
    # header ends right before first item; after rebuild append items + ")\n" + after_without_extra_paren
    # Original text ended with ")\n" for root. `after` is text after root close.
    # header contains opening (kicad_pcb and early atoms that are ALSO in items?
    # Wait - in KiCad PCB, version/generator/etc are top-level items inside kicad_pcb.
    # So header is just "(kicad_pcb\n  " or with whitespace before first item.
    new_text = header + "".join(kept_items) + ")" + after
    # Fix: original root close was consumed; after is post-root. Good.
    # But header might not have trailing whitespace correctly — use join with newlines
    path.write_text(new_text, encoding="utf-8")
    after_seg = len(re.findall(r"\(segment\b", new_text))
    after_via = len(re.findall(r"\(via\b", new_text))
    # footprint may still contain nothing typically
    return {
        "segments_before": before_seg,
        "vias_before": before_via,
        "arcs_before": before_arc,
        "removed": removed,
        "segments_after": after_seg,
        "vias_after": after_via,
        "bytes": len(new_text),
    }


def strip_zone_fills(zone_text: str):
    """Remove (filled_polygon ...) and (fill_polygons ...) blocks from a zone sexpr."""
    out = []
    i = 0
    n = len(zone_text)
    in_str = False
    escape = False
    removed = 0
    # We walk and skip subtrees whose first symbol is filled_polygon or fill_polygons
    while i < n:
        ch = zone_text[i]
        if in_str:
            out.append(ch)
            if escape:
                escape = False
            elif ch == "\\":
                escape = True
            elif ch == '"':
                in_str = False
            i += 1
            continue
        if ch == '"':
            out.append(ch)
            in_str = True
            i += 1
            continue
        if ch == "(":
            # peek token
            m = re.match(r"\(\s*(filled_polygon|fill_polygons)\b", zone_text[i:])
            if m:
                # skip balanced
                depth = 0
                j = i
                in_s2 = False
                esc2 = False
                while j < n:
                    c2 = zone_text[j]
                    if in_s2:
                        if esc2:
                            esc2 = False
                        elif c2 == "\\":
                            esc2 = True
                        elif c2 == '"':
                            in_s2 = False
                        j += 1
                        continue
                    if c2 == '"':
                        in_s2 = True
                        j += 1
                        continue
                    if c2 == "(":
                        depth += 1
                    elif c2 == ")":
                        depth -= 1
                        if depth == 0:
                            j += 1
                            break
                    j += 1
                removed += 1
                i = j
                continue
        out.append(ch)
        i += 1
    return "".join(out), removed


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
                {
                    "ref": fp.GetReference(),
                    "side": side_tag,
                    "old": old,
                    "new": new,
                    "val": fp.GetValue(),
                }
            )
            y += pitch_y
            col_w = max(col_w, pitch_x)
            max_x = max(max_x, x + pitch_x)
        cur_x = max_x + 6.0
        max_x = cur_x
    return max_x, placements


def write_assembly(board):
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
            % (
                r,
                f.GetValue().replace(",", ";"),
                f.GetFPIDAsString().replace(",", ";"),
                side,
                x,
                y,
                ang,
            )
        )
        n += 1
    text = "\n".join(lines) + "\n"
    (ASM_DIR / "fp-positions.csv").write_text(text, encoding="utf-8")
    (ASM_DIR / "fp-positions-park-modules-outside-20261031.csv").write_text(text, encoding="utf-8")
    return n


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


def main():
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    BAK_DIR.mkdir(parents=True, exist_ok=True)
    bak = BAK_DIR / f"pascal-sdr-min.before-park-modules-{stamp}.kicad_pcb"
    shutil.copy2(BOARD, bak)
    log("backup", bak)

    # Phase 1: sexpr copper clear (no pcbnew delete)
    copper = strip_copper_sexpr(BOARD)
    log("copper_cleared", copper)
    if copper["segments_after"] > 0 or copper["removed"]["via"] == 0 and copper["vias_before"] > 0:
        # vias_after may include footprint vias? usually 0 top-level
        pass
    if copper["segments_after"] != 0:
        raise SystemExit("segments remain after strip")

    hmi_sheet = load_hmi_sheet_refs()
    log("hmi_sheet_refs", len(hmi_sheet))

    board = pcbnew.LoadBoard(str(BOARD))
    xmin, ymin, xmax, ymax = board_bbox_from_edge(board)
    log("outline", xmin, ymin, xmax, ymax)
    tracks_left = len(list(board.GetTracks()))
    log("tracks_after_sexpr_load", tracks_left)

    kept = []
    park_groups = defaultdict(list)
    unsure_kept = []

    for fp in board.GetFootprints():
        ref = fp.GetReference()
        keep, why = is_keep(ref, fp, hmi_sheet)
        if keep:
            kept.append({"ref": ref, "why": why, "pose": pose(fp), "val": fp.GetValue()})
            continue
        key = module_key(ref, fp)
        if key == "12":
            kept.append({"ref": ref, "why": "KEPT_HMI_SHEET12", "pose": pose(fp), "val": fp.GetValue()})
            unsure_kept.append(ref)
            continue
        park_groups[key].append(fp)

    park_x = xmax + 8.0
    park_y0 = ymin
    park_map = {}
    all_placements = []
    max_h = ymax - ymin + 40.0

    for key, label in MODULE_ORDER:
        fps = park_groups.get(key) or []
        if not fps:
            continue
        add_label(board, label, park_x + 2.0, park_y0 - 4.0, size=2.0)
        max_x, placements = pack_group(fps, park_x, park_y0, max_h=max_h, gap=1.5)
        park_map[key] = {
            "label": label,
            "origin_x": round(park_x, 2),
            "origin_y": round(park_y0, 2),
            "max_x": round(max_x, 2),
            "count": len(placements),
        }
        all_placements.extend(placements)
        park_x = max_x + 10.0
        log(f"parked {label}: {len(placements)} x0={park_map[key]['origin_x']}")

    for key, fps in sorted(park_groups.items()):
        if key in MODULE_LABEL:
            continue
        label = f"extra_{key}"
        add_label(board, label, park_x + 2.0, park_y0 - 4.0, size=2.0)
        max_x, placements = pack_group(fps, park_x, park_y0, max_h=max_h, gap=1.5)
        park_map[key] = {
            "label": label,
            "origin_x": round(park_x, 2),
            "origin_y": round(park_y0, 2),
            "max_x": round(max_x, 2),
            "count": len(placements),
        }
        all_placements.extend(placements)
        park_x = max_x + 10.0
        log(f"parked {label}: {len(placements)}")

    tmp = BOARD.with_suffix(".kicad_pcb.tmp_park")
    board.Save(str(tmp))
    tmp.replace(BOARD)
    log("saved", BOARD)

    b2 = pcbnew.LoadBoard(str(BOARD))
    tracks_left2 = len(list(b2.GetTracks()))
    asm_n = write_assembly(b2)

    on_board, outside = [], []
    for f in b2.GetFootprints():
        x, y, fl, ang = pose(f)
        if xmin - 0.5 <= x <= xmax + 0.5 and ymin - 0.5 <= y <= ymax + 0.5:
            on_board.append(f.GetReference())
        else:
            outside.append(f.GetReference())

    summary = {
        "timestamp_cst": datetime.now().strftime("%Y-%m-%d %H:%M:%S CST"),
        "backup": str(bak),
        "outline": {"xmin": xmin, "ymin": ymin, "xmax": xmax, "ymax": ymax},
        "copper_cleared": copper,
        "tracks_left": tracks_left2,
        "kept": kept,
        "kept_count": len(kept),
        "unsure_kept": unsure_kept,
        "parked_count": len(all_placements),
        "park_map": park_map,
        "on_board_count": len(on_board),
        "outside_count": len(outside),
        "assembly_rows": asm_n,
    }
    OUT_JSON.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    log("json", OUT_JSON)
    log("tracks_left", tracks_left2, "kept", len(kept), "parked", len(all_placements), "on_board", len(on_board))

    lines = [
        "# 模块外置 + 清试布铜 — 2026-10-31",
        "",
        "> **Authority:** Fei t82u — 清已布线；非 HMI 按模块移到板外；人机交互元件不动",
        "> **时区：** Asia/Shanghai（CST，UTC+8）",
        "> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`",
        f"> **Backup:** `{bak.as_posix()}`",
        f"> **JSON:** `{OUT_JSON.as_posix()}`",
        "> **Status:** EXECUTED — 本地提交不推送；未开 P0；HMI/MH/FID 未动",
        "",
        "## 0. 一句话",
        "",
        "已删除全部 trial tracks/vias（zones 去 fill）；非人机交互器件按原理图模块分列停到板框右侧；"
        "HMI + MH/FID 留在原位，便于人工整体重摆。",
        "",
        "## 1. Copper cleared",
        "",
        "| 项 | 数量 |",
        "|---|---:|",
        f"| segments before | {copper['segments_before']} |",
        f"| vias before | {copper['vias_before']} |",
        f"| arcs before | {copper['arcs_before']} |",
        f"| segments removed | {copper['removed']['segment']} |",
        f"| vias removed | {copper['removed']['via']} |",
        f"| arcs removed | {copper['removed']['arc']} |",
        f"| zone filled_polygon removed | {copper['removed']['filled_polygon']} |",
        f"| segments after | {copper['segments_after']} |",
        f"| tracks left (pcbnew verify) | {tracks_left2} |",
        "",
        "## 2. HMI / mech kept on board",
        "",
        f"- kept total: **{len(kept)}**",
        f"- on-board footprints (bbox): **{len(on_board)}**",
        f"- parked outside: **{len(all_placements)}**",
        "",
        "### KEPT list",
        "",
        "| Ref | Why | Side | X | Y | Value |",
        "|---|---|---|---:|---:|---|",
    ]
    for k in sorted(kept, key=lambda z: z["ref"]):
        x, y, fl, ang = k["pose"]
        lines.append(
            f"| {k['ref']} | {k['why']} | {'B' if fl else 'F'} | {x} | {y} | {k['val']} |"
        )
    if unsure_kept:
        lines += ["", "### KEPT_HMI (sheet12 fallback)", "", ", ".join(unsure_kept), ""]
    lines += [
        "",
        "## 3. Module park map (right of outline)",
        "",
        f"Outline bbox: ({xmin:.3f}, {ymin:.3f}) – ({xmax:.3f}, {ymax:.3f}) mm",
        "",
        "| Module | Label | Origin X | Count |",
        "|---|---|---:|---:|",
    ]
    for key, label in MODULE_ORDER:
        if key not in park_map:
            continue
        m = park_map[key]
        lines.append(f"| {key} | {m['label']} | {m['origin_x']} | {m['count']} |")
    for key, m in park_map.items():
        if key in MODULE_LABEL:
            continue
        lines.append(f"| {key} | {m['label']} | {m['origin_x']} | {m['count']} |")
    lines += [
        "",
        "Dwgs.User 标签在每列上方。同模块内 F/B 分子列，**未翻转**器件面。",
        "",
        "## 4. Assembly",
        "",
        f"- `assembly/fp-positions.csv` + `fp-positions-park-modules-outside-20261031.csv`（{asm_n} rows）",
        "",
        "## 5. 约束 / 下一步",
        "",
        "- 未推送；未开 P0 布线。",
        "- **请 Reload Pcbnew**，按模块列把器件拖回板内做整体布局；HMI 已锁位勿动。",
        "- 板边 ≥1.5 mm 屏蔽带在重摆时继续遵守。",
        "",
    ]
    DOC.write_text("\n".join(lines) + "\n", encoding="utf-8")
    log("doc", DOC)

    SCRIPT_COPY.parent.mkdir(parents=True, exist_ok=True)
    try:
        shutil.copy2(Path(__file__).resolve(), SCRIPT_COPY)
    except Exception as e:
        log("script copy", e)

    if tracks_left2 != 0:
        raise SystemExit(f"FAIL tracks_left={tracks_left2}")
    if len(all_placements) < 500:
        raise SystemExit(f"FAIL too few parked={len(all_placements)}")
    log("OK")


if __name__ == "__main__":
    main()
