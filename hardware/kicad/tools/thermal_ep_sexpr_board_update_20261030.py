# -*- coding: utf-8 -*-
"""Sexpr-safe PCB update: inject ThermalBack pads/vias; remap forked FPs."""
from __future__ import annotations

import json
import math
import re
import shutil
import sys
import uuid
from datetime import datetime
from pathlib import Path

import pcbnew

ROOT = Path(r"C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform")
PRETTY = ROOT / "hardware/kicad/lib/pascal.pretty"
BOARD = ROOT / "hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb"
BAK_DIR = Path(r"D:/pascal-build/pcb")
REPO_BAK = ROOT / "hardware/kicad/pascal-sdr-min/_bak"
DOC = ROOT / "docs/specs/thermal-ep-backside-window-audit-2026-10-30.md"
OUT_JSON = BAK_DIR / "thermal_ep_backside_window_audit_20261030.json"
TOOLS = ROOT / "hardware/kicad/tools"
NS = uuid.UUID("a1b2c3d4-e5f6-7890-abcd-ef1234567890")

SOFT = re.compile(r"^(TP|C|R|D|FB)\d")
HMI = re.compile(
    r"^(J120\d+|SW120\d+|D12\d+|Q120\d+|R130\d+|R131\d+|R132\d+|C130\d+|C132\d+|BT\d+|LED\d+|D0115)$"
)
PROTECTED = re.compile(
    r"^(U0501|U0701|U0901|U0101|U0102|R0110|J0101|J0102|J0103|J0104|J0601|J110[1-8]|"
    r"J100[1-6]|J1201|J1202|J1301|J1302|J1303|MH\d+|FID\d+|SW\d+|BT\d+|Y0402|T0401|"
    r"TP096[2-5]|TP0463|Q120\d+|D12\d+|LED\d+)$"
)

PASCAL_PATCH = [
    "TI_RGZ0048B_VQFN-48-1EP_7x7mm_P0.5mm_EP4.1x4.1mm",
    "TI_SIL0008C_MicroSiP-8-1EP_2.8x3mm_P0.65mm_EP1.1x1.9mm_SMD",
    "TI_DRV0006A_WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm",
    "TI_RNQ0040A_WQFN-40-1EP_6x4mm_P0.4mm_EP4.7x2.7mm",
    "TI_RKS0020A_VQFN-20-1EP_2.5x4.5mm_P0.5mm_EP1x3mm",
    "onsemi_485DB_QFN-20-1EP_5x5mm_P0.65mm_EP3.3x3.3mm",
    "Microchip_32QFN-5x5B_QFN-32-1EP_5x5mm_P0.5mm_EP3.3x3.3mm",
    "Renesas_NLG24P1_VFQFPN-24-1EP_4x4mm_P0.5mm_EP2.45x2.45mm",
    "SGMicro_TQFN-16-1EP_3x3mm_P0.5mm_EP1.7x1.7mm",
    "Vishay_PowerPAK_8x8L_Dual",
    "MPS_MPM3860_QFN-24_4x6mm",
]

# old board lib:name -> pascal fork name
FORK_MAP = {
    "Package_DFN_QFN:DFN-8-1EP_3x3mm_P0.5mm_EP1.65x2.38mm": "DFN-8-1EP_3x3mm_P0.5mm_EP1.65x2.38mm_ThermalBack",
    "Package_DFN_QFN:VQFN-16-1EP_3x3mm_P0.5mm_EP1.6x1.6mm": "VQFN-16-1EP_3x3mm_P0.5mm_EP1.6x1.6mm_ThermalBack",
    "Package_DFN_QFN:QFN-48-1EP_7x7mm_P0.5mm_EP5.6x5.6mm": "QFN-48-1EP_7x7mm_P0.5mm_EP5.6x5.6mm_ThermalBack",
    "Package_DFN_QFN:Texas_REF0038A_WQFN-38-2EP_6x4mm_P0.4": "Texas_REF0038A_WQFN-38-2EP_6x4mm_P0.4_ThermalBack",
    "Package_CSP:LFCSP-72-1EP_10x10mm_P0.5mm_EP5.3x5.3mm": "LFCSP-72-1EP_10x10mm_P0.5mm_EP5.3x5.3mm_ThermalBack",
    "Package_SON:Texas_DSG0008A_WSON-8-1EP_2x2mm_P0.5mm_EP0.9x1.6mm_ThermalVias": "Texas_DSG0008A_WSON-8-1EP_2x2mm_EP0.9x1.6mm_ThermalBack",
}

MIN_EP_AREA = 1.15


def uid(s):
    return str(uuid.uuid5(NS, s))


def nm(v):
    return pcbnew.ToMM(v)


def is_soft(r):
    return bool(SOFT.match(r))


def is_locked(r):
    return bool(PROTECTED.match(r)) or bool(HMI.match(r))


def extract_top_forms(text, start_idx=0):
    """Extract top-level s-expr forms from text starting at depth related to footprints."""
    forms = []
    i = start_idx
    n = len(text)
    while i < n:
        if text[i] == "(":
            depth = 0
            j = i
            while j < n:
                if text[j] == "(":
                    depth += 1
                elif text[j] == ")":
                    depth -= 1
                    if depth == 0:
                        forms.append((i, j + 1, text[i : j + 1]))
                        i = j
                        break
                j += 1
        i += 1
    return forms


def extract_pads(block: str):
    pads = []
    i = 0
    while i < len(block):
        if block.startswith("(pad ", i):
            depth = 0
            j = i
            while j < len(block):
                if block[j] == "(":
                    depth += 1
                elif block[j] == ")":
                    depth -= 1
                    if depth == 0:
                        pads.append(block[i : j + 1])
                        i = j
                        break
                j += 1
        i += 1
    return pads


def pad_name(pad: str) -> str:
    m = re.match(r'\(pad\s+"([^"]*)"', pad)
    return m.group(1) if m else ""


def lib_thermal_pads(fp_name: str):
    """Pads from library that are ThermalBack additions (heatsink B.Cu or thru)."""
    path = PRETTY / f"{fp_name}.kicad_mod"
    t = path.read_text(encoding="utf-8")
    out = []
    for pad in extract_pads(t):
        if "pad_prop_heatsink" not in pad:
            continue
        # include B.Cu smd and thru_hole
        if "thru_hole" in pad or "B.Cu" in pad:
            out.append(pad)
    return out


def find_footprint_blocks(pcb_text: str):
    """Return list of (start, end, block, fp_id, ref)."""
    results = []
    i = 0
    while True:
        idx = pcb_text.find("\n\t(footprint ", i)
        if idx < 0:
            break
        # parse balanced
        start = idx + 2  # skip \n\t → at '('
        depth = 0
        j = start
        while j < len(pcb_text):
            if pcb_text[j] == "(":
                depth += 1
            elif pcb_text[j] == ")":
                depth -= 1
                if depth == 0:
                    block = pcb_text[start : j + 1]
                    m = re.match(r'\s*\(footprint\s+"([^"]+)"', block)
                    fp_id = m.group(1) if m else ""
                    rm = re.search(r'\(property\s+"Reference"\s+"([^"]+)"', block)
                    ref = rm.group(1) if rm else ""
                    results.append((start, j + 1, block, fp_id, ref))
                    i = j + 1
                    break
            j += 1
        else:
            break
    return results


def existing_ep_net_lines(block: str, pname: str):
    """Find (net N "NAME") from an existing pad with this number on F.Cu/B.Cu component."""
    for pad in extract_pads(block):
        if pad_name(pad) != pname:
            continue
        if "thru_hole" in pad:
            continue
        m = re.search(r'\(net\s+(\d+)\s+"([^"]*)"\)', pad)
        if m:
            return m.group(0), m.group(1), m.group(2)
    return None, None, None


def adapt_pad_for_board(pad: str, ref: str, net_line: str | None) -> str:
    """Re-uuid pad and attach net if provided; normalize indentation to board style (tabs)."""
    # fresh uuid
    new_u = uid(f"{ref}:{pad[:80]}:{net_line}")
    if "(uuid " in pad:
        pad = re.sub(r'\(uuid\s+"[^"]+"\)', f'(uuid "{new_u}")', pad, count=1)
    else:
        pad = pad.rstrip()
        if pad.endswith(")"):
            pad = pad[:-1] + f'\n\t\t(uuid "{new_u}")\n\t)'
    if net_line and "(net " not in pad:
        # insert net after layers or after drill
        if "(layers " in pad:
            pad = re.sub(
                r'(\(layers\s+[^)]+\))',
                r'\1\n\t\t' + net_line,
                pad,
                count=1,
            )
        else:
            pad = pad.replace(
                "(property pad_prop_heatsink)",
                "(property pad_prop_heatsink)\n\t\t" + net_line,
                1,
            )
    # board footprints use tab indent with 2 levels for pad content
    return pad


def inject_into_block(block: str, fp_short: str, ref: str) -> tuple[str, int]:
    thermal = lib_thermal_pads(fp_short)
    if not thermal:
        return block, 0
    # skip if already has ThermalBack marker or many heatsink vias
    if "ThermalBack injected" in block or (
        block.count("pad_prop_heatsink") >= len(thermal) and "B.Mask" in block
    ):
        return block, 0
    added = 0
    pieces = []
    for pad in thermal:
        pname = pad_name(pad)
        net_line, _, _ = existing_ep_net_lines(block, pname)
        # avoid dup: if identical at-position thru already present
        am = re.search(r'\(at\s+([-\d.]+)\s+([-\d.]+)', pad)
        if am and "thru_hole" in pad:
            at_pat = f'(at {am.group(1)} {am.group(2)}'
            # count existing thru at same place
            if block.count(at_pat) >= 1 and "thru_hole" in block[max(0, block.find(at_pat) - 30) : block.find(at_pat) + 80]:
                # crude skip if thru already
                if f'thru_hole circle\n\t\t(at {am.group(1)} {am.group(2)}' in block or f'thru_hole circle\n\t\t\t(at {am.group(1)} {am.group(2)}' in block:
                    continue
        ap = adapt_pad_for_board(pad, ref, net_line)
        # indent as board pad (one tab for (pad)
        if not ap.startswith("\t"):
            ap = "\t" + ap
        # board uses two-tab inside footprint for pads typically "\t\t(pad"
        if ap.startswith("\t(pad"):
            ap = "\t" + ap
        pieces.append(ap)
        added += 1
    if not pieces:
        return block, 0
    insert = "\n" + "\n".join(pieces) + "\n"
    # insert before (embedded_fonts or (model or final )
    m = re.search(r"\n\t\t\(embedded_fonts|\n\t\t\(model |\n\t\)\s*$", block)
    if m:
        block = block[: m.start()] + insert + block[m.start() :]
    else:
        # before last paren
        last = block.rfind(")")
        block = block[:last] + insert + block[last:]
    # update descr tag
    if "ThermalBack" not in block:
        block = re.sub(
            r'\(descr\s+"([^"]*)"\)',
            lambda mm: f'(descr "{mm.group(1)} | ThermalBack injected")',
            block,
            count=1,
        )
    return block, added


def update_pcb_sexpr(pcb_path: Path):
    text = pcb_path.read_text(encoding="utf-8")
    blocks = find_footprint_blocks(text)
    # process from end so indices stay valid
    total_added = 0
    remapped = 0
    log = []
    for start, end, block, fp_id, ref in reversed(blocks):
        new_block = block
        fp_short = fp_id.split(":", 1)[-1]
        # fork remap
        mapped = None
        for old, new_name in FORK_MAP.items():
            if fp_id == old or fp_id.startswith(old):
                mapped = new_name
                break
        if mapped:
            new_block = new_block.replace(
                f'(footprint "{fp_id}"',
                f'(footprint "pascal:{mapped}"',
                1,
            )
            fp_short = mapped
            remapped += 1
            log.append(f"{ref}: remap -> pascal:{mapped}")
        # inject for pascal patched or forked
        if fp_short in PASCAL_PATCH or fp_short.endswith("_ThermalBack") or any(
            fp_short == v for v in FORK_MAP.values()
        ):
            # ensure lib file exists
            if not (PRETTY / f"{fp_short}.kicad_mod").exists():
                log.append(f"{ref}: missing lib {fp_short}")
            else:
                new_block, n = inject_into_block(new_block, fp_short, ref)
                if n:
                    total_added += n
                    log.append(f"{ref}: injected {n} thermal pads/vias")
        if new_block != block:
            text = text[:start] + new_block + text[end:]
    pcb_path.write_text(text, encoding="utf-8", newline="\n")
    return total_added, remapped, log


def body_box(fp):
    bb = fp.GetBoundingBox(False, False)
    return nm(bb.GetLeft()), nm(bb.GetTop()), nm(bb.GetRight()), nm(bb.GetBottom())


def hit(a, c, gap=0.0):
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


def pad_bbox_mm(p):
    bb = p.GetBoundingBox()
    return (
        nm(bb.GetLeft()),
        nm(bb.GetTop()),
        nm(bb.GetRight()),
        nm(bb.GetBottom()),
        nm(bb.GetWidth()),
        nm(bb.GetHeight()),
    )


def find_ep_pads_board(fp):
    fn = fp.GetFPIDAsString()
    by_num = {}
    for p in fp.Pads():
        if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
            continue
        if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
            continue
        num = p.GetNumber()
        comp = pcbnew.B_Cu if fp.IsFlipped() else pcbnew.F_Cu
        if not p.IsOnLayer(comp):
            continue
        l, t, r, b, w, h = pad_bbox_mm(p)
        area = w * h
        if area < MIN_EP_AREA:
            continue
        if min(w, h) < 0.35 and max(w, h) / max(min(w, h), 1e-6) > 5:
            continue
        if "PowerPAK" in fn and num not in ("5", "6"):
            continue
        if "MPM3860" in fn and num not in ("7", "9"):
            continue
        if any(x in fn for x in ("RPU0010", "RPY0014", "RPW0010")):
            continue
        prev = by_num.get(num)
        if prev is None or area > prev[0]:
            by_num[num] = (area, p)
    items = sorted(by_num.values(), key=lambda x: -x[0])
    if not items:
        return []
    maxa = items[0][0]
    out = []
    for area, p in items:
        if area < max(MIN_EP_AREA, maxa * 0.55):
            break
        out.append(p)
    return out


def audit_board(board):
    rows = []
    keys = (
        "TPS", "MPM", "NCV", "ADM", "ADP", "SQJ", "TVS", "SGM", "USB3320",
        "AD95", "9FGV", "TUSB", "HD3SS", "TMP1075",
    )
    for fp in board.GetFootprints():
        r = fp.GetReference()
        if not r.startswith(("U", "Q", "D")):
            continue
        if not any(k in fp.GetValue().upper() for k in keys):
            continue
        for ep in find_ep_pads_board(fp):
            l, t, rgt, b, w, h = pad_bbox_mm(ep)
            net = ep.GetNetname() if ep.GetNet() else ""
            side = "B" if fp.IsFlipped() else "F"
            opp = pcbnew.F_Cu if side == "B" else pcbnew.B_Cu
            window_back = side == "F"
            via_same = 0
            via_n = 0
            for p in fp.Pads():
                if p.GetNumber() == ep.GetNumber() and p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
                    via_n += 1
                    via_same += 1
            for tr in board.Tracks():
                if not isinstance(tr, pcbnew.PCB_VIA):
                    continue
                vx, vy = nm(tr.GetX()), nm(tr.GetY())
                if l - 0.05 <= vx <= rgt + 0.05 and t - 0.05 <= vy <= b + 0.05:
                    via_n += 1
                    if (tr.GetNetname() if tr.GetNet() else "") == net:
                        via_same += 1
            same = False
            mask = False
            for p2 in fp.Pads():
                if p2.GetNumber() != ep.GetNumber():
                    continue
                if p2.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
                    continue
                if not p2.IsOnLayer(opp):
                    continue
                l2, t2, r2, b2, w2, h2 = pad_bbox_mm(p2)
                if abs(w2 - w) <= 0.5 and abs(h2 - h) <= 0.5:
                    same = True
                    ml = pcbnew.F_Mask if opp == pcbnew.F_Cu else pcbnew.B_Mask
                    mask = p2.IsOnLayer(ml)
            parts = []
            for fp2 in board.GetFootprints():
                if fp2.GetReference() == r:
                    continue
                if fp2.IsFlipped() != window_back:
                    continue
                if hit(body_box(fp2), (l, t, rgt, b), 0.05):
                    parts.append(fp2.GetReference())
            fails = []
            if not same:
                fails.append("no_opp_same_size_pad")
            if not mask:
                fails.append("no_mask_open")
            if via_same < 2:
                fails.append("vias<2")
            if parts:
                fails.append("parts_on_window")
            rows.append(
                {
                    "ref": r,
                    "side": side,
                    "value": fp.GetValue(),
                    "footprint": fp.GetFPIDAsString(),
                    "ep_pad": ep.GetNumber(),
                    "ep_net": net,
                    "ep_size": [round(w, 3), round(h, 3)],
                    "ep_box": [round(l, 3), round(t, 3), round(rgt, 3), round(b, 3)],
                    "opp_pad_same_size": same,
                    "mask_open": mask,
                    "via_count": via_n,
                    "via_same_net": via_same,
                    "parts_on_window": parts,
                    "status": "PASS" if not fails else "FAIL",
                    "fails": fails,
                    "action": [],
                }
            )
    return rows


def nudge_softs(board, rows):
    moved = []
    for r in rows:
        if not r["parts_on_window"]:
            continue
        l, t, rr, b = r["ep_box"]
        cx, cy = (l + rr) / 2, (t + b) / 2
        softs = [p for p in r["parts_on_window"] if is_soft(p) and not is_locked(p)]
        hard = [p for p in r["parts_on_window"] if p not in softs]
        for ref in softs:
            fp = board.FindFootprintByReference(ref)
            if not fp:
                continue
            fx, fy = nm(fp.GetPosition().x), nm(fp.GetPosition().y)
            back = fp.IsFlipped()
            ang = fp.GetOrientationDegrees()
            dx, dy = fx - cx, fy - cy
            if abs(dx) < 1e-6 and abs(dy) < 1e-6:
                dx = 1.0
            angv = math.atan2(dy, dx)
            placed = False
            for dist in (3.0, 4.5, 6.0, 8.0):
                for aoff in (0, 0.7, -0.7, 1.2, -1.2, 1.57, -1.57):
                    nx = cx + math.cos(angv + aoff) * dist
                    ny = cy + math.sin(angv + aoff) * dist
                    set_pose(fp, nx, ny, back, ang)
                    if not hit(body_box(fp), (l, t, rr, b), 0.2):
                        moved.append(ref)
                        r["action"].append(f"nudge {ref}")
                        placed = True
                        break
                if placed:
                    break
            if not placed:
                set_pose(fp, fx, fy, back, ang)
                r["action"].append(f"RESIDUAL soft {ref}")
        if hard:
            r["action"].append("RESIDUAL hard/HMI: " + ",".join(hard))
    return moved


def write_doc(rows, meta, lib_notes, inject_log):
    npass = sum(1 for r in rows if r["status"] == "PASS")
    nfail = len(rows) - npass
    lines = [
        "# Thermal EP backside window audit — 2026-10-30",
        "",
        "> **Authority:** Fei t64u + t65u — 功率 EP：对面同尺寸焊盘 + 阻焊开窗 + 窗上禁件 + 热过孔；**优先改元件库**。",
        f"> **时区：** Asia/Shanghai（CST，UTC+8）",
        f"> **归档：** {meta['stamp']}",
        f"> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`",
        f"> **Backup:** `{meta['backup']}`",
        f"> **Commit：** {meta.get('commit','(pending)')}",
        "> **P0：** 未开；人机锁保持。",
        "",
        "## 规则",
        "",
        "1. 有散热 EP 的功率/电源封装：对面 **同尺寸** 铜焊盘 + **阻焊开窗**。",
        "2. 开窗上禁放元件；EP 下热过孔连通。",
        "3. **优先改 `pascal.pretty`**；系统库封装 **fork** 为 `*_ThermalBack` 再改。",
        "4. 库内模式对齐 KiCad ThermalVias，并强制 `B.Mask` 开窗（Fei）。",
        "",
        "## 库变更",
        "",
    ]
    for n in lib_notes:
        lines.append(f"- {n}")
    lines += ["", "## PCB 注入日志（节选）", ""]
    for n in inject_log[:60]:
        lines.append(f"- {n}")
    if len(inject_log) > 60:
        lines.append(f"- … +{len(inject_log)-60} more")
    lines += [
        "",
        "## 汇总",
        "",
        "| 项 | 数 |",
        "|---|---|",
        f"| EP 条目 | {len(rows)} |",
        f"| PASS | {npass} |",
        f"| FAIL | {nfail} |",
        f"| Soft 挪位 | {meta.get('moved',0)} |",
        f"| Pads/vias injected | {meta.get('injected',0)} |",
        f"| FP remapped | {meta.get('remapped',0)} |",
        "",
        "## 检查表",
        "",
        "| Ref | Side | Footprint | EP net | Opp pad same-size? | Mask open? | Via count | Parts on window? | Status | Action taken |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in sorted(rows, key=lambda x: (x["ref"], str(x["ep_pad"]))):
        fp = r["footprint"].split(":")[-1][:44]
        net = r["ep_net"] or "(none)"
        if len(net) > 34:
            net = net[:31] + "..."
        parts = ",".join(r["parts_on_window"][:5]) if r["parts_on_window"] else "—"
        if len(parts) > 36:
            parts = parts[:33] + "..."
        act = "; ".join(r["action"]) if r["action"] else "—"
        lines.append(
            f"| {r['ref']} | {r['side']} | `{fp}` | `{net}` | "
            f"{'Y' if r['opp_pad_same_size'] else 'N'} | "
            f"{'Y' if r['mask_open'] else 'N'} | "
            f"{r['via_same_net']}/{r['via_count']} | {parts} | **{r['status']}** | {act} |"
        )
    lines += ["", "## FAIL / 残留", ""]
    fails = [r for r in rows if r["status"] == "FAIL"]
    if not fails:
        lines.append("无 FAIL。")
    else:
        for r in sorted(fails, key=lambda x: x["ref"]):
            lines.append(
                f"- **{r['ref']}** ({r['value']}): {', '.join(r['fails'])}; "
                f"parts={r['parts_on_window']}; actions={r['action']}"
            )
    lines += ["", "## Assembly", "", meta.get("assembly", "n/a"), ""]
    DOC.write_text("\n".join(lines), encoding="utf-8")
    return DOC


def sync_assembly():
    silk = TOOLS / "silk_map.py"
    if not silk.exists():
        return "silk_map.py missing"
    import subprocess

    r = subprocess.run([sys.executable, str(silk)], cwd=str(TOOLS), capture_output=True, text=True)
    return f"silk_map exit={r.returncode}"


def collect_lib_notes():
    notes = []
    for name in PASCAL_PATCH:
        p = PRETTY / f"{name}.kicad_mod"
        if not p.exists():
            notes.append(f"MISSING {name}")
            continue
        t = p.read_text(encoding="utf-8")
        notes.append(
            f"patched pascal:{name} | B.Cu={t.count('B.Cu')} B.Mask={t.count('B.Mask')} thru={t.count('thru_hole')} heatsink={t.count('pad_prop_heatsink')}"
        )
    for old, new in FORK_MAP.items():
        p = PRETTY / f"{new}.kicad_mod"
        if p.exists():
            t = p.read_text(encoding="utf-8")
            notes.append(
                f"fork {old} -> pascal:{new} | B.Mask={t.count('B.Mask')} thru={t.count('thru_hole')}"
            )
        else:
            notes.append(f"MISSING fork {new}")
    return notes


def main():
    write = "--write" in sys.argv
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    BAK_DIR.mkdir(parents=True, exist_ok=True)
    backup = BAK_DIR / f"pascal-sdr-min.before-thermal-ep-sexpr-{stamp}.kicad_pcb"
    shutil.copy2(BOARD, backup)
    shutil.copy2(BOARD, REPO_BAK / backup.name)

    lib_notes = collect_lib_notes()
    inject_log = []
    injected = remapped = 0
    moved = []

    if write:
        injected, remapped, inject_log = update_pcb_sexpr(BOARD)
        # nudge + audit via pcbnew (read-only load then save moves only)
        board = pcbnew.LoadBoard(str(BOARD))
        rows = audit_board(board)
        moved = nudge_softs(board, rows)
        rows = audit_board(board)
        # re-attach actions
        pcbnew.SaveBoard(str(BOARD), board)
        asm = sync_assembly() if moved else "no moves — assembly unchanged"
    else:
        board = pcbnew.LoadBoard(str(BOARD))
        rows = audit_board(board)
        asm = "n/a dry-run"

    meta = {
        "stamp": stamp,
        "backup": str(backup),
        "moved": len(set(moved)),
        "injected": injected,
        "remapped": remapped,
        "assembly": asm,
        "commit": "(pending)",
    }
    OUT_JSON.write_text(
        json.dumps({"meta": meta, "lib_notes": lib_notes, "inject_log": inject_log, "rows": rows}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    doc = write_doc(rows, meta, lib_notes, inject_log)
    npass = sum(1 for r in rows if r["status"] == "PASS")
    print(f"rows={len(rows)} PASS={npass} FAIL={len(rows)-npass} injected={injected} remapped={remapped} moved={len(set(moved))}")
    print(f"backup={backup}")
    print(f"doc={doc}")
    for r in sorted(rows, key=lambda x: x["ref"]):
        print(
            f"{r['ref']:6s} {r['side']} EP#{str(r['ep_pad']):3s} "
            f"{r['ep_size'][0]:.2f}x{r['ep_size'][1]:.2f} vias={r['via_same_net']:2d} "
            f"same={r['opp_pad_same_size']} mask={r['mask_open']} parts={len(r['parts_on_window'])} {r['status']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
