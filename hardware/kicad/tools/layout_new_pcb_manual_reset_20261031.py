# -*- coding: utf-8 -*-
"""Restore main PCB to b6e7be9; add layout2 board with footprints parked for manual place."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import uuid
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import pcbnew

ROOT = Path(r"C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform")
PROJ = ROOT / "hardware/kicad/pascal-sdr-min"
MAIN_PCB = PROJ / "pascal-sdr-min.kicad_pcb"
LAYOUT2_NAME = "pascal-sdr-min-layout2"
LAYOUT2_PCB = PROJ / f"{LAYOUT2_NAME}.kicad_pcb"
PRO_PATH = PROJ / "pascal-sdr-min.kicad_pro"
BAK_DIR = Path(r"D:/pascal-build/pcb")
DOC = ROOT / "docs/specs/layout-new-pcb-manual-reset-2026-10-31.md"
SCRIPT_DST = ROOT / "hardware/kicad/tools/layout_new_pcb_manual_reset_20261031.py"
COMMIT_REF = "b6e7be9"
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
    ("12", "12_hmi"),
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


def is_thermal_window(fp):
    r = fp.GetReference()
    v = fp.GetValue() or ""
    return r.startswith("TW") or v == "ThermalWindow" or "ThermalWindow" in (fp.GetFPIDAsString() or "")


def module_key(ref, fp):
    if is_thermal_window(fp):
        return "TW"
    m = re.match(r"^[A-Za-z]+(\d{2})", ref)
    if not m:
        return "XX"
    s = m.group(1)
    known = {k for k, _ in MODULE_ORDER}
    return s if s in known else "XX"


def parse_sexpr_top_items(text: str):
    start = text.find("(kicad_pcb")
    if start < 0:
        raise RuntimeError("no kicad_pcb")
    i = start
    depth = 0
    items = []
    item_start = None
    n = len(text)
    in_str = False
    escape = False
    j = i
    root_end = None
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
    if root_end is None:
        raise RuntimeError("unbalanced sexpr")
    first_item = items[0][0] if items else root_end - 1
    header = text[:first_item]
    body_items = [text[a:b] for a, b in items]
    after = text[root_end:]
    return header, body_items, after, root_end


def strip_zone_fills(zone_text: str):
    out = []
    i = 0
    n = len(zone_text)
    in_str = False
    escape = False
    removed = 0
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
            m = re.match(r"\(\s*(filled_polygon|fill_polygons)\b", zone_text[i:])
            if m:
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


def strip_copper_sexpr(path: Path):
    text = path.read_text(encoding="utf-8", errors="replace")
    before_seg = len(re.findall(r"\(segment\b", text))
    before_via = len(re.findall(r"\(via\b", text))
    before_arc = len(re.findall(r"\(arc\b", text))
    header, items, after, _ = parse_sexpr_top_items(text)
    kept_items = []
    removed = {"segment": 0, "via": 0, "arc": 0, "filled_polygon": 0}
    for it in items:
        m = re.match(r"\(\s*([A-Za-z0-9_]+)", it)
        tok = m.group(1) if m else ""
        if tok in ("segment", "via", "arc"):
            removed[tok] += 1
            continue
        if tok == "zone":
            new_it, nfill = strip_zone_fills(it)
            removed["filled_polygon"] += nfill
            kept_items.append(new_it)
            continue
        kept_items.append(it)
    new_text = header + "".join(kept_items) + ")" + after
    path.write_text(new_text, encoding="utf-8")
    return {
        "segments_before": before_seg,
        "vias_before": before_via,
        "arcs_before": before_arc,
        "removed": removed,
        "segments_after": len(re.findall(r"\(segment\b", new_text)),
        "vias_after": len(re.findall(r"\(via\b", new_text)),
        "bytes": len(new_text),
    }


def board_bbox_mm(board):
    xs, ys = [], []
    for d in board.GetDrawings():
        if d.GetLayer() != pcbnew.Edge_Cuts:
            continue
        try:
            if hasattr(d, "GetStart"):
                s, e = d.GetStart(), d.GetEnd()
                xs += [nm(s.x), nm(e.x)]
                ys += [nm(s.y), nm(e.y)]
        except Exception:
            pass
    if not xs:
        box = board.GetBoardEdgesBoundingBox()
        return nm(box.GetLeft()), nm(box.GetBottom()), nm(box.GetRight()), nm(box.GetTop())
    return min(xs), max(ys), max(xs), min(ys)


def add_label(board, text, x, y, size=1.6):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(text)
    t.SetPosition(pcbnew.VECTOR2I_MM(x, y))
    t.SetLayer(pcbnew.Dwgs_User)
    try:
        t.SetTextSize(pcbnew.VECTOR2I_MM(size, size))
    except Exception:
        pass
    board.Add(t)


def park_footprints(board):
    xmin, ymax, xmax, ymin = board_bbox_mm(board)
    # KiCad Y grows down; ymin is top (smaller Y), ymax bottom
    top, bottom, left, right = ymin, ymax, xmin, xmax
    log(f"board outline mm: L={left:.2f} R={right:.2f} T={top:.2f} B={bottom:.2f}")

    keep = []
    by_mod = defaultdict(list)
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        if KEEP_MECH_RE.match(ref):
            keep.append(ref)
            continue
        by_mod[module_key(ref, fp)].append(fp)

    park_x0 = right + 12.0
    col_gap = 28.0
    row_gap = 1.2
    y_cursor_top = top - 2.0
    stats = {"kept_mech": keep, "parked": 0, "columns": {}}

    for mi, (mkey, label) in enumerate(MODULE_ORDER):
        fps = by_mod.get(mkey, [])
        if not fps:
            continue
        fps.sort(key=lambda f: f.GetReference())
        col_x = park_x0 + mi * col_gap
        add_label(board, label, col_x, y_cursor_top - 3.0, size=1.4)
        y = y_cursor_top
        for fp in fps:
            w, h = body_wh(fp)
            # place center; keep existing flip/orientation (no flip change)
            y += h / 2.0 + row_gap
            fp.SetPosition(pcbnew.VECTOR2I_MM(col_x, y))
            y += h / 2.0
            stats["parked"] += 1
        stats["columns"][label] = len(fps)
        log(f"  park {label}: {len(fps)} @ x={col_x:.1f}")

    # leftover keys
    for k, fps in by_mod.items():
        if k in MODULE_LABEL:
            continue
        # already handled via MODULE_ORDER keys
        pass

    return stats


def git_show_pcb(ref: str, dest: Path):
    data = subprocess.check_output(
        ["git", "show", f"{ref}:hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb"],
        cwd=str(ROOT),
    )
    dest.write_bytes(data)
    return len(data)


def register_board_in_pro(pro_path: Path, board_stem: str):
    text = pro_path.read_text(encoding="utf-8")
    data = json.loads(text)
    boards = data.get("boards") or []
    # KiCad format: list of [uuid, name]
    existing_names = set()
    for b in boards:
        if isinstance(b, list) and len(b) >= 2:
            existing_names.add(b[1])
        elif isinstance(b, str):
            existing_names.add(b)
    if board_stem in existing_names:
        log(f"boards already has {board_stem}")
        return False
    boards.append([str(uuid.uuid4()), board_stem])
    data["boards"] = boards
    pro_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    log(f"registered board in .kicad_pro: {board_stem}")
    return True


def verify_pcb_matches_ref(path: Path, ref: str):
    blob = subprocess.check_output(
        ["git", "hash-object", str(path)],
        cwd=str(ROOT),
    ).decode().strip()
    want = subprocess.check_output(
        ["git", "rev-parse", f"{ref}:hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb"],
        cwd=str(ROOT),
    ).decode().strip()
    return blob == want, blob, want


def main():
    BAK_DIR.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    bak = BAK_DIR / f"pascal-sdr-min.before-manual-reset-{ts}.kicad_pcb"
    shutil.copy2(MAIN_PCB, bak)
    log(f"backup HEAD pcb -> {bak} ({bak.stat().st_size} bytes)")

    # Extract b6e7be9 to temp and to layout2 source
    tmp_ref = BAK_DIR / f"pascal-sdr-min.from-{COMMIT_REF}-{ts}.kicad_pcb"
    nbytes = git_show_pcb(COMMIT_REF, tmp_ref)
    log(f"extracted {COMMIT_REF} pcb -> {tmp_ref} ({nbytes} bytes)")

    # Restore main PCB from b6e7be9
    shutil.copy2(tmp_ref, MAIN_PCB)
    ok, blob, want = verify_pcb_matches_ref(MAIN_PCB, COMMIT_REF)
    log(f"main PCB restored: match={ok} blob={blob[:12]} want={want[:12]}")
    if not ok:
        raise SystemExit("main PCB hash mismatch vs b6e7be9")

    # Create layout2 from same b6e7be9 content
    shutil.copy2(tmp_ref, LAYOUT2_PCB)
    log(f"created {LAYOUT2_PCB.name} from {COMMIT_REF}")

    copper = strip_copper_sexpr(LAYOUT2_PCB)
    log(f"copper strip: {copper}")

    board = pcbnew.LoadBoard(str(LAYOUT2_PCB))
    n_fp_before = len(list(board.GetFootprints()))
    stats = park_footprints(board)
    pcbnew.SaveBoard(str(LAYOUT2_PCB), board)
    board2 = pcbnew.LoadBoard(str(LAYOUT2_PCB))
    n_fp = len(list(board2.GetFootprints()))
    n_trk = len(list(board2.Tracks()))
    # vias included in tracks in some APIs; also count explicitly
    n_via = 0
    for t in board2.Tracks():
        if t.GetClass() == "PCB_VIA" or (hasattr(t, "Type") and "VIA" in str(t.GetClass())):
            n_via += 1
    on_board = []
    xmin, ymax, xmax, ymin = board_bbox_mm(board2)
    for fp in board2.GetFootprints():
        x, y, fl, rot = pose(fp)
        if xmin - 0.5 <= x <= xmax + 0.5 and ymin - 0.5 <= y <= ymax + 0.5:
            on_board.append(fp.GetReference())

    register_board_in_pro(PRO_PATH, LAYOUT2_NAME)

    memo = f"""# Layout: new PCB for manual reset (2026-10-31)

## Intent
Fei asked to roll the PCB back to **{COMMIT_REF}**, add a **new** PCB file in the KiCad project, and export footprints into it for **manual re-placement** (人工重设置).

## What changed
| Item | Result |
|------|--------|
| Backup (pre-change HEAD) | `{bak}` |
| Main board `pascal-sdr-min.kicad_pcb` | Restored to git blob **{COMMIT_REF}** (hash match={ok}) |
| New board | `{LAYOUT2_PCB.name}` |
| Project register | `pascal-sdr-min.kicad_pro` → `boards` includes `{LAYOUT2_NAME}` |
| Schematic | Untouched (no sch diff since {COMMIT_REF}) |

## New board content
- Source: same component set / stackup / outline / netclasses / zones(outline) as **{COMMIT_REF}**
- Copper cleared: segments/vias/arcs removed; zone **fills** stripped (zone outlines kept unfilled)
  - removed: {json.dumps(copper.get("removed"), ensure_ascii=False)}
- Footprints: **{n_fp}** total (from {COMMIT_REF} board = schematic set at that commit)
- Parked outside board (right of outline, by module columns): **{stats["parked"]}**
- Left on board (MH/FID structural): **{len(stats["kept_mech"])}** → {", ".join(sorted(stats["kept_mech"])[:20])}{"…" if len(stats["kept_mech"])>20 else ""}
- Tracks after clear: **{n_trk}** (should be 0)

## How to open & place (Fei)
1. If Pcbnew still has the old file open: **File → Revert** / close without saving, or close KiCad and reopen the project.
2. Open project `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pro`.
3. For the **archived reference** (b6e7be9 placement+copper): open `pascal-sdr-min.kicad_pcb`.
4. For **manual re-layout**: open `{LAYOUT2_PCB.name}` (also listed under project boards as `{LAYOUT2_NAME}`).
5. Drag footprints from the right-side Dwgs module columns back onto the board.
6. Optional: Tools → Update PCB from Schematic if you later change the sch (none pending at this commit).

## Notes
- Local commit only; **do not push** until Fei asks.
- Later park/clean commits (b1b8c29, eba1573) remain in git history; only the main `.kicad_pcb` file content was reverted to {COMMIT_REF}.
- Timestamp: {ts} (Asia/Shanghai / box-local)
"""
    DOC.write_text(memo, encoding="utf-8")
    log(f"wrote memo {DOC}")

    summary = {
        "backup": str(bak),
        "main_restored_to": COMMIT_REF,
        "main_hash_match": ok,
        "layout2": str(LAYOUT2_PCB),
        "footprints": n_fp,
        "parked": stats["parked"],
        "kept_mech": stats["kept_mech"],
        "on_board_after": sorted(on_board),
        "tracks": n_trk,
        "copper": copper,
        "columns": stats["columns"],
    }
    out_json = BAK_DIR / f"layout_new_pcb_manual_reset_{ts}.json"
    out_json.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    log(json.dumps(summary, indent=2, ensure_ascii=False))
    log("DONE")


if __name__ == "__main__":
    # ensure this file exists as __file__ when saved
    main()
