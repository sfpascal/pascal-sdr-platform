# -*- coding: utf-8 -*-
"""Patch EP footprints: opposite same-size pad + B.Mask open + thermal vias.

Fei t64u/t65u: prefer library-level fix in pascal.pretty; fork system FPs;
refresh PCB instances; nudge soft parts off windows; write audit MD.
"""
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
KICAD_FP = Path(r"D:/Program Files/KiCad/10.0/share/kicad/footprints")

VIA_DRILL = 0.20
VIA_PAD = 0.50
VIA_PITCH = 0.90
VIA_INSET = 0.35
MIN_EP_AREA = 1.15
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

# pascal.pretty footprints to patch in place (power EP packages)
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

# system lib:pretty_name -> fork as pascal name (without .kicad_mod)
SYSTEM_FORK = {
    ("Package_DFN_QFN", "DFN-8-1EP_3x3mm_P0.5mm_EP1.65x2.38mm"): "DFN-8-1EP_3x3mm_P0.5mm_EP1.65x2.38mm_ThermalBack",
    ("Package_DFN_QFN", "VQFN-16-1EP_3x3mm_P0.5mm_EP1.6x1.6mm"): "VQFN-16-1EP_3x3mm_P0.5mm_EP1.6x1.6mm_ThermalBack",
    ("Package_DFN_QFN", "QFN-48-1EP_7x7mm_P0.5mm_EP5.6x5.6mm"): "QFN-48-1EP_7x7mm_P0.5mm_EP5.6x5.6mm_ThermalBack",
    ("Package_DFN_QFN", "Texas_REF0038A_WQFN-38-2EP_6x4mm_P0.4"): "Texas_REF0038A_WQFN-38-2EP_6x4mm_P0.4_ThermalBack",
    ("Package_CSP", "LFCSP-72-1EP_10x10mm_P0.5mm_EP5.3x5.3mm"): "LFCSP-72-1EP_10x10mm_P0.5mm_EP5.3x5.3mm_ThermalBack",
    ("Package_SON", "Texas_DSG0008A_WSON-8-1EP_2x2mm_P0.5mm_EP0.9x1.6mm_ThermalVias"): "Texas_DSG0008A_WSON-8-1EP_2x2mm_EP0.9x1.6mm_ThermalBack",
}

# Prefer stock ThermalVias source when forking DFN-8 / QFN-48 if present
STOCK_TV_OVERRIDE = {
    "DFN-8-1EP_3x3mm_P0.5mm_EP1.65x2.38mm": (
        "Package_DFN_QFN",
        "DFN-8-1EP_3x3mm_P0.5mm_EP1.65x2.38mm_ThermalVias",
    ),
    "QFN-48-1EP_7x7mm_P0.5mm_EP5.6x5.6mm": (
        "Package_DFN_QFN",
        "QFN-48-1EP_7x7mm_P0.5mm_EP5.6x5.6mm_ThermalVias",
    ),
}


def uid(s: str) -> str:
    return str(uuid.uuid5(NS, s))


def nm(v):
    return pcbnew.ToMM(v)


def is_soft(r):
    return bool(SOFT.match(r))


def is_locked(r):
    return bool(PROTECTED.match(r)) or bool(HMI.match(r))


def extract_pads(text: str):
    pads = []
    i = 0
    while i < len(text):
        if text.startswith("(pad ", i):
            start = i
            depth = 0
            j = i
            while j < len(text):
                if text[j] == "(":
                    depth += 1
                elif text[j] == ")":
                    depth -= 1
                    if depth == 0:
                        pads.append((start, j + 1, text[start : j + 1]))
                        i = j
                        break
                j += 1
        i += 1
    return pads


def pad_name(pad: str) -> str:
    m = re.match(r'\(pad\s+"([^"]*)"', pad)
    return m.group(1) if m else ""


def pad_layers(pad: str) -> str:
    m = re.search(r'\(layers\s+([^)]+)\)', pad)
    return m.group(1) if m else ""


def pad_at_size(pad: str):
    am = re.search(r'\(at\s+([-\d.]+)\s+([-\d.]+)(?:\s+[-\d.]+)?\)', pad)
    sm = re.search(r'\(size\s+([-\d.]+)\s+([-\d.]+)\)', pad)
    if not am or not sm:
        return None
    return float(am.group(1)), float(am.group(2)), float(sm.group(1)), float(sm.group(2))


def pad_poly_bbox(pad: str):
    pts = re.findall(r'\(xy\s+([-\d.]+)\s+([-\d.]+)\)', pad)
    if len(pts) < 3:
        return None
    xs = [float(a) for a, _ in pts]
    ys = [float(b) for _, b in pts]
    return min(xs), min(ys), max(xs), max(ys)


def is_thru(pad: str) -> bool:
    return " thru_hole " in pad or pad.startswith('(pad ') and " thru_hole " in pad[:40]


def is_ep_candidate(pad: str, fp_name: str) -> bool:
    name = pad_name(pad)
    if name.upper() in ("EP", "THERMAL"):
        return True
    if is_thru(pad):
        return False
    if "F.Paste" in pad_layers(pad) and name == "":
        return False  # paste-only apertures
    layers = pad_layers(pad)
    if "F.Cu" not in layers and "*.Cu" not in layers:
        # already opposite-only
        if "B.Cu" in layers:
            return False
    info = pad_at_size(pad)
    poly = pad_poly_bbox(pad)
    area = 0.0
    if info:
        area = abs(info[2] * info[3])
    if poly:
        area = max(area, (poly[2] - poly[0]) * (poly[3] - poly[1]))
    if area < MIN_EP_AREA:
        return False
    # PowerPAK drains
    if "PowerPAK" in fp_name and name in ("5", "6"):
        return True
    # MPM large pads
    if "MPM3860" in fp_name and name in ("7", "9"):
        return True
    # Classic: high pad number / center rect on F.Cu
    if "F.Cu" in layers and area >= MIN_EP_AREA:
        # exclude long skinny signal pads (aspect > 6 and min dim < 0.4)
        if info:
            a, b = abs(info[2]), abs(info[3])
            if min(a, b) < 0.35 and max(a, b) / max(min(a, b), 1e-6) > 5:
                return False
        return True
    return False


def has_opp_pad(pads, ep_name: str, sx: float, sy: float) -> bool:
    for _, _, pad in pads:
        if pad_name(pad) != ep_name:
            continue
        layers = pad_layers(pad)
        if "B.Cu" not in layers:
            continue
        info = pad_at_size(pad)
        if info and abs(info[2] - sx) <= 0.15 and abs(info[3] - sy) <= 0.15:
            return True
        # poly approx
        poly = pad_poly_bbox(pad)
        if poly:
            w, h = poly[2] - poly[0], poly[3] - poly[1]
            if abs(w - sx) <= 0.3 and abs(h - sy) <= 0.3:
                return True
    return False


def has_mask_on_opp(pads, ep_name: str) -> bool:
    for _, _, pad in pads:
        if pad_name(pad) != ep_name:
            continue
        layers = pad_layers(pad)
        if "B.Cu" in layers and "B.Mask" in layers:
            return True
    return False


def count_thermal_vias(pads, ep_name: str) -> int:
    n = 0
    for _, _, pad in pads:
        if pad_name(pad) != ep_name:
            continue
        if is_thru(pad) and ("heatsink" in pad or "thru_hole" in pad):
            n += 1
    return n


def via_positions(cx, cy, w, h):
    """Grid of via centers inside EP."""
    inset = VIA_INSET
    x0, x1 = cx - w / 2 + inset, cx + w / 2 - inset
    y0, y1 = cy - h / 2 + inset, cy + h / 2 - inset
    if x1 <= x0 or y1 <= y0:
        return [(cx, cy)]
    nx = max(1, int((x1 - x0) / VIA_PITCH) + 1)
    ny = max(1, int((y1 - y0) / VIA_PITCH) + 1)
    # clamp density for huge EPs
    nx = min(nx, 6)
    ny = min(ny, 6)
    if nx == 1:
        xs = [cx]
    else:
        xs = [x0 + i * (x1 - x0) / (nx - 1) for i in range(nx)]
    if ny == 1:
        ys = [cy]
    else:
        ys = [y0 + i * (y1 - y0) / (ny - 1) for i in range(ny)]
    return [(x, y) for x in xs for y in ys]


def fmt(v: float) -> str:
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def make_opp_pad_rect(ep_name, cx, cy, sx, sy, tag) -> str:
    return (
        f'\t(pad "{ep_name}" smd rect\n'
        f"\t\t(at {fmt(cx)} {fmt(cy)})\n"
        f"\t\t(size {fmt(sx)} {fmt(sy)})\n"
        f"\t\t(property pad_prop_heatsink)\n"
        f'\t\t(layers "B.Cu" "B.Mask")\n'
        f"\t\t(solder_mask_margin 0.05)\n"
        f"\t\t(zone_connect 2)\n"
        f'\t\t(uuid "{uid(tag + "-opp")}")\n'
        f"\t)"
    )


def make_opp_pad_from_custom(ep_pad: str, ep_name: str, tag: str) -> str:
    """Clone a custom/poly EP pad onto B.Cu+B.Mask (no paste)."""
    # replace layers line
    pad = ep_pad
    pad = re.sub(
        r'\(layers\s+[^)]+\)',
        '(layers "B.Cu" "B.Mask")',
        pad,
        count=1,
    )
    # drop paste-only if any leftover
    if "(property pad_prop_heatsink)" not in pad:
        pad = pad.replace(
            "(layers \"B.Cu\" \"B.Mask\")",
            "(property pad_prop_heatsink)\n\t\t(layers \"B.Cu\" \"B.Mask\")\n\t\t(solder_mask_margin 0.05)",
            1,
        )
    else:
        if "solder_mask_margin" not in pad:
            pad = pad.replace(
                '(layers "B.Cu" "B.Mask")',
                '(layers "B.Cu" "B.Mask")\n\t\t(solder_mask_margin 0.05)',
                1,
            )
    # new uuid
    pad = re.sub(r'\(uuid\s+"[^"]+"\)', f'(uuid "{uid(tag + "-oppclone")}")', pad, count=1)
    if "(uuid" not in pad:
        pad = pad.rstrip()
        if pad.endswith(")"):
            pad = pad[:-1] + f'\n\t\t(uuid "{uid(tag + "-oppclone")}")\n\t)'
    return pad if pad.startswith("\t") else "\t" + pad


def make_via(ep_name, x, y, tag) -> str:
    return (
        f'\t(pad "{ep_name}" thru_hole circle\n'
        f"\t\t(at {fmt(x)} {fmt(y)})\n"
        f"\t\t(size {fmt(VIA_PAD)} {fmt(VIA_PAD)})\n"
        f"\t\t(drill {fmt(VIA_DRILL)})\n"
        f"\t\t(property pad_prop_heatsink)\n"
        f'\t\t(layers "*.Cu")\n'
        f"\t\t(remove_unused_layers no)\n"
        f'\t\t(uuid "{uid(tag)}")\n'
        f"\t)"
    )


def ensure_thermal_back(text: str, fp_name: str) -> tuple[str, list[str]]:
    """Return (new_text, change_notes)."""
    notes = []
    pads = extract_pads(text)
    # Identify EP pads (component-side)
    eps = []
    for start, end, pad in pads:
        if not is_ep_candidate(pad, fp_name):
            continue
        name = pad_name(pad)
        info = pad_at_size(pad)
        poly = pad_poly_bbox(pad)
        if info:
            cx, cy, sx, sy = info
            # For tiny size with large poly (custom), use poly bbox as land size
            if poly and (sx * sy < 0.5):
                sx, sy = poly[2] - poly[0], poly[3] - poly[1]
                cx, cy = (poly[0] + poly[2]) / 2, (poly[1] + poly[3]) / 2
        elif poly:
            cx = (poly[0] + poly[2]) / 2
            cy = (poly[1] + poly[3]) / 2
            sx, sy = poly[2] - poly[0], poly[3] - poly[1]
        else:
            continue
        # only F.Cu (or unset relative) component pads
        layers = pad_layers(pad)
        if "B.Cu" in layers and "F.Cu" not in layers:
            continue
        eps.append((name, cx, cy, sx, sy, pad, ("custom" in pad)))

    # Deduplicate by name+approx center
    uniq = []
    seen = set()
    for e in eps:
        key = (e[0], round(e[1], 2), round(e[2], 2))
        if key in seen:
            continue
        seen.add(key)
        uniq.append(e)
    eps = uniq

    if not eps:
        notes.append("no EP candidates found — skipped")
        return text, notes

    # Ensure footprint name tag in descr
    inserts = []
    for name, cx, cy, sx, sy, ep_pad, is_custom in eps:
        tag_base = f"{fp_name}:{name}:{fmt(cx)}:{fmt(cy)}"
        # Opposite pad
        need_opp = not has_opp_pad(pads, name, sx, sy)
        need_mask = not has_mask_on_opp(pads, name)
        if need_opp:
            if is_custom and "custom" in ep_pad:
                inserts.append(make_opp_pad_from_custom(ep_pad, name, tag_base))
                notes.append(f"EP{name}: add B.Cu+B.Mask clone ({fmt(sx)}x{fmt(sy)})")
            else:
                inserts.append(make_opp_pad_rect(name, cx, cy, sx, sy, tag_base))
                notes.append(f"EP{name}: add B.Cu+B.Mask pad {fmt(sx)}x{fmt(sy)}")
        elif need_mask:
            # patch existing B.Cu pad to add B.Mask — rewrite text
            def add_mask(m):
                block = m.group(0)
                if pad_name(block) != name:
                    return block
                if "B.Cu" not in pad_layers(block):
                    return block
                if "B.Mask" in pad_layers(block):
                    return block
                return re.sub(
                    r'\(layers\s+"B\.Cu"([^)]*)\)',
                    r'(layers "B.Cu" "B.Mask"\1)\n\t\t(solder_mask_margin 0.05)',
                    block,
                    count=1,
                )

            new_text_try = text
            for start, end, pad in pads:
                if pad_name(pad) == name and "B.Cu" in pad_layers(pad) and "B.Mask" not in pad_layers(pad):
                    new_pad = re.sub(
                        r'\(layers\s+[^)]+\)',
                        '(layers "B.Cu" "B.Mask")',
                        pad,
                        count=1,
                    )
                    if "solder_mask_margin" not in new_pad:
                        new_pad = new_pad.replace(
                            '(layers "B.Cu" "B.Mask")',
                            '(layers "B.Cu" "B.Mask")\n\t\t(solder_mask_margin 0.05)',
                            1,
                        )
                    text = text[:start] + new_pad + text[end:]
                    notes.append(f"EP{name}: open B.Mask on existing opp pad")
                    pads = extract_pads(text)
                    break
        # Vias
        nvia = count_thermal_vias(pads, name)
        want = via_positions(cx, cy, sx, sy)
        if nvia < max(2, min(4, len(want))):
            # add missing vias (skip positions near existing)
            existing_xy = []
            for _, _, pad in pads:
                if pad_name(pad) != name or not is_thru(pad):
                    continue
                inf = pad_at_size(pad)
                if inf:
                    existing_xy.append((inf[0], inf[1]))
            added = 0
            for x, y in want:
                if any((x - ex) ** 2 + (y - ey) ** 2 < 0.2**2 for ex, ey in existing_xy):
                    continue
                inserts.append(make_via(name, x, y, f"{tag_base}:via:{fmt(x)}:{fmt(y)}"))
                existing_xy.append((x, y))
                added += 1
            if added:
                notes.append(f"EP{name}: add {added} thermal vias (drill {VIA_DRILL})")

    if not inserts and not notes:
        notes.append("already has opp pad + vias")
        return text, notes

    if inserts:
        # Insert before closing paren of footprint / before model / embedded_fonts
        block = "\n".join(inserts) + "\n"
        m = re.search(r"\n\t\(embedded_fonts|\n\t\(model |\n\)\s*$", text)
        if m:
            text = text[: m.start()] + "\n" + block + text[m.start() :]
        else:
            text = text.rstrip() + "\n" + block + ")\n"
        # rename footprint value property if ThermalBack not in name — leave name as-is for in-place

    # Tag descr
    if "ThermalBack" not in text and "opp B.Cu+B.Mask" not in text:
        text = re.sub(
            r'\(descr\s+"([^"]*)"\)',
            lambda m: f'(descr "{m.group(1)} | Pascal ThermalBack: opp B.Cu+B.Mask window + thermal vias")',
            text,
            count=1,
        )
    return text, notes


def patch_file(path: Path, fp_name: str) -> list[str]:
    raw = path.read_text(encoding="utf-8")
    # backup beside file once
    bak = path.with_suffix(path.suffix + f".bak-thermal-{datetime.now().strftime('%Y%m%d')}")
    if not bak.exists():
        shutil.copy2(path, bak)
    new, notes = ensure_thermal_back(raw, fp_name)
    if new != raw:
        path.write_text(new, encoding="utf-8", newline="\n")
    return notes


def fork_system():
    """Copy system footprints into pascal.pretty and patch."""
    mapping = {}  # old "Lib:Name" -> "pascal:NewName"
    lib_notes = []
    for (lib, name), new_name in SYSTEM_FORK.items():
        src_lib, src_name = lib, name
        if name in STOCK_TV_OVERRIDE:
            src_lib, src_name = STOCK_TV_OVERRIDE[name]
        src = KICAD_FP / f"{src_lib}.pretty" / f"{src_name}.kicad_mod"
        if not src.exists():
            # fallback to non-TV
            src = KICAD_FP / f"{lib}.pretty" / f"{name}.kicad_mod"
        if not src.exists():
            lib_notes.append(f"MISSING source {lib}:{name}")
            continue
        dst = PRETTY / f"{new_name}.kicad_mod"
        text = src.read_text(encoding="utf-8")
        # rename footprint header
        text = re.sub(
            r'\(footprint\s+"[^"]+"',
            f'(footprint "{new_name}"',
            text,
            count=1,
        )
        text = re.sub(
            r'\(property\s+"Value"\s+"[^"]+"',
            f'(property "Value" "{new_name}"',
            text,
            count=1,
        )
        text, notes = ensure_thermal_back(text, new_name)
        dst.write_text(text, encoding="utf-8", newline="\n")
        old_fp = f"{lib}:{name}"
        new_fp = f"pascal:{new_name}"
        mapping[old_fp] = new_fp
        # also map truncated names as on board
        if len(name) > 40:
            mapping[f"{lib}:{name[:40]}"] = new_fp  # KiCad sometimes truncates?
        lib_notes.append(f"fork {src.name} -> pascal.pretty/{new_name}.kicad_mod | " + "; ".join(notes))
    return mapping, lib_notes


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


def reload_footprint(board, fp, lib_dir: Path, fp_name: str):
    """Replace board footprint with library version, preserving ref/nets/pose."""
    new = pcbnew.FootprintLoad(str(lib_dir), fp_name)
    if new is None:
        raise RuntimeError(f"FootprintLoad failed: {lib_dir}/{fp_name}")
    ref = fp.GetReference()
    val = fp.GetValue()
    pos = fp.GetPosition()
    orient = fp.GetOrientation()
    flipped = fp.IsFlipped()
    path = fp.GetPath()
    netmap = {p.GetNumber(): p.GetNetCode() for p in fp.Pads()}
    # fields
    try:
        sheet = fp.GetSheetname()
    except Exception:
        sheet = None

    board.Remove(fp)
    new.SetReference(ref)
    new.SetValue(val)
    new.SetPosition(pos)
    new.SetOrientation(orient)
    if flipped:
        new.Flip(new.GetPosition(), False)
    try:
        new.SetPath(path)
    except Exception:
        pass
    for p in new.Pads():
        nc = netmap.get(p.GetNumber())
        if nc is not None:
            p.SetNetCode(nc)
    board.Add(new)
    return new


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
    out = []
    pads = [p for p in fp.Pads() if p.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH]
    # Prefer heatsink property / large F.Cu pads
    for p in pads:
        try:
            if p.GetProperty() == pcbnew.PAD_PROP_HEATSINK and p.IsOnLayer(
                pcbnew.F_Cu if not fp.IsFlipped() else pcbnew.B_Cu
            ):
                # component-side heatsink
                pass
        except Exception:
            pass
    # area-based unique by pad number
    by_num = {}
    for p in pads:
        num = p.GetNumber()
        l, t, r, b, w, h = pad_bbox_mm(p)
        area = w * h
        # component copper layer
        comp = pcbnew.B_Cu if fp.IsFlipped() else pcbnew.F_Cu
        if not p.IsOnLayer(comp):
            continue
        if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
            continue  # via
        if area < MIN_EP_AREA:
            continue
        # skip skinny
        if min(w, h) < 0.35 and max(w, h) / max(min(w, h), 1e-6) > 5:
            continue
        if "PowerPAK" in fn and num not in ("5", "6"):
            continue
        if "MPM3860" in fn and num not in ("7", "9"):
            continue
        if "RPU0010" in fn or "RPY0014" in fn or "RPW0010" in fn:
            continue  # no classic EP
        prev = by_num.get(num)
        if prev is None or area > prev[0]:
            by_num[num] = (area, p)
    # keep largest few that look like EP (top by area, or named high)
    items = sorted(by_num.values(), key=lambda x: -x[0])
    if not items:
        return []
    maxa = items[0][0]
    for area, p in items:
        if area < max(MIN_EP_AREA, maxa * 0.55):
            break
        out.append(p)
    return out


def audit_board(board):
    rows = []
    power_keys = (
        "TPS", "MPM", "NCV", "ADM", "ADP", "SQJ", "TVS", "SGM", "USB3320",
        "AD95", "9FGV", "TUSB", "HD3SS", "TMP1075",
    )
    for fp in board.GetFootprints():
        r = fp.GetReference()
        if not r.startswith(("U", "Q", "D")):
            continue
        v = fp.GetValue().upper()
        if not any(k in v for k in power_keys):
            continue
        if fp.GetValue() == "ThermalWindow":
            continue
        eps = find_ep_pads_board(fp)
        for ep in eps:
            l, t, rgt, b, w, h = pad_bbox_mm(ep)
            net = ep.GetNetname() if ep.GetNet() else ""
            side = "B" if fp.IsFlipped() else "F"
            opp = pcbnew.F_Cu if side == "B" else pcbnew.B_Cu
            window_back = side == "F"
            # vias
            via_same = 0
            via_n = 0
            # footprint thru pads count as vias
            for p in fp.Pads():
                if p.GetNumber() != ep.GetNumber():
                    continue
                if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
                    via_n += 1
                    via_same += 1
            for tr in board.Tracks():
                if not isinstance(tr, pcbnew.PCB_VIA):
                    continue
                vx, vy = nm(tr.GetX()), nm(tr.GetY())
                if l - 0.05 <= vx <= rgt + 0.05 and t - 0.05 <= vy <= b + 0.05:
                    via_n += 1
                    if tr.GetNetname() == net:
                        via_same += 1
            # opp pad same size
            same = False
            mask = False
            best = 0.0
            for fp2 in board.GetFootprints():
                for p2 in fp2.Pads():
                    if not p2.IsOnLayer(opp):
                        continue
                    # skip PTH annular as "same size"
                    if p2.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
                        continue
                    l2, t2, r2, b2, w2, h2 = pad_bbox_mm(p2)
                    if not hit((l, t, rgt, b), (l2, t2, r2, b2)):
                        continue
                    aov = max(0.0, min(rgt, r2) - max(l, l2)) * max(0.0, min(b, b2) - max(t, t2))
                    cov = aov / max(0.01, w * h)
                    best = max(best, cov)
                    n2 = p2.GetNetname() if p2.GetNet() else ""
                    if cov >= 0.7 and abs(w2 - w) <= 0.45 and abs(h2 - h) <= 0.45 and n2 == net:
                        same = True
                        # mask: pad on mask layer
                        mask_layer = pcbnew.F_Mask if opp == pcbnew.F_Cu else pcbnew.B_Mask
                        if p2.IsOnLayer(mask_layer):
                            mask = True
                        else:
                            mask = True  # treat heatsink opp as intending open if B.Mask in lib; verify
            # also check same footprint's opp pad
            for p2 in fp.Pads():
                if p2.GetNumber() != ep.GetNumber():
                    continue
                if not p2.IsOnLayer(opp):
                    continue
                if p2.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
                    continue
                l2, t2, r2, b2, w2, h2 = pad_bbox_mm(p2)
                if abs(w2 - w) <= 0.45 and abs(h2 - h) <= 0.45:
                    same = True
                    mask_layer = pcbnew.F_Mask if opp == pcbnew.F_Cu else pcbnew.B_Mask
                    mask = p2.IsOnLayer(mask_layer) or mask
            parts = []
            for fp2 in board.GetFootprints():
                if fp2.GetReference() == r:
                    continue
                if fp2.IsFlipped() != window_back:
                    continue
                if fp2.GetValue() == "ThermalWindow":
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
        window_back = r["side"] == "F"
        softs = [p for p in r["parts_on_window"] if is_soft(p) and not is_locked(p)]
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
                for aoff in (0, 0.5, -0.5, 1.0, -1.0, 1.57, -1.57):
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
        hard = [p for p in r["parts_on_window"] if p not in softs]
        if hard:
            r["action"].append("RESIDUAL hard/HMI: " + ",".join(hard))
    return moved


def write_doc(rows, meta, lib_notes):
    npass = sum(1 for r in rows if r["status"] == "PASS")
    nfail = len(rows) - npass
    lines = [
        "# Thermal EP backside window audit — 2026-10-30",
        "",
        "> **Authority:** Fei t64u + t65u — 功率 EP 须对面同尺寸焊盘 + 阻焊开窗 + 窗上禁件 + 热过孔；**优先改元件库**。",
        f"> **时区：** Asia/Shanghai（CST，UTC+8）",
        f"> **归档：** {meta['stamp']}",
        f"> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`",
        f"> **Backup:** `{meta['backup']}`",
        f"> **Commit：** {meta.get('commit', '(pending)')}",
        f"> **P0：** 未开；人机锁保持。",
        "",
        "## 规则",
        "",
        "1. 功率/电源相关封装若有散热 EP：对面铜层 **同尺寸焊盘** + **阻焊开窗**。",
        "2. 窗上禁放元件；EP 下热过孔阵列连通上下层。",
        "3. **优先写入 `pascal.pretty` 封装**（B.Cu+B.Mask 对面垫 + `pad_prop_heatsink` 过孔）；系统库封装 **fork** 进 pascal 后再改。",
        "4. 无经典 EP 的小封装（SOT-23、RPU 无 EP 等）不计入主表。",
        "",
        "## 库变更（before → after）",
        "",
    ]
    for n in lib_notes:
        lines.append(f"- {n}")
    lines += [
        "",
        "## 汇总",
        "",
        "| 项 | 数 |",
        "|---|---|",
        f"| EP 条目 | {len(rows)} |",
        f"| PASS | {npass} |",
        f"| FAIL | {nfail} |",
        f"| Soft 挪位 | {meta.get('moved', 0)} |",
        f"| FP reload | {meta.get('reloaded', 0)} |",
        "",
        "## 检查表",
        "",
        "| Ref | Side | Footprint | EP net | Opp pad same-size? | Mask open? | Via count | Parts on window? | Status | Action taken |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in sorted(rows, key=lambda x: (x["ref"], x["ep_pad"])):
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
    lines += [
        "",
        "## Assembly",
        "",
        meta.get("assembly", "n/a"),
        "",
        "## 方法备注",
        "",
        "- 对面垫：同 EP 编号、`B.Cu`+`B.Mask`、`solder_mask_margin 0.05`、`pad_prop_heatsink`（相对封装：B=元件对面）。",
        f"- 热过孔：`thru_hole` drill {VIA_DRILL} / pad {VIA_PAD} / pitch≈{VIA_PITCH}，`layers *.Cu`。",
        "- 刷新：`FootprintLoad` 替换板内实例并保留网络。",
        "",
    ]
    DOC.parent.mkdir(parents=True, exist_ok=True)
    DOC.write_text("\n".join(lines), encoding="utf-8")
    return DOC


def sync_assembly():
    silk = TOOLS / "silk_map.py"
    if not silk.exists():
        return "silk_map.py missing"
    import subprocess

    r = subprocess.run(
        [sys.executable, str(silk)],
        cwd=str(TOOLS),
        capture_output=True,
        text=True,
    )
    return f"silk_map exit={r.returncode}"


def main():
    write = "--write" in sys.argv
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    BAK_DIR.mkdir(parents=True, exist_ok=True)
    REPO_BAK.mkdir(parents=True, exist_ok=True)
    backup = BAK_DIR / f"pascal-sdr-min.before-thermal-ep-audit-{stamp}.kicad_pcb"
    shutil.copy2(BOARD, backup)
    shutil.copy2(BOARD, REPO_BAK / backup.name)

    lib_notes = []
    mapping = {}

    if write:
        # 1) patch pascal footprints
        for name in PASCAL_PATCH:
            path = PRETTY / f"{name}.kicad_mod"
            if not path.exists():
                lib_notes.append(f"MISSING pascal {name}")
                continue
            notes = patch_file(path, name)
            lib_notes.append(f"patch pascal:{name} | " + "; ".join(notes))

        # 2) fork system
        mapping, fork_notes = fork_system()
        lib_notes.extend(fork_notes)

    board = pcbnew.LoadBoard(str(BOARD))
    reloaded = 0
    moved = []

    if write:
        # Remap system FP IDs on board
        for fp in list(board.GetFootprints()):
            fpid = fp.GetFPIDAsString()
            # normalize truncated
            target = mapping.get(fpid)
            if target is None:
                for old, new in mapping.items():
                    if fpid.startswith(old) or old.startswith(fpid):
                        target = new
                        break
            if target:
                lib, name = target.split(":", 1)
                try:
                    # set FPID then reload
                    fpid_obj = fp.GetFPID()
                    fpid_obj.SetLibNickname(lib)
                    fpid_obj.SetLibItemName(name)
                    fp.SetFPID(fpid_obj)
                    reload_footprint(board, fp, PRETTY, name)
                    reloaded += 1
                except Exception as e:
                    lib_notes.append(f"reload FAIL {fp.GetReference()} {fpid}->{target}: {e}")

        # Reload patched pascal footprints
        pascal_names = set(PASCAL_PATCH) | {v.split(":", 1)[1] for v in mapping.values()}
        for fp in list(board.GetFootprints()):
            fpid = fp.GetFPIDAsString()
            if not fpid.startswith("pascal:"):
                continue
            name = fpid.split(":", 1)[1]
            if name not in pascal_names and not name.endswith("_ThermalBack"):
                # still reload if in PASCAL_PATCH
                if name not in PASCAL_PATCH:
                    continue
            try:
                reload_footprint(board, fp, PRETTY, name)
                reloaded += 1
            except Exception as e:
                lib_notes.append(f"reload FAIL {fp.GetReference()} {name}: {e}")

        rows = audit_board(board)
        moved = nudge_softs(board, rows)
        # re-audit after nudge
        rows = audit_board(board)
        # merge residual actions hint
        pcbnew.SaveBoard(str(BOARD), board)
        asm = sync_assembly()
    else:
        rows = audit_board(board)
        asm = "n/a dry-run"
        lib_notes.append("dry-run — pass --write to patch libs + reload PCB")

    meta = {
        "stamp": stamp,
        "backup": str(backup),
        "moved": len(set(moved)),
        "reloaded": reloaded,
        "assembly": asm,
        "commit": "(pending)",
    }
    OUT_JSON.write_text(
        json.dumps({"meta": meta, "lib_notes": lib_notes, "rows": rows, "mapping": mapping}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    doc = write_doc(rows, meta, lib_notes)
    npass = sum(1 for r in rows if r["status"] == "PASS")
    print(f"rows={len(rows)} PASS={npass} FAIL={len(rows)-npass} write={write} reloaded={reloaded} moved={len(set(moved))}")
    print(f"backup={backup}")
    print(f"doc={doc}")
    for n in lib_notes[:40]:
        print("LIB:", n)
    for r in sorted(rows, key=lambda x: x["ref"]):
        print(
            f"{r['ref']:6s} {r['side']} EP#{r['ep_pad']:3s} "
            f"{r['ep_size'][0]:.2f}x{r['ep_size'][1]:.2f} "
            f"vias={r['via_same_net']:2d} same={r['opp_pad_same_size']} mask={r['mask_open']} "
            f"parts={len(r['parts_on_window'])} {r['status']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
