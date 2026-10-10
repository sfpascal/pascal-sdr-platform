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
| 符号库 | **齐（10-08 补完）** | 自建 34 个符号（10-08 第二轮 +`REF3425IDBVR`）+ KiCad 官方库；见 §2 |
| 封装库 | **齐（10-08 补完）** | 自建 22 个封装（MPSoC、LPDDR4、9009、M.2、FX23L、GPPO、Type-C、`NXS0506GU` SOT1161-1、`TUSB1044` RNQ0040A 等） |
| 锁料核验 | **未过** | `sourcing-lock.csv` 35 行（10-08 晚）：1 `PASS`（`NXS0506GU`）+ 33 `USER_REVIEW` + 1 `BLOCKED`（`AD9545BCPZ` 缺货）；引脚核验 11 / 35；主芯片（MPSoC / 9009 / AD9528 / LPDDR4 等）尚未写入 |
| **PCB 文件** | ~~不存在~~ **10-10 已生成** | `pascal-sdr-min.kicad_pcb` 82 × 96 mm 试排起点（由 100 × 98 两轮缩板）（全部器件、网络、HDI 规则，DRC 0 错误），坐标见 [`board-outline-floorplan-2026-10-10.md`](board-outline-floorplan-2026-10-10.md) |
| **壳体** | **空** | `enclosure/` 只有占位文件；射频口坐标（布局的首要输入）未出 |

## 2. 符号缺口（画原理图前要补）

KiCad 10 官方库已有：`TPS25730D`、`STM6601`、`TPS2116DRL`、`STM32G071EBYx`、`ZED-F9P`、`PCA9306`、`SN74LVC1T45`、`LP5907`、`TPS62913`、`RV-3028-C7`、`TMP1075`、`TPD2E2U06`、`TVS2200`、`TC2050`、`TC2030-NL`、`DM3AT`。

**10-08 已补完**（`gen_pascal_lib.py` 生成，引脚逐颗对手册；ERC 冒烟只有不连线的预期违规）：

| 器件 | 符号 | 封装 | 依据 |
|---|---|---|---|
| `TPS2552DBVR-1` | `pascal:TPS2552DBVR-1` | `SOT-23-6` | tps2552 p5（EN 低有效） |
| `TPS22918DBVR` | `pascal:TPS22918DBVR` | `SOT-23-6` | tps22918 p3 |
| `TPS3808G01DBVR` | `pascal:TPS3808G01DBVR` | `SOT-23-6` | tps3808 Table 5-1（新入库） |
| `REF3425IDBVR`（10-08 第二轮） | `pascal:REF3425IDBVR` | `SOT-23-6` | ref34xx SBAS804G Table 5-1 p4（OUT_F / OUT_S、GND_F / GND_S 分开出脚） |
| `ADT1-1+`（10-08 第二轮） | 官方 `Transformer:ADT1-1`（已核脚 1 / 3 / 4 / 6） | 官方 `RF_Mini-Circuits:Mini-Circuits_CD542_H2.84mm`（已对 Rev F 焊盘图） | ADT1-1+ Rev F |
| `TPS72012QDRVRQ1` | `pascal:TPS72012QDRVRQ1` | `pascal:TI_DRV0006A_WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm`（EP = 7；10-08 封装审计替换官方件） | tps720-q1 p3 / DRV0006A p25–26 |
| `TPS70918DBVR` / `TPS70930QDBVRQ1` / `TPS70933DBVR` | 各一个，共用 `TPS70933.csv` | `SOT-23-5` | tps709 Table 5-1、tps709-q1 Table 4-1（新入库）。**只适用无后缀 TPS709**：709A / 709B 的 DBV 引脚不同 |
| `NXS0506GU` | `pascal:NXS0506GU` | **自建** `pascal:Nexperia_SOT1161-1_XQFN-16_1.8x2.6mm_P0.4mm` | NXS0506 Rev 4.1 Table 3；Nexperia SOT1161-1 回流焊盘图（矢量取坐标） |
| `TUSB1044RNQR`（C2 预留） | `pascal:TUSB1044RNQR` | **自建** `pascal:TI_RNQ0040A_WQFN-40-1EP_6x4mm_P0.4mm_EP4.7x2.7mm` | tusb1044 p3–5、p65–67 |
| `SN74LVC2G17DCKR` | 官方 `74xGxx:74LVC2G17`（已核 DCK 引脚） | `pascal:TI_DCK0006A_SC-70-6`（官方符号无默认封装，放置时指定；10-08 改 TI 焊盘） | sn74lvc2g17 p3 |
| `SHT40` | 官方 `Sensor_Humidity:SHT4x`（已核） | 官方默认 `Sensirion_DFN-4_1.5x1.5mm_P0.8mm_SHT4x_NoCentralPad` | sht4x §5.4 |
| `Si2302CDS` / `SI2301CDS`、电感、磁珠、`SKRTLAE010`、`FH26W-33S` | 通用符号（`Q_NMOS_GSD` / `Q_PMOS_GSD`、`L`、`FerriteBead`、`SW_Push`、`Conn_01x33`） | 按 `sourcing-lock.csv` 指定 | — |

> 文件纠错：`docs/datasheet/NXS0506/NXS0506-2933463.pdf` 原为 Rev 2（只有 WLCSP 的 `NXS0506UP`），10-08 换成 Rev 4.1（含 `NXS0506GU` XQFN16），另存 `SOT1161-1.pdf`（封装与焊盘图）。

## 3. `sdr-gates` 逐项

| 门禁 | 状态 | 说明 |
|---|---|---|
| `stackup_10l` | USER_REVIEW | 文档 + KiCad 已写入（`pcb_rules.py`，10-10）；板厂回签前保持 USER_REVIEW |
| `hdi_bga_fanout` | USER_REVIEW | PCB 已有、孔径已定；扇出未做 |
| `lpddr4` | USER_REVIEW | 原理图 / PCB 网络已改 `_P/_N`；L5/L8 netclass 已建；等长与 DQMAP 布线后回填 |
| `jesd_gth` | USER_REVIEW | lane 与 `JESD_100` 已就绪；未布线 |
| `clock_sysref` | USER_REVIEW | 方案与 netclass 就绪；未布线 |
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
2. ~~补 §2 的约 8 个符号~~ → **10-08 完成**（另补 `NXS0506GU`、`TUSB1044` 封装；Vivado 复跑同日完成）。
3. 画原理图 01–14 页（工作量最大），同步把主芯片写入 `sourcing-lock.csv`、逐行核引脚。
4. ERC + `$design-and-review-circuit` 审查（时序、POR、9009 `RESETB`、SPI 片选、电平域）。
5. 建 `.kicad_pcb`：板框、叠层、netclass、禁布区 → 布局（数字岛 / 射频岛）→ MPSoC / LPDDR4 / 9009 扇出 → 关键线手工布线。

可与第 3 步并行的预研：在空 PCB 上只放 `XAZU4EV` + `D9WRW` + `ADRV9009` 三个封装做扇出与面积试排，提早验证 95–105 mm 板框是否够用。
