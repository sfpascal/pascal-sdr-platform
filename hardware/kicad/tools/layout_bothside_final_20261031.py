# -*- coding: utf-8 -*-
"""Final surgical lock: clear specific movable residuals without global reshuffle."""
from __future__ import annotations
import json, math, re, shutil, sys
from datetime import datetime
from pathlib import Path
import pcbnew

ROOT = Path(r"C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform")
BOARD = ROOT / "hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb"
BAK_DIR = Path(r"D:/pascal-build/pcb")
SOFT = re.compile(r"^(TP|C|R|D|FB|L)\d")
LOCKED = re.compile(
    r"^(U0501|U0701|U0901|U0101|U0102|R0110|J0101|J0102|J0103|J0104|J0601|J110[1-8]|"
    r"J100[1-6]|J1201|J1202|J1301|J1302|J1303|MH\d+|FID\d+|SW\d+|BT\d+|Y0402|T0401|"
    r"TP096[2-5]|TP0463|Q120\d+|D12\d+|LED\d+|R130\d+|R131\d+|R132\d+|C130\d+|C132\d+|D0115)$"
)

def nm(v): return pcbnew.ToMM(v)
def pose(fp):
    p=fp.GetPosition(); return round(nm(p.x),3), round(nm(p.y),3), bool(fp.IsFlipped()), round(fp.GetOrientationDegrees(),1)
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
    fp.BuildCourtyardCaches()
    layer=pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd
    poly=fp.GetCourtyard(layer); bb=poly.BBox() if poly.OutlineCount() else fp.GetBoundingBox(False)
    return nm(bb.GetLeft()),nm(bb.GetTop()),nm(bb.GetRight()),nm(bb.GetBottom())
def body_box(fp):
    bb=fp.GetBoundingBox(False,False); return nm(bb.GetLeft()),nm(bb.GetTop()),nm(bb.GetRight()),nm(bb.GetBottom())
def hit(a,c,gap=0.1):
    return not (a[2]+gap<=c[0] or c[2]+gap<=a[0] or a[3]+gap<=c[1] or c[3]+gap<=a[1])
def pad_bbox(p):
    bb=p.GetBoundingBox(); return nm(bb.GetLeft()),nm(bb.GetTop()),nm(bb.GetRight()),nm(bb.GetBottom()),nm(bb.GetWidth()),nm(bb.GetHeight())
def find_eps(fp):
    pads=[p for p in fp.Pads() if p.GetAttribute()!=pcbnew.PAD_ATTRIB_NPTH]
    named=[p for p in pads if "EP" in p.GetNumber().upper()]
    if named: return named
    areas=sorted(((pad_bbox(p)[4]*pad_bbox(p)[5],p) for p in pads), key=lambda x:-x[0])
    if not areas or areas[0][0]<1.0: return []
    maxa=areas[0][0]; out=[]
    for a,p in areas:
        if a<max(1.0,maxa*0.55): break
        out.append(p)
    return out

ts=datetime.now().strftime("%Y%m%d-%H%M%S")
bak=BAK_DIR/f"pascal-sdr-min.before-bothside-final-{ts}.kicad_pcb"
shutil.copy2(BOARD,bak); print("backup",bak)
b=pcbnew.LoadBoard(str(BOARD)); by={f.GetReference():f for f in b.GetFootprints()}
edge=b.GetBoardEdgesBoundingBox(); L,T,R,Bot=nm(edge.GetLeft()),nm(edge.GetTop()),nm(edge.GetRight()),nm(edge.GetBottom())
limits=(L+1.5,T+0.4,R-1.5,Bot-0.4)
moves=[]

def hard_conflicts(ref, use="pad"):
    fp=by[ref]; back=fp.IsFlipped(); box=pad_box(fp) if use=="pad" else cy_box(fp)
    hits=[]
    for r2,f2 in by.items():
        if r2==ref or f2.IsFlipped()!=back: continue
        if SOFT.match(ref) and SOFT.match(r2): continue
        b2=pad_box(f2) if use=="pad" else cy_box(f2)
        gap=0.10 if use=="pad" else 0.15
        if hit(box,b2,gap): hits.append(r2)
    return hits

def place_clear(ref, avoid, reason, max_r=16.0, mode="pad"):
    if ref not in by or LOCKED.match(ref): 
        print("skip locked/missing", ref); return False
    fp=by[ref]; ox,oy,back,ang=pose(fp)
    best=None; r=0.5
    while r<=max_r+1e-9:
        n=max(20,int(2*math.pi*r/0.5))
        for i in range(n):
            th=2*math.pi*i/n
            x=round(ox+r*math.cos(th),3); y=round(oy+r*math.sin(th),3)
            set_pose(fp,x,y,back,ang)
            pb=pad_box(fp); cb=cy_box(fp); bb=body_box(fp)
            if pb[0]<limits[0] or pb[1]<limits[1] or pb[2]>limits[2] or pb[3]>limits[3]:
                continue
            if any(hit(bb,w,0.25) or hit(pb,w,0.2) for w in avoid):
                continue
            # no pad hit vs non-soft
            bad=False
            for r2,f2 in by.items():
                if r2==ref or f2.IsFlipped()!=back: continue
                if SOFT.match(r2) and SOFT.match(ref): continue
                if hit(pb, pad_box(f2), 0.10):
                    # allow soft vs soft only already skipped; block any hard
                    if not SOFT.match(r2):
                        bad=True; break
            if bad: continue
            # courtyard vs locked hard
            for r2,f2 in by.items():
                if r2==ref or f2.IsFlipped()!=back: continue
                if SOFT.match(r2): continue
                if hit(cb, cy_box(f2), 0.15):
                    bad=True; break
            if bad: continue
            score=math.hypot(x-ox,y-oy)
            if best is None or score<best[0]:
                best=(score,x,y,back,ang)
                if score<=3.0:
                    set_pose(fp,ox,oy,back,ang); break
        if best and best[0]<=3.0: break
        r+=0.5
    set_pose(fp,ox,oy,back,ang)
    if not best: 
        print("FAIL", ref, reason); return False
    _,x,y,back,ang=best
    set_pose(fp,x,y,back,ang)
    moves.append({"ref":ref,"from":(ox,oy),"to":(x,y),"d":round(best[0],3),"reason":reason})
    print("OK", ref, reason, "d", round(best[0],3), "->", (x,y))
    return True

# Targets
q_avoid=[pad_box(by["Q0110"])]
print("=== Q0110 ===")
place_clear("C0212", q_avoid, "final_off_Q0110")
place_clear("R0702", q_avoid, "final_off_Q0110")

print("=== U0213 off U0501 ===")
if "U0213" in by and "U0501" in by:
    place_clear("U0213", [cy_box(by["U0501"]), pad_box(by["U0501"])], "final_off_U0501", max_r=12.0)

print("=== thermal movables ===")
pairs=[("TP1430","U1204"),("U0210","U0211"),("U0207","U0102"),("U0306","U0309"),("U0209","U0205"),("U0205","U0209")]
# Prefer move the first of each if movable
for pref, owner in pairs:
    if pref not in by or owner not in by: continue
    if LOCKED.match(pref): 
        # try the other
        pref, owner = owner, pref
        if LOCKED.match(pref) or pref not in by: continue
    avoid=[]
    for ep in find_eps(by[owner]):
        l,t,r,b0,w,h=pad_bbox(ep); avoid.append((l,t,r,b0))
    # also clear mutual if both MicroSiP: ensure pref body not on owner EP and not on partner body center
    place_clear(pref, avoid, f"final_thermal_{owner}", max_r=14.0)

# Park MicroSiP bottoms to known clear relative offsets if still overlapping
print("=== SIP absolute park ===")
# Get F positions and place B counterparts offset +X/+Y away from EP
for fref, bref, dx, dy in (
    ("U0205","U0207", 5.0, 0.0),
    ("U0208","U0209", -5.0, 0.0),
    ("U0211","U0210", 5.0, 0.0),
):
    if fref not in by or bref not in by: continue
    fx,fy,fback,fang=pose(by[fref])
    # prefer keeping bref on back
    bx,by0,bback,bang=pose(by[bref])
    target=(round(fx+dx,3), round(fy+dy,3))
    # only if still hitting
    eps=find_eps(by[fref]); avoid=[]
    for ep in eps:
        l,t,r,b0,w,h=pad_bbox(ep); avoid.append((l,t,r,b0))
    if any(hit(body_box(by[bref]),w,0.05) for w in avoid) or any(hit(body_box(by[fref]), pad_bbox(ep)[:4],0.05) for ep in find_eps(by[bref])):
        ox,oy,back,ang=pose(by[bref])
        set_pose(by[bref], target[0], target[1], True, ang)
        # validate limits + hard
        pb=pad_box(by[bref])
        ok=pb[0]>=limits[0] and pb[2]<=limits[2] and pb[1]>=limits[1] and pb[3]<=limits[3]
        if ok and not any(hit(body_box(by[bref]),w,0.2) for w in avoid):
            moves.append({"ref":bref,"from":(ox,oy),"to":target,"d":round(math.hypot(target[0]-ox,target[1]-oy),3),"reason":f"sip_park_{fref}"})
            print("PARK", bref, target)
        else:
            set_pose(by[bref], ox,oy,back,ang)
            place_clear(bref, avoid, f"sip_park_search_{fref}", max_r=14.0)

print("=== VERIFY ===")
for ref in ("C0212","R0702"):
    print(ref, "pad_hit_Q0110", hit(pad_box(by[ref]), pad_box(by["Q0110"]), 0.10), pose(by[ref]))
if "U0213" in by:
    print("U0213 cy_hit_U0501", hit(cy_box(by["U0213"]), cy_box(by["U0501"]), 0.15), pose(by["U0213"]))

tmp=BOARD.with_suffix(".kicad_pcb.tmp_final")
b.Save(str(tmp)); tmp.replace(BOARD)
print("saved", BOARD, "moves", len(moves))
(BAK_DIR/"layout_bothside_final_20261031.json").write_text(json.dumps({"ts":ts,"moves":moves},indent=2),encoding="utf-8")
