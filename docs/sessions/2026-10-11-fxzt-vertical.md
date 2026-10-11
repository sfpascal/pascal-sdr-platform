# 2026-10-11 屏座换成立式 33FXZT

目标：把屏的 FPC 座从卧式 Hirose `FH26W` 换成立式 JST `33FXZT-SM1-GAN-TF`，原理图和 PCB 一起改，锚点不动。

## 决定和约束

- 焊盘按 JST 目录第 1 页的参考图，不是客户 2D。目录写明这是参考值，要向 JST 要正式图。正式图到了如果尺寸不同，只改焊盘形状，锚点 (63.16, 92.80) 不动。
- 焊盘 0.3 × 1.3 mm，同排间距 0.6 mm，两排错开 0.3 mm。两排外沿相距 3.2 mm，所以行中心在锚点上下 0.95 mm。图上没有固定脚，符号去掉 MP，壳体不再接 GND。
- 壳体按目录 33P：长 12.8 mm、宽 2.85 mm，以锚点为中心。旋转从 90° 改为 0°，长轴沿板的 X，才能落进铝板孔里那块 12.8 × 2.85 的壳体位置。1 脚仍在左、靠人机边，x = 58.36，和原来 `FH26W` 的 1 脚同一端。33 脚仍是 ELVSS，x = 67.96。1–33 的网没有改。
- 其余 1122 个位号的坐标、旋转、层面和焊盘网都没动。`J1202` 仍伸进铝板孔，没有挪。
- 锁料行改成这个型号，状态 `USER_REVIEW`。单价 0、库存 10 只是让表格还能通过格式检查，不是经销商报价，不能按这行下单。没有 STEP。

## 改过的文件

- `hardware/kicad/lib/src/pins/FXZT-33S.csv`、`gen_pascal_lib.py`、`pascal.kicad_sym`、`pascal.pretty/JST_33FXZT-SM1-GAN-TF.kicad_mod`
- `hardware/kicad/tools/pages/p12.py`、`frame_data.py`、`floorplan_pcb.py`（屏座和三颗键写成冻结坐标，避免以后 `--write` 按新外形把键推走）
- `12_hmi.kicad_sch`、`pascal-sdr-min.kicad_pcb`
- 连接器规格、外形图、BOM 摘要、手持终端说明、AMOLED 电源说明、`docs/CATALOG.md`、`docs/datasheet/FXZT/README.md`
- `.pcba-workflow/sourcing-lock.csv` 的 J1201 行
- `assembly/refdes-top.pdf`、`assembly/refdes-bottom.pdf`

电源树和时钟树已查无需改：电压、网络和时钟路径都没变。位号对照图已重出。

## 还没做

- JST 客户 2D / STEP 仍未拿到，焊盘以目录参考图为准。
- 锁料的库存和单价要重新核过才能下单。
- `J1202` 仍在铝板孔里，要通孔就改孔的轮廓。
- 未提交。
