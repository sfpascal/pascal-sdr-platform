"""LS low-speed trial + F24 entry copper TRIAL draft (2026-10-26).

Authority: Fei t40u + parent LS/F24 brief.
- LS: reconnect short unconnected low-speed / sense-enable / HMI control nets
  after CY Pass3. No LPDDR/JESD/RF/GTH/USB3/PCIe/SYNCIN final. No power pours.
- F24: short thick local stubs / pad-to-pad fanout around TVS1800 (D0101/D0102),
  SQJQ980EL (Q0110), SMAJ24CA (D0113) ONLY. Documented TRIAL — NOT copper GO.
  Does not widen freeze docs. UIS remains OPEN.
- Soft courtyard: quick shove of soft parts overlapping hard_soft near Pass3 moves.
  Never move HMI / entry structural / SoC/ADRV/LPDDR locks.

Dry-run default; --write saves PCB + JSON + MD.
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

ROOT = Path(__file__).resolve().parents[3]
BOARD = ROOT / "hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb"
OUT_JSON = Path(r"D:/pascal-build/pcb/ls_f24_trial_route.json")
BAK_DIR = Path(r"D:/pascal-build/pcb")
DOC = ROOT / "docs/specs/ls-f24-trial-route-2026-10-26.md"
REPO_BAK = ROOT / "hardware/kicad/pascal-sdr-min/_bak"

LS_W = 0.15
F24_W = 0.60  # thick TRIAL stub — not final ampacity claim
VIA_DRILL = 0.20
VIA_SIZE = 0.45
MAX_LS_MM = 12.0

# Explicit LS pairs: (net, refA, padA, refB, padB) — same-side preferred
LS_PAIRS = [
    # HMI / fan / LED / keys / I2C local
    ("/SUPV.FAN_TACH", "R0189", "2", "R1321", "2"),
    ("/SUPV.FAN_PWM", "R1320", "2", "J1202", "4"),  # may miss; validated at runtime
    ("/M5_PERIPH/12_hmi/LED_DOUT", "D1201", "3", "D1202", "1"),
    ("/M5_PERIPH/12_hmi/RTC_SDA", "R1324", "2", "U1211", "4"),
    ("/M5_PERIPH/12_hmi/RTC_SCL", "R1323", "2", "U1210", "6"),
    ("/I2C0.SCL", "U1204", "2", "U1205", "2"),
    ("/I2C0.SDA", "U0110", "A4", "U0402", "4"),
    ("/HMI_IO.TEMP_ALERT_N", "U1204", "3", "U1205", "3"),
    ("/HMI_IO.USER_KEY_N", "SW1202", "1", "C0704", "1"),
    ("/SUPV.PWR_KEY", "R1316", "2", "U0114", "6"),
    ("/M5_PERIPH/12_hmi/PCA_EN", "U1210", "7", "C1321", "1"),
    # Power good / enables / resets (control, not SW/power pour)
    ("/PWRCTL.OCXO_EN", "R0439", "1", "TP0367", "1"),
    ("/M1_POWER/02b_power_core/PG_MPM", "U0208", "1", "U0209", "1"),
    ("/M1_POWER/03_power_rf_clk/PG_2V5", "TP0363", "1", "R0406", "2"),
    ("/M1_POWER/03_power_rf_clk/PG_3V6", "U0303", "1", "R0403", "2"),
    ("/M1_POWER/03_power_rf_clk/PG_1P3A", "U0308", "11", "U0312", "15"),
    ("/CLK_CTL.AD9528_RESET_B", "R0487", "1", "U0410", "4"),
    ("/ADRV_CTL.RESET_B", "TP0961", "1", "R0603", "1"),
    ("/PWRCTL.RF_EN", "U0311", "1", "U0301", "7"),
    ("/M2.REFCLK_OE_N", "R0496", "2", "U0403", "19"),
    ("/M2_CLOCK/04_clocks/9FGV_CKPWRGD", "R0493", "2", "U0403", "22"),
    ("/M1_POWER/02_power_digital/1V8_ENSW", "R0204", "1", "R0203", "2"),
    ("/SYS_PG", "U0203", "23", "TP0162", "1"),
    # Entry low-speed sense (ADC / SBU / LDO strap) — thin LS, not VBUS
    ("/M1_POWER/01_power_entry/C2_ADCIN4", "R0141", "1", "R0140", "2"),
    ("/M1_POWER/01_power_entry/C1_LDO_3V3", "R0122", "1", "R0127", "1"),
    ("/M1_POWER/01_power_entry/C2_LDO_3V3", "R0133", "1", "R0134", "1"),
    ("/M1_POWER/01_power_entry/C1_ADCIN3", "R0128", "1", "R0127", "2"),
    ("/M1_POWER/01_power_entry/C1_ADCIN4", "R0130", "1", "R0129", "2"),
    ("/M1_POWER/01_power_entry/C1_ADCIN1", "R0124", "1", "U0101", "2"),
]

# Extra auto-discover patterns for same-side short pairs if explicit miss
AUTO_NET_RX = re.compile(
    r"(FAN_PWM|FAN_TACH|LED_DOUT|RTC_SDA|RTC_SCL|PCA_EN|"
    r"USER_KEY|RST_KEY|PWR_KEY|TEMP_ALERT|"
    r"PG_MPM|PG_2V5|PG_3V6|PG_1P3A|SYS_PG|"
    r"OCXO_EN|RF_EN|SSD_PWR_EN|1V8_ENSW|"
    r"AD9528_RESET|ADRV_CTL\.RESET|REFCLK_OE|CKPWRGD|"
    r"I2C0\.(SDA|SCL)|SGM_EN)",
    re.I,
)

LOCK_MOVE = re.compile(
    r"^(J1201|J1202|J0101|J0102|J0103|U0101|U0102|U0501|U0701|U0901|"
    r"SW120\d|MH\d+|FID\d+|R0110|Q0110|D0113|D0101|D0102)$"
)
SOFT = re.compile(r"^(TP|C|R|D|FB)\d")
MOVED_HARD = {"L0201", "L0202", "L0203", "L0204", "L0302", "L0304", "U0204", "U0214",
              "U0303", "U0307", "U0309", "U0403", "Y0403"}


def pad_xy(fp, number: str):
    for p in fp.Pads():
        if p.GetNumber() == str(number):
            return pcbnew.ToMM(p.GetPosition().x), pcbnew.ToMM(p.GetPosition().y)
    raise RuntimeError(f"{fp.GetReference()} missing pad {number}")


def netcode(board, name):
    n = board.FindNet(name)
    return n.GetNetCode() if n else 0


def add_track(board, nc, x0, y0, x1, y1, layer, width):
    if abs(x0 - x1) < 1e-6 and abs(y0 - y1) < 1e-6:
        return None
    t = pcbnew.PCB_TRACK(board)
    t.SetStart(pcbnew.VECTOR2I_MM(x0, y0))
    t.SetEnd(pcbnew.VECTOR2I_MM(x1, y1))
    t.SetLayer(layer)
    try:
        t.SetWidth(pcbnew.FromMM(width))
    except TypeError:
        t.SetWidth(layer, pcbnew.FromMM(width))
    if nc:
        t.SetNetCode(nc)
    board.Add(t)
    return [[round(x0, 3), round(y0, 3)], [round(x1, 3), round(y1, 3)]]


def add_manhattan(board, nc, x0, y0, x1, y1, layer, width):
    segs = []
    pts = [(x0, y0)]
    if abs(x1 - x0) > 1e-4 and abs(y1 - y0) > 1e-4:
        # prefer shorter first leg
        if abs(x1 - x0) <= abs(y1 - y0):
            pts.append((x1, y0))
        else:
            pts.append((x0, y1))
    pts.append((x1, y1))
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        s = add_track(board, nc, ax, ay, bx, by, layer, width)
        if s:
            segs.append(s)
    return segs


def add_via_fb(board, nc, x, y):
    v = pcbnew.PCB_VIA(board)
    v.SetPosition(pcbnew.VECTOR2I_MM(x, y))
    v.SetViaType(pcbnew.VIATYPE_THROUGH)
    v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
    v.SetDrill(pcbnew.FromMM(VIA_DRILL))
    dia = pcbnew.FromMM(VIA_SIZE)
    for lay in (pcbnew.F_Cu, pcbnew.B_Cu):
        try:
            v.SetWidth(lay, dia)
        except Exception:
            pass
    try:
        v.SetWidth(dia)
    except Exception:
        pass
    if nc:
        v.SetNetCode(nc)
    try:
        v.SanitizeLayers()
    except Exception:
        pass
    board.Add(v)
    return [round(x, 3), round(y, 3)]


def layer_for_fp(fp):
    return pcbnew.B_Cu if fp.IsFlipped() else pcbnew.F_Cu


def try_pair(board, by, net, ra, pa, rb, pb, width=LS_W, allow_via=True):
    if ra not in by or rb not in by:
        return {"net": net, "status": "MISSING_FP", "a": f"{ra}.{pa}", "b": f"{rb}.{pb}"}
    fa, fb = by[ra], by[rb]
    try:
        x0, y0 = pad_xy(fa, pa)
        x1, y1 = pad_xy(fb, pb)
    except RuntimeError as e:
        return {"net": net, "status": "MISSING_PAD", "detail": str(e)}
    dist = math.hypot(x1 - x0, y1 - y0)
    if dist > MAX_LS_MM:
        return {"net": net, "status": "TOO_FAR", "a": f"{ra}.{pa}", "b": f"{rb}.{pb}", "dist": round(dist, 3)}
    nc = netcode(board, net)
    same = fa.IsFlipped() == fb.IsFlipped()
    if same:
        layer = layer_for_fp(fa)
        segs = add_manhattan(board, nc, x0, y0, x1, y1, layer, width)
        return {
            "net": net, "status": "ROUTED", "a": f"{ra}.{pa}", "b": f"{rb}.{pb}",
            "dist": round(dist, 3), "layer": "B.Cu" if fa.IsFlipped() else "F.Cu",
            "width_mm": width, "segments": segs, "via": None,
        }
    if not allow_via:
        return {"net": net, "status": "CROSS_SIDE_SKIP", "a": f"{ra}.{pa}", "b": f"{rb}.{pb}", "dist": round(dist, 3)}
    vx, vy = (x0 + x1) / 2, (y0 + y1) / 2
    segs_a = add_manhattan(board, nc, x0, y0, vx, vy, layer_for_fp(fa), width)
    via = add_via_fb(board, nc, vx, vy)
    segs_b = add_manhattan(board, nc, vx, vy, x1, y1, layer_for_fp(fb), width)
    return {
        "net": net, "status": "VIA_ROUTED", "a": f"{ra}.{pa}", "b": f"{rb}.{pb}",
        "dist": round(dist, 3), "width_mm": width,
        "segments_a": segs_a, "segments_b": segs_b, "via": via,
    }


def f24_local_fanout(board, by):
    """Short thick TRIAL stubs on entry footprints only. Not GO."""
    stubs = []
    # Q0110: stitch same-net signal pads with short thick tracks (NF_CS 2-3)
    if "Q0110" in by:
        fp = by["Q0110"]
        # pad 2 and 3 both NF_CS — local stitch
        try:
            x2, y2 = pad_xy(fp, "2")
            x3, y3 = pad_xy(fp, "3")
            net = "/M1_POWER/01b_vin_efuse/NF_CS"
            segs = add_manhattan(board, netcode(board, net), x2, y2, x3, y3, pcbnew.F_Cu, F24_W)
            stubs.append({"ref": "Q0110", "net": net, "kind": "pad_stitch", "pads": "2-3",
                          "status": "TRIAL", "width_mm": F24_W, "segments": segs,
                          "note": "PowerPAK dual CS pads local stitch — TRIAL not GO"})
        except RuntimeError as e:
            stubs.append({"ref": "Q0110", "status": "FAIL", "detail": str(e)})
        # pad 5 NF_IN short stub toward D0113 (west)
        try:
            x5, y5 = pad_xy(fp, "5")
            net = "/M1_POWER/01b_vin_efuse/NF_IN"
            x_stub = x5 - 2.5
            segs = add_track(board, netcode(board, net), x5, y5, x_stub, y5, pcbnew.F_Cu, F24_W)
            stubs.append({"ref": "Q0110", "net": net, "kind": "escape_stub", "pad": "5",
                          "status": "TRIAL", "width_mm": F24_W,
                          "segments": [segs] if segs else [],
                          "note": "NF_IN west stub toward SMAJ — TRIAL"})
        except RuntimeError as e:
            stubs.append({"ref": "Q0110", "status": "FAIL", "detail": str(e)})
        # pad 6 NF_D2 short stub toward R0110 (west)
        try:
            x6, y6 = pad_xy(fp, "6")
            net = "/M1_POWER/01b_vin_efuse/NF_D2"
            x_stub = x6 - 2.5
            segs = add_track(board, netcode(board, net), x6, y6, x_stub, y6, pcbnew.F_Cu, F24_W)
            stubs.append({"ref": "Q0110", "net": net, "kind": "escape_stub", "pad": "6",
                          "status": "TRIAL", "width_mm": F24_W,
                          "segments": [segs] if segs else [],
                          "note": "NF_D2 west stub toward sense path — TRIAL"})
        except RuntimeError as e:
            stubs.append({"ref": "Q0110", "status": "FAIL", "detail": str(e)})
        # gates G1/G2 short stubs east (control, thinner ok but keep F24_W for visibility of TRIAL)
        for padn, net in (("1", "/M1_POWER/01b_vin_efuse/NF_G1"), ("4", "/M1_POWER/01b_vin_efuse/NF_G2")):
            try:
                x, y = pad_xy(fp, padn)
                x_stub = x + 1.5
                segs = add_track(board, netcode(board, net), x, y, x_stub, y, pcbnew.F_Cu, 0.30)
                stubs.append({"ref": "Q0110", "net": net, "kind": "gate_stub", "pad": padn,
                              "status": "TRIAL", "width_mm": 0.30,
                              "segments": [segs] if segs else [],
                              "note": "gate local stub — TRIAL"})
            except RuntimeError as e:
                stubs.append({"ref": "Q0110", "pad": padn, "status": "FAIL", "detail": str(e)})

    # D0113 SMAJ24CA: NF_IN pad1 stub east toward Q0110
    if "D0113" in by:
        fp = by["D0113"]
        try:
            x1, y1 = pad_xy(fp, "1")
            net = "/M1_POWER/01b_vin_efuse/NF_IN"
            x_stub = x1 + 2.0
            segs = add_track(board, netcode(board, net), x1, y1, x_stub, y1, pcbnew.F_Cu, F24_W)
            stubs.append({"ref": "D0113", "net": net, "kind": "escape_stub", "pad": "1",
                          "status": "TRIAL", "width_mm": F24_W,
                          "segments": [segs] if segs else [],
                          "note": "SMAJ NF_IN east stub — TRIAL not GO / not UIS"})
        except RuntimeError as e:
            stubs.append({"ref": "D0113", "status": "FAIL", "detail": str(e)})

    # D0101 / D0102 TVS1800 on B.Cu: stitch VBUS pads + short stub toward connector
    for ref, vbus_net, stub_dx in (
        ("D0101", "/USB_C1.VBUS", 0.0),
        ("D0102", "/M1_POWER/01_power_entry/C2_VBUS", 0.0),
    ):
        if ref not in by:
            stubs.append({"ref": ref, "status": "MISSING_FP"})
            continue
        fp = by[ref]
        try:
            # pads 4,5,6 are VBUS — stitch 4-5-6
            pts = [pad_xy(fp, n) for n in ("4", "5", "6")]
            nc = netcode(board, vbus_net)
            segs_all = []
            for (ax, ay), (bx, by_) in zip(pts, pts[1:]):
                s = add_track(board, nc, ax, ay, bx, by_, pcbnew.B_Cu, F24_W)
                if s:
                    segs_all.append(s)
            stubs.append({"ref": ref, "net": vbus_net, "kind": "vbus_pad_stitch",
                          "pads": "4-5-6", "status": "TRIAL", "width_mm": F24_W,
                          "layer": "B.Cu", "segments": segs_all,
                          "note": "TVS1800 VBUS pad stitch B.Cu — TRIAL draft, NOT entry copper GO"})
            # short stub from pad5 toward +Y (connector side ~193)
            x5, y5 = pts[1]
            y_stub = y5 - 1.5  # toward north if connector is south... J is at y~193, TVS at ~185-190
            # D0101 at y184, J at 193 → stub +Y toward connector
            y_stub = y5 + 1.8
            s = add_track(board, nc, x5, y5, x5, y_stub, pcbnew.B_Cu, F24_W)
            stubs.append({"ref": ref, "net": vbus_net, "kind": "escape_stub", "pad": "5",
                          "status": "TRIAL", "width_mm": F24_W, "layer": "B.Cu",
                          "segments": [s] if s else [],
                          "note": "TVS VBUS stub toward Type-C bay — TRIAL"})
            # GND pads 1-2-3 stitch
            gpts = [pad_xy(fp, n) for n in ("1", "2", "3")]
            gnc = netcode(board, "GND")
            gsegs = []
            for (ax, ay), (bx, by_) in zip(gpts, gpts[1:]):
                s = add_track(board, gnc, ax, ay, bx, by_, pcbnew.B_Cu, F24_W)
                if s:
                    gsegs.append(s)
            stubs.append({"ref": ref, "net": "GND", "kind": "gnd_pad_stitch",
                          "pads": "1-2-3", "status": "TRIAL", "width_mm": F24_W,
                          "layer": "B.Cu", "segments": gsegs,
                          "note": "TVS GND pad stitch — TRIAL"})
        except RuntimeError as e:
            stubs.append({"ref": ref, "status": "FAIL", "detail": str(e)})
    return stubs


def soft_courtyard_cleanup(board, by):
    """Nudge only softs whose courtyard clearly intersects MOVED_HARD.

    Quick wins only: skip display R130x / entry D01xx / probe TPs; cap 18.
    Never move locks.
    """
    nm = pcbnew.ToMM
    moves = []
    skip_soft = re.compile(r"^(R130\d|D010\d|D0113|TP0463|TP096[2-5]|C13\d{2})$")
    hards = [by[r] for r in MOVED_HARD if r in by]
    candidates = []
    for soft in board.GetFootprints():
        ref = soft.GetReference()
        if not SOFT.match(ref) or LOCK_MOVE.match(ref) or skip_soft.match(ref):
            continue
        # prefer courtyard shape if present
        try:
            sc = soft.GetCourtyard(pcbnew.F_CrtYd if not soft.IsFlipped() else pcbnew.B_CrtYd)
            sb = sc.BBox() if sc and not sc.IsEmpty() else soft.GetBoundingBox(False, False)
        except Exception:
            sb = soft.GetBoundingBox(False, False)
        for hard in hards:
            if soft.IsFlipped() != hard.IsFlipped():
                continue
            try:
                hc = hard.GetCourtyard(pcbnew.F_CrtYd if not hard.IsFlipped() else pcbnew.B_CrtYd)
                hb = hc.BBox() if hc and not hc.IsEmpty() else hard.GetBoundingBox(False, False)
            except Exception:
                hb = hard.GetBoundingBox(False, False)
            if not sb.Intersects(hb):
                continue
            sx, sy = nm(soft.GetPosition().x), nm(soft.GetPosition().y)
            hx, hy = nm(hard.GetPosition().x), nm(hard.GetPosition().y)
            d = math.hypot(sx - hx, sy - hy)
            if d > 8.0:
                continue
            candidates.append((d, soft, hard, sx, sy, hx, hy))
            break
    candidates.sort(key=lambda x: x[0])
    seen_soft = set()
    for d, soft, hard, sx, sy, hx, hy in candidates:
        if soft.GetReference() in seen_soft:
            continue
        if len(moves) >= 18:
            break
        dx, dy = sx - hx, sy - hy
        if abs(dx) < 1e-6 and abs(dy) < 1e-6:
            dx = 1.0
        if abs(dx) >= abs(dy):
            nx = sx + (1.6 if dx >= 0 else -1.6)
            ny = sy
        else:
            nx = sx
            ny = sy + (1.6 if dy >= 0 else -1.6)
        soft.SetPosition(pcbnew.VECTOR2I_MM(nx, ny))
        seen_soft.add(soft.GetReference())
        moves.append({
            "soft": soft.GetReference(),
            "hard": hard.GetReference(),
            "from": [round(sx, 3), round(sy, 3)],
            "to": [round(nx, 3), round(ny, 3)],
            "side": "B" if soft.IsFlipped() else "F",
            "status": "SHOVED",
            "dist_before": round(d, 3),
        })
    return moves


def discover_fan_pwm(board, by):
    """Find FAN_PWM pads if explicit pair pads wrong."""
    netname = "/SUPV.FAN_PWM"
    pads = []
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if p.GetNetname() == netname:
                pads.append((fp.GetReference(), p.GetNumber(),
                             pcbnew.ToMM(p.GetPosition().x), pcbnew.ToMM(p.GetPosition().y),
                             fp.IsFlipped()))
    return pads


def write_doc(result):
    lines = [
        "# LS 低速试布 + F24 入口铜 TRIAL 草稿 — 2026-10-26",
        "",
        "> **Authority:** Fei t40u `1.13 LS` + `1.5/3.1 F24` bot尝试布线；parent LS/F24 brief。",
        "> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`",
        "> **Tool:** `hardware/kicad/tools/ls_f24_trial_route.py`",
        f"> **JSON:** `{OUT_JSON}`",
        f"> **Time:** {result.get('timestamp_local')}",
        "",
        "## Gate statement (unchanged)",
        "",
        "- **入口大电流铜 = NO-GO**（本文件仅为 TRIAL 草稿，**不**抬升 freeze / 不宣称 UIS 完成）。",
        "- F24 PAD 纸面比对此前 **COND PASS**；UIS 台架仍 **OPEN**。",
        "- RF / JESD / LPDDR / SYNCIN / GTH / USB3 / PCIe 最终铜、电源岛最终铜、placement freeze / 发板 → 仍 **NO-GO**。",
        "- 供应门 **CLOSED**。",
        "- 「bot 尝试布线」≠ 自动铜 GO。",
        "",
        "## Summary counts",
        "",
        f"| Metric | Count |",
        f"|---|---:|",
        f"| LS ROUTED (same-side) | {result['counts']['ls_routed']} |",
        f"| LS VIA_ROUTED | {result['counts']['ls_via']} |",
        f"| LS skipped / blockers | {result['counts']['ls_blocked']} |",
        f"| F24 TRIAL stubs/stitches | {result['counts']['f24_trial']} |",
        f"| Soft courtyard shoves | {result['counts']['soft_shoves']} |",
        f"| Track segments added (approx) | {result['counts']['segments_added']} |",
        f"| Vias added | {result['counts']['vias_added']} |",
        "",
    ]
    if result.get("backup"):
        lines += [f"**Backup:** `{result['backup']}`", ""]
    lines += [
        "## 1) LS — low-speed CONDITIONAL GO trial",
        "",
        "Scope: I2C/UART-ish / GPIO / LED / fan PWM-TACH / PG / EN / RESET / local sense straps.",
        "Prefer reconnecting ratsnest after CY Pass3 inductor/IC moves. **No power plane pour.**",
        "",
        "| Net | Status | A | B | Dist mm | Note |",
        "|---|---|---|---|---:|---|",
    ]
    for r in result["ls_routes"]:
        note = r.get("layer") or r.get("detail") or r.get("status")
        lines.append(
            f"| `{r.get('net','')}` | {r.get('status')} | {r.get('a','')} | {r.get('b','')} | {r.get('dist','')} | {note} |"
        )
    lines += [
        "",
        "### LS blockers",
        "",
    ]
    for b in result.get("ls_blockers", []):
        lines.append(f"- {b}")
    lines += [
        "",
        "## 2) F24 — entry copper TRIAL draft (NOT GO)",
        "",
        "Footprints only: **D0101/D0102** (TVS1800), **Q0110** (SQJQ980EL), **D0113** (SMAJ24CA).",
        "Short thick local pad stitches / escape stubs. **No** claim of ampacity, UIS, or freeze lift.",
        "",
        "| Ref | Kind | Net | Status | Width mm | Note |",
        "|---|---|---|---|---:|---|",
    ]
    for s in result["f24_stubs"]:
        lines.append(
            f"| {s.get('ref')} | {s.get('kind','')} | `{s.get('net','')}` | {s.get('status')} | {s.get('width_mm','')} | {s.get('note', s.get('detail',''))} |"
        )
    lines += [
        "",
        "### F24 explicit non-claims",
        "",
        "- Not entry high-current copper GO.",
        "- Not UIS / surge bench complete.",
        "- Not permission to widen `application-freeze-table` or blocked-items copper gates.",
        "- Reload + DRC required; expect cleanup vs courtyard / zone keepouts.",
        "",
        "## 3) Soft courtyard quick wins",
        "",
        "| Soft | Away from hard | From | To | Side |",
        "|---|---|---|---|---|",
    ]
    for m in result.get("soft_moves", []):
        lines.append(
            f"| {m['soft']} | {m['hard']} | {m['from']} | {m['to']} | {m['side']} |"
        )
    if not result.get("soft_moves"):
        lines.append("| — | — | — | — | no quick shove applied |")
    lines += [
        "",
        "## Frozen / not touched",
        "",
    ]
    for x in result["frozen_not_touched"]:
        lines.append(f"- {x}")
    lines += [
        "",
        "## Next",
        "",
        "1. Reload Pcbnew from disk; run DRC on new LS tracks + F24 TRIAL stubs.",
        "2. Fei: review F24 TRIAL geometry; keep gate NO-GO until UIS + explicit copper GO.",
        "3. Continue LS on remaining short PG/EN/I2C after DRC cleanup.",
        "4. Do **not** pour VIN/VBUS planes or claim entry GO from this pass.",
        "",
        "## Revision",
        "",
        "| Date | Change |",
        "|---|---|",
        "| 2026-10-26 | Initial LS + F24 TRIAL after CY Pass3 |",
        "",
    ]
    DOC.write_text("\n".join(lines), encoding="utf-8")
    print("DOC", DOC)


def main() -> int:
    write = "--write" in sys.argv
    board = pcbnew.LoadBoard(str(BOARD))
    by = {f.GetReference(): f for f in board.GetFootprints()}
    tracks_before = sum(1 for t in board.GetTracks() if t.GetClass() == "PCB_TRACK")
    vias_before = sum(1 for t in board.GetTracks() if t.GetClass() == "PCB_VIA")

    # Fix FAN_PWM pair if J1202 pad known
    fan_pads = discover_fan_pwm(board, by)
    print("FAN_PWM pads:", fan_pads)
    ls_pairs = list(LS_PAIRS)
    # replace FAN_PWM entry with best short same-side pair among discovered pads
    ls_pairs = [p for p in ls_pairs if "FAN_PWM" not in p[0]]
    if len(fan_pads) >= 2:
        # pick closest distinct-ref same-side
        best = None
        for i in range(len(fan_pads)):
            for j in range(i + 1, len(fan_pads)):
                r1, p1, x1, y1, f1 = fan_pads[i]
                r2, p2, x2, y2, f2 = fan_pads[j]
                if r1 == r2:
                    continue
                d = math.hypot(x2 - x1, y2 - y1)
                if d > MAX_LS_MM:
                    continue
                score = (0 if f1 == f2 else 1, d)
                if best is None or score < best[0]:
                    best = (score, r1, p1, r2, p2)
        if best:
            _, r1, p1, r2, p2 = best
            ls_pairs.append(("/SUPV.FAN_PWM", r1, p1, r2, p2))

    ls_routes = []
    seen = set()
    for net, ra, pa, rb, pb in ls_pairs:
        key = (net, ra, pa, rb, pb)
        if key in seen:
            continue
        seen.add(key)
        # skip if net already has many tracks (already routed)
        ntracks = sum(1 for t in board.GetTracks() if t.GetNetname() == net and t.GetClass() == "PCB_TRACK")
        if ntracks >= 4:
            ls_routes.append({"net": net, "status": "ALREADY_DENSE", "a": f"{ra}.{pa}", "b": f"{rb}.{pb}", "tracks": ntracks})
            continue
        r = try_pair(board, by, net, ra, pa, rb, pb, width=LS_W, allow_via=True)
        ls_routes.append(r)
        print(r.get("status"), net, r.get("a"), "->", r.get("b"), "d=", r.get("dist"))

    f24_stubs = f24_local_fanout(board, by)
    for s in f24_stubs:
        print("F24", s.get("ref"), s.get("kind"), s.get("status"), s.get("net", ""))

    soft_moves = soft_courtyard_cleanup(board, by)
    print("soft shoves", len(soft_moves))

    tracks_after = sum(1 for t in board.GetTracks() if t.GetClass() == "PCB_TRACK")
    vias_after = sum(1 for t in board.GetTracks() if t.GetClass() == "PCB_VIA")
    seg_added = tracks_after - tracks_before
    via_added = vias_after - vias_before

    ls_blockers = []
    for r in ls_routes:
        if r["status"] not in ("ROUTED", "VIA_ROUTED"):
            ls_blockers.append(f"{r.get('status')}: {r.get('net')} {r.get('a','')}->{r.get('b','')} {r.get('detail','')}")

    result = {
        "authority": "Fei t40u LS + F24 TRIAL (not copper GO)",
        "board": str(BOARD),
        "write": write,
        "timestamp_local": datetime.now().strftime("%Y-%m-%d %H:%M:%S Asia/Shanghai"),
        "counts": {
            "ls_routed": sum(1 for r in ls_routes if r["status"] == "ROUTED"),
            "ls_via": sum(1 for r in ls_routes if r["status"] == "VIA_ROUTED"),
            "ls_blocked": sum(1 for r in ls_routes if r["status"] not in ("ROUTED", "VIA_ROUTED")),
            "f24_trial": sum(1 for s in f24_stubs if s.get("status") == "TRIAL"),
            "soft_shoves": len(soft_moves),
            "segments_added": seg_added,
            "vias_added": via_added,
            "tracks_before": tracks_before,
            "tracks_after": tracks_after,
        },
        "ls_routes": ls_routes,
        "ls_blockers": ls_blockers,
        "f24_stubs": f24_stubs,
        "soft_moves": soft_moves,
        "fan_pwm_pads": [
            {"ref": r, "pad": p, "xy": [x, y], "flipped": f} for r, p, x, y, f in fan_pads
        ],
        "frozen_not_touched": [
            "J1201/J1202/SW120* positions (HMI)",
            "J0101/J0102/U0101/U0102/R0110 structural positions",
            "RF / JESD / LPDDR / SYNCIN / GTH / USB3 / PCIe final copper",
            "entry high-current copper GO / UIS close",
            "power-island final copper / pours",
            "placement freeze / fab release",
            "application-freeze-table copper gate text (not widened to GO)",
        ],
        "gate": {
            "entry_high_current_copper": "NO-GO (TRIAL draft only)",
            "f24_pad_paper": "COND PASS (prior)",
            "f24_uis": "OPEN",
            "ls_admission": "CONDITIONAL GO trial executed",
        },
    }

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    if write:
        try:
            # touch-lock check
            stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
            bak = BAK_DIR / f"pascal-sdr-min.before-ls-f24-{stamp}.kicad_pcb"
            shutil.copy2(BOARD, bak)
            REPO_BAK.mkdir(parents=True, exist_ok=True)
            shutil.copy2(BOARD, REPO_BAK / f"pascal-sdr-min.kicad_pcb.bak-ls-f24-{stamp}")
            board.Save(str(BOARD))
            result["backup"] = str(bak)
            write_doc(result)
            print("SAVED", BOARD)
            print("BACKUP", bak)
        except Exception as e:
            raise SystemExit(f"PCB locked — quit KiCad first: {e}")
    else:
        print("DRY-RUN only (no Save)")
        # still write JSON for inspection
    OUT_JSON.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print("JSON", OUT_JSON)
    print("COUNTS", result["counts"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
