import math
from pathlib import Path
import pcbnew

BOARD = Path(r"C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform\hardware\kicad\pascal-sdr-min\pascal-sdr-min.kicad_pcb")
GAP=0.15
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
# Flip like script
for ref in ["R1308","R1309","R1310","R1311","R1312","R1313","R1314","R1315","R1305","R1307"]:
    fp=by[ref]
    if fp.IsFlipped():
        fp.Flip(fp.GetPosition(), False)
    try: fp.SetOrientationDegrees(0.0)
    except: pass
    print(ref, "now flipped", fp.IsFlipped(), "at", nm(fp.GetPosition().x), nm(fp.GetPosition().y), "box", box(fp))

skip=set(["R1308","R1309","R1310","R1311","R1312","R1313","R1314","R1315","R1305","R1307"])
occ=[]
for fp in board.GetFootprints():
    if fp.GetReference() in skip: continue
    if not fp.IsFlipped():
        occ.append(box(fp))
print("occ front count", len(occ))
# test one candidate
tw,th=1.95,1.03
x,y=163.2,196.0
nb=(x-tw/2,y-th/2,x+tw/2,y+th/2)
hits=[ob for ob in occ if hit(nb,ob)]
print("candidate", nb, "hitcount", len(hits))
for h in hits[:10]:
    print(" ", h)
# which refs?
for fp in board.GetFootprints():
    if fp.GetReference() in skip or fp.IsFlipped(): continue
    b=box(fp)
    if hit(nb,b):
        print("HIT by", fp.GetReference(), b)
