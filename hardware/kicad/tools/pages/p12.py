"""Page 12: AMOLED+SGM3833+FH26、按键、SK6805、风扇、TMP/SHT/IMU/RTC。"""
import symgeom
from pagekit import C0402, C0603, R0402, Page, g

RC_START = (1300, 1300)
FP_SGM = "pascal:SGMicro_TQFN-16-1EP_3x3mm_P0.5mm_EP1.7x1.7mm"
FP_FH = "Connector_FFC-FPC:Hirose_FH26-33S-0.3SHW_2Rows-33Pins-1MP_P0.60mm_Horizontal"
FP_1T45 = "Package_TO_SOT_SMD:SOT-23-6"
FP_709 = "Package_TO_SOT_SMD:SOT-23-5"
FP_22918 = "pascal:TI_DBV0006A_SOT-23-6"
FP_ISM = "Package_LGA:LGA-14_3x2.5mm_P0.5mm_LayoutBorder3x4y"
FP_SHT = "Sensor_Humidity:Sensirion_DFN-4_1.5x1.5mm_P0.8mm_SHT4x_NoCentralPad"
FP_TMP = "Package_SON:Texas_DSG0008A_WSON-8-1EP_2x2mm_P0.5mm_EP0.9x1.6mm_ThermalVias"
FP_RTC = "Package_SON:MicroCrystal_C7_SON-8_1.5x3.2mm_P0.9mm"
FP_9306 = "Package_SO:VSSOP-8_2.3x2mm_P0.5mm"
FP_FAN = "Connector_Molex:Molex_PicoBlade_53261-0471_1x04-1MP_P1.25mm_Horizontal"
FP_LED = "pascal:LED_SK6805-1515_1.5x1.5mm"
FP_KEY = "Button_Switch_SMD:SW_Push_1P1T-MP_NO_Horizontal_Alps_SKRTLAE010"
FP_BAT = "Battery:BatteryHolder_Keystone_3000_1x12mm"
FP_L47 = "pascal:L_Murata_DFE322520F"
FP_L10 = "pascal:L_Murata_LQH3NP"
FP_SOT23 = "Package_TO_SOT_SMD:SOT-23"


def fh26_table():
    """HD191001C33 33P + connectors §1 / amoled §3.1 QSPI。"""
    t = {
        "1": None, "2": None, "3": None, "4": None, "5": None,
        "6": "GND",
        "7": "3.3V_DIG",          # VCI
        "8": "1.8V_DIG",          # IOVCC
        "9": "LCD.SWIRE",
        "10": "LCD.OL_EN",
        "11": "LCD.TE",
        "12": "LCD.RESET_N",
        "13": "LCD_SDO",          # 0Ω DNP → D0
        "14": "LCD.D0",
        "15": "LCD.D1",
        "16": "LCD.SCLK",
        "17": "LCD.CSN",
        "18": "LCD.D2",
        "19": "LCD.D3",
        "20": None, "21": None, "22": None, "23": None, "24": None, "25": None,
        "26": None, "27": None, "28": None,
        "29": None,               # VPP
        "30": "ELVDD", "31": "ELVDD",
        "32": "ELVSS", "33": "ELVSS",
        "MP1": "GND", "MP2": "GND",
    }
    return t


def draw(sheet, inst):
    pg = Page(sheet, inst, RC_START)
    pg.text("HMI：FH26W+SGM3833、按键、SK6805、风扇 PicoBlade、TMP1075×3/SHT40/ISM330、RV-3028。",
            g(16), g(16), size=1.5)

    # ===== SGM3833 + Q1/Q2 + L =====
    pg.box(g(14), g(24), g(200), g(150), "SGM3833B + SI2301/Si2302 + 电感")
    # Q1 P-MOS load switch
    Q1 = pg.part("Device:Q_PMOS", g(36), g(50), "Q1201", "SI2301CDS-T1-GE3", FP_SOT23, label_side="t")
    pg.pins(Q1, {"S": "3.3V_DIG", "D": "SGM_VIN", "G": "SGM_QG"}, n=1, keep=("S", "D", "G"))
    pg.passive("R", g(56), g(40), "100k", R0402, "3.3V_DIG", "SGM_QG")
    # Q2 N-MOS driven by OL_EN
    Q2 = pg.part("Device:Q_NMOS", g(36), g(80), "Q1202", "Si2302CDS-T1-GE3", FP_SOT23, label_side="t")
    pg.pins(Q2, {"G": "LCD.OL_EN", "D": "SGM_QG", "S": "GND"}, n=1, keep=("G", "D"))
    pg.passive("R", g(56), g(70), "10.0k", R0402, "LCD.OL_EN", "GND")

    U = pg.part("pascal:SGM3833BYTQ16G", g(110), g(70), "U1201", "SGM3833BYTQ16G", FP_SGM)
    st = {}
    for num, nm, *_ in symgeom.pins("pascal:SGM3833BYTQ16G"):
        m = {
            "PVIN": "SGM_VIN", "AVIN": "SGM_VIN",
            "AGND": "GND", "PGND1": "GND", "PGND2": "GND",
            "CTRL": "LCD.SWIRE", "EN_VO3": "LCD.OL_EN",
            "SW1": "SGM_SW1", "VO1": "ELVDD", "FBS": "ELVDD",
            "SW2": "SGM_SW2", "VO2": "ELVSS",
            "SW3": "SGM_SW3", "VO3": None,
            "FD": None, "CT": None,
        }
        st[num] = m.get(nm)
    pg.pins(U, st, n=1, keep=tuple(k for k, v in st.items() if v and v not in ("GND", "SGM_VIN")))
    pg.passive("L", g(150), g(40), "4.7uH", FP_L47, "SGM_VIN", "SGM_SW1", ref="L1201", horiz=True)
    pg.passive("L", g(150), g(60), "4.7uH", FP_L47, "SGM_VIN", "SGM_SW2", ref="L1202", horiz=True)
    pg.passive("L", g(150), g(80), "10uH", FP_L10, "SGM_VIN", "SGM_SW3", ref="L1203", horiz=True)
    pg.passive("C", g(170), g(50), "10uF/10V", C0603, "ELVDD", "GND")
    pg.passive("C", g(170), g(70), "10uF/10V", C0603, "ELVSS", "GND")
    pg.passive("C", g(170), g(90), "10uF/10V", C0603, "SGM_VIN", "GND")
    pg.flag("ELVDD", g(190), g(40))
    pg.flag("ELVSS", g(190), g(70))
    pg.text("VO3 悬空；IM[1:0]=10 在面板侧", g(18), g(140), size=1.27)

    # ===== FH26 =====
    pg.box(g(210), g(24), g(400), g(150), "J1201 FH26W-33S — HD191001C33 QSPI")
    J = pg.part("pascal:FH26W-33S-0.3SHW", g(300), g(85), "J1201", "FH26W-33S-0.3SHW(60)", FP_FH,
                label_side="t")
    ft = fh26_table()
    # 交错排脚：GND/电源不可 side-tie（会压过相邻信号脚）
    pg.pins(J, ft, n=1, keep=tuple(ft.keys()))
    pg.passive("R", g(370), g(40), "0 DNP", R0402, "LCD_SDO", "LCD.D0", dnp=True)
    pg.passive("R", g(370), g(60), "10.0k", R0402, "LCD.RESET_N", "GND")
    pg.passive("C", g(370), g(80), "100nF/10V", C0402, "1.8V_DIG", "GND")
    pg.passive("C", g(370), g(100), "100nF/10V", C0402, "3.3V_DIG", "GND")

    # ===== Keys =====
    pg.box(g(14), g(160), g(160), g(230), "按键 SKRTLAE010×3")
    for ref, net, rail, x in (
        ("SW1201", "SUPV.PWR_KEY", "3.3V_ALWAYS", g(40)),
        ("SW1202", "HMI_IO.USER_KEY_N", "1.8V_DIG", g(80)),
        ("SW1203", "HMI_IO.RST_KEY_N", "1.8V_DIG", g(120)),
    ):
        S = pg.part("Switch:SW_Push", x, g(185), ref, "SKRTLAE010", FP_KEY, label_side="t")
        pg.pins(S, {"1": net, "2": "GND"}, n=1, keep=("1",))
        pg.passive("R", x, g(210), "10.0k", R0402, rail, net)
    pg.passive("C", g(80), g(220), "100nF/10V", C0402, "HMI_IO.USER_KEY_N", "GND")
    pg.passive("C", g(120), g(220), "100nF/10V", C0402, "HMI_IO.RST_KEY_N", "GND")
    pg.text("+TPD1E10B06×3 @座侧", g(18), g(224), size=1.27)

    # ===== SK6805 =====
    pg.box(g(170), g(160), g(318), g(230), "SK6805×2 + LVC1T45（3.3→5）")
    Lv = pg.part("Logic_LevelTranslator:SN74LVC1T45DBV", g(200), g(185), "U1202",
                 "SN74LVC1T45DBVR", FP_1T45)
    pg.pins(Lv, {"1": "3.3V_DIG", "6": "5V_DIG", "2": "GND",
                 "3": "HMI_IO.LED_DIN", "4": "LED_DIN_5V", "5": "3.3V_DIG"},
            n=1, keep=("1", "6", "3", "4", "5"))
    pg.passive("R", g(240), g(170), "100k", R0402, "HMI_IO.LED_DIN", "GND")
    pg.passive("R", g(240), g(190), "33", R0402, "LED_DIN_5V", "LED_DIN_SER")
    D1 = pg.part("pascal:SK6805-1515", g(270), g(185), "D1201", "SK6805-1515", FP_LED)
    pg.pins(D1, {"1": "LED_DIN_SER", "2": "5V_DIG", "4": "GND", "3": "LED_DOUT"}, n=1, keep=("1", "3"))
    D2 = pg.part("pascal:SK6805-1515", g(300), g(185), "D1202", "SK6805-1515", FP_LED)
    pg.pins(D2, {"1": "LED_DOUT", "2": "5V_DIG", "4": "GND", "3": None}, n=1, keep=("1",))

    # ===== Fan =====
    pg.box(g(14), g(240), g(200), g(330), "风扇 Molex 53261-0471")
    Sw = pg.part("pascal:TPS22918DBVR", g(40), g(265), "U1203", "TPS22918DBVR", FP_22918)
    pg.pins(Sw, {"1": "5V_DIG", "3": "SYS_PG", "2": "GND", "6": "FAN_5V", "4": None, "5": None},
            n=1, keep=("1", "3", "6"))
    pg.passive("C", g(70), g(255), "10uF/10V", C0603, "FAN_5V", "GND")
    pg.flag("FAN_5V", g(90), g(255))
    Qf = pg.part("Device:Q_NMOS", g(40), g(300), "Q1203", "Si2302CDS-T1-GE3", FP_SOT23, label_side="t")
    pg.pins(Qf, {"G": "SUPV.FAN_PWM", "D": "FAN_PWM_OD", "S": "GND"}, n=1, keep=("G", "D"))
    pg.passive("R", g(70), g(290), "100k", R0402, "SUPV.FAN_PWM", "GND")
    pg.passive("R", g(70), g(310), "10.0k", R0402, "1.8V_DIG", "SUPV.FAN_TACH")
    pg.passive("R", g(90), g(310), "1.00k", R0402, "FAN_TACH_J", "SUPV.FAN_TACH")
    Fan = pg.part("Connector:Conn_01x04_Pin", g(140), g(280), "J1202", "53261-0471", FP_FAN, label_side="t")
    pg.pins(Fan, {"1": "GND", "2": "FAN_5V", "3": "FAN_TACH_J", "4": "FAN_PWM_OD"}, n=1,
            keep=("1", "2", "3", "4"))
    pg.text("ON=SYS_PG；PWM 开漏；TACH↑1.8 V", g(18), g(324), size=1.27)

    # ===== Sensors I2C0 =====
    pg.box(g(210), g(160), g(400), g(280), "I2C0：TMP1075×3 + SHT40 + 上拉")
    pg.passive("R", g(230), g(175), "2.20k", R0402, "1.8V_DIG", "I2C0.SCL")
    pg.passive("R", g(250), g(175), "2.20k", R0402, "1.8V_DIG", "I2C0.SDA")
    # TMP#1 0x4C A2=1 A1=0 A0=0
    addrs = [
        ("U1204", "0x4C", "1.8V_DIG", "GND", "GND", g(250), g(210)),
        ("U1205", "0x4D", "1.8V_DIG", "GND", "1.8V_DIG", g(300), g(210)),
        ("U1206", "0x4E", "1.8V_DIG", "1.8V_DIG", "GND", g(350), g(210)),
    ]
    for ref, _a, a2, a1, a0, x, y in addrs:
        T = pg.part("Sensor_Temperature:TMP1075DSG", x, y, ref, "TMP1075DSGR", FP_TMP, label_side="t")
        pg.pins(T, {"8": "1.8V_DIG", "4": "GND", "9": "GND",
                    "1": "I2C0.SDA", "2": "I2C0.SCL", "3": "HMI_IO.TEMP_ALERT_N",
                    "5": a2, "6": a1, "7": a0},
                n=1, keep=("1", "2", "3", "5", "6", "7"))
        pg.passive("C", x + g(16), y - g(10), "10nF/10V", C0402, "1.8V_DIG", "GND")
    pg.passive("R", g(230), g(250), "10.0k", R0402, "1.8V_DIG", "HMI_IO.TEMP_ALERT_N")
    Sh = pg.part("Sensor_Humidity:SHT4x", g(250), g(260), "U1207", "SHT40-AD1F-R2", FP_SHT, label_side="t")
    pg.pins(Sh, {"1": "I2C0.SDA", "2": "I2C0.SCL", "3": "1.8V_DIG", "4": "GND"}, n=1, keep=("1", "2"))
    pg.passive("C", g(280), g(260), "100nF/10V", C0402, "1.8V_DIG", "GND")

    # ===== IMU =====
    pg.box(g(210), g(290), g(318), g(380), "ISM330DHCX SPI（PL）")
    Im = pg.part("Sensor_Motion:ISM330DHCX", g(255), g(335), "U1208", "ISM330DHCXTR", FP_ISM, label_side="t")
    pg.pins(Im, {
        "8": "1.8V_DIG", "5": "1.8V_DIG", "6": "GND", "7": "GND",
        "12": "IMU.CSN", "13": "IMU.SCK", "14": "IMU.SDI", "1": "IMU.SDO",
        "4": "IMU.INT1", "9": "IMU.INT2",
        "2": None, "3": None, "10": None, "11": None,
    }, n=1, keep=("12", "13", "14", "1", "4", "9"))
    pg.passive("C", g(290), g(310), "100nF/10V", C0402, "1.8V_DIG", "GND")

    # ===== RTC =====
    pg.box(g(14), g(340), g(200), g(440), "RTC RV-3028 + TPS70930 + PCA9306 + ML414H")
    Ld = pg.part("pascal:TPS70930QDBVRQ1", g(40), g(365), "U1209", "TPS70930QDBVRQ1", FP_709)
    pg.pins(Ld, {"1": "3.3V_DIG", "3": "3.3V_DIG", "2": "GND", "5": "RTC_3V0", "4": None},
            n=1, keep=("1", "3", "5"))
    pg.passive("C", g(70), g(355), "1uF/10V", C0402, "3.3V_DIG", "GND")
    pg.passive("C", g(70), g(375), "1uF/10V", C0402, "RTC_3V0", "GND")
    pg.flag("RTC_3V0", g(90), g(355))
    Br = pg.part("Interface:PCA9306DC", g(120), g(365), "U1210", "PCA9306DCUR", FP_9306, label_side="t")
    pg.pins(Br, {"1": "GND", "2": "1.8V_DIG", "7": "RTC_3V0", "8": "RTC_3V0",
                 "3": "I2C0.SCL", "4": "I2C0.SDA", "6": "RTC_SCL", "5": "RTC_SDA"},
            n=1, keep=("2", "7", "8", "3", "4", "6", "5"))
    Rt = pg.part("Timer_RTC:RV-3028-C7", g(50), g(410), "U1211", "RV-3028-C7", FP_RTC, label_side="t")
    pg.pins(Rt, {"7": "RTC_3V0", "5": "GND", "6": "RTC_VBAT",
                 "3": "RTC_SCL", "4": "RTC_SDA", "2": "HMI_IO.RTC_INT_N",
                 "1": None, "8": None},
            n=1, keep=("7", "6", "3", "4", "2"))
    pg.passive("R", g(90), g(400), "10.0k", R0402, "1.8V_DIG", "HMI_IO.RTC_INT_N")
    pg.passive("C", g(90), g(420), "4.7uF/10V", C0603, "RTC_VBAT", "GND")
    Bat = pg.part("Device:Battery", g(140), g(410), "BT1201", "ML414H IV01E", FP_BAT, label_side="t")
    pg.pins(Bat, {"1": "RTC_VBAT", "2": "GND"}, n=1, keep=("1",))
    pg.text("涓流充电由 RV-3028 内部；关机靠电芯", g(18), g(434), size=1.27)
    return pg
