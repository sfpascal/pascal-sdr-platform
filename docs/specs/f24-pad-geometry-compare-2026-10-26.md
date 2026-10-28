# F24 PowerPAK PAD 几何纸面比对（2026-10-26）

> **不**关闭 F24 电气；**不**放行入口大电流铜。  
> 锁料：`SQJQ980EL`（PowerPAK 8×8L Dual）+ footprint `pascal:Vishay_PowerPAK_8x8L_Dual`。  
> 手册：已归档 `docs/datasheet/SQJQ980EL/sqjq980el.pdf`（Vishay doc 76465）；PAD Pattern 页 = doc **67489**（与 `SQJQ900E` 同封装页）。  
> 截图：`docs/specs/_tmp_pdf_extract/sqjq_p9.png`（推荐最小焊盘）。

## 1. 封装一致性

| 项 | SQJQ980EL 手册 | Footprint | 结论 |
|---|---|---|---|
| 封装名 | PowerPAK® 8×8L Dual | `Vishay_PowerPAK_8x8L_Dual` | **PASS** |
| 外形 D×E | 约 8.1×8.1（outline 页） | Fab ≈ 8.0×8.1 | **PASS（纸面）** |
| 引脚功能序 | G1/S1/S2/G2 + D1/D2 | pads 1–4 引脚侧；5/6 漏极 | **PASS（与既有库约定）** |

## 2. 推荐最小焊盘 vs footprint（尺寸表）

源：Vishay PAD Pattern doc 67489（`sqjq980el.pdf` p9 / `sqjq900e.pdf` p9）。单位 mm。

| 特征 | Vishay 推荐最小（手册标注） | `pascal:Vishay_PowerPAK_8x8L_Dual` | 判定 |
|---|---|---|---|
| 引脚焊盘尺寸 | ≈ **0.85 × 0.82**（另见 0.88） | **1.15 × 0.82**（pads 1–4） | **PASS***（大于最小；X 向加宽 0.30） |
| 相邻引脚中心距 | **2.03** | pad1↔2 = **2.03**（−3.045 ↔ −1.015） | **PASS** |
| 引脚排跨距（1↔4 中心） | 2.03×3 = 6.09 | **6.09** | **PASS** |
| 漏极主宽（单侧） | **3.05** | custom 主区+侧耳合计宽 ≈ **3.725**（含侧耳至外包） | **PASS***（含 8.25 外包侧耳） |
| 漏极间隙 | **0.80** | 左漏右缘 x=−0.40 / 右漏左缘 x=+0.40 → 间隙 **0.80** | **PASS** |
| 漏极左右外包 | **8.25** | pad5/6 外包 x=±**4.125** → 跨距 **8.25** | **PASS** |
| 漏极顶边外包（对 8.00 顶宽） | 顶宽 **8.00** | 顶侧耳结构在 custom poly 内 | **PASS（结构对齐）** |
| 漏极↔引脚间隙 | **1.94** | 漏极 maxY=1.29；引脚 pad 顶≈3.23 → **≈1.94** | **PASS** |
| 漏极膏层 | （手册最小铜盘） | 每漏极 4× **1.25×1.65** 膏（descr 约 66% 覆盖） | **卫生 OK**；工艺 ☐ 板厂 |
| Courtyard | n/a | ±4.38 × ±4.3 | ☐ Fei 目视 courtyard vs 邻件 |

\*「大于推荐最小」在 Vishay 惯例下可接受；若 DFM 要求严格贴图，可将引脚盘改回 0.85×0.82。

## 3. 结论（纸面）

| 门 | 状态 |
|---|---|
| PAD 几何纸面比对 | **COND PASS（2026-10-26 BOT）** — 关键尺寸对齐；引脚盘有意加大 |
| datasheet PDF 归档 | **DONE** — `docs/datasheet/SQJQ980EL/sqjq980el.pdf` |
| UIS / 热插台架 | **仍 OPEN**（不由此文关闭） |
| 入口大电流铜 | **仍 NO-GO**（须 Fei 明示 + UIS/DFM） |

## 4. 仍需 Fei

1. 目视确认 KiCad 3D/焊盘与 `sqjq_p9.png` 无镜像、无错脚。  
2. 是否接受引脚盘 1.15 宽（vs 手册 0.85）。  
3. UIS 台架按 [`f24-uis-pulse-plan-2026-10-23.md`](f24-uis-pulse-plan-2026-10-23.md) 执行后才能谈电气 CLOSE / 铜 GO。

## 5. 修订

| 日期 | 内容 |
|---|---|
| 2026-10-26 | 初稿：980EL PDF 归档 + 与 `Vishay_PowerPAK_8x8L_Dual` 尺寸表比对 |
