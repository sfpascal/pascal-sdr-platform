"""Page 01: Type-C ports C1 / C2, TPS25730D PD sinks, port-level ESD.

Sources: port-tvs-2026-09-24, usb-ulpi-ss-protect-2026-09-24, tps25730-strap-eval-2026-10-07,
io-interface-audit-2026-10-08 §4, supervisor-mcu-2026-10-08 §3, tps25730 (SLVSGP9) Table 5-1 / §6.4 / Fig 9-3.
"""
from pagekit import C0402, C0603, C0805, C1210, R0402, Page, g

RC_START = 120
USB_FP = "pascal:USB_C_Receptacle_FIT_UT12113-1240H-7H"
PD_FP = "pascal:Texas_REF0038A_WQFN-38-2EP_6x4mm_P0.4_ThermalBack"
STRAP = {1: ("100k", "5.1k"), 2: ("100k", "115k"), 3: ("100k", "23.7k"), 4: ("100k", "5.1k")}
ADCIN_PIN = {1: "2", 2: "3", 3: "5", 4: "7"}


def port(pg, n, Y):
    """One Type-C port. n = 1 (C1: USB2 + SuperSpeed data) or 2 (C2: power only on rev A)."""
    c = f"C{n}"
    data = n == 1
    vbus = "USB_C1.VBUS" if data else "C2_VBUS"
    ldo = f"{c}_LDO_3V3"
    pg.box(g(14), Y - g(32), g(306), Y + g(52), f"Type-C {c}" + ("（供电 + USB2 + USB3）" if data else "（供电；数据岛 rev A 不贴）"))

    # ---- connector
    J = pg.part("Connector:USB_C_Receptacle", g(30), Y, f"J010{n}", "UT12113-1240H-7H", USB_FP)
    ss = {"B10": "SSRX1_N", "B11": "SSRX1_P", "A3": "SSTX1_N", "A2": "SSTX1_P",
          "A10": "SSRX2_N", "A11": "SSRX2_P", "B3": "SSTX2_N", "B2": "SSTX2_P"}
    dp, dn = ("USB_C1.DP", "USB_C1.DN") if data else ("C2_DP", "C2_DN")
    tbl = {"A4": vbus, "A5": f"{c}_CON_CC1", "B5": f"{c}_CON_CC2", "A7": dn, "B7": dn, "A6": dp, "B6": dp,
           "A8": f"{c}_SBU1", "B8": f"{c}_SBU2", "A1": "GND", "SH": "GND"}
    for pin, m in ss.items():
        tbl[pin] = f"USB_{c}.{m}" if data else None  # C2 SS 预留给 TUSB1044 岛，rev A 不接
    pg.pins(J, tbl)

    # ---- VBUS clamp, reverse clamp, SBU
    yv = Y - g(16)
    D = pg.part("Power_Protection:TVS2200DRV", g(78), yv, f"D010{n}", "TVS1800DRVR",
                "pascal:TI_DRV0006A_WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm", label_side="r", tx=g(7))
    pg.conn(D, "4", vbus, ldir=(1, 0))
    pg.conn(D, "1", "GND")
    pg.diode("Device:D_Schottky", g(98), yv, f"D010{n + 2}", "PMEG4030ER", "Diode_SMD:Nexperia_CFP3_SOD-123W", vbus, "GND")
    pg.passive("R", g(110), yv, "1M", R0402, f"{c}_SBU1", "GND")
    pg.passive("R", g(122), yv, "1M", R0402, f"{c}_SBU2", "GND")
    pg.flag(vbus, g(124), yv - g(8))

    # ---- CC short-to-VBUS protection (VPWR / VM = this port's LDO_3V3; FLT unused)
    T = pg.part("pascal:TPD2S300YFFR", g(100), Y + g(4), f"U010{n + 2}", "TPD2S300YFFR",
                "pascal:TI_YFF0009_DSBGA-9_1.36x1.36mm_Layout3x3_P0.4mm")
    pg.pins(T, {"C2": ldo, "A2": f"{c}_VBIAS", "B1": f"{c}_CC1", "B3": f"{c}_CC2", "C1": None, "B2": "GND",
                "A1": f"{c}_CON_CC1", "A3": f"{c}_CON_CC2", "C3": ldo})

    # ---- D+/D- ESD (C2 footprint kept, DNP)
    E = pg.part("Power_Protection:TPD2E2U06DRL", g(100), Y + g(20), f"U010{n + 4}", "TPD2E2U06DRLR",
                "Package_TO_SOT_SMD:SOT-553", dnp=not data)
    pg.pins(E, {"3": dp, "5": dn, "4": "GND", "1": None, "2": None})

    # ---- SuperSpeed ESD on C1 (flow-through, right behind the connector)
    if data:
        for i, (yy, pairs) in enumerate(((Y - g(12), ("SSRX1_N", "SSRX1_P", "SSRX2_N", "SSRX2_P")),
                                         (Y + g(20), ("SSTX1_N", "SSTX1_P", "SSTX2_N", "SSTX2_P")))):
            S = pg.part("Power_Protection:TPD4E02B04DQA", g(150), yy, f"U010{7 + i}", "TPD4E02B04DQAR",
                        "pascal:TI_DQA0010A_USON-10_2.5x1mm_P0.5mm", label_side="t")
            pg.pins(S, {"1": f"USB_C1.{pairs[0]}", "2": f"USB_C1.{pairs[1]}", "4": f"USB_C1.{pairs[2]}",
                        "5": f"USB_C1.{pairs[3]}", "3": "GND", "6": None, "7": None, "9": None, "10": None})

    # ---- PD controller
    P = pg.part("Interface_USB:TPS25730D", g(194), Y, f"U010{n}", "TPS25730DREFR", PD_FP)
    pg.pins(P, {
        "23": vbus, "32": vbus, "28": f"{c}_CC1", "29": f"{c}_CC2", "15": None, "30": None, "40": None,
        "38": "3.3V_ALWAYS", "1": ldo, "2": f"{c}_ADCIN1", "3": f"{c}_ADCIN2", "5": f"{c}_ADCIN3",
        "7": f"{c}_ADCIN4", "11": "GND",
        "20": "VIN", "4": f"{c}_LDO_1V5", "6": None, "19": None, "37": None, "10": None,
        "13": "USB_C1.PLUG_FLIP" if data else None, "18": f"{c}_FAULT_IN",
        "9": f"PD_I2C.{c}_SCL", "8": f"PD_I2C.{c}_SDA", "26": "GND", "27": "GND", "36": "GND",
    }, keep=("38",))

    # ---- PD support passives (values: SLVSGP9 §6.4 recommended capacitance, Fig 9-3)
    xs = [g(226 + 14 * i) for i in range(5)]
    y1, y2, y3, y4 = Y - g(22), Y - g(4), Y + g(14), Y + g(42)
    pg.passive("C", xs[0], y1, "10nF/50V", C0402, vbus, "GND")
    pg.passive("C", xs[1], y1, "4.7uF/35V", C0805, vbus, "GND")
    # DS 推荐电容表：CLDO_3V3 有效 5–25 µF、CLDO_1V5 有效 4.5–12 µF（直流偏压降额后）
    pg.passive("C", xs[2], y1, "10uF/10V", C0805, ldo, "GND")
    pg.passive("C", xs[3], y1, "10uF/6.3V", C0603, f"{c}_LDO_1V5", "GND")
    pg.passive("C", xs[4], y1, "10uF/10V", C0603, "3.3V_ALWAYS", "GND")
    pg.passive("C", xs[0], y2, "220pF C0G", C0402, f"{c}_CC1", "GND")
    pg.passive("C", xs[1], y2, "220pF C0G", C0402, f"{c}_CC2", "GND")
    pg.passive("C", xs[2], y2, "100nF/50V", C0603, f"{c}_VBIAS", "GND")
    pg.passive("R", xs[3], y2, "10k", R0402, ldo, f"{c}_FAULT_IN")
    for i in range(1, 5):
        top, bot = STRAP[i]
        x = g(226 + 20 * (i - 1))
        pg.passive("R", x, y3, top + " 1%", R0402, ldo, None)
        pg.passive("R", x, y3 + g(6), bot + " 1%", R0402, None, "GND")
        node = y3 + g(3)
        pg.wire((x, node), (x - g(2), node))
        pg.label(f"{c}_ADCIN{i}", x - g(2), node, (-1, 0))
    for i in range(4):
        pg.passive("C", xs[i], y4, "10uF/50V", C1210, "VIN", "GND")
    if data:
        V = pg.part("Power_Protection:TVS2200DRV", g(292), y4, "D0112", "TVS2200DRVR",
                    "pascal:TI_DRV0006A_WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm", label_side="r", tx=g(7))
        pg.conn(V, "4", "VIN")
        pg.conn(V, "1", "GND")
        pg.flag("VIN", g(210), y4 + g(4))


def draw(sheet, inst):
    pg = Page(sheet, inst, RC_START)
    pg.text("PPHV 每口 4 × GRM32ER71H106KA12L（10 µF/50 V 1210），两口共 8 颗即 VIN 节点电容；D0112 为 VIN 节点 TVS。"
            "I²C 地址两颗都是 0x21：C1 → MCU I2C2，C2 → MCU 软件 I²C（01c 页）。", g(16), g(20), size=1.5)
    pg.text("CAP_MIS / PLUG_EVENT / DBG_ACC / SINK_EN 悬空（MCU 经 I²C 读合约）；DRAIN 焊盘不接任何网络（SLVSGP9 §9.4.1.3）；"
            "RESERVED 26/27/36 接 GND（兼容 TPS25730A）。MLCC 未注明介质者为 X7R。", g(16), g(22), size=1.5)
    pg.text("C1 SuperSpeed 8 根线需 2 颗 TPD4E02B04（每颗 4 路）：U0107 护 RX，U0108 护 TX——原文档按 1 颗计，待确认改 BOM 数量。",
            g(16), g(24), size=1.5)
    pg.flag("GND", g(16), g(115))
    port(pg, 1, g(62))
    port(pg, 2, g(154))
    return pg
