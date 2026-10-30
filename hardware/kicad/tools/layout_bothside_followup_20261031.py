# -*- coding: utf-8 -*-
"""Surgical follow-up: clear remaining movable pad hard + thermal movables 2026-10-31."""
from __future__ import annotations
import json, math, shutil, sys
from datetime import datetime
from pathlib import Path
import pcbnew

ROOT = Path(r"C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform")
BOARD = ROOT / "hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb"
BAK_DIR = Path(r"D:/pascal-build/pcb")
OUT = BAK_DIR / "layout_bothside_followup_20261031.json"

def nm(v): return pcbnew.ToMM(v)

def pose(fp):
    p=fp.GetPosition()
    return round(nm(p.x),3), round(nm(p.y),3), bool(fp.IsFlipped()), round(fp.GetOrientationDegrees(),1)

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
    out=[]
    if not areas or areas[0][0]<1.0: return []
    maxa=areas[0][0]
    for a,p in areas:
        if a<max(1.0,maxa*0.55): break
        out.append(p)
    return out

write="--write" in sys.argv
ts=datetime.now().strftime("%Y%m%d-%H%M%S")
if write:
    bak=BAK_DIR/f"pascal-sdr-min.before-bothside-followup-{ts}.kicad_pcb"
    shutil.copy2(BOARD,bak); print("backup",bak)

b=pcbnew.LoadBoard(str(BOARD))
by={f.GetReference():f for f in b.GetFootprints()}
edge=b.GetBoardEdgesBoundingBox()
L,T,R,Bot=nm(edge.GetLeft()),nm(edge.GetTop()),nm(edge.GetRight()),nm(edge.GetBottom())
limits=(L+1.5,T+0.4,R-1.5,Bot-0.4)
moves=[]

def hard_pad_hits(ref, bb):
    hits=[]
    for r2,f2 in by.items():
        if r2==ref: continue
        if f2.IsFlipped()!=by[ref].IsFlipped(): continue
        # only care hard (non soft-soft)
        soft=bool(__import__('re').match(r'^(TP|C|R|D|FB|L)\d', r2))
        if soft and __import__('re').match(r'^(TP|C|R|D|FB|L)\d', ref):
            continue
        if hit(bb, pad_box(f2), 0.10):
            hits.append(r2)
    return hits

def try_clear(ref, avoid_boxes, reason, max_r=15.0):
    fp=by[ref]; ox,oy,back,ang=pose(fp)
    best=None; r=0.5
    while r<=max_r+1e-9:
        n=max(16,int(2*math.pi*r/0.5))
        for i in range(n):
            th=2*math.pi*i/n
            x=round(ox+r*math.cos(th),3); y=round(oy+r*math.sin(th),3)
            set_pose(fp,x,y,back,ang)
            pb=pad_box(fp); bb=body_box(fp)
            if pb[0]<limits[0] or pb[1]<limits[1] or pb[2]>limits[2] or pb[3]>limits[3]:
                continue
            if any(hit(bb,w,0.2) or hit(pb,w,0.15) for w in avoid_boxes):
                continue
            hh=hard_pad_hits(ref,pb)
            # allow soft-only hard partners? filter locked connectors later
            hard_partners=[h for h in hh if not __import__('re').match(r'^(TP|C|R|D|FB|L)\d', h)]
            if hard_partners:
                continue
            score=(len(hh), math.hypot(x-ox,y-oy))
            if best is None or score<best[0]:
                best=(score,x,y,back,ang)
                if score[0]==0 and score[1]<=4: 
                    set_pose(fp,ox,oy,back,ang); 
                    break
        if best and best[0][0]==0 and best[0][1]<=4: break
        r+=0.5
    set_pose(fp,ox,oy,back,ang)
    if not best: return False
    _,x,y,back,ang=best
    set_pose(fp,x,y,back,ang)
    moves.append({"ref":ref,"before":{"x":ox,"y":oy},"after":{"x":x,"y":y},"d":round(math.hypot(x-ox,y-oy),3),"reason":reason,"soft_pad_left":best[0][0]})
    print(f"  {ref} -> ({x},{y}) d={moves[-1]['d']} {reason} soft_pad_left={best[0][0]}")
    return True

# 1) Q0110 pad hard softs
print("=== Q0110 pad clear ===")
q=by["Q0110"]; qb=pad_box(q)
for ref in ("C0212","R0702"):
    try_clear(ref, [qb], f"pad_off_Q0110", max_r=12.0)

# 2) MicroSiP: park bottoms away from tops' EP
print("=== MicroSiP repark ===")
# targets: shift B-side ones by fixed deltas from their F partners
sip_plan = [
    # move_ref, partner, preferred absolute-ish offset from partner
    ("U0207", "U0205", 4.0, 0.0),
    ("U0209", "U0205", -4.0, 0.0),  # was overlapping U0205 after shuffle
    ("U0210", "U0211", 4.0, 0.0),
]
# Better: for each F sip, ensure no B sip body on its EP
for fref in ("U0205","U0208","U0211"):
    if fref not in by: continue
    eps=find_eps(by[fref])
    avoid=[]
    for ep in eps:
        l,t,r,b0,w,h=pad_bbox(ep); avoid.append((l,t,r,b0))
    # any B soft/U on window
    for r2,f2 in list(by.items()):
        if not f2.IsFlipped(): continue
        if r2.startswith("TW"): continue
        if not (r2.startswith("U02") or __import__('re').match(r'^(TP|C|R|D|FB|L)\d', r2)): continue
        if hit(body_box(f2), avoid[0] if avoid else (0,0,0,0), 0.05) or any(hit(body_box(f2),w,0.05) for w in avoid):
            # don't move locked
            if r2 in ("J1303",) or r2.startswith("J") or r2.startswith("MH"): continue
            try_clear(r2, avoid, f"sip_win_off_{fref}", max_r=12.0)

for bref in ("U0207","U0209","U0210"):
    if bref not in by: continue
    eps=find_eps(by[bref])
    avoid=[]
    for ep in eps:
        l,t,r,b0,w,h=pad_bbox(ep); avoid.append((l,t,r,b0))
    for r2,f2 in list(by.items()):
        if f2.IsFlipped(): continue
        if not (r2.startswith("U02") or __import__('re').match(r'^(TP|C|R|D|FB|L)\d', r2)): continue
        if any(hit(body_box(f2),w,0.05) for w in avoid):
            if r2.startswith("J") or r2.startswith("MH"): continue
            try_clear(r2, avoid, f"sip_win_off_{bref}", max_r=12.0)

# 3) remaining thermal movables from audit
print("=== thermal leftovers ===")
targets = [
    ("U0213","U0801"),
    ("U0306","U0309"),
    ("FB0302","U0312"),
    ("TP1423","U1205"),
    ("TP1430","U1204"),
    ("U0207","U0102"),
]
for pref, owner in targets:
    if pref not in by or owner not in by: continue
    eps=find_eps(by[owner])
    avoid=[]
    for ep in eps:
        l,t,r,b0,w,h=pad_bbox(ep); avoid.append((l,t,r,b0))
    # also avoid all EP windows on same side as pref
    side_back=by[pref].IsFlipped()
    for r,f in by.items():
        if f.IsFlipped()==side_back: continue  # window is opposite of owner
        # window side == pref side means owner is opposite
        if (f.IsFlipped() and not side_back) or ((not f.IsFlipped()) and side_back):
            for ep in find_eps(f):
                l,t,rgt,b0,w,h=pad_bbox(ep)
                if w*h>=1.0: avoid.append((l,t,rgt,b0))
    # simplify: just owner windows
    eps=find_eps(by[owner]); avoid=[]
    for ep in eps:
        l,t,rgt,b0,w,h=pad_bbox(ep); avoid.append((l,t,rgt,b0))
    try_clear(pref, avoid, f"follow_thermal_{owner}", max_r=14.0)

# verify Q0110
print("=== verify ===")
for ref in ("C0212","R0702"):
    still=hit(pad_box(by[ref]), pad_box(by["Q0110"]), 0.10)
    print(ref, "still_pad_hit_Q0110", still, "pose", pose(by[ref]))

if write:
    tmp=BOARD.with_suffix(".kicad_pcb.tmp_follow")
    b.Save(str(tmp)); tmp.replace(BOARD)
    print("saved", BOARD)
OUT.write_text(json.dumps({"ts":ts,"write":write,"moves":moves},indent=2),encoding="utf-8")
print("wrote", OUT, "moves", len(moves))
