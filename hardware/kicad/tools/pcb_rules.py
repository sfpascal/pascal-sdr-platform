"""写入 JLCH101611Y1-2116 叠层、阻抗 netclass，并把 PCB 上的 LPDDR4 差分网改成 _P/_N。

用法（KiCad 自带 python）：
  "D:\\Program Files\\KiCad\\10.0\\bin\\python.exe" hardware/kicad/tools/pcb_rules.py
"""
from __future__ import annotations

import json
import os
import re
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PRJ = os.path.join(os.path.dirname(HERE), "pascal-sdr-min")
PCB = os.path.join(PRJ, "pascal-sdr-min.kicad_pcb")
PRO = os.path.join(PRJ, "pascal-sdr-min.kicad_pro")

MIL = 0.0254  # mm


def mil(n):
    return round(n * MIL, 4)


# Dk / tanδ：嘉立创阻抗计算器默认占位；板厂回签后按实测改
DK, LT = 4.5, 0.02

# 依据 docs/specs/jlcpcb-fab-reply-2026-09-23.md §2.2 + stackup-impedance-10l §6.2
# F.Cu=L1 … In1=L2 … In8=L9 … B.Cu=L10
STACKUP = f"""\
\t\t(stackup
\t\t\t(layer "F.SilkS" (type "Top Silk Screen"))
\t\t\t(layer "F.Paste" (type "Top Solder Paste"))
\t\t\t(layer "F.Mask" (type "Top Solder Mask") (thickness 0.01))
\t\t\t(layer "F.Cu" (type "copper") (thickness 0.035))
\t\t\t(layer "dielectric 1" (type "prepreg")
\t\t\t\t(thickness 0.112)
\t\t\t\t(material "2116")
\t\t\t\t(epsilon_r {DK})
\t\t\t\t(loss_tangent {LT})
\t\t\t)
\t\t\t(layer "In1.Cu" (type "copper") (thickness 0.03))
\t\t\t(layer "dielectric 2" (type "prepreg")
\t\t\t\t(thickness 0.112)
\t\t\t\t(material "2116")
\t\t\t\t(epsilon_r {DK})
\t\t\t\t(loss_tangent {LT})
\t\t\t)
\t\t\t(layer "In2.Cu" (type "copper") (thickness 0.03))
\t\t\t(layer "dielectric 3" (type "core")
\t\t\t\t(thickness 0.2)
\t\t\t\t(material "S1000-2M")
\t\t\t\t(epsilon_r {DK})
\t\t\t\t(loss_tangent {LT})
\t\t\t)
\t\t\t(layer "In3.Cu" (type "copper") (thickness 0.03))
\t\t\t(layer "dielectric 4" (type "prepreg")
\t\t\t\t(thickness 0.097)
\t\t\t\t(material "2116")
\t\t\t\t(epsilon_r {DK})
\t\t\t\t(loss_tangent {LT})
\t\t\t)
\t\t\t(layer "In4.Cu" (type "copper") (thickness 0.03))
\t\t\t(layer "dielectric 5" (type "core")
\t\t\t\t(thickness 0.2)
\t\t\t\t(material "S1000-2M")
\t\t\t\t(epsilon_r {DK})
\t\t\t\t(loss_tangent {LT})
\t\t\t)
\t\t\t(layer "In5.Cu" (type "copper") (thickness 0.03))
\t\t\t(layer "dielectric 6" (type "prepreg")
\t\t\t\t(thickness 0.097)
\t\t\t\t(material "2116")
\t\t\t\t(epsilon_r {DK})
\t\t\t\t(loss_tangent {LT})
\t\t\t)
\t\t\t(layer "In6.Cu" (type "copper") (thickness 0.03))
\t\t\t(layer "dielectric 7" (type "core")
\t\t\t\t(thickness 0.2)
\t\t\t\t(material "S1000-2M")
\t\t\t\t(epsilon_r {DK})
\t\t\t\t(loss_tangent {LT})
\t\t\t)
\t\t\t(layer "In7.Cu" (type "copper") (thickness 0.03))
\t\t\t(layer "dielectric 8" (type "prepreg")
\t\t\t\t(thickness 0.112)
\t\t\t\t(material "2116")
\t\t\t\t(epsilon_r {DK})
\t\t\t\t(loss_tangent {LT})
\t\t\t)
\t\t\t(layer "In8.Cu" (type "copper") (thickness 0.03))
\t\t\t(layer "dielectric 9" (type "prepreg")
\t\t\t\t(thickness 0.112)
\t\t\t\t(material "2116")
\t\t\t\t(epsilon_r {DK})
\t\t\t\t(loss_tangent {LT})
\t\t\t)
\t\t\t(layer "B.Cu" (type "copper") (thickness 0.035))
\t\t\t(layer "B.Mask" (type "Bottom Solder Mask") (thickness 0.01))
\t\t\t(layer "B.Paste" (type "Bottom Solder Paste"))
\t\t\t(layer "B.SilkS" (type "Bottom Silk Screen"))
\t\t\t(copper_finish "ENIG")
\t\t\t(dielectric_constraints no)
\t\t)
"""


def cls(name, priority, track, clearance=None, diff_w=None, diff_gap=None):
    c = {
        "bus_width": 12,
        "clearance": clearance if clearance is not None else max(track, mil(3.5)),
        "diff_pair_gap": diff_gap if diff_gap is not None else 0.25,
        "diff_pair_via_gap": 0.25,
        "diff_pair_width": diff_w if diff_w is not None else track,
        "line_style": 0,
        "microvia_diameter": 0.275,
        "microvia_drill": 0.125,
        "name": name,
        "pcb_color": "rgba(0, 0, 0, 0.000)",
        "priority": priority,
        "schematic_color": "rgba(0, 0, 0, 0.000)",
        "track_width": track,
        "tuning_profile": "",
        "via_diameter": 0.45,
        "via_drill": 0.2,
        "wire_width": 6,
    }
    return c


# priority：数字越小越优先；Default 最大
CLASSES = [
    cls("RF_50", 10, mil(7.0)),
    # 9009↔巴伦差分：Jupiter/本仓目标奇模 35–40 Ω → Zdiff≈70–80 Ω；几何暂用 L5 76 Ω 已反算值作 L1 起点，发板前须 L1 coupon 复核
    cls("RF_DIFF", 11, mil(5.4), mil(5.4), mil(5.4), mil(6.0)),
    cls("JESD_100", 20, mil(3.7), mil(3.7), mil(3.7), mil(10.0)),
    cls("USB3_90", 30, mil(4.0), mil(4.0), mil(4.0), mil(6.0)),
    cls("USB2_90", 31, mil(4.0), mil(4.0), mil(4.0), mil(6.0)),
    cls("PCIE_85", 40, mil(4.7), mil(4.7), mil(4.7), mil(6.0)),
    cls("LPDDR4_SE_L5", 50, mil(6.3)),
    cls("LPDDR4_DIFF_L5", 51, mil(5.4), mil(5.4), mil(5.4), mil(6.0)),
    cls("LPDDR4_SE_L8", 52, mil(7.0)),
    cls("LPDDR4_DIFF_L8", 53, mil(6.0), mil(6.0), mil(6.0), mil(6.0)),
    cls("Default", 2147483647, 0.1, 0.1, 0.2, 0.25),
]

# 更具体的在前；通配按 KiCad glob（* = 任意）
PATTERNS = [
    ("RF_50", "*_ANT"),
    ("RF_50", "*_ANT_*"),
    ("RF_50", "*GNSS_RF*"),
    ("RF_50", "*RB_10M*"),
    ("RF_50", "*/TX*_M"),
    ("RF_50", "*/RX*_M"),
    ("RF_50", "*/ORX*_M"),
    ("RF_50", "*TX1_SE*"),
    ("RF_50", "*TX2_SE*"),
    ("RF_50", "*RX1_SE*"),
    ("RF_50", "*RX2_SE*"),
    ("RF_50", "*ORX1_SE*"),
    ("RF_50", "*ORX2_SE*"),
    # 巴伦差分（含 BP/BN 与 P/N）；须排在更宽通配之前
    ("RF_DIFF", "*/TX1_P"),
    ("RF_DIFF", "*/TX1_N"),
    ("RF_DIFF", "*/TX1_BP"),
    ("RF_DIFF", "*/TX1_BN"),
    ("RF_DIFF", "*/TX2_P"),
    ("RF_DIFF", "*/TX2_N"),
    ("RF_DIFF", "*/TX2_BP"),
    ("RF_DIFF", "*/TX2_BN"),
    ("RF_DIFF", "*/RX1_P"),
    ("RF_DIFF", "*/RX1_N"),
    ("RF_DIFF", "*/RX1_BP"),
    ("RF_DIFF", "*/RX1_BN"),
    ("RF_DIFF", "*/RX2_P"),
    ("RF_DIFF", "*/RX2_N"),
    ("RF_DIFF", "*/RX2_BP"),
    ("RF_DIFF", "*/RX2_BN"),
    ("RF_DIFF", "*/ORX1_P"),
    ("RF_DIFF", "*/ORX1_N"),
    ("RF_DIFF", "*/ORX1_BP"),
    ("RF_DIFF", "*/ORX1_BN"),
    ("RF_DIFF", "*/ORX2_P"),
    ("RF_DIFF", "*/ORX2_N"),
    ("RF_DIFF", "*/ORX2_BP"),
    ("RF_DIFF", "*/ORX2_BN"),
    ("JESD_100", "*GTH_RX*"),
    ("JESD_100", "*GTH_TX*"),
    ("JESD_100", "*GTH_REF*"),
    ("JESD_100", "*JESD.RX*"),
    ("JESD_100", "*JESD.TX*"),
    ("JESD_100", "*REFCLK.GTH0*"),
    ("JESD_100", "*DEV_CLK*"),
    ("JESD_100", "*SYSREF_P*"),
    ("JESD_100", "*SYSREF_N*"),
    ("JESD_100", "*FMC_CLK*"),
    # LVDS SYNC（勿用 *SYSREF* 以免误收 SYSREF_REQ）
    ("JESD_100", "*ORX_SYNC_P*"),
    ("JESD_100", "*ORX_SYNC_N*"),
    ("JESD_100", "*RX_SYNC_P*"),
    ("JESD_100", "*RX_SYNC_N*"),
    ("JESD_100", "*TX_SYNC_P*"),
    ("JESD_100", "*TX_SYNC_N*"),
    ("JESD_100", "*TX_SYNC1_P*"),
    ("JESD_100", "*TX_SYNC1_N*"),
    ("USB3_90", "*USB_SS*"),
    ("USB3_90", "*USB_C1.SSTX*"),
    ("USB3_90", "*USB_C1.SSRX*"),
    ("USB2_90", "*USB_C1.DP*"),
    ("USB2_90", "*USB_C1.DN*"),
    ("PCIE_85", "*M2.REFCLK*"),
    ("PCIE_85", "*M2_PET*"),
    ("PCIE_85", "*PCIE.TX*"),
    ("PCIE_85", "*PCIE.RX*"),
    ("PCIE_85", "*GTR_REF*"),
    ("PCIE_85", "*REFCLK.GTR0*"),
    ("PCIE_85", "*GTR3*"),
    # CHA 字节组 0/1 → L5；CHB 字节组 2/3 + CA/CK → L8（可行性 §6.2）
    ("LPDDR4_DIFF_L5", "*DDR_DQS*_A_P"),
    ("LPDDR4_DIFF_L5", "*DDR_DQS*_A_N"),
    ("LPDDR4_SE_L5", "*DDR_DQ*_A"),
    ("LPDDR4_SE_L5", "*DDR_DMI*_A"),
    ("LPDDR4_DIFF_L8", "*DDR_DQS*_B_P"),
    ("LPDDR4_DIFF_L8", "*DDR_DQS*_B_N"),
    ("LPDDR4_DIFF_L8", "*DDR_CK_*_P"),
    ("LPDDR4_DIFF_L8", "*DDR_CK_*_N"),
    ("LPDDR4_SE_L8", "*DDR_DQ*_B"),
    ("LPDDR4_SE_L8", "*DDR_DMI*_B"),
    ("LPDDR4_SE_L8", "*DDR_CA*"),
    ("LPDDR4_SE_L8", "*DDR_CKE*"),
    ("LPDDR4_SE_L8", "*DDR_CS*"),
]


def write_pro():
    with open(PRO, encoding="utf-8-sig") as f:
        d = json.load(f)
    ns = d.setdefault("net_settings", {})
    ns["classes"] = CLASSES
    ns["netclass_patterns"] = [{"netclass": c, "pattern": p} for c, p in PATTERNS]
    ns.setdefault("meta", {})["version"] = 5
    tmp = PRO + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(d, f, indent=2, ensure_ascii=False)
        f.write("\n")
    os.replace(tmp, PRO)
    print(f"netclasses {len(CLASSES)}  patterns {len(PATTERNS)} → {PRO}")


def _ensure_board_netclass(ns, cdict):
    """Create/update a NETCLASS on the loaded board from CLASSES dict (mm)."""
    name = cdict["name"]
    if name == "Default":
        return ns.GetDefaultNetclass()
    if ns.HasNetclass(name):
        nc = ns.GetNetClassByName(name)
    else:
        nc = pcbnew.NETCLASS(name)
        ns.SetNetclass(name, nc)
        nc = ns.GetNetClassByName(name)
    nc.SetName(name)
    nc.SetPriority(int(cdict["priority"]))
    nc.SetTrackWidth(pcbnew.FromMM(cdict["track_width"]))
    nc.SetClearance(pcbnew.FromMM(cdict["clearance"]))
    nc.SetDiffPairWidth(pcbnew.FromMM(cdict["diff_pair_width"]))
    nc.SetDiffPairGap(pcbnew.FromMM(cdict["diff_pair_gap"]))
    nc.SetDiffPairViaGap(pcbnew.FromMM(cdict["diff_pair_via_gap"]))
    nc.SetViaDiameter(pcbnew.FromMM(cdict["via_diameter"]))
    nc.SetViaDrill(pcbnew.FromMM(cdict["via_drill"]))
    nc.SetuViaDiameter(pcbnew.FromMM(cdict["microvia_diameter"]))
    nc.SetuViaDrill(pcbnew.FromMM(cdict["microvia_drill"]))
    return nc


def apply_netclass_patterns(board=None):
    """Match PATTERNS onto board nets (first match wins) and sync CLASSES into board."""
    import fnmatch

    own = board is None
    if own:
        board = pcbnew.LoadBoard(PCB)
    ns = board.GetDesignSettings().m_NetSettings
    by_name = {}
    for cdict in CLASSES:
        by_name[cdict["name"]] = _ensure_board_netclass(ns, cdict)

    netinfo = board.GetNetInfo()
    changed = 0
    assigned = {}
    for i in range(netinfo.GetNetCount()):
        ni = netinfo.GetNetItem(i)
        if not ni:
            continue
        name = ni.GetNetname()
        if not name:
            continue
        hit = None
        for cls_name, pat in PATTERNS:
            if fnmatch.fnmatchcase(name, pat):
                hit = cls_name
                break
        if hit is None:
            continue
        nc = by_name.get(hit)
        if nc is None:
            continue
        if ni.GetNetClassName() != hit:
            ni.SetNetClass(nc)
            changed += 1
        assigned[name] = hit
    if own:
        # SaveBoard rewrites .kicad_pro — restore rules afterward
        pcbnew.SaveBoard(PCB, board)
        write_pro()
    print(f"netclass assign: {changed} changed, {len(assigned)} matched patterns")
    return assigned


def write_stackup():
    text = open(PCB, encoding="utf-8").read()
    text = re.sub(r"\n\t\t\(stackup\b.*?\n\t\t\)\n", "\n", text, count=1, flags=re.S)
    if "(setup" not in text:
        raise SystemExit("no (setup) in pcb")
    # 插到 (setup 之后、第一个子项之前
    text2, n = re.subn(r"(\(setup\n)", r"\1" + STACKUP, text, count=1)
    if n != 1:
        raise SystemExit("failed to insert stackup")
    tmp = PCB + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text2)
    os.replace(tmp, PCB)
    print(f"stackup JLCH101611Y1-2116 → {PCB}")


RENAME = {
    "DDR_CK_T_A": "DDR_CK_A_P", "DDR_CK_C_A": "DDR_CK_A_N",
    "DDR_CK_T_B": "DDR_CK_B_P", "DDR_CK_C_B": "DDR_CK_B_N",
}
for i in range(2):
    for ch in "AB":
        RENAME[f"DDR_DQS{i}_T_{ch}"] = f"DDR_DQS{i}_{ch}_P"
        RENAME[f"DDR_DQS{i}_C_{ch}"] = f"DDR_DQS{i}_{ch}_N"


def rename_lpddr4_nets():
    board = pcbnew.LoadBoard(PCB)
    nets = board.GetNetsByName()
    n = 0
    for old, new in RENAME.items():
        # 层次路径前缀：网表名可能是 /M3_MPSOC/07_lpddr4/DDR_CK_T_A
        hits = [str(k) for k in nets.keys() if str(k).endswith(old) or str(k) == old]
        for full in hits:
            if full.endswith(new) or full == new:
                continue
            ni = nets[full]
            # 保留路径前缀
            if "/" in full:
                prefix = full[: full.rfind("/") + 1]
                target = prefix + new
            else:
                target = new
            if target in nets and target != full:
                # 目标已存在则把焊盘并过去
                for fp in board.GetFootprints():
                    for pad in fp.Pads():
                        if pad.GetNetname() == full:
                            pad.SetNet(nets[target])
                board.Remove(ni)
            else:
                ni.SetNetname(target)
            n += 1
    board.BuildConnectivity()
    pcbnew.SaveBoard(PCB, board)
    print(f"renamed LPDDR4 nets: {n}")


def main():
    import sys

    # SaveBoard 会重写 .kicad_pro / 可能丢掉 stackup：先改网络，再写叠层与 netclass
    if "--netclass-only" in sys.argv:
        write_pro()
        apply_netclass_patterns()
        board = pcbnew.LoadBoard(PCB)
        still_default = []
        sync_ok = 0
        for i in range(board.GetNetInfo().GetNetCount()):
            ni = board.GetNetInfo().GetNetItem(i)
            if not ni:
                continue
            n = ni.GetNetname()
            if re.search(r"/(TX|RX|ORX)[12]_(P|N|BP|BN)$", n):
                if ni.GetNetClassName() == "Default":
                    still_default.append(n)
                elif ni.GetNetClassName() == "RF_DIFF":
                    sync_ok += 1
        print("balun-diff RF_DIFF:", sync_ok)
        print("balun-diff still Default:", still_default)
        assert not still_default, still_default
        assert sync_ok == 24, sync_ok
        d = json.load(open(PRO, encoding="utf-8"))
        assert "RF_DIFF" in {c["name"] for c in d["net_settings"]["classes"]}
        print("OK netclass-only")
        return

    rename_lpddr4_nets()
    write_stackup()
    write_pro()
    apply_netclass_patterns()
    board = pcbnew.LoadBoard(PCB)
    txt = open(PCB, encoding="utf-8").read()
    assert "(stackup" in txt and "dielectric 1" in txt
    d = json.load(open(PRO, encoding="utf-8"))
    names = {c["name"] for c in d["net_settings"]["classes"]}
    assert names == {c["name"] for c in CLASSES}, names
    assert len(d["net_settings"]["netclass_patterns"]) == len(PATTERNS)
    left = [str(k) for k in board.GetNetsByName().keys() if re.search(r"DDR_(CK|DQS\d)_[TC]_", str(k))]
    print("old T/C names left:", left)
    new = sorted(str(k) for k in board.GetNetsByName().keys()
                 if re.search(r"DDR_(CK|DQS\d)_[AB]_[PN]$", str(k).rsplit("/", 1)[-1]))
    print("new P/N nets:", len(new))
    for n in new:
        print(" ", n)
    print("OK")


if __name__ == "__main__":
    main()
