# PCB 布线就绪度审计（2026-10-08）

> **结论：不能开始 PCB 布线（BLOCKED）。** 设计输入（选型、引脚规划、时序、叠层）已基本闭合，但 **14 页原理图全部为空**、**没有 `.kicad_pcb`**、**壳体射频口坐标与板框未定**。按 `pascal-sdr-pcb` 与 Keitark 门禁，布线前必须依次完成：原理图 → ERC / 电路审查 → 封装与锁料核验 → 板框与布局冻结 → BGA 扇出 → 布线。

核查方法：逐文件统计 `hardware/kicad/pascal-sdr-min/` 的元件 / 连线 / 封装数；用脚本比对 KiCad 10 官方库与 `pascal` 库的符号覆盖；读取 `.pcba-workflow/sourcing-lock.csv` 状态列；对照 `.cursor/skills/pascal-sdr-pcb/sdr-gates.md` 各门禁与 `docs/specs` 各专题 Gate 表。

## 1. 分层状态

| 层 | 状态 | 证据 / 缺口 |
|---|---|---|
| 器件选型 | **基本完成** | 主芯片、电源链、时钟、射频、连接器、小器件全部有 MPN（`unlocked-items-audit` §0–§3、`small-parts-lock`、`supervisor-mcu`）。剩 0402 阻容批量锁料 |
| 引脚 / bank 规划 | **完成，需复跑一次** | PS8 已 validate；PL 逐球 v3 Vivado DRC 0。10-08 风扇移出 bank 44 后重新生成了 `pascal_pl_pins.*` 与 `pascal_top.v`，**同日 Vivado 复跑通过**：DRC 0、WNS +0.520 ns / WHS +0.012 ns、SSN Passed，片上功耗 4.14 / 4.77 W（典型 / 最大，50 °C） |
| 上电时序 / POR | **完成** | `power-sequence`（10-08 补 `TPS3808G01`、SSD / OCXO 门控） |
| 叠层与阻抗 | **完成（待板厂回签）** | `JLCH101611Y1-2116`，netclass 见 `stackup-impedance-10l` §6；激光孔 0.125 mm / 盘 0.275 mm；叠孔可做 |
| 布线规则文档 | **有** | `lpddr4-routing-rules-ug583`、`jlcpcb-hdi-prototype-process`、`pl-bank-plan` §7（GTH lane） |
| **原理图** | **0 %** | 14 个子页每页 0.6 KB：元件 0、连线 0。根页只有页框 |
| 符号库 | **约 90 %** | 自建 25 个符号 + KiCad 官方库覆盖大部分；见 §2 |
| 封装库 | **首版齐** | 自建 20 个封装（MPSoC、LPDDR4、9009、M.2、FX23L、GPPO、Type-C 等）；只缺 C2 预留 `TUSB1044` |
| 锁料核验 | **未过** | `sourcing-lock.csv` 32 行：31 `USER_REVIEW` + 1 `BLOCKED`（`AD9545BCPZ` 缺货）；引脚核验 1 / 32；主芯片（MPSoC / 9009 / AD9528 / LPDDR4 等）尚未写入 |
| **PCB 文件** | **不存在** | 无 `.kicad_pcb`；板框只有"近正方形 95–105 mm"的范围，安装孔 / 连接器绝对坐标未定 |
| **壳体** | **空** | `enclosure/` 只有占位文件；射频口坐标（布局的首要输入）未出 |

## 2. 符号缺口（画原理图前要补）

KiCad 10 官方库已有：`TPS25730D`、`STM6601`、`TPS2116DRL`、`STM32G071EBYx`、`ZED-F9P`、`PCA9306`、`SN74LVC1T45`、`LP5907`、`TPS62913`、`RV-3028-C7`、`TMP1075`、`TPD2E2U06`、`TVS2200`、`TC2050`、`TC2030-NL`、`DM3AT`。

需要自建或改用通用符号：

| 器件 | 处理 |
|---|---|
| `TPS2552DBVR-1`、`NXS0506GU`、`TPS22918DBVR`、`TPS3808G01DBVR`、`TPS72012QDRVRQ1` | **自建**（专用引脚） |
| `TPS70918` / `TPS70930` / `TPS70933`（同一 SOT-23-5 引脚） | 自建 1 个 `TPS709xx` 符号，三颗共用 |
| `SN74LVC2G17DCKR`、`SHT40` | 先查官方库通用名（`74LVC2G17`、`SHT4x`），没有再自建 |
| `Si2302CDS` / `SI2301CDS`、电感、磁珠、`SKRTLAE010`、`FH26W-33S` | 通用符号（`Q_NMOS_GSD`、`L`、`FerriteBead`、`SW_Push`、`Conn_01x33`）+ 指定封装 |

## 3. `sdr-gates` 逐项

| 门禁 | 状态 | 说明 |
|---|---|---|
| `stackup_10l` | USER_REVIEW | 叠层、netclass 已定；KiCad 板设置还没建；板厂回签前保持 USER_REVIEW |
| `hdi_bga_fanout` | BLOCKED | 规则与孔径已定，无 PCB 文件 |
| `lpddr4` | BLOCKED | 规则文档有；无原理图 / PCB；DQMAP 布线后回填 |
| `jesd_gth` | BLOCKED | lane 映射已定（`pl-bank-plan` §7.1）；原理图 08 页 lane 表未画 |
| `clock_sysref` | BLOCKED | 方案已定；无原理图 |
| `rf_match` | BLOCKED | **主射频天线频段 / 型号未定**（`unlocked-items-audit` §5 #2），9009 s1p 未到 |
| `pdn_sequence` | PASS（文档层） | EN / PG 链、POR、门控已定；原理图实现后复核 |
| `firmware_pin_contract` | USER_REVIEW | MIO / PL 表已更新；框架 §14 需随 10-08 的 MCU / 风扇变动同步 |
| `fab_jlc_hdi_proto` / `bringup_seq` | 未到 | 发板阶段 |

## 4. 需用户决定（挡布局）

1. **壳体射频口坐标 + 板框尺寸**（`unlocked-items-audit` §5 #1）：决定 8 个 `GPPO-JHD12` 的板边位置、M.2 与 FX23L 的排布，是布局的第一输入。
2. **主射频天线频段 / 型号**（§5 #2）：决定匹配网络与 `rf_match` 门禁。
3. GNSS 天线型号（§5 #3）：决定馈电限流值，可在原理图阶段先按 `TPS2552` 210 kΩ 放置。

## 5. 文档不一致（顺带发现）

- `pascal-sdr-pcb` 技能"冻结基线"仍写射频座 `JL-SSMP-JHD02B`；10-05 用户已改为 `GPPO-JHD12` ×8（`JL-SSMP-JHD02B` 作第二货源）。
- 技能写"原理图 07 页必须有 GTH lane 表"；实际工程分页中 GTH 是 `08_gth_gtr`。
- `te0820-xazu4ev-lpddr4-reference` 第 76 行称 TE0820 的 CPLD 做电源时序，实际不做（见 10-08 会话）。
- `unlocked-items-audit` 开头写"15 页原理图"，实际 14 个子页 + 1 个根页。

## 6. 建议顺序

1. 用户给出壳体射频口坐标 / 板框（可先给 2D 草图）与天线频段。
2. 补 §2 的约 8 个符号（Vivado 复跑已于 10-08 完成）。
3. 画原理图 01–14 页（工作量最大），同步把主芯片写入 `sourcing-lock.csv`、逐行核引脚。
4. ERC + `$design-and-review-circuit` 审查（时序、POR、9009 `RESETB`、SPI 片选、电平域）。
5. 建 `.kicad_pcb`：板框、叠层、netclass、禁布区 → 布局（数字岛 / 射频岛）→ MPSoC / LPDDR4 / 9009 扇出 → 关键线手工布线。

可与第 3 步并行的预研：在空 PCB 上只放 `XAZU4EV` + `D9WRW` + `ADRV9009` 三个封装做扇出与面积试排，提早验证 95–105 mm 板框是否够用。
