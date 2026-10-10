# 2026-10-10（10）电感与大体积器件缩小评估 + 落地

- 日期：2026-10-10
- 会话：评估已有电感及体积较大元件选型，功率 / 功能满足下取最小；用户确认后落地
- 目标：逐项给出"可换 / 需重核 / 保持"及依据；按用户选择改生成器、库、锁料表与文档

## 做了什么

### 评估

- 按 `.kicad_pcb` courtyard 与锁料表列出全部电感 / 磁珠和 ≥ 12 mm² 器件（73 种）。
- 用嘉立创接口按电感值、I<sub>sat</sub>、I<sub>rms</sub>、DCR 过滤候选；查磁珠、聚合物钽、XO、肖特基、TVS、巴伦、LDO、ADS7953 封装变体。
- 核主芯片手册：`TPS62913` Table 8-4（列有 `DFE322520FD-2R2M=P2`）、`TPS62916` Table 7-4（最小 4 × 4）、`TPS65400` 默认限流 6 A / 3 A（+25 %，PMBus 不接）、`TPS25730` §8.5（肖特基无参数要求）、`TPS7A94` 压差、YXC YSO110TR 抖动。
- MLCC 偏压曲线：Murata / Samsung / LCSC 页面不可取（JS / 维护），1210 组只给定性结论并注明未核。

### 落地（用户选 A 档全部 + B 档只做 C0290 + Y0404 用 2016）

| 位号 | 原 → 新 |
|---|---|
| L0203 / L0204 | `IHLP2525CZER100M01` → Würth `74438357100`（官方 `L_Wuerth_MAPI-4030`） |
| L0302 / L0303 / L0305 | `74438356022` → Murata `DFE322520FD-2R2M=P2`（L0304 3V3_SSD 保留 4020） |
| L1203 | `LQH3NPN100MMEL` → `DFE201610E-100M=P2`（官方 `L_Murata_DFE201610P`） |
| FB1201 | `BLM31KN121SN1L` → `BLM18KG121TN1D` |
| D0103 / D0104 / D0116（DNP） | `SS34` SMA → Nexperia `PMEG4030ER` SOD-123W |
| C0390 / C0392（DNP） | `6TPE220MI` D → `2R5TPE220MLB` B（值 220uF/2.5V） |
| C0290 | `10TPB220ML` D → KEMET `T520B227M006ATE025` B（值 220uF/6.3V） |
| C0211 | `TPS65400` SW1 C<sub>Roll</sub> 33 pF → **18 pF** |
| Y0404 | `VCC1-H3D-33M3333000` 7050 → YXC `OT201633.3333MJBA4SL` 2016（符号改 `Oscillator:ASE-xxxMHz`） |

- 焊盘核对：Würth 74438357100 推荐焊盘 1、Murata DFE201610E 推荐焊盘都与 KiCad 官方件一致，直接用官方封装与 3D；YXC 2016 按 YSO110TR p2 新建 `pascal:Oscillator_YXC_YSO110TR_2.0x1.6mm`（0.9 × 0.8，中心 ±0.7 / ±0.55），3D 由 `gen_box_step.py` 生成。PMEG4030ER 脚 1 = K，与 `Device:D_Schottky` 一致。
- SW1 补偿：手册 p23 Table 3 反推原值（F<sub>C</sub> 40 kHz、C<sub>O</sub> 220 µF、R<sub>LOAD</sub> 5 V / 2.3 A、ESR 40 mΩ）；新件容量不变，R<sub>C</sub> 287 k / C<sub>C</sub> 1.5 nF 不变，C<sub>Roll</sub> = 25 mΩ × 220 µF / 287 k = 19.2 pF → 18 pF（极点 30.8 kHz 对 ESR 零点 28.9 kHz）。
- 落地时发现评估文档里 `74438357100` 的 I<sub>sat</sub> 4.6 A 是分销商参数，Würth 手册为 3.0 A（10 %）/ 5.95 A（30 %）；最坏限流 3.75 A < 30 % 点，判据仍满足，已在评估文档 §2.1 更正。

## 决定与约束

- 关键判据：`TPS65400` 不接 PMBus → 电感按默认限流 × 1.25 不硬饱和选，SW1 / SW2 的 IHLP2525 保持；`TPS62913` #3（3V3_SSD）峰值 × 1.2 超 DFE322520F 余量，保留 4020。
- C0290 用 KEMET 料，偏离"钽只用库存"原规则，用户 10-10 批准；`6TPE220MI` / `10TPB220ML` 库存全部转备件（D 壳焊盘已不兼容）。
- B 档 ADS7953 QFN、TC1-1T+ 巴伦、NCV59744 → TPS7A94 不做。

## 改动文件

- 生成器：`hardware/kicad/tools/pages/p01.py`、`p01b.py`、`p02.py`（`channel()` 加 `Lfp`；C0290、C0211）、`p02b.py`、`p03.py`（`buck62913()` 加 `Lfp`）、`p04.py`、`p12.py`；`frame_data.py`（02 / 02b / 01 / 04 页框说明）。
- 库：`hardware/kicad/lib/tools/gen_pascal_lib.py`（2016 XO 封装）、`gen_box_step.py`（2016 外框）；生成 `pascal.pretty/Oscillator_YXC_YSO110TR_2.0x1.6mm.kicad_mod`、`pascal.3dshapes/Oscillator_YXC_YSO110TR_2.0x1.6mm.step`。
- 原理图：重新生成全部 `.kicad_sch`（`.kicad_pro` 已还原）。
- 锁料表：`hardware/kicad/tools/sourcing_lock.py`（`TANTALUM` 值→型号表）；`.pcba-workflow/sourcing-lock.csv`（上述 8 行改料、`74438356022` 行拆出 L0304、FB1201 并入 `BLM18KG121TN1D` 行、33 pF 行删除并入 18 pF 行）。
- 手册：新增 `docs/datasheet/74438357100/`、`DFE201610E/`、`PMEG4030ER/`（PDF + README）；改 `OT322524MJBA4SL/README.md`（补 2016 焊盘、Y0404，原写的 X0401 改为 Y0601）、`docs/datasheet/README.md`。
- 文档同步：
  - 电源树 `power-tree-and-sequence-2026-10-08.html`：SS34 → PMEG4030ER（三处）+ 页首 10-10 缩小选型说明；电感 / 钽型号原本不在电源树中，轨、电压、时序不变。
  - 时钟树 `clock-tree-2026-10-10.html`：Y0404 型号、频差、抖动、边沿、来源手册（四处）。
  - spec：`compact-parts-eval`（状态、§2.1 更正、§4.2 补偿结果、§6 封装、§12 落地记录）、`small-parts-lock`（页首汇总、§0 肖特基行、§1 肖特基、§3.1 SW3/4 与限流复核、§3.2 TPS62913、§3.4 L3）、`passive-cap-policy` §3.2 / 采购口径、`power-budget`（PS_REF_CLK 电流、§7 TPS62913 电感、SW1 C<sub>Roll</sub>）、`footprint-audit`（新增 §2.x）、`power-architecture`、`port-tvs`、`surge-protection-review`、`handheld-terminal-min-system`（风扇磁珠、SS34、PS_REF_CLK）、`minimum-system-hardware-framework`、`ps-mio-plan`、`io-interface-audit`、`boot-mode-bank503`、`adrv9009-supply-noise`、`amoled-power-sgm3833`、`mpsoc-core-power`、`current-bom-min-system-map`；`docs/specs/README.md`、`docs/CATALOG.md` 条目改为已落地。
  - 已查无需改：`power-sequence-*`（时序 / 使能不变）、`mpsoc-decoupling-*`、`mpsoc-pdn-layout-*`（VCCINT 钽容值不变，仅换壳）、`adrv9009-clock-chip-selection` / `ad9528-*` / `vcxo-*` / `ocxo-*`（未动 9009 时钟链）、`schematic-hierarchy-*`（页面结构不变）。
  - 保留原文（历史快照，不改）：`bom-audit-2026-09-23`、`schematic-readiness-2026-09-24 / 10-01`、`kicad-library-readiness-2026-10-01`、`unlocked-items-audit-2026-10-07`、`xazu4ev-min-system-feasibility`。
- 本机临时（不入库）：`D:\pascal-build\deps\apply_compact_1010.py`（锁料表改行）、`docsync_compact_1010.py` / `docsync_compact_1010b.py`（文档替换）、`lock_before_compact.csv`（备份）、下载的 PDF 与渲染页。

## 复核

- selftest 242 网 0 问题；conncheck 4032 意图引脚 0 问题；ERC 0 错误 / 4 基线警告；导出 PDF 目视 C0290 型号标注无压字。
- 锁料表：`refresh` 无告警、未入表贴装件 0；`add` 新增 0；校验器 216 行，PASS 208 / BLOCKED 7（原 8，Y0404 解除）/ USER_REVIEW 1；10 板合计 USD 32 384.56（+8.2）。剩余 BLOCKED 均为用户已定的直购 / 贸易商件。
- `check3d` 91 种 verified，但只覆盖板上现有封装；新封装待 PCB 更新后再跑。

## 未闭合

- **KiCad GUI"从原理图更新 PCB"**（新封装：MAPI-4030、DFE322520F ×3、DFE201610P、BLM18KG、SOD-123W ×3、3528 ×3、2016 XO），然后跑 `pcb_3d.py` 与 `sourcing_lock.py check3d`。
- KEMET T520 手册服务器断连未入库（参数取自 LCSC：220 µF / 6.3 V / 25 mΩ @ 100 kHz / B 3528-21），Panasonic `2R5TPE220MLB` 型号页未单独下载。
- `74438357100` 嘉立创库存 296（10 板需 20），下单前复查。
- 首板实测 SW1 负载阶跃（补偿仍为初值）。
- 1210 MLCC 若要动，先用 SimSurfing 逐颗算偏压后有效容量。
