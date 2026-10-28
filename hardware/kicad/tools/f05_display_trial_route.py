"""F05 display Default trial route — stubs + reachable pairs + one via.

Constraint (2026-10-26 measure):
  Board bottom edge ≈ 196.0 mm (no south park under J1201).
  F.Cu around J1201 is courtyard-saturated; only ~1×0402-sized hole
  in the east band, already held by R1310. Mass resistor re-park deferred to CY.

This pass (authorized bot 尝试布线):
  - Do NOT move J1201/J1202.
  - Do NOT mass-move R130x (document density blocker).
  - Add F.Cu escape stubs from J1201 signal pads toward +X.
  - Route reachable same-side F pairs: J1201↔R1310, J1201↔R1312.
  - For R1305 (B.Cu, 1.2 mm from J1201.9): add F→B via + short B track.
  - No RF/JESD/LPDDR/SYNCIN final copper; no copper-GO lift.

Dry-run default; --write saves PCB + JSON + doc.
"""
from __future__ import annotations

import json
import math
import shutil
import sys
from datetime import datetime
from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parents[3]
BOARD = ROOT / "hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb"
OUT_JSON = Path(r"D:/pascal-build/pcb/placements_f05_display_trial.json")
BAK_DIR = Path(r"D:/pascal-build/pcb")
DOC = ROOT / "docs/specs/f05-display-trial-route-2026-10-26.md"

TRACK_W = 0.10
VIA_DRILL = 0.20
VIA_SIZE = 0.45
MAX_ROUTE_MM = 20.0

PAIR_ROUTES = [
    ("/M5_PERIPH/12_hmi/LCD_SDO", "J1201", "13", "R1310", "1"),
    ("/LCD.D0", "J1201", "14", "R1310", "2"),
    ("/M5_PERIPH/12_hmi/LCD_IM1", "J1201", "26", "R1312", "2"),
]

# Cross-side via pair: J1201.9 (F) to R1305.2 (B), net LCD_SWIRE_P
VIA_ROUTE = (
    "/M5_PERIPH/12_hmi/LCD_SWIRE_P",
    "J1201",
    "9",
    "R1305",
    "2",
)

STUB_PADS = [
    ("/LCD.TE", "J1201", "11"),
    ("/LCD.D1", "J1201", "15"),
    ("/LCD.SCLK", "J1201", "16"),
    ("/LCD.CSN", "J1201", "17"),
    ("/LCD.D2", "J1201", "18"),
    ("/LCD.D3", "J1201", "19"),
    ("/LCD.RESET_N", "J1201", "12"),
    ("/M5_PERIPH/12_hmi/LCD_OL_EN_P", "J1201", "10"),
    ("/M5_PERIPH/12_hmi/LCD_IM0", "J1201", "27"),
    ("/M5_PERIPH/12_hmi/LCD_SWIRE_P", "J1201", "9"),
]


def pad_xy(fp, number: str):
    for p in fp.Pads():
        if p.GetNumber() == number:
            return pcbnew.ToMM(p.GetPosition().x), pcbnew.ToMM(p.GetPosition().y)
    raise RuntimeError(f"{fp.GetReference()} missing pad {number}")


def netcode(board, name):
    n = board.FindNet(name)
    return n.GetNetCode() if n else 0


def add_track(board, nc, x0, y0, x1, y1, layer, width=TRACK_W):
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


def add_manhattan(board, nc, x0, y0, x1, y1, layer):
    segs = []
    pts = [(x0, y0)]
    if abs(x1 - x0) > 1e-4 and abs(y1 - y0) > 1e-4:
        pts.append((x1, y0))
    pts.append((x1, y1))
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        s = add_track(board, nc, ax, ay, bx, by, layer)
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
        v.SetFrontWidth(dia)
    except Exception:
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


def write_doc(result):
    lines = [
        "# F05 显示 Default 试布 — 2026-10-26",
        "",
        "**Status:** TRIAL DONE (partial)",
        "**Authority:** Fei t40u `1.3 F05` bot尝试布线",
        "**Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`",
        "**Tool:** `hardware/kicad/tools/f05_display_trial_route.py`",
        f"**JSON:** `{OUT_JSON}`",
    ]
    if result.get("backup"):
        lines.append(f"**Backup:** `{result['backup']}`")
    lines += [
        f"**Time:** {result.get('timestamp_local')}",
        "",
        "## Scope / gates",
        "",
        "- J1201 / J1202 **not moved** (HMI fixed).",
        "- Display Default / low-speed CONDITIONAL GO trial only.",
        "- **No** RF / JESD / LPDDR / SYNCIN / GTH / USB3 / PCIe final copper.",
        "- Copper-GO / placement freeze / fab release **unchanged**.",
        "- F05 SI CLOSE (40 MHz) still **OPEN** (`f05-display-dynamic-plan-2026-10-23.md`).",
        "",
        "## Placement finding (why no mass R re-park)",
        "",
        f"- Board outline bottom ≈ **{result.get('board_edge_bottom_mm')} mm** — cannot park south of J1201.",
        "- F.Cu within ~15 mm of J1201 is courtyard-saturated; coarse 2.05 mm grid found **0** free 0402 cells.",
        "- Fine east band had only a single 0402-sized hole (already occupied by R1310).",
        "- Therefore resistor re-park / Flip mass-move is **deferred to CY** (non-HMI re-layout), not forced this pass.",
        "",
        "## What was routed",
        "",
        "### Same-side F.Cu pairs",
        "",
        "| Net | Status | A | B | Dist mm |",
        "|---|---|---|---|---|",
    ]
    for r in result["routes"]:
        lines.append(
            f"| `{r.get('net')}` | {r.get('status')} | {r.get('a')} | {r.get('b')} | {r.get('dist','')} |"
        )
    lines += [
        "",
        "### Via + cross-side (R1305 pullup)",
        "",
        "| Net | Status | Detail |",
        "|---|---|---|",
    ]
    for r in result.get("via_routes", []):
        lines.append(f"| `{r.get('net')}` | {r.get('status')} | {r.get('detail','')} |")
    lines += [
        "",
        "### Escape stubs (J1201 → +X on F.Cu)",
        "",
        "| Net | Status | Pad | To |",
        "|---|---|---|---|",
    ]
    for s in result["stubs"]:
        lines.append(
            f"| `{s.get('net')}` | {s.get('status')} | {s.get('pad')} | {s.get('to','')} |"
        )
    lines += [
        "",
        "## Left OPEN",
        "",
    ]
    for o in result["open"]:
        lines.append(f"- {o}")
    lines += [
        "",
        "## Frozen / not touched",
        "",
    ]
    for o in result["frozen_not_touched"]:
        lines.append(f"- {o}")
    lines += [
        "",
        "## Next",
        "",
        "1. Reload Pcbnew; run DRC on new F.Cu stubs / via (expect cleanup vs courtyard silk).",
        "2. **CY** non-HMI re-layout to open SoC↔J1201 corridor + park R1307/R1308/R1309/R1311/IM straps.",
        "3. Then BGA escape for `/LCD.*` and end-to-end QSPI.",
        "4. F05 CLOSE still needs first-board 40 MHz margin.",
        "",
    ]
    DOC.write_text("\n".join(lines), encoding="utf-8")
    print("DOC", DOC)


def main() -> int:
    write = "--write" in sys.argv
    board = pcbnew.LoadBoard(str(BOARD))
    by = {f.GetReference(): f for f in board.GetFootprints()}
    nm = pcbnew.ToMM
    edge = board.GetBoardEdgesBoundingBox()
    bottom = nm(edge.GetBottom())

    routes = []
    for net, ra, pa, rb, pb in PAIR_ROUTES:
        if ra not in by or rb not in by:
            routes.append({"net": net, "status": "MISSING_FP", "a": f"{ra}.{pa}", "b": f"{rb}.{pb}"})
            continue
        if by[ra].IsFlipped() or by[rb].IsFlipped():
            routes.append({"net": net, "status": "CROSS_SIDE_OPEN", "a": f"{ra}.{pa}", "b": f"{rb}.{pb}"})
            continue
        x0, y0 = pad_xy(by[ra], pa)
        x1, y1 = pad_xy(by[rb], pb)
        dist = math.hypot(x1 - x0, y1 - y0)
        if dist > MAX_ROUTE_MM:
            routes.append({"net": net, "status": "TOO_FAR", "a": f"{ra}.{pa}", "b": f"{rb}.{pb}", "dist": round(dist, 3)})
            continue
        segs = add_manhattan(board, netcode(board, net), x0, y0, x1, y1, pcbnew.F_Cu)
        routes.append({
            "net": net,
            "status": "ROUTED",
            "a": f"{ra}.{pa}",
            "b": f"{rb}.{pb}",
            "dist": round(dist, 3),
            "layer": "F.Cu",
            "segments": segs,
        })
        print(f"ROUTE {net} d={dist:.2f} segs={len(segs)}")

    via_routes = []
    net, ra, pa, rb, pb = VIA_ROUTE
    if ra in by and rb in by:
        x0, y0 = pad_xy(by[ra], pa)
        x1, y1 = pad_xy(by[rb], pb)
        # via just east of J1201 pad, still near R1305
        vx = (x0 + x1) / 2
        vy = (y0 + y1) / 2
        nc = netcode(board, net)
        # F stub pad -> via, B via -> R pad
        segs_f = add_manhattan(board, nc, x0, y0, vx, vy, pcbnew.F_Cu)
        via_xy = add_via_fb(board, nc, vx, vy)
        segs_b = add_manhattan(board, nc, vx, vy, x1, y1, pcbnew.B_Cu)
        via_routes.append({
            "net": net,
            "status": "VIA_ROUTED",
            "detail": f"{ra}.{pa}(F)-via@{via_xy}-{rb}.{pb}(B) dist={round(math.hypot(x1-x0,y1-y0),3)}",
            "via": via_xy,
            "segments_f": segs_f,
            "segments_b": segs_b,
        })
        print(f"VIA_ROUTE {net} via@{via_xy}")
    else:
        via_routes.append({"net": net, "status": "MISSING_FP"})

    stubs = []
    for net, ref, padn in STUB_PADS:
        x0, y0 = pad_xy(by[ref], padn)
        x1 = min(x0 + 6.0, 170.5)  # stop near east of connector courtyard
        if x1 <= x0 + 0.3:
            x1 = x0 + 2.0
        segs = add_manhattan(board, netcode(board, net), x0, y0, x1, y0, pcbnew.F_Cu)
        stubs.append({
            "net": net,
            "status": "STUB",
            "pad": f"{ref}.{padn}",
            "from": [round(x0, 3), round(y0, 3)],
            "to": [round(x1, 3), round(y0, 3)],
            "segments": segs,
        })
        print(f"STUB {net} {ref}.{padn} -> x={x1:.2f}")

    # Inventory note on R positions (no moves)
    moves = {}
    for ref in [
        "R1305", "R1307", "R1308", "R1309", "R1310", "R1311", "R1312", "R1313", "R1314", "R1315",
    ]:
        if ref not in by:
            continue
        fp = by[ref]
        moves[ref] = {
            "status": "KEEP",
            "at": [round(nm(fp.GetPosition().x), 3), round(nm(fp.GetPosition().y), 3)],
            "side": "B" if fp.IsFlipped() else "F",
            "note": "no mass re-park this pass (F.Cu saturated / edge limit); CY",
        }

    result = {
        "authority": "Fei t40u F05 bot尝试布线",
        "board": str(BOARD),
        "write": write,
        "timestamp_local": datetime.now().strftime("%Y-%m-%d %H:%M:%S Asia/Shanghai"),
        "board_edge_bottom_mm": round(bottom, 3),
        "moves": moves,
        "routes": routes,
        "via_routes": via_routes,
        "stubs": stubs,
        "open": [
            "U0501 BGA signal escape for /LCD.* — not done",
            "End-to-end SoC↔J1201 QSPI — OPEN (corridor dense; CY first)",
            "R1307/R1308/R1309/R1311/R1313-15 re-park — deferred to CY",
            "F05 SI CLOSE (40 MHz / first-board) — OPEN",
            "New stubs may DRC against nearby courtyards — cleanup after reload",
        ],
        "frozen_not_touched": [
            "J1201/J1202 positions",
            "RF/JESD/LPDDR/SYNCIN/GTH/USB3/PCIe final copper",
            "entry high-current / power-island final copper",
            "placement freeze / fab release",
        ],
    }

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    if write:
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        bak = BAK_DIR / f"pascal-sdr-min.before-f05-{stamp}.kicad_pcb"
        shutil.copy2(BOARD, bak)
        repo_bak = BOARD.parent / "_bak" / f"pascal-sdr-min.kicad_pcb.bak-f05-write-{stamp}"
        repo_bak.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(BOARD, repo_bak)
        board.Save(str(BOARD))
        result["backup"] = str(bak)
        result["repo_backup"] = str(repo_bak)
        write_doc(result)
        print("SAVED", BOARD)
        print("BACKUP", bak)
    else:
        print("DRY-RUN only")
    OUT_JSON.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print("JSON", OUT_JSON)
    print(
        "summary ROUTED",
        sum(1 for r in routes if r["status"] == "ROUTED"),
        "VIA",
        sum(1 for r in via_routes if r["status"] == "VIA_ROUTED"),
        "STUBS",
        len(stubs),
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
