# STM32G071

ST Cortex-M0+ MCU。本板订货号 **`STM32G071EBY6TR`**（WLCSP-25，0.4 mm），版权归 ST。

用途：监管 MCU（两路 PD 状态、`PS_MODE`、`PS_POR_B` MR、风扇、SSD / OCXO 档位），见 [`docs/specs/supervisor-mcu-2026-10-08.md`](../../specs/supervisor-mcu-2026-10-08.md)。

| 文件 | 说明 |
|------|------|
| [stm32g071eb.pdf](stm32g071eb.pdf) | 规格书 DS12232 **Rev 5**（2025-06，2026-10-08 自 st.com 下载）；WLCSP-25 球位 Figure 3 p36。已与 KiCad `MCU_ST_STM32G0:STM32G071EBYx` 25 球逐一比对一致（原核对依据 Rev 4，Rev 5 未改该封装球位） |
