import re, math
from pathlib import Path

PCB = Path(r"C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform\hardware\kicad\pascal-sdr-min\pascal-sdr-min.kicad_pcb")
text = PCB.read_text(encoding="utf-8", errors="replace")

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

# Footprints near J1201: x 156..172, y 186..198 (around connector)
near=[]
for s,j,block in walk(text, "footprint"):
    refm=re.search(r'\(property\s+"Reference"\s+"([^"]+)"', block)
    am=re.search(r'\n\s*\(at\s+([-0-9.]+)\s+([-0-9.]+)(?:\s+([-0-9.]+))?\)', block)
    if not refm or not am: continue
    x,y=float(am.group(1)),float(am.group(2))
    if 156 <= x <= 175 and 186 <= y <= 200:
        near.append((refm.group(1), x, y, float(am.group(3) or 0)))
print("near J1201 band:")
for r,x,y,rot in sorted(near, key=lambda t:(t[2],t[1])):
    print(f"  {r:10} ({x:.2f},{y:.2f}) r={rot}")

# Far-west misplaced display Rs
print("\nfar west display Rs:")
for ref in ["R1307","R1309","R1313","R1314","R1315"]:
    pass
for s,j,block in walk(text, "footprint"):
    refm=re.search(r'\(property\s+"Reference"\s+"([^"]+)"', block)
    if not refm or refm.group(1) not in ("R1307","R1309","R1313","R1314","R1315","R1308","R1310","R1311","R1312","R1305"):
        continue
    am=re.search(r'\n\s*\(at\s+([-0-9.]+)\s+([-0-9.]+)(?:\s+([-0-9.]+))?\)', block)
    print(refm.group(1), am.groups() if am else None)
