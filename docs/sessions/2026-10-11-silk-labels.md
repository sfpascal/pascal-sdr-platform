# 2026-10-11 位号图错开并标注射频口

目标：位号对照图上互相压住的字符串分开；八个射频口标上收发或功能。

## 决定

- 位号只出在两张对照图上，板上的字号和坐标不动。出图副本里每个 Fab 位号缩到自己的 courtyard 以内，最大 0.70 mm。小阻容大约 0.35 mm，大器件仍是 0.70 mm。导出前统计同侧文字框相交为 0。
- 射频口标在板外空白，字不镜像。正面从左到右：GNSS、RX1、RX2、ORX1、ORX2、TX1、TX2。人机边 `J1102` 标 10MHz。背面图按镜像放同一组字。网名已对过：`GNSS_RF`、`RX1_ANT`…`TX2_ANT`、`RB_10M`。
- 以后挪器件重出位号图时，`silk_map.py` 会再做一遍这项检查。规则写在 `.cursor/rules/refdes-map.mdc`。
- 原理图未改。电源树、时钟树已查，无需改。位号对照图已重出。板上器件坐标这次没动。

## 文件

- `hardware/kicad/tools/silk_map.py`
- `hardware/kicad/tools/amoled_overlay.py`
- `.cursor/rules/refdes-map.mdc`
- `hardware/kicad/pascal-sdr-min/assembly/refdes-top.pdf`
- `hardware/kicad/pascal-sdr-min/assembly/refdes-bottom.pdf`

## 未决

无。
