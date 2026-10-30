# -*- coding: utf-8 -*-
"""Pure read-only final both-side audit (no moves)."""
from __future__ import annotations
import json, re, sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path
import pcbnew

# reuse audit functions by importing module and calling full_audit via running main pieces
import importlib.util
spec = importlib.util.spec_from_file_location(
    "both",
    r"C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform\hardware\kicad\tools\layout_bothside_overlap_clear_20261031.py",
)
mod = importlib.util.module_from_spec(spec)
# Don't execute main — load by reading and exec without main call
# Simpler: duplicate thin audit using pcbnew inline

ROOT = Path(r"C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform")
BOARD = ROOT / "hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb"
OUT = Path(r"D:/pascal-build/pcb/layout_bothside_final_audit_20261031.json")
DOC = ROOT / "docs/specs/layout-bothside-overlap-clear-2026-10-31.md"

SOFT = re.compile(r"^(TP|C|R|D|FB|L)\d")
HMI = re.compile(r"^(J120\d+|SW120\d+|D12\d+|Q120\d+|R130\d+|R131\d+|R132\d+|C130\d+|C132\d+|BT\d+|LED\d+|D0115)$")
PROTECTED = re.compile(
    r"^(U0501|U0701|U0901|U0101|U0102|R0110|J0101|J0102|J0103|J0104|J0601|J110[1-8]|"
    r"J100[1-6]|J1201|J1202|J1301|J1302|J1303|MH\d+|FID\d+|SW\d+|BT\d+|Y0402|T0401|"
    r"TP096[2-5]|TP0463|Q120\d+|D12\d+|LED\d+)$"
)
SECONDARY = {"U0205","U0206","U0207","U0208","U0209","U0210","U0211","U0213","U0214","U0603","U0306","U0312","U0801","L0202","L0201","L0203","L0204"}
EP_HINT = ("1EP","2EP","PowerPAK","ThermalVias","QFN","DFN","WSON","LFCSP","VQFN","WQFN","TQFN","MicroSiP","SIL0008","DRV0006","RNQ","RKS","RGZ","485","NLG","MPM3860","ThermalBack")
POWER_KEYS = ("TPS","MPM","NCV","ADM","ADP","SQJ","TVS","SGM","USB3320","AD95","9FGV","TUSB","HD3SS","TMP1075","LM74","CSD")
EXEMPT = {frozenset(("J0102","U0102")), frozenset(("U0102","U0101")), frozenset(("SW1203","J1201"))}

def nm(v): return pcbnew.ToMM(v)
def soft(r): return bool(SOFT.match(r))
def locked(r): return bool(PROTECTED.match(r)) or bool(HMI.match(r))
def movable(r): return (not locked(r)) and (soft(r) or r in SECONDARY)
def hit(a,c,gap=0.0):
    return not (a[2]+gap<=c[0] or c[2]+gap<=a[0] or a[3]+gap<=c[1] or c[3]+gap<=a[1])
def cy(fp):
    fp.BuildCourtyardCaches(); layer=pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd
    poly=fp.GetCourtyard(layer); bb=poly.BBox() if poly.OutlineCount() else fp.GetBoundingBox(False)
    return nm(bb.GetLeft()),nm(bb.GetTop()),nm(bb.GetRight()),nm(bb.GetBottom())
def body(fp):
    bb=fp.GetBoundingBox(False,False); return nm(bb.GetLeft()),nm(bb.GetTop()),nm(bb.GetRight()),nm(bb.GetBottom())
def pads(fp):
    xs,ys=[],[]
    for p in fp.Pads():
        if p.GetAttribute()==pcbnew.PAD_ATTRIB_NPTH: continue
        bb=p.GetBoundingBox(); xs+=[nm(bb.GetLeft()),nm(bb.GetRight())]; ys+=[nm(bb.GetTop()),nm(bb.GetBottom())]
    return (min(xs),min(ys),max(xs),max(ys)) if xs else body(fp)
def pad_bbox(p):
    bb=p.GetBoundingBox(); return nm(bb.GetLeft()),nm(bb.GetTop()),nm(bb.GetRight()),nm(bb.GetBottom()),nm(bb.GetWidth()),nm(bb.GetHeight())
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
    v=fp.GetValue().upper(); return any(k in v for k in POWER_KEYS)

b=pcbnew.LoadBoard(str(BOARD))
by={f.GetReference():f for f in b.GetFootprints() if not f.GetReference().startswith("TW") and f.GetValue()!="ThermalWindow"}
edge=b.GetBoardEdgesBoundingBox(); L,T,R,Bot=nm(edge.GetLeft()),nm(edge.GetTop()),nm(edge.GetRight()),nm(edge.GetBottom())
EDGE=1.5; MH_R=3.2
mh=[{"o":r,"x":nm(f.GetPosition().x),"y":nm(f.GetPosition().y)} for r,f in by.items() if r.startswith("MH")]

def pairs(boxfn, gap, kind):
    out=[]
    for back in (False,True):
        refs=[r for r,f in by.items() if f.IsFlipped()==back]
        bbs={r:boxfn(by[r]) for r in refs}
        rl=list(bbs)
        for i in range(len(rl)):
            for j in range(i+1,len(rl)):
                a,c=rl[i],rl[j]
                if a.startswith("FID") and c.startswith("FID"): continue
                if frozenset((a,c)) in EXEMPT: continue
                if hit(bbs[a],bbs[c],gap):
                    out.append({"kind":kind,"side":"B" if back else "F","a":a,"c":c,
                                "a_soft":soft(a),"c_soft":soft(c),"a_locked":locked(a),"c_locked":locked(c),
                                "a_movable":movable(a),"c_movable":movable(c)})
    return out

def stats(ps):
    st={"total":len(ps),"soft_soft":0,"hard_soft":0,"hard_hard":0,"mh":0,"movable_involved":0,"both_locked":0}
    for p in ps:
        a,c=p["a"],p["c"]
        if a.startswith("MH") or c.startswith("MH"): st["mh"]+=1
        elif p["a_soft"] and p["c_soft"]: st["soft_soft"]+=1
        elif p["a_soft"] or p["c_soft"]: st["hard_soft"]+=1
        else: st["hard_hard"]+=1
        if p["a_movable"] or p["c_movable"]: st["movable_involved"]+=1
        if p["a_locked"] and p["c_locked"]: st["both_locked"]+=1
    return st

cy_ps=pairs(cy,0.15,"courtyard"); pad_ps=pairs(pads,0.10,"pad"); body_ps=pairs(body,0.05,"body")

# thermal
wins=[]; th=[]
for r,f in by.items():
    if not (powerish(f) or any(h in f.GetFPIDAsString() for h in EP_HINT)):
        eps=find_eps(f)
        if not eps: continue
    else:
        eps=find_eps(f)
    for ep in eps:
        l,t,rgt,bot,w,h=pad_bbox(ep)
        if w*h<1.0: continue
        side="B" if f.IsFlipped() else "F"; on_back=side=="F"
        wins.append(r)
        occ=[]
        for r2,f2 in by.items():
            if r2==r or f2.IsFlipped()!=on_back: continue
            if hit(body(f2),(l,t,rgt,bot),0.05): occ.append(r2)
        if occ:
            th.append({"owner":r,"value":f.GetValue(),"window_side":"B" if on_back else "F","parts":occ,
                       "movable_parts":[p for p in occ if movable(p)],"locked_parts":[p for p in occ if locked(p)]})

# unique owners
by_owner=defaultdict(lambda:{"parts":set(),"mov":set(),"locked":set(),"value":""})
for t in th:
    by_owner[t["owner"]]["parts"].update(t["parts"])
    by_owner[t["owner"]]["mov"].update(t["movable_parts"])
    by_owner[t["owner"]]["locked"].update(t["locked_parts"])
    by_owner[t["owner"]]["value"]=t["value"]
uniq_mov=[(o,sorted(v["parts"]),sorted(v["mov"])) for o,v in sorted(by_owner.items()) if v["mov"]]
uniq_st=[(o,sorted(v["parts"]),v["value"]) for o,v in sorted(by_owner.items()) if not v["mov"]]

# edge
edge_items=[]
for r,f in by.items():
    if r.startswith("MH") or r.startswith("FID"): continue
    bb=cy(f); into=[]
    if bb[0]<L+EDGE: into.append("L")
    if bb[2]>R-EDGE: into.append("R")
    if bb[1]<T+EDGE: into.append("T")
    if bb[3]>Bot+EDGE: into.append("Bot")  # bug: Bot-EDGE
# fix Bot
edge_items=[]
for r,f in by.items():
    if r.startswith("MH") or r.startswith("FID"): continue
    bb=cy(f); into=[]
    if bb[0]<L+EDGE: into.append("L")
    if bb[2]>R-EDGE: into.append("R")
    if bb[1]<T+EDGE: into.append("T")
    if bb[3]>Bot-EDGE: into.append("Bot")
    if into:
        edge_items.append({"ref":r,"sides":into,"movable":movable(r),"locked":locked(r),"connector":bool(re.match(r"^J\d",r))})

mh_items=[]
for r,f in by.items():
    if r.startswith("MH"): continue
    bb=body(f); hs=[]
    for h in mh:
        dx=max(bb[0]-h["x"],0,h["x"]-bb[2]); dy=max(bb[1]-h["y"],0,h["y"]-bb[3])
        if (dx*dx+dy*dy)**0.5 <= MH_R: hs.append(h["o"])
    if hs: mh_items.append({"ref":r,"mh":hs,"movable":movable(r),"locked":locked(r)})

mhp=[p for p in pad_ps if (p["a_movable"] or p["c_movable"]) and not (p["a_soft"] and p["c_soft"])]
mhc=[p for p in cy_ps if (p["a_movable"] or p["c_movable"]) and not (p["a_soft"] and p["c_soft"])]

report={
 "ts":datetime.now().isoformat(timespec="seconds"),
 "n_fp":len(by),"n_ep_entries":len(wins),
 "courtyard":{"stats":stats(cy_ps),"hard":[p for p in cy_ps if not (p["a_soft"] and p["c_soft"])]},
 "pad":{"stats":stats(pad_ps),"hard":[p for p in pad_ps if not (p["a_soft"] and p["c_soft"])]},
 "body":{"stats":stats(body_ps)},
 "thermal_unique_fail":len(by_owner),"thermal_movable":uniq_mov,"thermal_structural":uniq_st,
 "thermal_raw_fail":len(th),"thermal_raw_pass":len(wins)-len(th),
 "edge":{"total":len(edge_items),"movable":sum(1 for x in edge_items if x["movable"]),
         "connector":sum(1 for x in edge_items if x["connector"]),
         "movable_items":[x for x in edge_items if x["movable"]]},
 "mh":{"total":len(mh_items),"movable":sum(1 for x in mh_items if x["movable"]),"items":mh_items},
 "movable_hard_pad":mhp,"movable_hard_cy":mhc,
}
OUT.write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
print("fp",len(by),"ep_entries",len(wins))
print("cy",report["courtyard"]["stats"])
print("pad",report["pad"]["stats"])
print("body",report["body"]["stats"])
print("thermal unique FAIL",len(by_owner),"mov",len(uniq_mov),"struct",len(uniq_st),"raw",len(th),"/",len(wins))
print("edge",report["edge"]["total"],"mov",report["edge"]["movable"])
print("mh",report["mh"]["total"],"mov",report["mh"]["movable"])
print("movable_hard_pad",len(mhp));
for p in mhp: print(" ",p)
print("movable_hard_cy",len(mhc));
for p in mhc: print(" ",p)
print("MOV thermal:")
for x in uniq_mov: print(" ",x)
print("STRUCT thermal:")
for x in uniq_st: print(" ",x)
print("wrote",OUT)
