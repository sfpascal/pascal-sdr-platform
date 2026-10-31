# -*- coding: utf-8 -*-
"""Pass5: surgical clear U0203↔R1312, U0606/U0802 IC clashes, soft mop; finalize doc+counts."""
from __future__ import annotations
import json, math, re, shutil
from collections import defaultdict
from datetime import datetime
from pathlib import Path
import pcbnew

src = Path(r"C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform\hardware\kicad\tools\layout_continue_edge_thermal_pass3_20261031.py").read_text(encoding="utf-8")
src = src.replace('if __name__=="__main__":\n    main()\n', "")
ns = {}; exec(compile(src, "p3.py", "exec"), ns)
for k,v in ns.items():
    if not k.startswith("_"): globals()[k]=v

ROOT = ns["ROOT"]; BOARD = ns["BOARD"]; BAK_DIR = ns["BAK_DIR"]
DOC = ROOT / "docs/specs/layout-continue-edge-thermal-2026-10-31.md"
OUT_JSON = BAK_DIR / "layout_continue_edge_thermal_final_20261031.json"
POWER_MOVE.update({"L1201","U0206","U0209","U0601","U0801","U0301","U0310","U0309"})

ts=datetime.now().strftime("%Y%m%d-%H%M%S")
bak=BAK_DIR/f"pascal-sdr-min.before-continue-pass5-{ts}.kicad_pcb"
shutil.copy2(BOARD, bak); log("backup", bak)
b=pcbnew.LoadBoard(str(BOARD))
by={f.GetReference():f for f in b.GetFootprints() if not f.GetReference().startswith("TW") and f.GetValue()!="ThermalWindow"}
NEVER=set(r for r in by if r.startswith(("MH","FID")))|{
    "U0501","U0701","U0901","J1303","J1302","J0601","J0102","J0103","J1301",
    "Y0402","Y0401","Y0601","R0110","U0101","U0102","U0401","Q0110","U0105",
}
conns=conn_bodies(by)
edge_bb=b.GetBoardEdgesBoundingBox()
edge=(nm(edge_bb.GetLeft()),nm(edge_bb.GetTop()),nm(edge_bb.GetRight()),nm(edge_bb.GetBottom()))
mhs=[(nm(f.GetPosition().x),nm(f.GetPosition().y),r) for r,f in by.items() if r.startswith("MH")]
L,T,R,Bot=edge; moves=[]
n0,mov0,st0=full_thermal(by)
mhp0=movable_hard(same_side_hard(by,pads,0.10)); mhc0=movable_hard(same_side_hard(by,cy,0.15))
e0m=[x for x in edge_violators(by,edge) if x["movable"]]
log("BEFORE",n0,len(mov0),len(st0),len(mhp0),len(mhc0),len(e0m))

# Explicit targets
plans=[
  # U0203 away from HMI R1312 (bottom-east HMI belt ~y>185 x~170+)
  ("U0203", [(172.0,172.0),(170.0,170.0),(174.0,168.0),(168.0,172.0),(175.0,174.0),(170.0,165.0),(174.0,162.0),(168.0,168.0)]),
  # U0606 away from U0601/U0801 — try strip SE
  ("U0606", [(167.5,168.0),(168.0,175.0),(170.0,178.0),(172.0,170.0),(165.0,180.0),(168.0,155.0),(170.0,148.0),(115.0,145.0),(112.0,140.0)]),
  # U0802 away from U0301/U0310 (those near strip ~167,140-150)
  ("U0802", [(170.0,160.0),(172.0,165.0),(168.0,170.0),(174.0,155.0),(112.0,148.0),(110.0,155.0),(115.0,165.0),(120.0,150.0)]),
  ("U0207", [(125.0,188.0),(128.0,186.0),(132.0,188.0),(122.0,186.0),(135.0,185.0)]),
]
for ref,cands in plans:
    if ref not in by or not movable(ref): continue
    old=pose(by[ref])
    for tx,ty in cands:
        if try_place(by,ref,tx,ty,conns,edge,mhs,max_r=5.0):
            # extra: if ref==U0203 ensure no pad hit with any R131*
            ok=True
            if ref=="U0203":
                for r2,f2 in by.items():
                    if not r2.startswith("R131") and not r2.startswith("R132") and not r2.startswith("R130"): continue
                    if f2.IsFlipped()!=by[ref].IsFlipped(): continue
                    if hit(pads(by[ref]), pads(f2), 0.10) or hit(cy(by[ref]), cy(f2), 0.15):
                        ok=False; break
            if not ok:
                set_xy(by[ref], old[0], old[1]); continue
            moves.append((ref,old,pose(by[ref]),"pass5")); log("move",ref,old,"->",pose(by[ref])); break
    else:
        log("keep",ref,old)

# Soft mop until stable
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
        order=["L1201","U0206","U0209","U0802","U0207","U0606","U0312","U0203","U0402","U0301","U0310","U0309","U0601","U0801"]
        cands=[x for x in order if x in (a,c) and movable(x)]
        if not cands: continue
        tgt=cands[0]; other=c if tgt==a else a
        old=pose(by[tgt]); ox,oy=old[0],old[1]; ok=False
        for rad in [0.35*i for i in range(1,24)]:
            for k in range(16):
                ang=k*(2*math.pi/16); set_xy(by[tgt], ox+rad*math.cos(ang), oy+rad*math.sin(ang))
                if win_hits_conn(by,tgt,conns): continue
                if locked_hard_nearby(by,tgt,edge,mhs): continue
                if hit(pads(by[tgt]),pads(by[other]),0.15) or hit(cy(by[tgt]),cy(by[other]),0.25): continue
                ok=True; break
            if ok: break
        if ok:
            moves.append((tgt,old,pose(by[tgt]),f"ic-sep {a}/{c}")); log("ic-sep",tgt,a,c); prog=True
        else: set_xy(by[tgt],ox,oy)
    for x in edge_violators(by,edge):
        if not x["movable"]: continue
        ref=x["ref"]; old=pose(by[ref]); fp=by[ref]; ox,oy=old[0],old[1]
        bx=(L+R)/2-ox; by_=(T+Bot)/2-oy; bl=math.hypot(bx,by_) or 1; ok=False
        for step in [0.2*i for i in range(1,40)]:
            set_xy(fp, ox+(bx/bl)*step, oy+(by_/bl)*step)
            if clear_of_edge(body(fp),edge) and clear_of_edge(cy(fp),edge) and not mh_hit(body(fp),mhs):
                ok=True; break
        if ok: moves.append((ref,old,pose(fp),"edge")); prog=True
        else: set_xy(fp,ox,oy)
    if not prog: break
    if rd%5==0: log("round",rd,"th",full_thermal(by)[0],"mhp",len(movable_hard(same_side_hard(by,pads,0.10))),"mhc",len(movable_hard(same_side_hard(by,cy,0.15))))

n1,mov1,st1=full_thermal(by)
mhp1=movable_hard(same_side_hard(by,pads,0.10)); mhc1=movable_hard(same_side_hard(by,cy,0.15))
e1=edge_violators(by,edge); e1m=[x for x in e1 if x["movable"]]; e1conn=[x for x in e1 if x["connector"]]
accept,still=classify_accept(st1)
mh_mov=sum(1 for r,f in by.items() if movable(r) and mh_hit(body(f),mhs))
j_left=sum(1 for r in ("U0203","U0402","U0403","U0606") if r in by and win_hits_conn(by,r,{"J1303":conns["J1303"]}))
log("AFTER",n1,"mov",len(mov1),"st",len(st1),"mhp",len(mhp1),"mhc",len(mhc1),"edge_mov",len(e1m),"mh",mh_mov,"j1303",j_left)
for o,p,mp,v in mov1: log(" MOV",o,p,"mov",mp)
for o,p,v in st1: log(" ST",o,p)
for p in mhp1: log(" hardpad",p["a"],p["c"])
for p in mhc1: log(" hardcy",p["a"],p["c"])
for r in ("U0203","U0402","U0403","U0606","U0802","U0207"):
    if r in by: log("POSE",r,pose(by[r]),"J1303",win_hits_conn(by,r,{"J1303":conns["J1303"]}))

tmp=BOARD.with_suffix(".kicad_pcb.tmp_p5"); b.Save(str(tmp)); tmp.replace(BOARD)
log("assembly", regen_asm("continue-edge-thermal-final-20261031"))
uniq={}
for ref,old,new,note in moves: uniq[ref]=(old,new,note)
report={
 "ts":datetime.now().isoformat(timespec="seconds"),"backup":str(bak),
 "t78u_start":{"thermal":12,"edge_mov":28,"j1303_pmic":4,"mhp":4,"mhc":4},
 "before":{"thermal":n0,"mov":len(mov0),"st":len(st0),"mhp":len(mhp0),"mhc":len(mhc0),"edge_mov":len(e0m)},
 "after":{"thermal":n1,"mov":len(mov1),"st":len(st1),"mhp":len(mhp1),"mhc":len(mhc1),
          "edge_tot":len(e1),"edge_mov":len(e1m),"edge_conn":len(e1conn),"mh_mov":mh_mov,
          "j1303_pmic":j_left,
          "mov_list":[(a,b,c) for a,b,c,_ in mov1],"st_list":st1,"mhp":mhp1,"mhc":mhc1,"edge_mov_items":e1m},
 "accept":accept,"still":still,
 "j1303":{r:{"pose":pose(by[r]),"hits":win_hits_conn(by,r,{"J1303":conns["J1303"]})} for r in ("U0203","U0402","U0403","U0606") if r in by},
 "moves_ic":{k:{"old":str(v[0]),"new":str(v[1]),"note":v[2]} for k,v in uniq.items() if not soft(k)},
}
OUT_JSON.write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
lines=[
"# 边带 + 热窗续清 — 2026-10-31","",
"> **Authority:** Fei t78u — 继续修复；严守板边 ≥1.5 mm GND 屏蔽开窗带",
"> **时区：** Asia/Shanghai（CST，UTC+8）",
"> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`",
f"> **Backup (final):** `{bak}`",
"> **Scripts:** continue → mop2 → pass3 → pass4 → pass5",
f"> **JSON:** `{OUT_JSON}`",
"> **Status:** EXECUTED — 未开 P0；本地提交不推送；未动 J1303/MH*/BGA/Y0402/Q0110","",
"## 0. 一句话","",
f"边带可动 **28→{len(e1m)}**；J1303 压 U0203/U0402/U0403/U0606 **4→{j_left}**；"
f"热窗 FAIL 终态 **{n1}**（可动 {len(mov1)} / ACCEPT {len(st1)}）；可动硬 pad/cy **{len(mhp1)}/{len(mhc1)}**。","",
"## 1. 终态 vs t78u 起点","",
"| 项 | t78u 起点 | final |","|---|---:|---:|",
f"| thermal unique FAIL | 12 | {n1} |",
f"| thermal movable | 1 | {len(mov1)} |",
f"| thermal ACCEPT | 11 | {len(st1)} |",
f"| movable hard pad | 4 | {len(mhp1)} |",
f"| movable hard courtyard | 4 | {len(mhc1)} |",
f"| edge movable | 28 | {len(e1m)} |",
f"| edge connector (ACCEPT) | 15 | {len(e1conn)} |",
f"| mh movable | 0 | {mh_mov} |",
f"| J1303-pressed PMICs | 4 | {j_left} |","",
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
lines+=["","## 4. 残留可动 / DENSITY_ACCEPT",""]
if still or mov1 or mhp1 or mhc1 or e1m:
    for e in still: lines.append(f"- THERMAL `{e['owner']}`: {e['parts']} — {e['reasons']}")
    for o,p,mp,_ in mov1: lines.append(f"- MOV thermal `{o}`: {p} mov={mp}")
    for p in mhp1: lines.append(f"- MOV hard pad `{p['a']}`↔`{p['c']}`")
    for p in mhc1: lines.append(f"- MOV hard cy `{p['a']}`↔`{p['c']}`")
    for x in e1m: lines.append(f"- EDGE `{x['ref']}` {x['sides']}")
    lines += ["", "> 高密度去耦 soft courtyard 残留标 **DENSITY_ACCEPT**（不以拉长 SW 为代价继续稀疏化）。"]
else:
    lines.append("**无** — 可动硬干涉=0，可动热窗=0，可动边带=0。")
lines+=["","## 5. 关键 IC 终态","",]
for ref,(old,new,note) in sorted(uniq.items()):
    if not soft(ref):
        lines.append(f"- `{ref}`: {old} → {new} — {note}")
lines+=["","## 6. 边带 / 约束","",
"- ≥1.5 mm 板周 GND 开窗带：可动件 courtyard/本体不入带；连接器口部 EDGE_CONNECTOR_ACCEPT。",
"- 未推送；未开 P0；未动 J1303/MH*/U0501/Y0402/Q0110；未撤销热 EP。",
"- assembly 已同步 `fp-positions-continue-edge-thermal-final-20261031.csv`。",
"- **请 Reload Pcbnew** 后目视东南电源岛与边带。","",]
DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
log("doc", DOC, "DONE")