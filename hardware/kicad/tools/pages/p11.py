"""Page 11: GNSS ZED-F9P + 3.0 V LDO + UART 1.8↔3.0 + PPS 缓冲 + 铷钟口。"""
from pagekit import C0402, C0603, R0402, Page, g

RC_START = (1200, 1200)
FP_F9P = "RF_GPS:ublox_ZED"
FP_SOT23 = "Package_TO_SOT_SMD:SOT-23"
FP_ESD = "Diode_SMD:D_SOD-882"
FP_ML414 = "pascal:Battery_ML414H_IV01E"
FP_LDO = "pascal:TI_DBV0005A_SOT-23-5"
FP_1T45 = "pascal:TI_DBV0006A_SOT-23-6"
FP_2552 = "pascal:TI_DBV0006A_SOT-23-6"
FP_2G17 = "pascal:TI_DCK0006A_SC-70-6"  # DCK = SC-70 6 脚，焊盘按 footprint-audit-2026-10-08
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
    pg.passive("C", g(70), g(60), "1uF/10V", C0402, "GNSS_3V0", "GND")
    # F9P VCC 33/34 旁；LP5907 总输出电容 ≤ 10 µF
    pg.passive("C", g(86), g(40), "4.7uF/10V", C0603, "GNSS_3V0", "GND")
    pg.passive("C", g(86), g(60), "100nF/10V", C0402, "GNSS_3V0", "GND")
    pg.passive("C", g(100), g(60), "10nF/25V", C0402, "GNSS_3V0", "GND")
    # F9P
    pg.box(g(120), g(24), g(280), g(160), "U1102 ZED-F9P")
    F = pg.part("RF_GPS:ZED-F9P", g(180), g(90), "U1102", "ZED-F9P-15B", FP_F9P)
    tbl = {
        "33": "GNSS_3V0", "34": "GNSS_3V0",
        "1": "GND", "3": "GND", "12": "GND", "14": "GND", "32": "GND",
        "37": "GND", "41": "GND", "48": "GND", "55": "GND",
        "2": "GNSS_RF_IN",
        "36": "V_BCKP", "38": "GND",  # 本版不用模组 USB → V_USB 接地
        "42": "GNSS_TXD_3V0", "43": "GNSS_RXD_3V0",
        "49": "F9P_RESET_N", "50": "F9P_SAFEBOOT_N",
        "53": "GNSS_TIMEPULSE",
        "5": "ANT_OFF", "6": "ANT_SHORT_N", "4": "ANT_DETECT",
        "47": None,  # D_SEL open → UART1/I2C on 42–45 (D_SEL=0 selects SPI)
    }
    # remaining reserved / unused NC
    for num, nm, *_ in __import__("symgeom").pins("RF_GPS:ZED-F9P"):
        if num not in tbl:
            tbl[num] = None
    pg.pins(F, tbl, n=1, keep=tuple(k for k, v in tbl.items() if v))

    # UART level shift
    pg.box(g(14), g(90), g(110), g(180), "UART1 1.8↔3.0（LVC1T45×2）")
    # MPSoC TX (UART_RX net name from F9P view) → F9P RXD
    A = pg.part("Logic_LevelTranslator:SN74LVC1T45DBV", g(40), g(120), "U1103", "SN74LVC1T45DBVR", FP_1T45,
                dy=10.16)
    # VCCB label runs sideways above the VCCA rail name instead of standing next to it
    pg.conn(A, "6", "GNSS_3V0", 4, ldir=(1, 0))
    pg.pins(A, {
        "1": "1.8V_DIG", "2": "GND",
        "3": "GNSS.UART_RX", "4": "GNSS_RXD_3V0", "5": "1.8V_DIG",  # DIR=A→B
    }, n=1, keep=("1", "3", "4", "5"))
    # F9P TXD → MPSoC RX
    B = pg.part("Logic_LevelTranslator:SN74LVC1T45DBV", g(40), g(156), "U1104", "SN74LVC1T45DBVR", FP_1T45,
                dy=10.16)
    pg.conn(B, "6", "GNSS_3V0", 4, ldir=(1, 0))
    pg.pins(B, {
        "1": "1.8V_DIG", "2": "GND",
        "3": "GNSS.UART_TX", "4": "GNSS_TXD_3V0", "5": "GND",  # DIR 以 VCCA 为参考，低 = B→A
    }, n=1, keep=("1", "3", "4", "5"))

    # PPS buffer
    pg.box(g(290), g(24), g(330), g(100), "PPS 缓冲")
    P = pg.part("74xGxx:74LVC2G17", g(310), g(50), "U1105", "SN74LVC2G17DCKR", FP_2G17, unit=1)
    pg.pins(P, {"1": "GNSS_TIMEPULSE", "6": "GNSS_PPS"}, n=1)
    P3 = pg.part("74xGxx:74LVC2G17", g(310), g(50), "U1105", "SN74LVC2G17DCKR", FP_2G17, unit=3)
    pg.pins(P3, {"5": "3.3V_DIG", "2": "GND"}, n=1, keep=("5", "2"))
    # 第二门：TIMEPULSE 1:2 扇出给 PL
    P2 = pg.part("74xGxx:74LVC2G17", g(310), g(80), "U1105", "SN74LVC2G17DCKR", FP_2G17, unit=2)
    pg.pins(P2, {"3": "GNSS_TIMEPULSE", "4": "GNSS.TIMEPULSE2"}, n=1, keep=("3", "4"))
    # Antenna bias
    pg.box(g(14), g(190), g(160), g(270), "天线偏置 TPS2552")
    S = pg.part("pascal:TPS2552DBVR-1", g(50), g(230), "U1106", "TPS2552DBVR-1", FP_2552)
    pg.pins(S, {
        "1": "3.3V_DIG", "3": "ANT_OFF", "5": "ANT_ILIM",
        "2": "GND", "6": "ANT_BIAS", "4": "ANT_SHORT_N",
    }, n=1, keep=("1", "3", "5", "6", "4"))
    pg.passive("R", g(90), g(216), "210k 1%", R0402, "ANT_ILIM", "GND")
    # TCCH-80+ 原厂明确列出 active antenna 应用；50–8200 MHz 典型插损约 0.35–0.57 dB，
    # 相比 0603 磁珠在 L1/L2/L5 的约 108–146 Ω，不再形成约 0.6–0.8 dB 的并联加载。
    # pin1 为 RF+DC，pin3 为 DC；pin2/4 NC，安装面必须隔离无关导体。
    choke = pg.part(
        "pascal:TCCH-80+", g(90), g(236), "L1101", "TCCH-80+",
        "pascal:Mini-Circuits_GU1604_TCCH-80", label_side="r",
    )
    pg.pins(choke, {"1": "GNSS_RF", "3": "ANT_BIAS", "2": None, "4": None},
            n=1, keep=("1", "3"))
    pg.passive("C", g(76), g(256), "100nF/10V", C0402, "ANT_BIAS", "GND")
    pg.diode("Device:D_TVS", g(120), g(256), "D1101", "PESD5V0F1BL,315", FP_ESD, "GNSS_RF", "GND")
    J = pg.part("Connector:Conn_Coaxial", g(140), g(250), "J1101", "GPPO-JHD12", FP_SSMP)
    pg.pins(J, {"1": "GNSS_RF", "2": "GND"}, n=1)
    # EN̅ = ANT_OFF（高 = 关天线，默认关）；FAULT̅ → ANT_SHORT_N；ANT_DETECT 本版不做开路检测
    pg.passive("R", g(20), g(256), "100k", R0402, "GNSS_3V0", "ANT_OFF", ldir=(-1, 0))
    pg.passive("R", g(36), g(256), "10k", R0402, "GNSS_3V0", "ANT_SHORT_N")
    pg.passive("R", g(100), g(256), "10k", R0402, "GNSS_3V0", "ANT_DETECT")
    pg.text("F9P VCC_RF 悬空；偏置由 3.3V_DIG → TPS2552-1（限流 110–150 mA）注入", g(16), g(268), size=1.27)

    # 前端 π 预留（small-parts-lock §6.2）：串联位用 47 pF C0G 兼作隔直，偏置不进 RF_IN；两并联位定频后填
    pg.box(g(14), g(276), g(160), g(310), "GNSS 前端 π 预留 + 隔直")
    pg.passive("C", g(36), g(294), "DNP", C0402, "GNSS_RF", "GND", dnp=True)
    pg.passive("C", g(60), g(288), "47pF C0G", C0402, "GNSS_RF", "GNSS_RF_IN", horiz=True)
    pg.passive("C", g(84), g(294), "DNP", C0402, "GNSS_RF_IN", "GND", dnp=True)
    pg.text("座 → ESD → Bias-T → π → F9P RF_IN；50 Ω 同面短走", g(96), g(300), size=1.27)

    # V_BCKP 后备 + RESET / SAFEBOOT N-MOS
    pg.box(g(170), g(258), g(330), g(330), "V_BCKP 后备电芯 / RESET·SAFEBOOT 开漏驱动")
    pg.diode("Device:D_Schottky", g(182), g(284), "D1102", "BAT54J,115", "Diode_SMD:D_SOD-323F",
             "VBCKP_CHG", "GNSS_3V0")
    pg.passive("R", g(200), g(284), "1k", R0402, "VBCKP_CHG", "V_BCKP")
    pg.passive("C", g(216), g(284), "4.7uF/10V", C0402, "V_BCKP", "GND")
    pg.flag("V_BCKP", g(200), g(270))
    Bt = pg.part("Device:Battery_Cell", g(232), g(284), "BT1101", "ML414H IV01E", FP_ML414, label_side="r")
    pg.conn(Bt, "1", "V_BCKP")
    pg.conn(Bt, "2", "GND")
    pg.text("充电约 2.7 V（ML414H 2.7–3.1 V）；V_BCKP ≥2 µF", g(174), g(300), size=1.27)
    for i, (gate, drain) in enumerate((("GNSS.RESET_N", "F9P_RESET_N"), ("GNSS.SAFEBOOT_N", "F9P_SAFEBOOT_N"))):
        x = g(276 + 40 * i)
        Q = pg.part("Transistor_FET:2N7002", x, g(284), f"Q110{i + 1}", "Si2302CDS-T1-GE3", FP_SOT23,
                    label_side="r")
        pg.conn(Q, "1", gate, ldir=(-1, 0))
        pg.conn(Q, "2", "GND")
        pg.conn(Q, "3", drain)
        pg.passive("R", x - g(12), g(300), "100k", R0402, gate, "GND", ldir=(-1, 0))
    pg.text("PL 驱动高电平 = 拉低 F9P RESET_N / SAFEBOOT_N", g(250), g(320), size=1.27)

    # Rubidium 10 MHz
    pg.box(g(170), g(190), g(280), g(250), "铷钟 10 MHz → RB_10M（衰减在 04）")
    Jr = pg.part("Connector:Conn_Coaxial", g(210), g(220), "J1102", "GPPO-JHD12", FP_SSMP)
    pg.pins(Jr, {"1": "RB_10M", "2": "GND"}, n=1)
    return pg
