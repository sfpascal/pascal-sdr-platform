import re, math
from pathlib import Path

PCB = Path(r"C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform\hardware\kicad\pascal-sdr-min\pascal-sdr-min.kicad_pcb")
text = PCB.read_text(encoding="utf-8", errors="replace")

# sample via near (148,151)
via_re = re.compile(r'\(via\s*\(at\s+([-0-9.]+)\s+([-0-9.]+)\)([\s\S]*?)(?=\n\t\()')
# simpler
count_near = 0
layers_sample = []
for m in re.finditer(r'\(via\s*\(at\s+([-0-9.]+)\s+([-0-9.]+)\)\s*\(size\s+([-0-9.]+)\)\s*\(drill\s+([-0-9.]+)\)\s*(?:\(layers\s+"([^"]+)"\s+"([^"]+)"\))?\s*(?:\(net\s+"([^"]+)"\))?', text):
    x,y = float(m.group(1)), float(m.group(2))
    if 145 <= x <= 155 and 148 <= y <= 155:
        count_near += 1
        if len(layers_sample) < 5:
            layers_sample.append((x,y,m.group(3),m.group(4),m.group(5),m.group(6),m.group(7)))
print("vias near SoC LCD cluster", count_near)
for s in layers_sample:
    print(" ", s)

# TP0463 style - how probes were added
for name in ["TP0463", "TP0962", "TP0963"]:
    idx = text.find(f'"{name}"')
    print(name, "idx", idx)
    if idx > 0:
        print(text[idx-300:idx+200][:400])
        print("---")

# J1201 courtyard extents in local coords
idx = text.find('(property "Reference" "J1201"')
start = text.rfind("(footprint", 0, idx)
d=0; j=start
while j < len(text):
    if text[j]=="(": d+=1
    elif text[j]==")":
        d-=1
        if d==0:
            j+=1; break
    j+=1
block=text[start:j]
xs=[]; ys=[]
for m in re.finditer(r'\(layer\s+"F\.CrtYd"\)', block):
    # find preceding start/end or pts
    pass
for m in re.finditer(r'\((?:fp_line|fp_rect|fp_poly)[\s\S]*?\(layer\s+"F\.CrtYd"\)', block):
    chunk=m.group(0)
    pts=re.findall(r'([-0-9.]+)\s+([-0-9.]+)', chunk)
    for a,b in pts:
        try:
            xs.append(float(a)); ys.append(float(b))
        except: pass
if xs:
    print("J1201 CrtYd local bbox", min(xs), max(xs), min(ys), max(ys))
else:
    print("no crtyd pts found; silk/fab")
    for layer in ["F.Fab", "F.SilkS"]:
        xs=[]; ys=[]
        for m in re.finditer(r'\((?:fp_line|fp_rect)[\s\S]*?\(layer\s+"%s"\)' % layer, block):
            pts=re.findall(r'\((?:start|end)\s+([-0-9.]+)\s+([-0-9.]+)\)', m.group(0))
            for a,b in pts:
                xs.append(float(a)); ys.append(float(b))
        if xs:
            print(layer, min(xs), max(xs), min(ys), max(ys))

# Default track width from board setup
sw = re.search(r'\(track_width\s+([-0-9.]+)\)', text)
print("default track_width", sw.group(1) if sw else None)
dw = re.findall(r'\(track_width\s+([-0-9.]+)\)', text)
print("track_widths", dw[:10])
