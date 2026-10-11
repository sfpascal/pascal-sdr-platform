"""Page 01c: supervisor MCU STM32G071EBY6TR (WLCSP-25), status LED, TC2030 SWD, VIN sense.

Sources: supervisor-mcu-2026-10-08 §2 / §3 / §3.1 / §4, io-interface-audit-2026-10-08 §3 #2 / §4.
"""
from pagekit import C0402, R0402, Page, g

RC_START = 185


def draw(sheet, inst):
    pg = Page(sheet, inst, RC_START)
    pg.text("MCU 由 1V8_AON 常电供电（TPS70918，01b 页）；20 个 GPIO 全部占用。网络与球位见 supervisor-mcu §3。", g(16), g(20), size=1.5)
    pg.text("空片 / 固件失效时全部高阻：EN_SYS_N 不拉、PS_MODE 取电阻默认（05 页）、PS_POR_B 由 TPS3808 决定。", g(16), g(22), size=1.5)

    pg.box(g(14), g(30), g(150), g(126), "监管 MCU")
    U = pg.part("MCU_ST_STM32G0:STM32G071EBYx", g(80), g(76), "U0110", "STM32G071EBY6TR",
                "Package_CSP:ST_WLCSP-25_2.3x2.48mm_Layout5x5_P0.4mm")
    pg.pins(U, {
        "E5": "MCU_NRST", "A5": "EN_SYS_N", "B5": "SUPV.PWR_KEY", "E2": "PWRCTL.PS_MODE0", "E1": "PWRCTL.PS_MODE1",
        "A3": "PD_I2C.C2_SDA", "B3": "I2C0.SCL", "A4": "I2C0.SDA", "B4": "PD_I2C.C2_SCL",
        "C5": "1V8_AON", "D5": "GND",
        "C4": "MCU_LED_R", "D4": "PWRCTL.POR_MR_N", "E4": "MCU_LED_G", "C3": "VIN_SENSE", "D3": "PWRCTL.PS_MODE2",
        "E3": "PS_PG", "C2": "SUPV.FAN_PWM", "D2": "PWRCTL.PS_MODE3", "D1": "PWRCTL.MCU_INT",
        "C1": "PD_I2C.C1_SCL", "B1": "PD_I2C.C1_SDA", "B2": "MCU_SWDIO", "A2": "MCU_SWCLK", "A1": "SUPV.FAN_TACH",
    }, n=2)
    pg.passive("C", g(108), g(46), "100nF/10V", C0402, "1V8_AON", "GND")
    pg.passive("C", g(118), g(46), "1uF/10V", C0402, "1V8_AON", "GND")
    pg.passive("C", g(108), g(112), "100nF/10V", C0402, "MCU_NRST", "GND")
    pg.tp(g(136), g(112), "TP0171", "MCU_NRST")
    pg.text("VDD / VDDA 就近去耦；NRST 100 nF", g(104), g(36), size=1.27)

    # ---- pull-ups / pull-downs / dividers
    pg.box(g(156), g(30), g(316), g(126), "上拉 / 下拉 / 分压")
    xs = [g(166 + 17 * i) for i in range(10)]
    y1, y2 = g(50), g(84)
    for i, net in enumerate(("PD_I2C.C1_SCL", "PD_I2C.C1_SDA", "PD_I2C.C2_SCL", "PD_I2C.C2_SDA")):
        pg.passive("R", xs[i], y1, "2.2k", R0402, "1V8_AON", net)
    pg.passive("R", xs[4], y1, "10k", R0402, "1V8_AON", "SUPV.FAN_TACH")
    pg.passive("R", xs[5], y1, "10k", R0402, "1.8V_DIG", "PWRCTL.MCU_INT")
    pg.passive("R", xs[6], y1, "10k", R0402, "1.8V_DIG", "PS_PG")
    pg.passive("R", xs[7], y1, "100k", R0402, "SUPV.FAN_PWM", "GND")
    pg.text("PD I²C 2.2k → 1V8_AON（两颗都是 0x21：C1 走 I2C2，C2 走软件 I²C）", g(160), g(38), size=1.27)
    pg.text("MCU_INT：PA8 开漏低有效，10k → 1.8V_DIG（PS 断电时线上无源）；PS_PG：1.8V_DIG 经 10k 串入 PA5；"
            "FAN_PWM 100k 下拉（高阻 = 全速）", g(160), g(64), size=1.27)

    pg.passive("R", xs[1], y2, "2.00M 1%", R0402, "VIN", None)
    pg.passive("R", xs[1], y2 + g(6), "200k 1%", R0402, None, "GND")
    pg.wire((xs[1], y2 + g(3)), (xs[1] - g(2), y2 + g(3)))
    pg.label("VIN_SENSE", xs[1] - g(2), y2 + g(3), (-1, 0))
    pg.passive("C", xs[2], y2 + g(3), "100nF/10V", C0402, "VIN_SENSE", "GND")
    pg.text("VIN_SENSE：16.4 V → 1.49 V，常耗 7 µA", g(160), g(110), size=1.27)

    # ---- status LED (common-anode red / green, cathodes sink into PA0 / PA2)
    pg.box(g(156), g(132), g(316), g(176), "状态灯 D0115（绿 K1/A1，红 K2/A2）")
    D = pg.part("Device:LED_Dual_KAKA", g(236), g(152), "D0115", "APHB1608CGKSURKC",
                "pascal:LED_Kingbright_APHB1608_1.6x0.8mm")
    pg.pins(D, {"1": "LED_G_K", "3": "LED_R_K", "2": "3.3V_ALWAYS", "4": "3.3V_ALWAYS"})
    pg.passive("R", g(200), g(150), "680R", R0402, "MCU_LED_G", "LED_G_K", horiz=True, ldir=None)
    pg.passive("R", g(200), g(160), "1.5k", R0402, "MCU_LED_R", "LED_R_K", horiz=True, ldir=None)
    pg.text("低电平点亮；绿约 1.9 mA，红约 0.9 mA（首板目视再调）", g(160), g(170), size=1.27)

    # ---- SWD (Tag-Connect TC2030, ARM pinout)
    pg.box(g(14), g(132), g(150), g(176), "SWD：TC2030-NL（1 VCC / 2 SWDIO / 3 NRST / 4 SWCLK / 5 GND / 6 NC）")
    T = pg.part("Connector:TC2030", g(70), g(154), "J0104", "TC2030-NL",
                "pascal:Tag-Connect_TC2030-IDC-NL_2x03_P1.27mm_Vertical_Fence")
    pg.pins(T, {"1": "1V8_AON", "3": "MCU_NRST", "5": "GND", "2": "MCU_SWDIO", "4": "MCU_SWCLK", "6": None}, n=2)
    pg.text("PA14 = SWCLK，应用固件启动后复用 USART2_TX（1.8 V 状态日志），调试用 connect-under-reset", g(18), g(170), size=1.27)
    return pg
