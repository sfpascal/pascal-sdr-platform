"""Page 10: ADRV9009 RF — unit 1 + TCM1-83X+ ×6 + JL-SSMP ×7（ORx 器件 DNP）。

π 匹配位按 DNP 占位；天线频段待定不影响原理图结构。
"""
import symgeom
from pagekit import C0402, R0402, Page, g

RC_START = (1100, 1100)
FP_9009 = "pascal:ADI_BC-196-13_CSP-BGA-196_12x12mm_Layout14x14_P0.8mm_Pad0.3556mm_NSMD"
FP_TCM = "RF_Mini-Circuits:Mini-Circuits_DB1627"
FP_SSMP = "pascal:RF_GPPO_Gwave_GPPO-JHD12_EdgeNotch_3.15x4.2mm"  # 同外形 JL-SSMP-JHD02B
U = "pascal:ADRV9009BBCZ"


def draw(sheet, inst):
    pg = Page(sheet, inst, RC_START)
    pg.text("ADRV9009 射频：TCM1-83X+ ×6（平衡端 5/4 直连芯片）+ 18 pF 隔直 + π DNP；座 GPPO-JHD12 ×7（ORx 链 DNP）。",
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
        }
        t1[num] = m.get(nm)  # 其余 VTUNE / EXT_LO / AUX NC
    pg.pins(U1, t1, n=1, keep=tuple(k for k, v in t1.items() if v))
    pg.passive("R", g(110), g(50), "14.3k 1%", R0402, "ADRV_RBIAS", "GND")

    # TX 偏置照 ADRV9009-W/PCBZ（L307/L308/L315/L316 + C307/C308/C315/C316）：TCM1-83X+ 直流限 30 mA，
    # 每边约 100 mA 必须走扼流电感；两只电感须同型号、对称布局
    pg.box(g(14), g(216), g(140), g(284), "TX 偏置 1.8V_TX — 43 nH 扼流 ×4（照 ADI EVB）")
    for k, (tag, pol) in enumerate((("TX1", "P"), ("TX1", "N"), ("TX2", "P"), ("TX2", "N"))):
        x = g(30 + 28 * k)
        pg.passive("L", x, g(234), "43nH LQW18AN43NJ00D", "Inductor_SMD:L_0603_1608Metric",
                   "1.8V_TX", f"{tag}_{pol}", ref=f"L100{k + 1}")
        pg.passive("C", x, g(258), "100nF/6.3V", C0402, "1.8V_TX", "GND")
    pg.text("馈电端 100 nF 贴电感 1.8 V 端；1.8V_TX 两路各自分区铺铜（DS Fig 442）", g(18), g(278), size=1.27)

    # 链路照 W/PCBZ T201/T302：芯片 ±→0 Ω→巴伦 5/4（平衡端，无隔直）；pin1 GND；pin2 经电容交流接地；
    # pin3 单端→18 pF 隔直→π→座。差分两侧并联位与单端 π 默认 DNP，待定频后按 .s1p 填值
    chains = [
        ("TX1", g(170), g(50), "TX1_P", "TX1_N", False),
        ("TX2", g(170), g(95), "TX2_P", "TX2_N", False),
        ("RX1", g(170), g(140), "RX1_P", "RX1_N", False),
        ("RX2", g(170), g(185), "RX2_P", "RX2_N", False),
        ("ORX1", g(170), g(230), "ORX1_P", "ORX1_N", True),
        ("ORX2", g(170), g(275), "ORX2_P", "ORX2_N", True),
    ]
    for i, (tag, x, y, p, n, dnp) in enumerate(chains, start=1):
        pg.box(x - g(8), y - g(18), x + g(152), y + g(20), tag + (" DNP" if dnp else ""))
        bp, bn, ct, se, m, ant = (f"{tag}_BP", f"{tag}_BN", f"{tag}_CT", f"{tag}_SE", f"{tag}_M", f"{tag}_ANT")
        pg.passive("C", x, y, "DNP", C0402, p, n, dnp=True)
        pg.passive("R", x + g(14), y - g(8), "0", R0402, p, bp, horiz=True, dnp=dnp)
        pg.passive("R", x + g(14), y + g(8), "0", R0402, n, bn, horiz=True, dnp=dnp)
        pg.passive("C", x + g(28), y, "DNP", C0402, bp, bn, dnp=True)
        T = pg.part("pascal:TCM1-83X+", x + g(56), y, f"T100{i}", "TCM1-83X+", FP_TCM, mirror="y", dnp=dnp)
        pg.pins(T, {"5": bp, "4": bn, "1": "GND", "6": None, "3": se, "2": ct},
                n=1, keep=("5", "4", "1", "3", "2"))
        cts = (("51pF C0G", False), ("75pF C0G", False), ("10pF C0G", False), ("27pF C0G", False)) \
            if tag.startswith("TX") else (("27pF C0G", False), ("10pF C0G", True))
        for k, (v, d) in enumerate(cts):
            pg.passive("C", x + g(40 + 12 * k), y + g(14), v, C0402, ct, "GND", dnp=dnp or d)
        pg.passive("C", x + g(86), y - g(4), "18pF C0G", C0402, se, m, horiz=True, dnp=dnp)
        pg.passive("C", x + g(98), y + g(4), "DNP", C0402, m, "GND", dnp=True)
        pg.passive("R", x + g(110), y - g(4), "0", R0402, m, ant, horiz=True, dnp=dnp)
        pg.passive("C", x + g(122), y + g(4), "DNP", C0402, ant, "GND", dnp=True)
        J = pg.part("Connector:Conn_Coaxial", x + g(144), y, f"J100{i}", "GPPO-JHD12", FP_SSMP, dnp=dnp)
        pg.pins(J, {"1": ant, "2": "GND"}, n=1)

    # 7th connector = RB/spare already on 04/11; optional cal port
    pg.box(g(14), g(160), g(140), g(210), "校准 / 备用 SSMP（可选）")
    J7 = pg.part("Connector:Conn_Coaxial", g(50), g(185), "J1007", "GPPO-JHD12", FP_SSMP, dnp=True)
    pg.pins(J7, {"1": None, "2": "GND"}, n=1, keep=("2",))
    pg.text("ORx 巴伦+座 DNP；π 并联位 DNP 待天线频段，串联 0 Ω 实贴", g(18), g(204), size=1.27)
    return pg
