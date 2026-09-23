"""Measure ADRV9009-W/PCBZ Rev B from released fab data (RS-274X + Excellon).

Handles Allegro output specifics: G54Dnn aperture select, G36/G37 region fills,
%FSLAX55Y55% (5.5 inch) coordinates.
"""
import os, re, glob, collections

GERB = r"C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform\hardware\imports\ADRV9009_Design_File_Package\Talise Design package\ADRV9009\ADRV9009-W_PCBZ_Gerbers_RevB"

AD_SIMPLE = re.compile(r"%ADD(\d+)([CROP]),([0-9.X]+)\*%")
COORD = re.compile(r"(?:X(-?\d+))?(?:Y(-?\d+))?.*?D0([123])$")

LAYERS = ["l1_primary", "l2_gnd", "l3_pwr", "l4_gnd", "l5_sig", "l6_gnd",
          "l7_sig", "l8_sig", "l9_gnd", "l10_sig", "l11_gnd", "l12_pwr",
          "l13_gnd", "l14_secondary"]

SCALE = 1e5  # FSLAX55 -> inches


def parse_art(path):
    txt = open(path, "r", errors="ignore").read()
    aps = {}
    for m in AD_SIMPLE.finditer(txt):
        aps[int(m.group(1))] = (m.group(2), [float(v) for v in m.group(3).split("X")])

    toks = [t.strip() for t in txt.replace("\r", "").replace("\n", "").split("*")]
    cur = None
    region = False
    draws = collections.Counter()      # aperture -> segment count (non-region)
    region_segs = 0
    flashes = collections.Counter()
    xs, ys = [], []
    lastx = lasty = None
    for t in toks:
        if not t:
            continue
        if t.startswith("%"):
            continue
        m = re.match(r"^(?:G54)?D(\d+)$", t)
        if m and int(m.group(1)) > 3:
            cur = int(m.group(1))
            continue
        if "G36" in t:
            region = True
        if "G37" in t:
            region = False
        m = COORD.search(t)
        if m:
            if m.group(1):
                lastx = int(m.group(1))
            if m.group(2):
                lasty = int(m.group(2))
            if lastx is not None:
                xs.append(lastx)
            if lasty is not None:
                ys.append(lasty)
            op = m.group(3)
            if op == "1":
                if region:
                    region_segs += 1
                elif cur:
                    draws[cur] += 1
            elif op == "3" and cur:
                flashes[cur] += 1
    bbox = None
    if xs and ys:
        bbox = (min(xs) / SCALE, min(ys) / SCALE, max(xs) / SCALE, max(ys) / SCALE)
    return aps, draws, flashes, region_segs, bbox


print("=" * 78)
print("ADRV9009-W/PCBZ Rev B  (PCB 08_047210b) — fab data measurements")
print("=" * 78)

board_bbox = None
rows = []
for name in LAYERS:
    p = os.path.join(GERB, name + ".art")
    aps, draws, flashes, regions, bbox = parse_art(p)
    if name == "l1_primary":
        board_bbox = bbox
    widths = collections.Counter()
    for code, n in draws.items():
        if code in aps and aps[code][0] == "C":
            widths[round(aps[code][1][0] * 1000.0, 2)] += n
    rows.append((name, sum(draws.values()), regions, sum(flashes.values()), widths, aps, flashes))

if board_bbox:
    w = (board_bbox[2] - board_bbox[0]); h = (board_bbox[3] - board_bbox[1])
    print(f"\nL1 geometry extent: {w:.3f} x {h:.3f} inch  ({w*25.4:.1f} x {h*25.4:.1f} mm)")

print("\n" + "=" * 78)
print("PER-LAYER TRACE WIDTHS (circle aperture, mil : segment count)")
print("=" * 78)
for name, nd, nr, nf, widths, aps, flashes in rows:
    top = "  ".join(f"{w:g}mil:{n}" for w, n in sorted(widths.items()))
    print(f"\n{name:15s} segs={nd:5d} regionsegs={nr:5d} flashes={nf:5d}")
    print(f"   widths: {top if top else '(none)'}")

print("\n" + "=" * 78)
print("PAD / FLASH APERTURES on L1 and L14 (top 12 by use)")
print("=" * 78)
for name in ("l1_primary", "l14_secondary"):
    for n2, nd, nr, nf, widths, aps, flashes in rows:
        if n2 != name:
            continue
        print(f"\n{name}:")
        for code, cnt in flashes.most_common(12):
            if code in aps:
                shape, vals = aps[code]
                dims = " x ".join(f"{v*1000:g}mil" for v in vals)
                print(f"   D{code:<3d} {shape} {dims:24s} x{cnt}")
            else:
                print(f"   D{code:<3d} (macro)                       x{cnt}")

print("\n" + "=" * 78)
print("DRILLS")
print("=" * 78)
TOOL = re.compile(r"^T(\d+)C([0-9.]+)", re.M)
for f in sorted(glob.glob(os.path.join(GERB, "ncdrill*.drl"))):
    txt = open(f, errors="ignore").read()
    tools = {int(m.group(1)): float(m.group(2)) for m in TOOL.finditer(txt)}
    counts = collections.Counter()
    cur = None
    for line in txt.splitlines():
        line = line.strip()
        m = re.match(r"^T(\d+)$", line)
        if m:
            cur = int(m.group(1))
            continue
        if cur and (line.startswith("X") or line.startswith("Y")):
            counts[cur] += 1
    total = sum(counts.values())
    print(f"\n{os.path.basename(f)}   holes={total}")
    for t in sorted(tools):
        mil = tools[t] * 1000.0
        c = counts.get(t, 0)
        if c:
            print(f"   T{t:02d}  {mil:6.1f} mil  ({mil*0.0254:5.3f} mm)  x{c}")
