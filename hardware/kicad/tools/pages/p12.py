"""Page 12: AMOLED+SGM3833+33FXZT、按键、SK6805、风扇、TMP/SHT/IMU/RTC。"""
import symgeom
from pagekit import C0402, C0603, R0402, Page, g

RC_START = (1300, 1300)
FP_SGM = "pascal:SGMicro_TQFN-16-1EP_3x3mm_P0.5mm_EP1.7x1.7mm"
FP_FXZT = "pascal:JST_33FXZT-SM1-GAN-TF"
FP_1T45 = "pascal:TI_DBV0006A_SOT-23-6"
FP_709 = "pascal:TI_DBV0005A_SOT-23-5"
FP_22918 = "pascal:TI_DBV0006A_SOT-23-6"
FP_ISM = "Package_LGA:LGA-14_3x2.5mm_P0.5mm_LayoutBorder3x4y"
FP_SHT = "Sensor_Humidity:Sensirion_DFN-4_1.5x1.5mm_P0.8mm_SHT4x_NoCentralPad"
FP_TMP = "Package_SON:Texas_DSG0008A_WSON-8-1EP_2x2mm_P0.5mm_EP0.9x1.6mm_ThermalVias"
FP_RTC = "Package_SON:MicroCrystal_C7_SON-8_1.5x3.2mm_P0.9mm"
FP_9306 = "pascal:TI_DCU0008A_VSSOP-8_2.3x2mm_P0.5mm"
FP_FAN = "pascal:ACES_50207-004_1x04_P0.80mm_Vertical"
FP_LED = "pascal:LED_SK6805-1515_1.5x1.5mm"
FP_KEY = "Button_Switch_SMD:SW_Push_1P1T-MP_NO_Horizontal_Alps_SKRTLAE010"
FP_L47 = "pascal:L_Murata_DFE322520F"
FP_L10 = "Inductor_SMD:L_Murata_DFE201610P"
FP_SOT23 = "Package_TO_SOT_SMD:SOT-23"
FP_ESD = "Package_SON:Texas_DPY0002A_0.6x1mm_P0.65mm"  # TPD1E10B06DPYR X1SON-2
FP_ML414 = "pascal:Battery_ML414H_IV01E"


def lcd_table():
    """HD191001C33 33P + connectors §1 / amoled §3.1 QSPI。立式座无屏蔽焊盘。"""
    t = {
        "1": None, "2": None, "3": None, "4": None, "5": None,
        "6": "GND",
        "7": "3.3V_DIG",          # VCI
        "8": "1.8V_DIG",          # IOVCC
        "9": "LCD_SWIRE_P",
        "10": "LCD_OL_EN_P",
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
        "26": "LCD_IM1", "27": "LCD_IM0", "28": "GND",
        "29": None,               # VPP
        "30": "ELVDD", "31": "ELVDD",
        "32": "ELVSS", "33": "ELVSS",
    }
    return t


def draw(sheet, inst):
    pg = Page(sheet, inst, RC_START)
    pg.text("HMI：33FXZT+SGM3833、按键、SK6805、风扇 PicoBlade、TMP1075×3/SHT40/ISM330、RV-3028。",
            g(16), g(16), size=1.5)

    # ===== SGM3833 + Q1/Q2 + L =====
    pg.box(g(14), g(24), g(200), g(150), "SGM3833B + SI2301/Si2302 + 电感")
    # Q1 P-MOS load switch（SOT-23：1 G / 2 S / 3 D）
    Q1 = pg.part("Transistor_FET:BSS84", g(36), g(50), "Q1201", "SI2301CDS-T1-GE3", FP_SOT23, label_side="r")
    pg.pins(Q1, {"2": "3.3V_DIG", "3": "SGM_VIN", "1": "SGM_QG"}, n=1, keep=("2", "3", "1"))
    pg.passive("R", g(56), g(40), "100k", R0402, "3.3V_DIG", "SGM_QG")
    # Q2 N-MOS：面板 OL_EN → 10k → 栅
    Q2 = pg.part("Transistor_FET:2N7002", g(36), g(80), "Q1202", "Si2302CDS-T1-GE3", FP_SOT23, label_side="r")
    pg.pins(Q2, {"1": "SGM_Q2G", "3": "SGM_QG", "2": "GND"}, n=1, keep=("1", "3"))
    pg.flag("SGM_VIN", g(70), g(56))

    U = pg.part("pascal:SGM3833BYTQ16G", g(110), g(70), "U1201", "SGM3833BYTQ16G", FP_SGM)
    st = {}
    for num, nm, *_ in symgeom.pins("pascal:SGM3833BYTQ16G"):
        m = {
            "PVIN": "SGM_VIN", "AVIN": "SGM_VIN",
            "AGND": "GND", "PGND1": "GND", "PGND2": "GND", "CT": "GND",
            "CTRL": "LCD_SWIRE_P", "EN_VO3": "SGM_EN3", "FD": "SGM_FD",
            "SW1": "SGM_SW1", "VO1": "ELVDD", "FBS": "ELVDD",
            "SW2": "SGM_SW2", "VO2": "ELVSS",
            "SW3": "SGM_SW3", "VO3": "SGM_VO3",
        }
        st[num] = m.get(nm)
    pg.pins(U, st, n=1, keep=tuple(k for k, v in st.items() if v and v not in ("GND", "SGM_VIN")))
    pg.passive("L", g(150), g(40), "4.7uH", FP_L47, "SGM_VIN", "SGM_SW1", ref="L1201", horiz=True)
    pg.passive("L", g(150), g(60), "4.7uH", FP_L47, "SGM_SW2", "GND", ref="L1202", horiz=True)
    pg.passive("L", g(150), g(80), "10uH", FP_L10, "SGM_VIN", "SGM_SW3", ref="L1203", horiz=True)
    pg.passive("C", g(170), g(50), "10uF/10V", C0603, "ELVDD", "GND")
    pg.passive("C", g(170), g(70), "10uF/10V", C0603, "ELVSS", "GND")
    pg.passive("C", g(186), g(90), "10uF/10V", C0603, "SGM_VIN", "GND")
    # DS Typical Application：VIN 3×10 µF、ELVSS 2×10 µF、VO3 10 µF；参考板 C5 在开关前
    for x, net in ((g(22), "3.3V_DIG"), (g(38), "SGM_VIN"), (g(54), "SGM_VIN"),
                   (g(150), "ELVSS"), (g(166), "SGM_VO3")):
        pg.passive("C", x, g(104), "10uF/10V", C0603, net, "GND")
    row = (
        ("10k", "3.3V_DIG", "SGM_FD", False),        # FD 放电使能
        ("10k", "SGM_FD", "GND", True),
        ("10k", "SGM_EN3", "GND", False),            # VO3 关
        ("10k", "3.3V_DIG", "SGM_EN3", True),
        ("10k", "1.8V_DIG", "LCD_SWIRE_P", True),    # SWIRE 由面板 IOVCC 域驱动
        ("100k", "SGM_Q2G", "GND", False),
        ("10k", "LCD_OL_EN_P", "SGM_Q2G", False),
        ("0", "LCD_SWIRE_P", "LCD.SWIRE", True),     # 主机接管位
        ("0", "LCD_OL_EN_P", "LCD.OL_EN", True),
    )
    for i, (val, top, bot, dnp) in enumerate(row):
        pg.passive("R", g(22 + 18 * i), g(126), val + (" DNP" if dnp else ""), R0402, top, bot, dnp=dnp)
    pg.text("L1202 为 VO2 反相 buck-boost 电感（SW2→GND）；CT=GND；IM[1:0]=10 在座子侧", g(18), g(144),
            size=1.27)

    # ===== 33FXZT =====
    pg.box(g(210), g(24), g(400), g(150), "J1201 33FXZT — HD191001C33 QSPI")
    J = pg.part("pascal:33FXZT-SM1-GAN-TF", g(300), g(85), "J1201", "33FXZT-SM1-GAN-TF", FP_FXZT,
                label_side="t")
    ft = lcd_table()
    # 交错排脚：GND/电源不可 side-tie（会压过相邻信号脚）
    pg.pins(J, ft, n=1, keep=tuple(ft.keys()))
    pg.passive("R", g(370), g(40), "0 DNP", R0402, "LCD_SDO", "LCD.D0", dnp=True)
    pg.passive("R", g(370), g(60), "10.0k", R0402, "LCD.RESET_N", "GND")
    pg.passive("C", g(370), g(80), "100nF/10V", C0402, "1.8V_DIG", "GND")
    pg.passive("C", g(370), g(100), "100nF/10V", C0402, "3.3V_DIG", "GND")
    # IM[1:0] = 10 → QSPI；四个电阻位全留，可回退 4 线 SPI（IM=01）
    for i, (val, top, bot, dnp) in enumerate((
        ("10k", "1.8V_DIG", "LCD_IM1", False), ("10k", "LCD_IM1", "GND", True),
        ("10k", "LCD_IM0", "GND", False), ("10k", "1.8V_DIG", "LCD_IM0", True),
    )):
        pg.passive("R", g(338 + 16 * i), g(134), val + (" DNP" if dnp else ""), R0402, top, bot, dnp=dnp)

    # ===== Keys =====
    pg.box(g(14), g(160), g(160), g(230), "按键 SKRTLAE010×3")
    for ref, net, rail, x in (
        ("SW1201", "SUPV.PWR_KEY", "3.3V_ALWAYS", g(40)),
        ("SW1202", "HMI_IO.USER_KEY_N", "1.8V_DIG", g(80)),
        ("SW1203", "HMI_IO.RST_KEY_N", "1.8V_DIG", g(120)),
    ):
        S = pg.part("Switch:SW_Push", x, g(185), ref, "SKRTLAE010", FP_KEY, label_side="t")
        pg.pins(S, {"1": net, "2": "GND"}, n=1, keep=("1",))
        if ref != "SW1202":
            pg.passive("R", x, g(210), "10.0k", R0402, rail, net)
        pg.diode("Device:D_TVS", x + g(16), g(204), f"D12{int(ref[-2:]) + 10:02d}", "TPD1E10B06DPYR", FP_ESD,
                 net, "GND")
    pg.passive("C", g(120), g(220), "100nF/10V", C0402, "HMI_IO.RST_KEY_N", "GND")
    pg.text("TPD1E10B06 贴座；USER_KEY 上拉/滤波在 06 页", g(18), g(228), size=1.27)

    # ===== SK6805 =====
    pg.box(g(210), g(390), g(358), g(460), "SK6805×2 + LVC1T45（3.3→5）")
    Lv = pg.part("Logic_LevelTranslator:SN74LVC1T45DBV", g(240), g(415), "U1202",
                 "SN74LVC1T45DBVR", FP_1T45, dy=7.62)
    pg.pins(Lv, {"2": "GND", "3": "HMI_IO.LED_DIN", "4": "LED_DIN_5V", "5": "3.3V_DIG"},
            n=1, keep=("3", "4", "5"))
    # VCCA / VCCB sit one pin apart: stagger the stubs so the two rail names do not overlap
    pg.conn(Lv, "1", "3.3V_DIG", 1)
    pg.conn(Lv, "6", "5V_DIG", 4)
    pg.passive("R", g(280), g(400), "100k", R0402, "HMI_IO.LED_DIN", "GND")
    pg.passive("R", g(280), g(420), "33", R0402, "LED_DIN_5V", "LED_DIN_SER")
    pg.passive("R", g(280), g(442), "100k", R0402, "LED_DIN_5V", "GND")  # 3.3V_DIG 未上电时 B 口高阻
    D1 = pg.part("pascal:SK6805-1515", g(310), g(415), "D1201", "SK6805-1515", FP_LED)
    pg.pins(D1, {"1": "LED_DIN_SER", "2": "5V_DIG", "4": "GND", "3": "LED_DOUT"}, n=1, keep=("1", "3"))
    D2 = pg.part("pascal:SK6805-1515", g(340), g(415), "D1202", "SK6805-1515", FP_LED)
    pg.pins(D2, {"1": "LED_DOUT", "2": "5V_DIG", "4": "GND", "3": None}, n=1, keep=("1",))

    # ===== Fan =====
    pg.box(g(14), g(240), g(200), g(330), "风扇 ACES 50207-00471-001")
    Sw = pg.part("pascal:TPS22918DBVR", g(40), g(265), "U1203", "TPS22918DBVR", FP_22918)
    pg.pins(Sw, {"1": "FAN_5V_IN", "3": "SYS_PG", "2": "GND", "6": "FAN_5V", "4": None, "5": None},
            n=1, keep=("1", "3", "6"))
    pg.passive("C", g(70), g(255), "10uF/10V", C0603, "FAN_5V", "GND")
    pg.passive("C", g(84), g(255), "100nF/10V", C0402, "FAN_5V", "GND")
    # 风扇电机电流纹波不回灌 5V_DIG（5V_BIAS 经 FB0201 取自同一轨）
    pg.passive("L", g(20), g(250), "BLM18KG121TN1D", "pascal:L_Murata_BLM18KG_0603", "5V_DIG", "FAN_5V_IN", ref="FB1201", horiz=True)
    pg.passive("C", g(20), g(282), "10uF/10V", C0603, "FAN_5V_IN", "GND")
    pg.flag("FAN_5V_IN", g(20), g(296))
    Qf = pg.part("Transistor_FET:2N7002", g(40), g(300), "Q1203", "Si2302CDS-T1-GE3", FP_SOT23, label_side="r")
    pg.pins(Qf, {"1": "SUPV.FAN_PWM", "3": "FAN_PWM_OD", "2": "GND"}, n=1, keep=("1", "3"))
    pg.passive("R", g(90), g(310), "1.00k", R0402, "FAN_TACH_J", "SUPV.FAN_TACH")
    Fan = pg.part("Connector:Conn_01x04_Pin", g(140), g(280), "J1202", "50207-00471-001", FP_FAN,
                  label_side="t")
    # KDB0305HA3-00：1 红 +5V，2 黑 GND，3 蓝 FG，4 黄 PWM。立式顶插，配线端 50375。
    pg.pins(Fan, {"1": "FAN_5V", "2": "GND", "3": "FAN_TACH_J", "4": "FAN_PWM_OD"}, n=1,
            keep=("1", "2", "3", "4"))
    pg.diode("Device:D_TVS", g(160), g(310), "D1214", "TPD1E10B06DPYR", FP_ESD, "FAN_TACH_J", "GND")
    pg.diode("Device:D_TVS", g(180), g(310), "D1215", "TPD1E10B06DPYR", FP_ESD, "FAN_PWM_OD", "GND")
    pg.text("ON=SYS_PG；5V_DIG 经 BLM18KG121 隔离；PWM 开漏；TACH 上拉 10k→1V8_AON 在 01c", g(18), g(324), size=1.27)

    # ===== Sensors I2C0 =====
    pg.box(g(210), g(160), g(400), g(280), "I2C0：TMP1075×3 + SHT40（上拉在 06 页）")
    # TMP#1 0x4C A2=1 A1=0 A0=0
    addrs = [
        ("U1204", "0x4C", "1.8V_DIG", "GND", "GND", g(250), g(210)),
        ("U1205", "0x4D", "1.8V_DIG", "GND", "1.8V_DIG", g(300), g(210)),
        ("U1206", "0x4E", "1.8V_DIG", "1.8V_DIG", "GND", g(350), g(210)),
    ]
    for ref, _a, a2, a1, a0, x, y in addrs:
        T = pg.part("Sensor_Temperature:TMP1075DSG", x, y, ref, "TMP1075DSGR", FP_TMP, label_side="t", dy=5.08)
        pg.conn(T, "9", "GND", 4)
        pg.pins(T, {"8": "1.8V_DIG", "4": "GND",
                    "1": "I2C0.SDA", "2": "I2C0.SCL", "3": "HMI_IO.TEMP_ALERT_N",
                    "5": a2, "6": a1, "7": a0},
                n=1, keep=("1", "2", "3", "5", "6", "7"))
        pg.passive("C", x + g(24), y - g(16), "10nF/10V", C0402, "1.8V_DIG", "GND")
    Sh = pg.part("Sensor_Humidity:SHT4x", g(250), g(260), "U1207", "SHT40-AD1F-R2", FP_SHT, label_side="t",
                  dy=7.62)
    pg.pins(Sh, {"1": "I2C0.SDA", "2": "I2C0.SCL", "3": "1.8V_DIG", "4": "GND"}, n=1, keep=("1", "2"))
    pg.passive("C", g(280), g(260), "100nF/10V", C0402, "1.8V_DIG", "GND")

    # ===== IMU =====
    pg.box(g(210), g(290), g(318), g(380), "ISM330DHCX SPI（PL）")
    Im = pg.part("Sensor_Motion:ISM330DHCX", g(255), g(335), "U1208", "ISM330DHCXTR", FP_ISM, label_side="t",
                  dy=12.7)
    pg.conn(Im, "5", "1.8V_DIG", 4)
    pg.pins(Im, {
        "8": "1.8V_DIG", "6": "GND", "7": "GND",
        "12": "IMU.CSN", "13": "IMU.SCK", "14": "IMU.SDI", "1": "IMU.SDO",
        "4": "IMU.INT1", "9": "IMU.INT2",
        "2": "GND", "3": "GND",  # SDx / SCx 不用：DS 要求接 VDDIO 或 GND
        "10": None, "11": None,  # OCS_Aux / SDO_Aux 悬空（内部上拉）
    }, n=1, keep=("12", "13", "14", "1", "4", "9", "2", "3"))
    pg.passive("C", g(290), g(310), "100nF/10V", C0402, "1.8V_DIG", "GND")

    # ===== RTC =====
    pg.box(g(14), g(340), g(200), g(440), "RTC RV-3028 + TPS70930 + PCA9306 + ML414H")
    Ld = pg.part("pascal:TPS70930QDBVRQ1", g(40), g(365), "U1209", "TPS70930QDBVRQ1", FP_709)
    pg.pins(Ld, {"1": "3.3V_DIG", "3": "3.3V_DIG", "2": "GND", "5": "RTC_3V0", "4": None},
            n=1, keep=("1", "3", "5"))
    pg.passive("C", g(70), g(355), "1uF/10V", C0402, "3.3V_DIG", "GND")
    pg.passive("C", g(70), g(375), "4.7uF/10V", C0603, "RTC_3V0", "GND")  # TPS709 COUT 有效 ≥1.5 µF
    Br = pg.part("Interface:PCA9306DC", g(120), g(365), "U1210", "PCA9306DCUR", FP_9306, label_side="t",
                  dy=10.16)
    # EN / VREF2 labels stand next to the VREF1 rail name: start them above that text
    pg.conn(Br, "7", "PCA_EN", 6)
    pg.conn(Br, "8", "PCA_EN", 6)
    pg.pins(Br, {"1": "GND", "2": "1.8V_DIG",
                 "3": "I2C0.SCL", "4": "I2C0.SDA", "6": "RTC_SCL", "5": "RTC_SDA"},
            n=1, keep=("2", "3", "4", "6", "5"))
    # PCA9306 DS：VREF2 与 EN 并接，经 200 kΩ 到 VDPU；B 侧上拉到 VDPU
    pg.passive("R", g(160), g(355), "200k", R0402, "RTC_3V0", "PCA_EN")
    pg.passive("C", g(176), g(355), "100pF/50V", C0402, "PCA_EN", "GND")
    pg.flag("PCA_EN", g(160), g(343))
    pg.passive("R", g(160), g(380), "4.7k", R0402, "RTC_3V0", "RTC_SCL")
    pg.passive("R", g(176), g(380), "4.7k", R0402, "RTC_3V0", "RTC_SDA")
    Rt = pg.part("Timer_RTC:RV-3028-C7", g(50), g(410), "U1211", "RV-3028-C7", FP_RTC, label_side="t",
                  dy=10.16)
    pg.pins(Rt, {"7": "RTC_3V0", "5": "GND", "6": "RTC_VBAT",
                 "3": "RTC_SCL", "4": "RTC_SDA", "2": "HMI_IO.RTC_INT_N",
                 "1": None, "8": "RTC_EVI"},
            n=1, keep=("7", "6", "3", "4", "2", "8"))
    pg.passive("R", g(20), g(422), "10k", R0402, "RTC_EVI", "GND")  # EVI 不用：10 kΩ→VSS
    pg.passive("C", g(90), g(420), "4.7uF/10V", C0603, "RTC_VBAT", "GND")
    pg.passive("C", g(106), g(420), "100nF/10V", C0402, "RTC_VBAT", "GND", ref="C1280")
    pg.passive("C", g(106), g(398), "100nF/10V", C0402, "RTC_3V0", "GND", ref="C1281")
    pg.flag("RTC_VBAT", g(104), g(400))
    Bat = pg.part("Device:Battery_Cell", g(140), g(410), "BT1201", "ML414H IV01E", FP_ML414, label_side="t")
    pg.pins(Bat, {"1": "RTC_CELL", "2": "GND"}, n=1, keep=("1",))
    pg.passive("R", g(124), g(410), "330 1%", R0402, "RTC_CELL", "RTC_VBAT",
               ref="R1280", horiz=True)
    pg.passive("C", g(156), g(420), "100nF/10V", C0402, "RTC_CELL", "GND", ref="C1282")
    pg.text("ML414H 串 330 Ω；VDD/VBACKUP 两侧各 100 nF；TCE=1，TCR=3k；RTC_INT_N 上拉在 06 页",
            g(18), g(438), size=1.27)

    # SK6805 ×2 VDD + U1202 VCCB: local 5V_DIG decoupling
    for x in (300, 318, 336):
        pg.passive("C", g(x), g(448), "100nF/10V", C0402, "5V_DIG", "GND")
    return pg
