<!-- English filename alias; canonical Chinese file: layout2-silk-layout-说明-20261102.md -->

# pascal-sdr-min-layout2 — 丝印及布局说明（装配目录）

> **Authority:** Fei t118u — hardware/kicad/pascal-sdr-min/assembly/ 增加 layout2 丝印及布局说明  
> **Board:** hardware/kicad/pascal-sdr-min/pascal-sdr-min-layout2.kicad_pcb  
> **Source HMI:** pascal-sdr-min.kicad_pcb（坐标 x' = x - 141, y' = y - 148）  
> **Time:** 2026-11-02 11:44:23 Asia/Shanghai  
> **Status:** 装配资料已落档 — **local only, not pushed**  
> **Gate:** 非 placement freeze / 非铜 GO

## 0. 一句话

layout2 为人机（HMI）七类已落位的手摆板：LED/AMOLED、按键、USB/B2B/风扇/M.2、射频座、安装孔、激光定位、竖边禁布+覆铜过孔。**其余模块未放**，留给手摆。本目录提供与板并存的坐标 CSV、丝印位号表与布局示意图。

## 1. 本目录 layout2 产物（与主板 assembly 并存）

| 文件 | 用途 |
|------|------|
| p-positions-layout2-hmi-20261102.csv | 贴片/落位坐标（含 SourceX/Y 对照 min） |
| layout2-silk-refdes-map-20261102.csv | 丝印/位号向导：分类、面、坐标、SilkNote |
| layout2-silk-layout-map-20261102.svg | 布局示意图（浏览器打开） |
| layout2-silk-layout-说明-20261102.md | 本文（中文主说明） |
| layout2-silk-layout-notes-20261102.md | 同文英文文件名副本，便于工具索引 |

主板另有 p-positions.csv、
efdes-top.pdf、
efdes-bottom.pdf — **不要覆盖**；layout2 一律 layout2- / p-positions-layout2- 前缀。

历史：p-positions-layout2-sort-category-20261031-225356.csv 为旧「板外分类停放」快照，**不是**当前 HMI 板。

## 2. 丝印约定（layout2 现状）

| 项 | 说明 |
|----|------|
| 板级 gr_text 丝印 | **无**（与当前 pascal-sdr-min 一致：HMI 依赖封装自带 F/B.SilkS 位号） |
| 位号可见性 | 各封装 Reference 在对应 F.SilkS / B.SilkS；B.Cu 器件看背面丝印 |
| 推荐查阅 | 打开 SVG + layout2-silk-refdes-map-*.csv；KiCad 开 pascal-sdr-min-layout2，显示 Silk + Fab |
| 后续加网印文案 | USB/KEY/RF 功能名若要加板级文字，另开任务；**本稿不落板改字** |
| M.2 尖端 | J1303 + MH5_3D（Würth 9774025243R）：贴面 Ø5.3 + Ø3.0 NPTH，对面无铜环；3D 只挂 MH5_3D |

### 2.1 按类位号（丝印核对清单）

| 类 | Refs | 面 | 丝印关注 |
|----|------|----|----------|
| 1 LED / AMOLED | D0115, D1201, D1202, J1201 | F | LED 极性/位号；FPC pin1 |
| 2 按键 | SW1201–SW1203 | F | 位号；键距 **6.0 mm** |
| 3 USB | J0101, J0102 | F | 边沿 USB-C 位号 |
| 3 B2B | J1301, J1302 | B | 背面丝印 |
| 3 风扇 | J1202 | F | 左边沿 |
| 3 M.2 | J1303, MH5_3D | B | 插座+螺柱 3D；勿把 Würth STEP 嵌回 TE 封装 |
| 4 射频座 | J1001–J1006, J1101, J1102 | F | 底边/顶边 GPPO；J1102 顶右 |
| 5 安装孔 | MH1–MH4 | F | 四角 M2 |
| 6 激光定位 | FID1–FID10 | F/B 见 CSV | 光点净空，勿盖油墨 |
| 7 竖边 | EDGE_* zones + 36 vias | — | 非丝印；禁布+GND 覆铜+缝合过孔 |

## 3. 布局坐标摘要（板心原点，mm）

### 3.1 LED / AMOLED / 按键 / USB

| Ref | X | Y | Rot | Side |
|-----|---|---|-----|------|
| D0115 | 26.250 | 45.955 | 0 | F |
| D1201 | 22.160 | 45.955 | 0 | F |
| D1202 | 18.070 | 45.955 | 0 | F |
| J1201 | 22.160 | 42.300 | 0 | F |
| SW1201 | -0.960 | 45.650 | 0 | F |
| SW1202 | 5.040 | 45.650 | 0 | F |
| SW1203 | 11.040 | 45.650 | 0 | F |
| J0101 | -29.000 | 45.700 | 180 | F |
| J0102 | -16.000 | 45.700 | 180 | F |

### 3.2 B2B / 风扇 / M.2

| Ref | X | Y | Rot | Side |
|-----|---|---|-----|------|
| J1301 | -34.500 | 10.000 | 90 | B |
| J1302 | 34.500 | 10.000 | 90 | B |
| J1202 | -37.500 | -27.700 | 90 | F |
| J1303 | 16.195 | 12.950 | 90 | B |
| MH5_3D | -12.055 | 12.950 | 90 | B |

### 3.3 射频座

| Ref | X | Y | Rot | Side |
|-----|---|---|-----|------|
| J1101 | -30.000 | -48.000 | 0 | F |
| J1003 | -20.000 | -48.000 | 0 | F |
| J1004 | -10.000 | -48.000 | 0 | F |
| J1005 | 0.000 | -48.000 | 0 | F |
| J1006 | 10.000 | -48.000 | 0 | F |
| J1001 | 20.000 | -48.000 | 0 | F |
| J1002 | 30.000 | -48.000 | 0 | F |
| J1102 | 30.500 | 48.000 | 180 | F |

### 3.4 MH / FID

见 layout2-silk-refdes-map-20261102.csv（FID4/5/6/8 = B；其余 FID 与 MH1–4 = F）。

## 4. 竖边禁止布线 / 覆铜 / 过孔（类 7）

| 项 | 规格 |
|----|------|
| 开窗 | 左右 Edge.Cuts 内约 **1.5 mm** |
| 覆铜 | EDGE_SHIELD_LEFT/RIGHT_F/B → GND |
| 禁布 | EDGE_KEEPOUT_LEFT/RIGHT：挡走线/焊盘/封装；过孔与覆铜允许 |
| 缝合 | **36** 颗板级过孔，间距约 **2.5 mm** |
| Edge.Cuts | 闭合 bbox ≈ (−41.025, −48.025)–(41.025, 48.025) |

## 5. 未放置（明确）

电源岛、MPSoC/LPDDR、ADRV、GNSS 模组、时钟树阻容、测试点等 **均未上板**。手摆时从原理图 **Update PCB from Schematic** 拉回；勿把旧 layout2-sort-category CSV 当当前坐标。

## 6. 如何打开（Fei）

1. 工程 pascal-sdr-min.kicad_pro → 板 **pascal-sdr-min-layout2**（Reload）。  
2. 浏览器打开 ssembly/layout2-silk-layout-map-20261102.svg 对照。  
3. 贴片/位号用两个 CSV；改位后按 docs/specs/assembly-sync-memo-2026-10-30.md 再刷本目录。  
4. 详细执行纪要仍见 docs/specs/layout4-hmi-from-min-2026-11-02.md + 
ename-layout4-to-layout2-2026-11-02.md（历史文件名保留）。

## 7. Gates

| Gate | Status |
|------|--------|
| layout2 assembly 丝印+布局说明 | **DONE**（本文 + CSV + SVG） |
| 非 HMI 落位 | hand (Fei) |
| 铜 GO / placement freeze | **NO-GO** |
| Push | **not done** |

## Refdes map PDFs (same pipeline as main board)

- `refdes-top-layout2.pdf` — front F.Fab + Edge.Cuts + AMOLED/fan/RF overlay
- `refdes-bottom-layout2.pdf` — back (mirrored) B.Fab + Edge.Cuts + overlay

Generate from `hardware/kicad/tools`:

```
"D:\Program Files\KiCad\10.0\bin\python.exe" silk_map.py --pcb ..\pascal-sdr-min\pascal-sdr-min-layout2.kicad_pcb --suffix=-layout2
```
