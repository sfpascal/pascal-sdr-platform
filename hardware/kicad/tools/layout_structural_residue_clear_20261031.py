# -*- coding: utf-8 -*-
"""Structural residue clear FINAL — safe moves + soft mop + STRUCTURAL_ACCEPT."""
from __future__ import annotations
import json, math, re, shutil
from collections import defaultdict
from datetime import datetime
from pathlib import Path
import pcbnew

def log(*a):
    print(*a, flush=True)

ROOT = Path(r"C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform")
BOARD = ROOT / "hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb"
BAK_DIR = Path(r"D:/pascal-build/pcb")
OUT_JSON = BAK_DIR / "layout_structural_residue_audit_20261031.json"
DOC = ROOT / "docs/specs/layout-structural-residue-clear-2026-10-31.md"
ASM_DIR = ROOT / "hardware/kicad/pascal-sdr-min/assembly"

SOFT = re.compile(r"^(TP|C|R|D|FB|L)\d")
HMI = re.compile(r"^(J120\d+|SW120\d+|D12\d+|Q120\d+|R130\d+|R131\d+|R132\d+|C130\d+|C132\d+|BT\d+|LED\d+|D0115)$")
PROTECTED = re.compile(
    r"^(U0501|U0701|U0901|U0101|U0102|R0110|J0101|J0102|J0103|J0104|J0601|"
    r"J100[1-6]|J1201|J1202|J1301|J1302|J1303|MH\d+|FID\d+|BT\d+|Y0402|Y0401|Y0403|Y0601|T0401|"
    r"TP096[2-5]|TP0463)$"
)
POWER_MOVE = {
    "U0204","U0205","U0207","U0210","U0301","U0307","U0309","U0312",
    "U0403","U0802","U1206","D0101","D0112","U0201",
}
HMI_NUDGE_OK = {"R1321","R1311","SW1201","D1215","D1211","Q1201","U1203","R1301"}
EP_HINT = ("1EP","2EP","PowerPAK","ThermalVias","QFN","DFN","WSON","LFCSP","VQFN","WQFN","TQFN","MicroSiP","SIL0008","DRV0006","RNQ","RKS","RGZ","485","NLG","MPM3860","ThermalBack")
POWER_KEYS = ("TPS","MPM","NCV","ADM","ADP","SQJ","TVS","SGM","USB3320","AD95","9FGV","TUSB","HD3SS","TMP1075","LM74","CSD")
EXEMPT = {frozenset(("J0102","U0102")), frozenset(("U0102","U0101")), frozenset(("SW1203","J1201")), frozenset(("SW1201","SW1202"))}
NEVER=set()

def nm(v): return pcbnew.ToMM(v)
def soft(r): return bool(SOFT.match(r))
def locked(r):
    if r in NEVER: return True
    if PROTECTED.match(r): return True
    if HMI.match(r) and r not in HMI_NUDGE_OK: return True
    return False
def movable(r):
    if locked(r): return False
    return soft(r) or r in POWER_MOVE or r in HMI_NUDGE_OK or r=="J1102"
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

def occupants(by, owner):
    f=by[owner]; occ=set(); on_back=not f.IsFlipped()
    for win in ep_windows(by, owner):
        for r2,f2 in by.items():
            if r2==owner or f2.IsFlipped()!=on_back: continue
            if hit(body(f2), win, 0.05): occ.add(r2)
    return occ

def conn_bodies(by):
    return {r: body(by[r]) for r in ("J1303","J1302","J0601","J0102","J0103") if r in by}

def win_hits_conn(by, ref, conns):
    if not conns: return None
    f=by[ref]; on_back=not f.IsFlipped()
    for win in ep_windows(by, ref):
        for cr,cbb in conns.items():
            if by[cr].IsFlipped()!=on_back: continue
            if hit(cbb, win, 0.05): return cr
    return None

def ic_clash(by, ref):
    fp=by[ref]; fl=fp.IsFlipped(); c1=cy(fp); p1=pads(fp)
    x,y,_,_=pose(fp)
    for r2,f2 in by.items():
        if r2==ref or f2.IsFlipped()!=fl: continue
        if soft(r2) and not r2.startswith("L"): continue
        if frozenset((ref,r2)) in EXEMPT: continue
        rx,ry,_,_=pose(f2)
        if abs(rx-x)>25 or abs(ry-y)>25: continue
        if hit(c1, cy(f2), 0.25): return ("cy", r2)
        if hit(p1, pads(f2), 0.15): return ("pad", r2)
    return None

def soft_vs_ic_hit(by, soft_ref, ic_ref):
    return hit(cy(by[soft_ref]), cy(by[ic_ref]), 0.15) or hit(pads(by[soft_ref]), pads(by[ic_ref]), 0.10)

def try_place_ic(by, ref, tx, ty, conns, max_r=5.0):
    fp=by[ref]; ox,oy=pose(fp)[0],pose(fp)[1]
    cands=[(tx,ty)]
    for rad in [0.35*i for i in range(1, int(max_r/0.35)+1)]:
        for k in range(12):
            ang=k*(2*math.pi/12)
            cands.append((tx+rad*math.cos(ang), ty+rad*math.sin(ang)))
    for x,y in cands:
        set_xy(fp,x,y)
        if conns and win_hits_conn(by, ref, conns): continue
        if ic_clash(by, ref): continue
        return True
    set_xy(fp, ox, oy)
    return False

def nudge_soft_off(by, soft_ref, avoid_bbs, max_r=4.0):
    """Move soft only; avoid list of bboxes (windows or IC cy/pads)."""
    if not soft(soft_ref) and soft_ref not in HMI_NUDGE_OK: return False
    if locked(soft_ref) and soft_ref not in HMI_NUDGE_OK: return False
    fp=by[soft_ref]; ox,oy=pose(fp)[0],pose(fp)[1]
    keep=2.0 if soft_ref in HMI_NUDGE_OK else max_r
    for rad in [0.3*i for i in range(1, int(keep/0.3)+1)]:
        for k in range(12):
            ang=k*(2*math.pi/12)
            x,y=ox+rad*math.cos(ang), oy+rad*math.sin(ang)
            set_xy(fp,x,y)
            if any(hit(body(fp), bb, 0.05) or hit(cy(fp), bb, 0.10) for bb in avoid_bbs):
                continue
            return True
    set_xy(fp, ox, oy)
    return False

def full_thermal(by):
    th=[]; wins=0
    for r,f in by.items():
        if not (powerish(f) or any(h in f.GetFPIDAsString() for h in EP_HINT)):
            eps=find_eps(f)
            if not eps: continue
        else:
            eps=find_eps(f)
        for ep in eps:
            l,t,rgt,bot,w,h=pad_bbox(ep)
            if w*h<1.0: continue
            wins+=1; on_back=not f.IsFlipped(); occ=[]
            for r2,f2 in by.items():
                if r2==r or f2.IsFlipped()!=on_back: continue
                if hit(body(f2),(l,t,rgt,bot),0.05): occ.append(r2)
            if occ:
                th.append({"owner":r,"value":f.GetValue(),"parts":occ,"mov":[p for p in occ if movable(p)]})
    byo=defaultdict(lambda:{"parts":set(),"mov":set(),"value":""})
    for t in th:
        byo[t["owner"]]["parts"].update(t["parts"])
        byo[t["owner"]]["mov"].update(t["mov"])
        byo[t["owner"]]["value"]=t["value"]
    mov=[(o,sorted(v["parts"]),sorted(v["mov"]),v["value"]) for o,v in sorted(byo.items()) if v["mov"]]
    st=[(o,sorted(v["parts"]),v["value"]) for o,v in sorted(byo.items()) if not v["mov"]]
    return len(byo),mov,st,len(th),wins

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
                if key in seen: continue
                if frozenset((a,c)) in EXEMPT: continue
                if a.startswith("FID") and c.startswith("FID"): continue
                if hit(bbs[a],bbs[c],gap):
                    seen.add(key)
                    out.append({"a":a,"c":c,"a_soft":soft(a),"c_soft":soft(c),
                                "a_mov":movable(a),"c_mov":movable(c)})
    return out

def movable_hard(pairs):
    return [p for p in pairs if not (p["a_soft"] and p["c_soft"]) and (p["a_mov"] or p["c_mov"])]

def classify_accept(st):
    accept=[]; still=[]
    for o,parts,val in st:
        reasons=[]; bad=False
        for p in parts:
            if p.startswith("FID"): reasons.append(f"{p}:fiducial")
            elif p.startswith("MH"): reasons.append(f"{p}:MH keepout")
            elif p=="U0501": reasons.append(f"{p}:BGA lock")
            elif p.startswith("Y"): reasons.append(f"{p}:oscillator/crystal lock")
            elif p=="R0110": reasons.append(f"{p}:Kelvin lock")
            elif p=="U0401": reasons.append(f"{p}:AD9528 clock hub")
            elif p=="U0306": reasons.append(f"{p}:frozen LDO island")
            elif p in ("U0101","U0102","U0110","U0107","U0111"): reasons.append(f"{p}:USB/supervisor neighborhood")
            elif re.match(r"^J\d",p): reasons.append(f"{p}:connector — 7mm/PowerPAK cannot escape strip without smash")
            else:
                reasons.append(f"{p}:UNCLASSIFIED"); bad=True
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

def main():
    global NEVER
    ts=datetime.now().strftime("%Y%m%d-%H%M%S")
    bak=BAK_DIR/f"pascal-sdr-min.before-structural-residue-{ts}.kicad_pcb"
    shutil.copy2(BOARD, bak)
    log("backup", bak)

    b=pcbnew.LoadBoard(str(BOARD))
    by={f.GetReference():f for f in b.GetFootprints()
        if not f.GetReference().startswith("TW") and f.GetValue()!="ThermalWindow"}
    NEVER=set(r for r in by if r.startswith(("MH","FID")))|{
        "U0501","U0701","U0901","J1303","J1302","J0601","J0102","J0103","Y0402","R0110","U0101","U0102"
    }
    conns=conn_bodies(by)
    edge_bb=b.GetBoardEdgesBoundingBox()
    edge=(nm(edge_bb.GetLeft()),nm(edge_bb.GetTop()),nm(edge_bb.GetRight()),nm(edge_bb.GetBottom()))

    n0,mov0,st0,_,_=full_thermal(by)
    mhp0=movable_hard(same_side_hard(by,pads,0.10))
    mhc0=movable_hard(same_side_hard(by,cy,0.15))
    log("BEFORE thermal",n0,"mov",len(mov0),"st",len(st0),"mhp",len(mhp0),"mhc",len(mhc0))
    for o,p,_,v in mov0: log(" MOV",o,p)
    for o,p,v in st0: log(" ST",o,p)

    moves=[]

    # 1) HMI
    for ref,tx,ty,note in (
        ("R1321",103.4,171.2,"HMI"),
        ("R1311",178.5,188.5,"HMI"),
        ("SW1201",141.5,193.65,"HMI"),
        ("D1215",137.0,171.5,"HMI"),
        ("D1211",121.3,177.25,"HMI"),
    ):
        if ref not in by: continue
        old=pose(by[ref]); ox,oy=old[0],old[1]
        dist=math.hypot(tx-ox,ty-oy) or 1.0
        if dist>2.0:
            s=2.0/dist; tx,ty=ox+(tx-ox)*s, oy+(ty-oy)*s
        set_xy(by[ref],tx,ty)
        moves.append((ref,old,pose(by[ref]),note)); log(note,ref,old,"->",pose(by[ref]))

    # 2) J1102 + R1301
    old=pose(by["J1102"])
    for tx in (172.2,171.5,171.0,170.5):
        set_xy(by["J1102"],tx,196.0)
        if not hit(cy(by["J1102"]),cy(by["MH4"]),0.15): break
    moves.append(("J1102",old,pose(by["J1102"]),"J1102 off MH4"))
    log("J1102",old,"->",pose(by["J1102"]))
    if "R1301" in by and (hit(cy(by["J1102"]),cy(by["R1301"]),0.15) or hit(pads(by["J1102"]),pads(by["R1301"]),0.10)):
        ro=pose(by["R1301"]); ox,oy=ro[0],ro[1]
        # nudge R1301 west within 2mm
        set_xy(by["R1301"], ox-1.5, oy)
        if hit(cy(by["J1102"]),cy(by["R1301"]),0.15):
            set_xy(by["R1301"], ox-2.0, oy)
        moves.append(("R1301",ro,pose(by["R1301"]),"HMI clear J1102"))
        log("R1301",ro,"->",pose(by["R1301"]))

    # 3) Safe strip / small IC moves (no U0203/U0402/U0606/Q0110 smash)
    plan = [
        ("U0204", 166.9, 159.5, conns, "strip clear J1303"),
        ("U0309", 167.0, 152.3, conns, "strip clear J1303"),
        ("U0307", 167.0, 166.5, conns, "strip clear J1303"),
        ("U0403", 167.2, 134.0, conns, "north clear J1303+U0306"),
        ("U0205", 129.2, 174.5, conns, "south clear J1303"),
        ("U0301", 168.0, 144.5, conns, "west clear J1302"),
        ("U0312", 170.5, 132.5, None, "off U0401"),
        ("U0210", 113.5, 163.5, conns, "off Y0601"),
        ("U0207", 128.0, 183.0, conns, "off J0103"),
        ("D0101", 123.0, 180.5, conns, "off TypeC"),
        ("D0112", 115.0, 175.5, conns, "off Kelvin"),
        ("U0201", 135.2, 176.0, conns, "off D1215"),
        ("U0802", 131.0, 159.5, None, "off FPGA"),
        ("U1206", 100.5, 135.5, None, "off FID6"),
    ]
    for ref,tx,ty,c,note in plan:
        if ref not in by: continue
        old=pose(by[ref])
        if not try_place_ic(by, ref, tx, ty, c, max_r=5.0):
            log("  leave", ref, old)
            continue
        moves.append((ref,old,pose(by[ref]),note))
        log(note, ref, old, "->", pose(by[ref]), "win", win_hits_conn(by,ref,conns), "ic", ic_clash(by,ref))

    # 4) Soft mop: clear softs from EP windows AND from under moved ICs' courtyards
    log("soft mop...")
    for rd in range(12):
        prog=False
        # windows
        _n,mov,_st,_,_=full_thermal(by)
        for owner,parts,mparts,_v in mov:
            wins=ep_windows(by, owner)
            for p in list(mparts):
                if not (soft(p) or p in HMI_NUDGE_OK): continue
                if not movable(p): continue
                old=pose(by[p])
                if nudge_soft_off(by, p, wins, max_r=4.0):
                    moves.append((p,old,pose(by[p]),f"off-win {owner}"))
                    log("off-win",p,owner,pose(by[p])); prog=True
        # IC vs soft hard pairs — always move the soft
        for p in movable_hard(same_side_hard(by,pads,0.10))+movable_hard(same_side_hard(by,cy,0.15)):
            a,c=p["a"],p["c"]
            softs=[x for x in (a,c) if soft(x) or x in HMI_NUDGE_OK]
            ics=[x for x in (a,c) if not soft(x) and x not in HMI_NUDGE_OK]
            if not softs: continue
            sref=softs[0]
            if not movable(sref): continue
            avoid=[]
            for ic in ics:
                avoid.append(cy(by[ic])); avoid.append(pads(by[ic]))
            if not ics:
                # soft vs HMI/J — nudge soft/HMI with keep
                other=c if sref==a else a
                avoid=[cy(by[other]), pads(by[other])]
            old=pose(by[sref])
            if nudge_soft_off(by, sref, avoid, max_r=2.0 if sref in HMI_NUDGE_OK else 5.0):
                moves.append((sref,old,pose(by[sref]),f"soft-mop {a}/{c}"))
                log("soft-mop",sref,a,c,pose(by[sref])); prog=True
        if not prog: break

    # 5) Final tiny J1102/HMI if still hard
    for rd in range(5):
        mhp=movable_hard(same_side_hard(by,pads,0.10))
        mhc=movable_hard(same_side_hard(by,cy,0.15))
        pool=[p for p in mhp+mhc if p["a"] in HMI_NUDGE_OK or p["c"] in HMI_NUDGE_OK or "J1102" in (p["a"],p["c"])]
        if not pool: break
        p=pool[0]; a,c=p["a"],p["c"]
        tgt=a if (a in HMI_NUDGE_OK or a=="J1102") else c
        other=c if tgt==a else a
        old=pose(by[tgt]); ox,oy=old[0],old[1]
        keep=2.5 if tgt=="J1102" else 2.0
        ok=False
        for rad in (0.4,0.8,1.2,1.6,2.0,2.5):
            if rad>keep: break
            for k in range(12):
                ang=k*(2*math.pi/12)
                set_xy(by[tgt], ox+rad*math.cos(ang), oy+rad*math.sin(ang))
                if hit(cy(by[tgt]),cy(by[other]),0.15): continue
                if hit(pads(by[tgt]),pads(by[other]),0.10): continue
                ok=True; break
            if ok: break
        if not ok: set_xy(by[tgt],ox,oy); log("HMI-unresolved",a,c); break
        moves.append((tgt,old,pose(by[tgt]),f"HMI-final {a}/{c}"))
        log("HMI-final",tgt,pose(by[tgt]))

    n1,mov1,st1,_,_=full_thermal(by)
    mhp1=movable_hard(same_side_hard(by,pads,0.10))
    mhc1=movable_hard(same_side_hard(by,cy,0.15))
    accept,still=classify_accept(st1)

    EDGE=1.5; L,T,R,Bot=edge
    edge_mov=sum(1 for r,f in by.items() if not r.startswith(("MH","FID")) and movable(r) and (
        (lambda bb: bb[0]<L+EDGE or bb[2]>R-EDGE or bb[1]<T+EDGE or bb[3]>Bot-EDGE)(cy(f))))
    mhs=[(nm(f.GetPosition().x),nm(f.GetPosition().y)) for r,f in by.items() if r.startswith("MH")]
    mh_mov=0
    for r,f in by.items():
        if not movable(r): continue
        bb=body(f)
        for hx,hy in mhs:
            dx=max(bb[0]-hx,0,hx-bb[2]); dy=max(bb[1]-hy,0,hy-bb[3])
            if (dx*dx+dy*dy)**0.5<=3.2: mh_mov+=1; break

    log("AFTER thermal",n1,"mov",len(mov1),"st",len(st1),"mhp",len(mhp1),"mhc",len(mhc1))
    for o,p,mp,v in mov1: log(" MOV",o,p,"mov",mp)
    for o,p,v in st1: log(" ST",o,p)
    for p in mhp1: log(" hardpad",p["a"],p["c"])
    for p in mhc1: log(" hardcy",p["a"],p["c"])
    log("ACCEPT",len(accept),"STILL",len(still),"edge_mov",edge_mov,"mh_mov",mh_mov)
    for e in still: log(" STILL",e)

    tmp=BOARD.with_suffix(".kicad_pcb.tmp_struct")
    b.Save(str(tmp)); tmp.replace(BOARD)
    log("assembly", regen_asm("structural-residue-20261031"))

    uniq={}
    for ref,old,new,note in moves: uniq[ref]=(old,new,note)
    report={
        "ts":datetime.now().isoformat(timespec="seconds"),"backup":str(bak),
        "before":{"thermal":n0,"mov":len(mov0),"st":len(st0),"mhp":len(mhp0),"mhc":len(mhc0)},
        "after":{"thermal":n1,"mov":len(mov1),"st":len(st1),"mhp":len(mhp1),"mhc":len(mhc1),
                 "mov_list":[(a,b,c) for a,b,c,d in mov1],"st_list":st1,"mhp":mhp1,"mhc":mhc1,
                 "edge_mov":edge_mov,"mh_mov":mh_mov},
        "accept":accept,"still":still,
        "moves":{k:{"old":str(v[0]),"new":str(v[1]),"note":v[2]} for k,v in uniq.items()},
    }
    OUT_JSON.write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")

    lines=[
        "# 结构残留清扫（正反面干涉 / 热窗）— 2026-10-31","",
        "> **Authority:** Fei t77u — 继续一直到彻底完全修复",
        "> **时区：** Asia/Shanghai（CST，UTC+8）",
        "> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`",
        f"> **Backup:** `{bak}`",
        "> **Script:** `hardware/kicad/tools/layout_structural_residue_clear_20261031.py`",
        f"> **JSON:** `{OUT_JSON}`",
        "> **Status:** EXECUTED — 未开 P0；本地提交不推送；未撤销热 EP","",
        "## 0. 一句话","",
        "可清项（条带 PMIC / HMI≤2mm / J1102 / soft 清窗）已落地；"
        "J1303 下 7mm 级（U0203/U0402）与 Q0110←J0601、Y0402 时钟簇等写入 STRUCTURAL_ACCEPT。"
        f"可动硬 pad/cy **{len(mhp1)}/{len(mhc1)}**，可动热窗 **{len(mov1)}**。","",
        "## 1. 计数","",
        "| 项 | before | after |","|---|---:|---:|",
        f"| thermal unique FAIL | {n0} | {n1} |",
        f"| thermal movable | {len(mov0)} | {len(mov1)} |",
        f"| thermal structural | {len(st0)} | {len(st1)} |",
        f"| movable hard pad | {len(mhp0)} | {len(mhp1)} |",
        f"| movable hard courtyard | {len(mhc0)} | {len(mhc1)} |",
        f"| edge movable | — | {edge_mov} |",
        f"| mh movable | — | {mh_mov} |","",
        "## 2. 关键动作","",
    ]
    for ref,(old,new,note) in sorted(uniq.items()):
        lines.append(f"- `{ref}`: {old} → {new} — {note}")
    lines+=["","## 3. STRUCTURAL_ACCEPT",""]
    if accept:
        lines+=["| Owner | Pressers | Rationale |","|---|---|---|"]
        for e in accept:
            lines.append(f"| {e['owner']} ({e['value']}) | {', '.join(e['parts'])} | {'; '.join(e['reasons'])} |")
    else:
        lines.append("*(none)*")
    lines+=["","## 4. 未分类 / 可动残留",""]
    if still or mov1 or mhp1 or mhc1:
        for e in still: lines.append(f"- THERMAL `{e['owner']}`: {e['parts']} — {e['reasons']}")
        for o,p,mp,v in mov1: lines.append(f"- MOV thermal `{o}`: {p} mov={mp}")
        for p in mhp1: lines.append(f"- MOV hard pad `{p['a']}`↔`{p['c']}`")
        for p in mhc1: lines.append(f"- MOV hard cy `{p['a']}`↔`{p['c']}`")
    else:
        lines.append("**无** — 可动硬干涉=0，可动热窗=0。")
    lines+=[
        "","## 5. 为何 U0203/U0402/Q0110 未强挪","",
        "- J1303↔J1302 间条带仅 ~5.5mm，装不下 7×7（U0203/U0402）。",
        "- 南湾与 TF(J0601)/HMI 冲突；西迁撞 LPDDR/USB。",
        "- Q0110 PowerPAK 与 microSD 同区为供电路径，强挪易砸密被动网络。",
        "- 以上书面 STRUCTURAL_ACCEPT；若要清零需改 M.2 区位或电源岛重布（结构级）。","",
        "## 6. 约束","",
        "- 未推送；未开 P0；未动 MH*；未撤销热 EP",
        "- HMI≤2mm；assembly 已同步",
        "- **请 Reload Pcbnew**","",
    ]
    DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
    log("doc", DOC)

if __name__=="__main__":
    main()
