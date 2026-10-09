"""Page 02b: core / GTH rails (MPM3860 + TPS82085 ×7), VCC_PSPLL, VCCO_HD_3V3, ADS7953.

Sources: power-sequence-2026-10-07 §3, passive-cap-policy §3, MPM3860 / TPS82085 / TPS72012 /
TPS22918 datasheets; power-architecture §4 (ADS7953 + REF3425；ch0 = SYS，10-08 审计).
PG open-drain pull-ups 47 kΩ → PG_PU; PG#7 ∧ PG#4 → PG_CORE.ENSW3.
"""
from pagekit import C0402, C0603, C0805, C1210, R0402, Page, g

RC_START = (300, 300)
C_POSCAP_D = "Capacitor_Tantalum_SMD:CP_EIA-7343-31_Kemet-D"
ADS_FP = "Package_SO:TSSOP-38_4.4x9.7mm_P0.5mm"
REF_FP = "pascal:TI_DBV0006A_SOT-23-6"


def t82085(pg, ref, x, y, *, vout, Rtop, Rbot, en_net, pg_net, Cout="22uF/10V", poscap=None):
    U = pg.part("pascal:TPS82085SILR", x, y, ref, "TPS82085SILR",
                "pascal:TI_SIL0008C_MicroSiP-8-1EP_2.8x3mm_P0.65mm_EP1.1x1.9mm_SMD")
    pg.pins(U, {"3": "5V_DIG", "4": "5V_DIG", "1": en_net, "5": "GND", "6": "GND", "9": "GND",
                "8": vout, "7": f"{ref}_FB", "2": pg_net}, n=1)
    pg.passive("C", x - g(16), y - g(6), "22uF/25V", C1210, "5V_DIG", "GND")
    pg.passive("R", x + g(16), y - g(6), Rtop, R0402, vout, f"{ref}_FB")
    pg.passive("R", x + g(16), y, Rbot, R0402, f"{ref}_FB", "GND")
    pg.passive("C", x + g(28), y - g(6), Cout, C0805, vout, "GND")
    if poscap:
        pg.passive("CP", x + g(40), y - g(6), poscap[0], poscap[1], vout, "GND", ref=poscap[2])
    pg.passive("R", x + g(30), y + g(10), "47k", R0402, "PG_PU", pg_net)
    return U


def adc_div(pg, x, y, rail, Rtop, Rbot, ch_net):
    """Divider mid = ADC channel net; 100 nF added by caller."""
    pg.passive("R", x, y, Rtop, R0402, rail, ch_net)
    pg.passive("R", x, y + g(6), Rbot, R0402, ch_net, "GND")


def adc_series(pg, x, y, rail, ch_net, Rser="1.00k"):
    pg.passive("R", x, y, Rser, R0402, rail, ch_net)


def draw(sheet, inst):
    pg = Page(sheet, inst, RC_START)
    pg.text("5V_DIG → 核电 / GTH。EN_CORE = 5V_DIG × 24.9k/(10.0+24.9)k ≈ 1.43 V → MPM3860 与 TPS82085 #6。",
            g(16), g(18), size=1.5)
    pg.text("PG 开漏全部 47 kΩ 上拉到 PG_PU（02 页）。PG#7 与 PG#4 短接 → PG_CORE.ENSW3 → 02 页 ENSW3。ADS7953 通道表 §4。",
            g(16), g(20), size=1.5)

    # ---- EN_CORE divider ----
    pg.box(g(14), g(26), g(90), g(54), "EN_CORE")
    pg.passive("R", g(36), g(36), "10.0k 1%", R0402, "5V_DIG", "EN_CORE")
    pg.passive("R", g(52), g(36), "24.9k 1%", R0402, "EN_CORE", "GND")
    pg.text("5 V → 1.43 V", g(18), g(48), size=1.27)

    # ---- MPM3860 ----
    pg.box(g(14), g(58), g(148), g(120), "MPM3860 → VCCINT 0.85 V")
    M = pg.part("pascal:MPM3860GQW-Z", g(56), g(86), "U0204", "MPM3860GQW-Z",
                "pascal:MPS_MPM3860_QFN-24_4x6mm")
    pg.pins(M, {
        "22": "5V_DIG", "6": "MPM_VCC", "16": "EN_CORE", "19": "MPM_SS",
        "18": "GND", "1": "GND", "2": "GND", "3": "GND", "4": "GND", "5": "GND", "24": "GND",
        "9": "VCCINT", "10": "VCCINT", "11": "VCCINT", "12": "VCCINT",
        "17": "MPM_FB", "20": "PG_MPM", "21": "PG_MPM",
        "7": "MPM_SW", "8": "MPM_SW", "13": "MPM_SW", "14": "MPM_SW", "23": "MPM_SW", "15": "MPM_BST",
    }, n=1)
    pg.passive("C", g(28), g(68), "22uF/25V", C1210, "5V_DIG", "GND")
    pg.passive("C", g(40), g(68), "22uF/25V", C1210, "5V_DIG", "GND")
    pg.passive("C", g(28), g(106), "100nF/10V", C0402, "MPM_VCC", "GND")
    pg.passive("C", g(96), g(68), "22uF/10V", C0805, "VCCINT", "GND")
    pg.passive("C", g(108), g(68), "22uF/10V", C0805, "VCCINT", "GND")
    pg.passive("C", g(120), g(68), "22uF/10V", C0805, "VCCINT", "GND")
    pg.passive("C", g(132), g(68), "22uF/10V", C0805, "VCCINT", "GND")
    pg.passive("CP", g(108), g(84), "220uF/6.3V", C_POSCAP_D, "VCCINT", "GND", ref="C0390")
    pg.text("6TPE220MI", g(102), g(96), size=1.27)
    pg.passive("R", g(96), g(106), "10.0k 1%", R0402, "VCCINT", "MPM_FB")
    pg.passive("R", g(108), g(106), "24.0k 1%", R0402, "MPM_FB", "GND")
    pg.passive("C", g(120), g(106), "22nF/10V", C0402, "MPM_SS", "GND")
    pg.passive("C", g(132), g(106), "100nF/25V", C0402, "MPM_BST", "MPM_SW")
    pg.conn(M, "7", "MPM_SW", 1)
    pg.passive("R", g(96), g(116), "47k", R0402, "PG_PU", "PG_MPM")

    # ---- TPS82085 chain (wider spacing) ----
    pg.box(g(154), g(26), g(318), g(168), "TPS82085 ×7（EN / PG 链）")
    t82085(pg, "U0205", g(178), g(48), vout="VCC_PSINTLP", Rtop="6.34k 1%", Rbot="100k 1%",
           en_net="EN_CORE", pg_net="PG6")
    t82085(pg, "U0206", g(248), g(48), vout="VCC_PSINTFP", Rtop="6.34k 1%", Rbot="100k 1%",
           en_net="PG6", pg_net="PG5",
           poscap=("68uF/4V", "Capacitor_Tantalum_SMD:CP_EIA-3528-21_Kemet-B", "C0391"))
    t82085(pg, "U0207", g(178), g(88), vout="VCCINT_IO", Rtop="6.34k 1%", Rbot="100k 1%",
           en_net="PG_MPM", pg_net="PG_CORE.ENSW3")
    t82085(pg, "U0208", g(248), g(88), vout="VCCINT_VCU", Rtop="10.0k 1%", Rbot="80.6k 1%",
           en_net="PG_MPM", pg_net="PG_VCU")
    t82085(pg, "U0209", g(178), g(128), vout="MGTAVCC", Rtop="10.0k 1%", Rbot="80.6k 1%",
           en_net="PG_MPM", pg_net="PG2")
    t82085(pg, "U0210", g(248), g(128), vout="MGTAVTT", Rtop="10.0k 1%", Rbot="20.0k 1%",
           en_net="PG2", pg_net="PG_MGTAVTT")
    t82085(pg, "U0211", g(178), g(158), vout="PS_MGTRAVCC", Rtop="6.34k 1%", Rbot="100k 1%",
           en_net="PG5", pg_net="PG_CORE.ENSW3")
    pg.text("PG#7 ∧ PG#4：U0207 / U0211 → PG_CORE.ENSW3", g(158), g(164), size=1.27)

    # ---- TPS72012 + TPS22918 ----
    pg.box(g(14), g(124), g(148), g(168), "VCC_PSPLL · VCCO_HD_3V3")
    P = pg.part("pascal:TPS72012QDRVRQ1", g(48), g(144), "U0201", "TPS72012QDRVRQ1",
                "pascal:TI_DRV0006A_WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm")
    pg.pins(P, {"6": "1.8V_DIG", "4": "5V_DIG", "3": "5V_DIG", "5": "GND", "7": "GND",
                "1": "VCC_PSPLL", "2": None}, n=1, keep=("4", "3", "6"))
    pg.passive("C", g(28), g(134), "1uF/10V", C0402, "1.8V_DIG", "GND")
    pg.passive("C", g(68), g(134), "2.2uF/10V", C0402, "VCC_PSPLL", "GND")
    pg.passive("C", g(28), g(156), "100nF/10V", C0402, "5V_DIG", "GND")

    H = pg.part("pascal:TPS22918DBVR", g(108), g(144), "U0501", "TPS22918DBVR",
                "pascal:TI_DBV0006A_SOT-23-6")
    pg.pins(H, {"1": "3.3V_DIG", "3": "1.8V_DIG", "4": "HD_CT", "2": "GND",
                "6": "VCCO_HD_3V3", "5": None}, n=1, keep=("1", "3"))
    pg.passive("C", g(128), g(134), "1000pF/50V", C0402, "HD_CT", "GND")
    pg.passive("C", g(128), g(156), "10uF/10V", C0603, "VCCO_HD_3V3", "GND")

    # ---- ADS7953 + REF3425 ----
    pg.box(g(14), g(174), g(318), g(268), "ADS7953-Q1 轨监测 + REF3425（Range 1 = 0–2.5 V）")
    R = pg.part("pascal:REF3425IDBVR", g(48), g(198), "U0212", "REF3425IDBVR", REF_FP)
    pg.pins(R, {"4": "REF_IN", "3": "REF_IN", "1": "GND", "2": "GND",
                "6": "ADC_REFP", "5": "ADC_REFP"}, n=1, keep=("4", "3"))
    pg.passive("R", g(28), g(186), "10.0", R0402, "3.3V_DIG", "REF_IN")
    pg.passive("C", g(28), g(210), "1uF/10V", C0402, "REF_IN", "GND")
    pg.passive("C", g(68), g(186), "10uF/6.3V", C0603, "ADC_REFP", "GND")
    pg.passive("C", g(80), g(186), "100nF/10V", C0402, "ADC_REFP", "GND")
    pg.text("开尔文：OUT_F/S→REFP；GND_F/S→AGND", g(18), g(220), size=1.27)

    A = pg.part("pascal:ADS7953-Q1", g(130), g(220), "U0213", "ADS7953QDBTRQ1", ADS_FP)
    gnd_keep = ("3", "9", "6", "10", "19", "20", "30", "35")
    pg.pins(A, {
        "5": "3.3V_DIG", "29": "3.3V_DIG", "36": "VCCO_HD_3V3",
        "4": "ADC_REFP", "3": "GND",
        "7": "ADC_MXO", "8": "ADC_MXO", "9": "GND",
        "31": "ADC_SPI.CSN", "32": "ADC_SPI.SCLK", "33": "ADC_SPI.SDI", "34": "ADC_SPI.SDO",
        "37": None, "38": None, "1": None, "2": None,
        "6": "GND", "10": "GND", "19": "GND", "20": "GND", "30": "GND", "35": "GND",
        "28": "ADC_CH0", "27": "ADC_CH1", "26": "ADC_CH2", "25": "ADC_CH3",
        "24": "ADC_CH4", "23": "ADC_CH5", "22": "ADC_CH6", "21": "ADC_CH7",
        "18": "ADC_CH8", "17": "ADC_CH9", "16": "ADC_CH10", "15": "ADC_CH11",
        "14": "ADC_CH12", "13": "ADC_CH13", "12": "ADC_CH14", "11": "ADC_CH15",
    }, n=1, keep=("5", "36") + gnd_keep)
    pg.passive("C", g(110), g(186), "100nF/10V", C0402, "3.3V_DIG", "GND")
    pg.passive("C", g(110), g(198), "100nF/10V", C0402, "VCCO_HD_3V3", "GND")

    # channel input networks (right of ADC): col0 dividers / series, col1 caps at CH
    # ch0 SYS 100k/14.3k; ch1 5V_DIG 15/10; ch2 2V1 direct; ch3 3V6 10/10;
    # ch4..7,9..12 direct; ch8/13/14 10/10; ch15 ILM 1k+1nF
    ch_y0 = g(186)
    # left column of networks
    adc_div(pg, g(200), ch_y0, "SYS", "100k 1%", "14.3k 1%", "ADC_CH0")
    adc_div(pg, g(200), ch_y0 + g(14), "5V_DIG", "15.0k 1%", "10.0k 1%", "ADC_CH1")
    adc_series(pg, g(200), ch_y0 + g(28), "2V1_PRE", "ADC_CH2")
    adc_div(pg, g(200), ch_y0 + g(36), "3V6_PRE", "10.0k 1%", "10.0k 1%", "ADC_CH3")
    adc_series(pg, g(200), ch_y0 + g(50), "VCCINT", "ADC_CH4")
    adc_series(pg, g(200), ch_y0 + g(58), "VCC_PSINTFP", "ADC_CH5")
    adc_series(pg, g(200), ch_y0 + g(66), "1.1V", "ADC_CH6")
    adc_series(pg, g(200), ch_y0 + g(74), "1.8V_DIG", "ADC_CH7")

    adc_div(pg, g(250), ch_y0, "3.3V_DIG", "10.0k 1%", "10.0k 1%", "ADC_CH8")
    adc_series(pg, g(250), ch_y0 + g(14), "MGTAVCC", "ADC_CH9")
    adc_series(pg, g(250), ch_y0 + g(22), "MGTAVTT", "ADC_CH10")
    adc_series(pg, g(250), ch_y0 + g(30), "1P3_RF", "ADC_CH11")
    adc_series(pg, g(250), ch_y0 + g(38), "1.8V_TX", "ADC_CH12")
    adc_div(pg, g(250), ch_y0 + g(46), "3P3V_CLK1", "10.0k 1%", "10.0k 1%", "ADC_CH13")
    adc_div(pg, g(250), ch_y0 + g(60), "3P3V_OCXO", "10.0k 1%", "10.0k 1%", "ADC_CH14")
    pg.passive("R", g(250), ch_y0 + g(74), "1.00k", R0402, "ILM", "ADC_CH15")
    pg.passive("C", g(264), ch_y0 + g(74), "1nF/50V", C0402, "ADC_CH15", "GND")

    # 100 nF on each CH except ch15 (1 nF above)
    for ch in range(15):
        col = g(220) if ch < 8 else g(270)
        row = {0: 0, 1: 14, 2: 28, 3: 36, 4: 50, 5: 58, 6: 66, 7: 74,
               8: 0, 9: 14, 10: 22, 11: 30, 12: 38, 13: 46, 14: 60}[ch]
        pg.passive("C", col, ch_y0 + g(row) + g(3), "100nF/10V", C0402, f"ADC_CH{ch}", "GND")

    pg.text("ch0=SYS（非 VIN）；直连路 1 kΩ；分压路源阻；每路 100 nF；ch15=ILM+1 nF", g(18), g(262), size=1.27)
    return pg
