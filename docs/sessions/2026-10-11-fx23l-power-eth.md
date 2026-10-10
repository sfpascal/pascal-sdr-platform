# 2026-10-11 两座 60 针的 12 V 与底板网口

- 日期：2026-10-11
- 会话：检查两个 60pin 接口是否预留外部 12 V 主电源和底板网口高速口
- 目标：对照 J1301 / J1302 的生成器脚表，确认给底板供电的 12 V 和给底板网口的高速数据是否已经引出。

## 结论

- **没有固定 12 V 输入脚。** 每座电源触点是 P1 + P3 = `SYS`、P2 = `3.3V_DIG`、P4 = `5V_DIG`。`SYS` 是 eFuse 之后的主电源，电压随 PD 为 9 / 12 / 15 V，方向是主板送给底板。`VIN` 和 Nano-Fit `J0103` 都不进这两座。
- **底板网口有两套线。** J1302 的 PS-GTR Lane3（TX / RX / REFCLK）可作 SGMII / 1000BASE-X。J1301 另有 1.8 V RGMII + MDIO，给底板 PHY。GEM3 同一时间只能挂其中一路，另一路改挂 GEM0–2，只改固件。

## 依据

- `hardware/kicad/tools/pages/p13.py`：`fx_power_table()`、`j1301_signal_table()`、`j1302_signal_table()`
- `docs/specs/connectors-fpc-b2b-fan-2026-10-07.md` §2.1 / §2.4
- 未改原理图、未改 PCB

## 待办

- 若底板必须吃固定 12 V（而不是随 PD 变化的 SYS），现有触点不够，要另定脚或另加接口。
