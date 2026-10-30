# Assembly 同步备忘（2026-10-30）

**规则（Fei）：** 只要器件位置或丝印位置发生变动，必须同步更新目录：

hardware/kicad/pascal-sdr-min/assembly

下的相关文件（装配图/贴片坐标/丝印导出等，以该目录现有产物为准）。

- 适用：手工挪位、脚本 CY/摆放、丝印 stub 落板、F14/F15 丝印改位等。
- 不替代：铜门禁；assembly 同步 ≠ placement freeze / 发板 GO。
- 操作：改完 PCB 后重导出或重跑既有 assembly 生成脚本，并 diff 确认再提交。
