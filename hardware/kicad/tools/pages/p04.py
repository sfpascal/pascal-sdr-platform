"""Page 04: clock tree — OCXO / AD9545 / AD9528+VCXO / 9FGV0241 / PS_REF / SPI level shift.

OUTn lock (2026-10-09):
  OUT0  → DEVCLK.DEV_CLK   245.76 MHz LVDS → ADRV9009
  OUT5  → DEVCLK.SYSREF    SYSREF LVDS → ADRV9009
  OUT6  → REFCLK.FSYSREF   SYSREF LVDS → PL
  OUT12 → REFCLK.GTH0      MGTREFCLK0 (AC 10 nF on page 08)
  OUT13 NC

AD9545 I²C 0x4A on I2C0 (sensor-selection / io-audit §4).
AD9528 SPI via SN74AXC4T774 ×2 + 74LVC1G125 (small-parts-lock §4.1).
"""
from pagekit import C0402, C0603, R0402, Page, g

RC_START = (460, 465)  # 03 页用到 R0443 / C0461；05 页电阻从 R0500、电容从 C0510 起
R0603 = "Resistor_SMD:R_0603_1608Metric"
FP_AXC = "pascal:TI_RSV0016A_UQFN-16_1.8x2.6mm_P0.4mm"
FP_1G125 = "pascal:Nexperia_SOT353-1_TSSOP-5_SC-88A"
FP_9528 = "pascal:LFCSP-72-1EP_10x10mm_P0.5mm_EP5.3x5.3mm_ThermalBack"
FP_9545 = "pascal:QFN-48-1EP_7x7mm_P0.5mm_EP5.6x5.6mm_ThermalBack"
FP_9FG = "pascal:Renesas_NLG24P1_VFQFPN-24-1EP_4x4mm_P0.5mm_EP2.45x2.45mm"
FP_ADT = "RF_Mini-Circuits:Mini-Circuits_CD542_H2.84mm"
FP_BAT = "Package_TO_SOT_SMD:SOT-23"


def draw(sheet, inst):
    pg = Page(sheet, inst, RC_START)
    pg.text("时钟：OCXO→AD9545(I2C0 0x4A)→30.72 MHz AC→AD9528 REFA；VCXO 122.88；"
            "OUT0/5/6/12；9FGV DIF0=GTR0 / DIF1=M.2；AD9528 SPI 经 AXC×2+1G125。",
            g(16), g(16), size=1.5)

    # ---- OCXO → XOA ----
    pg.box(g(14), g(22), g(110), g(68), "OCXO → XOA（≈0.8 V p-p）")
    Y = pg.part("pascal:ROM1490X", g(36), g(42), "Y0401", "ROM1490X",
                "pascal:OCXO_ROM1490X_14.2x9.2mm")
    pg.pins(Y, {"6": "3P3V_OCXO", "3": "GND", "4": "OCXO_OUT", "5": None, "1": None, "2": None},
            n=1, keep=("6", "4"))
    # XOA self-biases at 0.75 V: attenuate first, then ac-couple straight into the pin
    pg.passive("C", g(76), g(36), "100nF/50V", C0402, "OCXO_ATT", "AD9545_XOA")
    pg.passive("R", g(58), g(36), "1.00k 1%", R0402, "OCXO_OUT", "OCXO_ATT")
    pg.passive("R", g(66), g(48), "330 1%", R0402, "OCXO_ATT", "GND")
    pg.passive("C", g(90), g(36), "10uF/10V", C0603, "3P3V_OCXO", "GND")
    pg.passive("C", g(102), g(36), "100nF/10V", C0402, "3P3V_OCXO", "GND")

    # ---- PS_REF ----
    pg.box(g(116), g(22), g(200), g(68), "PS_REF_CLK 33.3333 MHz")
    Yp = pg.part("Oscillator:ASE-xxxMHz", g(148), g(42), "Y0404", "OT201633.3333MJBA4SL",
                 "pascal:Oscillator_YXC_YSO110TR_2.0x1.6mm")
    pg.pins(Yp, {"4": "1.8V_DIG", "1": "1.8V_DIG", "2": "GND", "3": "PS_REF_SRC"},
            n=1, keep=("4", "1", "3"))
    pg.passive("C", g(176), g(36), "100nF/10V", C0402, "1.8V_DIG", "GND")

    # ---- Rubidium → REFA (AD9545 Rev.C p52: 10 MHz uses single-ended AC mode) ----
    # π 294∥ / 17.4 串 / 294∥，RB_PI 以 49.9 Ω 端接；再经 100 nF + 100 Ω → REFA。
    # 原差分变压器与负腿仅保留 DNP 历史占位；不得直接装料，恢复差分须重画并复核。
    pg.box(g(206), g(22), g(358), g(68), "RB_10M → REFA（单端 AC；历史差分位 DNP/禁装）")
    pg.passive("R", g(214), g(52), "294 1%", R0402, "RB_10M", "GND")
    pg.passive("R", g(226), g(36), "17.4 1%", R0402, "RB_10M", "RB_PI")
    pg.passive("R", g(238), g(52), "294 1%", R0402, "RB_PI", "GND")
    T = pg.part("Transformer:ADT1-1", g(258), g(42), "T0401", "ADT1-1+", FP_ADT, dnp=True)
    pg.pins(T, {"3": "RB_PI", "1": "GND", "4": None, "6": "RB_SEC_N"}, n=1, keep=("3", "6"))
    pg.passive("R", g(278), g(42), "49.9 1%", R0603, "RB_PI", "GND")
    pg.passive("C", g(290), g(32), "100nF/50V", C0402, "RB_PI", "RB_AC_P")
    pg.passive("C", g(290), g(52), "100nF/50V", C0402, "RB_SEC_N", "RB_AC_N", dnp=True)
    pg.passive("R", g(302), g(32), "100 1%", R0402, "RB_AC_P", "AD9545_REFA")
    pg.passive("R", g(302), g(52), "100 1%", R0402, "RB_AC_N", "AD9545_REFAA", dnp=True)
    # BAT54S: pin1→GND, pin2→VDD, pin3→signal（双向钳位）
    D1 = pg.part("Diode:BAT54S", g(330), g(32), "D0401", "BAT54S,215", FP_BAT, label_side="r")
    pg.pins(D1, {"1": "GND", "2": "1.8V_AD9545", "3": "AD9545_REFA"}, n=1, keep=("1", "2", "3"))
    D2 = pg.part("Diode:BAT54S", g(330), g(52), "D0402", "BAT54S,215", FP_BAT, label_side="r", dnp=True)
    pg.pins(D2, {"1": "GND", "2": "1.8V_AD9545", "3": "AD9545_REFAA"}, n=1, keep=("1", "2", "3"))

    # ---- AD9545 ----
    pg.box(g(14), g(72), g(200), g(158), "AD9545（I2C0 0x4A；OUT0A=30.72 MHz HCSL→AD9528 REFA）")
    U45 = pg.part("pascal:AD9545", g(70), g(116), "U0402", "AD9545BCPZ", FP_9545)
    vdd = {str(p): "1.8V_AD9545" for p in (6, 9, 10, 13, 19, 20, 24, 27, 28, 31, 40, 41, 45)}
    tbl = {
        **vdd,
        "3": "1.8V_DIG", "34": "1.8V_DIG",  # VDDIOA / VDDIOB（io-audit）
        "47": "AD9545_REFA", "46": None,
        "38": "AD9545_REFB", "39": None,
        "42": "AD9545_XOA", "43": "AD9545_XOB",  # 单端驱动：XOB 100 nF 到地
        "48": "AD9545_RESET",
        "5": "AD9545_M6",  # 10k↑ = 1 → 0x4A
        "2": "I2C0.SCL", "4": "I2C0.SDA",
        "1": "AD9545_M5",  # 100k→GND = 0
        "32": "CLK_CTL.AD9545_M0", "33": "CLK_CTL.AD9545_M1",
        "35": "CLK_CTL.AD9545_M2", "36": "CLK_CTL.AD9545_M3",
        "37": "AD9545_M4",  # 4.7k→1.8V_DIG = 1 → I²C
        "49": "GND",
        "11": "AD9545_OUT0AP", "12": "AD9545_OUT0AN",
        "14": None, "15": None, "17": None, "18": None,
        "25": None, "26": None, "22": None, "23": None,
        "7": "AD9545_LDO0", "8": "AD9545_LF0", "30": "AD9545_LDO1", "29": "AD9545_LF1",
        "16": None, "21": None, "44": None,
    }
    pg.pins(U45, tbl, n=1, keep=tuple(tbl.keys()))
    pg.passive("R", g(118), g(84), "4.70k", R0402, "1.8V_DIG", "AD9545_M4")
    pg.passive("R", g(136), g(84), "100k", R0402, "AD9545_M5", "GND")
    pg.passive("R", g(118), g(102), "100k", R0402, "CLK_CTL.AD9545_M0", "GND")
    pg.passive("R", g(136), g(102), "100k", R0402, "CLK_CTL.AD9545_M1", "GND")
    pg.passive("R", g(118), g(120), "100k", R0402, "CLK_CTL.AD9545_M2", "GND")
    pg.passive("R", g(136), g(120), "100k", R0402, "CLK_CTL.AD9545_M3", "GND")
    pg.passive("C", g(154), g(84), "10uF/10V", C0603, "1.8V_AD9545", "GND")
    pg.passive("C", g(168), g(84), "100nF/10V", C0402, "1.8V_AD9545", "GND")
    pg.passive("C", g(154), g(102), "220nF/10V", C0402, "AD9545_LDO0", "GND")
    pg.passive("C", g(168), g(102), "220nF/10V", C0402, "AD9545_LDO1", "GND")
    pg.passive("C", g(154), g(120), "3.9nF/50V C0G", C0402, "AD9545_LF0", "AD9545_LDO0")
    pg.passive("C", g(168), g(120), "3.9nF/50V C0G", C0402, "AD9545_LF1", "AD9545_LDO1")
    # HCSL 源端 50 Ω/腿 + AC 耦合进 AD9528 REFA
    pg.passive("R", g(118), g(138), "49.9 1%", R0402, "AD9545_OUT0AP", "GND")
    pg.passive("R", g(136), g(138), "49.9 1%", R0402, "AD9545_OUT0AN", "GND")
    pg.passive("C", g(154), g(138), "100nF/50V", C0402, "AD9545_OUT0AP", "AD9528_REFA")
    pg.passive("C", g(168), g(138), "100nF/50V", C0402, "AD9545_OUT0AN", "AD9528_REFAA")
    pg.passive("R", g(182), g(84), "10.0k", R0402, "1.8V_DIG", "AD9545_RESET")
    pg.passive("C", g(182), g(102), "100nF/10V", C0402, "AD9545_XOB", "GND")
    pg.passive("C", g(190), g(120), "100nF/10V", C0402, "1.8V_DIG", "GND")
    pg.text("M4=4.7k↑ M5=100k↓ M6=10k↑ → 0x4A；VDDIO=1.8V_DIG；RESET 10k↑", g(18), g(154), size=1.27)

    # ---- GNSS_PPS → REFB ----
    pg.box(g(206), g(72), g(310), g(110), "GNSS_PPS → REFB（1.00k/1.21k → ≈1.81 V）")
    pg.passive("R", g(230), g(88), "1.00k 1%", R0402, "GNSS_PPS", "AD9545_REFB")
    pg.passive("R", g(250), g(88), "1.21k 1%", R0402, "AD9545_REFB", "GND")
    pg.text("单端 1.8 V CMOS；REFBB NC", g(210), g(102), size=1.27)

    # ---- VCXO ----
    pg.box(g(206), g(114), g(310), g(158), "CVHD-950 → AD9528 VCXO_IN（单端）")
    V = pg.part("pascal:CVHD-950X-122.880", g(236), g(136), "Y0402", "CVHD-950X-122.880",
                "pascal:Oscillator_Crystek_CVHD-950_14.2x9.14mm")
    pg.pins(V, {"4": "VCXO_VDD", "1": "VCXO_VT", "2": "GND", "3": "VCXO_OUT"}, n=1, keep=("1", "3"))
    pg.passive("R", g(268), g(128), "27", R0402, "VCXO_OUT", "VCXO_IN")
    pg.passive("C", g(282), g(128), "100nF/50V", C0402, "VCXO_IN_N", "GND")
    pg.passive("R", g(268), g(144), "0", R0402, "VCXO_VT", "VCXO_VT_EXT", dnp=True)
    pg.tp(g(282), g(140), "TP0401", "VCXO_VT_EXT")
    pg.tp(g(196), g(100), "TP0461", "AD9545_RESET")
    pg.tp(g(250), g(330), "TP0462", "AD9528_RESET_3V3")
    pg.passive("L", g(254), g(152), "BLM18KG471", "pascal:L_Murata_BLM18KG_0603", "3P3V_VCXO", "VCXO_VDD", ref="FB0401", horiz=True)
    pg.passive("C", g(296), g(128), "10uF/10V", C0603, "VCXO_VDD", "GND")
    pg.flag("VCXO_VDD", g(276), g(156))
    pg.passive("C", g(296), g(148), "100nF/10V", C0402, "VCXO_VDD", "GND")

    # ---- AD9528 unit 1 ----
    pg.box(g(14), g(164), g(162), g(242), "AD9528 控制 / PLL")
    U28 = pg.part("pascal:AD9528BCPZ", g(56), g(202), "U0401", "AD9528BCPZ", FP_9528, unit=1, dy=3.81)
    t1 = {
        "1": "3P3V_CLK1", "10": "3P3V_CLK1", "16": "3P3V_CLK1", "20": "3P3V_CLK1", "72": "3P3V_CLK1",
        "2": "AD9528_REFA", "3": "AD9528_REFAA",
        "5": "AD9528_REFB", "6": "AD9528_REFBB",
        "4": "AD9528_REF_SEL",
        "11": "VCXO_IN", "12": "VCXO_IN_N",
        "70": "AD9528_SYSREF_IN", "71": "AD9528_SYSREF_INB",
        "57": "AD9528_SYSREF_REQ_3V3",
        "19": "AD9528_RESET_3V3", "21": "AD9528_CS_3V3", "22": "AD9528_SCLK_3V3",
        "23": "AD9528_SDIO_3V3", "24": "AD9528_SDO_3V3",
        "55": "AD9528_STATUS0_3V3", "56": "AD9528_STATUS1_3V3",
        "73": "GND", "7": "AD9528_LF1", "8": "AD9528_VT", "14": "AD9528_LF2", "15": "AD9528_LDO_VCO",
        "9": None, "13": None, "17": None, "18": None,
    }
    pg.pins(U28, t1, n=1, keep=tuple(t1.keys()))
    pg.passive("R", g(92), g(174), "10.0k", R0402, "AD9528_REF_SEL", "GND")
    pg.passive("C", g(110), g(174), "100nF/10V", C0402, "AD9528_REFB", "GND")
    pg.passive("C", g(128), g(174), "100nF/10V", C0402, "AD9528_REFBB", "GND")
    pg.passive("C", g(128), g(192), "100nF/10V", C0402, "AD9528_SYSREF_IN", "GND")
    pg.passive("C", g(146), g(192), "100nF/10V", C0402, "AD9528_SYSREF_INB", "GND")
    pg.passive("R", g(92), g(192), "10.0k", R0402, "AD9528_LF1", "AD9528_LF1_MID")
    pg.passive("C", g(92), g(210), "1uF/10V", C0402, "AD9528_LF1_MID", "GND")
    pg.passive("C", g(110), g(192), "200pF/50V", C0402, "AD9528_LF1", "GND")
    # VCXO_VT 后级 RC 低通位（DS「PLL1 Loop Filter」；W/PCBZ R407 0 Ω + C406 0.33 µF DNI），极点须远高于 PLL1 环宽
    pg.passive("R", g(128), g(210), "0", R0402, "AD9528_VT", "VCXO_VT")
    pg.passive("C", g(146), g(210), "330nF/10V", C0402, "VCXO_VT", "GND", dnp=True)
    pg.passive("C", g(92), g(228), "470nF/10V", C0402, "AD9528_LDO_VCO", "GND")
    pg.passive("C", g(110), g(210), "1nF/50V C0G", C0402, "AD9528_LF2", "AD9528_LDO_VCO")
    pg.passive("R", g(128), g(228), "10.0k", R0402, "AD9528_STATUS0_3V3", "GND")
    pg.passive("R", g(146), g(228), "10.0k", R0402, "AD9528_STATUS1_3V3", "GND")
    pg.text("REF_SEL↓=REFA；REFB/SYSREF_IN 各 100nF→GND；SP0/SP1↓=SPI", g(18), g(240), size=1.27)

    # ---- AD9528 unit 2 outputs ----
    pg.box(g(166), g(164), g(310), g(238), "AD9528 OUTn")
    U28b = pg.part("pascal:AD9528BCPZ", g(200), g(202), "U0401", "AD9528BCPZ", FP_9528, unit=2)
    t2 = {
        "69": "3P3V_CLK1", "66": "3P3V_CLK1", "63": "3P3V_CLK1", "60": "3P3V_CLK1",
        "54": "3P3V_CLK1", "51": "3P3V_CLK1", "48": "3P3V_CLK1", "45": "3P3V_CLK1",
        "42": "3P3V_CLK1", "39": "3P3V_CLK1", "36": "3P3V_CLK1", "33": "3P3V_CLK1",
        "30": "3P3V_CLK1", "27": "3P3V_CLK1",
        "67": "DEVCLK.DEV_CLK_P", "68": "DEVCLK.DEV_CLK_N",
        "64": None, "65": None, "61": None, "62": None, "58": None, "59": None,
        "52": None, "53": None,
        "49": "DEVCLK.SYSREF_P", "50": "DEVCLK.SYSREF_N",
        "46": "REFCLK.FSYSREF_P", "47": "REFCLK.FSYSREF_N",
        "43": None, "44": None, "40": None, "41": None, "37": None, "38": None,
        "34": None, "35": None, "31": None, "32": None,
        "28": "REFCLK.GTH0_P", "29": "REFCLK.GTH0_N",
        "25": None, "26": None,
    }
    pg.pins(U28b, t2, n=1, keep=tuple(t2.keys()))
    pg.passive("C", g(256), g(176), "10uF/10V", C0603, "3P3V_CLK1", "GND")
    for i in range(5):
        pg.passive("C", g(268 + 12 * i), g(176), "100nF/10V", C0402, "3P3V_CLK1", "GND")  # ×1.2 见底栏
    pg.text("OUT0=DEV_CLK；OUT5=SYSREF；OUT6=FSYSREF；OUT12=GTH0；OUT13 NC", g(216), g(234), size=1.27)

    # ---- SPI level shift (small-parts-lock §4.1) ----
    pg.box(g(14), g(244), g(200), g(318), "AD9528 SPI / 控制 1.8↔3.3（AXC×2 + 1G125）")
    A0 = pg.part("pascal:SN74AXC4T774RSVR", g(50), g(272), "U0410", "SN74AXC4T774RSVR", FP_AXC)
    pg.pins(A0, {
        "14": "1.8V_DIG", "13": "3P3V_CLK1", "8": "GND", "7": "GND",  # OE̅=GND
        "1": "ADRV_SPI.SCLK", "12": "AD9528_SCLK_3V3", "15": "1.8V_DIG",  # DIR1↑ A→B
        "2": "ADRV_SPI.MOSI", "11": "AD9528_SDIO_3V3", "16": "1.8V_DIG",
        "3": "ADRV_SPI.CS_9528", "10": "AD9528_CS_3V3", "5": "1.8V_DIG",
        "4": "CLK_CTL.AD9528_RESET_B", "9": "AD9528_RESET_3V3", "6": "1.8V_DIG",
    }, n=1, keep=("14", "13", "1", "2", "3", "4", "12", "11", "10", "9", "15", "16", "5", "6", "7"))
    A1 = pg.part("pascal:SN74AXC4T774RSVR", g(120), g(272), "U0411", "SN74AXC4T774RSVR", FP_AXC)
    pg.pins(A1, {
        "14": "1.8V_DIG", "13": "3P3V_CLK1", "8": "GND", "7": "GND",
        "1": "AD9528_SDO_1V8", "12": "AD9528_SDO_3V3", "15": "GND",  # DIR1↓ B→A
        "2": "CLK_CTL.AD9528_STATUS0", "11": "AD9528_STATUS0_3V3", "16": "GND",
        "3": "CLK_CTL.AD9528_STATUS1", "10": "AD9528_STATUS1_3V3", "5": "GND",
        "4": "CLK_CTL.AD9528_SYSREF_REQ", "9": "AD9528_SYSREF_REQ_3V3", "6": "1.8V_DIG",  # DIR4↑
    }, n=1, keep=("14", "13", "1", "2", "3", "4", "12", "11", "10", "9", "15", "16", "5", "6", "7"))
    # A 侧电阻
    pg.passive("R", g(160), g(252), "10.0k", R0402, "ADRV_SPI.CS_9528", "1.8V_DIG")
    pg.passive("R", g(174), g(252), "10.0k", R0402, "CLK_CTL.AD9528_RESET_B", "GND")
    pg.passive("R", g(160), g(264), "10.0k", R0402, "CLK_CTL.AD9528_SYSREF_REQ", "GND")
    # B 侧电阻
    pg.passive("R", g(160), g(276), "100k", R0402, "AD9528_CS_3V3", "3P3V_CLK1")
    pg.passive("R", g(174), g(276), "100k", R0402, "AD9528_RESET_3V3", "GND")
    pg.passive("R", g(160), g(288), "100k", R0402, "AD9528_SDO_3V3", "GND")
    # 1G125：OE̅=CS（选中才驱动共享 MISO）；VCC=1.8V_DIG
    B = pg.part("74xGxx:74LVC1G125", g(50), g(300), "U0412", "74LVC1G125GW,125", FP_1G125)
    # OE label stands next to the VCC rail name: start it above that text
    pg.conn(B, "1", "ADRV_SPI.CS_9528", 6)
    pg.pins(B, {"2": "AD9528_SDO_1V8", "4": "ADRV_SPI.MISO",
                "5": "1.8V_DIG", "3": "GND"}, n=1, keep=("2", "4", "5"))
    pg.passive("R", g(80), g(300), "10.0k", R0402, "ADRV_SPI.MISO", "GND")
    for i, rail in enumerate(("1.8V_DIG", "3P3V_CLK1", "1.8V_DIG", "3P3V_CLK1", "1.8V_DIG")):
        pg.passive("C", g(100 + 12 * i), g(310), "100nF/10V", C0402, rail, "GND")
    pg.text("AXC×2 VCCA/VCCB + 1G125 去耦", g(100), g(318), size=1.27)

    # ---- 9FGV0241 ----
    pg.box(g(206), g(244), g(318), g(318), "9FGV0241：DIF0→GTR0 / DIF1→M.2（SSC 关）")
    U9 = pg.part("pascal:9FGV0241AKILFT", g(236), g(280), "U0403", "9FGV0241AKILFT", FP_9FG)
    t9 = {
        "3": "1.8V_DIG", "7": "1.8V_DIG", "11": "1.8V_DIG", "20": "1.8V_DIG", "16": "1.8V_DIG",
        "1": "XO_25_X1", "2": "XO_25_X2",
        "8": None, "9": None,  # SMBus 不用（3.3 V 脚，勿接 I2C0）
        "22": "9FGV_CKPWRGD", "23": "GND",  # SSC OFF
        "24": "GND", "5": "GND", "6": "GND", "10": "GND", "21": "GND", "25": "GND", "15": "GND",
        "13": "REFCLK.GTR0_P", "14": "REFCLK.GTR0_N", "12": "GND",  # OE0#=GND
        "17": "M2.REFCLK_P", "18": "M2.REFCLK_N", "19": "M2.REFCLK_OE_N",  # OE1# ← MIO30
        "4": None,  # SADR/REF 悬空
    }
    pg.pins(U9, t9, n=1, keep=tuple(t9.keys()))
    pg.passive("R", g(278), g(256), "10.0k", R0402, "1.8V_DIG", "9FGV_CKPWRGD")
    Yc = pg.part("Device:Crystal_GND24", g(292), g(268), "Y0403", "S3225000081040",
                 "Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm")
    pg.pins(Yc, {"1": "XO_25_X1", "3": "XO_25_X2", "2": "GND", "4": "GND"}, n=1, keep=("1", "3"))
    pg.passive("C", g(292), g(292), "8pF/50V", C0402, "XO_25_X1", "GND", dnp=True)
    pg.passive("C", g(304), g(292), "8pF/50V", C0402, "XO_25_X2", "GND", dnp=True)
    pg.passive("C", g(278), g(304), "100nF/10V", C0402, "1.8V_DIG", "GND")
    pg.passive("C", g(254), g(312), "100nF/10V", C0402, "1.8V_DIG", "GND")
    pg.passive("C", g(266), g(312), "10uF/10V", C0603, "1.8V_DIG", "GND")
    pg.text("晶体负载电容 DNP；PS_MGTREFCLK AC 10 nF 在 08 页", g(210), g(312), size=1.27)
    pg.text("OE1#←MIO30，10k↑ 默认停钟（M.2 上电前 parked）", g(210), g(250), size=1.27)

    pg.passive("R", g(176), g(54), "33 1%", R0402, "PS_REF_SRC", "REFCLK.PS_REF_CLK")
    pg.tp(g(188), g(54), "TP0463", "REFCLK.PS_REF_CLK")
    pg.text("F04 probe TP0463 on REFCLK.PS_REF_CLK (PCB place near U0501 ball)", g(118), g(64), size=1.2)
    pg.passive("R", g(182), g(138), "10.0k", R0402, "1.8V_DIG", "AD9545_M6")
    pg.passive("R", g(296), g(256), "10.0k", R0402, "1.8V_DIG", "M2.REFCLK_OE_N")

    # AD9545/AD9528 每个 VDD 电源脚各有一颗就近 100 nF。上方已有 AD9545 ×1、AD9528 ×4，
    # 这里补足到 13 / 19 颗；PCB 必须按电源脚分散放置，不可聚成共享电容阵列。
    pg.box(g(14), g(326), g(198), g(376), "AD9545 VDD 逐脚去耦×1.2（补 15；合计 16）")
    for i in range(15):
        pg.passive("C", g(30 + 28 * (i % 6)), g(342 + 20 * (i // 6)),
                   "100nF/10V", C0402, "1.8V_AD9545", "GND", ref=f"C{4901 + i}")
    pg.box(g(206), g(326), g(358), g(394), "AD9528 电源脚逐脚去耦×1.2（补 18；合计 23）")
    for i in range(18):
        pg.passive("C", g(220 + 24 * (i % 6)), g(342 + 16 * (i // 6)),
                   "100nF/10V", C0402, "3P3V_CLK1", "GND", ref=f"C{4920 + i}")
    return pg
