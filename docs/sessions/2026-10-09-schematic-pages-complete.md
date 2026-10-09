# 2026-10-09 — 原理图生成器补全 05b–14（含 03 间距已落地）

**目标：** 在不打断询问的前提下继续画完所有页；用户提醒勿忘精修 03 间距。

## 决策与约束

- 03 页间距精修已在前序完成并保留：Cin 左移避开 stub 列、RF_EN 下拉放 IC 右侧、buck pitch 108；本轮未再改动 `p03.py`。
- 05b：`pascal_pl_pins.csv` → 层次总线；`pwr_status1–7` NC；GNSS `*_drv` → `RESET_N` / `SAFEBOOT_N` / `ANT_OFF`；`mdio_*` → `RGMII.MDC/MDIO`。
- 06：TF 供电取 `3.3V_DIG`（io-audit §3 #8）；MIO43 `SDIO1_BUS_POW` 用 **10 kΩ 上拉** 默认有电，另留 4.7 kΩ 下拉 DNP。
- 07：接线按 `lpddr4-routing-rules` §9.1（CA 地址复制、CKE 160/160、ZQ 240 Ω）。
- 08：GTH TX AC + REFCLK AC；GTR lane0/1→PCIE、2→HD3SS3212、3→GTR3；USB SS 与 PCIe 共用 Ref Clk0。
- 10：SSMP 封装暂用 SMA 占位，BOM 值写 `JL-SSMP-JHD02B`。
- 12–14：HMI / B2B / 机械为功能挂接与示意，精确脚号与壳体坐标仍待规格回填。

## 文件

| 路径 | 说明 |
|---|---|
| `hardware/kicad/tools/pages/p05b.py` | PL IO 单元 1–5 + 上下拉 |
| `hardware/kicad/tools/pages/p06.py` | PS MIO + QSPI×2 + SD1-LS + USB3320 |
| `hardware/kicad/tools/pages/p07.py` | LPDDR4 D9WRW |
| `hardware/kicad/tools/pages/p08.py` | GTH / GTR / HD3SS3212 |
| `hardware/kicad/tools/pages/p09.py` | ADRV9009 数字 |
| `hardware/kicad/tools/pages/p10.py` | ADRV9009 射频 + 巴伦 |
| `hardware/kicad/tools/pages/p11.py` | GNSS / PPS / 铷钟口 |
| `hardware/kicad/tools/pages/p12.py` | HMI / 传感挂接 |
| `hardware/kicad/tools/pages/p13.py` | M.2 / B2B 总线标签 |
| `hardware/kicad/tools/pages/p14.py` | 机械示意 |
| `hardware/kicad/tools/pages/__init__.py` | DRAWN 覆盖 01–14 全部 18 页 |
| `hardware/kicad/pascal-sdr-min/*.kicad_sch` | `gen_frame.py --force` 重生 |

## 验证

- `selftest.py`：`test nets 251, multi-page 251, problems 0`。

## 未决 / 下一步

- 既有开放项：第二颗 TPD4E02B04 BOM、Nano-Fit 脚序、USB-C shield→GND、PG 阈值漏电。
- 13 页 FX23L / M.2 精确脚号排到符号；10 页正式 SSMP 封装入库。
- 12 页 AMOLED FPC、TMP1075×3、RV-3028、风扇驱动符号补全。
- KiCad ERC 目视扫一遍（02b `multiple_net_names` 等历史项）。
- 用户确认后可提交 git。
