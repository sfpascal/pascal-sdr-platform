# 2026-10-05 会话 4：Taitien OY 型能否当 VCXO

- **日期**：2026-10-05
- **标题**：VCXO OY 型核对
- **目标**：判断用户给的 Taitien OY 型能否作为 AD9528 PLL1 的外部 122.88 MHz VCXO 参考。

（本记录于 2026-10-06 补写，内容依据 2026-10-05 会话结论与 `docs/datasheet/Taitien-OY/README.md`。）

## 背景

用户 2026-10-05 给了 Taitien OY 型规格书（`XO-0079-OY-Type.pdf`）作 VCXO 参考。现锁 VCXO 为 Taitien `A0145-O-002-3-122.88000MHz`（ADRV9009-W/PCBZ 样板 Y401），无公开规格书。

## 结论

- **OY 不是 VCXO。** 它是 2.5 × 2.0 mm 固定频率 CMOS 晶振（XO），1.8 / 2.5 / 3.3 V，1.25–125 MHz；4 个脚为 1 三态 / 2 GND / 3 输出 / 4 VDD，**没有压控（VC）脚**，不能接 AD9528 `VCXO_VT`，PLL1 无法闭环。
- 相位抖动 1 ps rms（12 kHz–20 MHz），远差于 AD9528 手册参考 VCXO 的水平（Crystek CVHD-950 / Taitien A0145 的 PLL1 直出实测 78 / 120 fs，手册 Fig 12 / 13）。
- AD9528 对 VCXO 的匹配要求（压控 0.15–3.15 V、以 VDD/2 = 1.65 V 为中心、VC 阻抗 ≫ 20 kΩ；`VCXO_IN` 差分 LVDS/HSTL 或单端 3.3 V CMOS；牵引 ±100 ppm；−40~85 °C；7×5 mm 以内）已在 2026-10-06 写入 `docs/specs/handheld-terminal-min-system.md` §4.16.2。

## 决策与约束

- **用户决定保持 A0145**，并向 Taitien 要规格书，确认输出电平（LVPECL 还是 LVDS）和压控范围。
- OY 规格书只作对照存档，不进 BOM、不建库。

## 改动文件

- `docs/datasheet/Taitien-OY/XO-0079-OY-Type.pdf`、`docs/datasheet/Taitien-OY/README.md`（2026-10-05 会话中建立）
- 本记录 `docs/sessions/2026-10-05-4-vcxo-oy-check.md`（2026-10-06 补写）

## 待办

- 向 Taitien 要 `A0145-O-002-3` 规格书：输出电平、压控范围、Kv、相噪、电流。
- 2026-10-06 另评估了 Taitien VTEM 系列，见 `docs/specs/vcxo-taitien-vtem-2026-10-06.md`。
