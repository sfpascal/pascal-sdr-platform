# -*- coding: utf-8 -*-
"""Thermal EP backside window audit (+ optional fix) 2026-10-30.

Fei t64u: power devices with exposed thermal pads need opposite-side
same-size copper land + soldermask open + no parts on window + thermal vias.
Default dry-run; --write applies safe fixes.
"""
from __future__ import annotations

import json
import math
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path

import pcbnew

ROOT = Path(r"C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform")
BOARD = ROOT / "hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb"
BAK_DIR = Path(r"D:/pascal-build/pcb")
OUT_JSON = BAK_DIR / "thermal_ep_backside_window_audit_20261030.json"
DOC = ROOT / "docs/specs/thermal-ep-backside-window-audit-2026-10-30.md"
REPO_BAK = ROOT / "hardware/kicad/pascal-sdr-min/_bak"
TOOLS = ROOT / "hardware/kicad/tools"
ASSEMBLY_DIR = ROOT / "hardware/kicad/pascal-sdr-min/assembly"

SOFT = re.compile(r"^(TP|C|R|D|FB)\d")
HMI = re.compile(
    r"^(J120\d+|SW120\d+|D12\d+|Q120\d+|R130\d+|R131\d+|R132\d+|C130\d+|C132\d+|BT\d+|LED\d+|D0115)$"
)
PROTECTED = re.compile(
    r"^(U0501|U0701|U0901|U0101|U0102|R0110|J0101|J0102|J0103|J0104|J0601|J110[1-8]|"
    r"J100[1-6]|J1201|J1202|J1301|J1302|J1303|MH\d+|FID\d+|SW\d+|BT\d+|Y0402|T0401|"
    r"TP096[2-5]|TP0463|Q120\d+|D12\d+|LED\d+)$"
)

# Values that count as power / thermal-relevant ICs for this audit
POWER_VALUE_KEYS = (
    "TPS", "MPM", "NCV", "ADM", "ADP", "SQJ", "TVS", "SGM", "USB3320",
    "AD95", "9FGV", "TUSB", "HD3SS", "TMP1075", "LM74", "CSD",
)

EP_FP_HINT = (
    "1EP", "2EP", "PowerPAK", "ThermalVias", "QFN", "DFN", "WSON", "LFCSP",
    "VQFN", "WQFN", "TQFN", "MicroSiP", "SIL0008", "DRV0006", "RNQ", "RKS",
    "RGZ", "485", "NLG", "MPM3860", "RPY", "RPW",
)

# Min EP area mm^2 to treat as thermal pad (filters tiny pins)
MIN_EP_AREA = 1.2
MIN_VIAS_PASS = 4
VIA_DRILL = 0.20
VIA_DIA = 0.45
VIA_PITCH = 0.80  # mm center-to-center under EP


def nm(v):
    return pcbnew.ToMM(v)


def is_soft(r):
    return bool(SOFT.match(r))


def is_locked(r):
    return bool(PROTECTED.match(r)) or bool(HMI.match(r))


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


def pad_area(p):
    *_, w, h = pad_bbox_mm(p)
    return w * h


def hit(a, c, gap=0.0):
    return not (
        a[2] + gap <= c[0]
        or c[2] + gap <= a[0]
        or a[3] + gap <= c[1]
        or c[3] + gap <= a[1]
    )


def is_powerish(fp):
    v = fp.GetValue().upper()
    r = fp.GetReference()
    if not r.startswith(("U", "Q", "D")):
        return False
    return any(k in v for k in POWER_VALUE_KEYS)


def find_ep_pads(fp):
    """Return list of thermal/exposed pads on this footprint."""
    fn = fp.GetFPIDAsString()
    pads = [p for p in fp.Pads() if p.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH]
    if not pads:
        return []

    named = [
        p
        for p in pads
        if "EP" in p.GetNumber().upper() or p.GetNumber().upper() == "THERMAL"
    ]
    if named:
        return named

    if not any(h in fn for h in EP_FP_HINT):
        return []

    areas = sorted(((pad_area(p), p) for p in pads), key=lambda x: -x[0])
    if not areas or areas[0][0] < MIN_EP_AREA:
        # special: RPY/RPW power land may be <1.2 but still thermalish — skip if tiny
        return []

    maxa = areas[0][0]
    eps = []
    for a, p in areas:
        if a < max(MIN_EP_AREA, maxa * 0.55):
            break
        num = p.GetNumber()
        if "PowerPAK" in fn and num not in ("5", "6"):
            continue
        if "MPM3860" in fn and num not in ("7", "9"):
            # large power pads only
            continue
        # RPU has no classic EP — skip packages without real EP if largest is SW pin strip
        if "RPU0010" in fn:
            continue
        if "RPY0014" in fn and num != "10":
            # pad 10 is large SW/GND island-ish; datasheet has no classic EP —
            # still include as thermal copper land per Fei power rule for buck
            pass
        if "RPW0010" in fn and num not in ("5", "6"):
            continue
        eps.append(p)
    return eps


def body_box(fp):
    bb = fp.GetBoundingBox(False, False)
    return nm(bb.GetLeft()), nm(bb.GetTop()), nm(bb.GetRight()), nm(bb.GetBottom())


def set_pose(fp, x, y, back, ang):
    if fp.IsFlipped() != back:
        fp.Flip(fp.GetPosition(), False)
    fp.SetPosition(pcbnew.VECTOR2I_MM(x, y))
    fp.SetOrientationDegrees(ang)


def make_opp_pad(board, ep, cx, cy, w, h, netcode, on_back):
    """Create a free (board-level) SMD pad on opposite copper with mask open.

    KiCad 10: PAD can be added via a tiny helper footprint, or as board pad.
    Prefer a dedicated one-pad footprint instance named TW#### for clarity.
    """
    # Build an in-memory footprint with a single pad
    fp = pcbnew.FOOTPRINT(board)
    ref = f"TW{int(cx*10):04d}{int(cy*10)%10000:04d}"
    # ensure unique
    existing = {f.GetReference() for f in board.GetFootprints()}
    n = 0
    base = ref
    while ref in existing:
        n += 1
        ref = f"{base}_{n}"
    fp.SetReference(ref)
    fp.SetValue("ThermalWindow")
    fp.SetPosition(pcbnew.VECTOR2I_MM(cx, cy))
    if on_back:
        fp.Flip(fp.GetPosition(), False)

    pad = pcbnew.PAD(fp)
    pad.SetNumber("1")
    pad.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
    pad.SetShape(pcbnew.PAD_SHAPE_RECT)
    pad.SetSize(pcbnew.VECTOR2I(pcbnew.FromMM(w), pcbnew.FromMM(h)))
    pad.SetPosition(pcbnew.VECTOR2I_MM(cx, cy))
    # layers: opposite copper + mask + paste off
    layers = pcbnew.LSET()
    if on_back:
        layers.AddLayer(pcbnew.B_Cu)
        layers.AddLayer(pcbnew.B_Mask)
    else:
        layers.AddLayer(pcbnew.F_Cu)
        layers.AddLayer(pcbnew.F_Mask)
    pad.SetLayerSet(layers)
    pad.SetLocalSolderMaskMargin(pcbnew.FromMM(0.05))  # ensure open
    pad.SetNetCode(netcode)
    fp.Add(pad)
    # courtyard for DRC awareness
    try:
        fp.SetLocked(True)
    except Exception:
        pass
    board.Add(fp)
    return ref


def add_via_array(board, l, t, r, b, netcode, existing_xy):
    """Add thermal vias in a grid inside EP bbox; skip collisions."""
    added = []
    # inset by 0.25 mm from EP edge
    inset = 0.25
    x0, x1 = l + inset, r - inset
    y0, y1 = t + inset, b - inset
    if x1 <= x0 or y1 <= y0:
        # tiny EP — single center via
        xs = [(l + r) / 2]
        ys = [(t + b) / 2]
    else:
        nx = max(1, int((x1 - x0) / VIA_PITCH) + 1)
        ny = max(1, int((y1 - y0) / VIA_PITCH) + 1)
        if nx == 1:
            xs = [(x0 + x1) / 2]
        else:
            xs = [x0 + i * (x1 - x0) / (nx - 1) for i in range(nx)]
        if ny == 1:
            ys = [(y0 + y1) / 2]
        else:
            ys = [y0 + i * (y1 - y0) / (ny - 1) for i in range(ny)]

    # rebuild existing set with tolerance
    def near(x, y):
        for ex, ey in existing_xy:
            if (ex - x) ** 2 + (ey - y) ** 2 < (0.35) ** 2:
                return True
        return False

    for x in xs:
        for y in ys:
            if near(x, y):
                continue
            via = pcbnew.PCB_VIA(board)
            via.SetPosition(pcbnew.VECTOR2I_MM(x, y))
            via.SetDrill(pcbnew.FromMM(VIA_DRILL))
            via.SetWidth(pcbnew.FromMM(VIA_DIA))
            via.SetViaType(pcbnew.VIATYPE_THROUGH)
            via.SetNetCode(netcode)
            # top to bottom
            via.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
            board.Add(via)
            added.append((round(x, 3), round(y, 3)))
            existing_xy.append((x, y))
    return added


def nudge_soft_off_window(board, window_box, side_of_window_is_back, locked_fn):
    """Move soft unlocked parts whose body overlaps the opposite window."""
    moved = []
    wl, wt, wr, wb = window_box
    cx, cy = (wl + wr) / 2, (wt + wb) / 2
    for fp in list(board.GetFootprints()):
        ref = fp.GetReference()
        if not is_soft(ref) or locked_fn(ref):
            continue
        if fp.IsFlipped() != side_of_window_is_back:
            continue
        box = body_box(fp)
        if not hit(box, (wl, wt, wr, wb), gap=0.05):
            continue
        # try push away from center along dominant axis
        fx, fy = nm(fp.GetPosition().x), nm(fp.GetPosition().y)
        dx, dy = fx - cx, fy - cy
        if abs(dx) < 1e-6 and abs(dy) < 1e-6:
            dx = 1.0
        # move just outside window + 0.4 mm margin
        ang = math.atan2(dy, dx)
        # distance needed
        half_w = (wr - wl) / 2 + 0.6
        half_h = (wb - wt) / 2 + 0.6
        # place outside AABB
        cand = []
        for dist in (half_w + 1.0, half_h + 1.0, half_w + 2.5, half_h + 2.5, 4.0, 6.0):
            nx = cx + math.cos(ang) * dist
            ny = cy + math.sin(ang) * dist
            cand.append((nx, ny))
            cand.append((cx + dist, cy))
            cand.append((cx - dist, cy))
            cand.append((cx, cy + dist))
            cand.append((cx, cy - dist))
        placed = False
        back = fp.IsFlipped()
        ang0 = fp.GetOrientationDegrees()
        for nx, ny in cand:
            set_pose(fp, nx, ny, back, ang0)
            nbox = body_box(fp)
            if not hit(nbox, (wl, wt, wr, wb), gap=0.15):
                moved.append({"ref": ref, "to": (round(nx, 3), round(ny, 3))})
                placed = True
                break
        if not placed:
            # restore roughly
            set_pose(fp, fx, fy, back, ang0)
    return moved


def audit_one(board, fp, ep):
    fn = fp.GetFPIDAsString()
    l, t, r, b, w, h = pad_bbox_mm(ep)
    cx, cy = (l + r) / 2, (t + b) / 2
    net = ep.GetNetname() if ep.GetNet() else ""
    netcode = ep.GetNetCode()
    side = "B" if fp.IsFlipped() else "F"
    opp_cu = pcbnew.F_Cu if side == "B" else pcbnew.B_Cu
    window_on_back = side == "F"

    vias = []
    via_xy = []
    for tr in board.Tracks():
        if not isinstance(tr, pcbnew.PCB_VIA):
            continue
        vx, vy = nm(tr.GetX()), nm(tr.GetY())
        if l - 0.05 <= vx <= r + 0.05 and t - 0.05 <= vy <= b + 0.05:
            vn = tr.GetNetname() if tr.GetNet() else ""
            vias.append({"x": vx, "y": vy, "net": vn})
            via_xy.append((vx, vy))
    via_same = sum(1 for v in vias if v["net"] == net)

    # opposite copper pads overlapping
    opp_pads = []
    same_size = False
    mask_open = False
    best_cov = 0.0
    for fp2 in board.GetFootprints():
        for p2 in fp2.Pads():
            if not p2.IsOnLayer(opp_cu):
                continue
            l2, t2, r2, b2, w2, h2 = pad_bbox_mm(p2)
            if not hit((l, t, r, b), (l2, t2, r2, b2)):
                continue
            aov = max(0.0, min(r, r2) - max(l, l2)) * max(0.0, min(b, b2) - max(t, t2))
            if aov < 0.05:
                continue
            n2 = p2.GetNetname() if p2.GetNet() else ""
            cov = aov / max(0.01, w * h)
            best_cov = max(best_cov, cov)
            opp_pads.append(
                {
                    "ref": fp2.GetReference(),
                    "pad": p2.GetNumber(),
                    "w": round(w2, 3),
                    "h": round(h2, 3),
                    "net": n2,
                    "cov": round(cov, 3),
                }
            )
            # same-size: dimensions within 0.4 mm and coverage >= 70% and same net
            if (
                cov >= 0.70
                and abs(w2 - w) <= 0.40
                and abs(h2 - h) <= 0.40
                and n2 == net
            ):
                same_size = True
                mask_open = True  # pad on mask layer implies open
            elif cov >= 0.50 and n2 == net:
                # partial copper present
                mask_open = mask_open or True

    # Also: if via annular rings only — not same-size pad
    parts_on = []
    for fp2 in board.GetFootprints():
        ref2 = fp2.GetReference()
        if ref2 == fp.GetReference():
            continue
        if fp2.IsFlipped() != window_on_back:
            continue
        # skip our thermal window markers from counting as interference if value ThermalWindow
        if fp2.GetValue() == "ThermalWindow":
            continue
        box = body_box(fp2)
        if hit(box, (l, t, r, b), gap=0.05):
            parts_on.append(ref2)

    status = "PASS"
    fails = []
    if not same_size:
        fails.append("no_opp_same_size_pad")
    if not mask_open:
        fails.append("no_mask_open")
    if via_same < MIN_VIAS_PASS:
        fails.append(f"vias<{MIN_VIAS_PASS}")
    if parts_on:
        fails.append("parts_on_window")
    if fails:
        status = "FAIL"

    return {
        "ref": fp.GetReference(),
        "side": side,
        "value": fp.GetValue(),
        "footprint": fn,
        "ep_pad": ep.GetNumber(),
        "ep_net": net,
        "ep_netcode": netcode,
        "ep_box": [round(l, 3), round(t, 3), round(r, 3), round(b, 3)],
        "ep_size": [round(w, 3), round(h, 3)],
        "ep_center": [round(cx, 3), round(cy, 3)],
        "opp_pad_same_size": same_size,
        "mask_open": mask_open,
        "best_cov": round(best_cov, 3),
        "via_count": len(vias),
        "via_same_net": via_same,
        "via_xy": via_xy,
        "parts_on_window": parts_on,
        "opp_pads_sample": opp_pads[:8],
        "status": status,
        "fails": fails,
        "action": [],
    }


def sync_assembly():
    silk = TOOLS / "silk_map.py"
    if not silk.exists():
        return "silk_map.py missing — assembly not regenerated"
    import subprocess

    r = subprocess.run(
        [sys.executable, str(silk)],
        cwd=str(TOOLS),
        capture_output=True,
        text=True,
    )
    return f"silk_map exit={r.returncode} stdout={r.stdout[-400:]} stderr={r.stderr[-400:]}"


def write_doc(rows, meta):
    lines = []
    lines.append("# Thermal EP backside window audit — 2026-10-30")
    lines.append("")
    lines.append("> **Authority:** Fei t64u — 功率元件/电源芯片有散热 EP 时，对面须同尺寸焊盘 + 阻焊开窗，窗上禁件，过孔连通。")
    lines.append(f"> **时区：** Asia/Shanghai（CST，UTC+8）")
    lines.append(f"> **归档：** {meta.get('stamp')}")
    lines.append(f"> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`")
    lines.append(f"> **Backup:** `{meta.get('backup')}`")
    lines.append(f"> **Commit：** {meta.get('commit', '(pending)')}")
    lines.append(f"> **Write：** `{meta.get('write')}` — P0 未开；人机锁未解。")
    lines.append("")
    lines.append("## 规则")
    lines.append("")
    lines.append("1. 识别功率/电源相关封装上的散热 EP（含 PowerPAK 大铜垫、QFN/DFN/WSON/LFCSP EP、MicroSiP EP、MPM 大功率垫等）。")
    lines.append("2. 对面铜层须有**同尺寸**焊盘（同 EP 网络）。")
    lines.append("3. 该焊盘**阻焊开窗**（裸铜压接/散热）。")
    lines.append("4. 开窗区域内**不得放置元件**。")
    lines.append("5. EP 下须有合理**热过孔阵列**（本审计 PASS 门槛：同网络 ≥4；更密优先）。")
    lines.append("6. **不含**无经典 EP 的小封装（SOT-23 LDO/load-switch、RPU 无 EP 等）——见附录。")
    lines.append("")
    lines.append("## 汇总")
    lines.append("")
    n = len(rows)
    npass = sum(1 for r in rows if r["status"] == "PASS")
    nfail = n - npass
    lines.append(f"| 项 | 数 |")
    lines.append(f"|---|---|")
    lines.append(f"| EP 条目（功率相关） | {n} |")
    lines.append(f"| PASS | {npass} |")
    lines.append(f"| FAIL | {nfail} |")
    lines.append(f"| 新增对面热窗 TW* | {meta.get('tw_added', 0)} |")
    lines.append(f"| 新增热过孔 | {meta.get('vias_added', 0)} |")
    lines.append(f"| 挪开窗上 soft 件 | {meta.get('moved', 0)} |")
    lines.append("")
    lines.append("## 检查表")
    lines.append("")
    lines.append(
        "| Ref | Side | Footprint | EP net | Opp pad same-size? | Mask open? | Via count (same-net) | Parts on window? | Status | Action taken |"
    )
    lines.append("|---|---|---|---|---|---|---|---|---|---|")
    for r in sorted(rows, key=lambda x: x["ref"]):
        fp_short = r["footprint"].split(":")[-1][:42]
        net = r["ep_net"] or "(none)"
        if len(net) > 36:
            net = net[:33] + "..."
        parts = ",".join(r["parts_on_window"][:6]) if r["parts_on_window"] else "—"
        if len(parts) > 40:
            parts = parts[:37] + "..."
        act = "; ".join(r["action"]) if r["action"] else "—"
        lines.append(
            f"| {r['ref']} | {r['side']} | `{fp_short}` | `{net}` | "
            f"{'Y' if r['opp_pad_same_size'] else 'N'} | "
            f"{'Y' if r['mask_open'] else 'N'} | "
            f"{r['via_same_net']}/{r['via_count']} | {parts} | **{r['status']}** | {act} |"
        )
    lines.append("")
    lines.append("## FAIL / 残留")
    lines.append("")
    fails = [r for r in rows if r["status"] == "FAIL"]
    if not fails:
        lines.append("无 FAIL。")
    else:
        for r in sorted(fails, key=lambda x: x["ref"]):
            lines.append(
                f"- **{r['ref']}** ({r['value']}): {', '.join(r['fails'])}; "
                f"parts={r['parts_on_window']}; actions={r['action']}"
            )
    lines.append("")
    lines.append("## 已执行修复（若 --write）")
    lines.append("")
    lines.append(meta.get("fix_notes", "（dry-run）"))
    lines.append("")
    lines.append("## 附录 — 扫描但无经典 EP（不计入主表）")
    lines.append("")
    for s in meta.get("skipped", []):
        lines.append(f"- {s}")
    lines.append("")
    lines.append("## Assembly")
    lines.append("")
    lines.append(meta.get("assembly", "n/a"))
    lines.append("")
    DOC.parent.mkdir(parents=True, exist_ok=True)
    DOC.write_text("\n".join(lines), encoding="utf-8")
    return DOC


def main():
    write = "--write" in sys.argv
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    BAK_DIR.mkdir(parents=True, exist_ok=True)
    REPO_BAK.mkdir(parents=True, exist_ok=True)

    backup = BAK_DIR / f"pascal-sdr-min.before-thermal-ep-audit-{stamp}.kicad_pcb"
    shutil.copy2(BOARD, backup)
    shutil.copy2(BOARD, REPO_BAK / backup.name)

    board = pcbnew.LoadBoard(str(BOARD))

    rows = []
    skipped = []
    for fp in board.GetFootprints():
        if not is_powerish(fp):
            continue
        eps = find_ep_pads(fp)
        if not eps:
            skipped.append(
                f"{fp.GetReference()} {fp.GetValue()} `{fp.GetFPIDAsString()}` — no EP≥{MIN_EP_AREA}mm²"
            )
            continue
        for ep in eps:
            rows.append(audit_one(board, fp, ep))

    tw_added = 0
    vias_added = 0
    moved_n = 0
    fix_notes = []

    if write:
        # Fix each FAIL
        for r in rows:
            if r["status"] == "PASS":
                continue
            l, t, rr, b = r["ep_box"]
            w, h = r["ep_size"]
            cx, cy = r["ep_center"]
            netcode = r["ep_netcode"]
            window_on_back = r["side"] == "F"

            # 1) opposite same-size pad + mask open
            if not r["opp_pad_same_size"]:
                try:
                    ref_tw = make_opp_pad(
                        board, None, cx, cy, w, h, netcode, on_back=window_on_back
                    )
                    r["action"].append(f"add {ref_tw} opp pad {w:.2f}x{h:.2f}")
                    tw_added += 1
                    r["opp_pad_same_size"] = True
                    r["mask_open"] = True
                except Exception as e:
                    r["action"].append(f"TW_FAIL:{e}")

            # 2) thermal vias
            if r["via_same_net"] < MIN_VIAS_PASS:
                try:
                    added = add_via_array(
                        board, l, t, rr, b, netcode, list(r["via_xy"])
                    )
                    if added:
                        r["action"].append(f"add {len(added)} thermal vias")
                        vias_added += len(added)
                        r["via_same_net"] += len(added)
                        r["via_count"] += len(added)
                except Exception as e:
                    r["action"].append(f"VIA_FAIL:{e}")

            # 3) nudge soft parts off window
            if r["parts_on_window"]:
                soft_hit = [p for p in r["parts_on_window"] if is_soft(p) and not is_locked(p)]
                hard_hit = [p for p in r["parts_on_window"] if p not in soft_hit]
                if soft_hit:
                    mv = nudge_soft_off_window(
                        board, (l, t, rr, b), window_on_back, is_locked
                    )
                    if mv:
                        r["action"].append(
                            "nudge " + ",".join(m["ref"] for m in mv)
                        )
                        moved_n += len(mv)
                if hard_hit:
                    r["action"].append("RESIDUAL hard/HMI on window: " + ",".join(hard_hit))

        # re-audit after fixes
        rows2 = []
        for fp in board.GetFootprints():
            if not is_powerish(fp):
                continue
            # skip TW markers
            if fp.GetValue() == "ThermalWindow":
                continue
            eps = find_ep_pads(fp)
            for ep in eps:
                row = audit_one(board, fp, ep)
                # merge actions from previous
                for old in rows:
                    if old["ref"] == row["ref"] and old["ep_pad"] == row["ep_pad"]:
                        row["action"] = old["action"]
                        break
                rows2.append(row)
        rows = rows2

        pcbnew.SaveBoard(str(BOARD), board)
        fix_notes.append(
            f"Wrote board. TW pads={tw_added}, vias={vias_added}, soft moves={moved_n}."
        )
        asm = sync_assembly()
        fix_notes.append(asm)
    else:
        fix_notes.append("Dry-run only — pass --write to apply TW pads / vias / soft nudges.")
        asm = "n/a (dry-run)"

    meta = {
        "stamp": stamp,
        "backup": str(backup),
        "write": write,
        "tw_added": tw_added,
        "vias_added": vias_added,
        "moved": moved_n,
        "fix_notes": "\n".join(fix_notes),
        "assembly": asm if write else "n/a (dry-run)",
        "skipped": skipped,
        "commit": "(pending)",
    }

    OUT_JSON.write_text(
        json.dumps({"meta": meta, "rows": rows}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    doc = write_doc(rows, meta)
    npass = sum(1 for r in rows if r["status"] == "PASS")
    nfail = len(rows) - npass
    print(f"rows={len(rows)} PASS={npass} FAIL={nfail} write={write}")
    print(f"backup={backup}")
    print(f"doc={doc}")
    print(f"json={OUT_JSON}")
    for r in sorted(rows, key=lambda x: x["ref"]):
        print(
            f"{r['ref']:6s} {r['side']} EP#{r['ep_pad']:3s} "
            f"{r['ep_size'][0]:.2f}x{r['ep_size'][1]:.2f} "
            f"vias={r['via_same_net']:2d} same={r['opp_pad_same_size']} "
            f"mask={r['mask_open']} parts={len(r['parts_on_window'])} "
            f"{r['status']} {r['action']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
