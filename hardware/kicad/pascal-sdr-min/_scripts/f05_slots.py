"""Find free courtyard slots near J1201 for 0402-ish R moves (F/B)."""
import math
from pathlib import Path
import pcbnew

BOARD = Path(r"C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform\hardware\kicad\pascal-sdr-min\pascal-sdr-min.kicad_pcb")
GAP = 0.12
STEP = 0.4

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

def hit(a, b, gap=GAP):
    return not (a[2]+gap<=b[0] or b[2]+gap<=a[0] or a[3]+gap<=b[1] or b[3]+gap<=a[1])

board = pcbnew.LoadBoard(str(BOARD))
by = {f.GetReference(): f for f in board.GetFootprints()}
nm = pcbnew.ToMM
probe = by["R1305"]  # 0402-like size reference
pb = box(probe)
pw, ph = pb[2]-pb[0], pb[3]-pb[1]
print("probe R1305 courtyard size", round(pw,3), round(ph,3), "flipped", probe.IsFlipped())

for side_back in (False, True):
    occupied = []
    for fp in board.GetFootprints():
        if fp.IsFlipped() == side_back:
            occupied.append(box(fp))
        # PTH always both
        for pad in fp.Pads():
            if pad.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH):
                bb = pad.GetBoundingBox()
                occupied.append((nm(bb.GetLeft()), nm(bb.GetTop()), nm(bb.GetRight()), nm(bb.GetBottom())))
    # grid search region around J1201
    hits = []
    for x in [i*STEP for i in range(int(150/STEP), int(185/STEP))]:
        for y in [i*STEP for i in range(int(170/STEP), int(200/STEP))]:
            # skip J1201 body
            if 156 <= x <= 170.5 and 187.5 <= y <= 193.5:
                continue
            nb = (x-pw/2, y-ph/2, x+pw/2, y+ph/2)
            if any(hit(nb, ob) for ob in occupied):
                continue
            # distance to J1201 center
            d = math.hypot(x-163.16, y-190.3)
            hits.append((d, x, y))
    hits.sort()
    print(f"\nside_back={side_back} free slots {len(hits)}; nearest 25:")
    for d,x,y in hits[:25]:
        print(f"  d={d:.2f} ({x:.2f},{y:.2f})")
