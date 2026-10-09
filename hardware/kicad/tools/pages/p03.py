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
    """TPS62913: S-CONF goes to {ref}_SCONF; its resistor to GND is placed by draw() (Table 7-1).
    Columns (grid from x): Cin −34 | IC 0 | L +36 | FB +50 | Cout +64… ; box −40 … +68+12·n."""
    x1, x2 = x - g(40), x + g(68 + 12 * n_cout)
    pg.box(x1, y - g(20), x2, y + g(34), title)
    U = pg.part("pascal:TPS62913RPUR", x, y, ref, "TPS62913RPUR", FP_62913)
    pg.pins(U, {
        "6": "SYS", "1": en_net, "10": f"{ref}_SCONF",
        "8": f"{ref}_SS", "4": "GND", "7": "GND",
        "2": f"{ref}_SW", "3": vout, "9": f"{ref}_FB", "5": pg_net,
    }, n=1, keep=("6", "1", "10", "3", "4", "7"))
    pg.passive("C", x - g(34), y - g(4), "10uF/50V", C1210, "SYS", "GND")
    pg.passive("C", x - g(34), y + g(22), "10uF/50V", C1210, "SYS", "GND")
    pg.passive("L", x + g(36), y - g(6), "2.2uH", L_MAPI, f"{ref}_SW", vout, ref=Lref, horiz=True)
    pg.passive("R", x + g(50), y - g(4), Rtop, R0402, vout, f"{ref}_FB")
    pg.passive("R", x + g(50), y + g(8), Rbot, R0402, f"{ref}_FB", "GND")
    pg.passive("C", x + g(24), y + g(14), "470nF/10V", C0402, f"{ref}_SS", "GND")
    for k in range(n_cout):
        pg.passive("C", x + g(64 + 12 * k), y - g(4), Cout, C1210, vout, "GND")
    pg.passive("R", x + g(64), y + g(18), "47k", R0402, "PG_PU", pg_net)
    pg.flag(vout, x + g(74), y + g(24))
    return U


def buck62916(pg, x, y):
    """Columns: Cin −34 | IC 0 | BOOT +26 | L +40 | FB +54 | Cout +68…+104; box −40 … +116."""
    pg.box(x - g(40), y - g(22), x + g(124), y + g(34), "TPS62916 → 1P3_RF 1.315 V（1 MHz，RF_EN）")
    U = pg.part("pascal:TPS62916QRPYRQ1", x, y, "U0301", "TPS62916QRPYRQ1", FP_62916)
    pg.pins(U, {
        "8": "SYS", "12": "SYS", "7": "PWRCTL.RF_EN", "6": "GND",  # S-CONF=GND → 1 MHz
        "2": "U0301_SS", "9": "GND", "11": "GND",
        "10": "U0301_SW", "13": "U0301_SW", "14": "U0301_BOOT",
        "4": "1P3_RF", "3": "U0301_FB", "1": "GND", "5": "PG_1P3",
    }, n=1, keep=("7", "6", "2", "1", "4", "10", "13"))
    pg.passive("C", x - g(34), y - g(6), "10uF/50V", C1210, "SYS", "GND")
    pg.passive("C", x - g(34), y + g(20), "10uF/50V", C1210, "SYS", "GND")
    pg.passive("L", x + g(40), y - g(8), "1uH", L_XGL, "U0301_SW", "1P3_RF", ref="L0301", horiz=True)
    pg.passive("C", x + g(26), y + g(10), "100nF/25V", C0402, "U0301_BOOT", "U0301_SW")
    pg.passive("R", x + g(54), y - g(6), "3.21k 1%", R0402, "1P3_RF", "U0301_FB")  # 1.315 V
    pg.passive("R", x + g(54), y + g(6), "4.99k 1%", R0402, "U0301_FB", "GND")
    pg.passive("C", x + g(40), y + g(16), "470nF/10V", C0402, "U0301_SS", "GND")
    for k in range(4):
        # TPS62916 COUT 有效值需 80–400 µF（含直流偏压降额）
        pg.passive("C", x + g(68 + 12 * k), y - g(6), "47uF/6.3V", C0805, "1P3_RF", "GND")
    pg.passive("R", x + g(68), y + g(18), "47k", R0402, "PG_PU", "PG_1P3")
    pg.passive("R", x + g(8), y + g(18), "100k", R0402, "PWRCTL.RF_EN", "GND")
    pg.flag("1P3_RF", x + g(80), y + g(24))
    return U


def ldo59744(pg, ref, x, y, *, title, vin, vbias, vout, Rtop, Rbot, en_net, pg_net=None, x2=62):
    """Columns: Cin/Cbias −34 | IC 0 | FB +26 | Cout/SS +40 | PG +52; box −40 … +x2."""
    pg.box(x - g(40), y - g(20), x + g(x2), y + g(34), title)
    U = pg.part("pascal:NCV59744MNADJTBG", x, y, ref, "NCV59744MNADJTBG", FP_59744, vdy=6.35)
    pins = {
        "5": vin, "6": vin, "7": vin, "8": vin, "10": vbias, "11": en_net,
        "12": "GND", "21": "GND",
        "1": vout, "18": vout, "19": vout, "20": vout,
        "16": f"{ref}_FB", "15": f"{ref}_SS", "9": pg_net,
        "2": "GND", "3": "GND", "4": "GND", "13": "GND", "14": "GND", "17": "GND",
    }
    pg.pins(U, pins, n=1, keep=("5", "10", "11"))
    pg.passive("C", x - g(34), y - g(4), "10uF/10V", C0603, vin, "GND")
    pg.passive("C", x - g(34), y + g(22), "1uF/10V", C0402, vbias, "GND")
    pg.passive("R", x + g(26), y - g(4), Rtop, R0402, vout, f"{ref}_FB")
    pg.passive("R", x + g(26), y + g(8), Rbot, R0402, f"{ref}_FB", "GND")
    pg.passive("C", x + g(40), y - g(4), "22uF/10V", C0805, vout, "GND")
    pg.passive("C", x + g(40), y + g(14), "10nF/10V", C0402, f"{ref}_SS", "GND")
    if pg_net:
        pg.passive("R", x + g(52), y + g(8), "100k", R0402, vout, pg_net)
    return U


def draw(sheet, inst):
    pg = Page(sheet, inst, RC_START)
    pg.text("SYS → 射频 / 时钟。时序：SYS_PG→RC→3V6→PG→2V1；RF_EN→1P3→PG→四颗 LDO；OCXO_EN / SSD_PWR_EN 独立。",
            g(16), g(16), size=1.5)
    pg.text("VFB 全系 0.8 V。TPS62913 S-CONF：18.2k=2.2 MHz、22.1k=1 MHz（均开输出放电）。NCV59744：1.8 V 三路 VBIAS=3V6；3.3 V 三路 VBIAS=5V_BIAS。",
            g(16), g(19), size=1.5)

    # ---- EN RC for 3V6 ----
    pg.box(g(14), g(24), g(88), g(44), "3V6 EN ← SYS_PG × RC≈10 ms")
    pg.passive("R", g(36), g(34), "100k", R0402, "SYS_PG", "EN_3V6")
    pg.passive("C", g(52), g(34), "100nF/10V", C0402, "EN_3V6", "GND")

    # ---- TPS62913 ×3：框宽 108 + 12·n，框间留 4 ----
    buck62913(pg, "U0302", g(54), g(68), title="TPS62913 #2 → 3V6_PRE（2.2 MHz）",
              vout="3V6_PRE", Rtop="17.4k 1%", Rbot="4.99k 1%", sconf="VIN",
              en_net="EN_3V6", pg_net="PG_3V6", Lref="L0302", Cout="47uF/10V", n_cout=2)
    buck62913(pg, "U0303", g(190), g(68), title="TPS62913 #1 → 2V1_PRE（1 MHz，EN←PG_3V6）",
              vout="2V1_PRE", Rtop="8.06k 1%", Rbot="4.99k 1%", sconf="GND",
              en_net="PG_3V6", pg_net="PG_2V1", Lref="L0303", Cout="100uF/6.3V", n_cout=2)
    buck62913(pg, "U0304", g(326), g(68), title="TPS62913 #3 → 3V3_SSD（2.2 MHz，SSD_PWR_EN）",
              vout="3V3_SSD", Rtop="15.8k 1%", Rbot="4.99k 1%", sconf="VIN",
              en_net="PWRCTL.SSD_PWR_EN", pg_net="PG_SSD", Lref="L0304",
              Cout="22uF/25V", n_cout=4)
    pg.passive("R", g(326 + 8), g(68 + 18), "4.7k", R0402, "PWRCTL.SSD_PWR_EN", "GND", ldir=(-1, 0))

    # ---- TPS62916 + 9009 ferrites ----
    buck62916(pg, g(54), g(144))
    X0, Y0 = g(184), g(118)
    pg.box(X0, Y0, X0 + g(196), Y0 + g(64), "1P3_RF → 9009 1.3 V 子域（small-parts-lock §6.1）")
    pg.passive("L", X0 + g(22), Y0 + g(14), "BLM31KN121", BLM31, "1P3_RF", "VDDD1P3_DIG", ref="FB0301", horiz=True)
    pg.passive("L", X0 + g(22), Y0 + g(34), "BLM31KN121", BLM31, "1P3_RF", "VDDA1P3_ANLG", ref="FB0302", horiz=True)
    for k, rail in enumerate(("VDDA1P3_BB", "VDDA1P3_RX_TX", "VDDA1P3_DES")):
        pg.passive("R", X0 + g(70 + 18 * k), Y0 + g(14), "0", R0402, "VDDA1P3_ANLG", rail)
    pg.passive("L", X0 + g(70), Y0 + g(36), "FBMJ2125HS420", FBMJ, "VDDA1P3_ANLG", "VDDA1P3_SER", ref="FB0303",
               horiz=True, stub=3)
    for k, (v, rail, d) in enumerate((("0", "VDDA1P3_RX_RF", False), ("0", "VDDA1P3_RF_LO", False),
                                      ("0.1 1%", "VDDA1P3_RF_LO", True), ("0.1 1%", "VDDA1P3_RX_RF", True))):
        pg.passive("R", X0 + g(104 + 20 * k), Y0 + g(34), v, R0402, "VDDA1P3_ANLG", rail, dnp=d)
    for i, rail in enumerate(("VDDD1P3_DIG", "VDDA1P3_ANLG", "VDDA1P3_BB", "VDDA1P3_RX_TX",
                              "VDDA1P3_DES", "VDDA1P3_SER", "VDDA1P3_RX_RF", "VDDA1P3_RF_LO")):
        pg.flag(rail, X0 + g(6 + 24 * i), Y0 + g(52))
    pg.text("RF_LO / RX_RF 各并 0.1 Ω DNP 测流位（与 0 Ω 二选一）", X0 + g(4), Y0 + g(61), size=1.27)

    # ---- NCV59744 ×6：框宽 102，列距 110 / 行距 48 ----
    ya, yb = g(212), g(270)
    ldo59744(pg, "U0305", g(54), ya, title="1.8V_TX",
             vin="2V1_PRE", vbias="3V6_PRE", vout="1.8V_TX",
             Rtop="12.4k 1%", Rbot="10.0k 1%", en_net="PG_1P3")
    ldo59744(pg, "U0306", g(164), ya, title="1.8V_BB+IF",
             vin="2V1_PRE", vbias="3V6_PRE", vout="1.8V_BB+IF",
             Rtop="12.4k 1%", Rbot="10.0k 1%", en_net="PG_1P3")
    ldo59744(pg, "U0307", g(274), ya, title="1.8V_AD9545（EN←PG_2V1）",
             vin="2V1_PRE", vbias="3V6_PRE", vout="1.8V_AD9545",
             Rtop="12.4k 1%", Rbot="10.0k 1%", en_net="PG_2V1")

    ldo59744(pg, "U0308", g(54), yb, title="3P3V_CLK1 → FB0304 → VDDA_3P3",
             vin="3V6_PRE", vbias="5V_BIAS", vout="3P3V_CLK1",
             Rtop="30.9k 1%", Rbot="9.88k 1%", en_net="PG_1P3", x2=76)
    pg.passive("L", g(54 + 58), yb + g(2), "BLM18KG471", BLM18, "3P3V_CLK1", "VDDA_3P3", ref="FB0304")
    pg.flag("VDDA_3P3", g(54 + 58), yb + g(18))
    ldo59744(pg, "U0309", g(178), yb, title="3P3V_VCXO",
             vin="3V6_PRE", vbias="5V_BIAS", vout="3P3V_VCXO",
             Rtop="30.9k 1%", Rbot="9.88k 1%", en_net="PG_1P3")
    ldo59744(pg, "U0310", g(288), yb, title="3P3V_OCXO（OCXO_EN）",
             vin="3V6_PRE", vbias="5V_BIAS", vout="3P3V_OCXO",
             Rtop="30.9k 1%", Rbot="9.88k 1%", en_net="PWRCTL.OCXO_EN")
    pg.passive("R", g(288 + 52), yb + g(8), "4.7k", R0402, "PWRCTL.OCXO_EN", "GND")

    pg.text("NC 脚接 GND；每路 BIAS 就近 1 µF。1P3 PG 同时开 TX / BB+IF / CLK1 / VCXO。", g(16), g(310), size=1.27)

    # S-CONF resistor: same frequency as before, output discharge on (Table 7-1)
    for ref, x, v in (("U0302", 54, "18.2k 1%"), ("U0303", 190, "22.1k 1%"), ("U0304", 326, "18.2k 1%")):
        pg.passive("R", g(x - 20), g(94), v, R0402, f"{ref}_SCONF", "GND")
    return pg
