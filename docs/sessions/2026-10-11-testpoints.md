# 2026-10-11 测试点落地

- 日期：2026-10-11
- 会话：上述测试点增加至原理图并同步到 PCB
- 目标：按已定方案把 Ø0.50 mm 圆形测试点写入原理图生成器，并加到现有 PCB 上，不重排已有器件。

## 决定

- 焊盘 `pascal:TestPoint_Pad_D0.5mm`：铜皮 Ø0.50 mm，只在 F.Cu 与 F.Mask，阻焊外扩 0.05 mm（开口 Ø0.60 mm），无锡膏、无丝印环，`exclude_from_pos_files` / `exclude_from_bom`。外院圆半径 0.75 mm。
- 原有 TP1401–TP1433 与 TP0401 位号、顺序、坐标不动，只换封装。符号值改为网络名。
- 新增 39 个。全局电源轨在第 14 页（TP1434–TP1452）。其余落在网络所在页，避免跨页标签接不上。
- 新焊盘放在背面，靠近同网已有焊盘，并避开背面外院和通孔。不跑 `floorplan_pcb.py --write`。
- 高速差分、射频 50 Ω、SPI 不加测试点。

## 新增位号

| 页 | 位号 | 网络 |
|---|---|---|
| 01b | TP0161、TP0162 | SYS_EN、SYS_PG |
| 01c | TP0171 | MCU_NRST |
| 02b | TP0261、TP0262 | PG_MPM、PG_CORE.ENSW3 |
| 03 | TP0361–TP0369 | EN_3V6、PG_3V6、PG_2V5、PG_1P3、PG_1P3A、PWRCTL.RF_EN、PWRCTL.OCXO_EN、PWRCTL.SSD_PWR_EN、PG_SSD |
| 04 | TP0461、TP0462 | AD9545_RESET、AD9528_RESET_3V3（TP0401 仍是 VCXO_VT_EXT） |
| 05 | TP0561、TP0562 | VCC_PSDDR_PLL、PS_POR_B |
| 08 | TP0861 | PS_MGTRAVTT |
| 09 | TP0961 | ADRV_CTL.RESET_B |
| 14 | TP1434–TP1452 | VIN、5V_BIAS、PG_PU、VDDD1P3_DIG、1V65_LDO、VDDA_3P3、VDD_INTERFACE，以及 12 路 VDDA1P3_* |

全板 73 个。非测试点器件坐标 0 处改动。

## 核对

- ERC：4 条警告，与加测试点前相同（两路 TPS25730 PPHV、TPS65400 SDA、ISM330 SDx）。
- PCB DRC：0 错误，未连接仍 499。新点与背面外院、背面铜皮间距未见小于 0.15 mm 的冲突。
- 新点到同网最近焊盘：中位约 3.2 mm。TP0161（SYS_EN）15.8 mm、TP0369（PG_SSD）24.7 mm，这两处背面在节点旁边没有外院空隙。
- 电源树 `power-tree-and-sequence-2026-10-08.html`、时钟树 `clock-tree-2026-10-10.html` 已查无需改。`power-sequence-2026-10-07.md` 里「原理图保留 PS_POR_B 测试点」现在与图一致。板框文档补了一句：缩板搜索表仍是当时的 D1.0 结果。

## 改动文件

- 封装：`hardware/kicad/lib/pascal.pretty/TestPoint_Pad_D0.5mm.kicad_mod`，`hardware/kicad/lib/tools/gen_pascal_lib.py`（`footprints()` 末尾写出，避免下次整库重生丢掉）
- 生成器：`pagekit.py`（`tp()`）、`pages/p01b.py`、`p01c.py`、`p02b.py`、`p03.py`、`p04.py`、`p05.py`、`p08.py`、`p09.py`、`p14.py`
- 跳过无 3D 模型：`pcb_3d.py`、`sourcing_lock.py` 增加 `TestPoint_Pad`
- 原理图页与 `pascal-sdr-min.kicad_pcb`（工程 `.kicad_pro` 未改）
- `docs/specs/board-outline-floorplan-2026-10-10.md`

## 待办

- 未提交。
- TP0161、TP0369 若要贴着节点，得在布线时挪到该网的过孔旁。
- 丝印位号可能压到邻近器件，留到出图前和原有丝印警告一起清。
