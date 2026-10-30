import math
from pathlib import Path
import pcbnew

BOARD = Path(r"C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform\hardware\kicad\pascal-sdr-min\pascal-sdr-min.kicad_pcb")
GAP=0.12
STEP=0.4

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
limits=(nm(e.GetLeft())+0.5, nm(e.GetTop())+0.5, nm(e.GetRight())-0.5, nm(e.GetBottom())-0.5)
print("limits", limits)

skip=set(["R1308","R1309","R1310","R1311","R1312","R1313","R1314","R1315","R1305","R1307"])
# flip to front in memory for size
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
    for pad in fp.Pads():
        if pad.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH):
            bb=pad.GetBoundingBox()
            occ.append((nm(bb.GetLeft()), nm(bb.GetTop()), nm(bb.GetRight()), nm(bb.GetBottom())))

tw,th=1.95,1.03
regions=[
 ("east", 170.5, 181.0, 180.0, 195.0),
 ("west", 150.0, 156.0, 180.0, 195.0),
 ("SE", 170.5, 181.0, 188.0, 195.0),
 ("far_east", 174.0, 181.0, 184.0, 195.0),
 ("northish", 170.5, 181.0, 170.0, 188.0),
]
for name,x0,x1,y0,y1 in regions:
    slots=[]
    x=x0
    while x<=x1+1e-9:
        y=y0
        while y<=y1+1e-9:
            nb=(x-tw/2,y-th/2,x+tw/2,y+th/2)
            if not (limits[0]<=nb[0] and nb[2]<=limits[2] and limits[1]<=nb[1] and nb[3]<=limits[3]):
                y+=STEP; continue
            if 156<=x<=170.5 and 187.8<=y<=193.2:
                y+=STEP; continue
            if not any(hit(nb,ob) for ob in occ):
                slots.append((math.hypot(x-163.16,y-190.3),x,y))
            y+=STEP
        x+=STEP
    slots.sort()
    print(f"{name}: {len(slots)} free; nearest:", slots[:8])
