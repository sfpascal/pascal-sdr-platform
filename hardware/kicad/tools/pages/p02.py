"""Page 02: TPS65400 digital intermediate rails (5V_DIG / 1.1V / 1.8V_DIG / 3.3V_DIG).

Sources: power-sequence-2026-10-07 §2–§3, small-parts-lock-2026-10-07 §3.1,
passive-cap-policy-2026-10-07 §2–§3, TPS65400-Q1 (VREF 0.8 V, ROSC eq.3, Type II Table 3,
Css eq.2, VDDx §7.7). Feedback: Vout = 0.8 × (1 + Rtop/Rbot).
"""
from pagekit import C0402, C0603, C0805, C1210, R0402, Page, g

RC_START = (200, 200)
L_IHLP = "Inductor_SMD:L_Vishay_IHLP-2525"
L_MAPI4030 = "Inductor_SMD:L_Wuerth_MAPI-4030"
C_TANT_B = "Capacitor_Tantalum_SMD:CP_EIA-3528-21_Kemet-B"
FP_65400 = "pascal:TI_RGZ0048B_VQFN-48-1EP_7x7mm_P0.5mm_EP4.1x4.1mm"
BLM18 = "pascal:L_Murata_BLM18KG_0603"


def channel(pg, unit, Y, *, title, sw, pvin, en_net, cb, vfb, comp, ss, Lref, Lval,
            Rtop, Rbot, Rc, Cc, Croll, out, Cout, n_cout, Lfp=L_IHLP, poscap=False, extra_sw=()):
    """One TPS65400 switcher unit + L / boot / FB / Type II / SS / Cout."""
    pg.box(g(112), Y - g(18), g(320), Y + g(20), title)
    S = pg.part("pascal:TPS65400QRGZRQ1", g(140), Y, "U0203", "TPS65400QRGZRQ1",
                FP_65400, unit=unit, label_side="t", dy=3.81)
    tbl = {pvin: "SYS", en_net[0]: en_net[1], cb: f"CB{unit - 1}", vfb: f"FB{unit - 1}",
           comp: f"COMP{unit - 1}", ss: f"SS{unit - 1}", sw: f"SW{unit - 1}"}
    for p in extra_sw:
        tbl[p] = f"SW{unit - 1}"
    if unit == 2:
        tbl["7"] = "GND"
    elif unit == 3:
        tbl["8"] = "GND"
    pg.pins(S, tbl, n=1)

    pg.passive("L", g(180), Y - g(6), Lval, Lfp, f"SW{unit - 1}", out, ref=Lref, horiz=True)
    pg.passive("C", g(166), Y + g(8), "100nF/25V", C0402, f"CB{unit - 1}", f"SW{unit - 1}")
    pg.passive("R", g(204), Y - g(8), Rtop, R0402, out, f"FB{unit - 1}")
    pg.passive("R", g(204), Y + g(4), Rbot, R0402, f"FB{unit - 1}", "GND")
    # Type II: COMP — Rc — mid — Cc — GND; Croll COMP—GND
    rx, cx = g(224), g(224)
    pg.passive("R", rx, Y + g(2), Rc, R0402, f"COMP{unit - 1}", None)
    pg.passive("C", cx, Y + g(8), Cc, C0402, None, "GND")
    mid_y = Y + g(5)
    pg.wire((rx, mid_y), (rx - g(2), mid_y))
    pg.label(f"C{unit - 1}MID", rx - g(2), mid_y, (-1, 0))
    pg.passive("C", g(238), Y + g(2), Croll, C0402, f"COMP{unit - 1}", "GND")
    pg.passive("C", g(252), Y + g(2), "15nF/10V", C0402, f"SS{unit - 1}", "GND")
    for k in range(n_cout):
        pg.passive("C", g(264 + 14 * k), Y - g(6), Cout, C1210, out, "GND")
    if poscap:
        pg.passive("CP", g(306), Y - g(6), "220uF/6.3V", C_TANT_B, out, "GND", ref="C0290")
        pg.text("T520B227M006ATE025", g(300), Y + g(6), size=1.27)
    # SW is power_out but behind the inductor; flag the filtered rail for ERC
    pg.flag(out, g(296), Y + g(14))


def draw(sheet, inst):
    pg = Page(sheet, inst, RC_START)
    pg.text("SYS → TPS65400 四路数字中间轨。VREF 出厂 0.8 V。fSW = 400 kHz（ROSC 475 kΩ）。补偿 Table 3 Type II 初值。",
            g(16), g(18), size=1.5)
    pg.text("核电 MPM3860 / TPS82085 ×7 / ADS7953 在 02b 页。ENSW3 ← PG_CORE.ENSW3（02b 上 PG#7 ∧ PG#4 线与）。",
            g(16), g(20), size=1.5)

    # ---- control ----
    pg.box(g(14), g(26), g(108), g(118), "控制 / 内部 LDO / 时钟")
    U = pg.part("pascal:TPS65400QRGZRQ1", g(48), g(70), "U0203", "TPS65400QRGZRQ1", FP_65400, unit=1, dy=3.81)
    pg.pins(U, {
        "22": "SYS", "23": "SYS_PG",
        "43": "3.3V_VDDD", "42": "3.3V_VDDD", "41": None,
        "38": "3.3V_VDDD", "39": "3.3V_VDDD",
        "40": "OSC_RCLOCK", "44": None, "17": None,
        "18": "VDDG", "19": "VDDA", "20": "3.3V_VDDD",
        "21": "GND", "49": "GND",
    }, n=2, keep=("22", "23", "38", "39", "40", "18", "19", "20", "43", "42"))
    pg.passive("R", g(20), g(90), "475k 1%", R0402, "OSC_RCLOCK", "GND")
    # VDDG/VDDA ≈ 6.1 V（Vin > 6.6 V）：用 50 V 1210 保住有效容量（DS 7.7 CG 10 µF / CA 4.7 µF / CD 3.3 µF）
    pg.passive("C", g(84), g(40), "10uF/50V", C1210, "VDDG", "GND")
    pg.passive("C", g(96), g(40), "4.7uF/50V", C1210, "VDDA", "GND")
    pg.passive("C", g(84), g(58), "4.7uF/10V", C0805, "3.3V_VDDD", "GND")
    pg.passive("C", g(96), g(58), "100nF/10V", C0402, "3.3V_VDDD", "GND")
    pg.passive("C", g(64), g(104), "10uF/50V", C1210, "SYS", "GND")
    pg.passive("C", g(76), g(104), "10uF/50V", C1210, "SYS", "GND")
    pg.passive("C", g(88), g(104), "10uF/50V", C1210, "SYS", "GND")
    pg.passive("C", g(100), g(104), "10uF/50V", C1210, "SYS", "GND")
    pg.text("I2CADDR/RST_N/SCL/SDA→VDDD（不用 I²C，输入不悬空）；ALERT/CLK_OUT/PGOOD 悬空", g(16), g(30), size=1.27)
    pg.text("SYS 输入 4×10µF/50V；VDDG/VDDA/VDDD 按 §7.7", g(16), g(116), size=1.27)

    # ---- PG_PU / 5V_BIAS ----
    pg.box(g(14), g(122), g(108), g(176), "PG_PU · 5V_BIAS")
    pg.passive("R", g(34), g(138), "2.00k 1%", R0402, "5V_DIG", None)
    pg.passive("R", g(34), g(144), "3.01k 1%", R0402, None, "GND")
    pg.wire((g(34), g(141)), (g(28), g(141)))
    pg.label("PG_PU", g(28), g(141), (-1, 0))
    pg.flag("PG_PU", g(50), g(132))
    pg.passive("L", g(70), g(150), "BLM18KG471", BLM18, "5V_DIG", "5V_BIAS", ref="FB0201", horiz=True)
    pg.passive("C", g(92), g(150), "100nF/10V", C0402, "5V_BIAS", "GND")
    pg.flag("5V_BIAS", g(70), g(162))
    pg.text("PG_PU≈3.0 V；PG 经 47k 上拉到此（02b）", g(16), g(170), size=1.27)

    # ---- ENSW2/4 divider ----
    pg.box(g(14), g(180), g(108), g(200), "ENSW2/4 分压")
    pg.passive("R", g(36), g(188), "10.0k 1%", R0402, "1.8V_DIG", "1V8_ENSW")
    pg.passive("R", g(52), g(188), "36.5k 1%", R0402, "1V8_ENSW", "GND")
    pg.text("1.8V→1.41V（ENSW VIH 1.20V）", g(16), g(198), size=1.27)

    # ---- four bucks ----
    # SW1 按 Table 3 取 Co = C0290 220 µF：Croll = Resr·Co/Rc，Resr 为 C0290 的 25 mΩ（换钽电容须重算）
    channel(pg, 2, g(42), title="SW1 → 5V_DIG（2.3 A）",
            sw="2", pvin="5", en_net=("48", None), cb="1", vfb="47", comp="46", ss="45",
            Lref="L0201", Lval="6.8uH", Rtop="52.3k 1%", Rbot="10.0k 1%",
            Rc="287k", Cc="1.5nF", Croll="18pF", out="5V_DIG", Cout="22uF/25V", n_cout=3,
            poscap=True, extra_sw=("3", "4"))
    channel(pg, 3, g(84), title="SW2 → 1.1V（1.2 A）",
            sw="9", pvin="6", en_net=("13", "1V8_ENSW"), cb="12", vfb="14", comp="15", ss="16",
            Lref="L0202", Lval="6.8uH", Rtop="15.0k 1%", Rbot="40.2k 1%",
            Rc="43.2k", Cc="3.3nF", Croll="22pF", out="1.1V", Cout="100uF/6.3V", n_cout=2,
            extra_sw=("10", "11"))
    channel(pg, 4, g(126), title="SW3 → 1.8V_DIG（1.14 A）",
            sw="29", pvin="30", en_net=("27", "PG_CORE.ENSW3"), cb="28", vfb="26", comp="25", ss="24",
            Lref="L0203", Lval="10uH", Rtop="24.9k 1%", Rbot="20.0k 1%",
            Rc="66.5k", Cc="3.3nF", Croll="22pF", out="1.8V_DIG", Cout="100uF/6.3V", n_cout=2, Lfp=L_MAPI4030)
    channel(pg, 5, g(168), title="SW4 → 3.3V_DIG（1.06 A）",
            sw="32", pvin="31", en_net=("34", "1V8_ENSW"), cb="33", vfb="35", comp="36", ss="37",
            Lref="L0204", Lval="10uH", Rtop="31.6k 1%", Rbot="10.0k 1%",
            Rc="26.1k", Cc="5.6nF", Croll="10pF", out="3.3V_DIG", Cout="22uF/25V", n_cout=2, Lfp=L_MAPI4030)
    return pg
