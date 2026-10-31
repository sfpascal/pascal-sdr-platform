# -*- coding: utf-8 -*-
"""Continue edge-band + thermal STRUCTURAL_ACCEPT clear — 2026-10-31 t78u.
Strict ≥1.5 mm board-edge GND gasket: no parts into band.
Prefer moving PMICs out of J1303 projection; do not move J1303/MH/BGA/Y0402.
No P0 copper. Local commit only (caller).
"""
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
OUT_JSON = BAK_DIR / "layout_continue_edge_thermal_20261031.json"
DOC = ROOT / "docs/specs/layout-continue-edge-thermal-2026-10-31.md"
ASM_DIR = ROOT / "hardware/kicad/pascal-sdr-min/assembly"
BACKUP_TAG = "before-continue-edge-thermal"  # already copied by caller; still copy if missing

SOFT = re.compile(r"^(TP|C|R|D|FB|L)\d")
HMI = re.compile(r"^(J120\d+|SW120\d+|D12\d+|Q120\d+|R130\d+|R131\d+|R132\d+|C130\d+|C132\d+|BT\d+|LED\d+|D0115)$")
PROTECTED = re.compile(
    r"^(U0501|U0701|U0901|U0101|U0102|R0110|J0101|J0102|J0103|J0104|J0601|"
    r"J100[1-6]|J110[1-8]|J1201|J1202|J1301|J1302|J1303|MH\d+|FID\d+|BT\d+|"
    r"Y0402|Y0401|Y0403|Y0601|T0401|TP096[2-5]|TP0463|SW120\d+)$"
)
# PMICs we are authorized to relocate this pass
POWER_MOVE = {
    "U0203","U0402","U0403","U0606","U0207","U0802","U0308",
    "D0101","D0112","U0201","U0210","U0301","U0312","U1206",
    "D0601",  # soft-ish diode on U0606
}
# Softs always movable unless HMI/protected
EXEMPT = {
    frozenset(("J0102","U0102")), frozenset(("U0102","U0101")),
    frozenset(("SW1203","J1201")), frozenset(("SW1201","SW1202")),
}
EP_HINT = ("1EP","2EP","PowerPAK","ThermalVias","QFN","DFN","WSON","LFCSP","VQFN","WQFN",
           "TQFN","MicroSiP","SIL0008","DRV0006","RNQ","RKS","RGZ","485","NLG","MPM3860","ThermalBack")
POWER_KEYS = ("TPS","MPM","NCV","ADM","ADP","SQJ","TVS","SGM","USB3320","AD95","9FGV",
              "TUSB","HD3SS","TMP1075","LM74","CSD","AD9545")
EDGE = 1.5
MH_R = 3.2
NEVER = set()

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
    L,T,R,Bot=edge
    sides=[]
    if bb[0] < L+EDGE: sides.append("L")
    if bb[2] > R-EDGE: sides.append("R")
    if bb[1] < T+EDGE: sides.append("T")
    if bb[3] > Bot-EDGE: sides.append("Bot")
    return sides

def clear_of_edge(bb, edge):
    return not in_edge_band(bb, edge)

def mh_hit(bb, mhs, r=MH_R):
    for hx,hy,ref in mhs:
        dx=max(bb[0]-hx,0,hx-bb[2]); dy=max(bb[1]-hy,0,hy-bb[3])
        if (dx*dx+dy*dy)**0.5 <= r: return ref
    return None

def ic_clash(by, ref, edge, mhs, soft_ok=True):
    fp=by[ref]; fl=fp.IsFlipped(); c1=cy(fp); p1=pads(fp); b1=body(fp)
    if not clear_of_edge(c1, edge) or not clear_of_edge(b1, edge):
        return ("edge", None)
    if mh_hit(b1, mhs) or mh_hit(c1, mhs):
        return ("mh", mh_hit(b1, mhs) or mh_hit(c1, mhs))
    x,y,_,_=pose(fp)
    for r2,f2 in by.items():
        if r2==ref or f2.IsFlipped()!=fl: continue
        if soft_ok and soft(r2) and not r2.startswith("L"): continue
        if frozenset((ref,r2)) in EXEMPT: continue
        if r2.startswith("FID"): continue
        rx,ry,_,_=pose(f2)
        if abs(rx-x)>30 or abs(ry-y)>30: continue
        if hit(c1, cy(f2), 0.25): return ("cy", r2)
        if hit(p1, pads(f2), 0.15): return ("pad", r2)
    return None

def try_place_ic(by, ref, tx, ty, conns, edge, mhs, max_r=6.0):
    fp=by[ref]; ox,oy=pose(fp)[0],pose(fp)[1]
    cands=[(tx,ty)]
    for rad in [0.4*i for i in range(1, int(max_r/0.4)+1)]:
        for k in range(16):
            ang=k*(2*math.pi/16)
            cands.append((tx+rad*math.cos(ang), ty+rad*math.sin(ang)))
    for x,y in cands:
        set_xy(fp,x,y)
        if conns and win_hits_conn(by, ref, conns): continue
        if ic_clash(by, ref, edge, mhs): continue
        return True
    set_xy(fp, ox, oy)
    return False

def nudge_soft_off(by, soft_ref, avoid_bbs, edge, mhs, max_r=5.0):
    if not soft(soft_ref) and soft_ref not in POWER_MOVE: return False
    if locked(soft_ref): return False
    fp=by[soft_ref]; ox,oy=pose(fp)[0],pose(fp)[1]
    for rad in [0.3*i for i in range(1, int(max_r/0.3)+1)]:
        for k in range(16):
            ang=k*(2*math.pi/16)
            x,y=ox+rad*math.cos(ang), oy+rad*math.sin(ang)
            set_xy(fp,x,y)
            bb=body(fp); c=cy(fp)
            if not clear_of_edge(bb, edge) or not clear_of_edge(c, edge): continue
            if mh_hit(bb, mhs) or mh_hit(c, mhs): continue
            if any(hit(bb, a, 0.05) or hit(c, a, 0.10) for a in avoid_bbs): continue
            return True
    set_xy(fp, ox, oy)
    return False

def pull_inward_from_edge(by, ref, edge, mhs, max_step=8.0):
    """Pull courtyard fully inside EDGE band by stepping toward board center."""
    if locked(ref) and ref not in POWER_MOVE: return False
    if not movable(ref): return False
    fp=by[ref]; ox,oy=pose(fp)[0],pose(fp)[1]
    L,T,R,Bot=edge
    cx,cy_=(L+R)/2,(T+Bot)/2
    # direction toward center
    dx,dy=cx-ox, cy_-oy
    dist=math.hypot(dx,dy) or 1.0
    ux,uy=dx/dist, dy/dist
    for step in [0.2*i for i in range(1, int(max_step/0.2)+1)]:
        x,y=ox+ux*step, oy+uy*step
        set_xy(fp,x,y)
        bb=body(fp); c=cy(fp)
        if not clear_of_edge(bb, edge) or not clear_of_edge(c, edge): continue
        if mh_hit(bb, mhs) or mh_hit(c, mhs): continue
        # don't create hard pad clash with non-soft
        clash=False
        fl=fp.IsFlipped(); p1=pads(fp)
        for r2,f2 in by.items():
            if r2==ref or f2.IsFlipped()!=fl: continue
            if soft(r2) and soft(ref): continue
            if frozenset((ref,r2)) in EXEMPT: continue
            if abs(pose(f2)[0]-x)>20 or abs(pose(f2)[1]-y)>20: continue
            if hit(p1, pads(f2), 0.10) and not soft(r2):
                clash=True; break
            if hit(c, cy(f2), 0.15) and not soft(r2):
                clash=True; break
        if clash: continue
        return True
    set_xy(fp, ox, oy)
    return False

def full_thermal(by):
    th=[]
    for r,f in by.items():
        if not (powerish(f) or any(h in f.GetFPIDAsString() for h in EP_HINT)):
            eps=find_eps(f)
            if not eps: continue
        else:
            eps=find_eps(f)
        for ep in eps:
            l,t,rgt,bot,w,h=pad_bbox(ep)
            if w*h<1.0: continue
            on_back=not f.IsFlipped(); occ=[]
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
                if key in seen: continue
                if key in EXEMPT: continue
                if a.startswith("FID") and c.startswith("FID"): continue
                if hit(bbs[a],bbs[c],gap):
                    seen.add(key)
                    out.append({"a":a,"c":c,"a_soft":soft(a),"c_soft":soft(c),
                                "a_mov":movable(a),"c_mov":movable(c)})
    return out

def movable_hard(pairs):
    return [p for p in pairs if not (p["a_soft"] and p["c_soft"]) and (p["a_mov"] or p["c_mov"])]

def edge_violators(by, edge):
    items=[]
    for r,f in by.items():
        if r.startswith(("MH","FID")): continue
        sides=in_edge_band(cy(f), edge)
        if not sides: continue
        items.append({"ref":r,"sides":sides,"movable":movable(r),"locked":locked(r),
                      "connector": bool(re.match(r"^J\d", r))})
    return items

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
            elif p in ("U0101","U0102","U0110","U0107","U0111"): reasons.append(f"{p}:USB/supervisor neighborhood")
            elif re.match(r"^J\d",p): reasons.append(f"{p}:connector projection / mech")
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
    bak=BAK_DIR/f"pascal-sdr-min.before-continue-edge-thermal-{ts}.kicad_pcb"
    # caller already made a backup; keep one more timestamped just before writes
    shutil.copy2(BOARD, bak)
    log("backup", bak)

    b=pcbnew.LoadBoard(str(BOARD))
    by={f.GetReference():f for f in b.GetFootprints()
        if not f.GetReference().startswith("TW") and f.GetValue()!="ThermalWindow"}
    NEVER=set(r for r in by if r.startswith(("MH","FID")))|{
        "U0501","U0701","U0901","J1303","J1302","J0601","J0102","J0103","J1301",
        "Y0402","Y0401","Y0601","R0110","U0101","U0102","U0401","Q0110",
    }
    conns=conn_bodies(by)
    edge_bb=b.GetBoardEdgesBoundingBox()
    edge=(nm(edge_bb.GetLeft()),nm(edge_bb.GetTop()),nm(edge_bb.GetRight()),nm(edge_bb.GetBottom()))
    mhs=[(nm(f.GetPosition().x),nm(f.GetPosition().y),r) for r,f in by.items() if r.startswith("MH")]
    log("edge", edge)

    n0,mov0,st0=full_thermal(by)
    mhp0=movable_hard(same_side_hard(by,pads,0.10))
    mhc0=movable_hard(same_side_hard(by,cy,0.15))
    e0=edge_violators(by, edge)
    e0m=[x for x in e0 if x["movable"]]
    log("BEFORE thermal",n0,"mov",len(mov0),"st",len(st0),"mhp",len(mhp0),"mhc",len(mhc0),
        "edge_tot",len(e0),"edge_mov",len(e0m))
    for o,p,_,v in mov0: log(" MOV",o,p)
    for o,p,v in st0: log(" ST",o,p)
    for x in e0m: log(" EDGE_MOV",x["ref"],x["sides"])

    moves=[]

    # ---- 1) Edge-band pull-in for all movable violators ----
    log("=== edge band clear ===")
    for x in list(e0m):
        ref=x["ref"]
        if ref not in by: continue
        old=pose(by[ref])
        if pull_inward_from_edge(by, ref, edge, mhs, max_step=10.0):
            moves.append((ref,old,pose(by[ref]),f"edge-in {x['sides']}"))
            log("edge-in",ref,old,"->",pose(by[ref]))
        else:
            # try spiral nudge toward center while clearing band
            fp=by[ref]; ox,oy=old[0],old[1]
            L,T,R,Bot=edge
            ok=False
            for rad in [0.3*i for i in range(1,40)]:
                for k in range(16):
                    ang=k*(2*math.pi/16)
                    # bias toward center
                    bx=( (L+R)/2 - ox ); by_=( (T+Bot)/2 - oy )
                    bl=math.hypot(bx,by_) or 1.0
                    x2=ox + (bx/bl)*rad*0.7 + rad*0.3*math.cos(ang)
                    y2=oy + (by_/bl)*rad*0.7 + rad*0.3*math.sin(ang)
                    set_xy(fp,x2,y2)
                    bb=body(fp); c=cy(fp)
                    if not clear_of_edge(bb, edge) or not clear_of_edge(c, edge): continue
                    if mh_hit(bb, mhs): continue
                    ok=True; break
                if ok: break
            if ok:
                moves.append((ref,old,pose(by[ref]),f"edge-spiral {x['sides']}"))
                log("edge-spiral",ref,old,"->",pose(by[ref]))
            else:
                set_xy(fp,ox,oy)
                log("edge-FAIL",ref,x["sides"],old)

    # ---- 2) Soft mop: hard pad/cy involving movable softs ----
    log("=== soft mop hard pairs ===")
    for rd in range(15):
        prog=False
        for p in movable_hard(same_side_hard(by,pads,0.10))+movable_hard(same_side_hard(by,cy,0.15)):
            a,c=p["a"],p["c"]
            softs=[x for x in (a,c) if soft(x) or x in ("D0601",)]
            if not softs: continue
            sref=softs[0]
            if not movable(sref): continue
            other=c if sref==a else a
            avoid=[cy(by[other]), pads(by[other]), body(by[other])]
            old=pose(by[sref])
            if nudge_soft_off(by, sref, avoid, edge, mhs, max_r=6.0):
                moves.append((sref,old,pose(by[sref]),f"soft-mop {a}/{c}"))
                log("soft-mop",sref,a,c,pose(by[sref])); prog=True
        # also clear softs sitting on thermal windows
        _n,mov,_st=full_thermal(by)
        for owner,parts,mparts,_v in mov:
            wins=ep_windows(by, owner)
            for p in list(mparts):
                if not soft(p): continue
                if not movable(p): continue
                old=pose(by[p])
                if nudge_soft_off(by, p, wins, edge, mhs, max_r=5.0):
                    moves.append((p,old,pose(by[p]),f"off-win {owner}"))
                    log("off-win",p,owner,pose(by[p])); prog=True
        if not prog: break

    # ---- 3) Relocate J1303-pressed PMICs (prefer PMIC move, never into edge) ----
    log("=== J1303 PMIC escape ===")
    # Candidate zones OUTSIDE J1303 body, inside board-EDGE inset, away from FPGA/USB locks
    # Board usable: L+EDGE+margin .. R-EDGE-margin
    L,T,R,Bot=edge
    jbb=body(by["J1303"])  # back body projection
    log("J1303 body", jbb)

    # Strip east of J1303 / west of J1302 (~5.5mm) — only for ≤4mm packages (U0403)
    strip_x = (jbb[2] + body(by["J1302"])[0]) / 2.0  # ~166.7
    # North of J1303 (Y < jbb[1]), east of FPGA (~153.5), west of U0401/Y0402 cluster
    # South of J1303 (Y > jbb[3]), west of J0601, north of HMI (~190)
    # West of J1303 (X < jbb[0]), south of FPGA, north of USB (~175)

    plans = [
        # U0403 4x4 — strip or north-east pocket
        ("U0403", [
            (strip_x, 155.0), (strip_x, 148.0), (strip_x, 162.0), (strip_x, 140.0),
            (166.5, 134.0), (168.0, 145.0), (165.5, 170.0),
            (157.0, 145.5),  # just north of J1303 if window clears
            (148.0, 146.0),
        ], 5.5, "escape J1303"),
        # U0606 5x5 USB PHY — south-west bay or west of M.2
        ("U0606", [
            (122.0, 168.0), (120.0, 172.0), (118.5, 165.0),
            (124.0, 175.5), (130.0, 176.5), (135.0, 176.0),
            (strip_x, 168.0), (strip_x, 145.0),
            (148.0, 176.5), (152.0, 176.0),
            (112.0, 165.0), (112.0, 155.0),
        ], 7.0, "escape J1303"),
        # U0203 7x7 TPS65400 — need large pocket north or south
        ("U0203", [
            (168.5, 135.0), (170.0, 140.0), (169.0, 148.0),
            (148.0, 140.0), (155.0, 140.0), (162.0, 140.0),
            (120.0, 155.0), (118.0, 148.0), (115.0, 160.0),
            (148.0, 178.0), (155.0, 178.0), (162.0, 178.0),
            (170.0, 178.0), (170.0, 170.0),
            (135.0, 178.5), (128.0, 178.0),
        ], 8.0, "escape J1303"),
        # U0402 7x7 AD9545 — clock near U0401 preferred north
        ("U0402", [
            (168.5, 132.0), (170.0, 138.0), (169.0, 145.0),
            (148.0, 138.0), (155.0, 138.0),
            (120.0, 150.0), (118.0, 145.0),
            (148.0, 178.5), (155.0, 179.0), (140.0, 178.0),
            (170.0, 175.0), (170.0, 165.0),
            (135.0, 140.0), (128.0, 145.0),
        ], 8.0, "escape J1303"),
        # U0207 MicroSiP — off U0102 EP
        ("U0207", [
            (124.0, 186.0), (122.0, 188.0), (130.0, 188.0),
            (126.0, 175.0), (132.0, 180.0), (120.0, 182.0),
            (135.0, 185.0), (118.0, 175.0),
        ], 5.0, "off U0102"),
        # U0802 — off FPGA/MH5 if possible
        ("U0802", [
            (122.0, 168.0), (118.0, 165.0), (115.0, 170.0),
            (125.0, 175.0), (135.0, 175.0), (140.0, 175.0),
            (strip_x, 155.0), (168.0, 150.0),
        ], 6.0, "off BGA/MH5"),
        # U0308 — off Y0402 if possible (may fail — clock lock neighborhood)
        ("U0308", [
            (168.0, 145.0), (170.0, 148.0), (165.0, 152.0),
            (150.0, 145.0), (148.0, 148.0), (162.0, 155.0),
        ], 5.0, "off Y0402"),
        # D0101 / D0112 — if still on locked parts try slip
        ("D0101", [
            (120.0, 175.0), (118.0, 178.0), (125.0, 174.0), (126.5, 176.0),
        ], 4.0, "TVS slip"),
        ("D0112", [
            (112.0, 175.0), (110.0, 178.0), (116.0, 174.0), (118.0, 176.0),
        ], 4.0, "TVS slip"),
    ]

    for ref, cands, max_r, note in plans:
        if ref not in by: continue
        # skip if already clear of connectors / target issue
        old=pose(by[ref])
        need=False
        if ref in ("U0203","U0402","U0403","U0606"):
            need = win_hits_conn(by, ref, {"J1303": conns.get("J1303")}) is not None
        elif ref=="U0207":
            need = "U0102" in occupants_of(by, ref) if False else True
            # check thermal mutual
            _n,mov,_st=full_thermal(by)
            need = any(o==ref or (o=="U0102" and ref in parts) for o,parts,_,_ in mov) or any(o==ref for o,_,_ in _st if "U0102" in _)
            # simpler: if U0207 window hits U0102 or vice versa
            need = ("U0102" in [p for o,ps,_,_ in mov+[(s[0],s[1],[],s[2]) for s in _st] for p in ps if o==ref]
                    or any(o=="U0102" and ref in ps for o,ps,_,_ in mov)
                    or any(o=="U0102" and ref in ps for o,ps,_ in _st)
                    or any(o==ref and "U0102" in ps for o,ps,_,_ in mov)
                    or any(o==ref and "U0102" in ps for o,ps,_ in _st))
        elif ref=="U0802":
            _n,mov,_st=full_thermal(by)
            need = any(o==ref for o,_,_ in _st) or any(o==ref for o,_,_,_ in mov)
        elif ref=="U0308":
            need = win_hits_conn(by, ref, {}) is None and any(
                hit(body(by["Y0402"]), w, 0.05) for w in ep_windows(by, ref)
            ) if "Y0402" in by else False
            # Y0402 is back; U0308 front → window on back
            need = ("Y0402" in [p for w in ep_windows(by,ref) for p in [r2 for r2,f2 in by.items()
                    if f2.IsFlipped()==(not by[ref].IsFlipped()) and hit(body(f2),w,0.05)]])
        else:
            _n,mov,_st=full_thermal(by)
            need = any(o==ref for o,_,_ in _st) or any(o==ref for o,_,_,_ in mov)

        if not need:
            # still try if currently hits J1303
            if ref in ("U0203","U0402","U0403","U0606") and win_hits_conn(by, ref, {"J1303":conns["J1303"]}):
                need=True
            else:
                log("skip-clear", ref, old)
                # For J1303 targets always attempt if window hits
                pass

        # Force attempt for primary J1303 victims always
        force = ref in ("U0203","U0402","U0403","U0606","U0207","U0802","U0308","D0101","D0112")
        if not force and not need:
            continue
        if ref in ("U0203","U0402","U0403","U0606"):
            if not win_hits_conn(by, ref, {"J1303": conns["J1303"]}):
                log("already-clear-J1303", ref, old)
                continue

        placed=False
        for tx,ty in cands:
            if try_place_ic(by, ref, tx, ty, conns, edge, mhs, max_r=max_r):
                moves.append((ref,old,pose(by[ref]),note))
                log(note, ref, old, "->", pose(by[ref]),
                    "win", win_hits_conn(by,ref,conns),
                    "ic", ic_clash(by,ref,edge,mhs))
                placed=True
                break
        if not placed:
            log("leave", ref, old, "win", win_hits_conn(by,ref,conns))

    # ---- 4) Soft mop again after IC moves ----
    log("=== post-IC soft mop ===")
    for rd in range(12):
        prog=False
        _n,mov,_st=full_thermal(by)
        for owner,parts,mparts,_v in mov:
            wins=ep_windows(by, owner)
            for p in list(mparts):
                if not soft(p): continue
                if not movable(p): continue
                old=pose(by[p])
                if nudge_soft_off(by, p, wins, edge, mhs, max_r=5.0):
                    moves.append((p,old,pose(by[p]),f"off-win {owner}"))
                    log("off-win",p,owner,pose(by[p])); prog=True
        for p in movable_hard(same_side_hard(by,pads,0.10))+movable_hard(same_side_hard(by,cy,0.15)):
            a,c=p["a"],p["c"]
            softs=[x for x in (a,c) if soft(x)]
            if not softs: continue
            sref=softs[0]
            if not movable(sref): continue
            other=c if sref==a else a
            avoid=[cy(by[other]), pads(by[other]), body(by[other])]
            old=pose(by[sref])
            if nudge_soft_off(by, sref, avoid, edge, mhs, max_r=5.0):
                moves.append((sref,old,pose(by[sref]),f"soft-mop2 {a}/{c}"))
                log("soft-mop2",sref,a,c,pose(by[sref])); prog=True
        # edge again
        for x in edge_violators(by, edge):
            if not x["movable"]: continue
            ref=x["ref"]; old=pose(by[ref])
            if pull_inward_from_edge(by, ref, edge, mhs, max_step=8.0):
                moves.append((ref,old,pose(by[ref]),"edge-recheck"))
                log("edge-recheck",ref,pose(by[ref])); prog=True
        if not prog: break

    # ---- Final audit ----
    n1,mov1,st1=full_thermal(by)
    mhp1=movable_hard(same_side_hard(by,pads,0.10))
    mhc1=movable_hard(same_side_hard(by,cy,0.15))
    e1=edge_violators(by, edge)
    e1m=[x for x in e1 if x["movable"]]
    e1conn=[x for x in e1 if x["connector"]]
    accept,still=classify_accept(st1)
    mh_mov=0
    for r,f in by.items():
        if not movable(r): continue
        bb=body(f)
        if mh_hit(bb, mhs): mh_mov+=1

    log("AFTER thermal",n1,"mov",len(mov1),"st",len(st1),"mhp",len(mhp1),"mhc",len(mhc1),
        "edge_tot",len(e1),"edge_mov",len(e1m),"mh_mov",mh_mov)
    for o,p,mp,v in mov1: log(" MOV",o,p,"mov",mp)
    for o,p,v in st1: log(" ST",o,p)
    for p in mhp1: log(" hardpad",p["a"],p["c"])
    for p in mhc1: log(" hardcy",p["a"],p["c"])
    for x in e1m: log(" EDGE_MOV_LEFT",x["ref"],x["sides"])
    log("ACCEPT",len(accept),"STILL",len(still))
    for e in still: log(" STILL",e)

    tmp=BOARD.with_suffix(".kicad_pcb.tmp_cont")
    b.Save(str(tmp)); tmp.replace(BOARD)
    log("assembly", regen_asm("continue-edge-thermal-20261031"))

    uniq={}
    for ref,old,new,note in moves: uniq[ref]=(old,new,note)
    report={
        "ts":datetime.now().isoformat(timespec="seconds"),"backup":str(bak),
        "edge":list(edge),
        "before":{"thermal":n0,"mov":len(mov0),"st":len(st0),"mhp":len(mhp0),"mhc":len(mhc0),
                  "edge_tot":len(e0),"edge_mov":len(e0m)},
        "after":{"thermal":n1,"mov":len(mov1),"st":len(st1),"mhp":len(mhp1),"mhc":len(mhc1),
                 "edge_tot":len(e1),"edge_mov":len(e1m),"edge_conn":len(e1conn),
                 "mh_mov":mh_mov,
                 "mov_list":[(a,b,c) for a,b,c,d in mov1],"st_list":st1,
                 "mhp":mhp1,"mhc":mhc1,"edge_mov_items":e1m},
        "accept":accept,"still":still,
        "moves":{k:{"old":str(v[0]),"new":str(v[1]),"note":v[2]} for k,v in uniq.items()},
        "j1303_status":{r: {"pose":pose(by[r]), "hits":win_hits_conn(by,r,{"J1303":conns["J1303"]})}
                        for r in ("U0203","U0402","U0403","U0606") if r in by},
    }
    OUT_JSON.write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")

    lines=[
        "# 边带 + 热窗续清 — 2026-10-31","",
        "> **Authority:** Fei t78u — 继续修复；严守板边 ≥1.5 mm GND 屏蔽开窗带",
        "> **时区：** Asia/Shanghai（CST，UTC+8）",
        "> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`",
        f"> **Backup:** `{bak}`",
        "> **Script:** `hardware/kicad/tools/layout_continue_edge_thermal_20261031.py`",
        f"> **JSON:** `{OUT_JSON}`",
        "> **Status:** EXECUTED — 未开 P0；本地提交不推送；未动 J1303/MH*/BGA/Y0402；未撤销热 EP","",
        "## 0. 一句话","",
        f"边带可动压件 {len(e0m)}→{len(e1m)}；热窗 FAIL {n0}→{n1}；"
        f"可动硬 pad/cy {len(mhp0)}/{len(mhc0)}→{len(mhp1)}/{len(mhc1)}。"
        "优先迁 PMIC 出 J1303 投影，不把件推进 1.5 mm 边带。","",
        "## 1. 计数","",
        "| 项 | before | after |","|---|---:|---:|",
        f"| thermal unique FAIL | {n0} | {n1} |",
        f"| thermal movable | {len(mov0)} | {len(mov1)} |",
        f"| thermal structural | {len(st0)} | {len(st1)} |",
        f"| movable hard pad | {len(mhp0)} | {len(mhp1)} |",
        f"| movable hard courtyard | {len(mhc0)} | {len(mhc1)} |",
        f"| edge total | {len(e0)} | {len(e1)} |",
        f"| edge movable | {len(e0m)} | {len(e1m)} |",
        f"| edge connector (ACCEPT) | — | {len(e1conn)} |",
        f"| mh movable | — | {mh_mov} |","",
        "## 2. 关键动作","",
    ]
    for ref,(old,new,note) in sorted(uniq.items()):
        lines.append(f"- `{ref}`: {old} → {new} — {note}")
    lines+=["","## 3. J1303 投影状态","",
            "| Ref | Pose | Hits J1303 window? |","|---|---|---|"]
    for r in ("U0203","U0402","U0403","U0606"):
        if r not in by: continue
        h=win_hits_conn(by,r,{"J1303":conns["J1303"]})
        lines.append(f"| {r} | {pose(by[r])} | {h or 'CLEAR'} |")
    lines+=["","## 4. STRUCTURAL_ACCEPT",""]
    if accept:
        lines+=["| Owner | Pressers | Rationale |","|---|---|---|"]
        for e in accept:
            lines.append(f"| {e['owner']} ({e['value']}) | {', '.join(e['parts'])} | {'; '.join(e['reasons'])} |")
    else:
        lines.append("*(none)*")
    lines+=["","## 5. 残留可动 / 未分类",""]
    if still or mov1 or mhp1 or mhc1 or e1m:
        for e in still: lines.append(f"- THERMAL `{e['owner']}`: {e['parts']} — {e['reasons']}")
        for o,p,mp,v in mov1: lines.append(f"- MOV thermal `{o}`: {p} mov={mp}")
        for p in mhp1: lines.append(f"- MOV hard pad `{p['a']}`↔`{p['c']}`")
        for p in mhc1: lines.append(f"- MOV hard cy `{p['a']}`↔`{p['c']}`")
        for x in e1m: lines.append(f"- EDGE movable `{x['ref']}` sides={x['sides']}")
    else:
        lines.append("**无** — 可动硬干涉=0，可动热窗=0，可动边带=0。")
    lines+=[
        "","## 6. 边带策略","",
        "- 连续 ≥1.5 mm 板周 GND 屏蔽开窗带：可动件一律内收，courtyard/本体不入带。",
        "- 连接器/MH/FID 压边带 → EDGE_CONNECTOR_ACCEPT（结构口部）。",
        "- 未在边带内新增 via-to-signal；本 pass 未改铜/P0。","",
        "## 7. 约束","",
        "- 未推送；未开 P0；未动 J1303/MH*/U0501/Y0402/Q0110",
        "- assembly 已同步 `fp-positions.csv` + `fp-positions-continue-edge-thermal-20261031.csv`",
        "- **请 Reload Pcbnew** 后目视边带与 J1303 投影区","",
    ]
    DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
    log("doc", DOC)
    log("DONE moves", len(uniq))

# helper used above — define before main for U0207 check simplicity
def occupants_of(by, owner):
    occ=set(); f=by[owner]; on_back=not f.IsFlipped()
    for win in ep_windows(by, owner):
        for r2,f2 in by.items():
            if r2==owner or f2.IsFlipped()!=on_back: continue
            if hit(body(f2), win, 0.05): occ.add(r2)
    return occ

if __name__=="__main__":
    main()