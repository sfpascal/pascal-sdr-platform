# 2026-10-09 — 精修 03 间距 + 04 时钟 + 05 MPSoC 电源/配置

**目标**：疏通 03 页布局；画完 04 时钟链与 05 MPSoC 核电/配置；selftest 通过。

## 决策与约束

- `AD9528` OUTn：**OUT0**=DEV_CLK、**OUT5**=SYSREF、**OUT6**=FSYSREF、**OUT12**=GTH0、**OUT13** NC。
- `AD9545`：I²C **0x4A**（M4↑ 4.7k / M5↓ 100k / M6 NC）；VDDIOA/B=`1.8V_DIG`；OUT0A HCSL 50Ω + AC → AD9528 REFA。
- 铷钟：π 294∥/17.4串/294∥ → ADT1-1+（脚3信号）→ 49.9Ω → AC+100Ω → BAT54S×2。
- `9FGV0241`：DIF0→`REFCLK.GTR0`，DIF1→`M2.REFCLK`；SMBus 悬空（3.3 V 脚勿接 I2C0）；晶体负载电容 DNP。
- SPI：`SN74AXC4T774`×2 + `74LVC1G125`（VCC=1.8V_DIG，OE̅=`CS_9528`），按 small-parts-lock §4.1。

## 变更文件

- `hardware/kicad/tools/pages/p03.py` — 列距/行距加大；Cin 左移避开 pin stub 竖短路；RF_EN 下拉改到 IC 右侧
- `hardware/kicad/tools/pages/p04.py` — 新建时钟页
- `hardware/kicad/tools/pages/p05.py` — 新建：单元15 核电、单元9 bank503、TPS3808、MODE、TC2050、RTC
- `hardware/kicad/tools/pages/__init__.py`、`frame_data.py`、`gen_frame.py`（层次接口 Y 随内容下移）
- `docs/specs/schematic-readiness-2026-10-09.md`、`schematic-hierarchy-2026-10-09.md`
- 生成：`03_power_rf_clk.kicad_sch`、`04_clocks.kicad_sch`、`05_mpsoc_power_cfg.kicad_sch`

## 验证

- selftest：**251** nets，跨页问题 **0**。

## 未决 / 下一步

- 02b ERC `multiple_net_names`（布局挤）仍可后续精修
- 下一页：**05b** PL IO（`pascal_pl_pins.csv`），然后 06–14
