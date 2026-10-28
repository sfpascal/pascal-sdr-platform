"""RF / power-island / high-speed TRIAL local fanout (2026-10-26).

Authority: Fei t40u confirmation package + parent brief (authorized bot 尝试布线).
TRIAL ≠ copper GO. Does NOT lift NO-GO in freeze docs. No plane pours.
No long RF to antenna/GPPO. No JESD/LPDDR length-matched HS.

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
# Allow running from D:/pascal-build/pcb copy
if not (ROOT / "hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb").exists():
    ROOT = Path(r"C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform")

BOARD = ROOT / "hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb"
OUT_JSON = Path(r"D:/pascal-build/pcb/rf_pwr_hs_trial_fanout.json")
BAK_DIR = Path(r"D:/pascal-build/pcb")
DOC = ROOT / "docs/specs/rf-power-hs-trial-fanout-2026-10-26.md"
REPO_BAK = ROOT / "hardware/kicad/pascal-sdr-min/backups"

PWR_W = 0.40   # SW/L/Cout TRIAL width — not ampacity claim
RF_W = 0.20    # local π / 100pF stubs
MAX_PWR_MM = 12.0
MAX_RF_MM = 5.0

# Power SW→L and L→Cout pairs (same-side only). Skip SW2 (~20 mm after CY wrap).
PWR_PAIRS = [
    # TPS65400 SW3/SW4 short (CY Pass3 placed L near SW3/4)
    ("/M1_POWER/02_power_digital/SW3", "U0203", "29", "L0203", "1", PWR_W),
    ("/M1_POWER/02_power_digital/SW4", "U0203", "32", "L0204", "1", PWR_W),
    # SW1 ~10 mm — still local TRIAL; SW2 skipped (too far)
    ("/M1_POWER/02_power_digital/SW1", "U0203", "4", "L0201", "1", PWR_W),
    # SSD / 3V6 bucks after CY move
    ("/M1_POWER/03_power_rf_clk/U0302_SW", "U0302", "2", "L0302", "1", PWR_W),
    ("3V6_PRE", "L0302", "2", "C0458", "1", PWR_W),
    ("/M1_POWER/03_power_rf_clk/U0304_SW", "U0304", "2", "L0304", "1", PWR_W),
    ("3V3_SSD", "L0304", "2", "C0417", "1", PWR_W),
    # Cout near L0203 only (L0201/L0202 have no Cout ≤12 mm)
    ("1.8V_DIG", "L0203", "2", "C0569", "1", PWR_W),
]

# U0203 multi-SW pad stitches (local on IC)
PWR_STITCHES = [
    ("/M1_POWER/02_power_digital/SW1", "U0203", ["2", "3", "4"]),
    ("/M1_POWER/02_power_digital/SW2", "U0203", ["9", "10", "11"]),
]

# RF local π / 100pF stubs only (same-side ≤5 mm). Exclude ANT / GPPO / SE long launch.
RF_PAIRS = [
    # 100pF C0G ↔ adjacent DNP on match nets
    ("/M4_RF/10_adrv9009_rf/RX1_M", "C1126", "2", "C1127", "1", RF_W),
    ("/M4_RF/10_adrv9009_rf/TX2_M", "C1119", "2", "C1120", "1", RF_W),
    # π placeholder: 0Ω ↔ DNP caps (local only)
    ("/M4_RF/10_adrv9009_rf/TX2_P", "C1113", "1", "R1104", "1", RF_W),
    ("/M4_RF/10_adrv9009_rf/TX2_N", "C1113", "2", "R1105", "1", RF_W),
    ("/M4_RF/10_adrv9009_rf/TX1_BP", "C1105", "1", "R1101", "2", RF_W),
    ("/M4_RF/10_adrv9009_rf/TX2_BN", "C1114", "2", "R1105", "2", RF_W),
    ("/M4_RF/10_adrv9009_rf/TX2_BP", "C1114", "1", "R1104", "2", RF_W),
    ("/M4_RF/10_adrv9009_rf/TX1_BN", "C1105", "2", "R1102", "2", RF_W),
    ("/M4_RF/10_adrv9009_rf/ORX1_P", "C1136", "1", "R1113", "1", RF_W),
    ("/M4_RF/10_adrv9009_rf/ORX1_N", "C1136", "2", "R1114", "1", RF_W),
    ("/M4_RF/10_adrv9009_rf/ORX1_BN", "C1137", "2", "R1114", "2", RF_W),
    ("/M4_RF/10_adrv9009_rf/ORX1_BP", "C1137", "1", "R1113", "2", RF_W),
    ("/M4_RF/10_adrv9009_rf/ORX2_N", "C1143", "2", "R1117", "1", RF_W),
    ("/M4_RF/10_adrv9009_rf/ORX2_BP", "C1144", "1", "R1116", "2", RF_W),
    ("/M4_RF/10_adrv9009_rf/RX1_P", "C1122", "1", "R1107", "1", RF_W),
    ("/M4_RF/10_adrv9009_rf/RX1_BP", "C1123", "1", "R1107", "2", RF_W),
    ("/M4_RF/10_adrv9009_rf/RX2_P", "C1129", "1", "R1110", "1", RF_W),
    ("/M4_RF/10_adrv9009_rf/RX2_BP", "C1130", "1", "R1110", "2", RF_W),
    # GNSS choke local (TCCH) — not ADRV final copper
    ("/M5_PERIPH/11_gnss/GNSS_RF", "L1101", "1", "C1207", "1", RF_W),
]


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


def layer_for_fp(fp):
    return pcbnew.B_Cu if fp.IsFlipped() else pcbnew.F_Cu


def already_linked(conn, pa, pb):
    try:
        for it in conn.GetConnectedItems(pa):
            if it == pb:
                return True
            try:
                if it.m_Uuid == pb.m_Uuid:
                    return True
            except Exception:
                pass
    except Exception:
        return False
    return False


def get_pad(fp, number):
    for p in fp.Pads():
        if p.GetNumber() == str(number):
            return p
    return None


def try_pair(board, by, conn, net, ra, pa, rb, pb, width, max_mm, allow_via=False):
    if ra not in by or rb not in by:
        return {"net": net, "status": "MISSING_FP", "a": f"{ra}.{pa}", "b": f"{rb}.{pb}"}
    fa, fb = by[ra], by[rb]
    try:
        x0, y0 = pad_xy(fa, pa)
        x1, y1 = pad_xy(fb, pb)
    except RuntimeError as e:
        return {"net": net, "status": "MISSING_PAD", "detail": str(e)}
    dist = math.hypot(x1 - x0, y1 - y0)
    if dist > max_mm:
        return {
            "net": net, "status": "TOO_FAR", "a": f"{ra}.{pa}", "b": f"{rb}.{pb}",
            "dist": round(dist, 3), "max_mm": max_mm,
        }
    # verify net names roughly match (warn only)
    pado_a = get_pad(fa, pa)
    pado_b = get_pad(fb, pb)
    if pado_a and pado_b:
        na, nb = pado_a.GetNetname() or "", pado_b.GetNetname() or ""
        if na and nb and na != nb:
            return {
                "net": net, "status": "NET_MISMATCH", "a": f"{ra}.{pa}", "b": f"{rb}.{pb}",
                "na": na, "nb": nb, "dist": round(dist, 3),
            }
        if already_linked(conn, pado_a, pado_b):
            return {
                "net": net, "status": "ALREADY", "a": f"{ra}.{pa}", "b": f"{rb}.{pb}",
                "dist": round(dist, 3),
            }
    nc = netcode(board, net)
    if not nc and pado_a:
        nc = pado_a.GetNetCode()
    same = fa.IsFlipped() == fb.IsFlipped()
    if not same:
        if not allow_via:
            return {
                "net": net, "status": "CROSS_SIDE_SKIP", "a": f"{ra}.{pa}", "b": f"{rb}.{pb}",
                "dist": round(dist, 3),
            }
    layer = layer_for_fp(fa)
    segs = add_manhattan(board, nc, x0, y0, x1, y1, layer, width)
    return {
        "net": net, "status": "TRIAL_ROUTED", "a": f"{ra}.{pa}", "b": f"{rb}.{pb}",
        "dist": round(dist, 3), "layer": "B.Cu" if fa.IsFlipped() else "F.Cu",
        "width_mm": width, "segments": segs,
        "note": "TRIAL ≠ GO",
    }


def do_stitches(board, by, conn):
    out = []
    for net, ref, pads in PWR_STITCHES:
        if ref not in by:
            out.append({"net": net, "ref": ref, "status": "MISSING_FP"})
            continue
        fp = by[ref]
        layer = layer_for_fp(fp)
        nc = netcode(board, net)
        pts = []
        for n in pads:
            try:
                pts.append((n, *pad_xy(fp, n)))
            except RuntimeError as e:
                out.append({"net": net, "ref": ref, "pad": n, "status": "MISSING_PAD", "detail": str(e)})
        segs_all = []
        for (na, x0, y0), (nb, x1, y1) in zip(pts, pts[1:]):
            pa, pb = get_pad(fp, na), get_pad(fp, nb)
            if pa and pb and already_linked(conn, pa, pb):
                out.append({
                    "net": net, "ref": ref, "kind": "pad_stitch", "pads": f"{na}-{nb}",
                    "status": "ALREADY",
                })
                continue
            segs = add_manhattan(board, nc or (pa.GetNetCode() if pa else 0), x0, y0, x1, y1, layer, PWR_W)
            segs_all.extend(segs)
            out.append({
                "net": net, "ref": ref, "kind": "pad_stitch", "pads": f"{na}-{nb}",
                "status": "TRIAL", "width_mm": PWR_W, "segments": segs,
                "note": "U0203 multi-SW pad stitch TRIAL ≠ GO",
            })
    return out


def write_doc(result):
    lines = [
        "# RF / 电源岛 / 高速 TRIAL 扇出 — 2026-10-26",
        "",
        "> **Authority:** Fei t40u `1.6/1.8/3.2/3.3/3.4` bot尝试布线 + parent RF/PWR/HS TRIAL brief",
        "> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`",
        "> **Tool:** `hardware/kicad/tools/rf_pwr_hs_trial_fanout.py`",
        f"> **JSON:** `{OUT_JSON}`",
        f"> **Time:** {result.get('timestamp_local')}",
        "",
        "## Gate statement (UNCHANGED — TRIAL ≠ GO)",
        "",
        "- **电源岛最终铜 = NO-GO**（本文件仅为 SW→L→Cout 局部 TRIAL 扇出，**无**整面覆铜 / **不**抬 freeze）",
        "- **RF 最终铜 = NO-GO**（仅 π / choke / 100pF 近端 stub；**无**天线/GPPO 长走线；F28/F29 板级+VNA 仍 OPEN）",
        "- **高速最终铜 = NO-GO**（本轮 **SKIP** JESD/LPDDR/GTH/USB3/PCIe/SYSREF/SYNCIN 长度匹配；阻塞见下）",
        "- 入口大电流最终铜 / placement freeze / 发板 / 供应门 → 仍 **NO-GO / CLOSED**",
        "- 「bot 尝试布线」≠ 自动铜 GO",
        "",
        "## Summary counts",
        "",
        "| Metric | Count |",
        "|---|---:|",
        f"| PWR TRIAL_ROUTED | {result['counts']['pwr_routed']} |",
        f"| PWR pad stitches | {result['counts']['pwr_stitch']} |",
        f"| PWR skipped / blocked | {result['counts']['pwr_blocked']} |",
        f"| RF TRIAL_ROUTED | {result['counts']['rf_routed']} |",
        f"| RF skipped / blocked | {result['counts']['rf_blocked']} |",
        f"| HS escape stubs | {result['counts']['hs_routed']} |",
        f"| Track segments added (approx) | {result['counts']['segments_added']} |",
        "",
    ]
    if result.get("backup"):
        lines += [f"**Backup:** `{result['backup']}`", ""]

    lines += [
        "## 1) F25-PWR / power island TRIAL",
        "",
        "Scope: reconnect short **SW→L→Cout** after CY Pass3 inductor moves. Local tracks only.",
        "**No** plane pour. **No** claiming power-island freeze GO.",
        "",
        "| Net | Status | A | B | Dist mm | W mm | Note |",
        "|---|---|---|---|---:|---:|---|",
    ]
    for r in result["pwr_routes"]:
        note = r.get("note") or r.get("layer") or r.get("detail") or r.get("status")
        lines.append(
            f"| `{r.get('net','')}` | {r.get('status')} | {r.get('a','')} | {r.get('b','')} | "
            f"{r.get('dist','')} | {r.get('width_mm','')} | {note} |"
        )
    lines += ["", "### Pad stitches (U0203 multi-SW)", ""]
    lines += ["| Ref | Pads | Status | Note |", "|---|---|---|---|"]
    for r in result["pwr_stitches"]:
        lines.append(
            f"| {r.get('ref','')} | {r.get('pads','')} | {r.get('status')} | {r.get('note','')} |"
        )
    lines += [
        "",
        "### PWR skipped (documented)",
        "",
        "| Item | Reason |",
        "|---|---|",
    ]
    for s in result["pwr_skipped"]:
        lines.append(f"| {s['item']} | {s['reason']} |")

    lines += [
        "",
        "## 2) F28/F29 RF TRIAL (local stubs only)",
        "",
        "Spirit of `f28-f29-board-sim-plan-2026-10-23.md` + π plan: **local** fanout around",
        "π placeholder (0Ω + DNP), TCCH choke, 100pF C0G. **No** long RF to antennas/GPPO.",
        "**No** claiming RF copper GO. Board-sim + VNA/EVM still required.",
        "",
        "| Net | Status | A | B | Dist mm | W mm | Note |",
        "|---|---|---|---|---:|---:|---|",
    ]
    for r in result["rf_routes"]:
        note = r.get("note") or r.get("layer") or r.get("detail") or r.get("status")
        lines.append(
            f"| `{r.get('net','')}` | {r.get('status')} | {r.get('a','')} | {r.get('b','')} | "
            f"{r.get('dist','')} | {r.get('width_mm','')} | {note} |"
        )
    lines += [
        "",
        "### RF skipped (documented)",
        "",
        "| Item | Reason |",
        "|---|---|",
    ]
    for s in result["rf_skipped"]:
        lines.append(f"| {s['item']} | {s['reason']} |")

    lines += [
        "",
        "## 3) High-speed — SKIPPED this pass",
        "",
        result["hs_blockers_md"],
        "",
        "## 4) Explicit NO-GO remains",
        "",
        "| Gate | Status after this pass |",
        "|---|---|",
        "| Power-island final copper | **NO-GO** (TRIAL stubs only) |",
        "| RF final copper | **NO-GO** (local stubs only; F28/F29 board+VNA OPEN) |",
        "| High-speed final (JESD/LPDDR/GTH/USB3/PCIe/SYSREF/SYNCIN) | **NO-GO** (skipped; needs fab stackup S1) |",
        "| Entry high-current final | **NO-GO** (prior F24 TRIAL unchanged) |",
        "| Placement freeze / 发板 | **NO-GO** |",
        "| Supply freeze | **CLOSED** |",
        "",
        "## 5) Reload",
        "",
        "Reload Pcbnew from disk and re-run DRC. Expect new short stubs near TPS65400 / bucks / RF π.",
        "Do **not** treat DRC-clean local stubs as freeze lift.",
        "",
    ]
    DOC.parent.mkdir(parents=True, exist_ok=True)
    DOC.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    write = "--write" in sys.argv
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S") + " Asia/Shanghai"
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")

    board = pcbnew.LoadBoard(str(BOARD))
    by = {fp.GetReference(): fp for fp in board.GetFootprints()}
    conn = board.GetConnectivity()

    n_tracks_before = sum(1 for t in board.GetTracks() if t.Type() == pcbnew.PCB_TRACE_T)

    pwr_routes = []
    pwr_blocked = 0
    for net, ra, pa, rb, pb, w in PWR_PAIRS:
        r = try_pair(board, by, conn, net, ra, pa, rb, pb, w, MAX_PWR_MM, allow_via=False)
        pwr_routes.append(r)
        if r["status"] != "TRIAL_ROUTED":
            pwr_blocked += 1

    pwr_stitches = do_stitches(board, by, conn)

    pwr_skipped = [
        {
            "item": "U0203 SW2 → L0202",
            "reason": "CY Pass3 south wrap ≈20 mm; exceeds local TRIAL max 12 mm — leave ratsnest; reposition L0202 or intermediate stitch later",
        },
        {
            "item": "L0201 → Cout (5V_DIG)",
            "reason": "No Cout footprint within 12 mm of L0201 after CY; do not invent long island pour",
        },
        {
            "item": "L0202 → Cout (1.1V)",
            "reason": "No Cout footprint within 12 mm of L0202 after CY",
        },
        {
            "item": "L0204 → Cout (3.3V_DIG)",
            "reason": "Nearest Cout cross-side / >10 mm; skip",
        },
        {
            "item": "Full power-island pour / Kelvin / PDN",
            "reason": "F25-PWR bench + freeze still NO-GO",
        },
    ]

    rf_routes = []
    rf_blocked = 0
    for net, ra, pa, rb, pb, w in RF_PAIRS:
        r = try_pair(board, by, conn, net, ra, pa, rb, pb, w, MAX_RF_MM, allow_via=False)
        # tag RF
        if r.get("status") == "TRIAL_ROUTED":
            r["note"] = "RF local stub TRIAL ≠ GO (π/100pF/choke)"
        rf_routes.append(r)
        if r["status"] != "TRIAL_ROUTED":
            rf_blocked += 1

    rf_skipped = [
        {
            "item": "Balun T100x → SE / GPPO / antenna long routes",
            "reason": "No same-side peer ≤6 mm on SE nets; long RF launch forbidden this pass; RF copper remains NO-GO until F28/F29 board-sim + VNA",
        },
        {
            "item": "TCCH L1001–L1004 RF pads → balun (TX1/2_P/N)",
            "reason": "Cross-side (TCCH on B, balun on F) and/or >5 mm; no via RF launch this pass",
        },
        {
            "item": "RX2_ANT / antenna nets",
            "reason": "Explicitly excluded (no antenna/GPPO routes)",
        },
        {
            "item": "1.8V_TX stitch between TCCH bias pads",
            "reason": "Bias rail island — not π signal stub; avoid power pour lookalike",
        },
        {
            "item": "F28/F29 board-level sim + first-article VNA/EVM",
            "reason": "Still OPEN — simulation PASS alone does not close RF copper",
        },
    ]

    hs_blockers_md = (
        "Probe found **~230** HS-class pads (JESD/LPDDR/GTH/… on U0501/U0901/U0701) with "
        "**~200** lacking a track within 1.5 mm.\n\n"
        "**Decision this pass: SKIP all HS escape stubs.**\n\n"
        "Reasons:\n"
        "1. Full JESD204B / LPDDR4 / GTH length matching is **not** 'trivial ratsnest'.\n"
        "2. Parent brief: only short escapes if clearly not full channel — otherwise skip.\n"
        "3. Blocker **S1**: fab stackup / impedance written signoff still outstanding "
        "(`docs/specs/f25-si-fab-stackup-impedance-signoff-pack-2026-10-26.md`).\n"
        "4. Adding ad-hoc escape stubs without stackup / length budget risks false progress "
        "and still leaves high-speed copper **NO-GO**.\n\n"
        "Next: wait for board-house stackup S1 → then constrained escape + SI length tables; "
        "do not treat any future HS TRIAL as GO until freeze checklist closes."
    )

    n_tracks_after = sum(1 for t in board.GetTracks() if t.Type() == pcbnew.PCB_TRACE_T)
    seg_added = n_tracks_after - n_tracks_before

    counts = {
        "pwr_routed": sum(1 for r in pwr_routes if r["status"] == "TRIAL_ROUTED"),
        "pwr_stitch": sum(1 for r in pwr_stitches if r["status"] == "TRIAL"),
        "pwr_blocked": pwr_blocked,
        "rf_routed": sum(1 for r in rf_routes if r["status"] == "TRIAL_ROUTED"),
        "rf_blocked": rf_blocked,
        "hs_routed": 0,
        "segments_added": seg_added,
    }

    backup = None
    if write:
        BAK_DIR.mkdir(parents=True, exist_ok=True)
        REPO_BAK.mkdir(parents=True, exist_ok=True)
        backup = str(BAK_DIR / f"pascal-sdr-min.before-rf-pwr-hs-write-{stamp}.kicad_pcb")
        shutil.copy2(BOARD, backup)
        shutil.copy2(BOARD, REPO_BAK / f"pascal-sdr-min.kicad_pcb.rf-pwr-hs-pre-write-{stamp}.bak")
        board.Save(str(BOARD))

    result = {
        "authority": "Fei t40u RF/PWR/HS TRIAL (not copper GO)",
        "board": str(BOARD),
        "write": write,
        "timestamp_local": ts,
        "backup": backup,
        "counts": counts,
        "pwr_routes": pwr_routes,
        "pwr_stitches": pwr_stitches,
        "pwr_skipped": pwr_skipped,
        "rf_routes": rf_routes,
        "rf_skipped": rf_skipped,
        "hs_blockers_md": hs_blockers_md,
        "gates": {
            "power_island_final": "NO-GO",
            "rf_final": "NO-GO",
            "high_speed_final": "NO-GO",
            "entry_high_current_final": "NO-GO",
            "placement_freeze_fab": "NO-GO",
            "supply": "CLOSED",
        },
    }

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    write_doc(result)

    print("write=", write)
    print("counts=", json.dumps(counts))
    print("PWR:")
    for r in pwr_routes:
        print(" ", r.get("status"), r.get("a"), "->", r.get("b"), "d=", r.get("dist"), r.get("net", "")[-30:])
    print("STITCH:")
    for r in pwr_stitches:
        print(" ", r.get("status"), r.get("pads"), r.get("net", "")[-20:])
    print("RF:")
    for r in rf_routes:
        print(" ", r.get("status"), r.get("a"), "->", r.get("b"), "d=", r.get("dist"))
    print("HS: SKIPPED")
    print("doc=", DOC)
    print("json=", OUT_JSON)


if __name__ == "__main__":
    main()
