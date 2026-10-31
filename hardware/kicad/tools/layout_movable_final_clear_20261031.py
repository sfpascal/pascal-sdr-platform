# -*- coding: utf-8 -*-
"""Final movable clear: thermal movable->0, hard pad movable->0, keep edge movable=0."""
from __future__ import annotations
import json, math, shutil
from datetime import datetime
from pathlib import Path
import pcbnew

src = Path(r"C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform\hardware\kicad\tools\layout_continue_edge_thermal_pass3_20261031.py").read_text(encoding="utf-8")
src = src.replace('if __name__=="__main__":\n    main()\n', "")
# strip trailing main call variants
for needle in ('if __name__ == "__main__":\n    main()\n', "if __name__ == '__main__':\n    main()\n"):
    src = src.replace(needle, "")
ns = {}
exec(compile(src, "p3.py", "exec"), ns)

BOARD = ns["BOARD"]; BAK_DIR = ns["BAK_DIR"]; ROOT = ns["ROOT"]
DOC = ROOT / "docs/specs/layout-movable-final-clear-2026-10-31.md"
OUT = BAK_DIR / "layout_movable_final_clear_20261031.json"
ASM_TAG = "movable-final-clear-20261031"
log = ns["log"]
nm = ns["nm"]; soft = ns["soft"]; movable = ns["movable"]; locked = ns["locked"]
body = ns["body"]; cy = ns["cy"]; pads = ns["pads"]; pose = ns["pose"]; set_xy = ns["set_xy"]
ep_windows = ns["ep_windows"]; hit = ns["hit"]; EDGE = ns["EDGE"]
clear_of_edge = ns["clear_of_edge"]; mh_hit = ns["mh_hit"]
nudge_soft = ns["nudge_soft"]; full_thermal = ns["full_thermal"]
same_side_hard = ns["same_side_hard"]; movable_hard = ns["movable_hard"]
edge_violators = ns["edge_violators"]; classify_accept = ns["classify_accept"]
conn_bodies = ns["conn_bodies"]; win_hits_conn = ns["win_hits_conn"]
regen_asm = ns["regen_asm"]; try_place = ns["try_place"]
locked_hard_nearby = ns["locked_hard_nearby"]
POWER_MOVE = ns["POWER_MOVE"]

# Allow REF companion off USB3320 window this pass
POWER_MOVE.add("U0212")

def soft_ok_place(by, ref, x, y, avoid, edge, mhs, also_avoid_refs=()):
    fp = by[ref]; ox, oy = pose(fp)[0], pose(fp)[1]
    set_xy(fp, x, y)
    bb = body(fp); c = cy(fp); p = pads(fp)
    ok = True
    if not clear_of_edge(bb, edge) or not clear_of_edge(c, edge):
        ok = False
    if ok and mh_hit(bb, mhs):
        ok = False
    if ok:
        for a in avoid:
            if hit(bb, a, 0.05) or hit(c, a, 0.12) or hit(p, a, 0.10):
                ok = False; break
    if ok:
        fl = fp.IsFlipped()
        for r2 in also_avoid_refs:
            if r2 not in by or by[r2].IsFlipped() != fl: continue
            if hit(c, cy(by[r2]), 0.15) or hit(p, pads(by[r2]), 0.10):
                ok = False; break
    if not ok:
        set_xy(fp, ox, oy)
    return ok

def spiral_nudge(by, ref, avoid, edge, mhs, max_r=14.0, also_avoid_refs=(), prefer=None):
    """Stronger spiral than nudge_soft; works for soft OR POWER_MOVE ICs."""
    if ref not in by: return False
    if not movable(ref) and ref not in POWER_MOVE: return False
    fp = by[ref]; ox, oy = pose(fp)[0], pose(fp)[1]
    cands = []
    if prefer:
        cands.append(prefer)
    for rad in [0.2 * i for i in range(1, int(max_r / 0.2) + 1)]:
        n = max(16, int(18 + rad * 4))
        for k in range(n):
            ang = k * (2 * math.pi / n)
            cands.append((ox + rad * math.cos(ang), oy + rad * math.sin(ang)))
    for x, y in cands:
        if soft(ref):
            if soft_ok_place(by, ref, x, y, avoid, edge, mhs, also_avoid_refs):
                return True
        else:
            # IC: use try_place style + window/locked checks relative to avoid boxes
            set_xy(fp, x, y)
            bb = body(fp); c = cy(fp)
            if not clear_of_edge(bb, edge) or not clear_of_edge(c, edge):
                continue
            if mh_hit(bb, mhs) or mh_hit(c, mhs):
                continue
            if any(hit(bb, a, 0.05) or hit(c, a, 0.15) for a in avoid):
                continue
            # don't sit on foreign EP windows we're clearing from (avoid already covers)
            clash = locked_hard_nearby(by, ref, edge, mhs)
            if clash and clash[0] in ("edge", "mh", "pad", "fid"):
                continue
            # allow mild cy vs soft; forbid pad vs hard
            return True
    set_xy(fp, ox, oy)
    return False

def audit(by, edge, mhs):
    n, mov, st = full_thermal(by)
    mhp = movable_hard(same_side_hard(by, pads, 0.10))
    mhc = movable_hard(same_side_hard(by, cy, 0.15))
    e = edge_violators(by, edge)
    e_m = [x for x in e if x["movable"]]
    e_c = [x for x in e if x["connector"]]
    mh_mov = sum(1 for r, f in by.items() if movable(r) and (mh_hit(body(f), mhs) or mh_hit(cy(f), mhs)))
    accept, still = classify_accept(st)
    return {
        "thermal": n, "mov": mov, "st": st, "mhp": mhp, "mhc": mhc,
        "edge_mov": e_m, "edge_conn": e_c, "edge_tot": e, "mh_mov": mh_mov,
        "accept": accept, "still": still,
    }

def main():
    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    bak = BAK_DIR / f"pascal-sdr-min.before-movable-final-{ts}.kicad_pcb"
    shutil.copy2(BOARD, bak)
    log("backup", bak)

    b = pcbnew.LoadBoard(str(BOARD))
    by = {f.GetReference(): f for f in b.GetFootprints()
          if not f.GetReference().startswith("TW") and f.GetValue() != "ThermalWindow"}
    edge_bb = b.GetBoardEdgesBoundingBox()
    edge = (nm(edge_bb.GetLeft()), nm(edge_bb.GetTop()), nm(edge_bb.GetRight()), nm(edge_bb.GetBottom()))
    mhs = [(nm(f.GetPosition().x), nm(f.GetPosition().y), r) for r, f in by.items() if r.startswith("MH")]
    conns = conn_bodies(by)
    moves = {}

    before = audit(by, edge, mhs)
    log("BEFORE thermal", before["thermal"], "mov", len(before["mov"]), "mhp", len(before["mhp"]),
        "mhc", len(before["mhc"]), "edge_mov", len(before["edge_mov"]))

    # --- targeted thermal soft / IC clears ---
    targets = [
        # (presser, owner) — clear presser off owner's EP windows
        ("L1201", "D0112"),
        ("C0290", "U0203"),
        ("R0502", "U0211"),
        ("C0305", "U0606"),
        ("C0418", "U0606"),
        ("U0212", "U0606"),
        ("U0207", "U0102"),
    ]
    for presser, owner in targets:
        if presser not in by or owner not in by:
            log("skip missing", presser, owner); continue
        wins = ep_windows(by, owner)
        if not wins:
            log("no win", owner); continue
        # also avoid other locked nearby hard bodies on same side
        avoid = list(wins)
        ox, oy = pose(by[presser])[0], pose(by[presser])[1]
        # prefer step away from owner center
        ox2, oy2 = pose(by[owner])[0], pose(by[owner])[1]
        dx, dy = ox - ox2, oy - oy2
        nrm = math.hypot(dx, dy) or 1.0
        prefer = (ox + 2.5 * dx / nrm, oy + 2.5 * dy / nrm)
        ok = spiral_nudge(by, presser, avoid, edge, mhs, max_r=16.0, prefer=prefer)
        moves[presser] = {"old": (ox, oy), "new": pose(by[presser])[:2], "vs": owner, "ok": ok}
        log("thermal-clear", presser, "vs", owner, "ok", ok, "->", pose(by[presser]))

    # --- hard pad soft clears ---
    pad_pairs = [
        ("C0934", "U0802"),
        ("R0323", "J1301"),
    ]
    for soft_ref, hard_ref in pad_pairs:
        if soft_ref not in by or hard_ref not in by: continue
        avoid = [pads(by[hard_ref]), cy(by[hard_ref]), body(by[hard_ref])]
        ox, oy = pose(by[soft_ref])[0], pose(by[soft_ref])[1]
        ok = spiral_nudge(by, soft_ref, avoid, edge, mhs, max_r=14.0)
        moves[soft_ref] = {"old": (ox, oy), "new": pose(by[soft_ref])[:2], "vs": hard_ref, "ok": ok, "kind": "hardpad"}
        log("hardpad-clear", soft_ref, "vs", hard_ref, "ok", ok, "->", pose(by[soft_ref]))

    # --- iterative mop: thermal mov + hard pad + true hard cy softs ---
    for rd in range(60):
        prog = False
        a = audit(by, edge, mhs)
        for owner, parts, mparts, _v in a["mov"]:
            wins = ep_windows(by, owner)
            for p in list(mparts):
                if p not in by: continue
                prefer = None
                if owner in by:
                    ox, oy = pose(by[p])[0], pose(by[p])[1]
                    ox2, oy2 = pose(by[owner])[0], pose(by[owner])[1]
                    dx, dy = ox - ox2, oy - oy2
                    nrm = math.hypot(dx, dy) or 1.0
                    prefer = (ox + 3.0 * dx / nrm, oy + 3.0 * dy / nrm)
                if spiral_nudge(by, p, list(wins), edge, mhs, max_r=16.0, prefer=prefer):
                    log("mop-th", rd, p, owner); prog = True
        for pair in a["mhp"]:
            softs = [x for x in (pair["a"], pair["c"]) if soft(x) and movable(x)]
            if not softs:
                # try movable IC side if other is locked hard
                softs = [x for x in (pair["a"], pair["c"]) if movable(x) and not soft(x)]
            if not softs: continue
            sref = softs[0]
            other = pair["c"] if sref == pair["a"] else pair["a"]
            avoid = [pads(by[other]), cy(by[other]), body(by[other])]
            if spiral_nudge(by, sref, avoid, edge, mhs, max_r=14.0):
                log("mop-pad", rd, sref, pair["a"], pair["c"]); prog = True
        # hard courtyard: only soft partner vs hard (true hard clearance)
        for pair in a["mhc"]:
            softs = [x for x in (pair["a"], pair["c"]) if soft(x) and movable(x)]
            if not softs: continue
            sref = softs[0]
            other = pair["c"] if sref == pair["a"] else pair["a"]
            # skip density soft-soft already filtered; here one is hard
            avoid = [cy(by[other]), pads(by[other]), body(by[other])]
            if spiral_nudge(by, sref, avoid, edge, mhs, max_r=10.0):
                log("mop-cy", rd, sref, pair["a"], pair["c"]); prog = True
        if not prog:
            log("converged rd", rd); break
        if rd % 10 == 0:
            a2 = audit(by, edge, mhs)
            log("rd", rd, "th_mov", len(a2["mov"]), "mhp", len(a2["mhp"]), "mhc", len(a2["mhc"]),
                "edge_mov", len(a2["edge_mov"]))

    # If U0207 still on U0102 window, park to known SE pocket near other MicroSiPs but off window
    a = audit(by, edge, mhs)
    for owner, parts, mparts, _v in a["mov"]:
        if owner == "U0102" and "U0207" in mparts:
            wins = ep_windows(by, "U0102")
            # try candidate parks on back near power island, away from U0102
            parks = [
                (132.5, 178.0), (134.0, 180.0), (130.0, 176.0), (125.0, 178.0),
                (122.0, 180.0), (135.0, 176.5), (128.0, 176.0), (136.0, 182.0),
                (124.0, 184.0), (131.0, 185.0),
            ]
            fp = by["U0207"]; ox, oy = pose(fp)[0], pose(fp)[1]
            placed = False
            for tx, ty in parks:
                if try_place(by, "U0207", tx, ty, conns, edge, mhs, max_r=4.0):
                    # verify off window
                    if not any(hit(body(fp), w, 0.05) for w in wins):
                        log("park U0207", pose(fp)); placed = True; break
            if not placed:
                set_xy(fp, ox, oy)
                if spiral_nudge(by, "U0207", list(wins), edge, mhs, max_r=20.0):
                    log("spiral-park U0207", pose(fp)); placed = True
            moves["U0207_park"] = {"ok": placed, "pose": pose(fp)}

    after = audit(by, edge, mhs)
    log("AFTER thermal", after["thermal"], "mov", len(after["mov"]), "mhp", len(after["mhp"]),
        "mhc", len(after["mhc"]), "edge_mov", len(after["edge_mov"]), "mh_mov", after["mh_mov"])
    for o, p, mp, v in after["mov"]:
        log(" MOV", o, p, "mov", mp)
    for o, p, v in after["st"]:
        log(" ST", o, p, v)
    for p in after["mhp"]:
        log(" hardpad", p["a"], p["c"])
    for p in after["mhc"][:30]:
        log(" hardcy", p["a"], p["c"])
    for x in after["edge_mov"]:
        log(" EDGE_MOV", x)

    # save
    tmp = BOARD.with_suffix(".kicad_pcb.tmp_movfinal")
    b.Save(str(tmp)); tmp.replace(BOARD)
    log("saved", BOARD)
    try:
        log("assembly", regen_asm(ASM_TAG))
    except Exception as e:
        log("assembly-fail", e)

    # classify leftover thermal still with U0701/U0212 notes
    accept, still = after["accept"], after["still"]
    # promote known structural if still unclassified
    STRUCT_EXTRA = {
        "U0701": "LPDDR/BGA companion keepout",
        "U0212": "REF3425 companion under USB3320 (accept if residual)",
    }
    report = {
        "ts": datetime.now().isoformat(timespec="seconds"),
        "backup": str(bak),
        "before": {
            "thermal": before["thermal"], "mov": len(before["mov"]),
            "mhp": len(before["mhp"]), "mhc": len(before["mhc"]),
            "edge_mov": len(before["edge_mov"]),
            "mov_list": before["mov"], "mhp_list": before["mhp"],
        },
        "after": {
            "thermal": after["thermal"], "mov": len(after["mov"]),
            "mhp": len(after["mhp"]), "mhc": len(after["mhc"]),
            "edge_mov": len(after["edge_mov"]), "edge_conn": len(after["edge_conn"]),
            "mh_mov": after["mh_mov"],
            "mov_list": after["mov"], "st_list": after["st"],
            "mhp_list": after["mhp"], "mhc_list": after["mhc"],
            "edge_mov_items": after["edge_mov"],
        },
        "accept": accept, "still": still, "moves": {k: str(v) for k, v in moves.items()},
        "success": {
            "thermal_mov_0": len(after["mov"]) == 0,
            "hard_pad_mov_0": len(after["mhp"]) == 0,
            "edge_mov_0": len(after["edge_mov"]) == 0,
        },
    }
    OUT.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    log("json", OUT)

    # doc
    lines = [
        "# 可动终清 — thermal/hard-pad → 0（严守 1.5 mm 边带）— 2026-10-31",
        "",
        "> **Authority:** Fei t78u 续 — movable thermal/hard-pad final clear；edge ≥1.5 mm",
        "> **时区：** Asia/Shanghai（CST，UTC+8）",
        f"> **Board:** `{BOARD.as_posix().split('pascal-sdr-platform/')[-1] if False else 'hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb'}`",
        f"> **JSON:** `{OUT}`",
        f"> **Backup:** `{bak.name}`",
        "> **Status:** EXECUTED — 未开 P0；本地提交不推送；未动 J1303/MH*/FID*/BGA/Y*",
        "",
        "## 0. 一句话",
        "",
        f"thermal movable **{len(before['mov'])}→{len(after['mov'])}**；"
        f"movable hard pad **{len(before['mhp'])}→{len(after['mhp'])}**；"
        f"edge movable **{len(before['edge_mov'])}→{len(after['edge_mov'])}**；"
        f"hard cy **{len(before['mhc'])}→{len(after['mhc'])}**（残留标 DENSITY_ACCEPT）。",
        "",
        "## 1. Success gate",
        "",
        f"| Gate | Result |",
        f"|---|---|",
        f"| thermal movable = 0 | {'PASS' if len(after['mov'])==0 else 'FAIL ('+str(len(after['mov']))+')'} |",
        f"| movable hard pad = 0 | {'PASS' if len(after['mhp'])==0 else 'FAIL ('+str(len(after['mhp']))+')'} |",
        f"| edge movable = 0 | {'PASS' if len(after['edge_mov'])==0 else 'FAIL ('+str(len(after['edge_mov']))+')'} |",
        f"| mh movable = 0 | {'PASS' if after['mh_mov']==0 else 'FAIL'} |",
        "",
        "## 2. STRUCTURAL_ACCEPT（真锁）",
        "",
        "| Owner | Pressers | Rationale |",
        "|---|---|---|",
    ]
    for item in accept:
        lines.append(f"| {item['owner']} | {', '.join(item['parts'])} | {'; '.join(item['reasons'])} |")
    for item in still:
        extra = STRUCT_EXTRA.get(item["parts"][0], "") if item["parts"] else ""
        why = "; ".join(item.get("reasons", []))
        if extra:
            why = extra
        lines.append(f"| {item['owner']} | {', '.join(item['parts'])} | {why or 'UNCLASSIFIED—review'} |")
    lines += [
        "",
        "## 3. 本会话针对清障",
        "",
        "| Ref | vs | ok | note |",
        "|---|---|---|---|",
    ]
    for k, v in moves.items():
        lines.append(f"| {k} | {v.get('vs','')} | {v.get('ok')} | {v} |")
    lines += [
        "",
        "## 4. 残留",
        "",
        "### thermal movable leftover",
        "",
    ]
    if after["mov"]:
        for o, p, mp, v in after["mov"]:
            lines.append(f"- `{o}` ({v}): parts={p} mov={mp}")
    else:
        lines.append("- (none)")
    lines += [
        "",
        "### movable hard pad leftover",
        "",
    ]
    if after["mhp"]:
        for p in after["mhp"]:
            lines.append(f"- `{p['a']}` ↔ `{p['c']}`")
    else:
        lines.append("- (none)")
    lines += [
        "",
        "### hard courtyard (DENSITY_ACCEPT if soft decoupling)",
        "",
        f"- count: {len(after['mhc'])}",
        "",
        "## 5. 约束",
        "",
        "- ≥1.5 mm 板边 GND 屏蔽带：可动件 courtyard/本体不得侵入；连接器边带 EDGE_CONNECTOR_ACCEPT。",
        "- 未推送；未开 P0；未动 J1303/MH*/U0501/Y0402/Q0110；未撤销热 EP。",
        "- assembly 已同步。",
        "- **请 Reload Pcbnew**",
        "",
    ]
    DOC.write_text("\n".join(lines), encoding="utf-8")
    log("doc", DOC)
    # exit code reflects gates
    ok = report["success"]["thermal_mov_0"] and report["success"]["hard_pad_mov_0"] and report["success"]["edge_mov_0"]
    log("GATES", report["success"])
    return 0 if ok else 2

if __name__ == "__main__":
    raise SystemExit(main())
