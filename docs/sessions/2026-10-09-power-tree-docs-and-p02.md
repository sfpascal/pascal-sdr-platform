# 2026-10-09 电源树文档复核 + 原理图 02 / 02b

**目标**：按已画 01/01b/01c 更新电源树与相关设计文档；继续画数字电源页。

## 决定与修正

- **01b eFuse OVLO 分压**：初版误画 `1.49 MΩ / 196 kΩ`（阈值约 10.3 V，PD 9 V 会误切）。已改为文档口径 **`2.49 MΩ / 196 kΩ` → 16.4 V**。
- **eFuse OUT 侧**：按 TPS25947 手册 p60/p63 补 **D0116 `SS34`（DNP）+ OUT 1 µF/50 V + IN 100 nF/50 V**。
- **01 拆页后文档同步**：`power-tree-and-sequence` HTML 页号改为 01/01b/01c/02/05/06 等；eFuse 行补分压与肖特基说明。
- **现行文档过时项**：
  - `pwr-stm6601-tps25947` §3：OVLO 接地 / EN 直连作废，改为 small-parts-lock §1 接法。
  - `handheld-terminal-min-system` 已决表「OVLO 接地」加删除线说明。
  - `minimum-system-hardware-framework`：`NCV59748`→`NCV59744`；`CVS-04TB` 拨码 10-08 已取消。
  - `README` / `vcxo-crystek-cdi` / `small-parts-lock` / `surge-protection-review`：换料与肖特基已画回填。
- **02 页拆成 02 / 02b**（与 01 同理，A3 放不下）：
  - 02：`TPS65400` 四路 + `PG_PU` + `5V_BIAS` + ENSW 分压。
  - 02b：`MPM3860` + `TPS82085` ×7 + `TPS72012` + `TPS22918`（VCCO_HD）+ EN/PG 链。
  - 新层次口 `PG_CORE.ENSW3`（02b 上 PG#7 ∧ PG#4 线与 → 02 页 ENSW3）。
- **ADS7953 + REF3425** 尚未画进 02b（通道表与 ILM 入口下一轮补）。

## 文件

- 原理图脚本：`pages/p02.py`、`pages/p02b.py`；`pagekit.py`（RAILS 扩数字轨、`dy`、二极管 DNP、L/CP）。
- 生成页：`02_power_digital.kicad_sch`、`02b_power_core.kicad_sch`；`frame_data.py` / `M1_power` / 总图 / `.kicad_pro`。
- 文档：电源树 HTML、hierarchy、readiness、vin-protection、pwr-stm6601、handheld、framework、README、small-parts-lock、surge-review、vcxo。

## 校验

- selftest：251 跨页网络，0 问题。
- ERC：空页 dangling 仍在；预期 pin_to_pin（VIN/SYS PWR_FLAG、PPHV）；02b 曾出现 PG_PU↔GND 同网（47k 与 FB 同分列），已把 47k 右移。

## 下一步

- 目视精修 02 / 02b 布局（通道符号与补偿网络仍挤）。
- 02b 补 ADS7953 + REF3425 与 ILM / 分压通道。
- 反馈电阻与补偿初值回填 `power-budget` §6 / `passive-cap-policy`。
- 画 03 射频 / 时钟电源。
