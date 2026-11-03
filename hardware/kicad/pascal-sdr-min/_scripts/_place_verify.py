import re, math
from pathlib import Path
ly2 = Path(r'C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform\hardware\kicad\pascal-sdr-min\pascal-sdr-min-layout2.kicad_pcb')
text = ly2.read_text(encoding='utf-8', errors='replace')
# paren balance
print('paren balance', text.count('(')-text.count(')'))
print('size', len(text))
refs_want = ['U0501','U0701','U0901']+[f'U01{i:02d}' for i in range(1,3)]+[f'U02{i:02d}' for i in (1,3,4,5,6,7,8,9,10,11)]+[f'U03{i:02d}' for i in range(1,13)]

def parse():
    fps=[]; i=0
    while True:
        m=re.search(r'\(footprint\s+"([^"]+)"', text[i:])
        if not m: break
        start=i+m.start(); depth=0; j=start
        while j<len(text):
            if text[j]=='(': depth+=1
            elif text[j]==')':
                depth-=1
                if depth==0: j+=1; break
            j+=1
        block=text[start:j]; i=j
        rm=re.search(r'\(property\s+"Reference"\s+"([^"]+)"', block)
        if not rm: continue
        ref=rm.group(1)
        am=re.search(r'\(at\s+([-\d.]+)\s+([-\d.]+)(?:\s+([-\d.]+))?\)', block)
        x,y,r=float(am.group(1)),float(am.group(2)),float(am.group(3) or 0)
        layer=re.search(r'\(layer\s+"([^"]+)"\)', block).group(1)
        side='B' if 'B.Cu' in layer else 'F'
        # courtyard
        xs=[]; ys=[]
        for mm in re.finditer(r'\(fp_(?:line|rect)\b', block):
            frag=block[mm.start():mm.start()+400]
            if 'CrtYd' not in frag: continue
            for p in re.finditer(r'\((?:start|end)\s+([-\d.]+)\s+([-\d.]+)\)', frag):
                xs.append(float(p.group(1))); ys.append(float(p.group(2)))
        pts=[]
        for lx,ly in zip(xs,ys):
            rad=math.radians(r)
            pts.append((x+lx*math.cos(rad)-ly*math.sin(rad), x*0+y+lx*math.sin(rad)+ly*math.cos(rad)))
        if pts:
            bb=(min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts))
        else:
            bb=(x-2,y-2,x+2,y+2)
        fps.append(dict(ref=ref,x=x,y=y,r=r,side=side,bb=bb))
    return fps
fps=parse()
print('total fps', len(fps))
EDGE=(64.0,100.5,146.0,196.5); G=1.5
core=['U0501','U0701','U0901']
pwr=[r for r in sorted({f['ref'] for f in fps}) if re.match(r'U0[123]\d\d', r)]
print('\nCORE+PWR table:')
for ref in core+pwr:
    e=next(f for f in fps if f['ref']==ref)
    print(f"{e['ref']:6s} {e['x']:8.3f} {e['y']:8.3f} r={e['r']:7.1f} {e['side']}")

def overlaps(a,b):
    return not (a[2]<=b[0] or b[2]<=a[0] or a[3]<=b[1] or b[3]<=a[1])

print('\nSame-side courtyard overlaps (excl FID):')
hits=0
for i,a in enumerate(fps):
    if a['ref'].startswith('FID'): continue
    for b in fps[i+1:]:
        if b['ref'].startswith('FID'): continue
        if a['side']!=b['side']: continue
        if overlaps(a['bb'], b['bb']):
            # ignore tiny soft if same cluster intentional? report all
            print(f"  {a['ref']} <-> {b['ref']} side={a['side']}")
            hits+=1
print('hit count', hits)

print('\nEdge gasket violations for new ICs:')
for e in fps:
    if not re.match(r'U0[12357]\d\d|U0901', e['ref']): continue
    bx0,by0,bx1,by1=e['bb']
    bad=[]
    if bx0 < EDGE[0]+G: bad.append('L')
    if bx1 > EDGE[2]-G: bad.append('R')
    if by0 < EDGE[1]+G: bad.append('T')
    if by1 > EDGE[3]-G: bad.append('B')
    if bad:
        print(e['ref'], bad, e['bb'])
print('edge check done')

# USB/GPPO at unchanged
for ref in ['J0101','J0102','J1001','J1102']:
    e=next(f for f in fps if f['ref']==ref)
    print(f'lockcheck {ref} ({e["x"]:.3f},{e["y"]:.3f}) r={e["r"]}')
