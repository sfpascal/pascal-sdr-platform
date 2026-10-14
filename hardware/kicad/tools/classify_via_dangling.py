"""Classify via_dangling DRC items; optionally remove orphan L9-L10 stubs.

Categories:
  expected_fanout_stack — L1-L2 or L2-L9 near BGA P/G pad (zone should connect)
  l10_stub_orphan — L9-L10 with no same-net B.Cu pad nearby (safe to remove)
  edge_stitch — 0.2 mm drill through vias on board edge band
  other — needs manual review

  python classify_via_dangling.py
  python classify_via_dangling.py --purge-orphan-l10 --write
"""
from __future__ import annotations

import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parents[3]
BOARD = ROOT / "hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb"
DRC = Path(r"D:/pascal-build/pcb/drc_report_2026-10-15f.json")
OUT = Path(r"D:/pascal-build/pcb/via_dangling_class.json")
L1, L2, L9, L10 = pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In8_Cu, pcbnew.B_Cu
BGA = ("U0501", "U0701", "U0901")


def nm(v):
    return pcbnew.ToMM(v)


def main() -> int:
    write = "--write" in sys.argv
    purge = "--purge-orphan-l10" in sys.argv
    drc_path = DRC
    if "--drc" in sys.argv:
        drc_path = Path(sys.argv[sys.argv.index("--drc") + 1])

    b = pcbnew.LoadBoard(str(BOARD))
    by = {f.GetReference(): f for f in b.GetFootprints()}
    edge = b.GetBoardEdgesBoundingBox()
    L, R = nm(edge.GetLeft()), nm(edge.GetRight())

    # same-net B pads
    back_pads = []
    bga_pads = []
    for ref, f in by.items():
        for p in f.Pads():
            n = p.GetNetname() or ""
            x, y = nm(p.GetX()), nm(p.GetY())
            if f.IsFlipped():
                back_pads.append((x, y, n))
            if ref in BGA:
                bga_pads.append((x, y, n, ref))

    # dangling positions from DRC
    d = json.loads(drc_path.read_text(encoding="utf-8"))
    dang_pos = []
    for v in d.get("violations", []):
        if v.get("type") != "via_dangling":
            continue
        for i in v.get("items") or []:
            pos = i.get("pos") or {}
            desc = i.get("description", "")
            m = re.search(r"\[([^\]]+)\]", desc)
            net = m.group(1) if m else ""
            dang_pos.append((pos.get("x"), pos.get("y"), net, desc))

    # match board vias
    classes = Counter()
    details = defaultdict(list)
    orphan_l10 = []

    for t in list(b.GetTracks()):
        if t.Type() != pcbnew.PCB_VIA_T:
            continue
        v = pcbnew.Cast_to_PCB_VIA(t)
        vx, vy = nm(v.GetX()), nm(v.GetY())
        vn = v.GetNetname() or ""
        drill = round(nm(v.GetDrill()), 3)
        top, bot = v.TopLayer(), v.BottomLayer()
        # is this via cited as dangling? match within 0.15 mm
        cited = any(
            px is not None
            and py is not None
            and abs(px - vx) < 0.15
            and abs(py - vy) < 0.15
            for px, py, _n, _d in dang_pos
        )
        if not cited:
            continue

        near_bga = any(abs(px - vx) < 0.6 and abs(py - vy) < 0.6 and pn == vn for px, py, pn, _r in bga_pads)
        near_back_same = any(abs(px - vx) < 0.5 and abs(py - vy) < 0.5 and pn == vn for px, py, pn in back_pads)
        edge_band = (vx < L + 2.0) or (vx > R - 2.0)

        if top == L9 and bot == L10:
            if near_back_same:
                cat = "l10_to_decap"
            else:
                cat = "l10_stub_orphan"
                orphan_l10.append(v)
        elif drill == 0.2 and edge_band:
            cat = "edge_stitch"
        elif near_bga and top in (L1, L2) and bot in (L2, L9):
            cat = "expected_fanout_stack"
        elif near_bga:
            cat = "expected_fanout_other"
        else:
            cat = "other"
        classes[cat] += 1
        details[cat].append(
            {
                "x": round(vx, 3),
                "y": round(vy, 3),
                "net": vn,
                "drill": drill,
                "layers": f"{top}-{bot}",
            }
        )

    report = {
        "drc_dangling_n": len([v for v in d.get("violations", []) if v.get("type") == "via_dangling"]),
        "matched_vias": sum(classes.values()),
        "classes": dict(classes),
        "samples": {k: v[:12] for k, v in details.items()},
        "orphan_l10_n": len(orphan_l10),
        "disposition": {
            "expected_fanout_stack": "keep; connect via zone fill / short copper to pad (not signal route)",
            "l10_to_decap": "keep; back decap path",
            "l10_stub_orphan": "purge safe if no same-net B pad nearby",
            "edge_stitch": "keep; mech_clearance edge GND",
            "other": "manual review",
        },
    }

    purged = 0
    if purge and orphan_l10:
        for v in orphan_l10:
            b.Remove(v)
            purged += 1
        report["purged_orphan_l10"] = purged
        print(f"purged orphan L10: {purged}", flush=True)

    OUT.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print("classes", dict(classes), flush=True)
    print("wrote", OUT, flush=True)

    if write and purge:
        pcbnew.ZONE_FILLER(b).Fill(b.Zones())
        pro = BOARD.with_suffix(".kicad_pro")
        pro_bytes = pro.read_bytes()
        b.Save(str(BOARD))
        pro.write_bytes(pro_bytes)
        print("saved", flush=True)
    elif write and not purge:
        print("--write without --purge-orphan-l10: no board change", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
