# PL 引脚 / 功耗验证工程

PS8（[`../ps8/ps8_bd.tcl`](../ps8/ps8_bd.tcl)）+ GEM3 EMIO → `gmii_to_rgmii` + PS SPI0 EMIO + 全部 PL 引脚 + 两个 `jesd204_phy`（4 × GTH，quad 224）。用来验证引脚规划可实现、拿 `report_power` 功耗，不是产品 HDL；链路速率、PLL、EMIO 号和 SPI 片选与固件覆盖层 [`../../no-OS-pascal`](../../no-OS-pascal/README.md) 一致。

| 文件 | 作用 |
|---|---|
| `bd_pl.tcl` | 在 PS8 BD 上加 EMIO GPIO（95）、SPI0 EMIO（SS0/SS1）、PL0 100 MHz、PL1 375 MHz、`gmii_to_rgmii`、`proc_sys_reset`，外引 RGMII / MDIO / SPI0 |
| `gen_top.py` | 读 `hardware/pinout/pascal_pl_pins.csv`，生成 `pascal_top.v` 与 `pascal_gth_timing.xdc` |
| `build_pl.tcl` | 生成 `jphy_rx` / `jphy_orx` IP → 建工程 → 综合 → 实现 → 报告（util / drc / timing / io / clock / ssn / power 典型 + 最坏 50 °C）→ `pascal_pl_routed.dcp` |
| `pascal_top.v`、`pascal_gth_timing.xdc` | 生成物，改引脚表后重新生成 |

## GTH（与 200 MHz profile 对齐）

| IP | GTH | 方向 | 线速率 | PLL | link clock |
|---|---|---|---|---|---|
| `jphy_rx`（`GT_Location X0Y4`，`SupportLevel 1`，含 GTHE4_COMMON） | RX0/1 ← SERDOUTA/B | RX | 9.8304 Gb/s | QPLL0 D=1 | 245.76 MHz（BUFG_GT DIV 0） |
| 同上 | TX0/1 → SERDINA/B | TX | 4.9152 Gb/s | QPLL0 D=2 | 122.88 MHz（BUFG_GT DIV 1） |
| `jphy_orx`（`X0Y6`，`SupportLevel 0`，借用 QPLL0） | RX2/3 ← SERDOUTC/D | RX | 4.9152 Gb/s | QPLL0 D=2 | 122.88 MHz |
| 同上 | TX2/3 → SERDINC/D | TX | 4.9152 Gb/s | QPLL0 D=2 | 122.88 MHz |

QPLL0 VCO 9.8304 GHz，参考 MGTREFCLK0 = AD9528 FMC_CLK 245.76 MHz。XAZU4EV-1Q 上 `jesd204_phy` 4.1 不允许 CPLL 跑 9.8304 Gb/s，因此全部走 QPLL0；固件 `app_transceiver.c` 也改成 RX/ORx/TX 都 `ADXCVR_SYS_CLK_QPLL0`。

## EMIO / SPI（与 `no-OS-pascal/src/devices/adi_hal/parameters.h` 对齐）

GPIO 号 = 78 + EMIO 位，沿用 ADI ZCU102 ADRV9009 `system_top` 的位号：

| EMIO | 信号 |
|---|---|
| 0 | 其余输入 XOR → 2 级同步（只为让输入有负载） |
| 1–4 | QPLL lock / RX reset done / TX reset done / RX 数据 XOR |
| 32–50 | `adrv9009_gpio_00..18`（IOBUF） |
| 51 | `adrv9009_gpint` |
| 52–57 | ADRV9009 RESETB / TEST / RX2_EN / RX1_EN / TX2_EN / TX1_EN |
| 58 / 59 | AD9528 SYSREF_REQ / RESETB |
| 60 | DAC FIFO bypass（保留，PL 内部） |
| 61 / 62 | AD9528 STATUS0 / STATUS1 |
| 其余 59 位 | LCD / IMU / GNSS / ADC / DF40 等非固件管脚轮流共用（`gen_top.py` 打印 `shared` 数），仅用于布局与功耗 |

PS SPI0（EMIO）：`spi_clk` / `spi_mosi` / `spi_miso`，SS0 → `spi_csn_ad9528`，SS1 → `spi_csn_adrv9009`；`sclk_i`、`s_i` 接 0，`ss_i_n` 接 1（同 ADI `adrv9009zu11eg_bd.tcl`）。

## 用法

```powershell
py gen_top.py
cd D:/pascal-build/pl        # 构建目录，可用 $env:PASCAL_PL_OUT 改
D:\AMDDesignTools\2025.2\Vivado\bin\vivado.bat -mode batch -nojournal -log build_pl.log `
  -source <repo>/firmware/hdl/pl/build_pl.tcl
```

成功时日志末尾打印 `BUILD_DONE`。不要并发跑两个构建（共用目录会互相覆盖）。

## 注意

- 批处理模式不跑 PS 时钟求解：PL1 必须手写 IOPLL / 4 / 1（`PSU__OVERRIDE__BASIC_CLOCK 1`），`bd_pl.tcl` 会打印 `PL1_ACT` 核对。
- `gmii_to_rgmii` 在 UltraScale+ 上要求 `clkin` 375 MHz（IDELAYCTRL REFCLK）。
- `pascal_gth_timing.xdc` 重定义 `clk_pl_1` 为 2.667 ns，并对 MDIO 跨时钟加 `set_max_delay -datapath_only`。
- BD 用 `synth_checkpoint_mode None`、IP 用 `generate_synth_checkpoint false`，全局综合，否则顶层找不到 OOC 模块。
- `jesd204_phy` 属性必须一次 `set_property -dict` 设完，分开设会因中间态越界报错。
- 产品 HDL 应移植 ADI `adrv9009` 参考设计（`axi_adxcvr` / `util_adxcvr` / `axi_jesd204_*` / TPL / DMA），`util_adxcvr` 的 RX/ORx 同样选 QPLL0。

结果与功耗对比见 [`docs/specs/pl-build-power-2026-10-07.md`](../../../docs/specs/pl-build-power-2026-10-07.md)。
