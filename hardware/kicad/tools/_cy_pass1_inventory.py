"""Inventory for CY Pass1 — positions, nets, courtyard collisions (read-only)."""
from __future__ import annotations
import json, re, math
from collections import defaultdict
from pathlib import Path
import pcbnew

ROOT = Path(__file__).resolve().parents[3]
BOARD = ROOT / "hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb"
OUT = Path(r"D:/pascal-build/pcb/cy_pass1_inventory.json")
GAP = 0.15
SOFT = re.compile(r"^(TP|C|R|D|FB)\d")
PROTECTED = re.compile(
    r"^(U0501|U0701|U0901|U0101|U0102|R0110|J0101|J0102|J0103|J0601|J110[1-8]|"
    r"J1201|J1202|J1301|J1302|J1303|MH\d|FID\d+|SW\d+|BT\d+|Y0402|T0401|"
    r"U0[78]\d{2})$"  # LPDDR/related keep preferred
)

def nm(v):
    return pcbnew.ToMM(v)

def box(fp):
    fp.BuildCourtyardCaches()
    layer = pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd
    poly = fp.GetCourtyard(layer)
    bb = poly.BBox() if poly.OutlineCount() else fp.GetBoundingBox(False)
    return nm(bb.GetLeft()), nm(bb.GetTop()), nm(bb.GetRight()), nm(bb.GetBottom())

def hit(a, c, gap=GAP):
    return not (a[2]+gap<=c[0] or c[2]+gap<=a[0] or a[3]+gap<=c[1] or c[3]+gap<=a[1])

b = pcbnew.LoadBoard(str(BOARD))
edge = b.GetBoardEdgesBoundingBox()
limits = (nm(edge.GetLeft()), nm(edge.GetTop()), nm(edge.GetRight()), nm(edge.GetBottom()))
by = {f.GetReference(): f for f in b.GetFootprints()}

def pose(ref):
    f = by[ref]
    p = f.GetPosition()
    return {
        "x": round(nm(p.x), 3),
        "y": round(nm(p.y), 3),
        "rot": round(f.GetOrientationDegrees(), 1),
        "back": bool(f.IsFlipped()),
        "fp": f.GetFPIDAsString(),
    }

# R130x nets
r13 = {}
for ref, f in sorted(by.items()):
    if not re.match(r"^R13\d+", ref):
        continue
    nets = sorted({p.GetNetname() for p in f.Pads() if p.GetNetname()})
    r13[ref] = {**pose(ref), "nets": nets}

hmi = {r: pose(r) for r in ["J1201","J1202"] if r in by}
anchors = {r: pose(r) for r in ["U0501","U0901","U0701","J0601","J1301","J1302","J1303","Y0402","Y0403","Y0404","Y0601"] if r in by}

# courtyard overlaps
boxes = {False: {}, True: {}}
for r, f in by.items():
    boxes[f.IsFlipped()][r] = box(f)

pairs = []
for side in (False, True):
    refs = list(boxes[side].keys())
    for i, a in enumerate(refs):
        for c in refs[i+1:]:
            if hit(boxes[side][a], boxes[side][c]):
                soft_a, soft_c = bool(SOFT.match(a)), bool(SOFT.match(c))
                kind = "soft_soft" if soft_a and soft_c else ("hard_hard" if not soft_a and not soft_c else "hard_soft")
                pairs.append({"a": a, "b": c, "side": "B" if side else "F", "kind": kind,
                              "a_prot": bool(PROTECTED.match(a)), "b_prot": bool(PROTECTED.match(c))})

by_kind = defaultdict(list)
for p in pairs:
    by_kind[p["kind"]].append(p)

# J1201 neighborhood crowding (within 25mm)
j = by["J1201"]
jx, jy = nm(j.GetPosition().x), nm(j.GetPosition().y)
near = []
for r, f in by.items():
    px, py = nm(f.GetPosition().x), nm(f.GetPosition().y)
    d = math.hypot(px-jx, py-jy)
    if d <= 25:
        near.append({"ref": r, "d": round(d,2), **pose(r)})
near.sort(key=lambda x: x["d"])

out = {
    "limits_mm": [round(x,3) for x in limits],
    "hmi": hmi,
    "anchors": anchors,
    "r13xx": r13,
    "courtyard_counts": {k: len(v) for k,v in by_kind.items()},
    "hard_hard": by_kind["hard_hard"][:40],
    "hard_soft_sample": by_kind["hard_soft"][:50],
    "j1201_near25": near[:60],
    "fp_count": len(by),
}
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(out, indent=2), encoding="utf-8")
print(json.dumps({
    "limits": out["limits_mm"],
    "counts": out["courtyard_counts"],
    "r13_n": len(r13),
    "j1201": hmi.get("J1201"),
    "j1202": hmi.get("J1202"),
    "r13_refs": list(r13.keys()),
}, indent=2))
print("wrote", OUT)
