import re, math
from pathlib import Path
from collections import defaultdict

PCB = Path(r"C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform\hardware\kicad\pascal-sdr-min\pascal-sdr-min.kicad_pcb")
text = PCB.read_text(encoding="utf-8", errors="replace")

# occupancy: footprints whose center in corridor box
# corridor: x 149..170, y 154..188 (between SoC SE and J1201 N of courtyard)

def walk(text, key):
    token = "(" + key + " "
    i = 0
    while True:
        s = text.find(token, i)
        if s < 0:
            return
        d=0; j=s
        while j < len(text):
            if text[j]=="(": d+=1
            elif text[j]==")":
                d-=1
                if d==0:
                    j+=1; break
            j+=1
        yield s,j,text[s:j]
        i=j

occ=[]
for s,j,block in walk(text, "footprint"):
    refm=re.search(r'\(property\s+"Reference"\s+"([^"]+)"', block)
    am=re.search(r'\n\s*\(at\s+([-0-9.]+)\s+([-0-9.]+)(?:\s+([-0-9.]+))?\)', block)
    if not refm or not am: continue
    x,y=float(am.group(1)),float(am.group(2))
    if 149 <= x <= 170 and 154 <= y <= 188:
        occ.append((refm.group(1), x, y, float(am.group(3) or 0)))
print("footprints in corridor", len(occ))
for r,x,y,rot in sorted(occ, key=lambda t:(t[2],t[1])):
    print(f"  {r:10} ({x:.2f},{y:.2f}) r={rot}")

# board setup min track
for pat in [r'\(min_trace_width\s+([-0-9.]+)\)', r'\(custom_track_width\s+([-0-9.]+)\)', r'track_width']:
    ms=re.findall(pat, text)
    print(pat, ms[:15])

# netclass Default
idx=text.find('(net_class "Default"')
if idx<0:
    idx=text.find("(netclass")
print("netclass idx", idx)
print(text[idx:idx+800] if idx>=0 else "none")

# sample via sexpr for format
m=re.search(r'\(via\s*\(at\s+[-0-9.]+\s+[-0-9.]+\)[\s\S]{0,400}?\)\n\t\)', text)
print("\nVIA SAMPLE:\n", m.group(0)[:400] if m else "none")
