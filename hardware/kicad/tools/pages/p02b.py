"""Page 02b: core / GTH rails (MPM3860 + TPS82085 ×7), VCC_PSPLL, VCCO_HD_3V3, ADS7953.

Sources: power-sequence-2026-10-07 §3, passive-cap-policy §3, MPM3860 / TPS82085 / TPS72012 /
TPS22918 datasheets. PG open-drain pull-ups 47 kΩ → PG_PU; PG#7 ∧ PG#4 → PG_CORE.ENSW3.
"""
from pagekit import C0402, C0603, C0805, C1210, R0402, Page, g

RC_START = (300, 300)
C_POSCAP_D = "Capacitor_Tantalum_SMD:CP_EIA-7343-31_Kemet-D"
C_POSCAP_B = "Capacitor_Tantalum_SMD:CP_EIA-7343-20_Kemet-V"  # 4TPB68M is B case ≈ EIA 3528-21; use V as close
# 4TPB68M is B case (EIA 3528); KiCad has CP_EIA-3528-21_Kemet-B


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


def draw(sheet, inst):
    pg = Page(sheet, inst, RC_START)
    pg.text("5V_DIG → 核电 / GTH。EN_CORE = 5V_DIG × 24.9k/(10.0+24.9)k ≈ 1.43 V → MPM3860 与 TPS82085 #6。",
            g(16), g(18), size=1.5)
    pg.text("PG 开漏全部 47 kΩ 上拉到 PG_PU（02 页）。PG#7 与 PG#4 短接 → PG_CORE.ENSW3 → 02 页 ENSW3。",
            g(16), g(20), size=1.5)

    # ---- EN_CORE divider ----
    pg.box(g(14), g(26), g(90), g(56), "EN_CORE")
    pg.passive("R", g(36), g(38), "10.0k 1%", R0402, "5V_DIG", "EN_CORE")
    pg.passive("R", g(52), g(38), "24.9k 1%", R0402, "EN_CORE", "GND")
    pg.text("5 V → 1.43 V", g(18), g(50), size=1.27)

    # ---- MPM3860 ----
    pg.box(g(14), g(60), g(150), g(126), "MPM3860 → VCCINT 0.85 V")
    M = pg.part("pascal:MPM3860GQW-Z", g(60), g(90), "U0204", "MPM3860GQW-Z",
                "pascal:MPS_MPM3860_QFN-24_4x6mm")
    pg.pins(M, {
        "22": "5V_DIG", "6": "MPM_VCC", "16": "EN_CORE", "19": "MPM_SS",
        "18": "GND", "1": "GND", "2": "GND", "3": "GND", "4": "GND", "5": "GND", "24": "GND",
        "9": "VCCINT", "10": "VCCINT", "11": "VCCINT", "12": "VCCINT",
        "17": "MPM_FB", "20": "PG_MPM", "21": "PG_MPM",
        "7": "MPM_SW", "8": "MPM_SW", "13": "MPM_SW", "14": "MPM_SW", "23": "MPM_SW", "15": "MPM_BST",
    }, n=1)
    pg.passive("C", g(30), g(70), "22uF/25V", C1210, "5V_DIG", "GND")
    pg.passive("C", g(42), g(70), "22uF/25V", C1210, "5V_DIG", "GND")
    pg.passive("C", g(30), g(110), "100nF/10V", C0402, "MPM_VCC", "GND")
    pg.passive("C", g(100), g(70), "22uF/10V", C0805, "VCCINT", "GND")
    pg.passive("C", g(112), g(70), "22uF/10V", C0805, "VCCINT", "GND")
    pg.passive("C", g(124), g(70), "22uF/10V", C0805, "VCCINT", "GND")
    pg.passive("C", g(136), g(70), "22uF/10V", C0805, "VCCINT", "GND")
    pg.passive("CP", g(112), g(86), "220uF/6.3V", C_POSCAP_D, "VCCINT", "GND", ref="C0390")
    pg.text("6TPE220MI", g(106), g(98), size=1.27)
    pg.passive("R", g(100), g(110), "10.0k 1%", R0402, "VCCINT", "MPM_FB")
    pg.passive("R", g(112), g(110), "24.0k 1%", R0402, "MPM_FB", "GND")
    pg.passive("C", g(124), g(110), "22nF/10V", C0402, "MPM_SS", "GND")
    pg.passive("C", g(136), g(110), "100nF/25V", C0402, "MPM_BST", "MPM_SW")
    pg.conn(M, "7", "MPM_SW", 1)
    pg.passive("R", g(100), g(122), "47k", R0402, "PG_PU", "PG_MPM")

    # ---- TPS82085 chain ----
    # #6 PSINTLP ← EN_CORE；PG6 → #5 EN
    # #5 PSINTFP ← PG6；PG5 → #4 EN
    # #7 INT_IO ← PG_MPM；PG7
    # #1 VCU ← PG_MPM
    # #2 MGTAVCC ← PG_MPM；PG2 → #3 EN
    # #3 MGTAVTT ← PG2
    # #4 PS_MGTRAVCC ← PG5
    pg.box(g(156), g(26), g(320), g(176), "TPS82085 ×7（EN / PG 链）")
    # row 1
    t82085(pg, "U0205", g(180), g(50), vout="VCC_PSINTLP", Rtop="6.34k 1%", Rbot="100k 1%",
           en_net="EN_CORE", pg_net="PG6")
    t82085(pg, "U0206", g(250), g(50), vout="VCC_PSINTFP", Rtop="6.34k 1%", Rbot="100k 1%",
           en_net="PG6", pg_net="PG5",
           poscap=("68uF/4V", "Capacitor_Tantalum_SMD:CP_EIA-3528-21_Kemet-B", "C0391"))
    t82085(pg, "U0207", g(180), g(90), vout="VCCINT_IO", Rtop="6.34k 1%", Rbot="100k 1%",
           en_net="PG_MPM", pg_net="PG_CORE.ENSW3")
    t82085(pg, "U0208", g(250), g(90), vout="VCCINT_VCU", Rtop="10.0k 1%", Rbot="80.6k 1%",
           en_net="PG_MPM", pg_net="PG_VCU")  # PG unused
    t82085(pg, "U0209", g(180), g(130), vout="MGTAVCC", Rtop="10.0k 1%", Rbot="80.6k 1%",
           en_net="PG_MPM", pg_net="PG2")
    t82085(pg, "U0210", g(250), g(130), vout="MGTAVTT", Rtop="10.0k 1%", Rbot="20.0k 1%",
           en_net="PG2", pg_net="PG_MGTAVTT")
    t82085(pg, "U0211", g(180), g(162), vout="PS_MGTRAVCC", Rtop="6.34k 1%", Rbot="100k 1%",
           en_net="PG5", pg_net="PG_CORE.ENSW3")

    pg.text("PG#7 ∧ PG#4 线与：U0207 / U0211 PG → PG_CORE.ENSW3（各 47k→PG_PU）", g(160), g(172), size=1.27)

    # ---- TPS72012 + TPS22918 ----
    pg.box(g(14), g(132), g(150), g(176), "VCC_PSPLL · VCCO_HD_3V3")
    P = pg.part("pascal:TPS72012QDRVRQ1", g(50), g(152), "U0201", "TPS72012QDRVRQ1",
                "pascal:TI_DRV0006A_WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm")
    pg.pins(P, {"6": "1.8V_DIG", "4": "5V_DIG", "3": "5V_DIG", "5": "GND", "7": "GND",
                "1": "VCC_PSPLL", "2": None}, n=1, keep=("4", "3", "6"))
    pg.passive("C", g(30), g(142), "1uF/10V", C0402, "1.8V_DIG", "GND")
    pg.passive("C", g(70), g(142), "2.2uF/10V", C0402, "VCC_PSPLL", "GND")
    pg.passive("C", g(30), g(164), "100nF/10V", C0402, "5V_DIG", "GND")

    H = pg.part("pascal:TPS22918DBVR", g(110), g(152), "U0501", "TPS22918DBVR",
                "pascal:TI_DBV0006A_SOT-23-6")
    pg.pins(H, {"1": "3.3V_DIG", "3": "1.8V_DIG", "4": "HD_CT", "2": "GND",
                "6": "VCCO_HD_3V3", "5": None}, n=1, keep=("1", "3"))
    pg.passive("C", g(130), g(142), "1000pF/50V", C0402, "HD_CT", "GND")
    pg.passive("C", g(130), g(164), "10uF/10V", C0603, "VCCO_HD_3V3", "GND")
    return pg
