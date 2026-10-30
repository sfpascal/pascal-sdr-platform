"""Probe denser-spaced free centers for 0402 F.Cu near J1201."""
import math
from pathlib import Path
import pcbnew

BOARD = Path(r"C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform\hardware\kicad\pascal-sdr-min\pascal-sdr-min.kicad_pcb")
GAP=0.10

def box(fp):
    fp.BuildCourtyardCaches()
    layer = pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd
    poly = fp.GetCourtyard(layer)
    bb = poly.BBox() if poly.OutlineCount() else fp.GetBoundingBox(False)
    return (pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetTop()), pcbnew.ToMM(bb.GetRight()), pcbnew.ToMM(bb.GetBottom()))

def hit(a,b,gap=GAP):
    return not (a[2]+gap<=b[0] or b[2]+gap<=a[0] or a[3]+gap<=b[1] or b[3]+gap<=a[1])

board=pcbnew.LoadBoard(str(BOARD))
by={f.GetReference():f for f in board.GetFootprints()}
nm=pcbnew.ToMM
e=board.GetBoardEdgesBoundingBox()
limits=(nm(e.GetLeft())+0.4, nm(e.GetTop())+0.4, nm(e.GetRight())-0.4, nm(e.GetBottom())-0.4)

skip=set(["R1305","R1308","R1309","R1310","R1311","R1307","R1313","R1314","R1315"])
for ref in skip:
    fp=by[ref]
    if fp.IsFlipped():
        fp.Flip(fp.GetPosition(), False)
    try: fp.SetOrientationDegrees(0.0)
    except: pass

occ=[]
for fp in board.GetFootprints():
    if fp.GetReference() in skip: continue
    if not fp.IsFlipped():
        occ.append(box(fp))

tw,th=1.95,1.03
STEP=2.05  # ~ footprint pitch
slots=[]
x=150.0
while x<=181.0:
    y=170.0
    while y<=195.0:
        nb=(x-tw/2,y-th/2,x+tw/2,y+th/2)
        if not (limits[0]<=nb[0] and nb[2]<=limits[2] and limits[1]<=nb[1] and nb[3]<=limits[3]):
            y+=STEP; continue
        if 155.5<=x<=171.0 and 187.5<=y<=193.5:
            y+=STEP; continue
        if not any(hit(nb,ob) for ob in occ):
            slots.append((math.hypot(x-163.16,y-190.3),x,y))
        y+=STEP
    x+=STEP
slots.sort()
print("coarse slots", len(slots))
for s in slots[:40]:
    print(s)
