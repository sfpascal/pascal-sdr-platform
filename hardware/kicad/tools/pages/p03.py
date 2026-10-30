"""Page 03: RF / clock power — TPS62916 1P3_RF（9009 数字）+ TPS62916 → 3V3_SSD, TPS62913 ×3 PRE,
ADP1763-1.3（9009 模拟 1.3 V）, ADM7154-1.8 ×2（TX / BB）, NCV59744 ×4.

Sources: power-sequence §2/§3, small-parts-lock §3.2–§3.3 / §6.1, ncv59744-eval,
passive-cap-policy §2; TPS62913 / TPS62916 / NCV59744 / ADP1763 / ADM7154 datasheets (VFB 0.8 V);
ADRV9009 DS p106–107 Fig. 437 + UG-1295 p115（合成器 / VCO 各脚独立隔离）；ADRV9009-ZU11EG SOM 电源树。
"""
from pagekit import C0402, C0603, C0805, C1210, R0402, Page, g

RC_START = (400, 400)
L_XGL = "pascal:L_Coilcraft_XGL4020"
L_MAPI = "pascal:L_Wurth_WE-MAPI_4020"
L_DFE = "pascal:L_Murata_DFE322520F"
BLM31 = "pascal:L_Murata_BLM31KN_1206"
BLM18 = "pascal:L_Murata_BLM18KG_0603"
FBMJ = "pascal:L_TaiyoYuden_FBMJ2125_0805"
FP_62916 = "pascal:TI_RPY0014A_VQFN-HR-14_3x2.5mm"
FP_62913 = "pascal:TI_RPU0010A_VQFN-HR-10_2x2mm"
FP_59744 = "pascal:onsemi_485DB_QFN-20-1EP_5x5mm_P0.65mm_EP3.3x3.3mm"
FP_1763 = "pascal:VQFN-16-1EP_3x3mm_P0.5mm_EP1.6x1.6mm_ThermalBack"
FP_7154 = "pascal:DFN-8-1EP_3x3mm_P0.5mm_EP1.65x2.38mm_ThermalBack"


def buck62913(pg, ref, x, y, *, title, vout, Rtop, Rbot, sconf, en_net, pg_net, Lref,
              n_cout=2, Cout="22uF/25V", pg_pu=True, Lfp=L_DFE):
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
    pg.passive("L", x + g(36), y - g(6), "2.2uH", Lfp, f"{ref}_SW", vout, ref=Lref, horiz=True)
    pg.passive("R", x + g(50), y - g(4), Rtop, R0402, vout, f"{ref}_FB")
    pg.passive("R", x + g(50), y + g(8), Rbot, R0402, f"{ref}_FB", "GND")
    pg.passive("C", x + g(24), y + g(14), "470nF/10V", C0402, f"{ref}_SS", "GND")
    for k in range(n_cout):
        pg.passive("C", x + g(64 + 12 * k), y - g(4), Cout, C1210, vout, "GND")
    if pg_pu:
        pg.passive("R", x + g(64), y + g(18), "47k", R0402, "PG_PU", pg_net)
    pg.flag(vout, x + g(74), y + g(24))
    return U


def buck62916(pg, x, y):
    """Columns: Cin −34 | IC 0 | BOOT +26 | L +40 | FB +54 | Cout +68…+104; box −40 … +116."""
    pg.box(x - g(40), y - g(22), x + g(124), y + g(34), "TPS62916 → 1P3_RF 1.310 V（1 MHz，RF_EN）")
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
    # E96 且 R2 ≤ 5 kΩ（手册 p.21）→ 1.310 V
    pg.passive("R", x + g(54), y - g(6), "1.37k 1%", R0402, "1P3_RF", "U0301_FB")
    pg.passive("R", x + g(54), y + g(6), "2.15k 1%", R0402, "U0301_FB", "GND")
    pg.passive("C", x + g(40), y + g(16), "470nF/10V", C0402, "U0301_SS", "GND")
    for k in range(4):
        # TPS62916 COUT 有效值需 80–400 µF（含直流偏压降额）
        pg.passive("C", x + g(68 + 12 * k), y - g(6), "47uF/6.3V", C0805, "1P3_RF", "GND")
    pg.passive("R", x + g(68), y + g(18), "47k", R0402, "PG_PU", "PG_1P3")
    pg.passive("R", x + g(8), y + g(18), "100k", R0402, "PWRCTL.RF_EN", "GND")
    pg.flag("1P3_RF", x + g(80), y + g(24))
    return U


def buck62916_ssd(pg, x, y):
    """U0304: TPS62916 → 3V3_SSD（6 A；NVMe 峰值 2.8 A + µSD 0.4 A，余量 ≥40%）。
    BOM 复用 TPS62916QRPYRQ1；分压同原 TPS62913 #3（15.8k/4.99k → 3.333 V）。
    S-CONF=GND → 1 MHz（15 V→3.3 V 占空比安全）。Cout 4×47 µF（手册 80–400 µF 有效）。"""
    pg.box(x - g(40), y - g(22), x + g(124), y + g(34),
           "TPS62916 → 3V3_SSD 3.333 V（1 MHz，SSD_PWR_EN；余量审计改）")
    U = pg.part("pascal:TPS62916QRPYRQ1", x, y, "U0304", "TPS62916QRPYRQ1", FP_62916)
    pg.pins(U, {
        "8": "SYS", "12": "SYS", "7": "PWRCTL.SSD_PWR_EN", "6": "GND",  # 1 MHz
        "2": "U0304_SS", "9": "GND", "11": "GND",
        "10": "U0304_SW", "13": "U0304_SW", "14": "U0304_BOOT",
        "4": "3V3_SSD", "3": "U0304_FB", "1": "GND", "5": "PG_SSD",
    }, n=1, keep=("7", "6", "2", "1", "4", "10", "13"))
    pg.passive("C", x - g(34), y - g(6), "10uF/50V", C1210, "SYS", "GND")
    pg.passive("C", x - g(34), y + g(20), "10uF/50V", C1210, "SYS", "GND")
    pg.passive("L", x + g(40), y - g(8), "1uH", L_MAPI, "U0304_SW", "3V3_SSD", ref="L0304", horiz=True)
    pg.passive("C", x + g(26), y + g(10), "100nF/25V", C0402, "U0304_BOOT", "U0304_SW")
    pg.passive("R", x + g(54), y - g(6), "15.8k 1%", R0402, "3V3_SSD", "U0304_FB")
    pg.passive("R", x + g(54), y + g(6), "4.99k 1%", R0402, "U0304_FB", "GND")
    pg.passive("C", x + g(40), y + g(16), "470nF/10V", C0402, "U0304_SS", "GND")
    for k in range(4):
        pg.passive("C", x + g(68 + 12 * k), y - g(6), "47uF/6.3V", C0805, "3V3_SSD", "GND")
    pg.passive("R", x + g(68), y + g(18), "47k", R0402, "PG_PU", "PG_SSD")
    pg.flag("3V3_SSD", x + g(80), y + g(24))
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


def ldo7154(pg, ref, x, y, *, title, vin, vout, en_net, x2=62):
    """ADM7154 fixed 1.8 V. CIN / CREG / COUT ≥ 7 µF effective (DS p17: CREG tracks COUT); CBYP / CREF 1 µF;
    REF_SENSE shorted to REF. Columns: Cin −34 | IC 0 | COUT/CREG +30 | CBYP/CREF +44; box −40 … +x2."""
    pg.box(x - g(40), y - g(20), x + g(x2), y + g(34), title)
    U = pg.part("pascal:ADM7154ACPZ-1.8-R7", x, y, ref, "ADM7154ACPZ-1.8-R7", FP_7154)
    pg.pins(U, {
        "8": vin, "7": en_net, "4": "GND", "9": "GND",
        "2": vout, "1": f"{ref}_VREG", "3": f"{ref}_BYP", "6": f"{ref}_REF", "5": f"{ref}_REF",
    }, n=1)
    pg.passive("C", x - g(34), y - g(4), "22uF/10V", C0805, vin, "GND")
    pg.passive("C", x + g(30), y - g(4), "22uF/10V", C0805, vout, "GND")
    pg.passive("C", x + g(30), y + g(16), "22uF/10V", C0805, f"{ref}_VREG", "GND")
    pg.passive("C", x + g(44), y - g(4), "1uF/10V", C0402, f"{ref}_BYP", "GND")
    pg.passive("C", x + g(44), y + g(16), "1uF/10V", C0402, f"{ref}_REF", "GND")
    return U


def ldo1763(pg, x, y):
    """ADP1763-1.3 → VDDA1P3_ANLG. VIN 1.10–1.98 V；EN / PG 绝对最大 3.96 V（PG_PU≈3.0 V）。
    Columns: FB/Cin −26 | IC 0 | COUT/SS +24 | REF/VREG +36 | PG +48; box −34 … +60."""
    pg.box(x - g(34), y - g(26), x + g(60), y + g(28), "1V65_PRE → FB0302 → ADP1763-1.3 → VDDA1P3_ANLG（EN←PG_1P3）")
    pg.passive("L", x - g(22), y - g(14), "BLM31KN121", BLM31, "1V65_PRE", "1V65_LDO", ref="FB0302", horiz=True)
    U = pg.part("pascal:ADP1763ACPZ-1.3-R7", x, y, "U0312", "ADP1763ACPZ-1.3-R7", FP_1763)
    pg.pins(U, {
        "1": "1V65_LDO", "2": "1V65_LDO", "3": "1V65_LDO", "4": "1V65_LDO", "16": "PG_1P3",
        "7": "GND", "17": "GND",
        "9": "VDDA1P3_ANLG", "10": "VDDA1P3_ANLG", "11": "VDDA1P3_ANLG", "12": "VDDA1P3_ANLG",
        "13": "VDDA1P3_ANLG", "15": "PG_1P3A", "14": "U0312_SS", "5": "U0312_REF", "6": "U0312_VREG", "8": None,
    }, n=1)
    pg.passive("C", x - g(26), y + g(6), "22uF/10V", C0805, "1V65_LDO", "GND")
    pg.passive("C", x + g(24), y - g(4), "22uF/10V", C0805, "VDDA1P3_ANLG", "GND")
    pg.passive("C", x + g(24), y + g(16), "10nF/10V", C0402, "U0312_SS", "GND")
    pg.passive("C", x + g(36), y - g(4), "1uF/10V", C0402, "U0312_REF", "GND")
    pg.passive("C", x + g(36), y + g(16), "1uF/10V", C0402, "U0312_VREG", "GND")
    pg.passive("R", x + g(48), y - g(4), "47k", R0402, "PG_PU", "PG_1P3A")
    return U


def draw(sheet, inst):
    pg = Page(sheet, inst, RC_START)
    pg.text("SYS → 射频 / 时钟。时序：SYS_PG→RC→3V6→PG→2V5；RF_EN→1P3_RF + 1V65_PRE→PG_1P3（线与）→ADP1763→PG_1P3A→"
            "TX / BB / CLK1 / VCXO；OCXO_EN / SSD_PWR_EN 独立。", g(16), g(16), size=1.5)
    pg.text("VFB 全系 0.8 V。TPS62913 S-CONF：18.2k=2.2 MHz、22.1k=1 MHz（均开输出放电）。ADM7154 VIN ≥ 2.3 V → 2V5_PRE。"
            "NCV59744：1.8V_AD9545 VBIAS=3V6；3.3 V 三路 VBIAS=5V_BIAS。", g(16), g(19), size=1.5)

    # ---- EN RC for 3V6 ----
    pg.box(g(14), g(24), g(88), g(44), "3V6 EN ← SYS_PG × RC≈10 ms")
    pg.passive("R", g(36), g(34), "100k", R0402, "SYS_PG", "EN_3V6")
    pg.passive("C", g(52), g(34), "100nF/10V", C0402, "EN_3V6", "GND")

    # ---- TPS62913 ×3 PRE + TPS62916 SSD：框宽 108 + 12·n，框间留 4 ----
    buck62913(pg, "U0302", g(54), g(68), title="TPS62913 #2 → 3V6_PRE（2.2 MHz）",
              vout="3V6_PRE", Rtop="17.4k 1%", Rbot="4.99k 1%", sconf="VIN",
              en_net="EN_3V6", pg_net="PG_3V6", Lref="L0302", Cout="47uF/10V", n_cout=2)
    buck62913(pg, "U0303", g(190), g(68), title="TPS62913 #1 → 2V5_PRE 2.515 V（1 MHz，EN←PG_3V6）",
              vout="2V5_PRE", Rtop="10.7k 1%", Rbot="4.99k 1%", sconf="GND",
              en_net="PG_3V6", pg_net="PG_2V5", Lref="L0303", Cout="100uF/6.3V", n_cout=2)
    # U0304：电流余量 <10% → TPS62916 6 A（见 docs/specs/power-margin-decouple-audit-2026-10-24.md）
    buck62916_ssd(pg, g(326), g(68))
    pg.passive("R", g(326 + 8), g(68 + 18), "4.7k", R0402, "PWRCTL.SSD_PWR_EN", "GND", ldir=(-1, 0))

    # ---- TPS62916 → 9009 数字 1.3 V ----
    buck62916(pg, g(54), g(144))
    pg.box(g(184), g(118), g(262), g(182), "1P3_RF → VDDD1P3_DIG")
    pg.passive("L", g(206), g(132), "BLM31KN121", BLM31, "1P3_RF", "VDDD1P3_DIG", ref="FB0301", horiz=True)
    pg.text("9009 数字 1.3 V 独占 TPS62916；", g(188), g(170), size=1.27)
    pg.text("模拟 1.3 V 走 ADP1763（右）", g(188), g(173), size=1.27)

    # ---- 9009 analog 1.3 V hub → per-domain 0 Ω / ferrite (DS Fig. 437, UG-1295 p115) ----
    X0, Y0 = g(376), g(118)
    pg.box(X0, Y0, X0 + g(196), Y0 + g(89), "VDDA1P3_ANLG → 9009 1.3 V 子域（每域独立走线；small-parts-lock §6.1）")
    for k, rail in enumerate(("VDDA1P3_BB", "VDDA1P3_RX_TX", "VDDA1P3_DES")):
        pg.passive("R", X0 + g(14 + 22 * k), Y0 + g(14), "0", R0402, "VDDA1P3_ANLG", rail)
    pg.passive("L", X0 + g(20), Y0 + g(40), "FBMJ2125HS420", FBMJ, "VDDA1P3_ANLG", "VDDA1P3_SER", ref="FB0303",
               horiz=True, stub=3)
    for k, (v, rail, d) in enumerate((("0", "VDDA1P3_RX_RF", False), ("0", "VDDA1P3_RF_LO", False),
                                      ("0.1 1%", "VDDA1P3_RF_LO", True), ("0.1 1%", "VDDA1P3_RX_RF", True))):
        pg.passive("R", X0 + g(44 + 22 * k), Y0 + g(40), v, R0402, "VDDA1P3_ANLG", rail, dnp=d)

    # ---- TPS62913 #4 → 1V65_PRE；PG 与 U0301 线与成 PG_1P3（上拉在 TPS62916 块）----
    buck62913(pg, "U0311", g(490), g(68), title="TPS62913 #4 → 1V65_PRE 1.659 V（1 MHz，RF_EN）",
              vout="1V65_PRE", Rtop="5.36k 1%", Rbot="4.99k 1%", sconf="GND",
              en_net="PWRCTL.RF_EN", pg_net="PG_1P3", Lref="L0305", Cout="100uF/6.3V", n_cout=2, pg_pu=False)
    ldo1763(pg, g(310), g(150))
    for k, rail in enumerate(("VDDA1P3_RF_SYNTH", "VDDA1P3_CLOCK_SYNTH", "VDDA1P3_AUX_SYNTH")):
        pg.passive("R", X0 + g(80 + 22 * k), Y0 + g(14), "0", R0402, "VDDA1P3_ANLG", rail)
    for k, rail in enumerate(("VDDA1P3_RF_VCO_LDO", "VDDA1P3_CLOCK_VCO_LDO", "VDDA1P3_AUX_VCO_LDO")):
        pg.passive("R", X0 + g(132 + 22 * k), Y0 + g(40), "0", R0402, "VDDA1P3_ANLG", rail)
    flags = ("VDDD1P3_DIG", "1V65_LDO", "VDDA1P3_BB", "VDDA1P3_RX_TX", "VDDA1P3_DES", "VDDA1P3_SER", "VDDA1P3_RX_RF",
             "VDDA1P3_RF_LO", "VDDA1P3_RF_SYNTH", "VDDA1P3_CLOCK_SYNTH", "VDDA1P3_AUX_SYNTH",
             "VDDA1P3_RF_VCO_LDO", "VDDA1P3_CLOCK_VCO_LDO", "VDDA1P3_AUX_VCO_LDO")
    for i, rail in enumerate(flags):
        pg.flag(rail, X0 + g(6 + 38 * (i % 5)), Y0 + g(58 + 11 * (i // 5)), wl=g(16) if len(rail) > 12 else g(10))
    pg.text("RF_LO / RX_RF 各并 0.1 Ω DNP 测流位（与 0 Ω 二选一）；合成器 / VCO 各脚单独 0 Ω，PCB 上各走一路地屏蔽线回 ANLG 汇流点",
            X0 + g(4), Y0 + g(86), size=1.27)

    # ---- 1.8 V：ADM7154 ×2（TX / BB）+ NCV59744（AD9545）；3.3 V：NCV59744 ×3 ----
    ya, yb = g(232), g(290)
    ldo7154(pg, "U0305", g(54), ya, title="ADM7154 → 1.8V_TX（EN←PG_1P3A）",
            vin="2V5_PRE", vout="1.8V_TX", en_net="PG_1P3A")
    ldo7154(pg, "U0306", g(164), ya, title="ADM7154 → 1.8V_BB（EN←PG_1P3A）",
            vin="2V5_PRE", vout="1.8V_BB", en_net="PG_1P3A")
    ldo59744(pg, "U0307", g(274), ya, title="1.8V_AD9545（EN←PG_2V5）",
             vin="2V5_PRE", vbias="3V6_PRE", vout="1.8V_AD9545",
             Rtop="12.4k 1%", Rbot="10.0k 1%", en_net="PG_2V5")
    pg.box(g(344), ya - g(20), g(404), ya + g(34), "1.8V_BB → VDD_INTERFACE")
    pg.passive("L", g(360), ya + g(2), "BLM18KG471", BLM18, "1.8V_BB", "VDD_INTERFACE", ref="FB0305")
    pg.flag("VDD_INTERFACE", g(360), ya + g(18))

    ldo59744(pg, "U0308", g(54), yb, title="3P3V_CLK1 → FB0304 → VDDA_3P3",
             vin="3V6_PRE", vbias="5V_BIAS", vout="3P3V_CLK1",
             Rtop="30.9k 1%", Rbot="9.88k 1%", en_net="PG_1P3A", x2=76)
    pg.passive("L", g(54 + 58), yb + g(2), "BLM18KG471", BLM18, "3P3V_CLK1", "VDDA_3P3", ref="FB0304")
    pg.flag("VDDA_3P3", g(54 + 58), yb + g(18))
    ldo59744(pg, "U0309", g(178), yb, title="3P3V_VCXO",
             vin="3V6_PRE", vbias="5V_BIAS", vout="3P3V_VCXO",
             Rtop="30.9k 1%", Rbot="9.88k 1%", en_net="PG_1P3A")
    ldo59744(pg, "U0310", g(288), yb, title="3P3V_OCXO（OCXO_EN）",
             vin="3V6_PRE", vbias="5V_BIAS", vout="3P3V_OCXO",
             Rtop="30.9k 1%", Rbot="9.88k 1%", en_net="PWRCTL.OCXO_EN")
    pg.passive("R", g(288 + 52), yb + g(8), "4.7k", R0402, "PWRCTL.OCXO_EN", "GND")

    pg.text("NC 脚接 GND；每路 BIAS 就近 1 µF。PG_1P3A（ADP1763 PG）同时开 TX / BB / CLK1 / VCXO。", g(16), g(330), size=1.27)
    seq = ("EN_3V6", "PG_3V6", "PG_2V5", "PG_1P3", "PG_1P3A",
           "PWRCTL.RF_EN", "PWRCTL.OCXO_EN", "PWRCTL.SSD_PWR_EN", "PG_SSD")
    for i, net in enumerate(seq):
        pg.tp(g(24 + 40 * i), g(348), f"TP036{i + 1}", net)

    # S-CONF resistor: same frequency as before, output discharge on (Table 7-1)
    for ref, x, v in (("U0302", 54, "18.2k 1%"), ("U0303", 190, "22.1k 1%"),
                      ("U0311", 490, "22.1k 1%")):  # U0304 已改 TPS62916，无 S-CONF 电阻
        pg.passive("R", g(x - 20), g(94), v, R0402, f"{ref}_SCONF", "GND")
    return pg


