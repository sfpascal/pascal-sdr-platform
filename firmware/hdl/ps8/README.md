# PS8（Zynq UltraScale+ PS）配置

器件 `xazu4ev-sfvc784-1Q-q`，Vivado 2025.2，IP `zynq_ultra_ps_e` v3.5。规划依据：[`ps-mio-plan-2026-10-07.md`](../../../docs/specs/ps-mio-plan-2026-10-07.md)。

| 文件 | 内容 |
|---|---|
| `ps8_config.tcl` | 批处理脚本：建工程 → 写 PS8 参数 → `validate_bd_design` → 导出下面三个文件 |
| `ps8_bd.tcl` | `write_bd_tcl` 导出的 BD 重建脚本（PL 工程直接 `source`） |
| `ps8_mio.csv` | MIO0–77 的外设 / 信号 / 上下拉（Vivado MIO 树原样导出） |
| `ps8_props.txt` | 相关 CONFIG 参数快照，便于 diff |

## 运行

```powershell
$env:PASCAL_PS8_OUT = "D:/pascal-build/ps8"   # 构建树放 D:
D:\AMDDesignTools\2025.2\Vivado\bin\vivado.bat -mode batch -nojournal -source ps8_config.tcl
```

生成产物（`psu_init.*`、XSA）不入库，在 D: 构建树里重新生成。

## 关键设定

- PS_REF_CLK 33.333 MHz；bank 500–503 全部 LVCMOS18。
- QSPI 双并行 x4（MIO0–12，FBCLK MIO6）；I2C0 14/15；UART0 18/19；UART1 20/21（GNSS）。
- SD1 MIO39–51，槽型 **SD 3.0**，8Bit 模式（只接 4 根 DAT；MIO39 = `sdio1_sel`，MIO40–42 方向脚悬空）。**不用 "SD 3.0 AutoDir"**：Vivado 2025.2 下该槽型会把 MIO39 变成 GPIO，ROM 在 SD1-LS 启动时就没有硬件 sel 可用。
- USB0 ULPI MIO52–63，复位 MIO38；USB3.0 = GTR Lane2，Ref Clk0 100 MHz（10-08 与 PCIe 共用 DIF0，DIF1 让给 M.2 卡侧 REFCLK）。
- PCIe Gen2 x2 Root Port（GTR Lane0/1，Ref Clk0 100 MHz），PERST# MIO31。
- GEM3 走 EMIO（RGMII 在 PL bank 66）。
- LPDDR4 32 bit，`MT53D512M32D2DS-053`（2 × 8 Gb x16 die，单 rank，row 16 / bank 3 / col 10），速度档 LPDDR4_2133，2 GB。
- **DDR 时钟需手动设置**：批处理模式不跑时钟求解器，默认 DPLL 1200 MHz / 3 = 400 MHz 控制器时钟，只相当于 LPDDR4-1600。脚本打开 `PSU__OVERRIDE__BASIC_CLOCK` 后，设 DPLL FBDIV 64 / DIV2，得到 1066.656 MHz，再 DDR_CTRL /2 = 533.328 MHz，即 2133 Mb/s。同一 DPLL 驱动的 GPU、GDMA、DPDMA 随之变为 533 MHz。
- 提速选项：Vivado 也接受 `LPDDR4_2400`（DS925 Table 30 规定 SFVC784 -1Q 单 rank 最高 2400 Mb/s）。改法：SPEED_BIN 改为 `LPDDR4_2400`，`DDR_CTRL__FREQMHZ` 改为 1200，DPLL FBDIV 改为 72（1200 MHz），DDR_CTRL 分频保持 2。SI 仿真和实测通过之前先用 2133。
- 下拉：MIO22（PSHOLD）、31（PERST#）、38（USB 复位）、39（sel）、43（bus_pow）。
