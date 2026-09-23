"""Deep measurements on the imported ADRV9009-W/PCBZ board (KiCad 10 + Allegro plugin)."""
import os, sys, math, collections
import wx
wx.DisableAsserts()
app = wx.App(False)
import pcbnew

SRC = r"C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform\hardware\imports\ADRV9009_Design_File_Package\Talise Design package\ADRV9009\ADRV9009-W_Layout_RevB.brd"
brd = pcbnew.LoadBoard(SRC, pcbnew.PCB_IO_MGR.ALLEGRO)
mm = pcbnew.ToMM

tracks = list(brd.GetTracks())
segs = [t for t in tracks if t.Type() == pcbnew.PCB_TRACE_T]
vias = [t for t in tracks if t.Type() == pcbnew.PCB_VIA_T]
fps = {f.GetReference(): f for f in brd.GetFootprints()}

print("=" * 84)
print("PER-LAYER TRACK WIDTH / LENGTH")
print("=" * 84)
per_layer = collections.defaultdict(lambda: [0, 0.0, collections.Counter()])
for s in segs:
    ln = brd.GetLayerName(s.GetLayer())
    e = per_layer[ln]
    e[0] += 1
    e[1] += mm(s.GetLength())
    e[2][round(mm(s.GetWidth()) / 0.0254, 1)] += 1
for ln in sorted(per_layer, key=lambda k: -per_layer[k][1]):
    n, L, w = per_layer[ln]
    top = " ".join(f"{k:g}mil:{v}" for k, v in w.most_common(5))
    print(f"{ln:18s} segs={n:6d}  total={L/1000:7.3f} m   {top}")

print("\n" + "=" * 84)
print("RF NETS: width / length / layers")
print("=" * 84)
rf_keys = ("RX1_BAL", "RX2_BAL", "ORX1_BAL", "ORX2_BAL", "TX1_BAL", "TX2_BAL", "RFO_")
byname = collections.defaultdict(lambda: [0.0, collections.Counter(), collections.Counter()])
for s in segs:
    nm = s.GetNetname()
    if any(k in nm for k in rf_keys):
        e = byname[nm]
        e[0] += mm(s.GetLength())
        e[1][round(mm(s.GetWidth()) / 0.0254, 1)] += 1
        e[2][brd.GetLayerName(s.GetLayer())] += 1
for nm in sorted(byname):
    L, w, lay = byname[nm]
    print(f"{nm:14s} len={L:7.2f} mm  widths={dict(w)}  layers={dict(lay)}")

print("\n" + "=" * 84)
print("BALUN -> ADRV9009 BALL DISTANCE (center to center)")
print("=" * 84)
u = fps.get("U101")
if u:
    ball = {}
    for p in u.Pads():
        ball[p.GetPadName()] = p.GetCenter()
    pairs = [("T201", "RX1", ["A9", "A10"]), ("T202", "RX2", ["A5", "A6"]),
             ("T205", "ORX1", ["A12", "A13"]), ("T207", "ORX2", ["A2", "A3"]),
             ("T302", "TX1", ["H14", "J14"]), ("T303", "TX2", ["J1", "H1"])]
    for ref, label, balls in pairs:
        f = fps.get(ref)
        if not f:
            continue
        c = f.GetPosition()
        ds = []
        for b in balls:
            if b in ball:
                p = ball[b]
                ds.append(math.hypot(mm(p.x - c.x), mm(p.y - c.y)))
        if ds:
            print(f"{ref:6s} ({label:5s}) balun center -> balls {balls}: "
                  + ", ".join(f"{d:.2f} mm" for d in ds))

print("\n" + "=" * 84)
print("U101 FANOUT: vias inside / near the BGA")
print("=" * 84)
if u:
    bb = u.GetBoundingBox()
    inside = 0
    drills = collections.Counter()
    for v in vias:
        p = v.GetPosition()
        if bb.Contains(p):
            inside += 1
            drills[round(mm(v.GetDrill()) / 0.0254, 1)] += 1
    w_mm, h_mm = mm(bb.GetWidth()), mm(bb.GetHeight())
    print(f"U101 bbox {w_mm:.2f} x {h_mm:.2f} mm  ({w_mm*h_mm:.0f} mm2)")
    print(f"vias inside bbox: {inside}   drills(mil): {dict(drills)}")
    print(f"via density: {inside/(w_mm*h_mm):.2f} per mm2")

print("\n" + "=" * 84)
print("ZONES (copper pours) per layer")
print("=" * 84)
zl = collections.Counter()
for z in brd.Zones():
    zl[brd.GetLayerName(z.GetLayer())] += 1
for ln, n in zl.most_common():
    print(f"   {ln:18s} {n}")
