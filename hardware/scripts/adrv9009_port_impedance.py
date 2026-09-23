"""ADRV9009 packaged-port impedance (s1p) analysis + IBIS-AMI package inventory."""
import os, cmath, zipfile, glob

BASE = r"C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform\hardware\imports\ADRV9009_Design_File_Package\Talise Design package"
SP = os.path.join(BASE, "s-parameters")
AMI = os.path.join(BASE, "IBIS AMI")

TARGETS = [75e6, 500e6, 1e9, 1.8e9, 2.4e9, 3e9, 4e9, 5e9, 6e9]


def read_s1p(path):
    zref = 50.0
    pts = []
    for line in open(path, errors="ignore"):
        s = line.strip()
        if not s or s.startswith("!"):
            continue
        if s.startswith("#"):
            toks = s.split()
            if "R" in toks:
                zref = float(toks[toks.index("R") + 1])
            continue
        p = s.split()
        if len(p) >= 3:
            f, mag, ang = float(p[0]), float(p[1]), float(p[2])
            pts.append((f, mag * cmath.exp(1j * cmath.pi * ang / 180.0)))
    return zref, pts


def nearest(pts, f):
    return min(pts, key=lambda p: abs(p[0] - f))


print("=" * 86)
print("ADRV9009 PACKAGED PORT IMPEDANCE (differential, series-equivalent, at ball pad plane)")
print("=" * 86)

for name in ("RX", "ORX", "TX"):
    path = os.path.join(SP, f"{name}_Z_Packaged_Model.s1p")
    zref, pts = read_s1p(path)
    f0, f1 = pts[0][0], pts[-1][0]
    print(f"\n--- {name}  (Zref={zref:g} ohm, {len(pts)} points, {f0/1e6:.0f} MHz .. {f1/1e9:.2f} GHz) ---")
    print(f"{'freq':>10} {'|S11|':>7} {'Zdiff (R + jX)':>22} {'|Z|':>8}  {'等效元件':>18}")
    for ft in TARGETS:
        f, s = nearest(pts, ft)
        if abs(f - ft) / ft > 0.25:
            continue
        z = zref * (1 + s) / (1 - s)
        r, x = z.real, z.imag
        if x < 0:
            c = -1.0 / (2 * cmath.pi.real * f * x)
            eq = f"C_s {c*1e12:6.2f} pF"
        else:
            l = x / (2 * cmath.pi.real * f)
            eq = f"L_s {l*1e9:6.2f} nH"
        print(f"{f/1e6:9.1f}M {abs(s):7.4f} {r:10.2f} + j{x:9.2f} {abs(z):8.2f}  {eq:>18}")

print("\n说明：Zref 取文件头 `R 50`，Z = Zref·(1+S11)/(1-S11)，结果即 ADI 标注的")
print("      『Series Equivalent Differential Z』，参考面在 **焊球焊盘**（不含板上走线）。")

print("\n" + "=" * 86)
print("IBIS-AMI 包内容")
print("=" * 86)
for z in sorted(glob.glob(os.path.join(AMI, "*.zip"))):
    print(f"\n{os.path.basename(z)}  ({os.path.getsize(z):,} bytes)")
    with zipfile.ZipFile(z) as zf:
        for n in zf.namelist():
            info = zf.getinfo(n)
            if info.is_dir():
                continue
            print(f"   {info.file_size:10,}  {n}")
