"""Page 05b: MPSoC PL IO — XAZU4EV units 1–5 (HP 64/65/66, HD 43+44 / 45+46).

Ball → net from hardware/pinout/pascal_pl_pins.csv. Bank 224 (GTH) is page 08.
"""
import csv
from pathlib import Path

import symgeom
from pagekit import C0402, R0402, Page, g

RC_START = (600, 600)
FP_XAZU = "pascal:Xilinx_SFVC784_23x23mm_Layout28x28_P0.8mm_Pad0.4mm_NSMD"
U_SOC = "pascal:XAZU4EV-1SFVC784Q"
CSV = Path(__file__).resolve().parents[3] / "pinout" / "pascal_pl_pins.csv"

# bank → symbol unit (gen_pascal_lib order)
BANK_UNIT = {"64": 1, "65": 2, "66": 3, "43": 4, "44": 4, "45": 5, "46": 5}
BANK_VCCO = {
    "64": "1.8V_DIG", "65": "1.8V_DIG", "66": "1.8V_DIG",
    "43": "VCCO_HD_3V3", "44": "VCCO_HD_3V3",
    "45": "VCCO_HD_3V3", "46": "VCCO_HD_3V3",
}


def hier(port: str) -> str:
    p = port.lower()
    if p.startswith("adrv9009_sysref"):
        return "REFCLK.FSYSREF_" + ("P" if p.endswith("_p") else "N")
    if p.startswith("tx_sync_1"):
        return "JSYNC.TX_SYNC1_" + ("P" if p.endswith("_p") else "N")
    if p.startswith("tx_sync"):
        return "JSYNC.TX_SYNC_" + ("P" if p.endswith("_p") else "N")
    if p.startswith("rx_os_sync"):
        return "JSYNC.ORX_SYNC_" + ("P" if p.endswith("_p") else "N")
    if p.startswith("rx_sync"):
        return "JSYNC.RX_SYNC_" + ("P" if p.endswith("_p") else "N")
    if p == "spi_clk":
        return "ADRV_SPI.SCLK"
    if p == "spi_mosi":
        return "ADRV_SPI.MOSI"
    if p == "spi_miso":
        return "ADRV_SPI.MISO"
    if p == "spi_csn_adrv9009":
        return "ADRV_SPI.CS_ADRV"
    if p == "spi_csn_ad9528":
        return "ADRV_SPI.CS_9528"
    if p.startswith("ad9528_"):
        return "CLK_CTL.AD9528_" + p[7:].upper()
    if p.startswith("adrv9009_gpio_"):
        return "ADRV_GPIO.GPIO" + p.split("_")[-1]
    if p.startswith("adrv9009_"):
        rest = p[len("adrv9009_"):]
        m = {
            "reset_b": "RESET_B", "gpint": "GPINT", "test": "TEST",
            "tx1_enable": "TX1_EN", "tx2_enable": "TX2_EN",
            "rx1_enable": "RX1_EN", "rx2_enable": "RX2_EN",
        }
        return "ADRV_CTL." + m.get(rest, rest.upper())
    if p == "rf_en":
        return "PWRCTL.RF_EN"
    if p.startswith("pwr_status"):
        return None  # HD 备用，不接 PG
    if p in ("mdio_mdc",):
        return "RGMII.MDC"
    if p in ("mdio_mdio",):
        return "RGMII.MDIO"
    if p == "gnss_reset_drv":
        return "GNSS.RESET_N"
    if p == "gnss_safeboot_drv":
        return "GNSS.SAFEBOOT_N"
    if p == "gnss_ant_off_drv":
        return "GNSS.ANT_OFF"
    if p == "gnss_timepulse":
        return "GNSS_PPS"
    if p == "gnss_timepulse2":
        return "GNSS.TIMEPULSE2"
    if p.startswith("gnss_"):
        return "GNSS." + p[5:].upper()
    if p in ("gnss_pps", "pps"):
        return "GNSS_PPS"
    if p.startswith("lcd_"):
        key = p[4:].upper()
        aliases = {"CS": "CSN", "RST": "RESET_N", "RESET": "RESET_N"}
        return "LCD." + aliases.get(key, key)
    if p.startswith("imu_"):
        return "IMU." + p[4:].upper()
    if "led" in p:
        return "HMI_IO.LED_DIN"
    if p.startswith("rgmii_"):
        return "RGMII." + p[6:].upper()
    if p.startswith("df40_b66_"):
        return "B2B_HP66." + p.split("_")[-1].upper()
    if p.startswith("df40_b45_"):
        return "B2B_HD45." + p.split("_")[-1].upper()
    if p.startswith("df40_b46_"):
        return "B2B_HD46." + p.split("_")[-1].upper()
    if p.startswith("adc_"):
        return "ADC_SPI." + p[4:].upper()
    if p.startswith("ad9545_m"):
        return "CLK_CTL.AD9545_" + p.split("_")[-1].upper()
    return port.upper()


def load_csv():
    rows = []
    with CSV.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["bank"] == "224":
                continue  # GTH → page 08
            rows.append(r)
    return rows


def draw(sheet, inst):
    pg = Page(sheet, inst, RC_START)
    rows = load_csv()
    pg.text("PL IO：按 pascal_pl_pins.csv。HP 64/65/66 = 1.8V_DIG；HD 44/45/46 = VCCO_HD_3V3。GTH 在 08 页。",
            g(16), g(16), size=1.5)
    pg.text("RF_EN = W12（bank 44）。9009 / AD9528 控制在 bank 65；屏 bank 64；RGMII+B2B bank 66。",
            g(16), g(19), size=1.5)

    # ball → net for IO (None = NC / 备用)
    ball_net = {r["ball"]: hier(r["port"]) for r in rows}

    # five units — pitch 130×120，避免框与电阻区重叠
    placements = [
        (1, "64", g(70), g(85), "单元1 HP64"),
        (2, "65", g(210), g(85), "单元2 HP65"),
        (3, "66", g(70), g(210), "单元3 HP66"),
        (4, "43/44", g(210), g(210), "单元4 HD43+44"),
        (5, "45/46", g(70), g(335), "单元5 HD45+46"),
    ]

    for unit, _banks, x, y, title in placements:
        pg.box(x - g(52), y - g(52), x + g(58), y + g(58), title)
        U = pg.part(U_SOC, x, y, "U0501", "XAZU4EV-1SFVC784Q", FP_XAZU, unit=unit, label_side="t")
        tbl = {}
        for num, nm, _et, u, *_ in symgeom.pins(U_SOC):
            if u != unit:
                continue
            if num in ball_net:
                tbl[num] = ball_net[num]
            elif nm.startswith("VCCO"):
                bank = nm.split("_")[-1]
                tbl[num] = BANK_VCCO.get(bank, "1.8V_DIG")
            elif nm.startswith("VREF"):
                tbl[num] = "1.8V_DIG" if unit <= 3 else "VCCO_HD_3V3"
            else:
                tbl[num] = None  # unused IO NC
        pg.pins(U, tbl, n=1, keep=tuple(tbl.keys()))

    # bank 65 / 64 上下拉（CSV note）；放在单元 4 右侧，躲开单元 5
    pg.box(g(200), g(300), g(330), g(390), "PL 上下拉（CSV note）")
    pg.passive("R", g(220), g(316), "10.0k", R0402, "ADRV_SPI.CS_ADRV", "1.8V_DIG")
    pg.passive("R", g(240), g(316), "10.0k", R0402, "ADRV_SPI.CS_9528", "1.8V_DIG")
    pg.passive("R", g(260), g(316), "10.0k", R0402, "ADRV_SPI.MISO", "GND")
    pg.passive("R", g(280), g(316), "10.0k", R0402, "CLK_CTL.AD9528_RESET_B", "GND")
    pg.passive("R", g(300), g(316), "10.0k", R0402, "CLK_CTL.AD9528_SYSREF_REQ", "GND")
    pg.passive("R", g(220), g(332), "10.0k", R0402, "ADRV_CTL.RESET_B", "GND")
    pg.passive("R", g(240), g(332), "10.0k", R0402, "ADRV_CTL.TEST", "GND")
    for net, x in (("ADRV_CTL.TX1_EN", g(260)), ("ADRV_CTL.TX2_EN", g(280)),
                   ("ADRV_CTL.RX1_EN", g(300)), ("ADRV_CTL.RX2_EN", g(220))):
        pg.passive("R", x, g(348), "10.0k", R0402, net, "GND")
    for i, net in enumerate(("CLK_CTL.AD9545_M0", "CLK_CTL.AD9545_M1",
                             "CLK_CTL.AD9545_M2", "CLK_CTL.AD9545_M3")):
        pg.passive("R", g(240 + 20 * i), g(364), "100k", R0402, net, "GND")
    pg.passive("R", g(220), g(380), "10.0k", R0402, "HMI_IO.LED_DIN", "GND")
    pg.passive("C", g(310), g(380), "100nF/10V", C0402, "1.8V_DIG", "GND")
    return pg
