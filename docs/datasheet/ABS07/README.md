# Abracon ABS07 32.768 kHz 音叉晶体

| 文件 | 内容 |
|------|------|
| `ABS07.pdf` | ABS07 系列手册：3.2 × 1.5 × 0.9 mm（max）陶瓷封装；p4 推荐焊盘 2 × 1.1 × 1.9 mm、内间距 1.4 mm（中心 ±1.25） |

- 来源：<https://abracon.com/Resonators/ABS07.pdf>（2026-10-10 下载，版权归 Abracon）。
- 用途：ZU4EV PS RTC 晶体 Y0501 `ABS07-32.768KHZ-T`（CL 12.5 pF，±20 ppm），见 `hardware/kicad/tools/pages/p05.py`。
- 封装：`pascal:Crystal_Abracon_ABS07_3.2x1.5mm` 按 p4 焊盘自建（KiCad `Crystal_SMD_3215` 为 1.0 × 1.8，偏小 0.1）；3D 借用 KiCad `Crystal_SMD_3215-2Pin_3.2x1.5mm.step`。
