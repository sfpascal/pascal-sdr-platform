# -*- coding: utf-8 -*-
"""Clear softs crowding recently moved ICs + remaining thermal movables."""
from __future__ import annotations
import json, math, re, shutil
from datetime import datetime
from pathlib import Path
import pcbnew

ROOT = Path(r"C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform")
BOARD = ROOT / "hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb"
BAK = Path(r"D:/pascal-build/pcb")
SOFT=re.compile(r"^(TP|C|R|D|FB|L)\d")
LOCKED=re.compile(
    r"^(U0501|U0701|U0901|U0101|U0102|R0110|J\d+|MH\d+|FID\d+|SW\d+|BT\d+|Y0402|T0401|"
    r"TP096[2-5]|TP0463|Q120\d+|D12\d+|LED\d+|R130\d+|R131\d+|R132\d+|C130\d+|C132\d+|D0115)$"
)
ANCHORS=["U0205","U0207","U0208","U0209","U0210","U0211","U0213","U0306","U0604","U1301","U0801","U1205","U1204"]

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
shutil.copy2(BOARD, BAK/f"pascal-sdr-min.before-bothside-softnudge-{ts}.kicad_pcb")
b=pcbnew.LoadBoard(str(BOARD)); by={f.GetReference():f for f in b.GetFootprints()}
edge=b.GetBoardEdgesBoundingBox(); L,T,R,Bot=nm(edge.GetLeft()),nm(edge.GetTop()),nm(edge.GetRight()),nm(edge.GetBottom())
limits=(L+1.5,T+0.4,R-1.5,Bot-0.4)
moves=[]

def nudge_soft(ref, avoid_boxes, reason):
    if ref not in by or LOCKED.match(ref) or not SOFT.match(ref): return False
    fp=by[ref]; ox,oy,back,ang=pose(fp)
    best=None; r=0.5
    while r<=8.0+1e-9:
        n=max(16,int(2*math.pi*r/0.5))
        for i in range(n):
            th=2*math.pi*i/n
            x=round(ox+r*math.cos(th),3); y=round(oy+r*math.sin(th),3)
            set_pose(fp,x,y,back,ang)
            pb=pad_box(fp); cb=cy_box(fp); bb=body_box(fp)
            if pb[0]<limits[0] or pb[1]<limits[1] or pb[2]>limits[2] or pb[3]>limits[3]:
                continue
            if any(hit(bb,w,0.2) or hit(pb,w,0.15) for w in avoid_boxes):
                continue
            # no pad/cy hit vs non-soft
            bad=False
            for r2,f2 in by.items():
                if r2==ref or f2.IsFlipped()!=back: continue
                if SOFT.match(r2): continue
                if hit(pb,pad_box(f2),0.10) or hit(cb,cy_box(f2),0.15):
                    bad=True; break
            if bad: continue
            # minimize soft pad hits
            sh=0
            for r2,f2 in by.items():
                if r2==ref or f2.IsFlipped()!=back or not SOFT.match(r2): continue
                if hit(pb,pad_box(f2),0.10): sh+=1
            score=(sh, math.hypot(x-ox,y-oy))
            if best is None or score<best[0]:
                best=(score,x,y,back,ang)
                if sh==0 and score[1]<=2.5:
                    set_pose(fp,ox,oy,back,ang); break
        if best and best[0][0]==0 and best[0][1]<=2.5: break
        r+=0.5
    set_pose(fp,ox,oy,back,ang)
    if not best: return False
    _,x,y,back,ang=best
    set_pose(fp,x,y,back,ang)
    moves.append({"ref":ref,"d":round(best[0][1],3),"reason":reason,"to":(x,y)})
    print("soft",ref,reason,"d",round(best[0][1],3))
    return True

def nudge_ic(ref, avoid_boxes, reason, max_r=10.0):
    if ref not in by or LOCKED.match(ref): return False
    fp=by[ref]; ox,oy,back,ang=pose(fp)
    best=None; r=0.5
    while r<=max_r+1e-9:
        n=max(16,int(2*math.pi*r/0.5))
        for i in range(n):
            th=2*math.pi*i/n
            x=round(ox+r*math.cos(th),3); y=round(oy+r*math.sin(th),3)
            set_pose(fp,x,y,back,ang)
            pb=pad_box(fp); cb=cy_box(fp); bb=body_box(fp)
            if pb[0]<limits[0] or pb[1]<limits[1] or pb[2]>limits[2] or pb[3]>limits[3]:
                continue
            if any(hit(bb,w,0.25) or hit(pb,w,0.2) for w in avoid_boxes):
                continue
            bad=False
            for r2,f2 in by.items():
                if r2==ref or f2.IsFlipped()!=back: continue
                if SOFT.match(r2): continue
                if hit(pb,pad_box(f2),0.10) or hit(cb,cy_box(f2),0.15):
                    bad=True; break
            if bad: continue
            score=math.hypot(x-ox,y-oy)
            if best is None or score<best:
                best=score; bestp=(x,y,back,ang)
                if score<=3: 
                    set_pose(fp,ox,oy,back,ang); break
        if best is not None and best<=3: break
        r+=0.5
    set_pose(fp,ox,oy,back,ang)
    if best is None: return False
    x,y,back,ang=bestp
    set_pose(fp,x,y,back,ang)
    moves.append({"ref":ref,"d":round(best,3),"reason":reason,"to":(x,y)})
    print("ic",ref,reason,"d",round(best,3))
    return True

# softs overlapping anchors (pad or cy)
for a in ANCHORS:
    if a not in by: continue
    ab=cy_box(by[a]); ap=pad_box(by[a]); back=by[a].IsFlipped()
    for r,f in list(by.items()):
        if not SOFT.match(r) or LOCKED.match(r) or f.IsFlipped()!=back: continue
        if hit(cy_box(f),ab,0.15) or hit(pad_box(f),ap,0.10):
            nudge_soft(r, [ab,ap], f"clear_near_{a}")

# U0209 off U0604/U1301
if "U0209" in by:
    avoid=[]
    for o in ("U0604","U1301"):
        if o in by: avoid += [cy_box(by[o]), pad_box(by[o])]
    if avoid: nudge_ic("U0209", avoid, "off_U0604_U1301")

# thermal leftovers
for pref, owner in (("U0213","U0801"),("TP1430","U1205"),("C0134","U0209"),("R0715","U0209"),("R0718","U0209"),("C0466","U0306"),("U0306","U0310")):
    if pref not in by or owner not in by: continue
    avoid=[]
    for ep in find_eps(by[owner]):
        l,t,r,b0,w,h=pad_bbox(ep); avoid.append((l,t,r,b0))
    if SOFT.match(pref):
        nudge_soft(pref, avoid, f"therm_{owner}")
    else:
        nudge_ic(pref, avoid, f"therm_{owner}")

tmp=BOARD.with_suffix(".kicad_pcb.tmp_soft"); b.Save(str(tmp)); tmp.replace(BOARD)
print("saved moves",len(moves))
(BAK/"layout_bothside_softnudge_20261031.json").write_text(json.dumps(moves,indent=2),encoding="utf-8")
