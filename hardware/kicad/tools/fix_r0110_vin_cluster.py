"""Park R0110 clear of J0101/J0102 PTH and restore VIN-cluster caps from HEAD.

Search ignores soft parts for the pocket, then rehomes only blockers.
--write to save.
"""
from __future__ import annotations

import math
import re
import subprocess
import sys
from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parents[3]
PCB = ROOT / "hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb"
GAP = 0.15
PTH_GAP = 0.35
RF_Y = 130.5
SOFT = re.compile(r"^(TP|C|R|D|FB)\d")
RESTORE = (
    "C0169",
    "C0142",
    "D0101",
    "C0143",
    "C0427",
    "C0202",
    "C0200",
    "C0207",
    "C0201",
    "C0333",
    "C0329",
    "C0330",
    "R0207",
)


def box(fp):
    fp.BuildCourtyardCaches()
    layer = pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd
    poly = fp.GetCourtyard(layer)
    bb = poly.BBox() if poly.OutlineCount() else fp.GetBoundingBox(False)
    return (
        pcbnew.ToMM(bb.GetLeft()),
        pcbnew.ToMM(bb.GetTop()),
        pcbnew.ToMM(bb.GetRight()),
        pcbnew.ToMM(bb.GetBottom()),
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
    nm = pcbnew.ToMM
    raw = subprocess.check_output(
        ["git", "show", "HEAD:hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb"],
        cwd=ROOT,
    )
    tmp = Path(r"D:/pascal-build/pcb/head_pcb.kicad_pcb")
    tmp.parent.mkdir(parents=True, exist_ok=True)
    tmp.write_bytes(raw)
    bh = pcbnew.LoadBoard(str(tmp))
    b = pcbnew.LoadBoard(str(PCB))
    by = {f.GetReference(): f for f in b.GetFootprints()}

    for ref in RESTORE:
        h = bh.FindFootprintByReference(ref)
        set_pose(
            by[ref],
            nm(h.GetPosition().x),
            nm(h.GetPosition().y),
            h.IsFlipped(),
            float(h.GetOrientationDegrees()),
        )
    print("restored", len(RESTORE), "from HEAD")

    edge = b.GetBoardEdgesBoundingBox()
    limits = (
        nm(edge.GetLeft()) + 0.4,
        nm(edge.GetTop()) + 0.4,
        nm(edge.GetRight()) - 0.4,
        nm(edge.GetBottom()) - 0.4,
    )
    ax = nm(by["U0101"].GetPosition().x)
    ay = nm(by["U0101"].GetPosition().y)
    soft = {r for r in by if SOFT.match(r) and r != "R0110"}
    hard = {r for r in by if r not in soft and r != "R0110"}
    pth = []
    for r, f in by.items():
        if r == "R0110" or not is_conn_pth(f):
            continue
        bb = f.GetBoundingBox(False)
        pth.append((nm(bb.GetLeft()), nm(bb.GetTop()), nm(bb.GetRight()), nm(bb.GetBottom())))

    def free_hard(bb, back):
        if bb[0] < limits[0] or bb[1] < limits[1] or bb[2] > limits[2] or bb[3] > limits[3]:
            return False
        if any(hit(bb, pb, PTH_GAP) for pb in pth):
            return False
        for r in hard:
            if by[r].IsFlipped() != back:
                continue
            if hit(bb, box(by[r])):
                return False
        return True

    fp = by["R0110"]
    best = None
    for back in (False, True):
        for ang in (0.0, 90.0, 180.0, 270.0):
            for x in range(int(limits[0] + 5), int(limits[2] - 5)):
                for y in range(int(max(RF_Y + 3, ay - 20)), int(min(limits[3] - 5, ay + 16))):
                    d = math.hypot(x - ax, y - ay)
                    if d > 20:
                        continue
                    set_pose(fp, float(x), float(y), back, ang)
                    bb = box(fp)
                    if not free_hard(bb, back):
                        continue
                    bl = [
                        r
                        for r in soft
                        if by[r].IsFlipped() == back and hit(bb, box(by[r]))
                    ]
                    cand = (d, len(bl), float(x), float(y), back, ang, tuple(bl))
                    if best is None or cand < best:
                        best = cand
            if best and best[0] <= 12 and best[1] <= 12:
                break
        if best and best[0] <= 12 and best[1] <= 12:
            break

    if best is None:
        raise RuntimeError("R0110: no hard-clear pocket")
    set_pose(fp, best[2], best[3], best[4], best[5])
    print(
        f"R0110: ({best[2]:.1f}, {best[3]:.1f}) {'B' if best[4] else 'F'} "
        f"{best[5]:.0f}° d={best[0]:.2f} soft={best[1]}"
    )

    def free_all(bb, back, ignore):
        if not free_hard(bb, back):
            return False
        for r, f in by.items():
            if r in ignore or r == "R0110":
                continue
            if f.IsFlipped() != back:
                continue
            if hit(bb, box(f)):
                return False
        return True

    for ref in best[6]:
        f = by[ref]
        h = bh.FindFootprintByReference(ref)
        if h is None:
            ox, oy = nm(f.GetPosition().x), nm(f.GetPosition().y)
            ob, oa = f.IsFlipped(), float(f.GetOrientationDegrees())
        else:
            ox, oy = nm(h.GetPosition().x), nm(h.GetPosition().y)
            ob, oa = h.IsFlipped(), float(h.GetOrientationDegrees())
        best_r = None
        for back in (True, False, ob):
            for ang in (oa, 0.0, 90.0, 180.0):
                for step, max_d in ((1.0, 16), (0.5, 10)):
                    n = int(max_d / step)
                    for ix in range(-n, n + 1):
                        for iy in range(-n, n + 1):
                            dx, dy = ix * step, iy * step
                            if math.hypot(dx, dy) > max_d:
                                continue
                            x, y = ox + dx, oy + dy
                            if y < RF_Y:
                                continue
                            set_pose(f, float(x), float(y), back, ang)
                            if free_all(box(f), back, {ref} | set(best[6]) - {ref}):
                                # allow unresolved siblings temporarily
                                pass
                            set_pose(f, float(x), float(y), back, ang)
                            if free_all(box(f), back, {ref}):
                                cand = (
                                    0 if back == ob else 1,
                                    math.hypot(dx, dy),
                                    float(x),
                                    float(y),
                                    back,
                                    ang,
                                )
                                if best_r is None or cand < best_r:
                                    best_r = cand
                    if best_r and best_r[1] <= 8:
                        break
                if best_r and best_r[1] <= 8:
                    break
            if best_r and best_r[1] <= 8:
                break
        if best_r is None:
            set_pose(f, ox, oy, ob, oa)
            print(f"  {ref}: OPEN (HEAD restored)")
        else:
            set_pose(f, best_r[2], best_r[3], best_r[4], best_r[5])
            print(
                f"  {ref}: ({best_r[2]:.2f}, {best_r[3]:.2f}) "
                f"{'B' if best_r[4] else 'F'} d={best_r[1]:.1f}"
            )

    rb = box(by["R0110"])
    hits = [
        r
        for r, f in by.items()
        if r != "R0110" and f.IsFlipped() == by["R0110"].IsFlipped() and hit(rb, box(f))
    ]
    print("remaining courtyard hits", hits)
    j2 = by["J0102"].GetBoundingBox(False)
    j2b = (nm(j2.GetLeft()), nm(j2.GetTop()), nm(j2.GetRight()), nm(j2.GetBottom()))
    print("vs J0102", hit(rb, j2b, PTH_GAP))

    print("refilling zones...")
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    if write:
        b.Save(str(PCB))
        print(
            "saved R0110",
            nm(by["R0110"].GetPosition().x),
            nm(by["R0110"].GetPosition().y),
            "B" if by["R0110"].IsFlipped() else "F",
        )
    else:
        print("dry-run ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
