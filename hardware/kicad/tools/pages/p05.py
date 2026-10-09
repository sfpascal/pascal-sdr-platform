"""Page 05: MPSoC core power balls (unit 15) + bank 503 config (unit 9).

Rails (power-sequence §2): VCCBRAM↔VCCINT_IO；VCCAUX/VCCAUX_IO/VCC_PSAUX/VCC_PSDDR_PLL↔1.8V_DIG；
VCC_PSINTFP_DDR↔VCC_PSINTFP。POR = TPS3808G01；MODE 默认 QSPI32；TC2050 = JTAG+UART0。
"""
import symgeom
from pagekit import C0402, C0603, R0402, Page, g

RC_START = (500, 500)
FP_XAZU = "pascal:Xilinx_SFVC784_23x23mm_Layout28x28_P0.8mm_Pad0.4mm_NSMD"
FP_3808 = "pascal:TI_DBV0006A_SOT-23-6"
FP_TC = "pascal:Tag-Connect_TC2050-IDC-NL_2x05_P1.27mm_Vertical_with_bottom_clip_NoTracks"
U_SOC = "pascal:XAZU4EV-1SFVC784Q"

# unit 15 pin-name → schematic rail
U15_RAIL = {
    "GND": "GND",
    "VCCINT": "VCCINT",
    "VCCINT_VCU": "VCCINT_VCU",
    "VCC_PSINTFP": "VCC_PSINTFP",
    "VCC_PSINTLP": "VCC_PSINTLP",
    "VCCINT_IO": "VCCINT_IO",
    "VCCBRAM": "VCCINT_IO",
    "VCCAUX": "1.8V_DIG",
    "VCCAUX_IO": "1.8V_DIG",
    "VCC_PSAUX": "1.8V_DIG",
    "VCC_PSDDR_PLL": "1.8V_DIG",
    "VCC_PSINTFP_DDR": "VCC_PSINTFP",
    "VCC_PSPLL": "VCC_PSPLL",
}


def _unit_table(unit, name_map):
    """Build {pin_number: net} for one symbol unit from pin names."""
    tbl = {}
    for num, nm, _et, u, *_ in symgeom.pins(U_SOC):
        if u == unit and nm in name_map:
            tbl[num] = name_map[nm]
    return tbl


def draw(sheet, inst):
    pg = Page(sheet, inst, RC_START)
    pg.text("XAZU4EV 单元15 核电/GND + 单元9 bank503。VCCBRAM=VCCINT_IO；AUX/PSAUX/PSDDR_PLL=1.8V_DIG。",
            g(16), g(16), size=1.5)
    pg.text("去耦按 UG583：原理图每轨示意若干 0402；全量在 PCB 扇出。POR=TPS3808；MODE 默认 QSPI32（0010）。",
            g(16), g(19), size=1.5)

    # ---- unit 15 core power ----
    pg.box(g(14), g(24), g(200), g(160), "U0501 单元15 — 核心电源 / GND")
    U15 = pg.part(U_SOC, g(90), g(92), "U0501", "XAZU4EV-1SFVC784Q", FP_XAZU, unit=15, label_side="t")
    t15 = _unit_table(15, U15_RAIL)
    # 784 核电脚密：全部 keep，避免 tie 竖线压过邻脚
    pg.pins(U15, t15, n=1, keep=tuple(t15.keys()))
    pg.text(f"电源球 {len(t15)} 脚已接（逐脚 stub，免 tie 过线）", g(18), g(154), size=1.27)

    # representative decoupling (schematic intent)
    pg.box(g(206), g(24), g(318), g(100), "核电去耦示意（UG583；PCB 扇出补全）")
    caps = [(rail, "100nF/10V", C0402) for rail, n in (
        ("VCCINT", 4), ("VCC_PSINTFP", 2), ("VCC_PSINTLP", 2),
        ("VCCINT_IO", 2), ("VCCINT_VCU", 2), ("VCC_PSPLL", 2), ("1.8V_DIG", 2),
    ) for _ in range(n)]
    caps += [(rail, "4.7uF/10V", C0603) for rail in ("VCCINT", "VCC_PSINTFP", "1.8V_DIG")]
    # 12 g pitch: one rail name + "100nF/10V" per column without overlap
    for i, (rail, val, fp) in enumerate(caps):
        pg.passive("C", g(214 + 12 * (i % 8)), g(40 + 20 * (i // 8)), val, fp, rail, "GND")

    # ---- unit 9 bank 503 ----
    pg.box(g(14), g(166), g(200), g(286), "U0501 单元9 — bank 503 配置 / JTAG / MODE")
    U9 = pg.part(U_SOC, g(70), g(224), "U0501", "XAZU4EV-1SFVC784Q", FP_XAZU, unit=9, label_side="t")
    # map by pin name via numbers
    name_net = {
        "VCCO_PSIO3_503": "1.8V_DIG",
        "PS_REF_CLK": "REFCLK.PS_REF_CLK",
        "PS_POR_B": "PS_POR_B",
        "PS_SRST_B": "PS_SRST_B",
        "PS_PROG_B": "PS_PROG_B",
        "PS_INIT_B": "PS_INIT_B",
        "PS_DONE": "PS_DONE",
        "PS_ERROR_OUT": "PS_ERROR_OUT",
        "PS_ERROR_STATUS": "PS_ERROR_STATUS",
        "PS_MODE0": "PWRCTL.PS_MODE0",
        "PS_MODE1": "PWRCTL.PS_MODE1",
        "PS_MODE2": "PWRCTL.PS_MODE2",
        "PS_MODE3": "PWRCTL.PS_MODE3",
        "PS_JTAG_TCK": "PS_JTAG_TCK",
        "PS_JTAG_TMS": "PS_JTAG_TMS",
        "PS_JTAG_TDI": "PS_JTAG_TDI",
        "PS_JTAG_TDO": "PS_JTAG_TDO",
        "PUDC_B": "1.8V_DIG",  # high = no internal pull during config
        "POR_OVERRIDE": "GND",  # external POR
        "PS_PADI": "PS_RTC_XI",
        "PS_PADO": "PS_RTC_XO",
        "VCC_PSBATT": "GND",  # 无纽扣电池：UG1075 tie to GND（RTC 仅在 PS 上电时走时，掉电保持靠 RV-3028）
        "VCCADC": "1.8V_DIG",
        "VCC_PSADC": "1.8V_DIG",
        "GNDADC": "GND",
        "GND_PSADC": "GND",
        # 热二极管不用 → GND（UG1075）；SYSMON 用片内参考 → VREFP/VREFN/VP/VN 接 GNDADC
        "DXP": "GND", "DXN": "GND", "VP": "GND", "VN": "GND", "VREFP": "GND", "VREFN": "GND",
    }
    t9 = {}
    for num, nm, _et, u, *_ in symgeom.pins(U_SOC):
        if u == 9 and nm in name_net:
            t9[num] = name_net[nm]
    pg.pins(U9, t9, n=1, keep=tuple(t9.keys()))

    # MODE straps QSPI32 = 0010 → MODE1↑ MODE0/2/3↓；JTAG / PROG_B / INIT_B / DONE / ERROR 4.7k 上拉
    straps = (
        ("1.8V_DIG", "PWRCTL.PS_MODE1"), ("PWRCTL.PS_MODE0", "GND"),
        ("PWRCTL.PS_MODE2", "GND"), ("PWRCTL.PS_MODE3", "GND"),
        ("1.8V_DIG", "PS_JTAG_TMS"), ("1.8V_DIG", "PS_JTAG_TCK"), ("1.8V_DIG", "PS_JTAG_TDI"),
        ("1.8V_DIG", "PS_PROG_B"), ("1.8V_DIG", "PS_INIT_B"), ("1.8V_DIG", "PS_DONE"),
        ("1.8V_DIG", "PS_ERROR_OUT"), ("1.8V_DIG", "PS_ERROR_STATUS"),
    )
    for i, (top, bot) in enumerate(straps):
        pg.passive("R", g(126 + 22 * (i % 3)), g(178 + 20 * (i // 3)), "4.70k", R0402, top, bot)
    # RTC 32.768 kHz
    Y = pg.part("Device:Crystal", g(170), g(258), "Y0501", "ABS07-32.768KHZ-T",
                "Crystal:Crystal_SMD_2012-2Pin_2.0x1.2mm")
    pg.pins(Y, {"1": "PS_RTC_XI", "2": "PS_RTC_XO"}, n=1)
    pg.passive("C", g(166), g(272), "12pF/50V", C0402, "PS_RTC_XI", "GND")
    pg.passive("C", g(182), g(272), "12pF/50V", C0402, "PS_RTC_XO", "GND")
    pg.text("MODE 0010=QSPI32；PUDC_B↑；POR_OVERRIDE↓=外部 POR", g(18), g(282), size=1.27)

    # ---- TPS3808 POR ----
    pg.box(g(206), g(110), g(318), g(170), "TPS3808 → PS_POR_B（监测 1.1V）")
    U = pg.part("pascal:TPS3808G01DBVR", g(236), g(140), "U0502", "TPS3808G01DBVR", FP_3808)
    pg.pins(U, {
        "6": "3.3V_ALWAYS", "5": "POR_SENSE", "3": "PWRCTL.POR_MR_N",
        "4": None, "2": "GND", "1": "PS_POR_B",
    }, n=1, keep=("6", "5", "3", "1", "4"))
    pg.passive("R", g(268), g(124), "140k 1%", R0402, "1.1V", "POR_SENSE")
    pg.passive("R", g(282), g(124), "100k 1%", R0402, "POR_SENSE", "GND")
    pg.passive("R", g(268), g(140), "10.0k", R0402, "1.8V_DIG", "PS_POR_B")
    pg.passive("C", g(268), g(156), "100nF/10V", C0402, "3.3V_ALWAYS", "GND")
    pg.text("VIT≈0.972 V；CT 悬空≈20 ms；MR←MCU", g(210), g(164), size=1.27)

    # ---- RST key → PS_SRST_B ----
    pg.box(g(206), g(176), g(318), g(210), "复位键 → PS_SRST_B")
    pg.passive("R", g(230), g(190), "10.0k", R0402, "1.8V_DIG", "PS_SRST_B")
    pg.passive("R", g(250), g(190), "100", R0402, "HMI_IO.RST_KEY_N", "PS_SRST_B")
    pg.passive("C", g(270), g(190), "100nF/10V", C0402, "PS_SRST_B", "GND")
    pg.text("按键低有效；与 TC2050 脚10 并联", g(210), g(204), size=1.27)

    # ---- TC2050 ----
    pg.box(g(206), g(216), g(318), g(280), "TC2050：PS JTAG + UART0")
    J = pg.part("Connector:TC2050", g(250), g(250), "J0501", "TC2050-IDC-NL", FP_TC)
    pg.pins(J, {
        "1": "1.8V_DIG", "2": "PS_JTAG_TMS", "3": "GND", "4": "PS_JTAG_TCK", "5": "GND",
        "6": "PS_JTAG_TDO", "7": "UART0.TX", "8": "PS_JTAG_TDI", "9": "UART0.RX", "10": "PS_SRST_B",
    }, n=1, keep=("1", "2", "3", "4", "5", "6", "7", "8", "9", "10"))
    pg.text("脚7/9 → 06 页 MIO19/18（层次总线 UART0）", g(210), g(274), size=1.27)
    return pg
