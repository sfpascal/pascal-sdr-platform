# -*- coding: utf-8 -*-
"""Clear remaining softs sitting on thermal windows (final)."""
from __future__ import annotations
import math, re, shutil
from datetime import datetime
from pathlib import Path
import pcbnew

ROOT=Path(r"C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform")
BOARD=ROOT/"hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb"
BAK=Path(r"D:/pascal-build/pcb")
SOFT=re.compile(r"^(TP|C|R|D|FB|L)\d")
LOCKED=re.compile(r"^(U0501|U0701|U0901|U0101|U0102|R0110|J\d+|MH\d+|FID\d+|SW\d+|BT\d+|Y0402|T0401|TP096[2-5]|TP0463|Q120\d+|D12\d+|LED\d+|R130\d+|R131\d+|R132\d+|C130\d+|C132\d+|D0115)$")

def nm(v): return pcbnew.ToMM(v)
def pose(fp):
    p=fp.GetPosition(); return round(nm(p.x),3),round(nm(p.y),3),bool(fp.IsFlipped()),round(fp.GetOrientationDegrees(),1)
def set_pose(fp,x,y,back,ang):
    if fp.IsFlipped()!=back: fp.Flip(fp.GetPosition(), False)
    fp.SetPosition(pcbnew.VECTOR2I_MM(x,y)); fp.SetOrientationDegrees(ang)
def pad_box(fp):
    xs,ys=[],[]
    for p in fp.Pads():
        if p.GetAttribute()==pcbnew.PAD_ATTRIB_NPTH: continue
        bb=p.GetBoundingBox(); xs+=[nm(bb.GetLeft()),nm(bb.GetRight())]; ys+=[nm(bb.GetTop()),nm(bb.GetBottom())]
    if not xs:
        bb=fp.GetBoundingBox(False,False); return nm(bb.GetLeft()),nm(bb.GetTop()),nm(bb.GetRight()),nm(bb.GetBottom())
    return min(xs),min(ys),max(xs),max(ys)
def cy_box(fp):
    fp.BuildCourtyardCaches(); layer=pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd
    poly=fp.GetCourtyard(layer); bb=poly.BBox() if poly.OutlineCount() else fp.GetBoundingBox(False)
    return nm(bb.GetLeft()),nm(bb.GetTop()),nm(bb.GetRight()),nm(bb.GetBottom())
def body_box(fp):
    bb=fp.GetBoundingBox(False,False); return nm(bb.GetLeft()),nm(bb.GetTop()),nm(bb.GetRight()),nm(bb.GetBottom())
def hit(a,c,gap=0.1):
    return not (a[2]+gap<=c[0] or c[2]+gap<=a[0] or a[3]+gap<=c[1] or c[3]+gap<=a[1])
def pad_bbox(p):
    bb=p.GetBoundingBox(); return nm(bb.GetLeft()),nm(bb.GetTop()),nm(bb.GetRight()),nm(bb.GetBottom()),nm(bb.GetWidth()),nm(bb.GetHeight())
def find_eps(fp):
    ps=[p for p in fp.Pads() if p.GetAttribute()!=pcbnew.PAD_ATTRIB_NPTH]
    named=[p for p in ps if "EP" in p.GetNumber().upper()]
    if named: return named
    areas=sorted(((pad_bbox(p)[4]*pad_bbox(p)[5],p) for p in ps), key=lambda x:-x[0])
    if not areas or areas[0][0]<1.0: return []
    maxa=areas[0][0]; out=[]
    for a,p in areas:
        if a<max(1.0,maxa*0.55): break
        out.append(p)
    return out

ts=datetime.now().strftime("%Y%m%d-%H%M%S")
shutil.copy2(BOARD, BAK/f"pascal-sdr-min.before-thermal-softs-{ts}.kicad_pcb")
b=pcbnew.LoadBoard(str(BOARD)); by={f.GetReference():f for f in b.GetFootprints()}
edge=b.GetBoardEdgesBoundingBox(); L,T,R,Bot=nm(edge.GetLeft()),nm(edge.GetTop()),nm(edge.GetRight()),nm(edge.GetBottom())
limits=(L+1.5,T+0.4,R-1.5,Bot-0.4)

# collect ALL thermal windows by side
wins={False:[], True:[]}
for r,f in by.items():
    for ep in find_eps(f):
        l,t,rgt,bot,w,h=pad_bbox(ep)
        if w*h<1.0: continue
        on_back = not f.IsFlipped()
        wins[on_back].append((l,t,rgt,bot))

SOFTS=["C0707","R0137","C0123","C0391","C0405","C0319","C0507","C0325","R0502","R0726","C0450","C0466","TP1430","C0134","R0715","R0718"]
moves=[]
for ref in SOFTS:
    if ref not in by or LOCKED.match(ref): continue
    fp=by[ref]; ox,oy,back,ang=pose(fp)
    avoid=wins[back]
    best=None; r=0.5
    while r<=10+1e-9:
        n=max(16,int(2*math.pi*r/0.5))
        for i in range(n):
            th=2*math.pi*i/n
            x=round(ox+r*math.cos(th),3); y=round(oy+r*math.sin(th),3)
            set_pose(fp,x,y,back,ang)
            pb=pad_box(fp); cb=cy_box(fp); bb=body_box(fp)
            if pb[0]<limits[0] or pb[1]<limits[1] or pb[2]>limits[2] or pb[3]>limits[3]:
                continue
            if any(hit(bb,w,0.2) or hit(pb,w,0.15) for w in avoid):
                continue
            bad=False
            for r2,f2 in by.items():
                if r2==ref or f2.IsFlipped()!=back or SOFT.match(r2): continue
                if hit(pb,pad_box(f2),0.10) or hit(cb,cy_box(f2),0.15):
                    bad=True; break
            if bad: continue
            score=math.hypot(x-ox,y-oy)
            if best is None or score<best[0]:
                best=(score,x,y)
                if score<=2.0: break
        if best and best[0]<=2.0: break
        r+=0.5
    set_pose(fp,ox,oy,back,ang)
    if not best:
        print("FAIL",ref); continue
    set_pose(fp,best[1],best[2],back,ang)
    moves.append(ref); print("OK",ref,"d",round(best[0],3))

# U0306 vs U0309 mutual — try shift U0306 further if still on each other's window
if "U0306" in by and "U0309" in by:
    avoid=[]
    for ep in find_eps(by["U0309"]):
        l,t,rgt,bot,w,h=pad_bbox(ep); avoid.append((l,t,rgt,bot))
    fp=by["U0306"]; ox,oy,back,ang=pose(fp)
    if any(hit(body_box(fp),w,0.05) for w in avoid):
        best=None; r=0.5
        while r<=12+1e-9:
            n=max(16,int(2*math.pi*r/0.5))
            for i in range(n):
                th=2*math.pi*i/n
                x=round(ox+r*math.cos(th),3); y=round(oy+r*math.sin(th),3)
                set_pose(fp,x,y,back,ang)
                pb=pad_box(fp); cb=cy_box(fp); bb=body_box(fp)
                if pb[0]<limits[0] or pb[2]>limits[2] or pb[1]<limits[1] or pb[3]>limits[3]:
                    continue
                if any(hit(bb,w,0.25) for w in avoid): continue
                bad=False
                for r2,f2 in by.items():
                    if r2=="U0306" or f2.IsFlipped()!=back or SOFT.match(r2): continue
                    if hit(pb,pad_box(f2),0.10) or hit(cb,cy_box(f2),0.15):
                        bad=True; break
                if bad: continue
                score=math.hypot(x-ox,y-oy)
                if best is None or score<best[0]: best=(score,x,y)
            r+=0.5
        set_pose(fp,ox,oy,back,ang)
        if best:
            set_pose(fp,best[1],best[2],back,ang); moves.append("U0306"); print("OK U0306 d",round(best[0],3))
        else:
            print("FAIL U0306 vs U0309")

tmp=BOARD.with_suffix(".kicad_pcb.tmp_ts"); b.Save(str(tmp)); tmp.replace(BOARD)
print("saved",len(moves),moves)
