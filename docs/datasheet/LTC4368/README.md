# LTC4368（ADI 过压 / 欠压 / 反压保护控制器，双向断路）

- `LTC4368.pdf`：Rev. C，analog.com 下载（2026-10-08）。
- 库存件丝印 **LTGTJ = `LTC4368-2`**（MSOP-10，手册 p3 订货表；-1 版丝印为 LTGTG）。
- 关键值：工作电压 2.5–60 V，保护范围 −40 V…+100 V；UV / OV 门限 0.5 V ±1.5 %；正向断路 50 mV（40–60 mV）；反向断路 −3 mV（−1 至 −5 mV，-2 版）；栅驱 GATE − VOUT 典型 10.8 V（5.5–13.1 V）；上电与故障恢复延时 32 ms；静态电流 80 µA。
- 评估：`docs/specs/vin-protection-stock-eval-2026-10-08.md`。
