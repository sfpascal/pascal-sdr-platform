"""把 PCB 封装重新关联到原理图符号（只改封装的符号路径，不动位置 / 封装 / 网络）。

页内插件会让后续位号顺移（如 04 页电容溢出到 C05xx，把 05 页去耦整体后推），按位号关联会把
已摆好的 BGA 去耦认成别页器件。这里按「焊盘网络集合」认身份，位号只作同等候选里的就近和最后兜底：

  T0 位号相同且网络、值都相同
  T1 网络 + 值 + 封装相同（同前缀，取编号最近）
  T2 网络 + 值相同（只网络相同不认：如 9009 旁 100 nF 会被配到同网的 LDO 22 µF）
  T4 网络已改名：同位号兜底

之后在 KiCad 里按默认（UUID）方式「从原理图更新 PCB」：位号、值、封装、网络随原理图更新，位置保留。
用法（KiCad 自带 python）：
  "D:\\Program Files\\KiCad\\10.0\\bin\\python.exe" hardware/kicad/tools/relink_pcb.py [--dry-run]
"""
from __future__ import annotations

import os
import re
import sys
from collections import defaultdict

import pcbnew

import floorplan_pcb as fpl


def split_ref(r):
    m = re.match(r"([A-Z#]+)(\d*)", r)
    return m.group(1), int(m.group(2) or 0)


def live(n):
    return n and not n.startswith("unconnected")


def main():
    dry = "--dry-run" in sys.argv
    comps, nets = fpl.parse_net(fpl.export_netlist())
    pin_net = {(r, p): n for n, nd in nets.items() for r, p in nd}
    sch = {}
    for c in comps:
        ns = frozenset(n for (r, _), n in pin_net.items() if r == c["ref"] and live(n))
        sch[c["ref"]] = dict(c, nets=ns)
    b = pcbnew.LoadBoard(fpl.PCB)
    pcb = {}
    for f in b.GetFootprints():
        ns = frozenset(p.GetNetname() for p in f.Pads() if live(p.GetNetname()))
        pcb[f.GetReference()] = dict(f=f, nets=ns, val=f.GetValue(), fp=f.GetFPIDAsString())

    link = {}
    free_s = set(sch)
    tiers = defaultdict(list)

    for r in list(pcb):
        s = sch.get(r)
        if s and s["nets"] == pcb[r]["nets"] and s["val"] == pcb[r]["val"]:
            link[r] = r
            free_s.discard(r)
            tiers["T0"].append(r)

    def match(tier, key_p, key_s):
        idx = defaultdict(list)
        for sr in free_s:
            idx[(split_ref(sr)[0], key_s(sch[sr]))].append(sr)
        for pr in sorted(pcb):
            if pr in link or not pcb[pr]["nets"]:
                continue
            pre, num = split_ref(pr)
            cand = [s for s in idx.get((pre, key_p(pcb[pr])), []) if s in free_s]
            if not cand:
                continue
            sr = min(cand, key=lambda s: (abs(split_ref(s)[1] - num), s))
            link[pr] = sr
            free_s.discard(sr)
            tiers[tier].append(f"{pr}→{sr}" if pr != sr else pr)

    match("T1", lambda p: (p["nets"], p["val"], p["fp"]), lambda s: (s["nets"], s["val"], s["fp"]))
    match("T2", lambda p: (p["nets"], p["val"]), lambda s: (s["nets"], s["val"]))
    for pr in sorted(pcb):
        if pr not in link and pr in free_s:
            link[pr] = pr
            free_s.discard(pr)
            tiers["T4"].append(pr)

    changed = 0
    for pr, sr in link.items():
        f = pcb[pr]["f"]
        if f.GetPath().AsString() != sch[sr]["path"]:
            f.SetPath(pcbnew.KIID_PATH(sch[sr]["path"]))
            changed += 1
    gone = sorted(r for r in pcb if r not in link)
    new = sorted(free_s)

    moved = [t for t in tiers["T1"] + tiers["T2"] if "→" in t]
    print(f"T0 {len(tiers['T0'])}  T1 {len(tiers['T1'])}  T2 {len(tiers['T2'])}  "
          f"T4 {len(tiers['T4'])}；改路径 {changed}")
    print(f"位号将变 {len(moved)}：", " ".join(moved))
    print(f"T4（同位号兜底，网络将变）：", " ".join(tiers["T4"]))
    print(f"原理图新增 {len(new)}：", " ".join(new))
    print(f"PCB 将删除 {len(gone)}：", " ".join(gone))
    if not dry and changed:
        pro = os.path.splitext(fpl.PCB)[0] + ".kicad_pro"
        keep = open(pro, "rb").read()
        b.Save(fpl.PCB)
        open(pro, "wb").write(keep)  # pcbnew 存盘会改写 .kicad_pro（网络类 / 叠层），保持原样


if __name__ == "__main__":
    main()
