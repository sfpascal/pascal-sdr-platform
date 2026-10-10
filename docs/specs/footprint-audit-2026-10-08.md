# 全部器件封装 / 焊盘对照原厂手册审计（2026-10-08）

范围：当前 BOM 中全部 82 个器件（含 DNP、无料焊盘 TC2050），逐个对照 `docs/datasheet/<器件>/` 中的外形图、推荐焊盘（land pattern）和钢网页。核对项：焊盘数量与编号、pin 1 位置与旋向、节距、行/列跨距、焊盘尺寸、EP 尺寸与编号、阻焊（NSMD/SMD）、钢网开口、符号引脚号 ↔ 焊盘号。页码为 PDF 物理页。

判定口径：

- **PASS**：编号/位置正确，尺寸与手册推荐焊盘一致或偏差 ≤ 0.05 mm；手册不给焊盘时按外形图核对焊盘完全覆盖引脚。
- **MINOR**：编号正确，但尺寸偏离手册推荐焊盘（KiCad IPC 加长等）。
- **FAIL**：尺寸或阻焊方式与手册冲突，影响焊接质量。

用户要求"严格按照手册"，所以 **所有 FAIL 和手册给出明确推荐焊盘的 MINOR 都已改为 `pascal:` 自建封装**（生成器 `hardware/kicad/lib/tools/gen_pascal_lib.py`），符号默认封装和 `.pcba-workflow/sourcing-lock.csv` 已同步。

## 1. 结论

| 类别 | 数量 | 处理 |
|---|---|---|
| FAIL | 4（`TPS82085` SIL0008C、`TPD4E02B04` DQA、`TPS72012` / `TVS2200` DRV） | 全部重建 |
| MINOR / 缺封装 → 已改 | 22 个新封装（含 3 颗原无官方件的电感） | 按手册焊盘重建；TC2050、SKRTLAE010 补禁布区 |
| MINOR → 保留 | 6 | 见 §4（符号映射提醒或手册无可用焊盘） |
| UNVERIFIED | 0（Molex `105314-1204` 已于当日取得 SD 图纸并修正，见 §5） | — |
| 10-08 后加 | 3 个新封装：`ADI_MS10_MSOP-10_3x3mm_P0.5mm`（`LTC4368-2`）、`Vishay_PowerPAK_8x8L_Dual`（`SQJQ900E`）、`R_Vishay_WSL2726_Kelvin`；`LM74700` 复用 DBV0006A | Nano-Fit 保护替换 `V15P8HM3`，见 [`vin-protection-stock-eval-2026-10-08.md`](vin-protection-stock-eval-2026-10-08.md) §5；`V15P8HM3` 不再在 BOM |
| PASS | 其余 | — |

小 IC 组另由两个独立子审计复核（结论一致，补出 `74LVC1G125` 一项；`TPD2E2U06` 宽 +0.05、`ADS7953` 跨距 −0.075 判为可忽略）。

改完后：48 个 `pascal:` 封装全部经 `kicad-cli fp upgrade` 解析通过；35 个自建符号"引脚号 ↔ 名称 / 类型"映射与改前一致（`sym_equiv.py` 差异 0），ADRV9009 196 球坐标不变；`lib_smoke_test.py` ERC 只有未连接 / 未驱动等孤立实例预期项。

## 2. 新建 / 替换的封装

| 器件 | 原封装 | 新封装 `pascal:` | 依据（手册页） | 主要差异 |
|---|---|---|---|---|
| `TPS82085SILR` ×7 | `Package_LGA:Texas_SIL0008C_…` | `TI_SIL0008C_MicroSiP-8-1EP_2.8x3mm_P0.65mm_EP1.1x1.9mm_SMD` | tps82085 p20 外形、p21 焊盘、p22 钢网 | 原为 0.65 × 0.5 非阻焊定义；改为铜 0.6 × 0.5 + 阻焊/钢网 0.5 × 0.4（SMD），EP 钢网 2 × 1.04 × 0.85（85 %） |
| `TPD4E02B04DQAR` | `USON-10_2.5x1.0mm_P0.5mm` | `TI_DQA0010A_USON-10_2.5x1mm_P0.5mm` | p23–25 | 原 10 × 0.55 × 0.30；手册 8 × 0.565 × 0.2 + 3/8 脚（宽 GND 引脚）0.565 × 0.4，列中心距 0.835，3/8 钢网 0.36 |
| `TPS72012QDRVRQ1`、`TVS2200DRVR` ×3（10-08 加 VIN 一颗） | `WSON-6-1EP_2x2mm_…` | `TI_DRV0006A_WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm` | tps720-q1 p25–27；tvs2200 p18–20 | 原 0.375 × 0.40（宽于引脚最大 0.30）；改 0.45 × 0.30 @ ±0.975，EP 钢网 2 × 1.0 × 0.7（88 %） |
| `TPS709xx` ×3、`LP5907` | `SOT-23-5` | `TI_DBV0005A_SOT-23-5` | tps709 p34、tps709-q1 p32、lp5907 p38 | 1.325 × 0.6 @ ±1.1375 → 1.1 × 0.6，跨距 2.6 |
| `TPS2552-1`、`TPS22918` ×3、`TPS3808`、`REF3425`、`SN74LVC1T45` ×4 | `SOT-23-6` | `TI_DBV0006A_SOT-23-6` | 各手册 DBV0006A 焊盘页 | 同上 |
| `PCA9306DCUR` | `VSSOP-8_2.3x2mm_P0.5mm` | `TI_DCU0008A_VSSOP-8_2.3x2mm_P0.5mm` | pca9306 p32 | 1.25 × 0.35 @ ±1.40 → 0.85 × 0.30 @ ±1.55 |
| `SN74LVC2G17DCKR` | `SOT-363_SC-70-6` | `TI_DCK0006A_SC-70-6` | sn74lvc2g17 p21 | 1.025 × 0.35 @ ±0.8375 → 0.9 × 0.4 @ ±1.1 |
| `SN74AXC4T774RSVR` ×2 | `UQFN-16_1.8x2.6mm_P0.4mm` | `TI_RSV0016A_UQFN-16_1.8x2.6mm_P0.4mm` | p40–41 | 焊盘长 0.8 → 0.6（pin 1 0.7），不再伸出本体 |
| `TPS65400QRGZRQ1` | `VQFN-48-1EP_7x7mm_…EP4.1` | `TI_RGZ0048B_VQFN-48-1EP_7x7mm_P0.5mm_EP4.1x4.1mm` | p74–76 | 0.25 × 0.875 → 0.24 × 0.6 @ 跨距 6.8；EP 钢网 9 × 1.17（73 %） |
| `NCV59748MWADJTBG`（10-08 晚换 `NCV59744`，新封装 `onsemi_485DB_QFN-20-1EP_5x5mm_P0.65mm_EP3.3x3.3mm` 按 ncv59744-d p11） | `WDFN-10-1EP_3x3mm_…EP1.8x2.5` | `onsemi_485C_DFN-10-1EP_3x3mm_P0.5mm_EP1.9x2.64mm` | p11 订货 → Case 485C，p12 推荐焊盘 | 0.25 × 0.75 → 0.30 × 0.55，外跨距 3.30；EP 1.8 × 2.5 → 1.90 × 2.64（焊盘–EP 间隙 0.15，为原厂值） |
| `SGM3833BYTQ16G` | `QFN-16-1EP_3x3mm_…EP1.7` | `SGMicro_TQFN-16-1EP_3x3mm_P0.5mm_EP1.7x1.7mm` | p12 | 0.25 × 0.825 → 0.24 × 0.7，外/内跨距 3.6 / 2.2 |
| `9FGV0241AKILFT` | `VQFN-24-1EP_4x4mm_…EP2.45` | `Renesas_NLG24P1_VFQFPN-24-1EP_4x4mm_P0.5mm_EP2.45x2.45mm` | p14 | 焊盘长 0.775 → 0.55，外跨距 4.75 → 4.30 |
| `USB3320C-EZK-TR` | `QFN-32-1EP_5x5mm_…EP3.3` | `Microchip_32QFN-5x5B_QFN-32-1EP_5x5mm_P0.5mm_EP3.3x3.3mm` | DS00001792E p64–65 | 0.25 × 0.875（超 Y max 0.75）→ X 0.24 / Y 0.69；钢网 0.23 × 0.62，EP 3 × 3 × 0.80 |
| `SQJ479EP` | `PowerPAK_SO-8L_Single` | `Vishay_PowerPAK_SO-8L_Single_MinPad` | p9（doc 63818） | 原比"推荐最小焊盘"小 0.05–0.10；改为引脚 0.41 × 0.82、漏极 4.061 × 3.63 + 5.0 × 0.51 横条 + 0.595 × 0.61 侧耳（单一多边形焊盘），原点与官方件相同 |
| `74LVC1G125GW,125` | `SOT-353_SC-70-5` | `Nexperia_SOT353-1_TSSOP-5_SC-88A` | Nexperia SOT353-1 封装文件 p3（已入库 `74LVC1G125/Nexperia_SOT353-1.pdf`） | 1.025 × 0.35 @ ±0.838 → 0.75 × 0.40 @ ±0.975，钢网 0.65 × 0.30 |
| `RV-3028-C7` | `MicroCrystal_C7_SON-8_…` | `MicroCrystal_C7_SON-8_1.5x3.2mm_P0.9mm_MfrLand` | 手册 p1 / App-Manual p107 | 0.95 × 0.65 @ ±0.65 → 0.8 × 0.5 @ ±0.6，相邻间隙 0.25 → 0.4 |
| `OT322524MJBA4SL` | `Oscillator_SMD_Abracon_ASE-4Pin_3.2x2.5mm` | `Oscillator_YXC_YSO110TR_3.2x2.5mm` | YSO110TR p2–3 | 1.3 × 1.1 @ ±0.825 → 1.3 × 1.2 @ ±0.95 |
| `BLM31KN121SN1L` ×2 | `L_1206_3216Metric` | `L_Murata_BLM31KN_1206` | Murata 规格 p6 §12.1 | 1.15 × 1.8 @ ±1.575 |
| `BLM18KG471SN1D` | `L_0603_1608Metric` | `L_Murata_BLM18KG_0603` | Murata 规格 p9 §10-1 | 0.6 × 0.7 @ ±0.65（外跨 1.9，间隙 0.7） |
| `FBMJ2125HS420-T` | `L_0805_2012Metric` | `L_TaiyoYuden_FBMJ2125_0805` | FB M 目录 p109（已入库 `FBMJ2125HS420/TaiyoYuden_FB-M_catalog.pdf`） | 0.875 × 1.2 → 1.4 × 1.65 @ ±1.3（原长度只有推荐值 62 %） |
| `XGL4020-102MEC` | 无官方件 | `L_Coilcraft_XGL4020` | Doc 1529 p3 | 0.98 × 3.4，中心距 2.37；丝印标起始端（接 SW 节点） |
| `DFE322520FD-4R7M=P2` ×2 | 无官方件 | `L_Murata_DFE322520F` | 规格 p4、p8 | 0.95 × 2.8 @ ±1.375；线圈下 F.Cu 禁布区 |
| `LQH3NPN100MMEL` | 无官方件 | `L_Murata_LQH3NP` | O05E 目录 PDF p141 | 0.8 × 2.7 @ ±1.1 |
| Tag-Connect `TC2050-IDC-NL` | 官方 `…_with_bottom_clip` | `Tag-Connect_TC2050-IDC-NL_2x05_P1.27mm_Vertical_with_bottom_clip_NoTracks` | TC2050-IDC-NL-FP Note 1 | 官方副本，keepout 由"允许走线"改为禁走线 |
| ALPS `SKRTLAE010` ×3 | 官方 `…_Alps_SKRTLAE010` | `SW_Push_1P1T-MP_NO_Horizontal_Alps_SKRTLAE010_Keepout` | 手册 p1 | 官方副本，把只画在 Dwgs.User 的"禁止走铜区"（x ±1.0，y 0.3–1.5）补成 F.Cu rule area |

另外修正：`TPD2S300` YFF0009 阻焊外扩 0 → 0.025（开窗 0.28，p35 NSMD）；`MT25QU01G` 描述页码 p80+ → p12；`XAZU4EV` 描述补"钢网 p298"。

3D 模型：上述新封装引用同外形的 KiCad 官方 STEP（`${KICAD10_3DMODEL_DIR}`），原点一致；~~XGL4020 / DFE322520F / LQH3NP 暂无模型~~ → 10-08 补齐：XGL4020 用 Coilcraft 官方 `XGL4020.STEP`（本地 `pascal.3dshapes/Coilcraft_XGL4020.step`，不入库，按 `docs/datasheet/XGL4020/README.md` 下载；Y 轴朝上，封装里 rotate −90 / z +0.1，顶面起始端竖条与 pad 1 同侧已渲染核对）；DFE322520F、LQH3NP 官网产品页（pim.murata.com）不可达、EasyEDA 模型外形不符（高度 1.3 / 1.5 mm 的他家件），改用 `gen_box_step.py` 按手册外形生成长方体模型（3.2 × 2.5 × 2.0、3.0 × 3.0 × 1.4，含端电极）。

### 2.x 10-10 缩小选型新增 / 改用封装（[`compact-parts-eval-2026-10-10.md`](compact-parts-eval-2026-10-10.md)）

| 器件 | 封装 | 依据 | 核对结果 |
|---|---|---|---|
| `74438357100`（L0203 / L0204） | 官方 `Inductor_SMD:L_Wuerth_MAPI-4030` + 官方 STEP | Würth DS rev 003.002 p1 推荐焊盘 1 | 0.98 × 3.7，内间距 1.39 / 外沿 3.35 → 中心 ±1.185，与官方件一致；焊盘下不走线不打孔（布局约束） |
| `DFE322520FD-2R2M=P2`（L0302 / L0303 / L0305） | `pascal:L_Murata_DFE322520F`（已有） | 同 `DFE322520FD-4R7M` 行 | 同系列同外形，沿用 |
| `DFE201610E-100M=P2`（L1203） | 官方 `Inductor_SMD:L_Murata_DFE201610P` + 官方 STEP | Murata DFE201610E 系列页推荐焊盘 | 1.6 长、外沿 2.0、间隙 0.9 → 0.55 × 1.6 @ ±0.725，与官方件一致 |
| `BLM18KG121TN1D`（FB1201） | `pascal:L_Murata_BLM18KG_0603`（已有） | 同 `BLM18KG471SN1D` 行 | 同系列，沿用 |
| `PMEG4030ER`（D0103 / D0104 / D0116） | 官方 `Diode_SMD:Nexperia_CFP3_SOD-123W` + 官方 STEP | Nexperia DS Table 2 | 脚 1 = K（标记条）、脚 2 = A，与 `Device:D_Schottky` 一致 |
| `T520B227M006ATE025`（C0290）、`2R5TPE220MLB`（C0390 / C0392） | 官方 `Capacitor_Tantalum_SMD:CP_EIA-3528-21_Kemet-B`（与 C0391 `4TPB68M` 同） | EIA 3528-21 标准 B 壳 | + = 脚 1；壳高 ≤ 2.1 mm（3528-21），低于 2.7 mm 限高 |
| `OT201633.3333MJBA4SL`（Y0404） | **新建** `pascal:Oscillator_YXC_YSO110TR_2.0x1.6mm`（3D 用 `gen_box_step.py` 2.0 × 1.6 × 0.9 长方体） | YSO110TR DS p2 2016 推荐焊盘 | 0.9 × 0.8，X 间隙 0.5 / Y 间隙 0.3 → 中心 (±0.7, ±0.55)；脚序同 3225 版（1 OE 左下 / 2 GND / 3 OUT / 4 VDD） |

原 `L_Murata_LQH3NP`、`Oscillator_Microchip_VCC1_LDFN-4_7.0x5.0mm`、`L_Murata_BLM31KN_1206`（FB1201 位）、`Diode_SMD:D_SMA`（D0103 / D0104 / D0116 位）、`CP_EIA-7343-31_Kemet-D` 在本板上不再使用 / 少用；库内封装保留。

## 3. PASS（已逐项核对，无需改动）

- **BGA / CSP / 模块**：`XAZU4EV` SFVC784（UG1075 p254、p297–298，784 球双向比对）、`ADRV9009` BC-196-13（p127 + 评估板 U101 焊盘）、`MT53D512M32D2DS` WFBGA-200（p22、p25）、`MT25QU01G` TBGA-24（p9、p12）、`STM32G071EBY6TR` WLCSP-25（p113–114）。
- **QFN / DFN**：`AD9545`（CP-48-13 p173）、`AD9528`（CP-72-6）、`HD3SS3212`（RKS0020A p20–22）、`TUSB1044`（RNQ0040A p65–67）、`MPM3860`（p19）、`TPS62916`（RPY0014A p35–37）、`TPS259474L`（RPW0010A p72–74）、`TPS62913`（RPU0010A p38–40）、`STM6601`（TDFN-12 p43–44）、`TMP1075`（DSG0008A p44）、`NXS0506GU`（SOT1161-1 Fig 2）。
- **小封装 / 分立**：`ADS7953-Q1`（DBT0038A p49–50）、`TPD2E2U06`（DRL0005A p17–18）、`TPD1E10B06`（DPY0002A p19–20）、`Si2302CDS` / `SI2301CDS`（SOT-23，Vishay AN826）、`BAT54S`、`BAT54J`、`PESD5V0F1BL`、`V15P8HM3`（TO-277A p4）、`SHT40`（p16）、`ISM330DHCX`（p146）、`LIS2MDL`（p28）。
- **无源 / 晶振 / 连接器**：`S3225000081040`、`ROM1490X`、`CVHD-950X`、`VCC1`、`IHLP-2525CZ`、`74438356022`、`TCM1-83X+`（DB1627）、`ADT1-1+`（CD542）、`SK6805-1515`、`ML414H IV01E`、`FH26W-33S-0.3SHW`、`FX23L-60S`、TE M.2 `1-2199230-5`、`UT12113-1240H-7H`、`GPPO-JHD12`、Molex `53261-0471`（焊盘 PASS；pin 1 方向 10-08 按单件图 532610001-SD E1 第 2 页元件面视图核对 PASS）。

## 4. 保留的 MINOR / 提醒（不改封装）

| 器件 | 说明 |
|---|---|
| `ZED-F9P`（官方 `RF_GPS:ublox_ZED`） | 长边焊盘中心 ±7.50，-04B 手册 p20 推算 ±7.45（差 0.05）；courtyard 不含 0.3 mm 分板残留 tab（p21）。本地只有 -04B 手册，-15B 未入库；布局时按 tab 留空 |
| `TPS25730DREFR`（官方 REF0038A） | 几何正确；合并焊盘只有 20 / 23 / 32 / 34 号（无 21、22、24、25、33、35），EP 为 39 / 40。建符号时合并引脚必须映射到这些号 |
| `BZB84-B16`（SOT-23） | 封装 PASS；KiCad 无专用符号，必须用 `Device:D_Zener_Dual_CommonAnode_KKA`（1 K1 / 2 K2 / 3 A），**不能**用 `BZX84Cxx` |
| `AD9545` / `AD9528` | ADI 不给焊盘图，IPC 加长焊盘是唯一参考；外形全部吻合 |
| `BLM31KN121SN1L` | 封装已改；另需走线/焊盘宽 ≥ 3.3 mm（35 µm 铜，6 A，p6），属布线规则 |
| `SHT40` / `74438356022` / `TCM1-83X+` | 器件下方禁铜 / 禁走线 / 整片 GND + 7 孔，属布局约束 |

## 5. 未闭合

- ~~**Molex `105314-1204`** UNVERIFIED~~ → **已闭合**：经 molex.com 产品页取得 `SD-105314-100` rev H1（入库 `docs/datasheet/105314-1204/1053141204_sd.pdf`，另附 `PS-105300-100-001.pdf`）。第 1 页推荐 PCB（元件面视图，板厚 1.6–2.4）：引脚孔 Ø1.20 ±0.05、节距 2.50；侧视图定位柱中心到近 / 远排引脚 7.18 / 9.68；CKT 1、2 在远排，LAST CKT 在近排靠 U 基准一侧 —— 官方封装引脚孔、编号、9.68 间距全部一致。差异只在定位孔：图纸为 U 基准 Ø1.60 +0.05 圆孔 + 另一侧 1.75 +0.10 × 1.60 +0.05 长圆孔，官方件两孔均为 Ø1.7 圆孔（超圆孔上限、长圆方向偏紧）→ 新建 `pascal:Molex_Nano-Fit_105314-xx04_2x02_P2.50mm_Horizontal_SD105314`（官方副本，两孔改为 Ø1.625 / 1.625 × 1.80 中值）。注：PCB 图中 "9.99" 与带框 7.18 + 2.50 节距不自洽，以侧视图 7.18 / 9.68 为准。图纸推荐板厚 1.6–2.4 mm，本板 1.55 mm 略低于下限，分叉塑料定位柱保持力需在首板实测（PS-105300-100 无更薄板数据）。
- ~~**Molex `53261-0471` pin 1 方向**~~ → **已闭合**：molex.com 单件图 `532610471_sd.pdf`（532610001-SD E1）第 2 页推荐 PCB 为元件面视图，信号焊盘在固定脚下方、CIRCUIT 1 在右；旋转 180° 即官方封装（信号焊盘在上、pad 1 在左），一致。
- ~~3 颗新建电感无 3D 模型~~（10-08 已补，见 §2 末"3D 模型"段）。

## 5.1 10-10 原理图侧补正（PCB 依赖检查发现）

审计结论正确，但原理图生成器没跟上，网表与封装对不上：

| 位号 | 问题 | 处理 |
|---|---|---|
| U1105 `SN74LVC2G17DCKR` | p11 仍填 5 脚 `SOT-353_SC-70-5`，6 脚 `GNSS_PPS` 无焊盘 | 改 `pascal:TI_DCK0006A_SC-70-6`（§2 审定件） |
| U0604 `TPS2116DRLR` | p06 填 6 脚 `SOT-563`，7 脚 VOUT / 8 脚 ST 无焊盘；本器件原未列入审计 | 改官方 `SOT-583-8`：tps2116 p3 脚表 + p23 DRL0008A 推荐焊盘 8 × 0.67 × 0.3、节距 0.5、跨距 1.48，与官方件 ±0.74 完全一致 → **PASS** |
| J1201 / J1301 / J1302 | 符号固定脚 MP1 / MP2，封装两焊盘同号 `MP` → 屏蔽壳 GND 不进网表 | 符号改单脚 `MP`（KiCad 惯例，两焊盘同网），p12 / p13 接 GND |
| Y0501 `ABS07-32.768KHZ-T` | p05 填 `Crystal_SMD_2012`（2.0 × 1.2），器件实为 3.2 × 1.5 × 0.9；本器件原未列入审计 | ABS07 手册 p4 推荐焊盘 2 × 1.1 × 1.9、内间距 1.4（中心 ±1.25）；官方 `Crystal_SMD_3215` 为 1.0 × 1.8（MINOR）→ 新建 `pascal:Crystal_Abracon_ABS07_3.2x1.5mm` 按手册，3D 借官方 3215 模型 |
| U1101 / U1209 `LP5907` / `TPS70930`；U1103 / U1104 / U1202 / U1301 `SN74LVC1T45`；U1210 `PCA9306` | p11 / p12 / p13 仍用官方 `SOT-23-5` / `SOT-23-6` / `VSSOP-8_2.3x2mm`，未切到 §2 审定件 | 改 `pascal:TI_DBV0005A_SOT-23-5` / `TI_DBV0006A_SOT-23-6` / `TI_DCU0008A_VSSOP-8_2.3x2mm_P0.5mm`（锁料表一直写的就是这三个） |

3D 模型（10-10 补齐）：板上 39 种封装原先缺模型（官方 kicad-packages3D 里也没有这些文件）。处理：

- 有同体官方模型的直接借用：AD9545 `QFN-48 EP5.6` → `QFN-48 EP5.15`；TPS25730 `REF0038A` → `Texas_RNQ0040A`（6 × 4）；TMP1075 `DSG0008A_ThermalVias` → `WSON-8 2x2 EP0.9x1.6`；9FGV0241 `NLG24P1` → `Texas_RGE0024H`（4 × 4）；SN74AXC4T774 `RSV0016A` → `Nexperia_SOT1161-1` 长方体。
- 其余 34 种由 `gen_box_step.py` `BOXES` 生成单体长方体：X / Y / 最大高度取手册，方向与中心取封装 F.Fab 外框（有 `fp_rect` 取最大矩形）。GPPO-JHD12 按 F.Fab 本体 3.0 × 5.6、板面下 1.33 / 上 1.67（嵌在板边槽里）。
- 库封装：`gen_pascal_lib.py` 遇到本机不存在的官方模型，回落到 `pascal.3dshapes/<封装名>.step`。
- PCB 实例：`hardware/kicad/tools/pcb_3d.py` 按 FPID 改写（PCB 里每个封装自带模型字段，改库不会自动同步）；GUI"从原理图更新 PCB"之后再跑一次。
- 长方体只用于整机干涉 / 高度检查，不代表外形细节；锁料表 `model_3d_status` 逐行核对另做。

10-10 晚补充（锁料表逐行核对）：

- `sourcing_lock.py check3d`：按 KiCad 变换（先 X 后 Y 后 Z，角度取反）把模型包围盒投到板面，与 F.Fab 本体 IoU ≥ 0.6，或模型盖住本体且不出 courtyard，判通过。PCB + 锁料表涉及的 93 种封装 92 种通过；剩 Y0501 是 PCB 里旧的 `Crystal_SMD_2012`，GUI"从原理图更新 PCB"后消失。
- `TI_DCU0008A`（PCA9306）F.Fab 原先 X / Y 写反，按 pca9306 p31 改为本体 2.3（X）× 2.0（沿脚排，Y），已改 `gen_pascal_lib.py` 重生成库。
- 新增 `ADP1763ACPZ-1.3-R7`：官方 `VQFN-16-1EP_3x3mm_P0.5mm_EP1.6x1.6mm` 对 CP-16-22（DS Rev E p21）核过，PASS。`ADM7154ACPZ-1.8-R7`：官方 `DFN-8-1EP_3x3mm_P0.5mm_EP1.65x2.38mm` 对手册封装图核过，PASS（与 ZU11EG 载板 IPC-356 焊盘一致）。两者官方 3D 文件名在本机缺失，`pcb_3d.py` `SUBST` 分别借 `WQFN-16-1EP_3x3mm_P0.5mm_EP1.6x1.6mm` / `DFN-8-1EP_3x3mm_P0.5mm_EP1.66x2.38mm` 同体模型。

## 6. 证据

审计工作区 `D:\pascal-build\fp_audit\`（不入库）：`parts.csv` / `geometry.txt`（82 件清单与几何）、`findings_bga.md`、`findings_qfn.md`、`findings_discrete.md`、`findings_passive_conn.md`、`findings_smallic.md`、各手册页渲染 PNG、`newfp/` 新封装 SVG/PNG、`pads.py`（焊盘坐标导出）。
