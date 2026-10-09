# 2026-10-09 原理图全面审核

- 会话：全面审核已绘制原理图
- 目标：对 `f58694e` 的 01–14 页原理图做电气审核，列出异常与待确认点（只审不改）

## 方法与决定

- `selftest.py` 只校验层次总线，不能发现短路；新增 `hardware/kicad/tools/conncheck.py`：给生成器打桩、记录意图连接，再与 kicad-cli 导出的网表比对，输出 CONFLICT / SHORT / OPEN / MISSING / SINGLE / REF-MULTIPAGE。
- 同时跑 `kicad-cli sch erc --severity-all`，并对照 `pascal_pl_pins.csv`、`docs/specs`、器件手册抽查。
- 本次只审核，未改电路；结果状态记为 `BLOCKED`。

## 主要结论（详见 `.pcba-workflow/circuit-review.md`）

- 严重 14 项：02b 采样网络与 FB/PG 电阻重叠，导致全板电源并网短路；TPS22918 位号与 MPSoC 冲突；03 页 SS/SW 短接；04/05 位号段重叠；9009 子电源域标签为页内本地标签，电源脚悬空；VDDA1P1 VCO 脚接错；JESD SYNC 反接；M.2 PCIe TX/RX 反接且无 AC 电容；GNSS UART 回传方向反；TX 巴伦无偏置；GT RREF 接法与阻值错误；PLL 环路滤波错误；USB3320 RBIAS 阻值错误。
- 重要 16 项、次要/待确认 9 组（电源时序、去耦、F9P 后备电源/复位、屏电源 SGM3833、重复上拉、封装链接等）。

## 修复（用户选择“先修 14 项严重问题”）

- 02b：ADS7953 通道网络重排（每通道一列，竖向间距 > g(10)）；MPM PG 上拉移位；TPS22918 改 U0214。
- 03：TPS62916 SS 电容移位；9009 子域补 PWR_FLAG。
- 04：位号段改 0460 起；AD9545 LF/LDO 改 3.9 nF→LDOx + 220 nF；AD9528 LF2 1 nF→LDO_VCO + 470 nF。
- 06：USB3320 RBIAS 8.06 k。
- 08：GTH RREF 跨接 MGTRREF↔MGTAVTT(RCAL)；GTR RREF 500 Ω 0.5%。
- 09：JESD SYNC 方向按 CSV 改正；VDDA1P1 ×3 独立 + 1 µF。
- 10：TX 偏置电感 L1001–L1004（值 TBD）+ 100 pF 隔直；π 串联 0 Ω 对实贴链改为实贴（原 DNP 使射频口开路）。
- 11：U1104 DIR 接 GND。
- 13：M.2 PET/PER 改正，主机 TX 加 220 nF。
- `pagekit.RAILS` 增加 9009 子域。
- 复核：conncheck 0 冲突 / 0 开路（短路仅 UART0 有意全局）；selftest 0；ERC pin_to_pin 29→15。

## 文件

- 新增 `hardware/kicad/tools/conncheck.py`、`.pcba-workflow/circuit-review.md`、本记录
- 修改 `hardware/kicad/tools/pagekit.py`、`pages/p02b.py p03.py p04.py p06.py p08.py p09.py p10.py p11.py p13.py`
- 重新生成 `hardware/kicad/pascal-sdr-min/*.kicad_sch`

## 第二轮：修复全部重要/次要项（用户：“继续修复全部问题”）

逐项记录见 `.pcba-workflow/circuit-review.md` 的“修复记录（第二轮）”。要点：

- 决定（依据手册/spec，未另询用户）：
  - VCC_PSBATT、DXP/DXN、VP/VN、VREFP/VREFN 接 GND（UG1075）。
  - 安装孔按 connectors spec 用 5× M2 孔并接 GND。
  - F9P 接 V_BCKP + ML414H，V_USB 接 GND，VCC_RF 改 NC。
  - SGM3833 按 DS Figure 1 和 spec 重画。
  - FH26 用 QSPI 模式（IM1 = 1，IM0 = 0）。
  - ADRV9009 SDO 经 74LVC1G125 三态缓冲（参照 ADRV9009-W/PCBZ）。
- 核实的 DS 数据：
  - TPS62913 COUT 有效值 40–200 µF，TPS62916 为 80–400 µF。据此把 3V6_PRE 改为 2×47 µF、1P3_RF 改为 4×47 µF。
  - USB3320 VBAT 与 VDD33 并接 3.3 V 合法，VDD33 需 2.2 µF。
- 附带发现并修复：
  - 页面内容溢出 A3，`kisch.py` 改为按内容自适应 A3–A1 纸张。
  - `Device:Q_NMOS/Q_PMOS` 的引脚号与 SOT-23 焊盘不对应，改用 2N7002/BSS84 符号。
- 文档：
  - pascal-sdr-pcb skill 的 RF 座改为 GPPO-JHD12 为主。
  - LPDDR4 ZQ 描述改为只有 ZQ0（A8 NC）。
  - power-budget 中 TPS82085 VFB 改 0.8 V。
  - schematic-hierarchy 删除 USB_C2 总线，GNSS 总线改为 5 个成员。
- 复核：conncheck 0 冲突/短路/开路；selftest 242 网 0 问题；ERC 余 2 error + 4 warning，全部为良性 pin_to_pin。
- 第二轮修改文件：
  - `hardware/kicad/tools/kisch.py`、`gen_frame.py`、`frame_data.py`
  - `pages/p01 p02b p03 p04 p06 p08 p09 p10 p11 p12 p13 p14.py`
  - `.cursor/.agents` 下 `skills/pascal-sdr-pcb/*`、`docs/specs` 中 LPDDR4/ZQ 相关 5 篇、`power-budget-2026-09-25.md`、`schematic-hierarchy-2026-10-09.md`
  - `.pcba-workflow/circuit-review.md`

## 第三轮：TX 偏置按 ADI 开发板 + 其余待办（用户：“TX 偏置电感 参考adi开发板，其它继续”）

逐项见 `.pcba-workflow/circuit-review.md`“修复记录（第三轮）”。要点：

- 决定：
  - TX 扼流按 ADRV9009-W/PCBZ 选用 Murata LQW18AN43NJ00D（43 nH 0603），1.8 V 侧接 100 nF。
  - 核对 EVB 时发现 p10 巴伦接反：芯片差分原接在 TCM1-83X+ 的单端侧 3/2，且偏置要穿过串联电容。已按 EVB 拓扑重画六条链：差分接 SEC 5/4，偏置电感直接馈到 TXn_P/N，单端侧经 18 pF 隔直后进 π 再到 GPPO。
  - F9P RF_IN 前加 47 pF 串联隔直 + π 预置位，兼作 GNSS SAW 匹配位。
  - GNSS_PPS 分压后约 1.49 V，进 AD9545 REFB 合规，保持不变。
  - VCXO_VT 按 EVB 加 0 Ω + 330 nF DNP。
  - TPS72012 BIAS 由 5V_DIG 经肖特基二极管供电并加 10 µF 保持，保证 VIN ≤ VBIAS。
  - MPM3860 CF 39 pF；TPS25730、TPS709、TPS65400、RTC 电容按 DS 改值和封装。
  - TPD1E10B06 改用 DPY0002A 封装。
- 固件约束：AD9528 用 4 线 SPI；9009 GPIO_3P3 配置为输出低；SD 设备树 `disable-wp`。
- 目检：导出 PDF 逐块放大检查了 03（整页重排）、02b、04、10、11、12，修正了文字重叠和框体重叠（12 页 SK6805 框原与 I2C0 框重叠）。
- `pagekit`：横向电源符号文字改为居中放在箭头外侧；PWR_FLAG 连线 12.7 mm；`part()` 新增 `vdy`。`kisch.write` 遇文件锁会重试。
- 复核：conncheck 3655 意图脚 0 问题；selftest 242 网 0 问题；ERC 2 error + 4 warning，均为良性。
- 本轮修改文件：
  - `hardware/kicad/lib/pascal.kicad_sym`（TCM1-83X+ pin 1）
  - `hardware/kicad/tools/pagekit.py`、`kisch.py`
  - `pages/p01 p01b p02 p02b p03 p04 p08 p10 p11 p12.py`
  - 重新生成 `hardware/kicad/pascal-sdr-min/*.kicad_sch`
  - `.pcba-workflow/circuit-review.md`

## 待办

- p10 射频 π / DNP 位与 p11 GNSS π 的取值：等工作频段确定后定值。
- 改动尚未提交，等用户指示。

## 第四轮：其余页面目检（用户：“继续”）

- 目标：对 01/01b/02/05/05b/06/07/09/13/14 逐块目检，并修正重叠和出框。
- 只改版面位置，连接不变。各页改动见 `.pcba-workflow/circuit-review.md` 的“第四轮”。
- 事故与教训：用 PowerShell `[IO.File]` 按 GBK 读写 `p09.py` / `p13.py`，把 UTF-8 中文行写坏了。已用 HEAD 版本和生成的 `.kicad_sch` 里的文字逐行恢复，并核对过所有中文行。以后改 pages/*.py 只用编辑工具，或用 UTF-8 的 Python 脚本。
- 复核：conncheck 3655 个意图脚，0 问题；selftest 242 网，0 问题；ERC 2 error + 4 warning，均为良性。
- 14 页：页首说明文字原来压在页标题上，已下移到 g(20)。
- 小瑕疵（暂不处理）：09 页 U0902 VCC 脚的 “1.8V_DIG” 文字，末尾与 CS_ADRV 竖排标签轻微相碰。

## 第五轮：标签互压清理 + KiCad 10 原生格式（用户报 07 页压字与“旧版本”提示）

- 目标：全量排查不同标签/文字互相覆盖；评估让生成器直接输出 KiCad 10 新格式。
- 格式结论：可以，已切换。
  - `kisch.py` 文件头改为 `(version 20260306)` / `generator_version "10.0"`，与 KiCad 10.0 保存结果一致；打开不再提示“较旧版本”。
  - KiCad 10 把 bus alias 移到工程文件 `schematic.bus_aliases`，图纸里的 `bus_alias` 会被丢弃。只跑 `kicad-cli sch upgrade` 会丢别名、打断层次总线，所以不能单靠它。现由 `gen_frame.update_project` 写入 `.kicad_pro`（27 个别名），`kisch._tail()` 不再输出 `bus_alias`。
  - 等价性：新旧输出网表一致（4256 引脚 / 1281 网络）；KiCad 重新保存后仅引脚 UUID 不同；ERC 不变。
- 压字检查：新增 `D:\pascal-build\overlap.py`（PyMuPDF 取 PDF 文字框，去重、收缩框体后求交）。初扫 15% 阈值 157 处，最终 3% 阈值 0 处。
  - 通用修复：`pagekit.part()` 位号/型号放在符号图形（矩形、单元标题文字）之上；`Sym.top()` 读取 `symgeom.graphics()`；`power()` 横向值文字抬离导线；页标题 g(13)；单线网络接口块不重复列名。
  - 分页修复：01/02/02b/03/04/07/09/11/12/13/14 的元件间距、桩线长度（相邻两路电源错开 `n=1`/`n=4`）、`dy` 位号上移、外框尺寸。11 页 1T45 的 VCCB 改为横向标签；04 页 BAT54S 右移；02b C0392 并入 VCCINT MLCC 一排；07 页 U0701C 下移。
- 回归：conncheck 3655 引脚 0 问题；selftest 242 网 0 问题；ERC 2 error + 4 warning（已知 pin_to_pin）。
- 修改文件：`kisch.py`、`gen_frame.py`、`conncheck.py`、`symgeom.py`、`pagekit.py`、`pages/p01 p02 p02b p03 p04 p07 p09 p11 p12 p13 p14.py`、`pascal-sdr-min.kicad_pro`、全部 `.kicad_sch`。
- 待办：overlap.py 只查文字与文字，文字压图形（箭头、框线）仍需目视；可考虑把 overlap.py 收进 `hardware/kicad/tools/`。未提交。
