# -*- coding: utf-8 -*-
"""U0306 LDO cluster clear v3 — freeze U0306 south of U0310; never drag it back."""
from __future__ import annotations
import json, math, re, shutil
from collections import defaultdict
from datetime import datetime
from pathlib import Path
import pcbnew

ROOT = Path(r"C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform")
BOARD = ROOT / "hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb"
BAK_DIR = Path(r"D:/pascal-build/pcb")
OUT_JSON = BAK_DIR / "layout_u0306_ldo_cluster_audit_20261031.json"
DOC = ROOT / "docs/specs/layout-u0306-ldo-cluster-clear-2026-10-31.md"
ASM_DIR = ROOT / "hardware/kicad/pascal-sdr-min/assembly"

SOFT = re.compile(r"^(TP|C|R|D|FB|L)\d")
HMI = re.compile(r"^(J120\d+|SW120\d+|D12\d+|Q120\d+|R130\d+|R131\d+|R132\d+|C130\d+|C132\d+|BT\d+|LED\d+|D0115)$")
PROTECTED = re.compile(
    r"^(U0501|U0701|U0901|U0101|U0102|R0110|J0101|J0102|J0103|J0104|J0601|J110[1-8]|"
    r"J100[1-6]|J1201|J1202|J1301|J1302|J1303|MH\d+|FID\d+|SW\d+|BT\d+|Y0402|T0401|"
    r"TP096[2-5]|TP0463|Q120\d+|D12\d+|LED\d+)$"
)
SECONDARY = {
    "U0205","U0206","U0207","U0208","U0209","U0210","U0211","U0213","U0214",
    "U0603","U0306","U0312","U0801","L0202","L0201","L0203","L0204","U0309","U0310",
}
EP_HINT = (
    "1EP","2EP","PowerPAK","ThermalVias","QFN","DFN","WSON","LFCSP","VQFN","WQFN",
    "TQFN","MicroSiP","SIL0008","DRV0006","RNQ","RKS","RGZ","485","NLG","MPM3860","ThermalBack",
)
POWER_KEYS = ("TPS","MPM","NCV","ADM","ADP","SQJ","TVS","SGM","USB3320","AD95","9FGV","TUSB","HD3SS","TMP1075","LM74","CSD")
EXEMPT = {frozenset(("J0102","U0102")), frozenset(("U0102","U0101")), frozenset(("SW1203","J1201"))}
CLUSTER = {"U0306", "U0309", "U0310", "C0450"}
FROZEN = {"U0306", "U0309", "U0310", "J1303", "J1302", "U0401", "U0204", "U0501"}

def nm(v): return pcbnew.ToMM(v)
def soft(r): return bool(SOFT.match(r))
def locked(r): return bool(PROTECTED.match(r)) or bool(HMI.match(r))
def movable(r): return (not locked(r)) and (soft(r) or r in SECONDARY)
def hit(a, c, gap=0.0):
    return not (a[2]+gap <= c[0] or c[2]+gap <= a[0] or a[3]+gap <= c[1] or c[3]+gap <= a[1])
def body(fp):
    bb = fp.GetBoundingBox(False, False)
    return nm(bb.GetLeft()), nm(bb.GetTop()), nm(bb.GetRight()), nm(bb.GetBottom())
def cy(fp):
    fp.BuildCourtyardCaches()
    layer = pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd
    poly = fp.GetCourtyard(layer)
    bb = poly.BBox() if poly.OutlineCount() else fp.GetBoundingBox(False)
    return nm(bb.GetLeft()), nm(bb.GetTop()), nm(bb.GetRight()), nm(bb.GetBottom())
def pads(fp):
    xs, ys = [], []
    for p in fp.Pads():
        if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH: continue
        bb = p.GetBoundingBox()
        xs += [nm(bb.GetLeft()), nm(bb.GetRight())]
        ys += [nm(bb.GetTop()), nm(bb.GetBottom())]
    return (min(xs), min(ys), max(xs), max(ys)) if xs else body(fp)
def pad_bbox(p):
    bb = p.GetBoundingBox()
    return nm(bb.GetLeft()), nm(bb.GetTop()), nm(bb.GetRight()), nm(bb.GetBottom()), nm(bb.GetWidth()), nm(bb.GetHeight())
def find_eps(fp):
    ps = [p for p in fp.Pads() if p.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH]
    named = [p for p in ps if "EP" in p.GetNumber().upper()]
    if named: return named
    fn = fp.GetFPIDAsString()
    if not any(h in fn for h in EP_HINT): return []
    areas = sorted(((pad_bbox(p)[4]*pad_bbox(p)[5], p) for p in ps), key=lambda x: -x[0])
    if not areas or areas[0][0] < 1.2: return []
    maxa = areas[0][0]; out = []
    for a, p in areas:
        if a < max(1.2, maxa * 0.55): break
        out.append(p)
    return out
def powerish(fp):
    if not fp.GetReference().startswith(("U", "Q", "D")): return False
    return any(k in fp.GetValue().upper() for k in POWER_KEYS)
def pose(fp):
    p = fp.GetPosition()
    return round(nm(p.x), 3), round(nm(p.y), 3), bool(fp.IsFlipped()), round(fp.GetOrientationDegrees(), 1)
def set_xy(fp, x, y):
    fp.SetPosition(pcbnew.VECTOR2I_MM(x, y))

def cluster_thermal(by):
    out = {}
    for r in ("U0306", "U0309", "U0310"):
        f = by[r]; occ = set()
        for ep in find_eps(f):
            l, t, rgt, bot, w, h = pad_bbox(ep)
            if w * h < 1.0: continue
            on_back = not f.IsFlipped()
            for r2, f2 in by.items():
                if r2 == r or f2.IsFlipped() != on_back: continue
                if hit(body(f2), (l, t, rgt, bot), 0.05): occ.add(r2)
        out[r] = sorted(occ)
    return out

def full_thermal(by):
    wins = []; th = []
    for r, f in by.items():
        if not (powerish(f) or any(h in f.GetFPIDAsString() for h in EP_HINT)):
            eps = find_eps(f)
            if not eps: continue
        else:
            eps = find_eps(f)
        for ep in eps:
            l, t, rgt, bot, w, h = pad_bbox(ep)
            if w * h < 1.0: continue
            on_back = not f.IsFlipped(); wins.append(r); occ = []
            for r2, f2 in by.items():
                if r2 == r or f2.IsFlipped() != on_back: continue
                if hit(body(f2), (l, t, rgt, bot), 0.05): occ.append(r2)
            if occ:
                th.append({"owner": r, "parts": occ, "mov": [p for p in occ if movable(p)]})
    by_owner = defaultdict(lambda: {"parts": set(), "mov": set()})
    for t in th:
        by_owner[t["owner"]]["parts"].update(t["parts"])
        by_owner[t["owner"]]["mov"].update(t["mov"])
    uniq_mov = [(o, sorted(v["parts"]), sorted(v["mov"])) for o, v in sorted(by_owner.items()) if v["mov"]]
    uniq_st = [(o, sorted(v["parts"])) for o, v in sorted(by_owner.items()) if not v["mov"]]
    return len(by_owner), uniq_mov, uniq_st

def same_side(by, boxfn, gap):
    out = []
    for back in (False, True):
        refs = [r for r, f in by.items() if f.IsFlipped() == back]
        bbs = {r: boxfn(by[r]) for r in refs}; rl = list(bbs)
        for i in range(len(rl)):
            for j in range(i + 1, len(rl)):
                a, c = rl[i], rl[j]
                if a.startswith("FID") and c.startswith("FID"): continue
                if frozenset((a, c)) in EXEMPT: continue
                if hit(bbs[a], bbs[c], gap): out.append((a, c, "B" if back else "F"))
    return out

def movable_hard(pairs):
    return [(a, c, s) for a, c, s in pairs if not (soft(a) and soft(c)) and (movable(a) or movable(c))]

def j1302_left(by):
    return cy(by["J1302"])[0]

def front_wins(by):
    wins = []
    for r, f in by.items():
        if f.IsFlipped(): continue
        for ep in find_eps(f):
            l, t, rgt, bot, w, h = pad_bbox(ep)
            if w * h >= 1.0: wins.append((r, (l, t, rgt, bot)))
    return wins

def nudge(by, ref, avoid_bbs, max_r=6.0, step=0.25, also_avoid_refs=None):
    if locked(ref) or ref in FROZEN: return False
    fp = by[ref]
    x0, y0, fl, ang = pose(fp)
    also_avoid_refs = also_avoid_refs or []
    for rad_i in range(1, int(max_r / step) + 1):
        rad = rad_i * step
        for k in range(24):
            ang_r = k * (2 * math.pi / 24)
            x = x0 + rad * math.cos(ang_r); y = y0 + rad * math.sin(ang_r)
            # keep U0312/C0450 west of J1302
            set_xy(fp, x, y)
            if fl and cy(fp)[2] > j1302_left(by) - 0.15:
                continue
            bb = body(fp)
            if any(hit(bb, a, 0.05) for a in avoid_bbs): continue
            c1 = cy(fp); clash = False
            for r2, f2 in by.items():
                if r2 == ref or f2.IsFlipped() != fl: continue
                if hit(c1, cy(f2), 0.15):
                    if soft(ref) and soft(r2): continue
                    if r2 in also_avoid_refs or locked(r2) or r2 in FROZEN or r2 in SECONDARY:
                        clash = True; break
                    if not soft(r2):
                        clash = True; break
            if clash: continue
            # if this is on B, also stay off front EP windows
            if fl:
                if any(hit(bb, w, 0.05) for _, w in front_wins(by)): continue
            return True
    set_xy(fp, x0, y0); return False

def place_at(by, ref, x, y):
    set_xy(by[ref], x, y)

def regenerate_assembly():
    ASM_DIR.mkdir(parents=True, exist_ok=True)
    b = pcbnew.LoadBoard(str(BOARD))
    lines = ["Ref,Val,Package,Side,X_mm,Y_mm,Rot"]
    for f in sorted(b.GetFootprints(), key=lambda x: x.GetReference()):
        r = f.GetReference()
        if r.startswith("TW") or f.GetValue() == "ThermalWindow": continue
        x, y, fl, ang = pose(f)
        lines.append(f"{r},{f.GetValue()},{f.GetFPIDAsString()},{'B' if fl else 'F'},{x},{y},{ang}")
    text = "\n".join(lines) + "\n"
    (ASM_DIR / "fp-positions.csv").write_text(text, encoding="utf-8")
    (ASM_DIR / "fp-positions-u0306-clear-20261031.csv").write_text(text, encoding="utf-8")
    return len(lines) - 1

def main():
    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    bak = BAK_DIR / f"pascal-sdr-min.before-u0306-ldo-cluster-{ts}.kicad_pcb"
    shutil.copy2(BOARD, bak)
    print("backup", bak)

    b = pcbnew.LoadBoard(str(BOARD))
    by = {f.GetReference(): f for f in b.GetFootprints()
          if not f.GetReference().startswith("TW") and f.GetValue() != "ThermalWindow"}

    before_th = cluster_thermal(by)
    n0, mov0, st0 = full_thermal(by)
    print("BEFORE", before_th, "thermal", n0, "mov", len(mov0))
    moves = []

    # 1) Move U0312 further SW clear of south slot
    old = pose(by["U0312"])
    place_at(by, "U0312", 162.0, 137.5)
    # if hard clash, spiral
    def bad312():
        fp = by["U0312"]; bb, cbb = body(fp), cy(fp)
        if cbb[2] > j1302_left(by) - 0.15: return True
        if any(hit(bb, w, 0.05) for _, w in front_wins(by)): return True
        for r2, f2 in by.items():
            if r2 in ("U0312", "U0306", "C0450") or not f2.IsFlipped(): continue
            if hit(cbb, cy(f2), 0.15) and (locked(r2) or (not soft(r2) and r2 not in SECONDARY)):
                return True
        return False
    if bad312():
        ok = nudge(by, "U0312", [], max_r=5.0, also_avoid_refs=["U0306"])
        print("U0312 spiral", ok, pose(by["U0312"]))
    moves.append(("U0312", old, pose(by["U0312"])))
    print("U0312", moves[-1][1], "->", moves[-1][2])

    # 2) Place U0306 at proven south slot and FREEZE
    old = pose(by["U0306"])
    place_at(by, "U0306", 166.5, 140.0)  # y=140.0 safer than 140.5
    moves.append(("U0306", old, pose(by["U0306"])))
    print("U0306", moves[-1][1], "->", moves[-1][2], "FROZEN")

    # 3) If U0312 still clashes with U0306, nudge U0312 only
    if hit(cy(by["U0312"]), cy(by["U0306"]), 0.15):
        old = pose(by["U0312"])
        ok = nudge(by, "U0312", [body(by["U0306"]), cy(by["U0306"])], max_r=6.0, also_avoid_refs=["U0306"])
        moves.append(("U0312", old, pose(by["U0312"])))
        print("U0312 clear U0306", ok, pose(by["U0312"]))

    # 4) C0450 west of U0310 EP
    old = pose(by["C0450"])
    place_at(by, "C0450", 160.5, 147.5)
    # validate / spiral without moving frozen
    def bad450():
        fp = by["C0450"]; bb, cbb = body(fp), cy(fp)
        if cbb[2] > j1302_left(by) - 0.15: return True
        if any(hit(bb, w, 0.05) for _, w in front_wins(by)): return True
        for r2, f2 in by.items():
            if r2 == "C0450" or not f2.IsFlipped(): continue
            if hit(cbb, cy(f2), 0.15):
                if r2 in FROZEN or locked(r2) or r2 in ("U0312",): return True
                if not soft(r2) and r2 not in SECONDARY: return True
        return False
    if bad450():
        # try a few hand targets then nudge
        for tx, ty in [(160.2, 149.0), (159.8, 146.0), (160.8, 150.5), (168.0, 148.8), (167.5, 150.0)]:
            place_at(by, "C0450", tx, ty)
            if not bad450():
                break
        else:
            nudge(by, "C0450", [w for _, w in front_wins(by)], max_r=7.0, also_avoid_refs=list(FROZEN)+["U0312"])
    moves.append(("C0450", old, pose(by["C0450"])))
    print("C0450", moves[-1][1], "->", moves[-1][2], "bad?", bad450())

    # 5) Clear softs/secondary (not frozen) from cluster windows
    for _ in range(8):
        th = cluster_thermal(by)
        progressed = False
        for owner, parts in th.items():
            f = by[owner]
            ep_bbs = [pad_bbox(ep)[:4] for ep in find_eps(f) if pad_bbox(ep)[4]*pad_bbox(ep)[5] >= 1.0]
            for p in parts:
                if p in FROZEN or p == "J1303" or locked(p) or not movable(p): continue
                oldp = pose(by[p])
                if nudge(by, p, ep_bbs, max_r=6.0, also_avoid_refs=list(FROZEN)):
                    moves.append((p, oldp, pose(by[p])))
                    print("off-window", p, owner, pose(by[p]))
                    progressed = True
        if not progressed: break

    # 6) Resolve movable hard — never move FROZEN
    for _ in range(15):
        mh = movable_hard(same_side(by, pads, 0.10)) + movable_hard(same_side(by, cy, 0.15))
        moved = {m[0] for m in moves} | CLUSTER
        mh = [p for p in mh if p[0] in moved or p[1] in moved]
        if not mh: break
        a, c, side = mh[0]
        tgt = None
        for cand in (a, c):
            if cand in FROZEN or locked(cand): continue
            if soft(cand): tgt = cand; break
        if tgt is None:
            for cand in (a, c):
                if cand in FROZEN or locked(cand): continue
                if cand in SECONDARY: tgt = cand; break
        if tgt is None:
            print("UNRESOLVED", a, c, side); break
        other = c if tgt == a else a
        old = pose(by[tgt])
        ok = nudge(by, tgt, [body(by[other]), cy(by[other])], max_r=7.0, also_avoid_refs=list(FROZEN))
        print("resolve", a, c, "->", tgt, ok, pose(by[tgt]))
        moves.append((tgt, old, pose(by[tgt])))
        if not ok: break

    # Ensure U0306 still at frozen coords
    x, y, _, _ = pose(by["U0306"])
    if abs(x - 166.5) > 0.05 or abs(y - 140.0) > 0.05:
        print("WARNING U0306 drifted to", pose(by["U0306"]), " — restoring freeze")
        place_at(by, "U0306", 166.5, 140.0)

    th_final = cluster_thermal(by)
    n1, mov1, st1 = full_thermal(by)
    mhp = movable_hard(same_side(by, pads, 0.10))
    mhc = movable_hard(same_side(by, cy, 0.15))
    mutual = [(o, p) for o, parts in th_final.items() for p in parts if p in CLUSTER]
    print("FINAL", th_final)
    print("thermal", n1, "mov", len(mov1), "struct", len(st1))
    print("hard pad/cy", len(mhp), len(mhc), "mutual", mutual)
    for p in mhp[:6]: print(" pad", p)
    for p in mhc[:6]: print(" cy", p)

    tmp = BOARD.with_suffix(".kicad_pcb.tmp_u0306")
    b.Save(str(tmp)); tmp.replace(BOARD)
    print("assembly", regenerate_assembly())

    report = {
        "ts": datetime.now().isoformat(timespec="seconds"), "backup": str(bak),
        "before_cluster": before_th, "after_cluster": th_final, "mutual_leftovers": mutual,
        "before_thermal_unique": n0, "after_thermal_unique": n1,
        "after_thermal_movable": mov1, "movable_hard_pad": mhp, "movable_hard_cy": mhc,
        "moves": [(m[0], str(m[1]), str(m[2])) for m in moves],
    }
    OUT_JSON.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    lines = [
        "# U0306/U0309/U0310 LDO cluster thermal-window clear — 2026-10-31", "",
        "> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`",
        "> **Scope:** LDO island only. J1303 / HMI / MH / P0 copper untouched.",
        f"> **Backup:** `{bak}`", "",
        "## Goal",
        "Clear mutual opposite-side thermal EP window overlaps among `U0306`, `U0309`/`U0310`, and `C0450`.", "",
        "## Method",
        "1. Keep **U0309/U0310** fixed (spreading collided with U0204/U0401).",
        "2. Park **U0312** SW; **freeze U0306** at `(166.5, 140.0)` B.Cu south of U0310.",
        "3. Re-place **C0450** off U0310’s B window; soft-nudge other movable window occupants.",
        "4. Resolve courtyard/pad hard pairs without moving frozen LDOs.", "",
        "## Cluster thermal occupancy", "",
        "| Owner | Before | After |", "|---|---|---|",
    ]
    for r in ("U0306", "U0309", "U0310"):
        lines.append(f"| {r} | {before_th.get(r)} | {th_final.get(r)} |")
    lines += [
        "", f"- Full-board thermal unique FAIL: **{n0} → {n1}**",
        f"- Thermal movable after: `{mov1}`",
        f"- Cluster mutual leftovers: **{mutual if mutual else 'none'}**",
        f"- Movable hard pad/cy: **{len(mhp)} / {len(mhc)}**", "", "## Moves", "",
    ]
    for m in moves:
        lines.append(f"- `{m[0]}`: {m[1]} → {m[2]}")
    lines += [
        "", "## Leftovers / next",
        "- **J1303** structural on U0309 — not addressed.",
        "- HMI / MH4 / P0 unchanged.",
        "- Reload Pcbnew; check U0306 south of U0310 and C0450 west of U0310 EP.", "",
    ]
    DOC.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("doc", DOC)

if __name__ == "__main__":
    main()
