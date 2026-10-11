# 2026-10-11 修好 GPPO 的 6 条 DRC 假报

标题：清掉 `shorting_items` / `solder_mask_bridge`。目标：真实铜皮不动，DRC 错误归零。

## 决定

- 这 6 条不是真短路。`J1003` 地焊盘和 `R0714` 相距约 75 mm，`GetEffectiveShape` 也不相交。删掉电阻后报错会挪到别的远处背面焊盘；删掉 `J1003` 后挪到 `J1006` / `J1102`。
- 根因是 KiCad 10：GPPO 封装上独立的 B.Cu 自定义地焊盘（尤其是 `J1102` 这种 180° 正面封装）会触发与远处背面焊盘的假短路和阻焊桥接。
- 修法：库和射频边 0° 座子把每侧地焊盘改成**一块**焊盘同时挂 F+B。`J1102`（180°）板上只留 F 面地焊盘；背面地靠灌铜接到镀覆槽壁。
- 几何、锚点、网络都没动。`kicad-cli pcb drc --severity-error` 现为 0。

## 改动

- `hardware/kicad/lib/tools/gen_pascal_lib.py` 的 `gppo_jhd12()`
- `pascal.pretty/RF_GPPO_Gwave_GPPO-JHD12_EdgeNotch_3.15x4.2mm.kicad_mod`
- `pascal-sdr-min.kicad_pcb` 上 8 只 GPPO 的地焊盘层（坐标未改）
- `docs/specs/rf-connector-gppo-jhd-eval-2026-10-05.md` §6、`kicad-library-readiness-2026-10-01.md`

原理图未改，电源树与时钟树已查无需改。位号和坐标未改，位号对照图未重出。没有提交。
