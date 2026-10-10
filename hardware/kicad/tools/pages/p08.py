"""Page 08: GTH Quad 224 (JESD) + PS-GTR 505 (PCIe / USB3 / B2B).

Lane：pascal_pl_pins.csv；HD3SS3212 SEL←PLUG_FLIP（io-audit §3 #5）。
"""
import symgeom
from pagekit import C0402, C0603, R0402, Page, g

RC_START = (900, 900)
FP_XAZU = "pascal:Xilinx_SFVC784_23x23mm_Layout28x28_P0.8mm_Pad0.4mm_NSMD"
FP_3212 = "pascal:TI_RKS0020A_VQFN-20-1EP_2.5x4.5mm_P0.5mm_EP1x3mm"
FP_1044 = "pascal:TI_RNQ0040A_WQFN-40-1EP_6x4mm_P0.4mm_EP4.7x2.7mm"
U_SOC = "pascal:XAZU4EV-1SFVC784Q"
C01005 = "Capacitor_SMD:C_01005_0402Metric"  # AC 耦合常用 0201/01005；用 0402 占位


def draw(sheet, inst):
    pg = Page(sheet, inst, RC_START)
    pg.text("GTH 224：TX0–3→JESD.TX*（AC 0.01µF）；RX0–3←JESD.RX*；MGTREFCLK0←REFCLK.GTH0（10nF AC）。",
            g(16), g(16), size=1.5)
    pg.text("GTR：lane0/1→PCIE；lane2→HD3SS3212→USB_C1 SS；lane3→GTR3 B2B；RefClk0←REFCLK.GTR0。",
            g(16), g(19), size=1.5)

    # ---- unit 13 GTH ----
    pg.box(g(14), g(28), g(160), g(160), "U0501 单元13 — GTH Quad 224")
    U13 = pg.part(U_SOC, g(70), g(95), "U0501", "XAZU4EV-1SFVC784Q", FP_XAZU, unit=13, label_side="t")
    t13 = {}
    for num, nm, _et, u, *_ in symgeom.pins(U_SOC):
        if u != 13:
            continue
        if nm.startswith("MGTHTXP"):
            i = nm.replace("MGTHTXP", "").split("_")[0]
            t13[num] = f"GTH_TX{i}_P"
        elif nm.startswith("MGTHTXN"):
            i = nm.replace("MGTHTXN", "").split("_")[0]
            t13[num] = f"GTH_TX{i}_N"
        elif nm.startswith("MGTHRXP"):
            i = nm.replace("MGTHRXP", "").split("_")[0]
            t13[num] = f"GTH_RX{i}_P"
        elif nm.startswith("MGTHRXN"):
            i = nm.replace("MGTHRXN", "").split("_")[0]
            t13[num] = f"GTH_RX{i}_N"
        elif nm == "MGTREFCLK0P_224":
            t13[num] = "GTH_REF0_P"
        elif nm == "MGTREFCLK0N_224":
            t13[num] = "GTH_REF0_N"
        elif nm == "MGTREFCLK1P_224":
            t13[num] = None  # spare
        elif nm == "MGTREFCLK1N_224":
            t13[num] = None
        elif nm in ("MGTAVCC_R",):
            t13[num] = "MGTAVCC"
        elif nm in ("MGTAVTT_R", "MGTAVTTRCAL_R"):
            t13[num] = "MGTAVTT"
        elif nm == "MGTVCCAUX_R":
            t13[num] = "PS_MGTRAVTT"  # UG583 合并表第 7 组：与 PS_MGTRAVTT 共用磁珠后 1.8 V
        elif nm == "MGTRREF_R":
            t13[num] = "GTH_RREF"
        else:
            t13[num] = None
    pg.pins(U13, t13, n=1, keep=tuple(t13.keys()))
    pg.passive("R", g(130), g(60), "100 1%", R0402, "MGTAVTT", "GTH_RREF")
    pg.text("UG576：RREF 跨接 MGTRREF↔MGTAVTTRCAL，RCAL 单独走线到电阻", g(100), g(72), size=1.27)
    # TX AC + hier to JESD
    pg.box(g(168), g(28), g(318), g(120), "GTH AC 0.01µF：TX→JESD.TX*（靠 9009）/ JESD.RX*→RX（靠 MPSoC）")
    for i in range(4):
        y = g(44 + 16 * i)
        pg.passive("C", g(190), y, "10nF/25V", C0402, f"GTH_TX{i}_P", f"JESD.TX{i}_P")
        pg.passive("C", g(210), y, "10nF/25V", C0402, f"GTH_TX{i}_N", f"JESD.TX{i}_N")
        pg.passive("C", g(250), y, "10nF/25V", C0402, f"JESD.RX{i}_P", f"GTH_RX{i}_P")
        pg.passive("C", g(270), y, "10nF/25V", C0402, f"JESD.RX{i}_N", f"GTH_RX{i}_N")
    # REFCLK AC
    pg.box(g(168), g(126), g(318), g(160), "MGTREFCLK0 ← REFCLK.GTH0（10 nF AC）")
    pg.passive("C", g(200), g(144), "10nF/25V", C0402, "REFCLK.GTH0_P", "GTH_REF0_P")
    pg.passive("C", g(220), g(144), "10nF/25V", C0402, "REFCLK.GTH0_N", "GTH_REF0_N")

    # ---- unit 14 GTR ----
    pg.box(g(14), g(170), g(160), g(300), "U0501 单元14 — PS-GTR 505")
    U14 = pg.part(U_SOC, g(70), g(235), "U0501", "XAZU4EV-1SFVC784Q", FP_XAZU, unit=14, label_side="t")
    t14 = {}
    for num, nm, _et, u, *_ in symgeom.pins(U_SOC):
        if u != 14:
            continue
        if nm.startswith("PS_MGTRTXP"):
            i = int(nm.replace("PS_MGTRTXP", "").split("_")[0])
            if i < 2:
                t14[num] = f"PCIE.TX{i}_P"
            elif i == 2:
                t14[num] = "USB_SS_TX_SOC_P"
            else:
                t14[num] = "GTR3.TX_P"
        elif nm.startswith("PS_MGTRTXN"):
            i = int(nm.replace("PS_MGTRTXN", "").split("_")[0])
            if i < 2:
                t14[num] = f"PCIE.TX{i}_N"
            elif i == 2:
                t14[num] = "USB_SS_TX_SOC_N"
            else:
                t14[num] = "GTR3.TX_N"
        elif nm.startswith("PS_MGTRRXP"):
            i = int(nm.replace("PS_MGTRRXP", "").split("_")[0])
            if i < 2:
                t14[num] = f"PCIE.RX{i}_P"
            elif i == 2:
                t14[num] = "USB_SS_RX_P"
            else:
                t14[num] = "GTR3.RX_P"
        elif nm.startswith("PS_MGTRRXN"):
            i = int(nm.replace("PS_MGTRRXN", "").split("_")[0])
            if i < 2:
                t14[num] = f"PCIE.RX{i}_N"
            elif i == 2:
                t14[num] = "USB_SS_RX_N"
            else:
                t14[num] = "GTR3.RX_N"
        elif nm == "PS_MGTREFCLK0P_505":
            t14[num] = "GTR_REF0_P"
        elif nm == "PS_MGTREFCLK0N_505":
            t14[num] = "GTR_REF0_N"
        elif nm == "PS_MGTREFCLK3P_505":
            t14[num] = "GTR3.REFCLK_P"
        elif nm == "PS_MGTREFCLK3N_505":
            t14[num] = "GTR3.REFCLK_N"
        elif nm.startswith(("PS_MGTREFCLK1", "PS_MGTREFCLK2")):
            t14[num] = None  # USB 与 PCIe 共用 Ref Clk0；未用 REFCLK 悬空（UG583）
        elif nm == "PS_MGTRAVCC":
            t14[num] = "PS_MGTRAVCC"
        elif nm == "PS_MGTRAVTT":
            t14[num] = "PS_MGTRAVTT"
        elif nm == "PS_MGTRREF_505":
            t14[num] = "GTR_RREF"
        else:
            t14[num] = None
    pg.pins(U14, t14, n=1, keep=tuple(t14.keys()))
    pg.passive("R", g(130), g(200), "500 0.5%", R0402, "GTR_RREF", "GND")
    pg.passive("L", g(116), g(282), "BLM18KG471", "pascal:L_Murata_BLM18KG_0603", "1.8V_DIG", "PS_MGTRAVTT",
               ref="FB0801")
    pg.passive("C", g(132), g(284), "10uF/10V", "Capacitor_SMD:C_0603_1608Metric", "PS_MGTRAVTT", "GND")
    pg.passive("C", g(144), g(284), "100nF/10V", C0402, "PS_MGTRAVTT", "GND")
    pg.flag("PS_MGTRAVTT", g(104), g(294))
    pg.tp(g(168), g(300), "TP0861", "PS_MGTRAVTT")
    # GTR refclk AC
    pg.box(g(168), g(170), g(318), g(210), "REFCLK0 ← GTR0（10 nF）；USB SS TX AC 100 nF")
    pg.passive("C", g(200), g(190), "10nF/25V", C0402, "REFCLK.GTR0_P", "GTR_REF0_P")
    pg.passive("C", g(220), g(190), "10nF/25V", C0402, "REFCLK.GTR0_N", "GTR_REF0_N")
    pg.passive("C", g(250), g(190), "100nF/10V", C0402, "USB_SS_TX_SOC_P", "USB_SS_TX_P")
    pg.passive("C", g(270), g(190), "100nF/10V", C0402, "USB_SS_TX_SOC_N", "USB_SS_TX_N")

    # ---- HD3SS3212 ----
    pg.box(g(168), g(216), g(318), g(320), "HD3SS3212：SEL←PLUG_FLIP；C=TX2/RX2，B=TX1/RX1")
    H = pg.part("pascal:HD3SS3212IRKSR", g(220), g(268), "U0801", "HD3SS3212IRKSR", FP_3212)
    pg.pins(H, {
        "6": "3.3V_DIG", "2": "GND", "9": "USB_C1.PLUG_FLIP",
        "3": "USB_SS_TX_P", "4": "USB_SS_TX_N",
        "7": "USB_SS_RX_P", "8": "USB_SS_RX_N",
        "1": None, "10": None,
        "5": "GND", "11": "GND", "20": "GND", "21": "GND",
        "19": "USB_C1.SSTX1_P", "18": "USB_C1.SSTX1_N",
        "17": "USB_C1.SSRX1_P", "16": "USB_C1.SSRX1_N",
        "15": "USB_C1.SSTX2_P", "14": "USB_C1.SSTX2_N",
        "13": "USB_C1.SSRX2_P", "12": "USB_C1.SSRX2_N",
    }, n=1, keep=("6", "2", "9", "3", "4", "7", "8", "19", "18", "17", "16", "15", "14", "13", "12",
                  "5", "11", "20", "21"))
    pg.passive("R", g(270), g(240), "10.0k", R0402, "3.3V_DIG", "USB_C1.PLUG_FLIP")
    pg.passive("C", g(290), g(240), "100nF/10V", C0402, "3.3V_DIG", "GND")

    # ---- TUSB1044 DNP island ----
    pg.box(g(14), g(310), g(160), g(400), "C2 TUSB1044 岛（DNP，可施工预留）")
    T = pg.part("pascal:TUSB1044RNQR", g(70), g(355), "U0802", "TUSB1044RNQR", FP_1044, dnp=True)
    # leave most NC; just power for island presence
    tt = {num: None for num, nm, _et, u, *_ in symgeom.pins("pascal:TUSB1044RNQR")}
    for num, nm, *_ in symgeom.pins("pascal:TUSB1044RNQR"):
        if nm == "VCC":
            tt[num] = "3.3V_DIG"
        elif nm == "GND":
            tt[num] = "GND"
    pg.pins(T, tt, n=1, keep=tuple(k for k, v in tt.items() if v))
    pg.text("C2 SS 未用；首板不贴", g(18), g(392), size=1.27)

    pg.decaps(g(14), g(406), g(318), [
        ("MGTAVCC", "10uF/6.3V", C0603, 1), ("MGTAVCC", "100nF/10V", C0402, 2),
        ("MGTAVTT", "10uF/6.3V", C0603, 1), ("MGTAVTT", "100nF/10V", C0402, 2),
        ("PS_MGTRAVCC", "10uF/6.3V", C0603, 1), ("PS_MGTRAVCC", "100nF/10V", C0402, 2),
        ("PS_MGTRAVTT", "4.7uF/10V", "Capacitor_SMD:C_0603_1608Metric", 1), ("PS_MGTRAVTT", "100nF/10V", C0402, 1),
    ], "GTH / GTR 电源球旁去耦（UG576 / UG583；MGTVCCAUX 并入 PS_MGTRAVTT）")
    return pg
