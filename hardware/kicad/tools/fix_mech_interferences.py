"""Clear mechanical interferences (mech_clearance gate).

Keepouts (do NOT move frozen anchors — BGA/GPPO/Type-C/J1303/J0601/MH*):
  - MH3/MH4/MH5: back-side only, r=3.2 mm from hole centre
  - J0601 TF card exit toward +y (Fab card outline)
  - J1102 GPPO body projection on back
  - U0101 body/thermal projection on back
  - T0401 nudged +2.5 mm +x vs U1204/5/6 (gap ≥ 0.8 mm)

Dry-run default; --write saves board.
"""
from __future__ import annotations

import math
import re
import sys
from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parents[3]
BOARD = ROOT / "hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb"
RF_Y = 130.5
GAP = 0.2
SCREW_R = 3.2
SOFT = re.compile(r"^(TP|C|R|D|FB)\d")
MOVABLE_EXTRA = {"U0801", "Y0404", "U0603", "D0401"}
FROZEN = re.compile(
    r"^(U0501|U0701|U0901|U0101|U0102|J0101|J0102|J0103|J0601|J110[1-8]|"
    r"J1201|J1202|J1301|J1302|J1303|MH\d|FID\d+|SW\d+|BT\d+|Y0402)$"
)


def nm(v):
    return pcbnew.ToMM(v)


def box(fp):
    fp.BuildCourtyardCaches()
    layer = pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd
    poly = fp.GetCourtyard(layer)
    bb = poly.BBox() if poly.OutlineCount() else fp.GetBoundingBox(False)
    return nm(bb.GetLeft()), nm(bb.GetTop()), nm(bb.GetRight()), nm(bb.GetBottom())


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


def circle_bb(cx, cy, r):
    return cx - r, cy - r, cx + r, cy + r


def is_conn_pth(fp) -> bool:
    ref = fp.GetReference() or ""
    if not re.match(r"^(J|MH|H)\d", ref):
        return False
    for p in fp.Pads():
        try:
            if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
                return True
        except Exception:
            pass
    return False


def main() -> int:
    write = "--write" in sys.argv
    b = pcbnew.LoadBoard(str(BOARD))
    by = {f.GetReference(): f for f in b.GetFootprints()}
    edge = b.GetBoardEdgesBoundingBox()
    limits = (
        nm(edge.GetLeft()) + 0.4,
        nm(edge.GetTop()) + 0.4,
        nm(edge.GetRight()) - 0.4,
        nm(edge.GetBottom()) - 0.4,
    )
    pth = []
    for r, f in by.items():
        if not is_conn_pth(f):
            continue
        bb = f.GetBoundingBox(False)
        pth.append((nm(bb.GetLeft()), nm(bb.GetTop()), nm(bb.GetRight()), nm(bb.GetBottom())))

    t = by["T0401"]
    set_pose(
        t,
        nm(t.GetPosition().x) + 2.5,
        nm(t.GetPosition().y),
        t.IsFlipped(),
        float(t.GetOrientationDegrees()),
    )
    print("T0401 ->", nm(t.GetPosition().x), nm(t.GetPosition().y))

    keepouts = []
    for href in ("MH3", "MH4", "MH5"):
        mh = by[href]
        keepouts.append(
            (circle_bb(nm(mh.GetPosition().x), nm(mh.GetPosition().y), SCREW_R), "back", href)
        )
    j6b = box(by["J0601"])
    card = (j6b[0] + 0.5, j6b[3] - 0.5, j6b[2] - 0.5, limits[3] + 0.2)
    keepouts.append((card, "back", "TF"))
    j11b = box(by["J1102"])
    keepouts.append(((j11b[0] - 0.3, j11b[1] - 0.3, j11b[2] + 0.3, j11b[3] + 0.3), "back", "J1102"))
    u01b = box(by["U0101"])
    keepouts.append(((u01b[0] - 0.2, u01b[1] - 0.2, u01b[2] + 0.2, u01b[3] + 0.2), "back", "U0101"))

    off = set()
    for kb, side, _lab in keepouts:
        for r, f in by.items():
            if FROZEN.match(r) or r.startswith("FID"):
                continue
            if side == "back" and not f.IsFlipped():
                continue
            if not (SOFT.match(r) or r in MOVABLE_EXTRA):
                continue
            if hit(kb, box(f), 0.05):
                off.add(r)
    print("offenders", sorted(off))

    hard_box = {False: [], True: []}
    for r, f in by.items():
        if r in off or SOFT.match(r):
            continue
        hard_box[f.IsFlipped()].append(box(f))

    occ = []

    def free(bb, back):
        if bb[0] < limits[0] or bb[1] < limits[1] or bb[2] > limits[2] or bb[3] > limits[3]:
            return False
        if any(hit(bb, pb, 0.35) for pb in pth):
            return False
        for kb, side, _ in keepouts:
            if side == "back" and not back:
                continue
            if side == "front" and back:
                continue
            if hit(bb, kb, 0.1):
                return False
        if any(hit(bb, hb) for hb in hard_box[back]):
            return False
        for ob_back, ob in occ:
            if ob_back == back and hit(bb, ob):
                return False
        return True

    for ref in sorted(off):
        f = by[ref]
        ox, oy = nm(f.GetPosition().x), nm(f.GetPosition().y)
        oa, ob = float(f.GetOrientationDegrees()), f.IsFlipped()
        best = None
        for back in (True, False):
            for ang in (oa, 0.0, 90.0, 180.0):
                for dx in range(-24, 25):
                    for dy in range(-24, 25):
                        if math.hypot(dx, dy) > 24:
                            continue
                        x, y = ox + dx, oy + dy
                        if y < RF_Y and oy >= RF_Y:
                            continue
                        set_pose(f, float(x), float(y), back, ang)
                        if free(box(f), back):
                            cand = (0 if back else 1, math.hypot(dx, dy), float(x), float(y), back, ang)
                            if best is None or cand < best:
                                best = cand
            if best and best[1] <= 12:
                break
        if best is None:
            for k in range(200):
                x = 104.0 + (k % 14) * 2.0
                y = 140.0 + (k // 14) * 2.0
                if y > 194:
                    break
                for ang in (0.0, 90.0):
                    for back in (True, False):
                        set_pose(f, float(x), float(y), back, ang)
                        if free(box(f), back):
                            best = (2, 99, float(x), float(y), back, ang)
                            break
                    if best and best[0] == 2:
                        break
                if best and best[0] == 2:
                    break
        if best is None:
            set_pose(f, ox, oy, ob, oa)
            print("FAIL", ref)
            continue
        set_pose(f, best[2], best[3], best[4], best[5])
        occ.append((best[4], box(f)))
        print(f"  {ref}: ({best[2]:.2f},{best[3]:.2f}) {'B' if best[4] else 'F'}")

    if write:
        pcbnew.ZONE_FILLER(b).Fill(b.Zones())
        b.Save(str(BOARD))
        print("saved", BOARD)
    else:
        print("dry-run; --write to save")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
