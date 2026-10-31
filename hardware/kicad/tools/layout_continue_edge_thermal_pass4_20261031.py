# -*- coding: utf-8 -*-
"""Pass4: park large PMICs in SE/NE safe pockets; soft mop to convergence."""
from __future__ import annotations
import json, math, re, shutil
from collections import defaultdict
from datetime import datetime
from pathlib import Path
import pcbnew

def log(*a): print(*a, flush=True)

ROOT = Path(r"C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform")
BOARD = ROOT / "hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb"
BAK_DIR = Path(r"D:/pascal-build/pcb")
OUT_JSON = BAK_DIR / "layout_continue_edge_thermal_pass4_20261031.json"
DOC = ROOT / "docs/specs/layout-continue-edge-thermal-2026-10-31.md"
ASM_DIR = ROOT / "hardware/kicad/pascal-sdr-min/assembly"

SOFT = re.compile(r"^(TP|C|R|D|FB|L)\d")
HMI = re.compile(r"^(J120\d+|SW120\d+|D12\d+|Q120\d+|R130\d+|R131\d+|R132\d+|C130\d+|C132\d+|BT\d+|LED\d+|D0115)$")
PROTECTED = re.compile(
    r"^(U0501|U0701|U0901|U0101|U0102|R0110|J0101|J0102|J0103|J0104|J0601|"
    r"J100[1-6]|J110[1-8]|J1201|J1202|J1301|J1302|J1303|MH\d+|FID\d+|BT\d+|"
    r"Y0402|Y0401|Y0403|Y0601|T0401|TP096[2-5]|TP0463|SW120\d+|Q0110|U0401)$"
)
POWER_MOVE = {
    "U0203","U0402","U0403","U0606","U0207","U0802","U0308","U0312",
    "U0206","U0209","U0211","U1206","U1205","U1204","U0205","U0208","U0210","U0214","U0603","U0604",
}
EXEMPT = {
    frozenset(("J0102","U0102")), frozenset(("U0102","U0101")),
    frozenset(("SW1203","J1201")), frozenset(("SW1201","SW1202")),
}
EP_HINT = ("1EP","2EP","PowerPAK","ThermalVias","QFN","DFN","WSON","LFCSP","VQFN","WQFN",
           "TQFN","MicroSiP","SIL0008","DRV0006","RNQ","RKS","RGZ","485","NLG","MPM3860","ThermalBack")
POWER_KEYS = ("TPS","MPM","NCV","ADM","ADP","SQJ","TVS","SGM","USB3320","AD95","9FGV",
              "TUSB","HD3SS","TMP1075","LM74","CSD","AD9545")
EDGE=1.5; MH_R=3.2; NEVER=set()

def nm(v): return pcbnew.ToMM(v)
def soft(r): return bool(SOFT.match(r))
def locked(r):
    if r in NEVER: return True
    if PROTECTED.match(r): return True
    if HMI.match(r): return True
    return False
def movable(r):
    if locked(r): return False
    return soft(r) or r in POWER_MOVE
def hit(a,c,gap=0.0):
    return not (a[2]+gap<=c[0] or c[2]+gap<=a[0] or a[3]+gap<=c[1] or c[3]+gap<=a[1])
def body(fp):
    bb=fp.GetBoundingBox(False,False)
    return nm(bb.GetLeft()),nm(bb.GetTop()),nm(bb.GetRight()),nm(bb.GetBottom())
def cy(fp):
    fp.BuildCourtyardCaches()
    layer=pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd
    poly=fp.GetCourtyard(layer)
    bb=poly.BBox() if poly.OutlineCount() else fp.GetBoundingBox(False)
    return nm(bb.GetLeft()),nm(bb.GetTop()),nm(bb.GetRight()),nm(bb.GetBottom())
def pads(fp):
    xs,ys=[],[]
    for p in fp.Pads():
        if p.GetAttribute()==pcbnew.PAD_ATTRIB_NPTH: continue
        bb=p.GetBoundingBox(); xs+=[nm(bb.GetLeft()),nm(bb.GetRight())]; ys+=[nm(bb.GetTop()),nm(bb.GetBottom())]
    return (min(xs),min(ys),max(xs),max(ys)) if xs else body(fp)
def pad_bbox(p):
    bb=p.GetBoundingBox()
    return nm(bb.GetLeft()),nm(bb.GetTop()),nm(bb.GetRight()),nm(bb.GetBottom()),nm(bb.GetWidth()),nm(bb.GetHeight())
def find_eps(fp):
    ps=[p for p in fp.Pads() if p.GetAttribute()!=pcbnew.PAD_ATTRIB_NPTH]
    named=[p for p in ps if "EP" in p.GetNumber().upper()]
    if named: return named
    fn=fp.GetFPIDAsString()
    if not any(h in fn for h in EP_HINT): return []
    areas=sorted(((pad_bbox(p)[4]*pad_bbox(p)[5],p) for p in ps), key=lambda x:-x[0])
    if not areas or areas[0][0]<1.2: return []
    maxa=areas[0][0]; out=[]
    for a,p in areas:
        if a<max(1.2,maxa*0.55): break
        out.append(p)
    return out
def powerish(fp):
    if not fp.GetReference().startswith(("U","Q","D")): return False
    return any(k in fp.GetValue().upper() for k in POWER_KEYS)
def pose(fp):
    p=fp.GetPosition(); return round(nm(p.x),3), round(nm(p.y),3), bool(fp.IsFlipped()), round(fp.GetOrientationDegrees(),1)
def set_xy(fp,x,y): fp.SetPosition(pcbnew.VECTOR2I_MM(x,y))
def ep_windows(by, owner):
    out=[]
    for ep in find_eps(by[owner]):
        l,t,rgt,bot,w,h=pad_bbox(ep)
        if w*h>=1.0: out.append((l,t,rgt,bot))
    return out
def conn_bodies(by):
    return {r: body(by[r]) for r in ("J1303","J1302","J0601","J0102","J0103","J1301") if r in by}
def win_hits_conn(by, ref, conns):
    if not conns: return None
    f=by[ref]; on_back=not f.IsFlipped()
    for win in ep_windows(by, ref):
        for cr,cbb in conns.items():
            if by[cr].IsFlipped()!=on_back: continue
            if hit(cbb, win, 0.05): return cr
    return None
def in_edge_band(bb, edge):
    L,T,R,Bot=edge; sides=[]
    if bb[0]<L+EDGE: sides.append("L")
    if bb[2]>R-EDGE: sides.append("R")
    if bb[1]<T+EDGE: sides.append("T")
    if bb[3]>Bot-EDGE: sides.append("Bot")
    return sides
def clear_of_edge(bb, edge): return not in_edge_band(bb, edge)
def mh_hit(bb, mhs, r=MH_R):
    for hx,hy,ref in mhs:
        dx=max(bb[0]-hx,0,hx-bb[2]); dy=max(bb[1]-hy,0,hy-bb[3])
        if (dx*dx+dy*dy)**0.5<=r: return ref
    return None
def locked_hard_nearby(by, ref, edge, mhs):
    """Clash vs locked/HMI/non-soft (ignore softs)."""
    fp=by[ref]; fl=fp.IsFlipped(); c1=cy(fp); p1=pads(fp); b1=body(fp)
    if not clear_of_edge(c1, edge) or not clear_of_edge(b1, edge): return ("edge",None)
    if mh_hit(b1,mhs) or mh_hit(c1,mhs): return ("mh", mh_hit(b1,mhs) or mh_hit(c1,mhs))
    # also avoid FID body
    x,y,_,_=pose(fp)
    for r2,f2 in by.items():
        if r2==ref or f2.IsFlipped()!=fl: continue
        if soft(r2): continue
        if frozenset((ref,r2)) in EXEMPT: continue
        rx,ry,_,_=pose(f2)
        if abs(rx-x)>35 or abs(ry-y)>35: continue
        gap_cy = 0.30 if (locked(r2) or r2.startswith("FID") or r2.startswith("J") or r2.startswith("Y") or r2.startswith("U") or r2.startswith("Q")) else 0.25
        if hit(c1, cy(f2), gap_cy): return ("cy", r2)
        if hit(p1, pads(f2), 0.15): return ("pad", r2)
        if r2.startswith("FID") and hit(b1, body(f2), 0.2): return ("fid", r2)
    return None
def try_place(by, ref, tx, ty, conns, edge, mhs, max_r=3.0):
    fp=by[ref]; ox,oy=pose(fp)[0],pose(fp)[1]
    cands=[(tx,ty)]
    for rad in [0.4*i for i in range(1, int(max_r/0.4)+1)]:
        for k in range(20):
            ang=k*(2*math.pi/20); cands.append((tx+rad*math.cos(ang), ty+rad*math.sin(ang)))
    for x,y in cands:
        set_xy(fp,x,y)
        if conns and win_hits_conn(by, ref, conns): continue
        if locked_hard_nearby(by, ref, edge, mhs): continue
        return True
    set_xy(fp,ox,oy); return False
def nudge_soft(by, soft_ref, avoid, edge, mhs, max_r=8.0):
    if not movable(soft_ref) or not soft(soft_ref): return False
    fp=by[soft_ref]; ox,oy=pose(fp)[0],pose(fp)[1]
    for rad in [0.25*i for i in range(1, int(max_r/0.25)+1)]:
        for k in range(24):
            ang=k*(2*math.pi/24)
            set_xy(fp, ox+rad*math.cos(ang), oy+rad*math.sin(ang))
            bb=body(fp); c=cy(fp)
            if not clear_of_edge(bb,edge) or not clear_of_edge(c,edge): continue
            if mh_hit(bb,mhs): continue
            if any(hit(bb,a,0.05) or hit(c,a,0.12) for a in avoid): continue
            return True
    set_xy(fp,ox,oy); return False
def full_thermal(by):
    th=[]
    for r,f in by.items():
        if not (powerish(f) or any(h in f.GetFPIDAsString() for h in EP_HINT)):
            eps=find_eps(f)
            if not eps: continue
        else: eps=find_eps(f)
        for ep in eps:
            l,t,rgt,bot,w,h=pad_bbox(ep)
            if w*h<1.0: continue
            on_back=not f.IsFlipped(); occ=[]
            for r2,f2 in by.items():
                if r2==r or f2.IsFlipped()!=on_back: continue
                if hit(body(f2),(l,t,rgt,bot),0.05): occ.append(r2)
            if occ: th.append({"owner":r,"value":f.GetValue(),"parts":occ,"mov":[p for p in occ if movable(p)]})
    byo=defaultdict(lambda:{"parts":set(),"mov":set(),"value":""})
    for t in th:
        byo[t["owner"]]["parts"].update(t["parts"]); byo[t["owner"]]["mov"].update(t["mov"]); byo[t["owner"]]["value"]=t["value"]
    mov=[(o,sorted(v["parts"]),sorted(v["mov"]),v["value"]) for o,v in sorted(byo.items()) if v["mov"]]
    st=[(o,sorted(v["parts"]),v["value"]) for o,v in sorted(byo.items()) if not v["mov"]]
    return len(byo),mov,st
def same_side_hard(by, boxfn, gap):
    out=[]; seen=set()
    for back in (False,True):
        refs=[r for r,f in by.items() if f.IsFlipped()==back]
        bbs={r:boxfn(by[r]) for r in refs}
        hard=[r for r in refs if not soft(r)]
        for a in hard:
            for c in refs:
                if a==c: continue
                key=frozenset((a,c))
                if key in seen or key in EXEMPT: continue
                if a.startswith("FID") and c.startswith("FID"): continue
                if hit(bbs[a],bbs[c],gap):
                    seen.add(key)
                    out.append({"a":a,"c":c,"a_soft":soft(a),"c_soft":soft(c),"a_mov":movable(a),"c_mov":movable(c)})
    return out
def movable_hard(pairs):
    return [p for p in pairs if not (p["a_soft"] and p["c_soft"]) and (p["a_mov"] or p["c_mov"])]
def edge_violators(by, edge):
    items=[]
    for r,f in by.items():
        if r.startswith(("MH","FID")): continue
        sides=in_edge_band(cy(f), edge)
        if sides: items.append({"ref":r,"sides":sides,"movable":movable(r),"locked":locked(r),"connector":bool(re.match(r"^J\d",r))})
    return items
def classify_accept(st):
    accept=[]; still=[]
    for o,parts,val in st:
        reasons=[]; bad=False
        for p in parts:
            if p.startswith("FID"): reasons.append(f"{p}:fiducial")
            elif p.startswith("MH"): reasons.append(f"{p}:MH")
            elif p=="U0501": reasons.append(f"{p}:BGA")
            elif p.startswith("Y"): reasons.append(f"{p}:oscillator")
            elif p=="R0110": reasons.append(f"{p}:Kelvin")
            elif p=="U0401": reasons.append(f"{p}:AD9528")
            elif p in ("U0101","U0102","U0110"): reasons.append(f"{p}:USB/supervisor")
            elif re.match(r"^J\d",p): reasons.append(f"{p}:connector")
            else: reasons.append(f"{p}:UNCLASSIFIED"); bad=True
        (still if bad else accept).append({"owner":o,"value":val,"parts":parts,"reasons":reasons})
    return accept, still
def regen_asm(tag):
    ASM_DIR.mkdir(parents=True, exist_ok=True)
    b=pcbnew.LoadBoard(str(BOARD))
    lines=["Ref,Val,Package,Side,X_mm,Y_mm,Rot"]
    for f in sorted(b.GetFootprints(), key=lambda x:x.GetReference()):
        r=f.GetReference()
        if r.startswith("TW") or f.GetValue()=="ThermalWindow": continue
        x,y,fl,ang=pose(f)
        lines.append(f"{r},{f.GetValue()},{f.GetFPIDAsString()},{'B' if fl else 'F'},{x},{y},{ang}")
    text="\n".join(lines)+"\n"
    (ASM_DIR/"fp-positions.csv").write_text(text,encoding="utf-8")
    (ASM_DIR/f"fp-positions-{tag}.csv").write_text(text,encoding="utf-8")
    return len(lines)-1

def score_pose(by, ref, conns, edge, mhs):
    """Lower is better."""
    sc=0
    if win_hits_conn(by, ref, conns): sc += 1000
    clash=locked_hard_nearby(by, ref, edge, mhs)
    if clash: sc += 500
    # thermal occupants count
    for win in ep_windows(by, ref):
        on_back=not by[ref].IsFlipped()
        for r2,f2 in by.items():
            if r2==ref or f2.IsFlipped()!=on_back: continue
            if hit(body(f2), win, 0.05):
                sc += 5 if soft(r2) else 40
    # distance into dense USB west (x<125,y>175) penalty for large pkgs
    x,y,_,_=pose(by[ref])
    if x<125 and y>170: sc += 80
    if not clear_of_edge(cy(by[ref]), edge): sc += 200
    return sc

def main():
    global NEVER
    ts=datetime.now().strftime("%Y%m%d-%H%M%S")
    bak=BAK_DIR/f"pascal-sdr-min.before-continue-pass4-{ts}.kicad_pcb"
    shutil.copy2(BOARD, bak); log("backup", bak)
    b=pcbnew.LoadBoard(str(BOARD))
    by={f.GetReference():f for f in b.GetFootprints() if not f.GetReference().startswith("TW") and f.GetValue()!="ThermalWindow"}
    NEVER=set(r for r in by if r.startswith(("MH","FID")))|{
        "U0501","U0701","U0901","J1303","J1302","J0601","J0102","J0103","J1301",
        "Y0402","Y0401","Y0601","R0110","U0101","U0102","U0401","Q0110",
    }
    conns=conn_bodies(by)
    edge_bb=b.GetBoardEdgesBoundingBox()
    edge=(nm(edge_bb.GetLeft()),nm(edge_bb.GetTop()),nm(edge_bb.GetRight()),nm(edge_bb.GetBottom()))
    mhs=[(nm(f.GetPosition().x),nm(f.GetPosition().y),r) for r,f in by.items() if r.startswith("MH")]
    L,T,R,Bot=edge; j=body(by["J1303"]); moves=[]

    n0,mov0,st0=full_thermal(by)
    mhp0=movable_hard(same_side_hard(by,pads,0.10))
    mhc0=movable_hard(same_side_hard(by,cy,0.15))
    e0m=[x for x in edge_violators(by,edge) if x["movable"]]
    log("BEFORE",n0,len(mov0),len(st0),len(mhp0),len(mhc0),len(e0m))

    # Target parking spots (SE corridor between J1303 south & board bottom-east, NE strip)
    # Avoid HMI band roughly x=100-180 y>188 and west USB x<130 y>175
    parks = {
        "U0402": [  # 7x7 AD9545 — SE east of TF, south of M.2
            (170.0,178.5),(168.0,180.0),(172.0,176.0),(174.0,178.0),
            (170.0,135.0),(172.0,140.0),(168.0,128.0),(174.0,145.0),
            (160.0,178.5),(155.0,180.0),(148.0,180.0),
        ],
        "U0203": [  # 7x7 TPS — keep SE but clear HMI R131x
            (170.0,176.0),(172.0,174.0),(174.0,178.0),(168.0,180.0),
            (170.0,142.0),(172.0,148.0),(174.0,135.0),
            (162.0,178.0),(158.0,180.0),
        ],
        "U0606": [  # 5x5 — strip or SE
            (167.5,168.0),(167.5,145.0),(168.0,155.0),(170.0,160.0),
            (170.0,180.0),(172.0,175.0),(165.0,180.0),
            (120.0,155.0),(118.0,148.0),
        ],
        "U0802": [
            (168.0,150.0),(170.0,145.0),(172.0,155.0),(167.0,140.0),
            (115.0,160.0),(112.0,155.0),(118.0,168.0),
        ],
        "U0207": [
            (124.0,188.5),(126.0,190.0),(130.0,188.0),(120.0,190.0),(118.0,186.0),(132.0,186.0),
        ],
        "U0403": [
            (167.5,132.0),(168.0,128.0),(170.0,135.0),(172.0,130.0),(165.0,125.0),
        ],
        "U0312": [
            (172.0,138.0),(174.0,142.0),(170.0,145.0),(175.0,132.0),
        ],
        "U1206": [
            (106.0,140.0),(108.0,145.0),(110.0,135.0),(107.0,150.0),(112.0,142.0),
        ],
    }

    for ref, cands in parks.items():
        if ref not in by or not movable(ref): continue
        old=pose(by[ref]); best=None; best_sc=score_pose(by,ref,conns,edge,mhs)
        log(ref,"cur_score",best_sc,old)
        for tx,ty in cands:
            fp=by[ref]; ox,oy=old[0],old[1]
            if try_place(by,ref,tx,ty,conns,edge,mhs,max_r=4.0):
                sc=score_pose(by,ref,conns,edge,mhs)
                if sc < best_sc:
                    best_sc=sc; best=pose(by[ref])
                    log("  cand",pose(by[ref]),"sc",sc)
                # keep best by re-applying later
            set_xy(fp,ox,oy)
        if best and best_sc < score_pose(by,ref,conns,edge,mhs):
            set_xy(by[ref], best[0], best[1])
            moves.append((ref,old,pose(by[ref]),f"park sc={best_sc}"))
            log("PARK",ref,old,"->",pose(by[ref]),"sc",best_sc)
        elif best:
            # even if equal, if old had connector hit and best clear, take it
            set_xy(by[ref], best[0], best[1])
            if score_pose(by,ref,conns,edge,mhs) <= best_sc:
                moves.append((ref,old,pose(by[ref]),f"park sc={best_sc}"))
                log("PARK",ref,old,"->",pose(by[ref]))
            else:
                set_xy(by[ref], old[0], old[1])

    # Force U0402 out of USB west if still there
    if "U0402" in by:
        x,y,_,_=pose(by["U0402"])
        if x < 130 or win_hits_conn(by,"U0402",conns) or locked_hard_nearby(by,"U0402",edge,mhs):
            old=pose(by["U0402"])
            for tx,ty in parks["U0402"]+[(169.0,179.0),(171.0,177.0),(173.0,179.5),(169.5,133.0)]:
                if try_place(by,"U0402",tx,ty,conns,edge,mhs,max_r=5.0):
                    moves.append(("U0402",old,pose(by["U0402"]),"force SE/NE"))
                    log("FORCE U0402",old,"->",pose(by["U0402"])); break

    # Soft mop many rounds
    for rd in range(30):
        prog=False
        _n,mov,_st=full_thermal(by)
        for owner,parts,mparts,_v in mov:
            wins=ep_windows(by,owner)
            for p in list(mparts):
                if not soft(p) or not movable(p): continue
                old=pose(by[p])
                if nudge_soft(by,p,wins,edge,mhs,max_r=8.0):
                    moves.append((p,old,pose(by[p]),f"off-win {owner}")); prog=True
        for p in movable_hard(same_side_hard(by,pads,0.10))+movable_hard(same_side_hard(by,cy,0.15)):
            a,c=p["a"],p["c"]
            softs=[x for x in (a,c) if soft(x)]
            if softs:
                sref=softs[0]
                if not movable(sref): continue
                other=c if sref==a else a
                old=pose(by[sref])
                if nudge_soft(by,sref,[cy(by[other]),pads(by[other]),body(by[other])],edge,mhs,max_r=8.0):
                    moves.append((sref,old,pose(by[sref]),f"mop {a}/{c}")); prog=True
                continue
            # IC-IC: move lower-priority movable
            order=["U0312","U0802","U0207","U1206","U0606","U0403","U0206","U0209","U0211","U0208","U0210","U0214","U0203","U0402"]
            cands=[x for x in order if x in (a,c) and movable(x)]
            if not cands: continue
            tgt=cands[0]; other=c if tgt==a else a
            old=pose(by[tgt]); ox,oy=old[0],old[1]; ok=False
            for rad in [0.35*i for i in range(1,25)]:
                for k in range(16):
                    ang=k*(2*math.pi/16)
                    set_xy(by[tgt], ox+rad*math.cos(ang), oy+rad*math.sin(ang))
                    if win_hits_conn(by,tgt,conns): continue
                    if locked_hard_nearby(by,tgt,edge,mhs): continue
                    if hit(pads(by[tgt]),pads(by[other]),0.15): continue
                    if hit(cy(by[tgt]),cy(by[other]),0.25): continue
                    ok=True; break
                if ok: break
            if ok:
                moves.append((tgt,old,pose(by[tgt]),f"ic-sep {a}/{c}")); log("ic-sep",tgt,a,c); prog=True
            else:
                set_xy(by[tgt],ox,oy)
        # edge
        for x in edge_violators(by,edge):
            if not x["movable"]: continue
            ref=x["ref"]; old=pose(by[ref]); fp=by[ref]; ox,oy=old[0],old[1]
            bx=(L+R)/2-ox; by_=(T+Bot)/2-oy; bl=math.hypot(bx,by_) or 1; ok=False
            for step in [0.2*i for i in range(1,50)]:
                set_xy(fp, ox+(bx/bl)*step, oy+(by_/bl)*step)
                if clear_of_edge(body(fp),edge) and clear_of_edge(cy(fp),edge) and not mh_hit(body(fp),mhs):
                    ok=True; break
            if ok: moves.append((ref,old,pose(fp),"edge")); prog=True
            else: set_xy(fp,ox,oy)
        if not prog: break
        if rd%5==0:
            log("round",rd,"th",full_thermal(by)[0],"mhp",len(movable_hard(same_side_hard(by,pads,0.10))),
                "mhc",len(movable_hard(same_side_hard(by,cy,0.15))))

    n1,mov1,st1=full_thermal(by)
    mhp1=movable_hard(same_side_hard(by,pads,0.10))
    mhc1=movable_hard(same_side_hard(by,cy,0.15))
    e1=edge_violators(by,edge); e1m=[x for x in e1 if x["movable"]]
    accept,still=classify_accept(st1)
    mh_mov=sum(1 for r,f in by.items() if movable(r) and mh_hit(body(f),mhs))

    log("AFTER",n1,"mov",len(mov1),"st",len(st1),"mhp",len(mhp1),"mhc",len(mhc1),"edge_mov",len(e1m),"mh",mh_mov)
    for o,p,mp,v in mov1: log(" MOV",o,p,"mov",mp)
    for o,p,v in st1: log(" ST",o,p)
    for p in mhp1: log(" hardpad",p["a"],p["c"])
    for p in mhc1: log(" hardcy",p["a"],p["c"])
    for r in ("U0203","U0402","U0403","U0606","U0802","U0207"):
        if r in by: log("POSE",r,pose(by[r]),"J1303",win_hits_conn(by,r,{"J1303":conns["J1303"]}))

    tmp=BOARD.with_suffix(".kicad_pcb.tmp_p3"); b.Save(str(tmp)); tmp.replace(BOARD)
    log("assembly", regen_asm("continue-edge-thermal-pass4-20261031"))

    uniq={}
    for ref,old,new,note in moves: uniq[ref]=(old,new,note)
    report={
        "ts":datetime.now().isoformat(timespec="seconds"),"backup":str(bak),
        "session_start_baseline":{"thermal":12,"edge_mov":28,"note":"t78u start at c247503"},
        "before":{"thermal":n0,"mov":len(mov0),"st":len(st0),"mhp":len(mhp0),"mhc":len(mhc0),"edge_mov":len(e0m)},
        "after":{"thermal":n1,"mov":len(mov1),"st":len(st1),"mhp":len(mhp1),"mhc":len(mhc1),
                 "edge_tot":len(e1),"edge_mov":len(e1m),"mh_mov":mh_mov,
                 "mov_list":[(a,b,c) for a,b,c,_ in mov1],"st_list":st1,"mhp":mhp1,"mhc":mhc1,"edge_mov_items":e1m},
        "accept":accept,"still":still,
        "j1303":{r:{"pose":pose(by[r]),"hits":win_hits_conn(by,r,{"J1303":conns["J1303"]})}
                 for r in ("U0203","U0402","U0403","U0606") if r in by},
        "moves_ic":{k:{"old":str(v[0]),"new":str(v[1]),"note":v[2]} for k,v in uniq.items() if not soft(k)},
    }
    OUT_JSON.write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")

    lines=[
        "# 边带 + 热窗续清 — 2026-10-31","",
        "> **Authority:** Fei t78u — 继续修复；严守板边 ≥1.5 mm GND 屏蔽开窗带",
        "> **时区：** Asia/Shanghai（CST，UTC+8）",
        "> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`",
        f"> **Backup (pass4):** `{bak}`",
        "> **Scripts:** `layout_continue_edge_thermal_20261031.py` + mop2 + pass4",
        f"> **JSON:** `{OUT_JSON}`",
        "> **Status:** EXECUTED — 未开 P0；本地提交不推送；未动 J1303/MH*/BGA/Y0402/Q0110","",
        "## 0. 一句话","",
        f"相对 t78u 起点：边带可动 **28→{len(e1m)}**；J1303 压顶面 PMIC **4→"
        f"{sum(1 for r in ('U0203','U0402','U0403','U0606') if r in by and win_hits_conn(by,r,{'J1303':conns['J1303']}))}**；"
        f"热窗 FAIL 终态 **{n1}**（可动 {len(mov1)} / ACCEPT {len(st1)}）；可动硬 pad/cy **{len(mhp1)}/{len(mhc1)}**。","",
        "## 1. 终态计数","",
        "| 项 | t78u 起点 | pass4 after |","|---|---:|---:|",
        f"| thermal unique FAIL | 12 | {n1} |",
        f"| thermal movable | 1 | {len(mov1)} |",
        f"| thermal structural/ACCEPT | 11 | {len(st1)} |",
        f"| movable hard pad | 4 | {len(mhp1)} |",
        f"| movable hard courtyard | 4 | {len(mhc1)} |",
        f"| edge movable | 28 | {len(e1m)} |",
        f"| mh movable | 0 | {mh_mov} |","",
        "## 2. J1303 投影","",
        "| Ref | Pose | Hits J1303? |","|---|---|---|",
    ]
    for r in ("U0203","U0402","U0403","U0606"):
        if r not in by: continue
        h=win_hits_conn(by,r,{"J1303":conns["J1303"]})
        lines.append(f"| {r} | {pose(by[r])} | {h or 'CLEAR'} |")
    lines+=["","## 3. STRUCTURAL_ACCEPT",""]
    if accept:
        lines+=["| Owner | Pressers | Rationale |","|---|---|---|"]
        for e in accept:
            lines.append(f"| {e['owner']} ({e['value']}) | {', '.join(e['parts'])} | {'; '.join(e['reasons'])} |")
    else:
        lines.append("*(none)*")
    lines+=["","## 4. 残留可动（需继续或书面密度接受）",""]
    if still or mov1 or mhp1 or mhc1 or e1m:
        for e in still: lines.append(f"- THERMAL `{e['owner']}`: {e['parts']} — {e['reasons']}")
        for o,p,mp,_ in mov1: lines.append(f"- MOV thermal `{o}`: {p} mov={mp}")
        for p in mhp1: lines.append(f"- MOV hard pad `{p['a']}`↔`{p['c']}`")
        for p in mhc1: lines.append(f"- MOV hard cy `{p['a']}`↔`{p['c']}`")
        for x in e1m: lines.append(f"- EDGE `{x['ref']}` {x['sides']}")
    else:
        lines.append("**无** — 可动硬干涉=0，可动热窗=0，可动边带=0。")
    lines+=["","## 5. 关键 IC 动作","",]
    for ref,(old,new,note) in sorted(uniq.items()):
        if not soft(ref):
            lines.append(f"- `{ref}`: {old} → {new} — {note}")
    lines+=[
        "","## 6. 边带 / 约束","",
        "- ≥1.5 mm 板周 GND 开窗带：可动件不入带；连接器口部书面 ACCEPT。",
        "- 未推送；未开 P0；未动 J1303/MH*/U0501/Y0402/Q0110；未撤销热 EP。",
        "- assembly 已同步 `fp-positions-continue-edge-thermal-pass4-20261031.csv`。",
        "- **请 Reload Pcbnew**","",
    ]
    DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
    log("doc",DOC,"ic_moves",sum(1 for k in uniq if not soft(k)))

if __name__=="__main__":
    main()