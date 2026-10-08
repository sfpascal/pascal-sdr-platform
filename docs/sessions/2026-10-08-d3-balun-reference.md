# 2026-10-08 D3 差分巴伦 + ADS7953 基准选型

- 日期：2026-10-08
- 会话：D3 采用差分加巴伦，并继续选型基准
- 目标：按用户决定把铷钟输入（缺陷 D3）改成差分交流耦合 + 巴伦，并闭合 `ADS7953` 外部 2.5 V 基准缺口（就绪度复评 §3.1）。

## 决定与约束

- **D3 铷钟输入**（用户选方案 (a)）：SSMP → 3 dB π 衰减 294 / 17.4 / 294 Ω → Mini-Circuits `ADT1-1+`（C2683432，50 Ω，0.15–400 MHz）→ 49.9 Ω 0603 差分端接 → 每腿 0.1 µF + 100 Ω + `BAT54S`（1 → 2 颗）→ `AD9545` REFA（47）/ REFAA（46），差分交流耦合模式。
  - 0～+13 dBm 对应引脚 0.43–1.94 V p-p，在 Rev. C Table 6 的 350–2100 mV p-p 内；0 dBm 压摆率约 13.5 V/µs > 4.1 V/µs。
  - +20 dBm 误插：端接 50 mW（用 0603），巴伦 0.25 W 额定，钳位保绝对最大 2.3 V。
  - 备选 `ADT1-1WT+` 是 75 Ω 件，同 CD542 封装但次级脚位不同，只作缺货备选。`ADT1-1+` 嘉立创仅 129 片，量产需备货。
- **D2 落地**：PPS 分压（1.00 k / 820 Ω ≈ 1.49 V）接 `AD9545` REFB（38），单端 1.8 V CMOS；REFBB（39）悬空（手册：单端时互补脚无需连接）。
- **`ADS7953` 基准**：锁 TI `REF3425IDBVR`（C187836，±0.05 %，6 ppm/°C，SOT-23-6）。理由：`ADS7953` 要求 REFP 10 µF，`REF3425` C<sub>L</sub> 0.1–10 µF 且手册曲线在 10 µF 下测；精度优于 `REF5025`。`REF5025AIDR`（C11341，SOIC-8）作缺货备选。
  - 接法：IN = 3.3V_DIG 经 10 Ω + 1 µF，EN 接 IN，OUT_F/OUT_S 与 GND_F/GND_S 在 ADC 端开尔文汇合，REFP 10 µF 0603 + 0.1 µF。
  - 固定 Range 1（0–2.5 V）；通道表按现行电源树重排（VIN 100 k / 14.3 k，5V_DIG 15.0 k / 10.0 k，3V6_PRE 与 3.3 V 轨 10 k / 10 k，其余直连串 1.00 kΩ，每路 100 nF）。
- 就绪度结论更新：D2、D3、§3.1 闭合；**01–08、10–14 页可开画，只剩 D1 挡 09 页**。

## 文件

- 新增：`hardware/kicad/lib/src/pins/REF3425.csv`；`docs/datasheet/{REF3425,REF5025,ADT1-1,ADT1-1WT}/`（PDF + README）。
- 修改：`hardware/kicad/lib/tools/gen_pascal_lib.py`、`hardware/kicad/lib/pascal.kicad_sym`（重新生成，34 个符号；ERC 冒烟只有不连线类预期违规）。
- 修改：`.pcba-workflow/sourcing-lock.csv`（D0401,D0402 数量 2；新增 T0401 `ADT1-1+`、U0202 `REF3425IDBVR`，状态 `USER_REVIEW`）。
- 修改文档：`small-parts-lock-2026-10-07.md`（汇总表、§4 PPS、§5 铷钟）、`power-architecture-2026-09-22.md` §4、`schematic-readiness-2026-10-08.md`、`unlocked-items-audit-2026-10-07.md`、`handheld-terminal-min-system.md` §4.16.2 等、`kicad-library-readiness-2026-10-01.md`、`pcb-readiness-audit-2026-10-08.md`、`docs/specs/README.md`、`docs/CATALOG.md`、`docs/datasheet/README.md`。

## 待办

- D1：`AD9528` 侧 1.8 ↔ 3.3 V 电平转换锁料（候选 `SN74AXC4T774` ×2），之后 09 页可开画。
- `AD9528` / `AD9545` OUTn 分配表（画 04 页时定）；`AD9545` M4–M6 strap 阻值。
- 屏 QSPI 接线表向模组厂索取；UG1085 入库。
- `ADT1-1+` 量产备货；首板实测铷钟口 0 / +13 dBm 时 REFA 引脚幅度。
