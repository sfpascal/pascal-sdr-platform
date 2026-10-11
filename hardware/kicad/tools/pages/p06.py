"""Page 06: PS MIO — XAZU4EV units 6–8 + QSPI×2 + SD1-LS + USB3320 ULPI.

MIO map: ps-mio-plan + firmware/hdl/ps8/ps8_mio.csv.
TF: NXS0506 + TPS2116 + TPS22918；供电取 3.3V_DIG（io-audit §3 #8）。
"""
import symgeom
from pagekit import C0402, C0603, R0402, Page, g

RC_START = (700, 700)
FP_XAZU = "pascal:Xilinx_SFVC784_23x23mm_Layout28x28_P0.8mm_Pad0.4mm_NSMD"
FP_MT25 = "pascal:Micron_TBGA-24_6x8mm_Layout5x5_P1.0mm_Pad0.4mm"
FP_USB = "pascal:Microchip_32QFN-5x5B_QFN-32-1EP_5x5mm_P0.5mm_EP3.3x3.3mm"
FP_NXS = "pascal:Nexperia_SOT1161-1_XQFN-16_1.8x2.6mm_P0.4mm"
FP_22918 = "pascal:TI_DBV0006A_SOT-23-6"
FP_2116 = "Package_TO_SOT_SMD:SOT-583-8"  # DRL = SOT-583 8 脚，与 tps2116 p23 DRL0008A 焊盘一致
FP_DM3 = "Connector_Card:microSD_HC_Hirose_DM3AT-SF-PEJM5"
FP_OSC = "pascal:Oscillator_YXC_YSO110TR_3.2x2.5mm"
FP_ZEN = "Diode_SMD:D_SOD-123"
U_SOC = "pascal:XAZU4EV-1SFVC784Q"

# ball → net for MIO units (by PS_MIOn name lookup below)
MIO_NET = {
    # QSPI lower
    0: "QSPI_SCLK", 1: "QSPI_IO1", 2: "QSPI_IO2", 3: "QSPI_IO3",
    4: "QSPI_IO0", 5: "QSPI_CS0_N",
    6: None,  # FBCLK — 悬空
    # QSPI upper
    7: "QSPI_CS1_N", 8: "QSPI_U_IO0", 9: "QSPI_U_IO1",
    10: "QSPI_U_IO2", 11: "QSPI_U_IO3", 12: "QSPI_U_SCLK",
    13: "HMI_IO.USER_KEY_N",
    14: "I2C0.SCL", 15: "I2C0.SDA",
    16: None, 17: None,  # I2C1 预留
    18: "UART0.RX", 19: "UART0.TX",
    20: "GNSS.UART_RX", 21: "GNSS.UART_TX",  # MPSoC TX→F9P RX；F9P TX→MPSoC RX
    22: "PWRCTL.PSHOLD", 23: "PWRCTL.PB_INT_N",
    24: "HMI_IO.TEMP_ALERT_N", 25: "HMI_IO.RTC_INT_N",
    26: "PWRCTL.MCU_INT", 27: "PWRCTL.SSD_PWR_EN", 28: "PWRCTL.OCXO_EN",
    29: None,
    30: "M2.REFCLK_OE_N", 31: "M2.PERST_N",  # CLKREQ# 只在 M.2 侧上拉 3V3_SSD；MIO30 = 9FGV OE1#
    32: None, 33: None, 34: None, 35: None, 36: None, 37: None,
    38: "USB_PHY_RESET_N",
    39: "SDIO1_SEL", 40: None, 41: None, 42: None,  # DIR NC
    43: "SDIO1_BUS_POW", 44: "SDIO1_WP", 45: "SDIO1_CD_N",
    46: "SDIO1_DAT0", 47: "SDIO1_DAT1", 48: "SDIO1_DAT2", 49: "SDIO1_DAT3",
    50: "SDIO1_CMD", 51: "SDIO1_CLK",
    # ULPI — ps8_mio.csv 固定顺序（非 DATA 连续）
    52: "ULPI_CLK", 53: "ULPI_DIR", 54: "ULPI_DATA2", 55: "ULPI_NXT",
    56: "ULPI_DATA0", 57: "ULPI_DATA1", 58: "ULPI_STP", 59: "ULPI_DATA3",
    60: "ULPI_DATA4", 61: "ULPI_DATA5", 62: "ULPI_DATA6", 63: "ULPI_DATA7",
}
for i in range(64, 78):
    MIO_NET[i] = None


def _mio_table(unit):
    tbl = {}
    for num, nm, _et, u, *_ in symgeom.pins(U_SOC):
        if u != unit:
            continue
        if nm.startswith("VCCO_PSIO"):
            tbl[num] = "1.8V_DIG"
        elif nm.startswith("PS_MIO"):
            idx = int(nm.replace("PS_MIO", ""))
            tbl[num] = MIO_NET.get(idx)
        else:
            tbl[num] = None
    return tbl


def _flash(pg, ref, x, y, title, sclk, cs, io0, io1, io2, io3):
    pg.box(x - g(28), y - g(28), x + g(40), y + g(32), title)
    U = pg.part("pascal:MT25QU01GBBB8E12-0AUT", x, y, ref, "MT25QU01GBBB8E12-0AUT", FP_MT25)
    tbl = {
        "B4": "1.8V_DIG", "B3": "GND", "B2": sclk, "C2": cs,
        "D3": io0, "D2": io1, "C4": io2, "D4": io3,
        "A4": "1.8V_DIG",  # ~RESET 上拉等效
    }
    for num, nm, *_ in symgeom.pins("pascal:MT25QU01GBBB8E12-0AUT"):
        if num not in tbl:
            tbl[num] = None  # DNU NC
    pg.pins(U, tbl, n=1, keep=("B4", "B2", "C2", "D3", "D2", "C4", "D4", "A4"))
    pg.passive("C", x + g(24), y - g(16), "100nF/10V", C0402, "1.8V_DIG", "GND")
    pg.passive("C", x + g(24), y - g(4), "1uF/10V", C0402, "1.8V_DIG", "GND")


def draw(sheet, inst):
    pg = Page(sheet, inst, RC_START)
    pg.text("PS MIO：单元6–8（bank 500/501/502 = 1.8V_DIG）。QSPI 双并联；SD1-LS；USB3320 ULPI。",
            g(16), g(16), size=1.5)
    pg.text("UART0 经层次总线接 05 页 TC2050；TF 供电 3.3V_DIG（io-audit §3 #8）；MIO43 10k 上拉默认有电。",
            g(16), g(19), size=1.5)

    # ---- three MIO units ----
    placements = [
        (6, g(70), g(90), "单元6 bank500 MIO0–25"),
        (7, g(210), g(90), "单元7 bank501 MIO26–51"),
        (8, g(70), g(220), "单元8 bank502 MIO52–77"),
    ]
    for unit, x, y, title in placements:
        pg.box(x - g(52), y - g(52), x + g(58), y + g(58), title)
        U = pg.part(U_SOC, x, y, "U0501", "XAZU4EV-1SFVC784Q", FP_XAZU, unit=unit, label_side="t")
        tbl = _mio_table(unit)
        pg.pins(U, tbl, n=1, keep=tuple(tbl.keys()))

    # ---- QSPI ×2 ----
    _flash(pg, "U0601", g(200), g(210), "QSPI #1 下片",
           "QSPI_SCLK", "QSPI_CS0_N", "QSPI_IO0", "QSPI_IO1", "QSPI_IO2", "QSPI_IO3")
    _flash(pg, "U0602", g(280), g(210), "QSPI #2 上片",
           "QSPI_U_SCLK", "QSPI_CS1_N", "QSPI_U_IO0", "QSPI_U_IO1", "QSPI_U_IO2", "QSPI_U_IO3")
    pg.text("MIO6 FBCLK 悬空", g(200), g(248), size=1.27)

    # ---- GPIO / bus pulls (ps-mio §6.1) ----
    pg.box(g(148), g(260), g(330), g(330), "MIO 外围上下拉（§6.1）")
    # I2C0
    pg.passive("R", g(168), g(276), "2.20k", R0402, "1.8V_DIG", "I2C0.SCL")
    pg.passive("R", g(188), g(276), "2.20k", R0402, "1.8V_DIG", "I2C0.SDA")
    # keys / alerts
    pg.passive("R", g(208), g(276), "10.0k", R0402, "1.8V_DIG", "HMI_IO.USER_KEY_N")
    pg.passive("C", g(228), g(276), "100nF/10V", C0402, "HMI_IO.USER_KEY_N", "GND")
    pg.passive("R", g(268), g(276), "10.0k", R0402, "1.8V_DIG", "HMI_IO.TEMP_ALERT_N")
    pg.passive("R", g(288), g(276), "10.0k", R0402, "1.8V_DIG", "HMI_IO.RTC_INT_N")
    # QSPI W#/HOLD#（DQ2/DQ3）4.7k 上拉（UG583 p209）；PSHOLD / SSD_PWR_EN / OCXO_EN 下拉在器件页
    for net, x in (("QSPI_IO2", g(168)), ("QSPI_IO3", g(188)),
                   ("QSPI_U_IO2", g(208)), ("QSPI_U_IO3", g(228))):
        pg.passive("R", x, g(296), "4.70k", R0402, "1.8V_DIG", net)
    # FSBL-前保持低
    for net, x in (("M2.PERST_N", g(248)), ("USB_PHY_RESET_N", g(268)),
                   ("SDIO1_SEL", g(288))):
        pg.passive("R", x, g(296), "4.70k", R0402, net, "GND")
    # SD: bus_pow 上拉（io-audit）；WP 下拉；CD 上拉
    pg.passive("R", g(168), g(316), "10.0k", R0402, "1.8V_DIG", "SDIO1_BUS_POW")
    pg.passive("R", g(188), g(316), "4.70k", R0402, "SDIO1_WP", "GND")
    pg.passive("R", g(208), g(316), "4.70k", R0402, "1.8V_DIG", "SDIO1_CD_N")
    pg.passive("R", g(228), g(316), "4.70k", R0402, "SDIO1_BUS_POW", "GND", dnp=True)
    pg.passive("R", g(288), g(316), "10.0k", R0402, "1.8V_DIG", "QSPI_CS0_N")
    pg.passive("R", g(308), g(316), "10.0k", R0402, "1.8V_DIG", "QSPI_CS1_N")
    pg.text("BUS_POW：10k↑默认有电，4.7k↓ DNP 退路；QSPI CS 10k↑", g(168), g(327), size=1.27)

    # ---- SD path ----
    pg.box(g(14), g(290), g(140), g(400), "SD1-LS：TPS22918 + TPS2116 + NXS0506")
    # TPS22918 card VDD
    S = pg.part("pascal:TPS22918DBVR", g(40), g(316), "U0603", "TPS22918DBVR", FP_22918)
    pg.pins(S, {
        "1": "3.3V_DIG", "3": "SDIO1_BUS_POW", "4": "SD_CT",
        "2": "GND", "6": "SD_VDD", "5": "SD_VDD",
    }, n=1, keep=("1", "3", "4", "6", "5"))
    pg.passive("C", g(64), g(304), "1uF/10V", C0402, "3.3V_DIG", "GND")
    pg.passive("C", g(84), g(304), "1000pF/50V", C0402, "SD_CT", "GND")
    pg.passive("C", g(64), g(326), "10uF/10V", C0603, "SD_VDD", "GND")
    pg.passive("C", g(84), g(326), "100nF/10V", C0402, "SD_VDD", "GND")

    # TPS2116 VCCB mux
    M = pg.part("Power_Management:TPS2116DRL", g(40), g(370), "U0604", "TPS2116DRLR", FP_2116)
    pg.pins(M, {
        "3": "1.8V_DIG", "6": "3.3V_DIG", "4": "SDIO1_SEL",
        "5": "SD_MODE", "1": "GND", "2": "SD_VCCB", "7": "SD_VCCB", "8": None,
    }, n=1, keep=("3", "6", "4", "5", "2", "7"))
    pg.passive("R", g(70), g(358), "10.0k", R0402, "3.3V_DIG", "SD_MODE")
    pg.passive("C", g(88), g(358), "100nF/10V", C0402, "1.8V_DIG", "GND")
    pg.passive("C", g(106), g(358), "100nF/10V", C0402, "3.3V_DIG", "GND")
    pg.passive("C", g(70), g(382), "1uF/10V", C0402, "SD_VCCB", "GND")
    pg.passive("R", g(88), g(382), "1.00k", R0402, "SD_VCCB", "GND")

    # NXS0506
    pg.box(g(148), g(336), g(330), g(402), "SD 电平转换 NXS0506 + DM3AT（MIO→A 侧 0 Ω 位）")
    N = pg.part("pascal:NXS0506GU", g(200), g(360), "U0605", "NXS0506GU", FP_NXS)
    pg.pins(N, {
        "15": "1.8V_DIG", "14": "SD_VCCB", "7": "GND",
        "5": "SD_CLKA", "16": "SD_CMDA",
        "3": "SD_DAT0A", "4": "SD_DAT1A", "1": "SD_DAT2A", "2": "SD_DAT3A",
        "6": None,  # CLKFB NC
        "8": "SD_CLKB", "13": "SD_CMDB",
        "10": "SD_DAT0B", "9": "SD_DAT1B", "12": "SD_DAT2B", "11": "SD_DAT3B",
    }, n=1, keep=("15", "14", "5", "16", "3", "4", "1", "2", "8", "13", "10", "9", "12", "11"))
    pg.passive("C", g(240), g(354), "100nF/10V", C0402, "1.8V_DIG", "GND")
    pg.passive("C", g(256), g(354), "100nF/10V", C0402, "SD_VCCB", "GND")
    # NXS0506GU 已在 A/B 两侧集成约 22.5/15 Ω 串阻；MIO→A 侧保留 0 Ω 调试位。
    for a, b, x in (
        ("SDIO1_CLK", "SD_CLKA", g(168)), ("SDIO1_CMD", "SD_CMDA", g(188)),
        ("SDIO1_DAT0", "SD_DAT0A", g(208)), ("SDIO1_DAT1", "SD_DAT1A", g(228)),
        ("SDIO1_DAT2", "SD_DAT2A", g(248)), ("SDIO1_DAT3", "SD_DAT3A", g(268)),
    ):
        pg.passive("R", x, g(388), "0", R0402, a, b)

    # DM3AT
    J = pg.part("Connector:Micro_SD_Card_Det_Hirose_DM3AT", g(300), g(360),
                "J0601", "DM3AT-SF-PEJM5", FP_DM3)
    pg.pins(J, {
        "1": "SD_DAT2B", "2": "SD_DAT3B", "3": "SD_CMDB", "4": "SD_VDD",
        "5": "SD_CLKB", "6": "GND", "7": "SD_DAT0B", "8": "SD_DAT1B",
        "9": "GND", "10": "SDIO1_CD_N", "SH": "GND",
    }, n=1, keep=("1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "SH"))

    # ---- USB3320 ----
    pg.box(g(14), g(410), g(330), g(500), "USB3320C ULPI + 24 MHz OT3225；D±→USB_C1；VBUS 10k+5.6V")
    U = pg.part("pascal:USB3320C-EZK-TR", g(70), g(460), "U0606", "USB3320C-EZK-TR", FP_USB)
    # ID 紧邻 VBUS_SENSE，单独向外引出，避免自动并脚线跨过 pin22。
    pg.conn(U, "23", "3.3V_DIG", 6)
    pg.pins(U, {
        "21": "3.3V_DIG", "20": "3.3V_DIG",  # VBAT+VDD33
        "28": "1.8V_DIG", "30": "1.8V_DIG", "32": "1.8V_DIG",
        "26": "USB_REFCLK", "25": None,  # XO NC（有源晶振）
        "8": "1.8V_DIG", "11": "1.8V_DIG", "14": "1.8V_DIG",  # REFSEL=111 → 24 MHz
        "27": "USB_PHY_RESET_N",
        "1": "ULPI_CLK", "31": "ULPI_DIR", "2": "ULPI_NXT", "29": "ULPI_STP_PHY",
        "3": "ULPI_DATA0_PHY", "4": "ULPI_DATA1_PHY", "5": "ULPI_DATA2_PHY", "6": "ULPI_DATA3_PHY",
        "7": "ULPI_DATA4_PHY", "9": "ULPI_DATA5_PHY", "10": "ULPI_DATA6_PHY", "13": "ULPI_DATA7_PHY",
        "33": "GND",
        "18": "USB_C1.DP", "19": "USB_C1.DN",
        "22": "USB_VBUS_SENSE", "23": None,  # Device-only：ID 已单独接 VDD33
        "17": None, "15": None, "16": None, "12": None,
        "24": "USB_RBIAS",
    }, n=1, keep=("21", "20", "28", "30", "32", "26", "8", "11", "14", "27",
                  "1", "31", "2", "29", "3", "4", "5", "6", "7", "9", "10", "13",
                  "18", "19", "22", "24"))
    pg.passive("R", g(120), g(430), "8.06k 1%", R0402, "USB_RBIAS", "GND")
    pg.passive("R", g(140), g(430), "10.0k", R0402, "USB_C1.VBUS", "USB_VBUS_SENSE")
    Z = pg.part("Device:D_Zener", g(176), g(430), "D0601", "BZT52C5V6", FP_ZEN)
    pg.pins(Z, {"1": "USB_VBUS_SENSE", "2": "GND"}, n=1)  # K=1 A=2
    # VDD33 需 2.2 µF（ESR<1 Ω）贴近 pin 20
    for rail, x, bulk in (("3.3V_DIG", g(120), "2.2uF/10V"), ("1.8V_DIG", g(140), "1uF/10V")):
        pg.passive("C", x, g(456), "100nF/10V", C0402, rail, "GND")
        pg.passive("C", x, g(478), bulk, C0402, rail, "GND")

    # UG583 p211：60 MHz ULPI DATA[7:0]/STP 在 MPSoC 端串 30 Ω。
    pg.box(g(154), g(504), g(250), g(548), "ULPI 源端串阻（靠近 MPSoC）")
    for i in range(8):
        pg.passive("R", g(170 + 20 * (i % 4)), g(516 + 18 * (i // 4)), "30 1%", R0402,
                   f"ULPI_DATA{i}", f"ULPI_DATA{i}_PHY", ref=f"R{730 + i:04d}", horiz=True)
    pg.passive("R", g(170), g(544), "30 1%", R0402, "ULPI_STP", "ULPI_STP_PHY",
               ref="R0738", horiz=True)

    Y = pg.part("Oscillator:ASE-xxxMHz", g(220), g(450), "Y0601", "OT322524MJBA4SL 24MHz", FP_OSC)
    pg.pins(Y, {"4": "1.8V_DIG", "1": "1.8V_DIG", "2": "GND", "3": "USB_OSC"},
            n=1, keep=("4", "1", "3"))
    pg.passive("R", g(250), g(440), "22.0", R0402, "USB_OSC", "USB_REFCLK")
    pg.passive("C", g(250), g(456), "100nF/10V", C0402, "1.8V_DIG", "GND")
    return pg
