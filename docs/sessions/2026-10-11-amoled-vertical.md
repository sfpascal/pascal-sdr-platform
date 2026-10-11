# 2026-10-11 屏座改立式顶插

目标：AMOLED 座换成从上往下插的立式座，5 mm 散热铝在座子处直接开孔。

## 决定

- 屏座改为 JST `33FXZT-SM1-GAN-TF`。0.3 mm 交错、33P、FPC 厚 0.2 mm、顶插 ZIF、滑块锁。33P 外形 A 9.6 / B 10.2 / C 12.8 mm，壳体宽 2.85 mm，目录参考高 (3.6) mm。原 Hirose `FH26W-33S-0.3SHW(60)` 卧式下接触不再作屏座。
- 铝板通孔（绿框）x 55.76–70.00、y 88.80–96.00，罩住壳体并通到人机边，便于从上插入。右沿停在铷钟 GPPO 前。
- 玻璃留在板内：x 51.96–75.36、y 16.63–67.95。排线约 5 mm 竖直进座，其余 20.85 mm 贴在铝板顶面。玻璃 y < 30 的一段仍压射频岛，铝板本身停在 y = 30。
- 目录焊盘是参考值，客户 2D 图下载被网站挡住。PCB 上 J1201 的焊盘仍是 FH26W，没有按猜的尺寸改封装。原理图未改。
- `J1202` 仍伸进这个孔，插合参考高 5.2 mm，开孔前要挪开。

## 改动

- `hardware/kicad/tools/amoled_overlay.py`：绿框改为贯通孔，里面画壳体轮廓。
- `docs/specs/connectors-fpc-b2b-fan-2026-10-07.md`、板框规格、目录、手持规格、BOM 地图、屏电源规格、datasheet 索引。
- `docs/datasheet/FXZT/jst-FXZT-catalog.pdf` 与 README。
- `assembly/refdes-top.pdf`、`assembly/refdes-bottom.pdf` 已重出。位号对照图已重出。
- 原理图未改。电源树、时钟树已查无需改。

## 未决

- JST 客户 2D / STEP 未拿到，LCSC 库存未核。焊盘、符号和 sourcing-lock 仍是 FH26W，状态按 USER_REVIEW，不能当已冻结封装。
- 屏 pin 1 与立式座 pin 1 的左右还没对。
- J1202 还在孔里。
