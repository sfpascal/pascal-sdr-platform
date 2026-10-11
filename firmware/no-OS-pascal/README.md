# no-OS Pascal 覆盖层（ADRV9009 + AD9528 + AD9545）

`firmware/no-OS` 是 ADI 上游子模块，不在里面直接改。Pascal 板差异集中放在这里，构建前用 `apply_overlay.py` 拷进 `projects/adrv9009`，构建完可 `--revert`。ADI `talise/api` 不动。

```powershell
python firmware/no-OS-pascal/apply_overlay.py --check
python firmware/no-OS-pascal/apply_overlay.py
# 按 no-OS CMake 流程构建，配置文件用 projects/adrv9009/pascal.conf，XSA 来自 Pascal PL
python firmware/no-OS-pascal/apply_overlay.py --revert
```

## 与上游的差异

| 文件 | 改动 | 原因 |
|---|---|---|
| `CMakeLists.txt` | profile 换成 `tx_bw200_ir245p76_rx_bw200_or245p76_orx_bw200_or245p76_dc245p76`（两处）；加 `pascal_ad9545.c` | 上游默认 100 MHz profile；Pascal 用 200 MHz BW、245.76 MSPS、DEV_CLK 245.76 MHz |
| `pascal.conf` | `demo.conf` + `CONFIG_I2C` / `I2C_XILINX` / `CLK` / `FREQUENCY_AD9545` | AD9545 走 PS I2C0 |
| `src/app/app_clocking.c` | 先起 AD9545，再配 AD9528；只留 ZynqMP 分支 | 见下「AD9528」 |
| `src/app/app_clocking.h` | 通道号同上游；加 `PASCAL_SYSREF_LMFC_DIV 10` | SYSREF = LMFC/10 |
| `src/app/app_transceiver.c` | RX / ORx / TX 全部 `ADXCVR_SYS_CLK_QPLL0` | XAZU4EV-1Q 的 GTHE4 CPLL 到不了 9.8304 Gb/s（`jesd204_phy` 4.1 拒绝）；与 `firmware/hdl/pl` 一致 |
| `src/app/pascal_ad9545.c/.h` | 新增 | 参考源优先级、OCXO 使能 |
| `src/devices/adi_hal/parameters.h` | 只留 ZynqMP；EMIO 号按 ADI ZCU102 约定；加 AD9545 / OCXO / 状态脚 | 与 PL `gen_top.py` 对齐 |

## JESD204B 链路（200 MHz profile）

| 链路 | ADRV9009 | GTH（quad 224） | 线速率 | link clock |
|---|---|---|---|---|
| RX framer A，L=2 | SERDOUTA/B | RX0/1 | 9.8304 Gb/s | 245.76 MHz |
| ORx framer B，L=2 | SERDOUTC/D | RX2/3 | 4.9152 Gb/s | 122.88 MHz |
| TX deframer，L=4 | SERDINA–D | TX0–3 | 4.9152 Gb/s | 122.88 MHz |

QPLL0 VCO = 9.8304 GHz（RX D=1，TX/ORx D=2），参考 = AD9528 OUT12（FMC_CLK）245.76 MHz。LMFC 7.68 MHz，SYSREF 768 kHz。

## AD9528（相对上游的板级差异）

- **VCXO 输入**：Crystek `CVHD-950X-122.880` 是 3.3 V HCMOS 单端，接 VCXO_IN（pin 11），VCXO_IN_N 经 100 nF 交流接地。上游默认 `osc_in_diff_en = 1`（差分接收），Pascal 必须设 `osc_in_diff_en = 0`、`osc_in_cmos_neg_inp_en = 0`（reg 0x0108 bit0 = bit1 = 0），否则 3.3 Vpp 进差分接收器、超 1.8 V/脚。
- **REFA** = AD9545 OUT0A 30.72 MHz HCSL，AC 耦合，差分接收，R = 1；**REFB 不用**（板上 REFB/REFBB 100 nF 到地），`refb_en = 0`。
- PLL1：N = 4，CP 5 µA；PLL2：VCO 3686.4 MHz（M1 = 3，N2 = 10，R1 = 1），环路 RPOLE2 900 Ω / RZERO 1850 Ω / CPOLE1 16 pF。
- 输出 LVDS：OUT0 DEV_CLK、OUT12 FMC_CLK = 245.76 MHz；OUT5 DEV_SYSREF、OUT6 FMC_SYSREF 共用 K 分频，只设一次。上游把 FMC_SYSREF 单设到 `rate_fmc` 的写法不照搬。
- STATUS0 = PLL1&PLL2 锁定，STATUS1 = REFA 正常，进 PL → EMIO 61/62。
- SPI 时钟限 10 MHz（经电平转换）。

## AD9545 参考源策略

| DPLL0 profile | 源 | 输入配置 | R | 优先级 |
|---|---|---|---|---|
| 0.0 | REFA：铷钟 10 MHz；REFAA 不用 | 单端 AC 耦合 | 50（200 kHz） | **0**（最高） |
| 0.1 | REFB：GNSS PPS 1 Hz | 单端 1.8 V DC | 1 | **16** |

- 无铷钟：REFA 无效，自动选 PPS。
- 接上铷钟、REFA 通过校验后自动切到铷钟；铷钟掉了回落 PPS。优先级相差 ≥ 8 = **回切（revertive）**（AD9545 DS「Revertive and Nonrevertive Reference Switching」）；0x2105 bit[3:2] 保持默认 0 = 自动按优先级选。
- 两路都没有：OCXO（ROM1490X 38.88 MHz）holdover。
- `OCXO_EN`（MIO28，默认下拉关）在 AD9545 初始化前拉高，等 `OCXO_STARTUP_MS`。
- 环路带宽（铷 0.1 Hz、PPS 0.05 Hz）和 PPS 快速捕获参数是起点，需在板上按 OCXO / 铷 / F9P 噪声交点调整。

## EMIO 约定（与 `firmware/hdl/pl/gen_top.py` 一致）

GPIO 号 = 78 + EMIO 位。

| EMIO | GPIO | 信号 |
|---|---|---|
| 32–50 | 110–128 | `adrv9009_gpio_00..18` |
| 51 | 129 | `adrv9009_gpint` |
| 52 | 130 | ADRV9009 RESETB |
| 53 | 131 | ADRV9009 TEST |
| 54 / 55 | 132 / 133 | RX2 / RX1 enable |
| 56 / 57 | 134 / 135 | TX2 / TX1 enable |
| 58 | 136 | AD9528 SYSREF_REQ |
| 59 | 137 | AD9528 RESETB |
| 60 | 138 | DAC FIFO bypass（PL 内部） |
| 61 / 62 | 139 / 140 | AD9528 STATUS0 / STATUS1 |

PS SPI0 走 EMIO：SS0 = AD9528（`CLK_CS 0`），SS1 = ADRV9009（`ADRV_CS 1`）。

## 尚未验证

- 没有 Pascal 的 ADI 参考 HDL（`axi_adxcvr` / `axi_jesd204_*` / `axi_clkgen` / TPL / DMA）XSA，`firmware/hdl/pl` 现在是 GTH PRBS + 引脚验证工程，`XPAR_AXI_ADRV9009_*` 地址要等 ADI HDL 移植后才有，覆盖层暂未编译通过。
- 移植 ADI `adrv9009` HDL 时，`util_adxcvr` 的 RX/ORx 也要用 QPLL0（`RX_CLK_SEL`/`sys_clk_sel` 与本覆盖层一致）。
