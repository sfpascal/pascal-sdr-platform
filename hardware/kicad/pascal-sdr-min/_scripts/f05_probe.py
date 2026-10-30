import re, math
from pathlib import Path
from collections import defaultdict

PCB = Path(r"C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform\hardware\kicad\pascal-sdr-min\pascal-sdr-min.kicad_pcb")
text = PCB.read_text(encoding="utf-8", errors="replace")
print("track", text.count("(track "))
print("segment", text.count("(segment"))
print("via", text.count("(via "))

def walk_sexpr_items(text, key):
    """Yield (start,end,block) for top-level-ish (key ... ) by scanning."""
    token = "(" + key + " "
    i = 0
    while True:
        s = text.find(token, i)
        if s < 0:
            return
        d = 0
        j = s
        while j < len(text):
            c = text[j]
            if c == "(":
                d += 1
            elif c == ")":
                d -= 1
                if d == 0:
                    j += 1
                    break
            j += 1
        yield s, j, text[s:j]
        i = j

def parse_fps(text):
    fps = {}
    for s, j, block in walk_sexpr_items(text, "footprint"):
        refm = re.search(r'\(property\s+"Reference"\s+"([^"]+)"', block)
        if not refm:
            continue
        ref = refm.group(1)
        at = None
        rot = 0.0
        # first (at after footprint name line
        am = re.search(r'\n\s*\(at\s+([-0-9.]+)\s+([-0-9.]+)(?:\s+([-0-9.]+))?\)', block)
        if not am:
            continue
        at = (float(am.group(1)), float(am.group(2)))
        rot = float(am.group(3) or 0)
        pads = {}
        for _, _, pb in walk_sexpr_items(block, "pad"):
            pnum_m = re.match(r'\(pad\s+"([^"]+)"', pb)
            if not pnum_m:
                continue
            pnum = pnum_m.group(1)
            pam = re.search(r'\(at\s+([-0-9.]+)\s+([-0-9.]+)(?:\s+([-0-9.]+))?\)', pb)
            nm = re.search(r'\(net\s+"([^"]+)"\)', pb)
            if not pam:
                continue
            lx, ly = float(pam.group(1)), float(pam.group(2))
            rad = math.radians(rot)
            ax = at[0] + lx * math.cos(rad) - ly * math.sin(rad)
            ay = at[1] + lx * math.sin(rad) + ly * math.cos(rad)
            pads[pnum] = {"abs": (ax, ay), "local": (lx, ly), "net": nm.group(1) if nm else None}
        fps[ref] = {"at": at, "rot": rot, "pads": pads, "start": s, "end": j}
    return fps

fps = parse_fps(text)
print("footprints", len(fps))

want_j = set("9 10 11 12 13 14 15 16 17 18 19 26 27".split())
for ref in ["J1201", "U0501", "R1305", "R1307", "R1308", "R1309", "R1310", "R1311", "R1312", "R1313", "R1314", "R1315", "U1201"]:
    fp = fps.get(ref)
    if not fp:
        print("MISSING", ref)
        continue
    print(f"\n{ref} at={fp['at']} rot={fp['rot']} npads={len(fp['pads'])}")
    for p, info in sorted(fp["pads"].items(), key=lambda x: (len(x[0]), x[0])):
        net = info["net"] or ""
        if "LCD" in net or (ref == "J1201" and p in want_j) or ref.startswith("R13"):
            print(f"  pad {p}: abs=({info['abs'][0]:.3f},{info['abs'][1]:.3f}) net={net}")

print("\n=== by net ===")
by_net = defaultdict(list)
for ref, fp in fps.items():
    for p, info in fp["pads"].items():
        net = info["net"]
        if not net:
            continue
        leaf = net.split("/")[-1]
        if leaf.startswith("LCD") or "/LCD." in net:
            by_net[net].append((ref, p, info["abs"]))

for net in sorted(by_net):
    print(net)
    for ref, p, absxy in sorted(by_net[net]):
        print(f"  {ref}.{p} @ ({absxy[0]:.3f},{absxy[1]:.3f})")

# vias on LCD
print("\n=== vias on LCD ===")
via_lcd = defaultdict(list)
for _, _, vb in walk_sexpr_items(text, "via"):
    nm = re.search(r'\(net\s+"([^"]+)"\)', vb)
    am = re.search(r'\(at\s+([-0-9.]+)\s+([-0-9.]+)\)', vb)
    if not nm or not am:
        continue
    net = nm.group(1)
    if "LCD" in net:
        via_lcd[net].append((float(am.group(1)), float(am.group(2))))
for net, pts in sorted(via_lcd.items()):
    print(net, pts[:8], "count", len(pts))
if not via_lcd:
    print("(none)")
