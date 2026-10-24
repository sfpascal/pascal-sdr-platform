"""PDN / DRC cleanup without signal copper.

Default (safe):
  1) Purge L9–L10 microvias that hit foreign B.Cu pads (bbox).
  2) Stitch GND vias along left/right 1.5 mm edge bands.
  3) Refill zones; restore netclasses after SaveBoard.

Optional: --keepout  (targeted MH/Type-C soft nudge — use sparingly)

  python fix_pdn_drc_stitch.py --write
"""
from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parents[3]
BOARD = ROOT / "hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb"
OUT = Path(r"D:/pascal-build/pcb/pdn_drc_stitch.json")
L9, L10 = pcbnew.In8_Cu, pcbnew.B_Cu
SOFT = re.compile(r"^(TP|C|R|D|FB)\d")
PROTECTED = re.compile(
    r"^(U0501|U0701|U0901|U0101|U0102|R0110|J0101|J0102|J0103|J0601|J110[1-8]|"
    r"J1201|J1202|J1301|J1302|J1303|MH\d|FID\d+|SW\d+|BT\d+|Y0402|T0401)$"
)
EDGE_BAND = 1.5
STITCH_PITCH = 2.5
STITCH_DRILL = 0.2
STITCH_DIA = 0.45


def nm(v):
    return pcbnew.ToMM(v)


def pad_box(p):
    bb = p.GetBoundingBox()
    return nm(bb.GetLeft()), nm(bb.GetTop()), nm(bb.GetRight()), nm(bb.GetBottom())


def hit_box(a, c, gap=0.0):
    return not (
        a[2] + gap <= c[0]
        or c[2] + gap <= a[0]
        or a[3] + gap <= c[1]
        or c[3] + gap <= a[1]
    )


def via_box(v, margin=0.08):
    x, y = nm(v.GetX()), nm(v.GetY())
    try:
        r = nm(v.GetWidth(L10)) * 0.5 + margin
    except Exception:
        r = 0.275 * 0.5 + margin
    return x - r, y - r, x + r, y + r


def set_pose(fp, x, y, back, ang):
    if fp.IsFlipped() != back:
        fp.Flip(fp.GetPosition(), False)
    fp.SetPosition(pcbnew.VECTOR2I_MM(x, y))
    fp.SetOrientationDegrees(ang)


def copper_layers():
    return [pcbnew.F_Cu, pcbnew.B_Cu] + [
        getattr(pcbnew, f"In{i}_Cu") for i in range(1, 9) if hasattr(pcbnew, f"In{i}_Cu")
    ]


def main() -> int:
    write = "--write" in sys.argv
    do_keepout = "--keepout" in sys.argv
    b = pcbnew.LoadBoard(str(BOARD))
    by = {f.GetReference(): f for f in b.GetFootprints()}
    edge = b.GetBoardEdgesBoundingBox()
    L, R, T, Bot = nm(edge.GetLeft()), nm(edge.GetRight()), nm(edge.GetTop()), nm(edge.GetBottom())
    report = {"purged_l10": 0, "moved": [], "stitches_added": 0}

    back_pads = []
    for fp in b.GetFootprints():
        if not fp.IsFlipped():
            continue
        for p in fp.Pads():
            back_pads.append((pad_box(p), p.GetNetname() or ""))

    doomed = []
    for t in list(b.GetTracks()):
        if t.Type() != pcbnew.PCB_VIA_T:
            continue
        v = pcbnew.Cast_to_PCB_VIA(t)
        if v.TopLayer() != L9 or v.BottomLayer() != L10:
            continue
        vb = via_box(v)
        vn = v.GetNetname() or ""
        for pb, pn in back_pads:
            if pn == vn:
                continue
            if hit_box(vb, pb, gap=0.05):
                doomed.append(v)
                break
    for v in doomed:
        b.Remove(v)
    report["purged_l10"] = len(doomed)
    print(f"purged L9-L10: {len(doomed)}", flush=True)

    if do_keepout:
        keep = []
        for ref, rad in (("MH4", 3.2), ("MH5", 3.2)):
            f = by.get(ref)
            if f:
                keep.append(("circle", nm(f.GetPosition().x), nm(f.GetPosition().y), rad))
        for ref in ("J0101", "J0102"):
            f = by.get(ref)
            if not f:
                continue
            for p in f.Pads():
                # shield / mechanical pads only (large)
                pb = pad_box(p)
                if (pb[2] - pb[0]) * (pb[3] - pb[1]) < 2.0:
                    continue
                keep.append(("box", pb, 0.8))

        def violates(fp):
            for p in fp.Pads():
                pb = pad_box(p)
                cx, cy = (pb[0] + pb[2]) * 0.5, (pb[1] + pb[3]) * 0.5
                for k in keep:
                    if k[0] == "circle":
                        _, kx, ky, rad = k
                        pr = math.hypot(pb[2] - pb[0], pb[3] - pb[1]) * 0.5
                        if math.hypot(cx - kx, cy - ky) < rad + pr:
                            return True
                    else:
                        _, kb, gap = k
                        if hit_box(pb, kb, gap=gap):
                            return True
            return False

        for ref, f in list(by.items()):
            if PROTECTED.match(ref) or not SOFT.match(ref) or not violates(f):
                continue
            ox, oy = nm(f.GetPosition().x), nm(f.GetPosition().y)
            oa, ob = float(f.GetOrientationDegrees()), f.IsFlipped()
            best = None
            for back in (ob, not ob):
                for ang in (oa, 0.0, 90.0):
                    for dx in range(-12, 13):
                        for dy in range(-12, 13):
                            if math.hypot(dx, dy) > 12:
                                continue
                            x, y = ox + dx * 0.5, oy + dy * 0.5
                            set_pose(f, float(x), float(y), back, ang)
                            if not violates(f):
                                cand = (0 if back == ob else 1, math.hypot(dx, dy) * 0.5, x, y, back, ang)
                                if best is None or cand[:2] < best[:2]:
                                    best = cand
            if best:
                set_pose(f, float(best[2]), float(best[3]), best[4], best[5])
                report["moved"].append(ref)
                print(f"  moved {ref}", flush=True)
            else:
                set_pose(f, ox, oy, ob, oa)

    gnd = None
    for i in range(b.GetNetInfo().GetNetCount()):
        ni = b.GetNetInfo().GetNetItem(i)
        if ni and ni.GetNetname() == "GND":
            gnd = ni
            break
    n_st = 0
    if gnd is not None:
        have = {
            (round(nm(pcbnew.Cast_to_PCB_VIA(t).GetX()), 2), round(nm(pcbnew.Cast_to_PCB_VIA(t).GetY()), 2))
            for t in b.GetTracks()
            if t.Type() == pcbnew.PCB_VIA_T
        }
        y = T + EDGE_BAND
        while y <= Bot - EDGE_BAND + 1e-6:
            for x in (L + EDGE_BAND * 0.5, R - EDGE_BAND * 0.5):
                key = (round(x, 2), round(y, 2))
                if key in have:
                    continue
                if any(
                    hit_box((x - 0.35, y - 0.35, x + 0.35, y + 0.35), pad_box(p), gap=0.25)
                    for fp in b.GetFootprints()
                    for p in fp.Pads()
                ):
                    continue
                v = pcbnew.PCB_VIA(b)
                v.SetViaType(pcbnew.VIATYPE_THROUGH)
                v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
                v.SetPosition(pcbnew.VECTOR2I_MM(x, y))
                v.SetDrill(pcbnew.FromMM(STITCH_DRILL))
                dia = pcbnew.FromMM(STITCH_DIA)
                for lay in copper_layers():
                    try:
                        v.SetWidth(lay, dia)
                    except Exception:
                        pass
                try:
                    v.SetFrontWidth(dia)
                except Exception:
                    pass
                v.SetNetCode(gnd.GetNetCode())
                v.SetFrontTentingMode(pcbnew.TENTING_MODE_NOT_TENTED)
                v.SetBackTentingMode(pcbnew.TENTING_MODE_NOT_TENTED)
                try:
                    v.SetHasSolderMask(True)
                except Exception:
                    pass
                try:
                    v.SanitizeLayers()
                except Exception:
                    pass
                b.Add(v)
                have.add(key)
                n_st += 1
            y += STITCH_PITCH
    report["stitches_added"] = n_st
    print(f"edge GND stitches: {n_st}", flush=True)

    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    OUT.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("wrote", OUT, flush=True)

    if write:
        pro = BOARD.with_suffix(".kicad_pro")
        pro_bytes = pro.read_bytes()
        b.Save(str(BOARD))
        pro.write_bytes(pro_bytes)
        print("saved", BOARD, flush=True)
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import pcb_rules

        pcb_rules.write_pro()
        pcb_rules.apply_netclass_patterns()
    else:
        print("dry-run", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
