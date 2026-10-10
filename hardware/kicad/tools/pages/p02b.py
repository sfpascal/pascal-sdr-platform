"""Page 02b: core / GTH rails (MPM3860 + TPS82085 ×7), VCC_PSPLL, VCCO_HD_3V3, ADS7953.

Sources: power-sequence-2026-10-07 §3, passive-cap-policy §3, MPM3860 / TPS82085 / TPS72012 /
TPS22918 datasheets; power-architecture §4 (ADS7953 + REF3425；ch0 = SYS，10-08 审计).
PG open-drain pull-ups 47 kΩ → PG_PU; PG#7 ∧ PG#4 → PG_CORE.ENSW3.
"""
from pagekit import C0402, C0603, C0805, C1210, R0402, Page, g

RC_START = (300, 300)
C_POSCAP_B = "Capacitor_Tantalum_SMD:CP_EIA-3528-21_Kemet-B"
ADS_FP = "Package_SO:TSSOP-38_4.4x9.7mm_P0.5mm"
REF_FP = "pascal:TI_DBV0006A_SOT-23-6"


def t82085(pg, ref, x, y, *, vout, Rtop, Rbot, en_net, pg_net, Cout="22uF/10V", poscap=None):
    U = pg.part("pascal:TPS82085SILR", x, y, ref, "TPS82085SILR",
                "pascal:TI_SIL0008C_MicroSiP-8-1EP_2.8x3mm_P0.65mm_EP1.1x1.9mm_SMD")
    pg.pins(U, {"3": "5V_DIG", "4": "5V_DIG", "1": en_net, "5": "GND", "6": "GND", "9": "GND",
                "8": vout, "7": f"{ref}_FB", "2": pg_net}, n=1)
    pg.passive("C", x - g(24), y - g(6), "22uF/25V", C1210, "5V_DIG", "GND")
    pg.passive("R", x + g(22), y - g(8), Rtop, R0402, vout, f"{ref}_FB")
    pg.passive("R", x + g(22), y + g(4), Rbot, R0402, f"{ref}_FB", "GND")
    pg.passive("C", x + g(34), y - g(6), Cout, C0805, vout, "GND")
    if poscap:
        pg.passive("CP", x + g(46), y - g(6), poscap[0], poscap[1], vout, "GND", ref=poscap[2])
    pg.passive("R", x + g(40), y + g(10), "47k", R0402, "PG_PU", pg_net)
    return U


def draw(sheet, inst):
    pg = Page(sheet, inst, RC_START)
    pg.text("5V_DIG → 核电 / GTH。EN_CORE = 5V_DIG × 10.0k/(24.9+10.0)k ≈ 1.43 V → MPM3860 与 TPS82085 #6。",
            g(16), g(18), size=1.5)
    pg.text("PG 开漏全部 47 kΩ 上拉到 PG_PU（02 页）。PG#7 与 PG#4 短接 → PG_CORE.ENSW3 → 02 页 ENSW3。ADS7953 通道表 §4。",
            g(16), g(20), size=1.5)

    # ---- EN_CORE divider ----
    pg.box(g(14), g(26), g(90), g(54), "EN_CORE")
    pg.passive("R", g(36), g(36), "24.9k 1%", R0402, "5V_DIG", "EN_CORE")
    pg.passive("R", g(52), g(36), "10.0k 1%", R0402, "EN_CORE", "GND")
    pg.text("5 V → 1.43 V", g(18), g(48), size=1.27)

    # ---- MPM3860 ----
    pg.box(g(14), g(56), g(152), g(118), "MPM3860 → VCCINT 0.85 V（C0390 = 2R5TPE220MLB）")
    M = pg.part("pascal:MPM3860GQW-Z", g(56), g(86), "U0204", "MPM3860GQW-Z",
                "pascal:MPS_MPM3860_QFN-24_4x6mm")
    pg.pins(M, {
        "22": "5V_DIG", "6": "MPM_VCC", "16": "EN_CORE", "19": "MPM_SS",
        "18": "GND", "1": "GND", "2": "GND", "3": "GND", "4": "GND", "5": "GND", "24": "GND",
        "9": "VCCINT", "10": "VCCINT", "11": "VCCINT", "12": "VCCINT",
        "17": "MPM_FB", "20": "PG_MPM", "21": "PG_MPM",
        "7": "MPM_SW", "8": "MPM_SW", "13": "MPM_SW", "14": "MPM_SW", "23": "MPM_SW", "15": "MPM_BST",
    }, n=1)
    pg.passive("C", g(28), g(70), "22uF/25V", C1210, "5V_DIG", "GND")
    pg.passive("C", g(40), g(70), "22uF/25V", C1210, "5V_DIG", "GND")
    pg.passive("C", g(28), g(106), "100nF/10V", C0402, "MPM_VCC", "GND")
    pg.passive("C", g(92), g(70), "22uF/10V", C0805, "VCCINT", "GND")
    pg.passive("C", g(103), g(70), "22uF/10V", C0805, "VCCINT", "GND")
    pg.passive("C", g(114), g(70), "22uF/10V", C0805, "VCCINT", "GND")
    pg.passive("C", g(125), g(70), "22uF/10V", C0805, "VCCINT", "GND")
    pg.passive("CP", g(108), g(92), "220uF/2.5V", C_POSCAP_B, "VCCINT", "GND", ref="C0390")
    pg.passive("CP", g(138), g(70), "220uF/2.5V", C_POSCAP_B, "VCCINT", "GND", ref="C0392", dnp=True)
    # DS Table 1：R1 = 20 k、CF 39 pF ∥ R1、RT = 0；R2 = 47.5 k → 0.853 V
    # R1 取 BGA 处直流（VCCINT_SNS，05 页 0 Ω 在核心球下并回 VCCINT）；CF 仍接本地 VCCINT，COT 纹波取自模块输出
    pg.passive("R", g(90), g(106), "20.0k 1%", R0402, "VCCINT_SNS", "MPM_FB")
    pg.passive("R", g(112), g(106), "47.5k 1%", R0402, "MPM_FB", "GND")
    pg.passive("C", g(102), g(106), "39pF C0G", C0402, "VCCINT", "MPM_FB")
    # 采样线开路兜底：本地 VCCINT → VCCINT_SNS 100 Ω（远端 0 Ω 在时只走约 0.1 mA）
    pg.passive("R", g(80), g(70), "100", R0402, "VCCINT", "VCCINT_SNS", ref="R0354")
    pg.passive("C", g(122), g(106), "22nF/10V", C0402, "MPM_SS", "GND")
    pg.passive("C", g(134), g(106), "100nF/25V", C0402, "MPM_BST", "MPM_SW")
    pg.conn(M, "7", "MPM_SW", 1)
    pg.passive("R", g(146), g(106), "47k", R0402, "PG_PU", "PG_MPM")

    # ---- TPS82085 chain (wider spacing) ----
    pg.box(g(154), g(26), g(318), g(172), "TPS82085 ×7（EN / PG 链）")
    t82085(pg, "U0205", g(182), g(48), vout="VCC_PSINTLP", Rtop="6.34k 1%", Rbot="100k 1%",
           en_net="EN_CORE", pg_net="PG6")
    t82085(pg, "U0206", g(252), g(48), vout="VCC_PSINTFP", Rtop="6.34k 1%", Rbot="100k 1%",
           en_net="PG6", pg_net="PG5",
           poscap=("68uF/4V", C_POSCAP_B, "C0391"))
    t82085(pg, "U0207", g(182), g(88), vout="VCCINT_IO", Rtop="6.34k 1%", Rbot="100k 1%",
           en_net="PG_MPM", pg_net="PG_CORE.ENSW3")
    t82085(pg, "U0208", g(252), g(88), vout="VCCINT_VCU", Rtop="10.0k 1%", Rbot="80.6k 1%",
           en_net="PG_MPM", pg_net="PG_CORE.ENSW3")
    t82085(pg, "U0209", g(182), g(128), vout="MGTAVCC", Rtop="10.0k 1%", Rbot="80.6k 1%",
           en_net="PG_MPM", pg_net="PG2")
    t82085(pg, "U0210", g(252), g(128), vout="MGTAVTT", Rtop="10.0k 1%", Rbot="20.0k 1%",
           en_net="PG2", pg_net="PG_MGTAVTT")
    t82085(pg, "U0211", g(182), g(160), vout="PS_MGTRAVCC", Rtop="6.34k 1%", Rbot="100k 1%",
           en_net="PG5", pg_net="PG_CORE.ENSW3")
    pg.text("PG#7 ∧ PG#4 ∧ PG_VCU：U0207 / U0211 / U0208 → PG_CORE.ENSW3", g(226), g(164), size=1.27)
    pg.tp(g(330), g(48), "TP0261", "PG_MPM")
    pg.tp(g(330), g(80), "TP0262", "PG_CORE.ENSW3")

    # ---- TPS72012 + TPS22918 ----
    pg.box(g(14), g(121), g(148), g(170), "VCC_PSPLL · VCCO_HD_3V3")
    P = pg.part("pascal:TPS72012QDRVRQ1", g(48), g(144), "U0201", "TPS72012QDRVRQ1",
                "pascal:TI_DRV0006A_WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm")
    pg.pins(P, {"6": "1.8V_DIG", "4": "PSPLL_BIAS", "3": "PSPLL_BIAS", "5": "GND", "7": "GND",
                "1": "VCC_PSPLL", "2": None}, n=1, keep=("4", "3", "6"))
    pg.passive("C", g(20), g(136), "1uF/10V", C0402, "1.8V_DIG", "GND")
    pg.passive("C", g(68), g(136), "2.2uF/10V", C0402, "VCC_PSPLL", "GND")
    # TPS720：VIN ≤ VBIAS 任何时刻成立；5V_DIG 带核电掉得快，二极管 + 10 µF 让 BIAS 掉电晚于 1.8V_DIG
    pg.passive("C", g(20), g(158), "10uF/10V", C0603, "PSPLL_BIAS", "GND")
    pg.diode("Device:D_Schottky", g(84), g(158), "D0201", "BAT54J,115", "Diode_SMD:D_SOD-323F",
             "PSPLL_BIAS", "5V_DIG")
    pg.flag("PSPLL_BIAS", g(84), g(132))

    H = pg.part("pascal:TPS22918DBVR", g(108), g(144), "U0214", "TPS22918DBVR",
                "pascal:TI_DBV0006A_SOT-23-6")
    pg.pins(H, {"1": "3.3V_DIG", "3": "1.8V_DIG", "4": "HD_CT", "2": "GND",
                "6": "VCCO_HD_3V3", "5": None}, n=1, keep=("1", "3"))
    pg.passive("C", g(128), g(136), "1000pF/50V", C0402, "HD_CT", "GND")
    pg.passive("C", g(128), g(158), "10uF/10V", C0603, "VCCO_HD_3V3", "GND")

    # ---- ADS7953 + REF3425 ----
    pg.box(g(14), g(176), g(346), g(268), "ADS7953-Q1 轨监测 + REF3425（Range 1 = 0–2.5 V）")
    R = pg.part("pascal:REF3425IDBVR", g(48), g(198), "U0212", "REF3425IDBVR", REF_FP)
    pg.pins(R, {"4": "REF_IN", "3": "REF_IN", "1": "GND", "2": "GND",
                "6": "ADC_REFP", "5": "ADC_REFP"}, n=1, keep=("4", "3"))
    pg.passive("R", g(22), g(190), "10.0", R0402, "3.3V_ALWAYS", "REF_IN")
    pg.flag("REF_IN", g(56), g(212))
    pg.passive("C", g(22), g(210), "1uF/10V", C0402, "REF_IN", "GND")
    pg.passive("C", g(68), g(186), "10uF/6.3V", C0603, "ADC_REFP", "GND")
    pg.passive("C", g(80), g(186), "100nF/10V", C0402, "ADC_REFP", "GND")
    pg.text("开尔文：OUT_F/S→REFP；GND_F/S→AGND", g(18), g(228), size=1.27)

    A = pg.part("pascal:ADS7953-Q1", g(130), g(220), "U0213", "ADS7953QDBTRQ1", ADS_FP)
    gnd_keep = ("3", "9", "6", "10", "19", "20", "30", "35")
    pg.pins(A, {
        "5": "3.3V_ALWAYS", "29": "3.3V_ALWAYS", "36": "VCCO_HD_3V3",
        "4": "ADC_REFP", "3": "GND",
        "7": "ADC_MXO", "8": "ADC_MXO", "9": "GND",
        "31": "ADC_SPI.CSN", "32": "ADC_SPI.SCLK", "33": "ADC_SPI.SDI", "34": "ADC_SPI.SDO",
        "37": "ADC_GPIO0", "38": "ADC_GPIO1", "1": "ADC_GPIO2", "2": "ADC_GPIO3",
        "6": "GND", "10": "GND", "19": "GND", "20": "GND", "30": "GND", "35": "GND",
        "28": "ADC_CH0", "27": "ADC_CH1", "26": "ADC_CH2", "25": "ADC_CH3",
        "24": "ADC_CH4", "23": "ADC_CH5", "22": "ADC_CH6", "21": "ADC_CH7",
        "18": "ADC_CH8", "17": "ADC_CH9", "16": "ADC_CH10", "15": "ADC_CH11",
        "14": "ADC_CH12", "13": "ADC_CH13", "12": "ADC_CH14", "11": "ADC_CH15",
    }, n=1, keep=("5", "36", "37", "38", "1", "2") + gnd_keep)
    pg.passive("C", g(96), g(186), "100nF/10V", C0402, "3.3V_ALWAYS", "GND")
    pg.passive("C", g(108), g(186), "100nF/10V", C0402, "VCCO_HD_3V3", "GND")

    # one column per channel: Rtop (rail→CH) above, CH cap + Rbot (CH→GND) g(16) below.
    # Vertical passives span g(10) incl. stubs, so stacked parts need > g(10) pitch.
    chans = (
        ("SYS", "100k 1%", "14.3k 1%"), ("5V_DIG", "15.0k 1%", "10.0k 1%"),
        ("2V5_PRE", "10.0k 1%", "10.0k 1%"), ("3V6_PRE", "10.0k 1%", "10.0k 1%"),
        ("VCCINT", "1.00k", None), ("VCC_PSINTFP", "1.00k", None),
        ("1.1V", "1.00k", None), ("1.8V_DIG", "1.00k", None),
        ("3.3V_DIG", "10.0k 1%", "10.0k 1%"), ("MGTAVCC", "1.00k", None),
        ("MGTAVTT", "1.00k", None), ("1P3_RF", "1.00k", None),
        ("1.8V_TX", "1.00k", None), ("3P3V_CLK1", "10.0k 1%", "10.0k 1%"),
        ("3P3V_OCXO", "10.0k 1%", "10.0k 1%"), ("ILM", "1.00k", None),
    )
    for ch, (rail, rtop, rbot) in enumerate(chans):
        x = g(196 + (ch % 8) * 18)
        y = g(186 if ch < 8 else 226)
        net = f"ADC_CH{ch}"
        pg.passive("R", x, y, rtop, R0402, rail, net)
        pg.passive("C", x, y + g(16), "1nF/50V" if ch == 15 else "100nF/10V", C0402, net, "GND")
        if rbot:
            pg.passive("R", x + g(9), y + g(16), rbot, R0402, net, "GND")

    pg.text("ch0=SYS（非 VIN）；直连路 1 kΩ；分压路源阻；每路 100 nF；ch15=ILM+1 nF；+VA/REF 由 3.3V_ALWAYS 先上电",
            g(18), g(262), size=1.27)
    for i in range(4):
        pg.passive("R", g(22 + 14 * i), g(244), "100k", R0402, f"ADC_GPIO{i}", "GND")
    return pg
