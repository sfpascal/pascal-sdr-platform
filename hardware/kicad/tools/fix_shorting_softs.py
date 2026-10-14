"""Clear remaining pad-short DRC by nudging involved SOFT parts only.

Uses latest DRC JSON shorting_items. Never moves PROTECTED anchors.
Checks pad-bbox free on the target side before accepting a pose.

  python fix_shorting_softs.py
  python fix_shorting_softs.py --write
"""
from __future__ import annotations

import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parents[3]
BOARD = ROOT / "hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb"
DRC = Path(r"D:/pascal-build/pcb/drc_report_2026-10-15d.json")
OUT = Path(r"D:/pascal-build/pcb/fix_shorting_softs.json")
SOFT = re.compile(r"^(TP|C|R|D|FB)\d")
# Small ICs allowed to nudge when they short a protected thermal/PTH
NUDGE_HARD = re.compile(r"^(U06\d{2}|U08\d{2}|U12\d{2})$")
PROTECTED = re.compile(
    r"^(U0501|U0701|U0901|U0101|U0102|R0110|J0101|J0102|J0103|J0601|J110[1-8]|"
    r"J1201|J1202|J1301|J1302|J1303|MH\d|FID\d+|SW\d+|BT\d+|Y0402|T0401)$"
)
GAP = 0.10
RF_Y = 130.5


def nm(v):
    return pcbnew.ToMM(v)


def pad_box(p):
    bb = p.GetBoundingBox()
    return nm(bb.GetLeft()), nm(bb.GetTop()), nm(bb.GetRight()), nm(bb.GetBottom())


def fp_pads_box(fp):
    boxes = [pad_box(p) for p in fp.Pads()]
    if not boxes:
        bb = fp.GetBoundingBox(False, False)
        return nm(bb.GetLeft()), nm(bb.GetTop()), nm(bb.GetRight()), nm(bb.GetBottom())
    return (
        min(b[0] for b in boxes),
        min(b[1] for b in boxes),
        max(b[2] for b in boxes),
        max(b[3] for b in boxes),
    )


def hit(a, c, gap=GAP):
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


def refs_from(text: str):
    return re.findall(r"\b([A-Z]{1,3}\d{3,4}|MH\d|J\d{4}|U\d{4}|Y\d{4})\b", text)


def main() -> int:
    write = "--write" in sys.argv
    drc_path = DRC
    if "--drc" in sys.argv:
        drc_path = Path(sys.argv[sys.argv.index("--drc") + 1])
    # prefer newest report if present
    for cand in (
        Path(r"D:/pascal-build/pcb/drc_report_2026-10-15e.json"),
        Path(r"D:/pascal-build/pcb/drc_report_2026-10-15d.json"),
        DRC,
    ):
        if cand.exists():
            drc_path = cand
            break
    d = json.loads(drc_path.read_text(encoding="utf-8"))
    print("using DRC", drc_path, flush=True)
    shorts = [v for v in d.get("violations", []) if v.get("type") == "shorting_items"]

    movers = set()
    anchors = set()
    for v in shorts:
        blob = " ".join(i.get("description", "") for i in v.get("items") or [])
        rs = refs_from(blob)
        softs = [r for r in rs if SOFT.match(r)]
        hards = [r for r in rs if not SOFT.match(r)]
        for r in softs:
            movers.add(r)
        for r in hards:
            anchors.add(r)
        # if only hard-hard and one is nudgeable
        if not softs:
            for r in rs:
                if NUDGE_HARD.match(r) and not PROTECTED.match(r):
                    movers.add(r)

    print(f"shorts={len(shorts)} movers={len(movers)} anchors={sorted(anchors)[:20]}", flush=True)

    b = pcbnew.LoadBoard(str(BOARD))
    by = {f.GetReference(): f for f in b.GetFootprints()}
    edge = b.GetBoardEdgesBoundingBox()
    limits = (
        nm(edge.GetLeft()) + 0.5,
        nm(edge.GetTop()) + 0.5,
        nm(edge.GetRight()) - 0.5,
        nm(edge.GetBottom()) - 0.5,
    )

    def pad_is_through(p) -> bool:
        try:
            attr = p.GetAttribute()
            return attr in (
                getattr(pcbnew, "PAD_ATTRIB_PTH", object()),
                getattr(pcbnew, "PAD_ATTRIB_NPTH", object()),
            )
        except Exception:
            return getattr(p.GetDrillSize(), "x", 0) > 0

    def pad_on_back(p) -> bool:
        try:
            return p.IsOnLayer(pcbnew.B_Cu)
        except Exception:
            return pad_is_through(p)

    def pad_on_front(p) -> bool:
        try:
            return p.IsOnLayer(pcbnew.F_Cu)
        except Exception:
            return pad_is_through(p)

    # Pads that exist on F / B copper (PTH, EPAD flash, etc.)
    on_layer = {False: [], True: []}  # False=F, True=B

    def rebuild_pads():
        on_layer[False].clear()
        on_layer[True].clear()
        for r, f in by.items():
            for p in f.Pads():
                bb = pad_box(p)
                net = p.GetNetname() or ""
                if pad_on_front(p):
                    on_layer[False].append((r, bb, net))
                if pad_on_back(p):
                    on_layer[True].append((r, bb, net))

    rebuild_pads()

    def free_fp(ref, back):
        f = by[ref]
        layer_back = back  # part on back → its pads on B
        my = []
        for p in f.Pads():
            bb = pad_box(p)
            net = p.GetNetname() or ""
            # footprint on back: pads primarily B; still check flashed layers
            if back and pad_on_back(p):
                my.append((bb, net, True))
            elif (not back) and pad_on_front(p):
                my.append((bb, net, False))
            elif pad_is_through(p):
                my.append((bb, net, back))
        if not my:
            my = [(pad_box(p), p.GetNetname() or "", back) for p in f.Pads()]
        for bb, net, on_b in my:
            if bb[0] < limits[0] or bb[1] < limits[1] or bb[2] > limits[2] or bb[3] > limits[3]:
                return False
            for r2, b2, n2 in on_layer[on_b]:
                if r2 == ref:
                    continue
                if not hit(bb, b2, gap=GAP):
                    continue
                if net and n2 == net:
                    continue
                return False
        return True

    moved = []
    failed = []
    for ref in sorted(movers):
        if ref not in by or PROTECTED.match(ref):
            continue
        if not (SOFT.match(ref) or NUDGE_HARD.match(ref)):
            continue
        f = by[ref]
        ox, oy = nm(f.GetPosition().x), nm(f.GetPosition().y)
        oa, ob = float(f.GetOrientationDegrees()), f.IsFlipped()
        # only if currently overlapping foreign pad
        if free_fp(ref, ob):
            continue
        best = None
        for back in (ob, not ob):
            for ang in (oa, 0.0, 90.0, 180.0):
                for rad, step in ((8, 0.5), (14, 1.0)):
                    n = int(rad / step)
                    for ix in range(-n, n + 1):
                        for iy in range(-n, n + 1):
                            dx, dy = ix * step, iy * step
                            if math.hypot(dx, dy) > rad:
                                continue
                            x, y = ox + dx, oy + dy
                            if y < RF_Y and oy >= RF_Y:
                                continue
                            set_pose(f, float(x), float(y), back, ang)
                            if free_fp(ref, back):
                                cand = (0 if back == ob else 1, math.hypot(dx, dy), x, y, back, ang)
                                if best is None or cand[:2] < best[:2]:
                                    best = cand
                    if best and best[1] <= 3:
                        break
                if best and best[1] <= 3:
                    break
            if best and best[1] <= 3:
                break
        if best is None:
            # park sweep digital
            for y in [RF_Y + 1.0 + j * 1.4 for j in range(45)]:
                if y > limits[3] - 0.5:
                    break
                for x in [limits[0] + 1.0 + i * 1.4 for i in range(55)]:
                    if x > limits[2] - 0.5:
                        break
                    for ang in (0.0, 90.0):
                        for back in (True, False):
                            set_pose(f, float(x), float(y), back, ang)
                            if free_fp(ref, back):
                                best = (3, 99, x, y, back, ang)
                                break
                        if best and best[0] == 3:
                            break
                    if best and best[0] == 3:
                        break
                if best and best[0] == 3:
                    break
        if best is None:
            set_pose(f, ox, oy, ob, oa)
            failed.append(ref)
            print(f"  FAIL {ref}", flush=True)
            continue
        set_pose(f, float(best[2]), float(best[3]), best[4], best[5])
        rebuild_pads()
        moved.append(
            {
                "ref": ref,
                "pos": (round(best[2], 3), round(best[3], 3), best[4], best[5]),
            }
        )
        print(f"  moved {ref} -> {best[2]:.2f},{best[3]:.2f} back={best[4]}", flush=True)

    OUT.write_text(
        json.dumps({"moved": moved, "failed": failed, "movers": sorted(movers)}, indent=2),
        encoding="utf-8",
    )
    print(f"moved={len(moved)} failed={failed}", flush=True)
    print("wrote", OUT, flush=True)

    if write:
        pcbnew.ZONE_FILLER(b).Fill(b.Zones())
        pro = BOARD.with_suffix(".kicad_pro")
        pro_bytes = pro.read_bytes()
        b.Save(str(BOARD))
        pro.write_bytes(pro_bytes)
        print("saved", flush=True)
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import pcb_rules

        pcb_rules.write_pro()
        # sync key placements
        text = Path(
            ROOT / "hardware/kicad/tools/sync_pcb_from_schematic.py"
        ).read_text(encoding="utf-8")
        for m in moved:
            ref = m["ref"]
            f = by[ref]
            line = (
                f'    "{ref}": ({nm(f.GetPosition().x):.3f}, {nm(f.GetPosition().y):.3f}, '
                f"{f.IsFlipped()}, {f.GetOrientationDegrees():.1f}),"
            )
            pat = re.compile(rf'^(\s*)"{re.escape(ref)}"\s*:\s*\([^)]+\),', re.M)
            if pat.search(text):
                text = pat.sub(line, text, count=1)
            else:
                text = text.replace("PLACEMENTS = {\n", "PLACEMENTS = {\n" + line + "\n", 1)
        Path(ROOT / "hardware/kicad/tools/sync_pcb_from_schematic.py").write_text(
            text, encoding="utf-8"
        )
        print("PLACEMENTS updated", flush=True)
    else:
        print("dry-run; --write to save", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
