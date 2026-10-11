# 2026-10-11 风扇座改立式并挪到左上

风扇座换成能配 `KDB0305HA3-00` 的立式座，风扇口袋放到板子左上、顶边离射频边 15 mm。

## 决定

- 板端 `J1202` 从 Molex `53261-0471` 改为 ACES `50207-004`。图纸标题是 SMT S/T，直插、插口朝上。线端仍是风扇自带的 `50375-0041N-001`。
- 脚序改成风扇线色：1 `FAN_5V`、2 `GND`、3 `FAN_TACH_J`、4 `FAN_PWM_OD`。换封装时按这个对应搬网络，没有按旧焊盘号原样抄。
- 4 位外形表是 A 2.40、B 3.50、C 5.38、D 4.64 mm（先前把 5 位那一行当成了 4 位）。信号焊盘 0.50 × 1.00 mm、间距 0.80 mm。两端固定焊盘高 1.70 mm，宽按图上 0.70 mm 取。订货后缀没有锁。下单前用 ACES 正式图复核固定焊盘。
- 锚点 (4.70, 9.80)，正面，0°。引线只有 30 ± 5 mm，座子不能留在原来的人机边 (63.53, 87.0)。
- 风扇红框：x 1.5–31.5、y 15.0–45.0。蓝框铝槽：x 1.21–8.19、y 8.15–11.45。棕框是座子 courtyard。
- 这扇窗盖住 `Y0401`、`Y0402`、`T0401`，并擦到 `U0501` 左沿和 `U0701` 上沿。这些器件没有动。铝板此前停在 y = 30，口袋和槽都在现有铝板外面。

## 改过的文件

- `hardware/kicad/lib/tools/gen_pascal_lib.py`、`pascal.pretty/ACES_50207-004_1x04_P0.80mm_Vertical.kicad_mod`
- `hardware/kicad/tools/pages/p12.py`、`frame_data.py`、`floorplan_pcb.py`、`amoled_overlay.py`
- `hardware/kicad/pascal-sdr-min/12_hmi.kicad_sch`、`pascal-sdr-min.kicad_pcb`
- `assembly/refdes-top.pdf`、`assembly/refdes-bottom.pdf`
- `.pcba-workflow/sourcing-lock.csv` 的 `J1202` 行（价格和库存是占位，不是报价）
- `docs/specs/connectors-fpc-b2b-fan-2026-10-07.md`、`board-outline-floorplan-2026-10-10.md`、`handheld-terminal-min-system.md`、`current-bom-min-system-map.md`、`passive-cap-policy-2026-10-07.md`、`minimum-system-hardware-framework.md`、`unlocked-items-audit-2026-10-07.md`
- `docs/datasheet/README.md`、`53261-0471/README.md`、`KDB0305HA3/README.md`、`KDB0305HA3/KDB0305HA3-00.pdf`（手册重新下回库里）

原理图未改电源轨和时钟。电源树与时钟树已查无需改。位号对照图已重出。没有跑 `floorplan_pcb.py --write`，没有提交。

## 还没做

- `50207` 的镀层、颜色、包装后缀没有锁成可下单料号。固定焊盘宽度是从图上 0.70 mm 读出来的，正式图到了再核。
