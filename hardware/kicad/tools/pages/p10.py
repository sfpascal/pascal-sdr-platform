"""Page 10: ADRV9009 RF — unit 1 + TCM1-83X+ ×6 + GPPO ×6。

π 匹配位按 DNP 占位；天线频段待定不影响原理图结构。
"""
import symgeom
from pagekit import C0402, C0603, R0402, Page, g

RC_START = (1100, 1100)
FP_9009 = "pascal:ADI_BC-196-13_CSP-BGA-196_12x12mm_Layout14x14_P0.8mm_Pad0.3556mm_NSMD"
FP_TCM = "RF_Mini-Circuits:Mini-Circuits_DB1627"
FP_SSMP = "pascal:RF_GPPO_Gwave_GPPO-JHD12_EdgeNotch_3.15x4.2mm"  # 同外形 JL-SSMP-JHD02B
U = "pascal:ADRV9009BBCZ"


def draw(sheet, inst):
    pg = Page(sheet, inst, RC_START)
    pg.text("ADRV9009 射频：TCM1-83X+ ×6（pin2 直连 GND，pin1/6 NC）+ 100 pF 隔直 + π DNP；ORx 差分侧 AC 耦合。",
            g(16), g(16), size=1.5)

    pg.box(g(14), g(24), g(140), g(150), "U0901 单元1 — RF 口")
    U1 = pg.part(U, g(70), g(90), "U0901", "ADRV9009BBCZ", FP_9009, unit=1, label_side="t")
    t1 = {}
    for num, nm, _et, u, *_ in symgeom.pins(U):
        if u != 1:
            continue
        m = {
            "TX1_OUT+": "TX1_P", "TX1_OUT-": "TX1_N",
            "TX2_OUT+": "TX2_P", "TX2_OUT-": "TX2_N",
            "RX1_IN+": "RX1_P", "RX1_IN-": "RX1_N",
            "RX2_IN+": "RX2_P", "RX2_IN-": "RX2_N",
            "ORX1_IN+": "ORX1_P", "ORX1_IN-": "ORX1_N",
            "ORX2_IN+": "ORX2_P", "ORX2_IN-": "ORX2_N",
            "RBIAS": "ADRV_RBIAS",
            "AUXADC_0": "GND", "AUXADC_1": "GND", "AUXADC_2": "GND", "AUXADC_3": "GND",  # DS: 不用接地
        }
        t1[num] = m.get(nm)  # 其余 VTUNE / EXT_LO / AUX NC
    pg.pins(U1, t1, n=1, keep=tuple(k for k, v in t1.items() if v))
    pg.passive("R", g(110), g(50), "14.3k 1%", R0402, "ADRV_RBIAS", "GND")

    # TCCH-80+ 官方 100 mA S 参数在 75 MHz–6 GHz 的差分 |2Z| 最低约 661 Ω。
    # 每条 TX 差分腿各一颗：pin1 RF+DC 接 TX 球，pin3 DC 接 1.8V_TX，pin2/4 NC。
    # GU1604 安装面不得有无关导体；四颗需按局部布局约束对称放置，不能覆盖原 0603 坐标。
    pg.box(g(14), g(198), g(148), g(286), "TX 偏置 — TCCH-80+ ×4 宽带 choke（GU1604）")
    for k, (tag, pol) in enumerate((("TX1", "P"), ("TX1", "N"), ("TX2", "P"), ("TX2", "N"))):
        x = g(22 + 32 * k)
        choke = pg.part(
            "pascal:TCCH-80+", x, g(230), f"L100{k + 1}", "TCCH-80+",
            "pascal:Mini-Circuits_GU1604_TCCH-80", label_side="r",
        )
        pg.pins(
            choke,
            {"1": f"{tag}_{pol}", "3": "1.8V_TX", "2": None, "4": None},
            n=1,
            keep=("1", "3"),
        )
        pg.passive("C", x, g(258), "100nF/6.3V", C0402, "1.8V_TX", "GND")
    pg.passive("C", g(36), g(274), "10uF/6.3V", C0603, "1.8V_TX", "GND", ref="C1150")
    pg.passive("C", g(92), g(274), "10uF/6.3V", C0603, "1.8V_TX", "GND", ref="C1151")
    pg.text("pin1 RF+DC → TX；pin3 DC → 1.8V_TX；pin2/4 NC。供电端每腿 100 nF、每路 10 µF。", g(18), g(284), size=1.27)

    # TCM1-83X+ Rev.C p2：pin2 = GND，pin1/6 = NC，pin3 为单端点端，pin5/4 为平衡端。
    # TX/RX：芯片 ±→0 Ω→巴伦 5/4；ORX：芯片 ±→100 pF AC 电容→巴伦 5/4。
    # ORX 首板装料用于接收路径校准和外部 PA 反馈；其并联 0 Ω 直通位保持 DNP。
    # pin3→100 pF 隔直→π→座。2026-10-12 扫频：18 pF 在 75 MHz 的 TX/RX 路径约损 5.48/3.78 dB；
    # 理想 100 pF 降到约 1.03/0.19 dB，作为首装候选。差分并联位与单端 π 默认 DNP。
    chains = [
        # tag, x, y, p, n, chain_dnp, C refs (diff-in, diff-bal, single-series, pi-in, pi-out), R refs
        ("TX1", g(170), g(50), "TX1_P", "TX1_N", False,
         ("C1104", "C1105", "C1110", "C1111", "C1112"), ("R1101", "R1102", "R1103")),
        ("TX2", g(170), g(95), "TX2_P", "TX2_N", False,
         ("C1113", "C1114", "C1119", "C1120", "C1121"), ("R1104", "R1105", "R1106")),
        ("RX1", g(170), g(140), "RX1_P", "RX1_N", False,
         ("C1122", "C1123", "C1126", "C1127", "C1128"), ("R1107", "R1108", "R1109")),
        ("RX2", g(170), g(185), "RX2_P", "RX2_N", False,
         ("C1129", "C1130", "C1133", "C1134", "C1135"), ("R1110", "R1111", "R1112")),
        ("ORX1", g(170), g(230), "ORX1_P", "ORX1_N", False,
         ("C1136", "C1137", "C1140", "C1141", "C1142"), ("R1113", "R1114", "R1115")),
        ("ORX2", g(170), g(275), "ORX2_P", "ORX2_N", False,
         ("C1143", "C1144", "C1147", "C1148", "C1149"), ("R1116", "R1117", "R1118")),
    ]
    for i, (tag, x, y, p, n, dnp, cr, rr) in enumerate(chains, start=1):
        pg.box(x - g(8), y - g(18), x + g(152), y + g(20), tag + (" DNP" if dnp else ""))
        bp, bn, se, m, ant = (f"{tag}_BP", f"{tag}_BN", f"{tag}_SE", f"{tag}_M", f"{tag}_ANT")
        pg.passive("C", x, y, "DNP", C0402, p, n, ref=cr[0], dnp=True)
        is_orx = tag.startswith("ORX")
        pg.passive("R", x + g(14), y - g(8), "0", R0402, p, bp, ref=rr[0], horiz=True,
                   dnp=dnp or is_orx)
        pg.passive("R", x + g(14), y + g(8), "0", R0402, n, bn, ref=rr[1], horiz=True,
                   dnp=dnp or is_orx)
        if tag == "ORX1":
            pg.passive("C", x + g(14), y - g(13), "100pF C0G", C0402, p, bp,
                       ref="C1152", horiz=True)
            pg.passive("C", x + g(14), y + g(13), "100pF C0G", C0402, n, bn,
                       ref="C1153", horiz=True)
        elif tag == "ORX2":
            pg.passive("C", x + g(14), y - g(13), "100pF C0G", C0402, p, bp,
                       ref="C1154", horiz=True)
            pg.passive("C", x + g(14), y + g(13), "100pF C0G", C0402, n, bn,
                       ref="C1155", horiz=True)
        pg.passive("C", x + g(28), y, "DNP", C0402, bp, bn, ref=cr[1], dnp=True)
        T = pg.part("pascal:TCM1-83X+", x + g(56), y, f"T100{i}", "TCM1-83X+", FP_TCM, mirror="y", dnp=dnp)
        pg.pins(T, {"5": bp, "4": bn, "1": None, "6": None, "3": se, "2": "GND"},
                n=1, keep=("5", "4", "3", "2"))
        pg.passive("C", x + g(86), y - g(4), "100pF C0G", C0402, se, m,
                   ref=cr[2], horiz=True, dnp=dnp)
        pg.passive("C", x + g(98), y + g(4), "DNP", C0402, m, "GND", ref=cr[3], dnp=True)
        pg.passive("R", x + g(110), y - g(4), "0", R0402, m, ant,
                   ref=rr[2], horiz=True, dnp=dnp)
        pg.passive("C", x + g(122), y + g(4), "DNP", C0402, ant, "GND", ref=cr[4], dnp=True)
        J = pg.part("Connector:Conn_Coaxial", x + g(144), y, f"J100{i}", "GPPO-JHD12", FP_SSMP, dnp=dnp)
        pg.pins(J, {"1": ant, "2": "GND"}, n=1)

    pg.text("ORx 首板装巴伦+座及 C1152–C1155；0 Ω 直通位 DNP，供校准与外部 PA 反馈", g(156), g(16), size=1.27)
    return pg
