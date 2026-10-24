"""Page 09: ADRV9009 digital — units 2 (JESD/SYNC/CLK), 3 (SPI/GPIO/CTL), 4 (power).

RF 模拟口在 10 页。
"""
import symgeom
from pagekit import C0402, C0603, R0402, Page, g

RC_START = (1000, 1000)
FP_9009 = "pascal:ADI_BC-196-13_CSP-BGA-196_12x12mm_Layout14x14_P0.8mm_Pad0.3556mm_NSMD"
U = "pascal:ADRV9009BBCZ"

# unit4 pin name → rail（与 03 页子域一致）
PWR = {
    "VDDD1P3_DIG": "VDDD1P3_DIG",
    "VDDA1P3_BB": "VDDA1P3_BB",
    "VDDA1P3_RX_TX": "VDDA1P3_RX_TX",
    "VDDA1P3_DES": "VDDA1P3_DES",
    "VDDA1P3_SER": "VDDA1P3_SER",
    "VDDA1P3_RX_RF": "VDDA1P3_RX_RF",
    "VDDA1P3_RF_LO": "VDDA1P3_RF_LO",
    "VDDA1P3_RF_SYNTH": "VDDA1P3_RF_SYNTH",  # 合成器 / VCO 各脚独立 0 Ω 回 ANLG（UG-1295 p115）
    "VDDA1P3_CLOCK_SYNTH": "VDDA1P3_CLOCK_SYNTH",
    "VDDA1P3_AUX_SYNTH": "VDDA1P3_AUX_SYNTH",
    "VDDA1P3_RF_VCO_LDO": "VDDA1P3_RF_VCO_LDO",
    "VDDA1P3_CLOCK_VCO_LDO": "VDDA1P3_CLOCK_VCO_LDO",
    "VDDA1P3_AUX_VCO_LDO": "VDDA1P3_AUX_VCO_LDO",
    "VDDA1P1_RF_VCO": "VDDA1P1_RF_VCO",  # 片内 VCO LDO 输出，只挂 1 µF
    "VDDA1P1_CLOCK_VCO": "VDDA1P1_CLOCK_VCO",
    "VDDA1P1_AUX_VCO": "VDDA1P1_AUX_VCO",
    "VDDA1P8_TX": "1.8V_TX",
    "VDDA1P8_BB": "1.8V_BB",
    "VDDA_3P3": "VDDA_3P3",
    "VDD_INTERFACE": "VDD_INTERFACE",  # 1.8V_BB 经 FB0305；RF_EN 前为 0（io-interface-audit #12）
    "VSSA": "GND",
    "VSSD": "GND",
}


def draw(sheet, inst):
    pg = Page(sheet, inst, RC_START)
    pg.text("ADRV9009 数字：JESD SERDIN←TX / SERDOUT→RX；SYNC/SYSREF；SPI 与 AD9528 分片选；电源子域见 03。",
            g(16), g(16), size=1.5)

    # ---- unit 2 serdes ----
    pg.box(g(14), g(24), g(160), g(150), "U0901 单元2 — JESD / SYNC / DEV_CLK / SYSREF")
    U2 = pg.part(U, g(70), g(90), "U0901", "ADRV9009BBCZ", FP_9009, unit=2, label_side="t")
    t2 = {}
    for num, nm, _et, u, *_ in symgeom.pins(U):
        if u != 2:
            continue
        if nm.startswith("SERDIN") and nm.endswith("+"):
            i = nm[6:-1]  # SERDIN0+ → 0
            t2[num] = f"JESD.TX{i}_P"
        elif nm.startswith("SERDIN") and nm.endswith("-"):
            i = nm[6:-1]
            t2[num] = f"JESD.TX{i}_N"
        elif nm.startswith("SERDOUT") and nm.endswith("+"):
            i = nm[7:-1]
            t2[num] = f"JESD.RX{i}_P"
        elif nm.startswith("SERDOUT") and nm.endswith("-"):
            i = nm[7:-1]
            t2[num] = f"JESD.RX{i}_N"
        elif nm == "REF_CLK_IN+":
            t2[num] = "DEV_CLK_AC_P"
        elif nm == "REF_CLK_IN-":
            t2[num] = "DEV_CLK_AC_N"
        elif nm == "SYSREF_IN+":
            t2[num] = "DEVCLK.SYSREF_P"
        elif nm == "SYSREF_IN-":
            t2[num] = "DEVCLK.SYSREF_N"
        # pascal_pl_pins.csv: tx_sync/tx_sync_1 = SYNCOUT0/1 → FPGA；rx_sync/rx_os_sync = FPGA → SYNCIN0/1
        elif nm == "SYNCIN0+":
            t2[num] = "JSYNC.RX_SYNC_P"
        elif nm == "SYNCIN0-":
            t2[num] = "JSYNC.RX_SYNC_N"
        elif nm == "SYNCIN1+":
            t2[num] = "JSYNC.ORX_SYNC_P"
        elif nm == "SYNCIN1-":
            t2[num] = "JSYNC.ORX_SYNC_N"
        elif nm == "SYNCOUT0+":
            t2[num] = "JSYNC.TX_SYNC_P"
        elif nm == "SYNCOUT0-":
            t2[num] = "JSYNC.TX_SYNC_N"
        elif nm == "SYNCOUT1+":
            t2[num] = "JSYNC.TX_SYNC1_P"
        elif nm == "SYNCOUT1-":
            t2[num] = "JSYNC.TX_SYNC1_N"
        else:
            t2[num] = None
    pg.pins(U2, t2, n=1, keep=tuple(t2.keys()))
    # F06=PROBE：SYNCIN 近端探点（网表旁路；不改端接、不加 AC 耦）。布局须靠 U0901 SYNCIN 球。
    pg.text("F06 probe TP0962–65 → JSYNC.RX/ORX_SYNC (place near SYNCIN)", g(118), g(28), size=1.2)
    pg.tp(g(148), g(40), "TP0962", "JSYNC.RX_SYNC_P")
    pg.tp(g(148), g(48), "TP0963", "JSYNC.RX_SYNC_N")
    pg.tp(g(148), g(60), "TP0964", "JSYNC.ORX_SYNC_P")
    pg.tp(g(148), g(68), "TP0965", "JSYNC.ORX_SYNC_N")
    # DS Fig. 435：REF_CLK_IN± 交流耦合 + 100 Ω 端接，均靠近管脚
    pg.passive("C", g(124), g(134), "100nF/10V", C0402, "DEVCLK.DEV_CLK_P", "DEV_CLK_AC_P", horiz=True)
    pg.passive("C", g(124), g(142), "100nF/10V", C0402, "DEVCLK.DEV_CLK_N", "DEV_CLK_AC_N", horiz=True)
    pg.passive("R", g(148), g(138), "100 1%", R0402, "DEV_CLK_AC_P", "DEV_CLK_AC_N")

    # ---- unit 3 control ----
    pg.box(g(168), g(24), g(318), g(150), "U0901 单元3 — SPI / GPIO / ENABLE / RESET")
    U3 = pg.part(U, g(220), g(90), "U0901", "ADRV9009BBCZ", FP_9009, unit=3, label_side="t")
    t3 = {}
    for num, nm, _et, u, *_ in symgeom.pins(U):
        if u != 3:
            continue
        if nm == "SCLK":
            t3[num] = "ADRV_SPI.SCLK"
        elif nm == "SDIO":
            t3[num] = "ADRV_SPI.MOSI"
        elif nm == "SDO":
            t3[num] = "ADRV_SDO_1V8"
        elif nm == "~{CS}":
            t3[num] = "ADRV_SPI.CS_ADRV"
        elif nm == "~{RESET}":
            t3[num] = "ADRV_CTL.RESET_B"
        elif nm == "GP_INTERRUPT":
            t3[num] = "ADRV_CTL.GPINT"
        elif nm == "TEST":
            t3[num] = "ADRV_CTL.TEST"
        elif nm == "TX1_ENABLE":
            t3[num] = "ADRV_CTL.TX1_EN"
        elif nm == "TX2_ENABLE":
            t3[num] = "ADRV_CTL.TX2_EN"
        elif nm == "RX1_ENABLE":
            t3[num] = "ADRV_CTL.RX1_EN"
        elif nm == "RX2_ENABLE":
            t3[num] = "ADRV_CTL.RX2_EN"
        elif nm.startswith("GPIO_") and not nm.startswith("GPIO_3P3"):
            idx = int(nm.split("_")[1])
            t3[num] = f"ADRV_GPIO.GPIO{idx:02d}"
        else:
            t3[num] = None  # GPIO_3P3_* NC
    pg.pins(U3, t3, n=1, keep=tuple(t3.keys()))
    pg.passive("R", g(280), g(50), "10.0k", R0402, "VDD_INTERFACE", "ADRV_SPI.CS_ADRV")
    pg.tp(g(300), g(70), "TP0961", "ADRV_CTL.RESET_B")
    # 与 AD9528 共用 MISO：同 ADRV9009-W/PCBZ，各自经三态缓冲，CS 有效才驱动
    Bf = pg.part("74xGxx:74LVC1G125", g(280), g(118), "U0902", "74LVC1G125GW,125",
                 "pascal:Nexperia_SOT353-1_TSSOP-5_SC-88A", dy=7.62)
    # OE label stands next to the VCC rail name: start it above that text
    pg.conn(Bf, "1", "ADRV_SPI.CS_ADRV", 6)
    pg.pins(Bf, {"2": "ADRV_SDO_1V8", "4": "ADRV_SPI.MISO",
                 "5": "VDD_INTERFACE", "3": "GND"}, n=1, keep=("2", "4", "5"))
    pg.passive("C", g(304), g(110), "100nF/10V", C0402, "VDD_INTERFACE", "GND")
    pg.text("GPIO_3P3_x 未用：悬空，固件设为输出低（DS 引脚表）", g(172), g(146), size=1.27)

    # ---- unit 4 power ----
    pg.box(g(14), g(160), g(200), g(280), "U0901 单元4 — 电源 / 地")
    U4 = pg.part(U, g(90), g(220), "U0901", "ADRV9009BBCZ", FP_9009, unit=4, label_side="t")
    t4 = {}
    for num, nm, _et, u, *_ in symgeom.pins(U):
        if u == 4:
            t4[num] = PWR.get(nm)
    pg.pins(U4, t4, n=1, keep=tuple(t4.keys()))
    # decoupling sketch
    pg.box(g(210), g(160), g(318), g(280), "去耦示意（0402；PCB 扇出补全）")
    rails = ["VDDD1P3_DIG", "VDDA1P3_BB", "VDDA1P3_SER", "VDDA1P3_DES",
             "1.8V_TX", "1.8V_BB", "VDDA_3P3", "VDD_INTERFACE"]
    for i, rail in enumerate(rails):
        pg.passive("C", g(224 + (i % 4) * 22), g(180 + (i // 4) * 28), "100nF/10V", C0402, rail, "GND")
    pg.passive("C", g(224), g(250), "4.7uF/10V", C0603, "VDDD1P3_DIG", "GND")
    pg.passive("C", g(250), g(250), "4.7uF/10V", C0603, "1.8V_BB", "GND")
    for i, vco in enumerate(("VDDA1P1_RF_VCO", "VDDA1P1_CLOCK_VCO", "VDDA1P1_AUX_VCO")):
        pg.passive("C", g(276), g(232 + i * 18), "1uF/10V", C0402, vco, "GND")

    # 1.3 V 子域：每球 100 nF + 每域 1 µF（框架 §7.1）；ANLG 汇流点加 10 µF
    pg.box(g(14), g(290), g(318), g(378), "1.3 V 子域去耦（每球 100 nF + 每域 1 µF）")
    row1a = [("VDDA1P3_RF_SYNTH", "100nF/10V", C0402), ("VDDA1P3_RF_SYNTH", "1uF/10V", C0402),
             ("VDDA1P3_CLOCK_SYNTH", "100nF/10V", C0402), ("VDDA1P3_CLOCK_SYNTH", "1uF/10V", C0402),
             ("VDDA1P3_AUX_SYNTH", "100nF/10V", C0402), ("VDDA1P3_AUX_SYNTH", "1uF/10V", C0402),
             ("VDDA1P3_ANLG", "10uF/10V", C0603)]
    row1b = [("VDDA1P3_RF_VCO_LDO", "100nF/10V", C0402)] * 2 + [
        ("VDDA1P3_RF_VCO_LDO", "1uF/10V", C0402),
        ("VDDA1P3_CLOCK_VCO_LDO", "100nF/10V", C0402), ("VDDA1P3_CLOCK_VCO_LDO", "1uF/10V", C0402),
        ("VDDA1P3_AUX_VCO_LDO", "100nF/10V", C0402), ("VDDA1P3_AUX_VCO_LDO", "1uF/10V", C0402)]
    row2 = [("VDDA1P3_RX_RF", "100nF/10V", C0402), ("VDDA1P3_RX_RF", "1uF/10V", C0402),
            ("VDDA1P3_RX_TX", "100nF/10V", C0402), ("VDDA1P3_RX_TX", "1uF/10V", C0402),
            ("VDDA1P3_RF_LO", "100nF/10V", C0402), ("VDDA1P3_RF_LO", "1uF/10V", C0402),
            ("VDDA1P3_BB", "1uF/10V", C0402),
            ("VDDA1P3_SER", "100nF/10V", C0402), ("VDDA1P3_SER", "1uF/10V", C0402),
            ("VDDA1P3_DES", "100nF/10V", C0402), ("VDDA1P3_DES", "1uF/10V", C0402),
            ("VDDD1P3_DIG", "100nF/10V", C0402)]
    for r, row in enumerate((row1a, row1b, row2)):
        for i, (rail, v, fp) in enumerate(row):
            pg.passive("C", g(26 + 24 * i), g(312 + 26 * r), v, fp, rail, "GND")
    return pg
