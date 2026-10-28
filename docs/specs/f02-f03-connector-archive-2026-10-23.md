# F02/F03 连接器客户图归档计划（2026-10-23）

> 状态：**COND / BOT_PAPER（2026-10-26）** — 官方 2D/STEP 已入库且 bot 已做纸面尺寸/PN/脚序核验；**仍缺** Fei 目视 1:1 纸样或首件插合照片（及 J1201 pin1 相对屏幕 FPC 同侧签字）。  
> 依据：circuit-review F02/F03；[`pcb-remediation-plan-2026-10-12.md`](pcb-remediation-plan-2026-10-12.md) §5.1。  
> 纸面核验记录：本文件 §2.1；F24 另见 [`f24-pad-geometry-compare-2026-10-26.md`](f24-pad-geometry-compare-2026-10-26.md)。

| 位号 | 料号 | 必须归档 | 核对 |
|---|---|---|---|
| J1201 | `33FXZT-SM1-GAN-TF` | JST 官方客户 2D、STEP、接触面/包装说明 | pin1、FPC 厚、补强、壳体高、焊盘 |
| J1202 | `50207-00471-001` | ACES 官方 2D、线端/线序 | 1=FAN_5V 2=GND 3=FG 4=PWM；直立空间 |

验收：1:1 纸样或首件插合；**网页缩略图不算关闭**。归档路径：`docs/datasheet/connectors/J1201/`、`.../J1202/`。

挡：**placement freeze / 量产释放**；不挡当前低速受限试布（仍须避让连接器 courtyard）。

## 2. 归档勾选（2026-10-24；2026-10-26 BOT 纸面更新）

| 项 | J1201 | J1202 |
|---|---|---|
| 官方 2D PDF 入 `docs/datasheet/connectors/...` | ☑ 2026-10-26 BOT_PAPER：`33FXZT-SM1-GAN-TF (2D).pdf`（KRD-36448-2 包装 + KRD-36449-5 本体；另有系列目录 `docs/datasheet/FXZT/jst-FXZT-catalog.pdf`） | ☑ 2026-10-26 BOT_PAPER：`50207-xxxxx-xxx-aces rev-P.pdf`（首选）+ rev-N；配套 `SPEC-50208-xxxxx-xxx rev-P.pdf` |
| 官方 STEP | ☑ 2026-10-26 BOT_PAPER：`33FXZT-SM1-GAN-TF.STEP`（FILE_NAME 含同 PN；包络 dx≈12.80 = Dim C） | ☑ 2026-10-26 BOT_PAPER：`s-50207-004xx-xxx.stp`（PRODUCT `S-50207-004XX-XXX`；包络 dx=5.380 = Dim C） |
| pin1 / 接触面 / 线序书面核对 | ☑/☐ 2026-10-26 BOT_PAPER：**焊盘几何/A·B·C/FPC 厚/单面接触**已对上；**pin1 相对 HD191001C33 FPC 同侧仍 ☐ Fei 目视**（见 §2.1） | ☑ 2026-10-26 BOT_PAPER：PN 解码 004/7/1/001；原理图 `12_hmi` 脚序 **1=FAN_5V / 2=GND / 3=FAN_TACH_J(FG) / 4=FAN_PWM_OD**；Circuit No.1 在外壳左侧（官方图） |
| 1:1 纸样或首件插合照片路径 | ☐ Fei（人眼/实物） | ☐ Fei（人眼/实物） |

**供应冻结 ≠ 本项关闭。** 网页缩略图不算。  
**COND 门槛（已达纸面侧）：** 官方图入库 + bot 纸面核对完成。  
**CLOSE 门槛（未达）：** 1:1 纸样或首件插合照片入档 + J1201 pin1↔FPC 同侧 Fei 签字。

### 2.1 BOT 纸面核验摘要（2026-10-26）

#### J1201 `33FXZT-SM1-GAN-TF`

| 项 | 官方来源 | Footprint `pascal:JST_33FXZT-SM1-GAN-TF` | 结论 |
|---|---|---|---|
| PN / 33 极 | 客户图表 Circuits=33；STEP FILE_NAME；目录 eFXZT | Value/descr 同 PN | **PASS** |
| A / B / C | 33P：A=9.6 / B=10.2 / C=12.8 | descr A=9.6；Fab 体宽≈12.8；STEP dx=12.80 | **PASS** |
| 焊盘 | 客户图/目录：0.3×1.3、同行 0.6、错排 0.3、纵向外包 3.2 | pads 0.3×1.3 @ y=±0.95；pin1 (−4.8,+0.95) | **几何 PASS** |
| FPC 厚 | 目录/客户图：配合部 **0.2±0.03 mm**；补强聚酰亚胺 | 工程既定 0.2 mm FPC | **PASS（纸面）**；补强+FPC 总厚仍靠实物 |
| 壳体高 | 客户图板上约 **3.6 mm**（打开滑块更高）；STEP dz≈3.70 | 布局按 ≥5 mm 机壳避让 | **PASS（纸面高度）**；机壳干涉 ☐ Fei |
| 接触面 | 单面接触、顶部插入、ZIF 滑块锁 | descr 一致 | **PASS** |
| pin1 朝向 | 目录 PCB layout（安装面视）：**Circuit No.1 = 顶行最右** | footprint pin1 在 **−X（左）**；板位 0°「1 朝 −x」 | **OPEN→Fei**：相对屏幕 FPC 同侧须目视；或确认是否应 180° |

渲染裁图（临时）：`docs/specs/_tmp_pdf_extract/j1201_*.png`。

#### J1202 `50207-00471-001`

| 项 | 官方来源 | Footprint / 原理图 | 结论 |
|---|---|---|---|
| PN 解码 | 004=4P；7=Tape&Reel+Cover；1=Gold flash LF；001=Black HF | Value=`50207-00471-001` | **PASS** |
| 类型 | 0.8 mm WTB Header **SMT S/T（直立）** | `ACES_50207-004_1x04_P0.80mm_Vertical` | **PASS** |
| A/B/C/D（4P） | A=2.40 / B=3.50 / **C=5.38** / D=4.64 | descr 同；STEP dx=5.380 | **PASS** |
| 信号焊盘 | 0.5×1.0、pitch 0.80 | pads 0.5×1.0 @ pitch 0.80 | **PASS** |
| 固定焊盘 MP | 推荐约 **1.2×1.7** | footprint **0.7×1.7**（内缘距端脚中心 0.70） | **COND/偏差**：宽小于推荐；是否加宽 ☐ Fei |
| 配合高 | Mate drawing **(3.95) mm**；单体高约 2.70 | descr Mated height 3.95 | **PASS（纸面）**；机壳出线 ☐ Fei |
| 电气脚序 | 官方不规定风扇线色；工程约定 | `12_hmi.kicad_sch`：1=FAN_5V，2=GND，3=FAN_TACH_J，4=FAN_PWM_OD | **PASS（与归档表一致）** |

渲染裁图：`docs/specs/_tmp_pdf_extract/j1202_*.png`。

## 3. 修订

| 日期 | 内容 |
|---|---|
| 2026-10-24 | 加归档勾选栏 |
| 2026-10-26 | BOT 最大纸面核验：勾选官方 2D/STEP；J1202 脚序/几何；J1201 几何/FPC 厚；留下 1:1 插合与 J1201 pin1↔FPC、J1202 MP 加宽决策给 Fei |
