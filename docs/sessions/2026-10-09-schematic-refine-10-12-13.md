# 2026-10-09 — 原理图细化 10 / 12 / 13

**目标**：在 01–14 已 DRAWN 且 selftest 0 的基础上，把原先偏薄的连接器 / HMI / RF 座页落到规格脚号与真实器件。

## 决策与约束

- 不回流用户未锁的 BOM 开放项（第二颗 TPD4E02B04、Nano-Fit、USB-C 屏蔽、PG 漏电等）。
- FX23L / FH26 符号入库 `pascal`；封装沿用已建 `Hirose_FX23L-60S-0.5SV` 与 KiCad 官方 FH26。
- J1301/J1302 信号脚号按 `connectors-fpc-b2b-fan` §2.1 在本页排定（GTR 高速区靠 1 号端；P1+P3=SYS / P2=3.3V_DIG / P4=5V_DIG）。
- 交错排脚的 GND/电源禁止 `pagekit.tie` 侧并（会压过邻脚），全部 `keep` 单独出符号。
- RF 座封装改用已入库 `pascal:RF_GPPO_Gwave_GPPO-JHD12_EdgeNotch_3.15x4.2mm`（与 JL-SSMP-JHD02B 同外形）。
- ML414H 原理图暂用 Keystone 12 mm 座占位，正式焊盘布局阶段再换。

## 变更文件

| 路径 | 说明 |
|---|---|
| `hardware/kicad/lib/src/pins/FX23L-60S.csv` | 新建：60 信号 + P1–P4 + MP |
| `hardware/kicad/lib/src/pins/FH26W-33S.csv` | 新建：33P + MP |
| `hardware/kicad/lib/tools/gen_pascal_lib.py` | SIMPLE 增 FX23L / FH26；`ref=J` |
| `hardware/kicad/lib/pascal.kicad_sym` | 重生入库 |
| `hardware/kicad/tools/pages/p13.py` | M.2 `Bus_M.2_Socket_M` + PERST LVC1T45；FX23L×2 全脚；GTR3 AC |
| `hardware/kicad/tools/pages/p12.py` | FH26 QSPI、SGM3833+Q1/Q2+L、按键、SK6805、风扇、TMP×3/SHT40/ISM330、RTC+PCA9306 |
| `hardware/kicad/tools/pages/p10.py` / `p11.py` | SSMP/GPPO 正式封装 |
| `hardware/kicad/pascal-sdr-min/*.kicad_sch` | `gen_frame --force` 重生 |

## 验证

- `selftest.py`：`test nets 251, multi-page 251, problems 0`。

## 未决 / 下一步

- ML414H 专用焊盘 / 3D；按键与风扇座侧 TPD1E10B06 可再补 ESD 符号。
- J1301/J1302 脚表若布局仿真要求挪高速区到 24–30 / 54–60 端，只改 `p13` 映射表。
- 视觉精修（间距、框、标注）与 `schematic-humanizer` 可读性扫一遍。
- 用户开放 BOM 项仍等裁定。
