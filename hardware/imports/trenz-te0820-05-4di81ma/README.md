# Trenz TE0820-05-4DI81MA（导入源）

Trenz 公开资料，**只作 XAZU4EV SFVC784 数字岛参考**，不是产品板，也不当 KiCad 工程。对照设计见 [`docs/specs/te0820-xazu4ev-lpddr4-reference.md`](../../../docs/specs/te0820-xazu4ev-lpddr4-reference.md)。

版权属 Trenz Electronic GmbH。手册写明未经书面同意不得复制；本目录只放官方下载件与本仓库自己的说明，不改画他们的原理图。

## 选中的型号

| 项 | 值 |
|----|-----|
| 订货号 | `TE0820-05-4DI81MA` |
| 手册 | [TRM-TE0820-05](https://wiki.trenz-electronic.de/display/PD/TE0820+TRM)（REV05，v.104/v.105） |
| FPGA | `XCZU4EV-1SFVC784I`（工业级 XC） |
| 封装 | SFVC784，与本项目 `XAZU4EV-1SFVC784Q` 焊盘兼容 |
| 内存 | **2 GB DDR4**，两颗 ×16（U2/U3），PS ×32 单 rank |
| 现用颗粒 | `K4A8G165WC-BITDTCV`（PCN-20231007；此前 `K4A8G165WB-BIRC`） |
| 形态 | 40 × 50 mm SoM，3.3 V / VIN 经 LSHM B2B 供电 |

`4DI81MA`：ZU4 + EV + 工业温 + 2 GB DDR4 + −1。同系列 `4DI21MA` 已被 4DI81MA 替代，不要下 REV04 的 4DI21MA 当 REV05 原理图。

## 官方下载（REV05）

根路径：

- 商店：<https://shop.trenz-electronic.de/Download/?path=Trenz_Electronic/Modules_and_Module_Carriers/4x5/TE0820/REV05>
- 直链前缀：`https://www.trenz-electronic.de/trenzdownloads/Trenz_Electronic/Modules_and_Module_Carriers/4x5/TE0820/REV05/`

| 文件 | 用途 | URL 后缀 |
|------|------|----------|
| `Documents/TRM-TE0820-05.pdf` | 技术手册 | `Documents/TRM-TE0820-05.pdf` |
| `Documents/SCH-TE0820-05-4DI81MA.PDF` | **2 GB / ZU4EV 原理图**（约 60 MB） | `Documents/SCH-TE0820-05-4DI81MA.PDF` |
| `Documents/AD-TE0820-05-4DI81MA.PDF` | 装配图（顶/底贴装，公开能拿到的“PCB 布置”） | `Documents/AD-TE0820-05-4DI81MA.PDF` |
| `Documents/DIM-TE0820-05-No Variations.PDF` | 机械尺寸 | `Documents/DIM-TE0820-05-No%20Variations.PDF` |
| `HW_Design/STP-TE0820-05.zip` | 3D STEP（公开 HW_Design 仅此） | `HW_Design/STP-TE0820-05.zip` |
| `PCN/PCN-20231007 … .pdf` | DDR4 颗粒与部分 DCDC 变更 | 上一级 `TE0820/PCN/` |

同目录还有 ZU2 的 `SCH-TE0820-05-2BI81MA.PDF`。REV05 各装配变体共用同一套 SchDoc，**画板时以 4DI81MA 装配选项为准**；2BI81MA 可当分页目录对照，不要按其 FPGA 装配。

## 公开资料边界

Trenz **不发布** SoM 的 Altium / Gerber / 叠层源文件。`HW_Design` 公开目录只有 STEP。PCB 参考只能用：

1. 原理图 PDF（网络、电源、DDR 拓扑）
2. 装配图 PDF（器件相对位置、DDR 岛朝向）
3. STEP（外形、连接器、高度）
4. [4×5 SoM Integration Guide](https://wiki.trenz-electronic.de/display/PD/4+x+5+SoM+Integration+Guide)（载板电源与叠层注意事项，不是本板抄作业对象）

本项目在 KiCad 10 里**重画**数字岛，DDR4 整段换成已冻结的 2 × D9WQZ LPDDR4。

## 本目录状态（2026-09-19）

已按 HTTP Range 分块续传完成，长度与服务器 `Content-Length` 一致，PDF 均有 `%PDF-` / `%%EOF`，STEP 包为 ZIP（`PK`）。

| 文件 | 字节 |
|------|------|
| `Documents/TRM-TE0820-05.pdf` | 1 861 881 |
| `Documents/SCH-TE0820-05-4DI81MA.PDF` | 63 176 833 |
| `Documents/AD-TE0820-05-4DI81MA.PDF` | 4 021 049 |
| `Documents/DIM-TE0820-05-No Variations.PDF` | 4 018 523 |
| `HW_Design/STP-TE0820-05.zip` | 2 626 578 |
| `PCN/PCN-20231007-TE0820-05-DDR4-SDRAM-and-DCDC-Change.pdf` | 2 489 944 |
