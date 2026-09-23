# ADRV9009-W/PCBZ 样板电路分析（Rev B）

来源：`hardware/imports/ADRV9009_Design_File_Package/Talise Design package/`。
样板 = ADI 单片 ADRV9009 FMC 射频卡（图号 **02_047210 / PCB 08_047210b / P/N 09-047210 Rev B**，Allegro 16.2，BOM `05-047210-01-b`，2018-05）。

**本板与它的关系**：我们是 **1 × ADRV9009 + AD9528 + XAZU4EV 单板**，样板是 **9009 射频卡 + 外部 FPGA 母板（EVAL-TPG-ZYNQ3）**。射频前端、时钟、SPI 电平、去耦可高度借鉴；接口形态（SEARAY 400 针）与 14 层叠层不照搬。

---

## 1. 包内资产

| 文件 | 用途 |
|------|------|
| `ADRV9009/ADRV9009-W_PCBZ_Schematic_RevB.pdf` | 9 页原理图（本页分析依据） |
| `ADRV9009/ADRV9009-W_PCBZ_BOM_RevB.csv` | 完整 BOM（含 DNI 段，可看设计留的可选项） |
| `ADRV9009/ADRV9009-W_Layout_RevB.brd` | **Allegro 板图**（9.7 MB）——本机 KiCad 10 可导入 `.brd`，用于量 RF 匹配与 BGA 扇出 |
| `ADRV9009/ADRV9009-W_PCBZ_Gerbers_RevB/` | 14 层光绘 + 钻孔 + IPC-356 |
| `s-parameters/*.s1p` | **TX / RX / ORX 封装阻抗模型**，做匹配网络仿真直接用 |
| `IBIS AMI/*.zip` | SERDES 串行器/解串器 IBIS-AMI，JESD204B 通道仿真用 |
| `IBIS/adrv9009_cmos_gpio_SYNC {CMOS,LVDS}.ibs` | GPIO / SYNC 两种电平的 IBIS |
| `BSDL IBIS/adrv9009_1149p1.bsdl` | JTAG 边界扫描 |
| `User Guide/UG-1295` | 硬件参考手册 |
| `User Guide/UG-1378` | 评估板用户指南 |

## 2. 叠层与过孔（14 层）

光绘层序（`*.art` 名即层功能）：

| 层 | 功能 | 层 | 功能 |
|---|---|---|---|
| L1 | primary（器件 + RF） | L8 | sig |
| L2 | **GND** | L9 | **GND** |
| L3 | **PWR** | L10 | sig |
| L4 | **GND** | L11 | **GND** |
| L5 | sig | L12 | **PWR** |
| L6 | **GND** | L13 | **GND** |
| L7 | sig | L14 | secondary |

钻孔文件：`ncdrill-1-14`（通孔）、`ncdrill-1-10`、`ncdrill-11-14`、`ncdrill-bd-1-4`、`ncdrill-bd-1-9` → **盲/埋孔多阶**。裸板 100% 电测 + **TDR 测试**。

**对本板（10 层 / 1.6 mm / 一阶盲孔）**：6 个地层换 4 个，2 个电源层保持；样板的「每个信号层都夹在地层之间」是 RF 卡能达标的根因，我们 §6.2 里 L5 下方是 PWR-A、L8 上方是 PWR-B，这一点先天不如样板，必须靠分割纪律与仿真补。

## 3. 电源树

输入：**12.0 VDC / 1 A max**（端子 `P901` 或 FMC 的 `FMCA_VCC_12P0V`），两颗 2 A 保险 `F901/F902`，`CR901`（S2A）反向保护。

核心是 **一颗 `ADP5054ACPZ` 四路同步 buck**（QFN48 7×7）：

| 电感 | 规格 | 归属 |
|---|---|---|
| `L900`, `L901` | 2.2 µH（Coilcraft XFL4020-222） | 两路大电流 |
| `L902`, `L903` | 6.8 µH（Coilcraft XAL4030-682） | 两路 |

原理图标注的四组负载：**INTERFACE SUPPLY / TX·BB SUPPLY / CLOCK SUPPLY / 2.5 V**，电流分别 1500 / 1500 / 1500 / 3000 mA。

轨名清单（可直接对照我们的电源树命名）：

```
1P3_BUCK_OUT → VDD1P3_DIG、VDDA1P3_ANLG
VDDA_1P8     → VDDA1P8_TX、VDDA1P8_BB
VDDA_3P3
VDD_IF_LDO / VDD_INTERFACE（= 1.8 V 数字接口域，SPI/JESD 参考）
3P3V_VCXO、3P3V_CLK1（时钟域单独供）
LDO_VCO_2P5（AD9528 内部 VCO 的 2.5 V）
FMCA_VADJ（来自母板）
```

两个手法值得照搬：

1. **子轨用铁氧体隔离**：`E901` 120 Ω、`E902–E904` 470 Ω、`E906` 30 Ω，把 1P3/1P8 主轨分给 DIG / ANLG / TX / BB，避免数字纹波串进模拟。
2. **可选 LDO 后级**：`U902 ADP125ARHZ`（BOM 标 **DNI**）留了「buck 不够干净时改 LDO」的位置，`VDD_IF_LDO` 与 `VDD_INTERFACE` 两个网名并存。我们若担心 9009 模拟轨噪声，可照此留一级 LDO 选项。

储能分布：输入/主轨 **8 × 220 µF（1210）** + 2 × 100 µF + 22 µF；每轨 **47 µF（0805）×14** + **10 µF（0603）×15**；电流检测 0.1 Ω ×3（0603）+ 0.47 Ω。

## 4. ADRV9009 去耦（可直接量化照抄）

| 容值 / 封装 | 数量 | 位置 |
|---|---|---|
| 0.1 µF / **0201** | 45（`C103–C126` 等成组紧贴 U101） | 球下/球边高频去耦 |
| 1 µF / 0402 | 23 | 次级去耦 |
| 0.1 µF / 0402 | 35 | 各轨与外围 |

要点：**高频去耦用 0201 且成组贴在 BGA 侧**，1 µF 用 0402 退一层。另有 9 × 0.1 µF 0201（`C127–C135`）标 **DNI**——留了加密去耦的余量。

## 5. 时钟链（与本项目冻结方案一致）

- **`Y401` TAITIEN A0145-O-002-3-122.88 MHz** VCXO（PECL/LVDS，压控），`3P3V_VCXO` 单独供电，`VCXO_EN` / `VCXO_CON` 控制。
- **`T401` MACOM MABA-007159-000000 1:1 射频变压器**：把 VCXO 差分输出耦合进 AD9528 的 `VCXO_IN±`。
- **`U401` AD9528BCPZ**：`REFA/REFB` 外参考 + `REF_SEL`；`LF1` / `LF2_CAP` / `LF_EXT_CAP` 环路滤波；`LDO_VCO` 2.5 V；`VCXO_VT` 调谐。
- 输出分配：`OUT1/OUT1_N`、`OUT3/OUT3_N` → 9009 `REF_CLK_IN±`（DEV_CLK）；`OUT5`、`OUT7`、`OUT8` → SYSREF 系列（`SYSREF_IN±`、`FPGA_SYSREF±`、`FPGA_SYSREF_OUT±`）；`OUT12/OUT13` → `FPGA_REF_CLK±`。
- 每条 LVDS 收端 **100 Ω 差分端接 + 0.1 µF AC 耦合**；`SYSREF_REQ`（`CLK_SYSREF_REQUEST` / `FMC_SYSREF_REQUEST`）从母板发起。
- 旁路通路 `DIR_CLK±`：`NC7WZ16P6X` 缓冲 + 49.9 Ω/24.9 Ω 网络，允许绕过 AD9528 直接灌钟（多为 DNI，调试用）。

## 6. JESD204B / 数字接口

- 4 对 `SERDOUT0–3 ±`（9009→FPGA）+ 4 对 `SERDIN0–3 ±`（FPGA→9009），**AC 耦合 0.01 µF**。
- 原理图第 2 页明确写了布局要求：**“JESD CAPS CLOSE TO FPGA”**——耦合电容靠 FPGA 端放，不是中间或靠 9009。我们单板上「FPGA 端」= MPSoC 侧，与 §6.3 第 4 条「AC 电容靠接收端」口径一致，需按方向分别落位。
- `SYNCINB0/1 ±`、`SYNCOUTB0/1 ±`：板上有 0 Ω 跳线可切 LVDS/CMOS，配套两份 IBIS（SYNC CMOS / SYNC LVDS）。
- 接口电平域 `VDD_INTERFACE`（1.8 V），JESD 与 SPI 都参考它。
- 母板接口：**Samtec `ASP-134488-01` 400 针 SEARAY（`P801`）**，带 `FMCA_SCL/SDA`、`EPROM_A0/A1`、`FMCA_VADJ`、`FMCA_VCC_3P3V/12P0V`、`PWR SUPPLY ENABLE`、`GP_INTERRUPT`。**本板无此连接器**，这些网络在单板上变成内部走线或去掉。

## 7. 射频前端

| 器件 | 规格 | 数量 | 用途 |
|---|---|---|---|
| `T201/T202/T205/T207/T302/T303` | **Mini-Circuits TCM1-83X+**，1:1，10–8000 MHz | 6 | RX / TX / ORX 单端↔差分 |
| `T301` | **TDK HHM1595A1** 多层巴伦，3–8 GHz | 1 | 高频段专用 |
| `L307/L308/L315/L316` | 43 nH 高频绕线电感（0603） | 4 | 偏置/匹配 |
| NP0 电容 | 10 / 18 / 27 / 51 / 75 / 82 / 100 pF（0201–0402） | 多 | 匹配网络 |
| SMA | Amphenol **132255-11** 边沿发射 6 GHz ×5、132134-15 ×2、Cinch 142-0701 ×1 | 8 | RF 口 |
| U.FL | Hirose U.FL-R-SMT-1 ×3 装 + 12 DNI | — | 备用/调试 |

BOM 里 30 个 `TBD0201` 电容位标 DNI（`C201–C228`、`C301–C342` 段）——**匹配网络预留位**，说明 ADI 自己也是先留位再按测试填值。做我们的 RF 匹配时同样要留 π/T 型位，配合包内 `TX/RX/ORX_Z_Packaged_Model.s1p` 先仿真。

## 8. 控制、电平与监测

| 器件 | 作用 |
|---|---|
| `U403` ADG3304SRU-EP（8 ch，**LTB 停产预警**） | SPI / 控制信号 1.8 V ↔ 3.3 V 双向电平 |
| `U404` ADG3301BKSZ | 单路双向电平（`CLK_RESETB` 等） |
| `U402` NC7WV125K8X | 三态 CMOS 缓冲（SPI 共享总线：`SPI_DOUT_DUT` / `SPI_DOUT_9528`） |
| `U405` NC7WZ16P6X | 时钟缓冲（`DIR_CLK`） |
| `U703` AD7291BCPZ | 8 通道 I²C ADC，板上电压/温度监测 |
| `U702` M24C02-FDW6TP | I²C EEPROM（FMC 识别） |
| `U102` S25FL208K（DNI） | 9009 的 AUXDAC 复用成 FLASH CS/SO/SI/CLK 时可挂 SPI flash |

SPI 拓扑：`SPI_CLK / SPI_DIN / SPI_DOUT` 共享，`SPI_CS0`（9009）与 `SPI_CS1`（AD9528）分片选，读回用三态缓冲合并。`RESETB`、`TX1/TX2_ENABLE`、`RX1/RX2_ENABLE`、`GPIO_0…18`、`AUXDAC_0…9` 全部引到母板，板上用 0 Ω/10 kΩ 网络做上下拉与切换。

## 9. 对本项目的取舍

| 照抄 | 改 | 不抄 |
|---|---|---|
| 9009 去耦配方（0201 0.1 µF 成组 + 0402 1 µF） | 电源：样板 12 V/1 A 单 ADP5054 四路；我们还要喂 MPSoC + LPDDR4，需自己的多相方案，但**铁氧体隔离子轨 + 可选 LDO 后级**的手法照用 | SEARAY `ASP-134488-01` 母板接口与 FMC 相关网络 |
| AD9528 + 122.88 MHz VCXO + MABA 1:1 变压器的接法、环路滤波、`LDO_VCO` 2.5 V | 时钟输出分配：样板给 FPGA 单独 `OUT12/13`，我们单板上 DEV_CLK / SYSREF / FPGA_SYSREF 的分配按 4 lane 重排 | 14 层 6 地层叠层与多阶盲埋孔 |
| LVDS 100 Ω 端接 + 0.1 µF AC 耦合 | SPI 电平：`ADG3304` 已 LTB，换在产料（我们 MPSoC 侧 MIO 是 1.8 V，可能直连省掉转换） | 8 个 SMA + 15 个 U.FL 的测试口规模 |
| JESD **0.01 µF AC 耦合 + 电容靠接收端** | RF 匹配：TCM1-83X+ 覆盖 10–8000 MHz 通用，产品可按实际频段换更窄更省的巴伦 | AD7291 + M24C02 的评估板监测链（产品用 MPSoC 自带 SYSMON / I²C） |
| 匹配网络**预留 0201 位**的做法 | ORX 端接与 `ODT`/enable 上下拉网络按我们 lane 表重算 | `DIR_CLK` 旁路调试通路 |

---

## 10. 实测数据（2026-09-22，从光绘 + IPC-356 提取）

> **数据来源有两路，互相印证**：
> 1. **出厂 fab 数据**（14 层 RS-274X 光绘 + Excellon 钻孔 + IPC-D-356A 网表）——脚本 `hardware/scripts/adrv9009_fab_measure.py`、`adrv9009_ipc356_stats.py`。
> 2. **KiCad 10 导入 Allegro `.brd`**——脚本 `hardware/scripts/allegro_import_test.py`、`adrv9009_layout_measure.py`，结果见 §10.7。
>
> **KiCad 导入的正确姿势**：直接 `pcbnew.LoadBoard(..., PCB_IO_MGR.ALLEGRO)` 会在 `Object has unexpected type 0x26 (expected 0x2c)` 处反复抛 wx 断言，而 KiCad 的断言是**模态弹窗**，脚本环境下直接挂死。解法是先建自己的 wxApp 并关掉断言：
>
> ```python
> import wx; wx.DisableAsserts(); app = wx.App(False)
> import pcbnew
> brd = pcbnew.LoadBoard(path, pcbnew.PCB_IO_MGR.ALLEGRO)
> ```
>
> 这样 9009 板 **3.5 秒**解析完，载板 `08_048950c.brd` **7.4 秒**解析完，那些未知对象只是警告，解析器能跳过。
>
> 注：光绘文件头写 `Cadence Allegro 17.2-S014`，而 `READ_ME.1` 写 16.2，以光绘头为准。

### 10.1 板级总参数

| 项 | 实测 |
|---|---|
| 层数 | 14（IPC 头：`Number of etch Layers: 14`） |
| **板厚** | **79.9 mil = 2.03 mm** |
| L1 几何跨距 | 5.822 × 3.888 inch（147.9 × 98.8 mm，含工艺边/靶标） |
| 网络数 / 元件数 | 392 net / 600 元件 |
| 过孔总数 | **1454** |

### 10.2 过孔与钻孔（实测直径）

| 钻径 | 数量 | 配套焊盘 | 备注 |
|---|---|---|---|
| **10.0 mil（0.254 mm）** | 1052 | 20 mil | 主力通孔 |
| **8.0 mil（0.203 mm）** | 288 | 16 mil | 密区 |
| **6.0 mil（0.152 mm）** | 101 | 12 mil | BGA 扇出级 |
| 20.0 mil | 13 | — | 电源/大电流 |

分层钻孔文件：`1-14`（通孔，含 6/8/10/20 mil 与 40–160 mil 机械孔）、**`1-10`（6 mil ×109、10 mil ×106）**、**`11-14`（8 mil ×14、10 mil ×134）**、`bd-1-4` 与 `bd-1-9`（18 mil ×6 各）→ **多阶盲/埋孔**（`nc_param.txt` 里 `BACKDRILL NO`，故 `bd` 为盲钻而非背钻）。

> 对本板的直接影响：ADI 用到 **0.15 mm（6 mil）** 级钻孔做 BGA 扇出；嘉立创 10 层 HDI 打样的免费机械孔是 0.3 mm、收费 0.25 mm，激光盲孔孔径还没向板厂确认（见 [`jlcpcb-hdi-prototype-process.md`](jlcpcb-hdi-prototype-process.md) §5）。**我们的扇出密度先天不如样板，0.8 mm BGA 的 escape 方案要按板厂实际孔径重算。**

### 10.3 地过孔密度（最该照抄的一条）

| 网络 | 过孔数 | 占比 |
|---|---|---|
| **AGND** | **1335** | **92 %** |
| `3P3V_CLK1` | 28 | — |
| `INPUT_VOLTAGE` | 22 | — |
| `VDDA1P3_ANLG` | 21 | — |
| `VDD_INTERFACE` / `VDDA_3P3` / `VDD1P3_DIG` | 15 各 | — |

1454 个过孔里 1335 个是地——**RF 板的地过孔缝合密度就是这个量级**，不是点几个了事。

### 10.4 走线宽度（按层，circle 光圈实测，mil）

| 层 | 主要宽度 |
|---|---|
| L1 primary | 5 / 8 / 10 / 12 / **15.5** / 20 / 30 / 50 |
| L3 pwr | 5 / 8 / 20 / 25 / 30 |
| **L5 / L7 / L8 sig** | **3.6 与 4.5 为主**，5 次之 |
| L10 sig | 3.6 / 4.5 / 5 / 10 ~ 30 |
| L12 pwr | 5 / 11 / 15.5 / 20 / 30 / 40 / 50 / **75** |
| L14 secondary | 5 / 8 / 10 / 15.5 / 20 / 30 / 40 / 45 |
| 6 个 GND 层 | 仅 5 与 20（边框与隔离），主体是**整面铺铜** |

内层高速信号跑 **3.6 / 4.5 mil**（对应 2.03 mm 厚板、4.5 mil 级介质下的 50 Ω/100 Ω），外层 RF 用 **15.5 mil** 一档；我们 10 层 1.6 mm 的线宽必须由板厂按实际叠厚回填，不能照抄这些数值，但**"内层细线 + 外层宽 RF 线"的分层策略**可以照搬。

### 10.5 ADRV9009 BGA 实测

| 项 | 值 |
|---|---|
| 球数 | **196**（14 × 14 阵列） |
| 焊盘 | **14.0 mil 圆形**（0.356 mm） |
| 网格跨距 | 409.4 × 409.4 mil，步距 31.4–31.6 mil → **0.8 mm pitch** |
| **电源/地球** | **94**（AGND 80 + 电源 14） |
| 信号球 | 102 |

**1.3 V 域在球级就被切成 7 条独立轨**，这是原理图页上看不清的关键信息：

| 轨 | 球数 | 轨 | 球数 |
|---|---|---|---|
| `VDDA1P3_SER` | 2 | `VDDA1P3_RX_RF` | 1 |
| `VDDA1P3_DES` | 2 | `VDDA1P3_RF_LO` | 1 |
| `VDD1P3_DIG` | 2 | `VDDA1P3_BB` | 1 |
| `VDDA1P3_RX_TX` | 1 | — | — |
| `VDDA1P8_TX` | 1 | `VDDA1P8_BB` | 1 |
| `VDDA_3P3` | 1 | `VDD_INTERFACE` | 1 |

→ 我们的电源树**不能把 1.3 V 当一条轨灌进去**：SER / DES / DIG / RX_TX / RX_RF / RF_LO / BB 至少要按样板的铁氧体分轨方式隔开（§3 第 1 点）。

### 10.6 RF / 时钟 / JESD 球位（决定布局的硬约束）

| 信号 | 球位 | 位置含义 |
|---|---|---|
| `RX1_IN±` | A9 / A10 | **全部接收输入集中在 A 排（芯片同一条边）** |
| `RX2_IN±` | A5 / A6 | 同上 |
| `ORX1_IN±` | A12 / A13 | 同上 |
| `ORX2_IN±` | A2 / A3 | 同上 |
| `TX1_OUT±` | H14 / J14 | **发射分列两侧**（第 14 列） |
| `TX2_OUT±` | J1 / H1 | 第 1 列 |
| `RF_EXT_LO±` | B7 / B8 | 紧邻 RX 边 |
| `SYSREF_IN±` | K3 / K4 | 左侧 |
| `SYNCINB0/1±` | M3/M4、L3/L4 | 左侧 |
| `SYNCOUTB0/1±` | M13/M14、L13/L14 | 右侧 |
| `RX1/TX1/RX2/TX2_ENABLE` | M5 / M6 / M7 / M8 | 左侧成组 |

**布局结论**：4 对 RX/ORX 差分全在一条边 → 4 个巴伦必须排在那一侧并保持等长；TX 分居左右 → 两个 TX 巴伦分置两侧；SYNCINB 在左、SYNCOUTB 在右 → JESD 的收发方向天然分侧，MPSoC 的相对方位会直接决定这两组线长。

样板巴伦归属（IPC 网名实测）：`T201→RX1_BAL±`、`T202→RX2_BAL±`、`T205→ORX1_BAL±`、`T207→ORX2_BAL±`、`T302→TX1_BAL±→RFO_1`、`T303→TX2_BAL±→RFO_2`、`T301`（TDK HHM1595A1，3–8 GHz 支路）、`T401`（时钟变压器）。

---

### 10.7 KiCad 导入后的布局实测

| 项 | 值 |
|---|---|
| **板框** | **148.49 × 69.14 mm**（KiCad 板边框；§10.1 的 147.9 × 98.8 是含靶标的光绘范围） |
| 铜层 | 14 | 
| 元件 / 网络 | 623 footprint / 589 net |
| 走线段 / 过孔 / 铺铜 | 7706 / 1807 / 194 |

> **对本板的直接参照**：ADI 这块**只放一片 9009 + AD9528 + 四路 buck** 的射频卡，在 **14 层 / 2.03 mm** 上用了 **148 × 69 mm**。我们的手持板目标 **约 140 × 68 mm**，却要在 **10 层 / 1.6 mm** 里再塞进 MPSoC、LPDDR4、NVMe、GNSS、Type-C PD、屏幕接口和全部电源。密度差距是量级性的，布局阶段必须按此校准预期。

#### 各层布线量（KiCad 实测）

| 层 | 走线段 | 总长 | 主要线宽 |
|---|---|---|---|
| **L7_SIG** | 948 | **2.714 m** | 4.5 mil ×439、3.6 mil ×393 |
| **L8_SIG** | 855 | **2.560 m** | 4.5 mil ×529、3.6 mil ×163 |
| **L5_SIG** | 769 | **2.188 m** | 4.5 mil ×331、3.6 mil ×256 |
| BOTTOM | 1692 | 1.592 m | 8 mil ×564、15.5 mil ×375 |
| TOP | 1757 | 1.469 m | 8 mil ×541、10 mil ×467 |
| L10_SIG | 411 | 1.463 m | 3.6 mil ×153 |
| L12_PWR / L3_PWR | 268 / 214 | 0.463 / 0.282 m | 20 mil 为主，L12 到 75 mil |
| 6 个 GND 层 | 各 132 | 各 0.159 m | **仅 20 mil 板框线** |

**结论**：高速走线主战场是 **L5 / L7 / L8**（三层合计 7.46 m，占全板约 65 %），6 个地层**除板框线外没有任何走线**——完整铺铜（每层 1 个 zone）。这正是我们 10 层方案最难复制的地方。

#### RF 差分段实测

| 网络 | 长度 | 线宽 | 所在层 |
|---|---|---|---|
| `RX1_BAL±` | 1.13 / 1.29 mm | 8 mil | **TOP** |
| `RX2_BAL±` | 1.13 / 1.60 mm | 8 mil | **TOP** |
| `ORX1_BAL±` | 1.19 / 1.35 mm | 8 mil | **BOTTOM** |
| `ORX2_BAL±` | 1.13 mm | 8 mil | **BOTTOM** |
| `RFO_1 / RFO_2`（TX 单端出巴伦） | 1.04 mm | 8 + 15.5 mil | TOP |

三点关键：

1. **巴伦差分侧只有 1–1.6 mm，且不换层、无过孔**。这是 RF 匹配段的长度上限参考。
2. **RX 巴伦在顶面、ORX 巴伦在底面**——四路接收球都在 A 排同一条边，ADI 用「两路走顶、两路走底」的方式解决拥塞。我们若同样要 4 路接收，**底面必须留出巴伦位**（与 §M.2/F9P 背面布局会抢面积）。
3. 巴伦中心到对应 BGA 球距离：**RX / ORX 约 11.2–12.2 mm，TX 约 10.0 mm**。这是含匹配网络的完整链路长度，不是可以随便拉长的值。

#### 9009 BGA 扇出密度（最硬的一条工艺指标）

| 项 | 值 |
|---|---|
| U101 包围盒 | 20.57 × 21.24 mm = **437 mm²** |
| 盒内过孔 | **303 个** |
| 孔径分布 | **6 mil ×175**、10 mil ×106、8 mil ×22 |
| 密度 | **0.69 过孔 / mm²** |

**196 球 0.8 mm BGA 要 ~300 个过孔才escape 得开，其中 58 % 是 6 mil（0.15 mm）孔。** 这条直接决定我们能不能用嘉立创的一阶 HDI：若激光孔只能做到 0.2 mm 以上、且只能跨 L1–L2，则 9009 与 MPSoC 的扇出方案必须重做（见 [`jlcpcb-hdi-prototype-process.md`](jlcpcb-hdi-prototype-process.md) §5.1）。

> 导入产物（45 MB / 21 MB `.kicad_pcb`）放在 `D:\PascalSDR-work\allegro-import-test\`，**不入仓**（ADI 版权，且可随时重跑脚本再生）。

## 11. 端口阻抗模型（s1p 实算）

脚本 `hardware/scripts/adrv9009_port_impedance.py`。三份 `.s1p` 都是 **差分、串联等效、参考面在焊球焊盘**（不含板上走线），`Zref = 50 Ω`，`Z = Zref·(1+S11)/(1−S11)`，0–6 GHz 共 49 点。

### 11.1 RX / ORX 输入阻抗

| 频率 | RX：R + jX | 等效 | ORX：R + jX | 等效 |
|---|---|---|---|---|
| 500 MHz | 110.4 − j16.1 | C 19.8 pF | 109.6 − j16.2 | C 19.7 pF |
| 1 GHz | 100.4 − j28.3 | C 5.6 pF | 97.3 − j26.5 | C 6.0 pF |
| 1.75 GHz | 81.1 − j35.8 | C 2.5 pF | 76.2 − j28.1 | C 3.2 pF |
| 2.375 GHz | 66.6 − j34.2 | C 2.0 pF | 62.5 − j21.1 | C 3.2 pF |
| 3 GHz | 55.1 − j28.7 | C 1.9 pF | 53.3 − j10.3 | C 5.2 pF |
| 4 GHz | 42.8 − j16.0 | C 2.5 pF | 46.1 + j10.5 | L 0.42 nH |
| 5 GHz | 36.0 − j1.5 | — | 46.6 + j34.9 | L 1.11 nH |
| 6 GHz | 32.9 + j14.4 | L 0.38 nH | 56.3 + j65.2 | L 1.73 nH |

### 11.2 TX 输出阻抗

| 频率 | R + jX | 等效 |
|---|---|---|
| 500 MHz | 60.5 − j12.6 | C 25.3 pF |
| 1 GHz | 48.6 − j17.0 | C 9.4 pF |
| 1.75 GHz | 33.7 − j11.1 | C 8.2 pF |
| 2.375 GHz | 26.6 − j1.6 | — |
| 3 GHz | 23.1 + j9.2 | L 0.49 nH |
| 4 GHz | 22.8 + j28.7 | L 1.14 nH |
| 5 GHz | 30.3 + j54.0 | L 1.72 nH |
| 6 GHz | 60.4 + j92.3 | L 2.45 nH |

### 11.3 对匹配设计的含义

1. **RX/ORX 在低频接近 100 Ω 差分**（500 MHz 时 110 Ω），随频率单调下降到 3 GHz 的 ~55 Ω、5–6 GHz 的 ~33–46 Ω。用 1:1 巴伦（次级 100 Ω 差分）时，**1 GHz 附近几乎天然匹配，2 GHz 以上必须补匹配**。
2. **TX 阻抗低得多**：1 GHz 就只有 48.6 Ω 差分，2.375 GHz 降到 26.6 Ω，3 GHz 以上转感性。这解释了样板为什么在 TX 支路放 43 nH 绕线电感 + NP0 电容组——TX 需要阻抗变换，不是单纯的 1:1 耦合。
3. **本项目频段尚未冻结**（可行性 §「匹配频段封面写死」仍是待办）。匹配网络值必须在定频段之后才能算；现在能做的是**按 §7 的做法预留 0201 的 π/T 位**，并把上面两张表作为芯片侧的边界条件。
4. 样板用 TCM1-83X+（10–8000 MHz 宽带）是为了覆盖全频段做评估；产品定频后应换更窄、损耗更低、更便宜的巴伦，并按上表在目标频点重算。

## 12. JESD204B 通道仿真资产（IBIS-AMI）

两个包的内容已核（脚本同上）：

| 包 | 关键文件 |
|---|---|
| Serializer（`tgen3v1`） | `tgen3v1_serdes.ibs`、`tgen3v1_tx.ami`、32/64 位 `.dll` + Linux `.so`、片上匹配 `tgen3v1_tx_{tt,ss,ff}.s4p`、**封装模型 `..._serializer_package_model.s16p`**、认证与相关性报告 PDF |
| Deserializer（`rgen0v1`） | `rgen0v1_serdes.ibs`、`rgen0v1_rx.ami`、`.dll`/`.so`、片上端接 `rgen0v1_ondie_term_dc_{tt,ss,ff}.s4p`、**封装模型 `..._deserializer_package.s16p`**、QCD 认证报告 |

从 `.ami` 里直接读到的设计相关参数：

| 参数 | 值 / 范围 | 用途 |
|---|---|---|
| `TX_Deemph` | 0–7（默认 0） | 发端去加重档位 |
| `TX_Vswing` | 0–7（默认 7） | 输出幅度档位 |
| `Tx_Dj / Rj / DCD / Sj` | 4.05 / 0.40 / 0.24 / 8.39 ps（TT 角） | 发端抖动预算 |
| `Tr / Tf` | 15 ps（0–100%） | 边沿速率 |
| `EQ_Config` | 0–4 | 收端线性均衡档位 |
| **`Coupling_Config`** | **0 = AC，1 = DC（默认 AC）** | **收端片内可 AC 耦合** |
| `Rx_Receiver_Sensitivity` | 50 mV | 收端灵敏度 |
| `Rx_Clock_Recovery_Rj / Mean` | 0.028 / 0.039 UI | CDR 抖动与相位偏置 |
| `Rx_Dj` | 0.0625 UI | 收端确定性抖动 |
| CDR 步长 / 计数 | 1/128–1/8 UI，8/16/32 | CDR 环路设置 |

两点结论：

- **仿真本身跑不了**：AMI 是编译好的 `.dll`，需要支持 IBIS-AMI 的通道仿真器（Keysight ADS/SIPro、Cadence Sigrity、Siemens HyperLynx、SiSoft QCD 之一）。本机没有，这一步**必须外部工具**，不能在本仓完成。资产齐全，接线即可用。
- **收端片内已有 AC 耦合选项**（`Coupling_Config` 默认 AC），但样板仍然在板上放了 0.01 µF 外部耦合电容并要求靠 FPGA 端放。说明外部耦合不是可选项而是惯例（隔直 + 保护 + 兼容 FPGA 端电平），我们照做。

## 13. 本板 ADRV9009 朝向建议（基于 §10.6 球位）

前提：主板约 **140 × 68 mm**、双岛（射频岛 + 数字岛）、冷风先过射频（[`handheld-terminal-min-system.md`](handheld-terminal-min-system.md) §14.9、§「冷风先过射频」）。

球位给出的硬约束：

| 约束 | 后果 |
|---|---|
| `RX1/RX2/ORX1/ORX2_IN±` 共 4 对**全在 A 排** | 4 个接收巴伦必须排在 9009 的同一条边，且这条边要朝**射频座一侧**；样板的解法是 **RX 走顶面、ORX 走底面**（§10.7 实测） |
| `TX1_OUT±` 在第 14 列、`TX2_OUT±` 在第 1 列 | 两个 TX 巴伦**分居芯片左右**，TX 走线天然不与 RX 同侧 |
| `SYNCINB0/1±`（M3/M4、L3/L4）在第 3/4 列 | JESD 控制的**输入**侧在左 |
| `SYNCOUTB0/1±`（M13/M14、L13/L14）在第 13/14 列 | **输出**侧在右 |
| `SYSREF_IN±`（K3/K4）在左 | 与 SYNCINB 同侧，可与 AD9528 就近 |
| `RX/TX_ENABLE`（M5–M8）在左下 | 低速控制集中，可与 SPI 一起走 |

**建议朝向**：把 **A 排朝板边（射频座一侧）**，即接收输入朝外；`SYNCINB/SYSREF` 所在的左侧朝 **AD9528 与 MPSoC**；`SYNCOUTB` 的右侧也要能到 MPSoC——由于 SYNC 收发分居两侧，**MPSoC 最好正对 9009 的一条长边**（而不是斜对角），否则 SYNCOUTB 要绕过芯片，长度和参考层都不好控。

推论：
1. 4 个 RX/ORX 巴伦贴 A 排外侧 → 射频座（GPPO-JHD1）也排在同一条板边，走线最短且等长好做。按样板经验，**顶面放不下 4 个就把 ORX 两路挪到底面**（巴伦差分段 1–1.6 mm 不换层，底面必须留位）。
2. 两个 TX 巴伦分列左右 → 射频座布局要接受 **TX 与 RX 不在同一簇**，或接受 TX 走线绕到同侧（会变长，需评估损耗）。
3. `SYSREF_IN±` 在左 → **AD9528 放 9009 左侧**，与 §5 的时钟链拓扑一致。
4. 上述三条与冷风方向叠加：射频岛在进风侧、A 排朝外、AD9528 在 9009 与数字岛之间。

**状态**：`[建议]`，未冻结。冻结前要与射频座位置、屏蔽罩分腔、风道一起在布局评审上过一遍。

## 14. 下一步

1. 用 `*.s1p` + 选定巴伦 S 参数仿 RX/TX/ORX 匹配，定本板 0201 预留位值。
2. 用 `IBIS AMI` 包跑 4 lane JESD204B（9.83 Gb/s）通道仿真，验证 10 层 L3 走线 + AC 耦合位置。
3. 把 §10.5 的 **7 条 1.3 V 子轨**与 §3 的铁氧体分轨手法并入 [`minimum-system-hardware-framework.md`](minimum-system-hardware-framework.md) 电源树章节。
4. 按 §10.6 的球位约束，在板框内先定 9009 的朝向（RX 边朝哪、TX 分侧如何走），再谈 MPSoC 相对位置。
5. 向嘉立创确认一阶激光盲孔孔径与最小机械孔，对照 §10.2 重算 0.8 mm BGA escape。
