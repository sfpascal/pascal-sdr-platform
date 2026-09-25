# 2026-09-24 — 壳体射频口草图如何评估

**目标：** 把「壳体射频口未定、勿布局」写成可打分门槛。

## 决策

- 评的是 8 个壳体 SMA 能否短而直对上板端 GPPO，不是外观或 STEP。
- 过门最低：口名 + 面 + 中心坐标 + 中心距 + 主射频/GNSS/铷钟是否分开 + 跳线出罩方向。
- A–E（跳线、TX/RX、GNSS、铷钟、RF 岛）无 BLOCKED 才开布局。原理图不卡。
- 常见否决：GNSS 插在 TX 排中间、跳线翻过 DIG、只画 4 口。

## 文件

- `docs/specs/enclosure-rf-ports-eval-2026-09-24.md`
- 回写 CATALOG / handheld §9.2 / 就绪度

## 未决

实际坐标草图仍未交，布局仍 BLOCKED。
