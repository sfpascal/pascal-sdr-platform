"""Page 01b: Nano-Fit lab input (option A), eFuse TPS259474L, always-on LDOs, STM6601 push-button controller.

Sources: vin-protection-stock-eval-2026-10-08 §2/§5, small-parts-lock-2026-10-07 (UVLO / BAT54J),
io-interface-audit-2026-10-08 §2 P3 / §4, pwr-stm6601-tps25947-2026-09-24, LTC4368 / LM74700-Q1 / TPS25947 datasheets.
"""
from pagekit import C0402, C0603, C0805, R0402, Page, g

RC_START = 160


def chain(pg, x, y, parts, nets):
    """Vertical resistor / capacitor string: parts = [(kind, value, fp)], nets = [top, node1, ..., bottom].
    Inner nodes get a label to the left."""
    for i, (kind, val, fp) in enumerate(parts):
        yy = y + g(6) * i
        pg.passive(kind, x, yy, val, fp, nets[0] if i == 0 else None,
                   nets[-1] if i == len(parts) - 1 else None)
        if i:
            node = yy - g(3)
            pg.wire((x, node), (x - g(2), node))
            pg.label(nets[i], x - g(2), node, (-1, 0))


def nanofit(pg, Y):
    pg.box(g(14), Y - g(22), g(270), Y + g(44),
           "Nano-Fit 实验室口 — 方案 A：过压 / 欠压 / 短路断路（LTC4368-2）+ 理想二极管（LM74700）")
    J = pg.part("Connector_Generic:Conn_02x02_Odd_Even", g(26), Y, "J0103", "105314-1204",
                "pascal:Molex_Nano-Fit_105314-xx04_2x02_P2.50mm_Horizontal_SD105314", label_side="t")
    pg.pins(J, {"1": "NF_IN", "2": "NF_IN", "3": "GND", "4": "GND"})
    pg.text("1/2 = +，3/4 = GND（线束定稿时核对）", g(16), Y + g(10), size=1.27)
    pg.flag("NF_IN", g(30), Y - g(12))
    pg.diode("Device:D_TVS", g(44), Y + g(4), "D0113", "SMAJ24CA", "Diode_SMD:D_SMA", "NF_IN", "GND")
    pg.passive("C", g(56), Y + g(4), "1uF/50V", C0805, "NF_IN", "GND")
    chain(pg, g(74), Y, [("R", "1.40M 1%", R0402), ("R", "52.3k 1%", R0402), ("R", "41.2k 1%", R0402)],
          ["NF_IN", "NF_UV", "NF_OV", "GND"])
    pg.text("UV↓ 7.99 V / OV↑ 18.1 V", g(66), Y + g(24), size=1.27)

    U = pg.part("pascal:LTC4368IMS-2", g(110), Y + g(16), "U0115", "LTC4368IMS-2",
                "pascal:ADI_MS10_MSOP-10_3x3mm_P0.5mm")
    pg.pins(U, {"1": "NF_IN", "2": "NF_UV", "3": "NF_OV", "4": "NF_RETRY", "6": "NF_SHDN", "5": "GND",
                "10": "NF_G1", "9": "NF_SENSE", "8": "VIN", "7": None}, keep=("8",))
    pg.passive("C", g(92), Y + g(30), "22nF/16V", C0402, "NF_RETRY", "GND")
    pg.passive("R", g(128), Y + g(30), "100k", R0402, "NF_IN", "NF_SHDN")
    pg.text("RETRY 22 nF：短路断路后约 120 ms 自动重试（5.5 ms/nF）；SHDN 经 100k 接输入，反接时限流 < 1 mA；FAULT 悬空",
            g(84), Y + g(42), size=1.27)

    Q1 = pg.part("pascal:SQJQ980EL", g(150), Y, "Q0110", "SQJQ980EL", "pascal:Vishay_PowerPAK_8x8L_Dual", unit=1, dy=2.54)
    pg.pins(Q1, {"1": "NF_G1", "5": "NF_IN", "2": "NF_CS"})
    Q2 = pg.part("pascal:SQJQ980EL", g(186), Y, "Q0110", "SQJQ980EL", "pascal:Vishay_PowerPAK_8x8L_Dual", unit=2, dy=2.54)
    pg.pins(Q2, {"4": "NF_G2", "6": "NF_D2", "3": "NF_CS"})
    pg.flag("NF_CS", g(166), Y - g(12))
    pg.diode("Device:D_Zener", g(144), Y + g(18), "D0114", "BZT52C15-7-F", "Diode_SMD:D_SOD-123", "NF_G1", "NF_CS")
    pg.passive("C", g(164), Y + g(18), "3.3nF/50V", C0402, "NF_G1", "GND")
    pg.text("Q1 正向阻断（LTC4368），Q2 反向阻断（LM74700），共源 NF_CS", g(140), Y - g(16), size=1.27)

    L = pg.part("pascal:LM74700QDBVRQ1", g(204), Y + g(24), "U0116", "LM74700QDBVRQ1", "pascal:TI_DBV0006A_SOT-23-6")
    pg.pins(L, {"6": "NF_CS", "3": "NF_CS", "2": "GND", "5": "NF_G2", "1": "NF_VCAP", "4": "NF_D2"})
    pg.passive("C", g(232), Y + g(24), "100nF/25V", C0402, "NF_VCAP", "NF_CS")
    pg.passive("C", g(242), Y + g(24), "22nF/100V", C0603, "NF_CS", "GND", ref="C0180")
    pg.text("EN 接 ANODE 常开；ANODE 就近 22 nF→GND；VCAP 100 nF→ANODE", g(194), Y + g(36), size=1.27)

    R = pg.part("pascal:WSL2726", g(250), Y, "R0110", "WSL2726 3mΩ 1%", "pascal:R_Vishay_WSL2726_Kelvin")
    pg.pins(R, {"1": "NF_D2", "3": "NF_SENSE", "2": "VIN", "4": "VIN"})
    pg.text("Kelvin：S1 → SENSE，S2 → VOUT（VIN 节点）", g(238), Y + g(10), size=1.27)


def efuse(pg, Y):
    pg.box(g(14), Y - g(14), g(176), Y + g(50), "eFuse TPS259474L：VIN → SYS（UVLO 8.1 V / OVLO 16.4 V / 5 A）")
    chain(pg, g(26), Y, [("R", "1.00M 1%", R0402), ("R", "174k 1%", R0402)], ["VIN", "EN_SYS_N", "GND"])
    chain(pg, g(46), Y, [("R", "2.49M 1%", R0402), ("R", "196k 1%", R0402)], ["VIN", "EFUSE_OVLO", "GND"])
    pg.diode("Device:D_Schottky", g(60), Y + g(24), "D0105", "BAT54J,115", "Diode_SMD:D_SOD-323F",
             "SYS_EN", "EN_SYS_N")
    pg.text("线与：STM6601 EN = 0 → 节点经 BAT54J 钳到 < 0.74 V；MCU PC14（EN_SYS_N）开漏也可拉低", g(18), Y + g(38), size=1.27)

    U = pg.part("pascal:TPS259474LRPWR", g(92), Y + g(4), "U0117", "TPS259474LRPWR",
                "pascal:TI_RPW0010A_VQFN-HR-10_2x2mm")
    pg.pins(U, {"5": "VIN", "1": "EN_SYS_N", "2": "EFUSE_OVLO", "8": "GND", "6": "SYS", "3": "SYS_PG",
                "4": "EFUSE_PGTH", "7": "EFUSE_DVDT", "9": "ILM", "10": "EFUSE_ITIMER"})
    xs = [g(120 + 12 * i) for i in range(5)]
    pg.passive("R", xs[0], Y - g(2), "100k", R0402, "3.3V_ALWAYS", "SYS_PG")
    chain(pg, xs[2], Y - g(2), [("R", "523k 1%", R0402), ("R", "100k 1%", R0402)], ["SYS", "EFUSE_PGTH", "GND"])
    pg.passive("C", xs[0], Y + g(22), "3.3nF/50V", C0402, "EFUSE_DVDT", "GND")
    pg.passive("R", xs[1], Y + g(22), "665R 1%", R0402, "ILM", "GND")
    pg.passive("C", xs[2], Y + g(22), "2.2nF/16V", C0402, "EFUSE_ITIMER", "GND")
    pg.passive("C", xs[4], Y - g(2), "100nF/50V", C0603, "VIN", "GND")
    pg.diode("Device:D_Schottky", xs[3], Y + g(22), "D0116", "PMEG4030ER", "Diode_SMD:Nexperia_CFP3_SOD-123W", "SYS", "GND", dnp=True)
    pg.passive("C", xs[4], Y + g(22), "1uF/50V", C0805, "SYS", "GND")
    pg.passive("CP", xs[3], Y - g(2), "22uF/25V", "Capacitor_Tantalum_SMD:CP_EIA-7343-31_Kemet-D",
               "SYS", "GND", dnp=True)
    pg.text("OVLO 2.49M/196k → 16.4 V；PG 阈值 7.48 V（523k/100k）；ILM 665 Ω → 5.0 A", g(110), Y + g(36), size=1.27)
    pg.text("dVdt 3.3 nF ≈ 0.6 V/ms；ITIMER 2.2 nF ≈ 1.9 ms；OUT 肖特基 DNP + 1 µF（p63）；C0168 = 25TQC22MYFD（DNP）", g(110), Y + g(38), size=1.27)


def always_on(pg, Y):
    pg.box(g(182), Y - g(14), g(250), Y + g(50), "常电 LDO（EN 悬空 = 内部上拉常开）")
    for i, (ref, mpn, vin, vout, cin) in enumerate((("U0118", "TPS70933DBVR", "VIN", "3.3V_ALWAYS", ("1uF/50V", C0805)),
                                                    ("U0111", "TPS70918DBVR", "3.3V_ALWAYS", "1V8_AON", ("1uF/10V", C0402)))):
        y = Y + g(24) * i
        U = pg.part(f"pascal:{mpn}", g(216), y, ref, mpn, "pascal:TI_DBV0005A_SOT-23-5")
        pg.pins(U, {"1": vin, "3": None, "2": "GND", "5": vout, "4": None}, n=2)
        pg.passive("C", g(192), y + g(2), cin[0], cin[1], vin, "GND")
        pg.passive("C", g(240), y + g(2), "4.7uF/10V", C0603, vout, "GND")  # TPS709 COUT 有效 ≥1.5 µF


def stm6601(pg, Y):
    pg.box(g(256), Y - g(14), g(320), Y + g(56), "按键开关机 STM6601CM2DDM6F")
    U = pg.part("Power_Management:STM6601", g(288), Y + g(16), "U0114", "STM6601CM2DDM6F",
                "Package_DFN_QFN:TDFN-12_2x3mm_P0.5mm")
    pg.pins(U, {"2": "SUPV.PWR_KEY", "6": "SUPV.PWR_KEY", "5": "STM_CSRD", "4": "STM_PSHOLD",
                "1": "3.3V_ALWAYS", "12": "GND", "11": "PWRCTL.PB_INT_N", "10": None, "9": "SYS_EN",
                "8": None, "7": None, "3": "STM_VREF"})
    pg.passive("C", g(262), Y - g(2), "100nF/10V", C0402, "3.3V_ALWAYS", "GND")
    pg.passive("R", g(294), Y + g(42), "0R", R0402, "PWRCTL.PSHOLD", "STM_PSHOLD")
    pg.passive("R", g(306), Y - g(2), "10k", R0402, "1.8V_DIG", "PWRCTL.PB_INT_N")
    pg.passive("C", g(262), Y + g(34), "820nF/10V", C0402, "STM_CSRD", "GND")
    pg.passive("R", g(274), Y + g(34), "4.7k", R0402, "STM_PSHOLD", "GND")
    pg.passive("C", g(306), Y + g(34), "1uF/10V", C0402, "STM_VREF", "GND")
    pg.text("PB / SR 共用电源键（12 页）；C_SRD 0.82 µF → t_SRD ≈ 8.2 s", g(258), Y + g(51), size=1.27)
    pg.text("PSHOLD ← MIO22（FSBL 拉高）；INT → MIO23；RST / PB_OUT / VCC_LO 悬空", g(258), Y + g(53), size=1.27)


def draw(sheet, inst):
    pg = Page(sheet, inst, RC_START)
    pg.text("VIN 节点 = 两颗 TPS25730 PPHV（01 页）+ 本页 Nano-Fit 支路；SYS 经 eFuse 后供 02 / 03 页。MLCC 未注明介质者为 X7R。",
            g(16), g(20), size=1.5)
    nanofit(pg, g(56))
    efuse(pg, g(132))
    always_on(pg, g(132))
    stm6601(pg, g(132))
    pg.tp(g(40), g(200), "TP0161", "SYS_EN")
    pg.tp(g(90), g(200), "TP0162", "SYS_PG")
    return pg
