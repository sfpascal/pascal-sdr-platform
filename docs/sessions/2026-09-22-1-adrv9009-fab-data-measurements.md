# 2026-09-22 — ADRV9009 样板 fab 数据实测（KiCad 导入失败后改路）

**目标：** 把 ADRV9009-W/PCBZ Rev B 的板图量化，补进样板电路分析。

## 过程与受阻点

1. **KiCad 10 导入 Allegro 失败**：`pcbnew.LoadBoard(..., PCB_IO_MGR.ALLEGRO)` 解析到 `Object has unexpected type 0x26 (expected 0x2c), key 0x09210d62, at offset 0x842aed` 后反复抛 wx 断言；KiCad 的 wx 断言是**模态弹窗**，非交互环境直接挂死（还伴随 `BOARD::Add() param error: aBoardItem nullptr`）。该文件光绘头写 `Cadence Allegro 17.2-S014`（`READ_ME.1` 写 16.2），在官方声明的 16.0–17.5 范围内，属导入器边界 case。
2. **清理失误**：终止挂起进程时用 `Get-Process python | Stop-Process` 过宽，误杀了两个无关 python（uv 的 3.11 与 `Solidworks-MCP\.venv`）。SolidWorks MCP 如需使用要重启。以后只按 PID 杀。
3. **改路成功**：直接解析随包发布的 **14 层 RS-274X 光绘 + Excellon 钻孔 + IPC-D-356A 网表**，这是出厂真值，比导入更可靠。脚本入库 `hardware/scripts/`。

## 实测要点

- 14 层，**板厚 79.9 mil（2.03 mm）**；392 net / 600 元件；**1454 过孔**。
- 钻径：10 mil ×1052（主力，20 mil 盘）、8 mil ×288（16 mil 盘）、**6 mil ×101**（BGA 扇出级）、20 mil ×13；另有 `1-10`、`11-14`、`bd-1-4`、`bd-1-9` 多阶盲孔。
- **AGND 独占 1335 个过孔 = 92 %**，这是 RF 板的地缝合密度基准。
- 走线：内层信号 **3.6 / 4.5 mil** 为主，外层 RF 一档 **15.5 mil**，L12 电源到 75 mil；6 个地层只有边框线，主体整面铺铜。
- ADRV9009 BGA：**196 球、14.0 mil 圆盘、0.8 mm pitch、409.4 mil 跨距**；**94 球是电源/地**（AGND 80），信号 102。
- **1.3 V 在球级切成 7 条轨**：`VDDA1P3_SER`(2)、`_DES`(2)、`VDD1P3_DIG`(2)、`_RX_TX`、`_RX_RF`、`_RF_LO`、`_BB` → 电源树不能当一条轨处理。
- 球位约束：RX1/RX2/ORX1/ORX2 输入**全在 A 排同一条边**；TX1 在第 14 列、TX2 在第 1 列**分居两侧**；SYNCINB 左、SYNCOUTB 右。这直接决定巴伦排布与 MPSoC 相对方位。

## 文件创建 / 变更

- 新增：`hardware/scripts/adrv9009_fab_measure.py`（光绘/钻孔解析）、`hardware/scripts/adrv9009_ipc356_stats.py`（IPC-356 解析）
- 更新：`docs/specs/adrv9009-w-pcbz-sample-circuit-analysis.md` → 新增 **§10 实测数据**（板参数、过孔、地缝合、线宽、BGA、球位）与 §11 下一步
- 删除：失败的 `hardware/scripts/brd_import_step1.py` 与空工作目录 `D:\PascalSDR-work\adrv9009-brd-import`
- 本归档：`docs/sessions/2026-09-22-1-adrv9009-fab-data-measurements.md`

## 下一步

1. `.s1p` + 巴伦 S 参数仿 RX/TX/ORX 匹配，定本板 0201 预留位值。
2. IBIS-AMI 跑 4 lane JESD204B 通道仿真。
3. 7 条 1.3 V 子轨并入 `minimum-system-hardware-framework.md` 电源树。
4. 按球位约束先定 9009 朝向再定 MPSoC 位置。
5. 向嘉立创确认激光盲孔与最小机械孔孔径，对照 6 mil 级扇出重算 escape。
6. 若仍想验证 KiCad 的 Allegro 导入，改用载板 `08_048950c.brd`（Allegro 17.2）试，并在 GUI 里点 Cancel 抑制后续断言。
