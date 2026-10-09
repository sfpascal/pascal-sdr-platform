"""Page 11: GNSS ZED-F9P + 3.0 V LDO + UART 1.8↔3.0 + PPS 缓冲 + 铷钟口。"""
from pagekit import C0402, C0603, R0402, Page, g

RC_START = (1200, 1200)
FP_F9P = "RF_GPS:u-blox_ZED-F9P"
FP_LDO = "Package_TO_SOT_SMD:SOT-23-5"
FP_1T45 = "Package_TO_SOT_SMD:SOT-23-6"
FP_2552 = "pascal:TI_DBV0006A_SOT-23-6"
FP_2G17 = "Package_TO_SOT_SMD:SOT-353_SC-70-5"
FP_SSMP = "pascal:RF_GPPO_Gwave_GPPO-JHD12_EdgeNotch_3.15x4.2mm"


def draw(sheet, inst):
    pg = Page(sheet, inst, RC_START)
    pg.text("GNSS：ZED-F9P + LP5907 3.0 V；UART1 经 LVC1T45×2；TIMEPULSE→LVC2G17→GNSS_PPS；铷钟口→RB_10M。",
            g(16), g(16), size=1.5)

    # LDO
    pg.box(g(14), g(24), g(110), g(80), "LP5907 → GNSS_3V0")
    L = pg.part("Regulator_Linear:LP5907MFX-3.0", g(40), g(50), "U1101", "LP5907MFX-3.0", FP_LDO)
    pg.pins(L, {"1": "3.3V_DIG", "3": "3.3V_DIG", "2": "GND", "5": "GNSS_3V0", "4": None},
            n=1, keep=("1", "3", "5"))
    pg.passive("C", g(70), g(40), "1uF/10V", C0402, "3.3V_DIG", "GND")
    pg.passive("C", g(70), g(56), "1uF/10V", C0402, "GNSS_3V0", "GND")
    pg.flag("GNSS_3V0", g(90), g(40))

    # F9P
    pg.box(g(120), g(24), g(280), g(160), "U1102 ZED-F9P")
    F = pg.part("RF_GPS:ZED-F9P", g(180), g(90), "U1102", "ZED-F9P-15B", FP_F9P)
    tbl = {
        "33": "GNSS_3V0", "34": "GNSS_3V0", "7": "GNSS_3V0",
        "1": "GND", "3": "GND", "12": "GND", "14": "GND", "32": "GND",
        "37": "GND", "41": "GND", "48": "GND", "55": "GND",
        "2": "GNSS_RF",
        "42": "GNSS_TXD_3V0", "43": "GNSS_RXD_3V0",
        "49": "GNSS.RESET_N", "50": "GNSS.SAFEBOOT_N",
        "53": "GNSS_TIMEPULSE",
        "5": "GNSS.ANT_OFF", "6": "GNSS.ANT_SHORT",
        "4": "GNSS.ANT_OPEN",
        "47": "GND",  # D_SEL=0 → UART
    }
    # remaining reserved / unused NC
    for num, nm, *_ in __import__("symgeom").pins("RF_GPS:ZED-F9P"):
        if num not in tbl:
            tbl[num] = None
    pg.pins(F, tbl, n=1, keep=tuple(k for k, v in tbl.items() if v))

    # UART level shift
    pg.box(g(14), g(90), g(110), g(180), "UART1 1.8↔3.0（LVC1T45×2）")
    # MPSoC TX (UART_RX net name from F9P view) → F9P RXD
    A = pg.part("Logic_LevelTranslator:SN74LVC1T45DBV", g(40), g(120), "U1103", "SN74LVC1T45DBVR", FP_1T45)
    pg.pins(A, {
        "1": "1.8V_DIG", "6": "GNSS_3V0", "2": "GND",
        "3": "GNSS.UART_RX", "4": "GNSS_RXD_3V0", "5": "1.8V_DIG",  # DIR=A→B
    }, n=1, keep=("1", "6", "3", "4", "5"))
    # F9P TXD → MPSoC RX
    B = pg.part("Logic_LevelTranslator:SN74LVC1T45DBV", g(40), g(156), "U1104", "SN74LVC1T45DBVR", FP_1T45)
    pg.pins(B, {
        "1": "1.8V_DIG", "6": "GNSS_3V0", "2": "GND",
        "3": "GNSS.UART_TX", "4": "GNSS_TXD_3V0", "5": "GNSS_3V0",  # DIR=B→A
    }, n=1, keep=("1", "6", "3", "4", "5"))

    # PPS buffer
    pg.box(g(290), g(24), g(330), g(100), "PPS 缓冲")
    P = pg.part("74xGxx:74LVC2G17", g(310), g(50), "U1105", "SN74LVC2G17DCKR", FP_2G17, unit=1)
    pg.pins(P, {"1": "GNSS_TIMEPULSE", "6": "GNSS_PPS"}, n=1)
    P3 = pg.part("74xGxx:74LVC2G17", g(310), g(50), "U1105", "SN74LVC2G17DCKR", FP_2G17, unit=3)
    pg.pins(P3, {"5": "3.3V_DIG", "2": "GND"}, n=1, keep=("5", "2"))
    # second gate → TIMEPULSE2 if needed
    P2 = pg.part("74xGxx:74LVC2G17", g(310), g(80), "U1105", "SN74LVC2G17DCKR", FP_2G17, unit=2)
    pg.pins(P2, {"3": None, "4": "GNSS.TIMEPULSE2"}, n=1, keep=("4",))
    pg.s.glabel("GNSS_PPS", g(300), g(36), shape="output", angle=0)

    # Antenna bias
    pg.box(g(14), g(190), g(160), g(270), "天线偏置 TPS2552")
    S = pg.part("pascal:TPS2552DBVR-1", g(50), g(230), "U1106", "TPS2552DBVR-1", FP_2552)
    pg.pins(S, {
        "1": "3.3V_DIG", "3": "GNSS.ANT_OFF", "5": "ANT_ILIM",
        "2": "GND", "6": "ANT_BIAS", "4": "GNSS.ANT_SHORT",
    }, n=1, keep=("1", "3", "5", "6", "4"))
    pg.passive("R", g(90), g(216), "210k 1%", R0402, "ANT_ILIM", "GND")
    pg.passive("L", g(90), g(236), "BLM18KG471", "pascal:L_Murata_BLM18KG_0603", "ANT_BIAS", "GNSS_RF",
               ref="FB1101", horiz=True)
    pg.passive("C", g(120), g(236), "100pF/50V", C0402, "GNSS_RF", "GND")
    J = pg.part("Connector:Conn_Coaxial", g(140), g(250), "J1101", "JL-SSMP-JHD02B", FP_SSMP)
    pg.pins(J, {"1": "GNSS_RF", "2": "GND"}, n=1)

    # Rubidium 10 MHz
    pg.box(g(170), g(190), g(280), g(250), "铷钟 10 MHz → RB_10M（衰减在 04）")
    Jr = pg.part("Connector:Conn_Coaxial", g(210), g(220), "J1102", "JL-SSMP-JHD02B", FP_SSMP)
    pg.pins(Jr, {"1": "RB_10M", "2": "GND"}, n=1)
    pg.s.glabel("RB_10M", g(240), g(210), shape="output", angle=0)
    return pg
