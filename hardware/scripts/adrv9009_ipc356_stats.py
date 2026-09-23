"""Parse the ADRV9009-W/PCBZ Rev B IPC-D-356A netlist for design-relevant stats."""
import re, collections, os

IPC = r"C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform\hardware\imports\ADRV9009_Design_File_Package\Talise Design package\ADRV9009\ADRV9009-W_PCBZ_Gerbers_RevB\08_047210b-ipc356.ipc"

rec = re.compile(
    r"^(?P<code>317|327)(?P<net>.{17})(?P<ref>.{6})-(?P<pin>.{4})(?P<mid>.)\s*"
    r"(?P<body>.*)$"
)
drill = re.compile(r"D(\d{4})")
padxy = re.compile(r"X(\d{4})Y(\d{4})(?:\s|R|$)")
coord = re.compile(r"X([+-]\d+)Y([+-]\d+)")

comp_pads = collections.defaultdict(list)   # refdes -> [(pin, net, padw, padh, x, y)]
via_drills = collections.Counter()
via_nets = collections.Counter()
nets = collections.Counter()

for line in open(IPC, errors="ignore"):
    line = line.rstrip("\n")
    if not line.startswith(("317", "327")):
        continue
    net = line[3:20].strip()
    ref = line[20:26].strip()
    rest = line[26:]
    nets[net] += 1
    if ref == "VIA":
        m = drill.search(rest)
        if m:
            via_drills[int(m.group(1)) / 10.0] += 1
        via_nets[net] += 1
        continue
    pin = ""
    if rest.startswith("-"):
        pin = rest[1:5].strip()
        rest = rest[5:]
    mp = padxy.search(rest)
    mc = coord.search(rest)
    pw = ph = None
    if mp:
        pw, ph = int(mp.group(1)) / 10.0, int(mp.group(2)) / 10.0
    x = y = None
    if mc:
        x, y = int(mc.group(1)) / 10.0, int(mc.group(2)) / 10.0
    comp_pads[ref].append((pin, net, pw, ph, x, y))

print("=" * 78)
print("IPC-356 SUMMARY")
print("=" * 78)
print(f"nets: {len(nets)}   total pad/via records: {sum(nets.values())}")
print(f"components with pads: {len(comp_pads)}")

print("\n--- VIA drill histogram (mil) ---")
for d, n in sorted(via_drills.items()):
    print(f"   {d:5.1f} mil  x{n}")
print(f"   total vias: {sum(via_drills.values())}")

print("\n--- top nets by via count ---")
for net, n in via_nets.most_common(12):
    print(f"   {net:22s} {n}")

# ---- ADRV9009 (U101) ball map ----
u = comp_pads.get("U101", [])
print("\n" + "=" * 78)
print(f"ADRV9009 (U101): {len(u)} balls")
print("=" * 78)
sizes = collections.Counter((p[2], p[3]) for p in u)
for (w, h), n in sizes.items():
    print(f"   pad {w} x {h} mil : {n}")
xs = sorted({p[4] for p in u if p[4] is not None})
ys = sorted({p[5] for p in u if p[5] is not None})
if len(xs) > 1:
    dx = sorted({round(b - a, 1) for a, b in zip(xs, xs[1:])})
    print(f"   X grid span {xs[0]} .. {xs[-1]} mil ({xs[-1]-xs[0]:.1f} mil), steps {dx[:4]}")
if len(ys) > 1:
    dy = sorted({round(b - a, 1) for a, b in zip(ys, ys[1:])})
    print(f"   Y grid span {ys[0]} .. {ys[-1]} mil ({ys[-1]-ys[0]:.1f} mil), steps {dy[:4]}")

rails = collections.Counter()
sig = []
for pin, net, w, h, x, y in u:
    if net.startswith(("VDD", "VSS", "GND", "AGND")) or net in ("VCC",):
        rails[net] += 1
    else:
        sig.append((net, pin))
print("\n--- U101 power/ground balls per rail ---")
for net, n in rails.most_common():
    print(f"   {net:22s} {n}")
print(f"   (power/gnd balls total: {sum(rails.values())}, signal balls: {len(sig)})")

print("\n--- U101 RF / clock / JESD signal balls ---")
pat = re.compile(r"RX|TX|ORX|LO|REF_CLK|SYSREF|SERD|SYNC", re.I)
groups = collections.defaultdict(list)
for net, pin in sig:
    if pat.search(net):
        key = re.sub(r"[0-9]+$", "", net)
        groups[net].append(pin)
for net in sorted(groups):
    print(f"   {net:26s} {','.join(sorted(groups[net]))}")

# ---- RF chain components ----
print("\n" + "=" * 78)
print("RF CHAIN COMPONENTS (baluns / SMA)")
print("=" * 78)
for ref in sorted(comp_pads):
    if re.match(r"^(T\d{3}|J2\d\d|J30\d|J40\d)$", ref):
        pads = comp_pads[ref]
        nets_here = [f"{p[0]}:{p[1]}" for p in pads if p[1]]
        print(f"   {ref:6s} pads={len(pads):2d}  {' | '.join(nets_here[:8])}")
