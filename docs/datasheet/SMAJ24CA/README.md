# SMAJ24CA（Littelfuse SMAJ 系列 400 W TVS）

- `littelfuse-smaj.pdf`：Littelfuse SMAJ 系列手册（经 LCSC C148223 下载，2026-10-08）。
- 选用 `SMAJ24CA`（双向）：V<sub>RWM</sub> 24 V，V<sub>BR</sub> 26.7–29.5 V，V<sub>C</sub> 38.9 V @ 10.3 A，400 W（10/1000 µs），SMA（DO-214AC）。
- 用途：Nano-Fit 实验室口入口钳位，放在 `SQJQ900E` 前。双向是为了反接时也不正向导通；38.9 V 钳位低于 Q1 V<sub>DS</sub> 40 V。
- 评估：`docs/specs/vin-protection-stock-eval-2026-10-08.md`。
