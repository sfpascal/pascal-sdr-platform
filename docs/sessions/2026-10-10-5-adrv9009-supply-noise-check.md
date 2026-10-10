# 2026-10-10 ADRV9009 模拟电源噪声 / PSRR 复核与整改

- 日期：2026-10-10
- 会话：布局布线卡点总结 + ADRV9009 低噪声 LDO 复核与整改
- 目标：检查现有射频电源方案是否满足 ADRV9009 对模拟轨纹波和噪声的要求；不满足则按用户选的方向改原理图

## 审计结论

原方案**不是**“每路模拟轨都有高 PSRR 超低噪声 LDO”：

| 轨 | 原方案 | ADI 评估板 ADRV9009-W/PCBZ | ADI 量产 SOM ADRV9009-ZU11EG（`power_map.pdf`） |
|---|---|---|---|
| VDDA1P3_ANLG（含 RF_SYNTH / CLOCK_SYNTH / RF_LO / VCO_LDO） | `TPS62916` 1 MHz 直出 + 铁氧体，无 LDO | buck 直出 + 铁氧体（`ADP125` 位 DNI） | `ADP5054` 1.65 V → **`ADP1763-1.3`**（每颗 9009 一颗） |
| VDDD1P3_DIG | 与 ANLG 同一 buck，铁氧体分开 | 同左 | 独立 buck 直出 |
| VDDA1P8_TX / BB | `NCV59744`（2V1_PRE） | buck 直出 + 铁氧体 | **`ADM7154-1.8`** |
| VDD_INTERFACE | 与 VDDA1P8_BB **同网**，无铁氧体 | 独立 buck 通道 | 1.8 V 数字轨 |
| VDDA_3P3 | 3P3V_CLK1 经 BLM18KG471 | buck / LDO | `ADP124` |

发现（按严重度）：

1. **Major**：合成器 / VCO 六个脚直接并在 `VDDA1P3_ANLG`，违反 UG-1295 p115 与 DS Fig. 437 的隔离要求。
2. **Major**：1.3 V 模拟无后级 LDO，`TPS62916` 1 MHz 残余纹波会在 LO 上形成 ±1 MHz 杂散。
3. **Medium**：VDDA1P8_BB 与 VDD_INTERFACE 同网。
4. **Medium**：DIG 与模拟共 buck。
5. **Minor**：`NCV59744` 宽带噪声比 ADM7154 级高一个数量级以上。
6. **Minor**：铁氧体 + MLCC 谐振未阻尼。

## 决策（用户选择）

- **方案 A**：照 ADI SOM——新增 `TPS62913` #4 出 `1V65_PRE`，经磁珠进 `ADP1763-1.3`（3 A，2 µVrms）出 `VDDA1P3_ANLG`；`TPS62916` 只带 9009 数字。
- **1.8 V 升级**：`1.8V_TX` / `1.8V_BB` 改 `ADM7154-1.8`；因其 VIN ≥ 2.3 V，`2V1_PRE` 提到 `2V5_PRE`（10.7k / 4.99k，2.515 V）。
- 无论哪个方案都改：合成器 / VCO 六个脚各走一路 0 Ω；`VDD_INTERFACE` 从 `1.8V_BB` 经 `BLM18KG471`（FB0305）分出。
- 时序：`RF_EN` 同开 DIG buck 与 1V65 buck → 两 PG 线与 `PG_1P3` → `ADP1763` EN → 其 PG `PG_1P3A` → ADM7154 ×2 + 3P3V_CLK1 + 3P3V_VCXO。满足 DS p99（DIG 先于 / 同时于模拟 1.3 V，1.8 / 3.3 V 在后）。
- PCB：自动试排在 100 × 98 mm 放不下（100 × 99 可放）；**用户定板框保持 100 × 98，PCB 不重排**，新器件手工布局时从原理图导入。
- 位号：03 页电容增加 12 颗，为不撞号把 04 页电容起号 C0450 → C0465、05 页 C0500 → C0510。
- 顺带修正：`TCM1-83X.csv` pin 1 恢复为 `GND`（与已提交库和 10 页接法一致；此前 CSV 与库不一致，重生成库会把 pin 1 变成 no_connect）；power-budget §7.1 `TPS62916` R<sub>top</sub> 笔误 3.16 k → 3.21 k（与原理图一致）。

## 验证

- `gen_pascal_lib.py` 重生成：只新增 `ADP1763ACPZ-1.3-R7`、`ADM7154ACPZ-1.8-R7` 两个符号；封装用 KiCad 自带 `VQFN-16-1EP_3x3mm_P0.5mm_EP1.6x1.6mm`（EP 17）与 `DFN-8-1EP_3x3mm_P0.5mm_EP1.65x2.38mm`（EP 9）。
- `gen_frame.py` 重生成 25 张图；`selftest` 242 网 0 问题；`conncheck` 4031 脚 0 缺失 / 冲突 / 短路 / 开路。
- `kicad-cli sch erc`：0 错误 / 4 警告（与基线相同）。
- 导出 PDF 压字检查 0 处（中途修了第二排 PWR_FLAG 与长网名重叠：`pagekit.flag` 加可选 `wl` 线长）。

## 文件

- 新增：`docs/specs/adrv9009-supply-noise-2026-10-10.md`（整改权威记录）；`docs/datasheet/ADP1763/`、`docs/datasheet/ADM7154/`（手册 + README）；`hardware/kicad/lib/src/pins/ADP1763.csv`、`ADM7154.csv`。
- 原理图生成器：`hardware/kicad/tools/pages/p03.py`（新拓扑、`ldo7154` / `ldo1763` 助手、`buck62913` 加 `pg_pu`）、`p09.py`（合成器 / VCO 独立网、去耦重分配、VDD_INTERFACE）、`p02b.py`（ADS7953 ch2 改 2V5_PRE 分压 10k / 10k）、`p14.py`（测试点）、`p04.py` / `p05.py`（电容起号）、`pagekit.py`（RAILS、`flag` 线长）、`frame_data.py`、`gen_frame.py`（总图文案）。
- 库：`hardware/kicad/lib/tools/gen_pascal_lib.py`、`pascal.kicad_sym`、`src/pins/TCM1-83X.csv`。
- 原理图输出：`pascal-sdr-min/` 下 02b / 03 / 04 / 05 / 09 / 14 页与根图。
- 文档：`power-sequence`、`power-architecture`、`power-budget`、`small-parts-lock`、`minimum-system-hardware-framework`、`ncv59744-eval`、`docs/CATALOG.md`、`.pcba-workflow/sourcing-lock.csv`（新增 ADP1763 / ADM7154 行；NCV59744 6 → 4；TPS62913 电感 3 → 4；BLM18KG471 2 → 3）。
- 未改：PCB（`pascal-sdr-min.kicad_pcb`）、ADI no-OS。`floorplan_pcb.py --size 100x98 --write` 因放不下器件中途报错，但已先把 PCB 写空；已用 `git checkout` 还原 `.kicad_pcb` / `.kicad_pro`。脚本应在全部放下后再写板（待修）。

## 待决 / 下一步

- `ADP1763` EP 焊盘 1.6 × 1.6 取自 SOM BOM 焊盘名，ADI CP-16-22 封装图未下到，下单前对图核（`USER_REVIEW`）。
- JLC 上 `ADP1763` / `ADM7154` 库存偏少，下单前复查或客供。
- `ADP1763` 最坏 0.7 W：EP 下打满过孔接内层地，远离 9009 / AD9528。
- 首板测 LO 杂散与 `VDDA1P3_ANLG` 纹波；`FB0302` + 22 µF 若有谐振峰，加 RC 阻尼。
- 手工布局开始时用“从原理图更新 PCB”导入新器件并同步位号变化。
- 未同步的次要文档（仍写旧 2V1_PRE / 1.8V_BB+IF / NCV59744 ×6）：`current-bom-min-system-map.md` 等历史审计文件；以 `adrv9009-supply-noise-2026-10-10.md` 为准。
- 12 V / 3 A 档稳态 35.2 W 对 36 W 只余 0.8 W，固件功耗策略需留意。

## 追加：电源树 / 时钟树同步（同日）

- `power-tree-and-sequence-2026-10-08.html`：表头状态、KPI（27 颗稳压器：DC/DC 15、LDO 12；整机 35.2 / 41.8 W）、树图（2V5_PRE → ADM7154 ×2 + FB0305 → VDD_INTERFACE；1P3_RF 只带 DIG；新增 TPS62913 #4 → 1V65_PRE → FB0302 → ADP1763 → VDDA1P3_ANLG → 12 子域）、芯片表、余量表（DIG / ANLG / ADM7154 / AD9545 分行，压差说明）、甘特图、上电 ⑩ / ⑩' 两步、EN/PG 链（PG_1P3 线与 → ADP1763 → PG_1P3A）、下电、待测项、PD 档位表与引用。
- `clock-tree-2026-10-10.html`：AD9545 LDO 改 VIN 2V5_PRE、EN ← PG_2V5；CLK1 / VCXO 的 EN ← PG_1P3A；启动流程同步。
- 功耗合计 33.9 / 40.5 → 35.2 / 41.8 W（低噪声 LDO 后级 +1.3 W，VIN 侧）同步到 `power-budget`、`minimum-system-hardware-framework`、`handheld-terminal-min-system`。
- 本次未提交。
