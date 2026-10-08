# 2026-10-09 原理图 01 页（电源入口 / PD / 监管 MCU）

**目标**：在层次框架上画第一张实际原理图（用户选定先画 01 页），并把画图过程做成可重复生成的脚本。

## 决定与约束

- **页图由脚本生成**：`hardware/kicad/tools/pages/` 下每页一个 Python 脚本，经 `gen_frame.py` 写出 KiCad 10 原理图。改图改脚本，不在 KiCad 里手改。生成页在标题栏注释里带 `MARK`，`gen_frame.py` 只覆盖带标记的页，手画页仍受保护。
- **01 页拆成三页**（一张 A3 放不下两路 TPS25730 + 口级保护）：
  - 01 `01_power_entry`：两路 Type-C、TPS25730、TPD2S300 / TPD2E2U06 / TPD4E02B04、TVS2200、SS34。
  - 01b `01b_vin_efuse`：Nano-Fit Option A（LTC4368-2 + LM74700 + SQJQ900E + WSL2726）、eFuse TPS259474L、常电 LDO TPS70933 / TPS70918、开关机 STM6601。
  - 01c `01c_supervisor_mcu`：STM32G071 监管 MCU、上下拉 / 分压、状态灯、TC2030 SWD。
- **新增跨页总线**：`PD_I2C`（01 ↔ 01c）、`EN_SYS_N`（01c 出 → 01b 入）；`PWRCTL` / `SUPV` / `I2C0` / `SYS_PG` / `ILM` 按实际所在页改挂 01b / 01c。selftest：250 个跨页网络，0 问题。
- **电源符号**：电源轨用 `power:VCC`（Value = 轨名），地用 `power:GND`；侧边电源 / 地引脚按边合并成一个正立符号。
- **主要接法**（详细值见各页注释）：
  - TPS25730：RESERVED 接地，DRAIN 不连，FAULT_IN 10k 上拉到 LDO_3V3；ADCIN 分压 100k/5.1k、100k/115k、100k/23.7k、100k/5.1k；PPHV 每口 4 × 10 µF/50 V 1210。
  - Option A 控制脚：RETRY 22 nF 自动重试，FAULT 悬空，SHDN 经 100k 接输入，LM74700 VCAP 100 nF、EN 接 ANODE。已回填 `vin-protection-stock-eval` §6。
  - eFuse：EN 分压 1.00M/174k，OVLO ~~1.49M~~ 2.49M/196k（初版画错成 1.49M，会在 10.3 V 误切；同日下一会话已改），PG 阈值 523k/100k（7.48 V），ILM 665 Ω（5.0 A），dVdt 3.3 nF，ITIMER 2.2 nF；BAT54J 把 STM6601 EN 线与到 EN_SYS_N。
  - STM6601：C_SRD 820 nF（约 8.2 s），PS_HOLD 经 0R 到 `PWRCTL.PSHOLD` 并 4.7k 下拉，INT 10k 上拉到 1.8V_DIG。
  - MCU：PD I²C 2.2k 上拉到 1V8_AON；VIN_SENSE 2.00M/200k + 100 nF；状态灯绿 680R / 红 1.5k，阳极接 3.3V_ALWAYS。

## 文件

- 新增：`hardware/kicad/tools/symgeom.py`、`pagekit.py`、`pages/`（`p01.py`、`p01b.py`、`p01c.py`）；`hardware/kicad/pascal-sdr-min/01b_vin_efuse.kicad_sch`、`01c_supervisor_mcu.kicad_sch`。
- 修改：`tools/kisch.py`（无连接标记、属性位置、DNP、电源符号）、`tools/gen_frame.py`（调用 `pages`、`MARK`）、`tools/frame_data.py`（页与总线）；`01_power_entry.kicad_sch`、`M1_power.kicad_sch`、总图、`.kicad_pro`。
- 文档：`docs/specs/schematic-hierarchy-2026-10-09.md`（拆页、新总线）、`schematic-readiness-2026-10-09.md`（01 已画、§3.3 已定）、`vin-protection-stock-eval-2026-10-08.md` §6、`hardware/kicad/README.md`。

## 校验

- ERC：除空页的 `label_dangling` / `isolated_pin_label` / `unconnected_wire_endpoint` 外，只剩两项预期警告：VIN 的 PWR_FLAG 与 PPHV（双向脚）pin_to_pin；1.8V_DIG 未驱动（02 页画完后消失）。
- 三页 PDF 逐块目视检查，文字 / 符号不重叠。

## 待定 / 下一步

- **第二颗 TPD4E02B04**：C1 口 8 对超速差分需要 2 颗（U0107 / U0108），BOM 目前数量 1，需确认改 2。
- **Nano-Fit 引脚**：暂定 1/2 = +、3/4 = GND，定线束时核对。
- **USB-C 外壳**直接接 GND，是否改 RC / 磁珠接机壳地待结构定。
- **PG 阈值误差**：TPS259474L PGTH 漏电 1 µA 在 523k 上约 0.5 V，最坏 PG 阈值约 8.0 V，仍低于 9 V 最低输入，可接受。
- 下一页：02 数字电源（会驱动 1.8V_DIG）。
