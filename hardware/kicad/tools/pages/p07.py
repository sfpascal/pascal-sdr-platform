"""Page 07: LPDDR4 — XAZU4EV units 10–12 + MT53D512M32D2DS (D9WRW).

接线矩阵：docs/specs/lpddr4-routing-rules-ug583.md §9.1（Table 45 SDP 点对点）。
"""
import symgeom
from pagekit import C0402, C0603, R0402, Page, g

RC_START = (800, 800)
FP_XAZU = "pascal:Xilinx_SFVC784_23x23mm_Layout28x28_P0.8mm_Pad0.4mm_NSMD"
FP_DRAM = "pascal:Micron_WFBGA-200_10x14.5mm_Layout12x22_P0.8x0.65mm_Pad0.35mm"
U_SOC = "pascal:XAZU4EV-1SFVC784Q"
U_DRAM = "pascal:MT53D512M32D2DS-053"
R0603 = "Resistor_SMD:R_0603_1608Metric"


def _dp(sig, tc, ch):
    """差分对网络名以 _P / _N 结尾（KiCad 差分对布线器只认 P/N 或 +/-）：CK t/c, A → DDR_CK_A_P / _N。"""
    return f"DDR_{sig}_{ch}_{'P' if tc in 'tT' else 'N'}"


def _soc_ddr_nets():
    """PS_DDR_* name → net for LPDDR4 ×32 1-rank."""
    m = {}
    # CA A / B（地址复制）
    for i in range(6):
        m[f"PS_DDR_A{i}"] = f"DDR_CA{i}_A"
        m[f"PS_DDR_A{i + 10}"] = f"DDR_CA{i}_B"
    # clocks
    m["PS_DDR_CK0"] = _dp("CK", "t", "A")
    m["PS_DDR_CK_N0"] = _dp("CK", "c", "A")
    m["PS_DDR_CK1"] = _dp("CK", "t", "B")
    m["PS_DDR_CK_N1"] = _dp("CK", "c", "B")
    m["PS_DDR_CKE0"] = "DDR_CKE0"
    m["PS_DDR_CS_N0"] = "DDR_CS0_N"
    m["PS_DDR_RAM_RST_N"] = "DDR_RESET_N"
    m["PS_DDR_ZQ"] = "DDR_ZQ_FPGA"
    # DQ / DQS / DM — ch A = [15:0], ch B = [31:16]
    for i in range(16):
        m[f"PS_DDR_DQ{i}"] = f"DDR_DQ{i}_A"
        m[f"PS_DDR_DQ{i + 16}"] = f"DDR_DQ{i}_B"
    for i in range(2):
        m[f"PS_DDR_DM{i}"] = f"DDR_DMI{i}_A"
        m[f"PS_DDR_DM{i + 2}"] = f"DDR_DMI{i}_B"
        m[f"PS_DDR_DQS_P{i}"] = _dp(f"DQS{i}", "t", "A")
        m[f"PS_DDR_DQS_N{i}"] = _dp(f"DQS{i}", "c", "A")
        m[f"PS_DDR_DQS_P{i + 2}"] = _dp(f"DQS{i}", "t", "B")
        m[f"PS_DDR_DQS_N{i + 2}"] = _dp(f"DQS{i}", "c", "B")
    m["VCCO_PSDDR_504"] = "1.1V"
    # 单 rank 不用 / LPDDR4 不用的脚 → NC
    for nm in (
        "PS_DDR_CKE1", "PS_DDR_CS_N1", "PS_DDR_ODT0", "PS_DDR_ODT1",
        "PS_DDR_ACT_N", "PS_DDR_ALERT_N", "PS_DDR_PARITY",
        "PS_DDR_BA0", "PS_DDR_BA1", "PS_DDR_BG0", "PS_DDR_BG1",
        "PS_DDR_A6", "PS_DDR_A7", "PS_DDR_A8", "PS_DDR_A9",
        "PS_DDR_A16", "PS_DDR_A17",
    ):
        m[nm] = None
    for i in range(32, 72):
        m[f"PS_DDR_DQ{i}"] = None
    for i in range(4, 9):
        m[f"PS_DDR_DM{i}"] = None
        m[f"PS_DDR_DQS_P{i}"] = None
        m[f"PS_DDR_DQS_N{i}"] = None
    return m


def _unit_tbl(unit, name_net):
    tbl = {}
    for num, nm, _et, u, *_ in symgeom.pins(U_SOC):
        if u != unit:
            continue
        if nm in name_net:
            tbl[num] = name_net[nm]
        elif nm.startswith("VCCO_PSDDR"):
            tbl[num] = "1.1V"
        else:
            tbl[num] = None
    return tbl


def draw(sheet, inst):
    pg = Page(sheet, inst, RC_START)
    pg.text("LPDDR4 D9WRW ×32 单 rank：单元10 DQ[31:0]，单元12 CA/CK/CTRL；单元11 DQ32+ 不用。",
            g(16), g(16), size=1.5)
    pg.text("接线见 lpddr4-routing-rules §9.1：A[5:0]/A[15:10]→CA_A/B；CKE0/CS0 并联两通道；ODT_CA→1.1V。",
            g(16), g(19), size=1.5)

    name_net = _soc_ddr_nets()

    # ---- SOC units ----
    placements = [
        (10, g(70), g(95), "单元10 — DQ[31:0] / DQS / DM / VCCO_PSDDR"),
        (12, g(210), g(95), "单元12 — CA / CK / CKE / CS / RESET / ZQ"),
        (11, g(70), g(220), "单元11 — DQ32+（LPDDR4×32 不用，全 NC）"),
    ]
    for unit, x, y, title in placements:
        pg.box(x - g(52), y - g(52), x + g(58), y + g(58), title)
        U = pg.part(U_SOC, x, y, "U0501", "XAZU4EV-1SFVC784Q", FP_XAZU, unit=unit, label_side="t")
        tbl = _unit_tbl(unit, name_net)
        pg.pins(U, tbl, n=1, keep=tuple(tbl.keys()))

    # ---- DRAM channel A / B / power ----
    pg.box(g(148), g(168), g(330), g(280), "U0701 D9WRW — CHA / CHB / 电源")
    # unit 1 CHA
    A = pg.part(U_DRAM, g(200), g(210), "U0701", "MT53D512M32D2DS-053 AUT:D", FP_DRAM, unit=1, label_side="t")
    ta = {}
    for num, nm, _et, u, *_ in symgeom.pins(U_DRAM):
        if u != 1:
            continue
        if nm.startswith("CA") and nm.endswith("_A"):
            ta[num] = "DDR_CA" + nm[2:-2] + "_A"  # CA0_A → DDR_CA0_A
        elif nm in ("CK_t_A", "CK_c_A"):
            ta[num] = _dp("CK", nm[3], "A")
        elif nm == "CKE0_A":
            ta[num] = "DDR_CKE0"
        elif nm == "CS0_A":
            ta[num] = "DDR_CS0_N"
        elif nm == "ODT_CA_A":
            ta[num] = "1.1V"
        elif nm.startswith("DQ") and "_A" in nm and "DQS" not in nm and "DMI" not in nm:
            # DQ0_A … DQ15_A
            ta[num] = "DDR_" + nm  # DDR_DQ0_A
        elif nm.startswith("DMI") and nm.endswith("_A"):
            ta[num] = "DDR_" + nm
        elif nm.startswith("DQS") and nm.endswith("_A"):
            # DQS0_t_A → DDR_DQS0_A_P
            ta[num] = _dp(nm[:4], nm[5], "A")
        else:
            ta[num] = None
    pg.pins(A, ta, n=1, keep=tuple(ta.keys()))

    # unit 2 CHB
    B = pg.part(U_DRAM, g(280), g(210), "U0701", "MT53D512M32D2DS-053 AUT:D", FP_DRAM, unit=2, label_side="t")
    tb = {}
    for num, nm, _et, u, *_ in symgeom.pins(U_DRAM):
        if u != 2:
            continue
        if nm.startswith("CA") and nm.endswith("_B"):
            tb[num] = "DDR_CA" + nm[2:-2] + "_B"
        elif nm in ("CK_t_B", "CK_c_B"):
            tb[num] = _dp("CK", nm[3], "B")
        elif nm == "CKE0_B":
            tb[num] = "DDR_CKE0"
        elif nm == "CS0_B":
            tb[num] = "DDR_CS0_N"
        elif nm == "ODT_CA_B":
            tb[num] = "1.1V"
        elif nm.startswith("DQ") and "_B" in nm and "DQS" not in nm and "DMI" not in nm:
            tb[num] = "DDR_" + nm
        elif nm.startswith("DMI") and nm.endswith("_B"):
            tb[num] = "DDR_" + nm
        elif nm.startswith("DQS") and nm.endswith("_B"):
            tb[num] = _dp(nm[:4], nm[5], "B")
        else:
            tb[num] = None
    pg.pins(B, tb, n=1, keep=tuple(tb.keys()))

    # unit 3 power
    P = pg.part(U_DRAM, g(200), g(324), "U0701", "MT53D512M32D2DS-053 AUT:D", FP_DRAM, unit=3, label_side="t")
    tp = {}
    for num, nm, _et, u, *_ in symgeom.pins(U_DRAM):
        if u != 3:
            continue
        if nm == "VDD1":
            tp[num] = "1.8V_DIG"
        elif nm in ("VDD2", "VDDQ"):
            tp[num] = "1.1V"
        elif nm == "VSS":
            tp[num] = "GND"
        elif nm == "ZQ0":
            tp[num] = "DDR_ZQ0"
        elif nm == "~{RESET}":
            tp[num] = "DDR_RESET_N"
        else:
            tp[num] = None  # DNU / NC
    pg.pins(P, tp, n=1, keep=tuple(tp.keys()))
    pg.box(g(148), g(284), g(330), g(380), "U0701 单元3 — VDD1=1.8V_DIG；VDD2/VDDQ=1.1V")

    # terminations / ZQ / RESET
    pg.box(g(14), g(290), g(140), g(380), "端接 / ZQ / 去耦示意")
    pg.passive("R", g(36), g(304), "160", R0603, "1.1V", "DDR_CKE0")
    pg.passive("R", g(56), g(304), "160", R0603, "DDR_CKE0", "GND")
    pg.passive("R", g(36), g(324), "4.70k", R0402, "DDR_RESET_N", "GND")
    pg.passive("R", g(56), g(324), "240 1%", R0603, "DDR_ZQ0", "1.1V")
    pg.passive("R", g(76), g(324), "240 1%", R0603, "DDR_ZQ_FPGA", "GND")
    pg.text("CKE：160↑VDDQ + 160↓；ZQ0→VDDQ；FPGA ZQ→GND", g(18), g(340), size=1.27)
    # decoupling sketch
    for i, rail in enumerate(("1.1V", "1.1V", "1.8V_DIG", "1.1V", "1.1V")):
        pg.passive("C", g(30 + 18 * i), g(356), "100nF/10V", C0402, rail, "GND")
    pg.passive("C", g(102), g(356), "4.7uF/10V", C0603, "1.1V", "GND")
    pg.passive("C", g(120), g(356), "4.7uF/10V", C0603, "1.8V_DIG", "GND")

    # 2026-10-24：Micron/UG583 补充去耦 ×1.2
    pg.decaps(g(14), g(388), g(330), [
        ("1.1V", "10uF/6.3V", C0603, 3), ("1.1V", "4.7uF/10V", C0603, 3), ("1.1V", "100nF/10V", C0402, 12),
        ("1.8V_DIG", "100nF/10V", C0402, 4),
    ], "LPDDR4 补充去耦×1.2：1.1V（VCCO_PSDDR + D9WRW）、VDD1 1.8 V")
    return pg
