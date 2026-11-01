"""给 PCB 上的封装实例补 3D 模型路径（PCB 里每个封装都存了一份模型字段，改库不会自动同步）。

  pascal: 封装   照 lib/pascal.pretty 里同名封装的 model 行（gen_pascal_lib.py 生成）
  官方封装       SUBST 里有的换成同体官方模型；其余本机缺模型的指向 lib/pascal.3dshapes/<封装名>.step
                 （gen_box_step.py BOXES 生成的方块）

改库或方块后先跑 gen_pascal_lib.py → gen_box_step.py → gen_pascal_lib.py，再跑本脚本。
用法（KiCad 自带 python）：
  "D:\\Program Files\\KiCad\\10.0\\bin\\python.exe" hardware/kicad/tools/pcb_3d.py [--dry-run]
"""
from __future__ import annotations

import os
import re
import sys

import pcbnew

import floorplan_pcb as fpl

LIB = os.path.abspath(os.path.join(fpl.KDIR, "lib"))
PASCAL_FP = os.path.join(LIB, "pascal.pretty")
BOX_DIR = os.path.join(LIB, "pascal.3dshapes")
BOX_PATH = "${KIPRJMOD}/../lib/pascal.3dshapes/"
STOCK3D = "${KICAD10_3DMODEL_DIR}/"
KICAD_3D = os.environ.get("KICAD10_3DMODEL_DIR", r"D:\Program Files\KiCad\10.0\share\kicad\3dmodels")

# 官方库里没有本封装的模型，但有同体（尺寸 / 引脚数一致）的官方模型
SUBST = {
    "Package_DFN_QFN:QFN-48-1EP_7x7mm_P0.5mm_EP5.6x5.6mm":
        "Package_DFN_QFN.3dshapes/QFN-48-1EP_7x7mm_P0.5mm_EP5.15x5.15mm.step",
    "Package_DFN_QFN:Texas_REF0038A_WQFN-38-2EP_6x4mm_P0.4":
        "Package_DFN_QFN.3dshapes/Texas_RNQ0040A_WQFN-40-1EP_6x4mm_P0.4mm_EP4.7x2.7mm.step",
    "Package_SON:Texas_DSG0008A_WSON-8-1EP_2x2mm_P0.5mm_EP0.9x1.6mm_ThermalVias":
        "Package_SON.3dshapes/WSON-8-1EP_2x2mm_P0.5mm_EP0.9x1.6mm.step",
    "Package_DFN_QFN:DFN-8-1EP_3x3mm_P0.5mm_EP1.65x2.38mm":
        "Package_DFN_QFN.3dshapes/DFN-8-1EP_3x3mm_P0.5mm_EP1.66x2.38mm.step",
    "Package_DFN_QFN:VQFN-16-1EP_3x3mm_P0.5mm_EP1.6x1.6mm":
        "Package_DFN_QFN.3dshapes/WQFN-16-1EP_3x3mm_P0.5mm_EP1.6x1.6mm.step",
}

# 线缆夹具 / 测试点类封装，没有实体
SKIP = re.compile(r"(TestPoint|MountingHole|Fiducial):|Tag-Connect|TestPoint_Pad")

MODEL_RE = re.compile(r'\(model\s+"([^"]*)"\s*\(offset\s*\(xyz\s+([^)]*)\)\s*\)\s*\(scale\s*\(xyz\s+([^)]*)\)\s*\)\s*'
                      r'\(rotate\s*\(xyz\s+([^)]*)\)\s*\)')


def local(path):
    return path.replace("${KICAD10_3DMODEL_DIR}", KICAD_3D).replace("${KIPRJMOD}", fpl.PRJ)


def lib_models(name):
    p = os.path.join(PASCAL_FP, name + ".kicad_mod")
    if not os.path.isfile(p):
        return None
    txt = open(p, encoding="utf-8").read()
    return [(m.group(1),) + tuple(tuple(float(v) for v in m.group(i).split()) for i in (2, 3, 4))
            for m in MODEL_RE.finditer(txt)]


def wanted(f):
    fpid = f.GetFPIDAsString()
    lib, name = fpid.split(":", 1)
    cur = [(m.m_Filename, (m.m_Offset.x, m.m_Offset.y, m.m_Offset.z), (m.m_Scale.x, m.m_Scale.y, m.m_Scale.z),
            (m.m_Rotation.x, m.m_Rotation.y, m.m_Rotation.z)) for m in f.Models()]
    if lib == "pascal":
        want = lib_models(name)
        # TE_M.2 embeds Würth at F.Cu tip Y=+28.25. On B.Cu, pads are stored
        # Y-mirrored (tip at -28.25) but model offsets are applied in that same
        # stored local frame — mirror only the Würth XY offset so the pillar
        # lands on the tip pad. Do NOT mirror TE socket offset (Creo/-90 calibrated).
        if want and f.IsFlipped() and name.startswith("TE_M.2"):
            fixed = []
            for path, off, scale, rot in want:
                if "Wuerth_WA-SMSI_9774025243R" in path.replace("\\", "/"):
                    off = (-off[0], -off[1], off[2])
                fixed.append((path, off, scale, rot))
            want = fixed
        return cur, want
    if fpid in SUBST:
        return cur, [(STOCK3D + SUBST[fpid], (0, 0, 0), (1, 1, 1), (0, 0, 0))]
    if cur and all(os.path.isfile(local(m[0])) for m in cur):
        return cur, cur
    if os.path.isfile(os.path.join(BOX_DIR, name + ".step")):
        return cur, [(BOX_PATH + name + ".step", (0, 0, 0), (1, 1, 1), (0, 0, 0))]
    return cur, cur


def same(a, b):
    return len(a) == len(b) and all(x[0] == y[0] and all(abs(p - q) < 1e-6 for u, v in zip(x[1:], y[1:])
                                                        for p, q in zip(u, v)) for x, y in zip(a, b))


def main():
    dry = "--dry-run" in sys.argv
    b = pcbnew.LoadBoard(fpl.PCB)
    changed, missing = {}, {}
    for f in b.GetFootprints():
        fpid = f.GetFPIDAsString()
        if SKIP.search(fpid):
            continue
        cur, want = wanted(f)
        if want is None:
            missing.setdefault(fpid, []).append(f.GetReference() + "（库里没有该封装）")
            continue
        if not same(cur, want):
            changed.setdefault(fpid, []).append(f.GetReference())
            if not dry:
                ms = f.Models()
                ms.clear()
                for path, off, scale, rot in want:
                    m = pcbnew.FP_3DMODEL()
                    m.m_Filename = path
                    m.m_Offset = pcbnew.VECTOR3D(*off)
                    m.m_Scale = pcbnew.VECTOR3D(*scale)
                    m.m_Rotation = pcbnew.VECTOR3D(*rot)
                    ms.push_back(m)
        if not want or not all(os.path.isfile(local(m[0])) for m in want):
            missing.setdefault(fpid, []).append(f.GetReference())
    for fpid, refs in sorted(changed.items()):
        print(f"改模型 {fpid}: {', '.join(sorted(refs))}")
    for fpid, refs in sorted(missing.items()):
        print(f"仍缺模型 {fpid}: {', '.join(sorted(refs))}")
    print(f"封装种类 改 {len(changed)}，实例 {sum(map(len, changed.values()))}；仍缺 {len(missing)} 种")
    if changed and not dry:
        pro = os.path.splitext(fpl.PCB)[0] + ".kicad_pro"
        keep = open(pro, "rb").read()
        b.Save(fpl.PCB)
        open(pro, "wb").write(keep)  # pcbnew 存盘会改写 .kicad_pro，保持原样


if __name__ == "__main__":
    main()
