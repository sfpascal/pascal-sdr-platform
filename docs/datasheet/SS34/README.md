# SS34（MDD）

- `SS34_MDD_C8678.pdf`：MDD `SS32 THRU SS3200` Rev 2024A5，经 LCSC C8678 下载（2026-10-08）。
- 关键值：V<sub>RRM</sub> 40 V，I<sub>F(AV)</sub> 3 A，I<sub>FSM</sub> 80 A（8.3 ms 半正弦），V<sub>F</sub> ≤ 0.55 V @ 3 A，I<sub>R</sub> ≤ 0.5 mA @ 40 V / 25 °C，C<sub>J</sub> 典型 250 pF，SMA（DO-214AC）。
- 用途：C1 / C2 VBUS → GND 浪涌旁路（`TPS25730` 手册 §8.5），见 `docs/specs/surge-protection-review-2026-10-08.md`。
- 封装：KiCad 自带 `Diode_SMD:D_SMA`，色环端 = 阴极 = 脚 1。
