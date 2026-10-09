"""Page 03: RF / clock power — TPS62916 1P3_RF, TPS62913 ×3 PRE/SSD, NCV59744 ×6.

Sources: power-sequence §2/§3, small-parts-lock §3.2–§3.3 / §6.1, ncv59744-eval,
passive-cap-policy §2; TPS62913 / TPS62916 / NCV59744 datasheets (VFB 0.8 V).
"""
from pagekit import C0402, C0603, C0805, C1210, R0402, Page, g

RC_START = (400, 400)
L_XGL = "pascal:L_Coilcraft_XGL4020"
L_MAPI = "pascal:L_Wurth_WE-MAPI_4020"
BLM31 = "pascal:L_Murata_BLM31KN_1206"
BLM18 = "pascal:L_Murata_BLM18KG_0603"
FBMJ = "pascal:L_TaiyoYuden_FBMJ2125_0805"
FP_62916 = "pascal:TI_RPY0014A_VQFN-HR-14_3x2.5mm"
FP_62913 = "pascal:TI_RPU0010A_VQFN-HR-10_2x2mm"
FP_59744 = "pascal:onsemi_485DB_QFN-20-1EP_5x5mm_P0.65mm_EP3.3x3.3mm"


def buck62913(pg, ref, x, y, *, title, vout, Rtop, Rbot, sconf, en_net, pg_net, Lref,
              n_cout=2, Cout="22uF/25V"):
    """TPS62913: S-CONF to GND=1 MHz or VIN=2.2 MHz (Table 7-1)."""
    pg.box(x - g(18), y - g(16), x + g(70), y + g(22), title)
    U = pg.part("pascal:TPS62913RPUR", x, y, ref, "TPS62913RPUR", FP_62913)
    pg.pins(U, {
        "6": "SYS", "1": en_net, "10": ("GND" if sconf == "GND" else "SYS"),
        "8": f"{ref}_SS", "4": "GND", "7": "GND",
        "2": f"{ref}_SW", "3": vout, "9": f"{ref}_FB", "5": pg_net,
    }, n=1, keep=("6", "1", "10", "3", "4", "7"))
    pg.passive("C", x - g(14), y - g(8), "10uF/50V", C1210, "SYS", "GND")
    pg.passive("C", x - g(14), y + g(4), "10uF/50V", C1210, "SYS", "GND")
    pg.passive("L", x + g(16), y - g(6), "2.2uH", L_MAPI, f"{ref}_SW", vout, ref=Lref, horiz=True)
    pg.passive("R", x + g(32), y - g(6), Rtop, R0402, vout, f"{ref}_FB")
    pg.passive("R", x + g(32), y, Rbot, R0402, f"{ref}_FB", "GND")
    pg.passive("C", x + g(16), y + g(8), "470nF/10V", C0402, f"{ref}_SS", "GND")
    for k in range(n_cout):
        pg.passive("C", x + g(46 + 12 * k), y - g(6), Cout, C1210, vout, "GND")
    pg.passive("R", x + g(46), y + g(10), "100k", R0402, vout, pg_net)
    pg.flag(vout, x + g(58), y - g(14))
    return U


def buck62916(pg, x, y):
    pg.box(x - g(18), y - g(18), x + g(90), y + g(28), "TPS62916 → 1P3_RF 1.315 V（1 MHz，RF_EN）")
    U = pg.part("pascal:TPS62916QRPYRQ1", x, y, "U0301", "TPS62916QRPYRQ1", FP_62916)
    pg.pins(U, {
        "8": "SYS", "12": "SYS", "7": "PWRCTL.RF_EN", "6": "GND",  # S-CONF=GND → 1 MHz
        "2": "U0301_SS", "9": "GND", "11": "GND",
        "10": "U0301_SW", "13": "U0301_SW", "14": "U0301_BOOT",
        "4": "1P3_RF", "3": "U0301_FB", "1": "GND", "5": "PG_1P3",
    }, n=1, keep=("8", "12", "7", "6", "9", "11", "1", "4", "10", "13"))
    pg.passive("C", x - g(14), y - g(10), "10uF/50V", C1210, "SYS", "GND")
    pg.passive("C", x - g(14), y + g(2), "10uF/50V", C1210, "SYS", "GND")
    pg.passive("L", x + g(18), y - g(8), "1uH", L_XGL, "U0301_SW", "1P3_RF", ref="L0301", horiz=True)
    pg.passive("C", x + g(18), y + g(6), "100nF/25V", C0402, "U0301_BOOT", "U0301_SW")
    pg.passive("R", x + g(36), y - g(8), "3.16k 1%", R0402, "1P3_RF", "U0301_FB")  # 1.315 V
    pg.passive("R", x + g(36), y, "4.99k 1%", R0402, "U0301_FB", "GND")
    pg.passive("C", x + g(18), y + g(14), "470nF/10V", C0402, "U0301_SS", "GND")
    for k in range(4):
        pg.passive("C", x + g(50 + 12 * k), y - g(8), "22uF/10V", C0805, "1P3_RF", "GND")
    pg.passive("R", x + g(50), y + g(10), "100k", R0402, "1P3_RF", "PG_1P3")
    pg.passive("R", x - g(14), y + g(14), "100k", R0402, "PWRCTL.RF_EN", "GND")
    pg.flag("1P3_RF", x + g(70), y - g(16))
    return U


def ldo59744(pg, ref, x, y, *, title, vin, vbias, vout, Rtop, Rbot, en_net, pg_net=None):
    pg.box(x - g(14), y - g(14), x + g(52), y + g(18), title)
    U = pg.part("pascal:NCV59744MNADJTBG", x, y, ref, "NCV59744MNADJTBG", FP_59744)
    pins = {
        "5": vin, "6": vin, "7": vin, "8": vin, "10": vbias, "11": en_net,
        "12": "GND", "21": "GND",
        "1": vout, "18": vout, "19": vout, "20": vout,
        "16": f"{ref}_FB", "15": f"{ref}_SS", "9": pg_net,
        "2": "GND", "3": "GND", "4": "GND", "13": "GND", "14": "GND", "17": "GND",
    }
    pg.pins(U, pins, n=1, keep=("5", "10", "11"))
    pg.passive("C", x - g(12), y - g(8), "10uF/10V", C0603, vin, "GND")
    pg.passive("C", x - g(12), y + g(6), "1uF/10V", C0402, vbias, "GND")
    pg.passive("R", x + g(16), y - g(8), Rtop, R0402, vout, f"{ref}_FB")
    pg.passive("R", x + g(16), y, Rbot, R0402, f"{ref}_FB", "GND")
    pg.passive("C", x + g(28), y - g(8), "22uF/10V", C0805, vout, "GND")
    pg.passive("C", x + g(28), y + g(4), "10nF/10V", C0402, f"{ref}_SS", "GND")
    if pg_net:
        pg.passive("R", x + g(40), y + g(8), "100k", R0402, vout, pg_net)
    pg.flag(vout, x + g(40), y - g(12))
    return U


def draw(sheet, inst):
    pg = Page(sheet, inst, RC_START)
    pg.text("SYS → 射频 / 时钟。时序：SYS_PG→RC→3V6→PG→2V1；RF_EN→1P3→PG→四颗 LDO；OCXO_EN / SSD_PWR_EN 独立。",
            g(16), g(16), size=1.5)
    pg.text("VFB 全系 0.8 V。TPS62913 S-CONF：GND=1 MHz，接 SYS=2.2 MHz。NCV59744：1.8 V 三路 VBIAS=3V6；3.3 V 三路 VBIAS=5V_BIAS。",
            g(16), g(18), size=1.5)

    # ---- TPS62913 ×3 ----
    # #2 3V6 first (SYS_PG + RC)
    pg.box(g(14), g(22), g(100), g(42), "3V6 EN ← SYS_PG × RC≈10 ms")
    pg.passive("R", g(36), g(32), "100k", R0402, "SYS_PG", "EN_3V6")
    pg.passive("C", g(52), g(32), "100nF/10V", C0402, "EN_3V6", "GND")

    buck62913(pg, "U0302", g(40), g(62), title="TPS62913 #2 → 3V6_PRE（2.2 MHz）",
              vout="3V6_PRE", Rtop="17.4k 1%", Rbot="4.99k 1%", sconf="VIN",
              en_net="EN_3V6", pg_net="PG_3V6", Lref="L0302", Cout="22uF/25V", n_cout=2)
    buck62913(pg, "U0303", g(140), g(62), title="TPS62913 #1 → 2V1_PRE（1 MHz，EN←PG_3V6）",
              vout="2V1_PRE", Rtop="8.06k 1%", Rbot="4.99k 1%", sconf="GND",
              en_net="PG_3V6", pg_net="PG_2V1", Lref="L0303", Cout="100uF/6.3V", n_cout=2)
    buck62913(pg, "U0304", g(240), g(62), title="TPS62913 #3 → 3V3_SSD（2.2 MHz，SSD_PWR_EN）",
              vout="3V3_SSD", Rtop="15.8k 1%", Rbot="4.99k 1%", sconf="VIN",
              en_net="PWRCTL.SSD_PWR_EN", pg_net="PG_SSD", Lref="L0304",
              Cout="22uF/25V", n_cout=4)
    pg.passive("R", g(260), g(90), "4.7k", R0402, "PWRCTL.SSD_PWR_EN", "GND")

    # ---- TPS62916 + 9009 ferrites ----
    buck62916(pg, g(40), g(120))
    pg.box(g(140), g(104), g(310), g(148), "1P3_RF → 9009 1.3 V 子域（small-parts-lock §6.1）")
    pg.passive("L", g(160), g(118), "BLM31KN121", BLM31, "1P3_RF", "VDDD1P3_DIG", ref="FB0301", horiz=True)
    pg.passive("L", g(160), g(132), "BLM31KN121", BLM31, "1P3_RF", "VDDA1P3_ANLG", ref="FB0302", horiz=True)
    pg.passive("R", g(200), g(118), "0", R0402, "VDDA1P3_ANLG", "VDDA1P3_BB")
    pg.passive("R", g(214), g(118), "0", R0402, "VDDA1P3_ANLG", "VDDA1P3_RX_TX")
    pg.passive("R", g(228), g(118), "0", R0402, "VDDA1P3_ANLG", "VDDA1P3_DES")
    pg.passive("L", g(200), g(132), "FBMJ2125HS420", FBMJ, "VDDA1P3_ANLG", "VDDA1P3_SER", ref="FB0303", horiz=True)
    pg.passive("R", g(242), g(132), "0", R0402, "VDDA1P3_ANLG", "VDDA1P3_RX_RF")
    pg.passive("R", g(256), g(132), "0", R0402, "VDDA1P3_ANLG", "VDDA1P3_RF_LO")
    pg.passive("R", g(270), g(132), "0.1", R0402, "VDDA1P3_ANLG", "VDDA1P3_RF_LO_SENSE", dnp=True)
    pg.text("RF_LO 旁路 0.1 Ω DNP 测流位；RX_RF 另留 0402 DNP", g(148), g(144), size=1.27)

    # ---- NCV59744 ×6 ----
    # 1.8 V trio: VIN=2V1, VBIAS=3V6; EN from PG_1P3 except AD9545 from PG_2V1
    ldo59744(pg, "U0305", g(40), g(176), title="1.8V_TX",
             vin="2V1_PRE", vbias="3V6_PRE", vout="1.8V_TX",
             Rtop="12.4k 1%", Rbot="10.0k 1%", en_net="PG_1P3")
    ldo59744(pg, "U0306", g(120), g(176), title="1.8V_BB+IF",
             vin="2V1_PRE", vbias="3V6_PRE", vout="1.8V_BB+IF",
             Rtop="12.4k 1%", Rbot="10.0k 1%", en_net="PG_1P3")
    ldo59744(pg, "U0307", g(200), g(176), title="1.8V_AD9545（EN←PG_2V1）",
             vin="2V1_PRE", vbias="3V6_PRE", vout="1.8V_AD9545",
             Rtop="12.4k 1%", Rbot="10.0k 1%", en_net="PG_2V1")

    # 3.3 V trio: VIN=3V6, VBIAS=5V_BIAS
    ldo59744(pg, "U0308", g(40), g(220), title="3P3V_CLK1",
             vin="3V6_PRE", vbias="5V_BIAS", vout="3P3V_CLK1",
             Rtop="31.6k 1%", Rbot="10.0k 1%", en_net="PG_1P3")
    pg.passive("L", g(90), g(232), "BLM18KG471", BLM18, "3P3V_CLK1", "VDDA_3P3", ref="FB0304", horiz=True)
    ldo59744(pg, "U0309", g(140), g(220), title="3P3V_VCXO",
             vin="3V6_PRE", vbias="5V_BIAS", vout="3P3V_VCXO",
             Rtop="31.6k 1%", Rbot="10.0k 1%", en_net="PG_1P3")
    ldo59744(pg, "U0310", g(240), g(220), title="3P3V_OCXO（OCXO_EN）",
             vin="3V6_PRE", vbias="5V_BIAS", vout="3P3V_OCXO",
             Rtop="31.6k 1%", Rbot="10.0k 1%", en_net="PWRCTL.OCXO_EN")
    pg.passive("R", g(260), g(248), "4.7k", R0402, "PWRCTL.OCXO_EN", "GND")

    pg.text("NC 脚接 GND；每路 BIAS 就近 1 µF。1P3 PG 同时开 TX / BB+IF / CLK1 / VCXO。", g(16), g(254), size=1.27)
    return pg
