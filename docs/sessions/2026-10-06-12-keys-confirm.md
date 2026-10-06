# 2026-10-06（12）TF 座温度确认 + 按键锁定状态

目标：确认 TF 座 −25 °C 下限可接受；核查电源键、用户键是否已锁。

## 结论

- TF 座 `DM3AT-SF-PEJM5` 的 −25~85 °C：**用户确认可接受**。
- 按键早已锁定：**ALPS `SKRTLAE010` 白色 ×3**（2026-09-25 用户指定），规格书 `docs/datasheet/SKRTLAE010/SKRTLAE010.pdf` 已入库。
  - 手册：4.5 × 3.4 × 3.3 mm 侧按贴片，带定位柱，1.6 N，行程 0.2 mm，10 万次，50 mA 12 V DC，回流 260 °C max 3 s。旧文档里“3×4×3.5”的尺寸疑问以手册为准关闭。
  - KiCad 官方封装 `Button_Switch_SMD:SW_Push_1P1T-MP_NO_Horizontal_Alps_SKRTLAE010` 存在。
- 用户提到“两颗（电源、用户）”，经询问**保留 3 颗**：电源（关机）键 → `STM6601AQ2BDM6F`；用户键 → MIO GPIO；复位键 → `PS_SRST_B`。

## 文件

- 修改 `docs/specs/handheld-terminal-min-system.md`（§4.2 温度确认、§4.5 尺寸与数量确认、官方封装名）
- 修改 `docs/sessions/2026-10-06-11-lock-tf-dm3at.md`（温度待办关闭）

## 待办

- 按手册焊盘图逐项核对 KiCad 官方 SKRTLAE010 封装（含禁止走线区）。
- 壳体按键帽行程、关机键防误触（`enclosure/`）。
