# 2026-10-09 — 02b ADS7953 + power-budget 回填 + 开画 03

**目标**：精修 02/02b 并补 ADS7953；反馈/补偿初值写入 power-budget；开始画 03 射频/时钟电源。

## 决策与约束

- ADS7953 ch0 = **SYS**（非 VIN），与 io-interface-audit 10-08 一致；Range 1 + `REF3425`；+VA=`3.3V_DIG`，+VBD=`VCCO_HD_3V3`；SPI=`ADC_SPI`；ch15=`ILM`。
- `TPS62913` / `TPS62916` / `NCV59744` 反馈 V<sub>FB</sub>=0.8 V；1P3 设 **1.315 V**（3.16k/4.99k）。
- 新增符号/封装：`TPS62913RPUR` + `TI_RPU0010A`；电感 `L_Wurth_WE-MAPI_4020`（74438356022）。
- selftest：251 nets，跨页问题 0。

## 变更文件

- `hardware/kicad/tools/pages/p02b.py` — 布局疏通 + ADS7953/REF3425 通道表
- `hardware/kicad/tools/pages/p03.py` — 新建：62916 / 62913×3 / NCV59744×6 / 9009 磁珠
- `hardware/kicad/tools/pages/p02.py`、`pagekit.py`、`__init__.py`
- `hardware/kicad/lib/` — TPS62913 符号、RPU 封装、Würth 电感
- `docs/specs/power-budget-2026-09-25.md` §7.1 反馈/补偿表
- `docs/specs/schematic-hierarchy-2026-10-09.md`
- 生成页：`02b_power_core.kicad_sch`、`03_power_rf_clk.kicad_sch`

## 未决 / 下一步

- 03 页二阶 LC / 补偿微调、首板标定 1.315 V
- 用户未决：第二颗 TPD4E02B04 BOM、Nano-Fit 脚位、USB-C shield、PG 门限漏电
- 下一页：04 时钟链或继续精修 03 间距
