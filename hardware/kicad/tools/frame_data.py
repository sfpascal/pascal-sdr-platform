"""Pascal SDR main board: module / page hierarchy and inter-module interface contract.

Sources: docs/specs/power-sequence-2026-10-07.md, ps-mio-plan-2026-10-07.md,
pl-bank-plan-2026-10-07.md, hardware/pinout/pascal_pl_pins.csv, supervisor-mcu-2026-10-08.md,
io-interface-audit-2026-10-08.md, usb-ulpi-ss-protect-2026-09-24.md.
"""

ROOT_UUID = "69c972df-5c66-45a5-9c95-f5e6be31673d"

# key, sheet name, file, page no., title, parts / notes (Chinese text on the page)
PAGES = {
    "01": ("01_power_entry", "01_power_entry.kicad_sch", "01 Type-C / PD / 口级 ESD", [
        "Type-C ×2 FIT UT12113-1240H-7H + TPS25730D ×2（PD 9–15 V）+ TPD2S300 / TPD2E2U06 口级 ESD",
        "C1 SS 口 ESD TPD4E02B04；PMEG4030ER ×2；VIN 节点 TVS2200 + 8 × GRM32ER71H106KA12L",
    ]),
    "01b": ("01b_vin_efuse", "01b_vin_efuse.kicad_sch", "01b Nano-Fit / eFuse / 常电 / 开关机", [
        "Nano-Fit 105314 测试口 Option A：LTC4368IMS-2 + LM74700QDBVRQ1 + SQJQ900E + WSL2726 + SMAJ24CA + BZT52C15",
        "eFuse TPS259474L（SYS，ILM，PGTH 523k/100k → SYS_PG）",
        "常电：TPS70933 → 3.3V_ALWAYS；TPS70918 → 1V8_AON；STM6601CM2DDM6F 按键开关机",
    ]),
    "01c": ("01c_supervisor_mcu", "01c_supervisor_mcu.kicad_sch", "01c 监管 MCU", [
        "监管 MCU STM32G071EBY6TR（WLCSP-25）+ TC2030 SWD；球位见 supervisor-mcu §3",
        "D0115 APHB1608CGKSURKC 红 / 绿双色灯（LED_Dual_KAKA，阳极 3.3V_ALWAYS，阴极各串电阻到 PA0 / PA2）；PA14 SWCLK 启动后复用 USART2_TX（supervisor-mcu §3.1）",
    ]),
    "02": ("02_power_digital", "02_power_digital.kicad_sch", "02 数字中间轨 TPS65400", [
        "TPS65400QRGZRQ1：SW1 5V_DIG / SW2 1.1V / SW3 1.8V_DIG / SW4 3.3V_DIG，400 kHz（ROSC 475 kΩ）",
        "CE ← SYS_PG；ENSW1 悬空；ENSW3 ← PG#7 ∧ PG#4；ENSW2 / ENSW4 ← 1.8V_DIG 分压",
        "电感：SW1/SW2 IHLP2525CZER6R8M01 6.8 µH；SW3/SW4 74438357100 10 µH",
        "输出：5V_DIG 3×22 µF 1210 + T520B227M006ATE025；1.1 V / 1.8V_DIG 各 2×100 µF；3.3V_DIG 2×22 µF",
        "PG_PU = 5V_DIG × 2.00k / 3.01k ≈ 3.0 V；BLM18KG471SN1D → 5V_BIAS",
    ]),
    "02b": ("02b_power_core", "02b_power_core.kicad_sch", "02b 核电 / GTH / 监测", [
        "MPM3860GQW-Z → VCCINT 0.85 V（10.0k / 24.0k）+ 2R5TPE220MLB",
        "TPS82085SILR ×7：#6 PSINTLP / #5 PSINTFP / #7 INT_IO+BRAM / #1 VCU / #2 MGTAVCC / #3 MGTAVTT / #4 PS_MGTRAVCC",
        "TPS72012 → VCC_PSPLL 1.2 V（IN 1.8V_DIG，BIAS 5V_DIG）；TPS22918 → VCCO_HD_3V3（ON ← 1.8V_DIG）",
        "ADS7953-Q1 + REF3425IDBVR 轨监测，通道表 power-architecture §4；ILM → ch15",
        "EN / PG 链按 power-sequence §3（PG 上拉到 PG_PU）",
    ]),
    "03": ("03_power_rf_clk", "03_power_rf_clk.kicad_sch", "03 射频 / 时钟电源", [
        "TPS62916QRPYRQ1 → 1P3_RF（1 MHz）→ FB → VDDD1P3_DIG（9009 数字独占）",
        "TPS62913RPUR ×4：2V5_PRE / 3V6_PRE / 3V3_SSD（EN = SSD_PWR_EN）/ 1V65_PRE（EN = RF_EN）",
        "ADP1763ACPZ-1.3-R7：1V65_PRE → FB → VDDA1P3_ANLG，再经 0 Ω / FBMJ2125 分 12 个 9009 模拟 1.3 V 子域（合成器 / VCO 各脚独立）",
        "ADM7154ACPZ-1.8-R7 ×2：1.8V_TX / 1.8V_BB（VIN 2V5_PRE）；1.8V_BB → BLM18KG → VDD_INTERFACE",
        "NCV59744MNADJTBG ×4：1.8V_AD9545（VBIAS 3V6_PRE）；3P3V_CLK1 / 3P3V_VCXO / 3P3V_OCXO（VBIAS 5V_BIAS）",
        "RF_EN → TPS62916 + TPS62913#4 EN（100k 下拉）；OCXO_EN → 3P3V_OCXO EN（4.7k 下拉）",
        "21 路反馈电阻画时按手册公式算，回填 power-budget §6",
    ]),
    "04": ("04_clocks", "04_clocks.kicad_sch", "04 时钟", [
        "ROM1490X OCXO 38.88 MHz → 衰减 → AD9545 XOA",
        "AD9545 I²C 0x4A（M4↑/M5↓/M6↑）；铷钟 10 MHz 单端 AC→REFA；REFB←GNSS_PPS 1.00k/1.21k",
        "AD9528 + CVHD-950X-122.880；OUT0=DEV_CLK、OUT5=SYSREF、OUT6=FSYSREF、OUT12=GTH0、OUT13 NC",
        "SPI 电平转换 SN74AXC4T774RSVR ×2 + 74LVC1G125GW（SDO 合并到共享 MISO）",
        "9FGV0241 + S3225000081040 25 MHz：DIF0 → GTR0，DIF1 → M.2 REFCLK",
        "OT201633.3333MJBA4SL（2016）→ PS_REF_CLK",
    ]),
    "05": ("05_mpsoc_power_cfg", "05_mpsoc_power_cfg.kicad_sch", "05 MPSoC 电源球 / 配置", [
        "XAZU4EV 单元 15（核心电源 / GND）、单元 9（bank 503 配置）",
        "去耦照 UG583 表；0402 一律（passive-cap-policy）",
        "TPS3808G01DBVR → PS_POR_B（SENSE 140k/100k 监测 1.1V，MR ← POR_MR_N）",
        "PS_MODE0–3：4.7k 电阻默认 QSPI32（0010），MCU 覆盖（CVS-04TB 拨码已取消，supervisor-mcu §4）；复位键 RST_KEY_N 经 RC → PS_SRST_B",
        "TC2050-IDC-NL：PS JTAG + UART0",
    ]),
    "05b": ("05b_mpsoc_pl_io", "05b_mpsoc_pl_io.kicad_sch", "05b MPSoC PL IO bank", [
        "XAZU4EV 单元 1–3（HP 64/65/66）、单元 4–5（HD 43+44、45+46）",
        "逐球按 hardware/pinout/pascal_pl_pins.csv（Vivado DRC 0 违例）",
        "RF_EN = W12（IO_L11P_AD9P_44，原 pwr_status0，10-09 用户确认），板上 100k 下拉在 03 页",
        "pwr_status1–7 不接 PG 网络，保留为 HD 3.3 V 备用（io-interface-audit §3 #4）",
        "RF_EN 前 9009 相关输出驱动低或三态（pl-bank-plan §5）",
    ]),
    "06": ("06_ps_mio", "06_ps_mio.kicad_sch", "06 PS MIO", [
        "XAZU4EV 单元 6–8（MIO bank 500/501/502）",
        "QSPI ×2 MT25QU01GBBB8E12-0AUT（双并联）",
        "microSD DM3AT + NXS0506GU + TPS2116 + TPS22918（SD 3.0）",
        "USB3320C-EZK-TR + 24 MHz OT322524MJBA4SL；ID 接 VDD33；VBUS 10k + 5.6 V 稳压管",
        "SD CLK/CMD/DATA 保留 0 Ω 调试位；ULPI DATA/STP 在 MPSoC 端各串 30 Ω；I2C0 2.2k 上拉",
    ]),
    "07": ("07_lpddr4", "07_lpddr4.kicad_sch", "07 LPDDR4", [
        "D9WRW MT53D512M32D2DS-053 AUT:D ×32 单 rank",
        "XAZU4EV 单元 10–12（bank 504）；参考 te0820-xazu4ev-lpddr4-reference",
    ]),
    "08": ("08_gth_gtr", "08_gth_gtr.kicad_sch", "08 GTH / GTR", [
        "XAZU4EV 单元 13（GTH 224）：JESD 收发各 4 lane，TX AC 电容，MGTREFCLK0/1",
        "XAZU4EV 单元 14（PS-GTR 505）：lane0/1 → M.2 PCIe Gen2 ×2，lane2 → USB3（HD3SS3212），lane3 → B2B J1302",
        "HD3SS3212IRKSR：SEL ← PLUG_FLIP（10k 上拉 3.3V_DIG），C 口 = TX2/RX2，B 口 = TX1/RX1",
        "C2 TUSB1044RNQR 岛（DNP，可施工预留）",
        "PS_MGTREFCLK AC 电容 10 nF",
    ]),
    "09": ("09_adrv9009_digital", "09_adrv9009_digital.kicad_sch", "09 ADRV9009 数字", [
        "ADRV9009BBCZ 数字单元 + 电源 / 地单元；7 条 1.3 V 子域 + 1.8 V / 3.3 V",
        "SPI（与 AD9528 分片选）、RESET_B、GPINT、TX/RX_ENABLE、GPIO0–18",
        "SERDIN A–D ← JESD.TX0–3，SERDOUT A–D → JESD.RX0–3；SYNC LVDS",
        "spi_csn_adrv9009 上拉接 VDD_INTERFACE 所在轨（io-interface-audit §3 #12）",
    ]),
    "10": ("10_adrv9009_rf", "10_adrv9009_rf.kicad_sch", "10 ADRV9009 射频", [
        "TCM1-83X+ 巴伦 ×6（pin2=GND，pin1/6=NC）；TX 每路本地 10 µF；ORx 差分侧 AC 100 pF 全装（与 TX/RX 同策）",
        "GPPO-JHD12 射频座 ×7（短边；JL-SSMP-JHD02B 同外形二供）；ORx 巴伦/匹配/座 首板全装",
        "天线频段待用户（不影响原理图）",
    ]),
    "11": ("11_gnss", "11_gnss.kicad_sch", "11 GNSS / 铷钟口", [
        "ZED-F9P + LP5907MFX-3.0；天线偏置 / SAW 位；UART1 1.8↔3.0 V 转换（带 Ioff）",
        "SN74LVC2G17DCKR PPS 缓冲（3.3 V）→ GNSS_PPS（HD 44 + AD9545）",
        "铷钟 10 MHz 输入 GPPO-JHD12 J1102（对边）→ RB_10M（衰减与巴伦在 04 页）",
    ]),
    "12": ("12_hmi", "12_hmi.kicad_sch", "12 人机 / 传感", [
        "AMOLED 33FXZT-SM1-GAN-TF + SGM3833BYTQ16G（P-FET 负载开关）；QSPI 脚位见 amoled-power-sgm3833 §3.1",
        "按键 SKRTLAE010 ×3（电源 / 用户 / 复位）+ TPD1E10B06 ×3",
        "SK6805-1515 + SN74LVC1T45DBVR；风扇 ACES 50207-00471-001 + TPS22918（ON ← SYS_PG）+ Si2302CDS + TPD1E10B06 ×2",
        "TMP1075 ×3、SHT40-AD1F、ISM330DHCX（SPI）、LIS2MDL（DNP）",
        "RV-3028-C7 + ML414H IV01E（330 Ω 限流、VDD/VBACKUP 局部去耦）+ TPS70930 + PCA9306DCUR",
    ]),
    "13": ("13_storage_m2", "13_storage_m2.kicad_sch", "13 存储 / M.2 / B2B", [
        "M.2 2230 M-key TE 1-2199230-5（3V3_SSD），PERST# ≥ 100 ms",
        "扩展 B2B Hirose FX23L-60S-0.5SV ×2（J1301 / J1302），精确脚号画时排（connectors-fpc-b2b-fan §2.1）",
        "B2B_* 总线名沿用逐球表 df40_* 端口（DF40 已换 FX23L）",
    ]),
    "14": ("14_mechanical", "14_mechanical.kicad_sch", "14 机械", [
        "安装孔、屏蔽罩焊盘、测试点、基准点",
        "板框 95–105 mm 近正方形；壳体 RF 口坐标待用户（不影响原理图）",
    ]),
}

# key, sheet name, file, page no., title, pages, description
MODULES = [
    ("PWR", "M1_POWER", "M1_power.kicad_sch", "M1", "M1 电源 Power", ["01", "01b", "01c", "02", "02b", "03"],
     "VIN 9–15 V（Type-C PD ×2 / Nano-Fit）→ eFuse → 数字 / 射频 / 时钟电源；监管 MCU"),
    ("CLK", "M2_CLOCK", "M2_clock.kicad_sch", "M2", "M2 时钟 Clock", ["04"],
     "OCXO + AD9545 外参考，AD9528 + VCXO 主时钟，9FGV0241 GTR 参考，PS_REF_CLK"),
    ("SOC", "M3_MPSOC", "M3_mpsoc.kicad_sch", "M3", "M3 MPSoC XAZU4EV", ["05", "05b", "06", "07", "08"],
     "XAZU4EV-1SFVC784Q：电源 / 配置、PL IO、PS MIO、LPDDR4、GTH / GTR"),
    ("RF", "M4_RF", "M4_rf.kicad_sch", "M4", "M4 射频 ADRV9009", ["09", "10"],
     "ADRV9009BBCZ 数字接口与射频前端"),
    ("PER", "M5_PERIPH", "M5_periph.kicad_sch", "M5", "M5 外设 Peripherals", ["11", "12", "13"],
     "GNSS / 铷钟口、人机与传感、M.2 与扩展 B2B"),
    ("MECH", "M6_MECH", "M6_mech.kicad_sch", "M6", "M6 机械 Mechanical", ["14"],
     "安装孔、屏蔽罩、测试点"),
]


def pairs(prefix, n, start=0):
    out = []
    for i in range(start, start + n):
        out += [f"{prefix}{i}_P", f"{prefix}{i}_N"]
    return out


def lpairs(nums):
    out = []
    for i in nums:
        out += [f"L{i}P", f"L{i}N"]
    return out


# name -> (members or None for single net, {page: shape})
# shape is the hierarchical label shape on that page: input / output / bidirectional / passive
BUSES = {
    "I2C0": (["SCL", "SDA"], {"06": "bidirectional", "01c": "bidirectional", "04": "bidirectional", "12": "bidirectional"}),
    "PWRCTL": (["PSHOLD", "PB_INT_N", "MCU_INT", "POR_MR_N", "SSD_PWR_EN", "OCXO_EN", "RF_EN",
                "PS_MODE0", "PS_MODE1", "PS_MODE2", "PS_MODE3"],
               {"01b": "bidirectional", "01c": "bidirectional", "03": "input", "05": "bidirectional",
                "05b": "output", "06": "bidirectional"}),
    "PD_I2C": (["C1_SCL", "C1_SDA", "C2_SCL", "C2_SDA"], {"01": "bidirectional", "01c": "bidirectional"}),
    "EN_SYS_N": (None, {"01b": "input", "01c": "output"}),
    "ADC_SPI": (["CSN", "SCLK", "SDI", "SDO"], {"02b": "bidirectional", "05b": "bidirectional"}),
    "USB_C1": (["DP", "DN", "VBUS", "SSTX1_P", "SSTX1_N", "SSRX1_P", "SSRX1_N",
                "SSTX2_P", "SSTX2_N", "SSRX2_P", "SSRX2_N", "PLUG_FLIP"],
               {"01": "bidirectional", "06": "bidirectional", "08": "bidirectional"}),
    "SUPV": (["FAN_PWM", "FAN_TACH", "PWR_KEY"], {"01b": "input", "01c": "bidirectional", "12": "bidirectional"}),
    "ADRV_SPI": (["SCLK", "MOSI", "MISO", "CS_ADRV", "CS_9528"],
                 {"05b": "bidirectional", "09": "bidirectional", "04": "bidirectional"}),
    "CLK_CTL": (["AD9528_RESET_B", "AD9528_SYSREF_REQ", "AD9528_STATUS0", "AD9528_STATUS1",
                 "AD9545_M0", "AD9545_M1", "AD9545_M2", "AD9545_M3"],
                {"05b": "bidirectional", "04": "bidirectional"}),
    "REFCLK": (["GTH0_P", "GTH0_N", "GTH1_P", "GTH1_N", "FSYSREF_P", "FSYSREF_N", "PS_REF_CLK", "GTR0_P", "GTR0_N"],
               {"04": "output", "08": "input", "05b": "input", "05": "input"}),
    "DEVCLK": (["DEV_CLK_P", "DEV_CLK_N", "SYSREF_P", "SYSREF_N"], {"04": "output", "09": "input"}),
    "JESD": (pairs("TX", 4) + pairs("RX", 4), {"08": "bidirectional", "09": "bidirectional"}),
    "JSYNC": (["TX_SYNC_P", "TX_SYNC_N", "TX_SYNC1_P", "TX_SYNC1_N", "RX_SYNC_P", "RX_SYNC_N", "ORX_SYNC_P", "ORX_SYNC_N"],
              {"05b": "bidirectional", "09": "bidirectional"}),
    "ADRV_CTL": (["RESET_B", "GPINT", "TEST", "TX1_EN", "TX2_EN", "RX1_EN", "RX2_EN"],
                 {"05b": "bidirectional", "09": "bidirectional"}),
    "ADRV_GPIO": ([f"GPIO{i:02d}" for i in range(19)], {"05b": "bidirectional", "09": "bidirectional"}),
    "UART0": (["TX", "RX"], {"05": "bidirectional", "06": "bidirectional"}),
    "GNSS": (["UART_TX", "UART_RX", "RESET_N", "SAFEBOOT_N", "TIMEPULSE2"],
             {"06": "bidirectional", "05b": "bidirectional", "11": "bidirectional"}),
    "GNSS_PPS": (None, {"11": "output", "04": "input", "05b": "input"}),
    "RB_10M": (None, {"11": "output", "04": "input"}),
    "LCD": (["SCLK", "CSN", "D0", "D1", "D2", "D3", "RESET_N", "TE", "SWIRE", "OL_EN"],
            {"05b": "bidirectional", "12": "bidirectional"}),
    "IMU": (["CSN", "SCK", "SDI", "SDO", "INT1", "INT2"], {"05b": "bidirectional", "12": "bidirectional"}),
    "HMI_IO": (["LED_DIN", "USER_KEY_N", "RST_KEY_N", "TEMP_ALERT_N", "RTC_INT_N"],
               {"12": "bidirectional", "05b": "bidirectional", "06": "bidirectional", "05": "bidirectional"}),
    "PCIE": (pairs("TX", 2) + pairs("RX", 2), {"08": "bidirectional", "13": "bidirectional"}),
    "M2": (["PERST_N", "REFCLK_P", "REFCLK_N", "REFCLK_OE_N"],
           {"06": "bidirectional", "04": "bidirectional", "13": "bidirectional"}),
    "B2B_HP66": (lpairs(list(range(1, 13)) + [16, 17]), {"05b": "bidirectional", "13": "bidirectional"}),
    "B2B_HD45": (lpairs(range(1, 13)), {"05b": "bidirectional", "13": "bidirectional"}),
    "B2B_HD46": (lpairs(range(1, 7)), {"05b": "bidirectional", "13": "bidirectional"}),
    "RGMII": (["RXC", "RX_CTL", "RXD0", "RXD1", "RXD2", "RXD3", "TXC", "TX_CTL", "TXD0", "TXD1", "TXD2", "TXD3",
               "MDC", "MDIO"], {"05b": "bidirectional", "13": "bidirectional"}),
    "GTR3": (["TX_P", "TX_N", "RX_P", "RX_N", "REFCLK_P", "REFCLK_N"], {"08": "bidirectional", "13": "bidirectional"}),
    "SYS_PG": (None, {"01b": "output", "02": "input", "03": "input", "12": "input"}),
    "ILM": (None, {"01b": "output", "02b": "input"}),
    "PG_CORE": (["ENSW3"], {"02": "input", "02b": "output"}),
}

# Which members each page actually uses (for the note next to the label); default = all members.
USES = {
    ("PWRCTL", "01b"): ["PSHOLD", "PB_INT_N"],
    ("PWRCTL", "01c"): ["MCU_INT", "POR_MR_N", "PS_MODE0", "PS_MODE1", "PS_MODE2", "PS_MODE3"],
    ("SUPV", "01b"): ["PWR_KEY"],
    ("PWRCTL", "03"): ["SSD_PWR_EN", "OCXO_EN", "RF_EN"],
    ("PWRCTL", "05"): ["POR_MR_N", "PS_MODE0", "PS_MODE1", "PS_MODE2", "PS_MODE3"],
    ("PWRCTL", "05b"): ["RF_EN"],
    ("PWRCTL", "06"): ["PSHOLD", "PB_INT_N", "MCU_INT", "SSD_PWR_EN", "OCXO_EN"],
    ("USB_C1", "06"): ["DP", "DN", "VBUS"],
    ("USB_C1", "08"): ["SSTX1_P", "SSTX1_N", "SSRX1_P", "SSRX1_N", "SSTX2_P", "SSTX2_N", "SSRX2_P", "SSRX2_N", "PLUG_FLIP"],
    ("ADRV_SPI", "09"): ["SCLK", "MOSI", "MISO", "CS_ADRV"],
    ("ADRV_SPI", "04"): ["SCLK", "MOSI", "MISO", "CS_9528"],
    ("REFCLK", "08"): ["GTH0_P", "GTH0_N", "GTH1_P", "GTH1_N", "GTR0_P", "GTR0_N"],
    ("REFCLK", "05b"): ["FSYSREF_P", "FSYSREF_N"],
    ("REFCLK", "05"): ["PS_REF_CLK"],
    ("GNSS", "06"): ["UART_TX", "UART_RX"],
    ("GNSS", "05b"): ["RESET_N", "SAFEBOOT_N", "TIMEPULSE2"],
    ("HMI_IO", "05b"): ["LED_DIN"],
    ("HMI_IO", "06"): ["USER_KEY_N", "TEMP_ALERT_N", "RTC_INT_N"],
    ("HMI_IO", "05"): ["RST_KEY_N"],
    ("M2", "06"): ["PERST_N", "REFCLK_OE_N"],
    ("M2", "04"): ["REFCLK_P", "REFCLK_N", "REFCLK_OE_N"],
}
