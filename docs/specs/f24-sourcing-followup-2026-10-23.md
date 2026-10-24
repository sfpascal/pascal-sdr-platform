# F24 订货 / LCSC 跟进（2026-10-23）

> 状态：**供应侧已冻结关闭**（[`supply-freeze-confirmation-2026-10-23.md`](supply-freeze-confirmation-2026-10-23.md)，2026-10-23 Fei）。C# 已锁定；§2 库存快照仅作历史；**不再**做 LCSC/买家/交期复核，**不再**因供应挡推进。入口大电流铜仍 **NO-GO**（PAD/UIS，非供应）。  
> 锁料：D0101/D0102=`TVS1800DRVR`；Q0110=`SQJQ980EL-T1_GE3`；D0113=`SMAJ24CA`；D0112 VIN=`TVS2200DRVR` KEEP。  
> 入口大电流铜仍 **NO-GO**。关联：[`f24-pre-schematic-checklist-2026-10-23.md`](f24-pre-schematic-checklist-2026-10-23.md)、[`.pcba-workflow/sourcing-lock.csv`](../../.pcba-workflow/sourcing-lock.csv)。

---

## 1. 已填（仓库 + 公开页）

| 位号 | MPN / 订货码 | LCSC C# | 封装 | sourcing-lock | 备注 |
|---|---|---|---|---|---|
| D0101, D0102 | `TVS1800DRVR` | **C2649846** | WSON-6 2×2 (DRV) | 已写；**status=USER_REVIEW** | 同族旧口级曾用 C523793=`TVS2200DRVR`（现仅 D0112） |
| Q0110 | **`SQJQ980EL-T1_GE3`** | **C3279487** | PowerPAK 8×8 Dual | 已写；**status=USER_REVIEW**；备路客供 | **LCSC 仅 13 pcs**，下单/发板前必客供或授权代理 |
| D0113 | `SMAJ24CA` | C148223 | SMA | PASS（既有） | 保持 |
| D0112 | `TVS2200DRVR` | C523793 | WSON-6 DRV | PASS（既有） | VIN KEEP |

公开页：
- TVS1800：https://www.lcsc.com/product-detail/C2649846.html （库存快照取自 image 页 https://www.lcsc.com/product-image/C2649846.html ）
- SQJQ980EL-T1_GE3：https://www.lcsc.com/product-detail/C3279487.html （库存快照取自 https://www.lcsc.com/product-image/C3279487.html ）
- 手册：TI https://www.ti.com/lit/ds/symlink/tvs1800.pdf ；Vishay https://www.vishay.com/docs/76465/sqjq980el.pdf

---

## 2. LCSC 库存 / 价梯快照（2026-10-23）

> 抓取时刻：**2026-10-23 16:04 Asia/Shanghai**。来源：LCSC **product-image** 页（含 In-Stock 与 Qty 价梯）；`product-detail` 经 WebFetch 未吐出库存数字（前端 JS）；`wmsc.lcsc.com` / `cart.lcsc.com` API 404 或 TLS 失败。**非下单凭证**；下单前再刷一次。

| 字段 | TVS1800DRVR (C2649846) | SQJQ980EL-T1_GE3 (C3279487) |
|---|---|---|
| 实时库存 qty | **4,002**（In stock, ships now） | **13**（In stock, ships now） |
| 单价 USD 价梯 | 1+: $0.4044；10+: $0.3202；30+: $0.2789；100+: $0.2426；500+: $0.2327；1,000+: $0.2261 | 1+: $1.9073；10+: $1.8623；30+: $1.8317；100+: $1.8027 |
| 整盘 / 标包 | Standard Packaging **3000 / Full Reel**（LCSC 可散剪） | Standard Packaging **2000 / Full Reel**（LCSC 可散剪） |
| MOQ（页示） | 页上 1+ 起订；整盘 3000 | 页上 1+ 起订；整盘 2000 |
| 交期（有货） | ships now（页示）；无单独 lead-time 字段 | ships now（页示）；**库存仅 13，不够本批×余量** → 须 Digi-Key/Mouser/Vishay 授权或**书面客供** |
| JLCPCB | Extended 候选（同 C#）；基本库未宣称 | 未核 JLCPCB 装配库；勿默认可 SMT |
| 相对本批需求 | TVS×20 量级 → **充足** | FET×10 量级 → **LCSC 不够**（13≈贴紧，无返工余量） |

**工程判断（非 PASS）：**
1. TVS1800：LCSC 可覆盖首批；价梯与整盘已记；仍勿改 lock→PASS，直至采购确认下单 qty + `stock_checked_at`。  
2. SQJQ980EL：**优先客供或授权代理补货**；勿只靠 LCSC 13 pcs 发板。  
3. datasheet PDF 归档、PAD 核对、UIS 仍 OPEN（见 pre-schematic / uis-pulse-plan）。

### 2.1 抓取路径 / 阻塞备注

| URL / 端点 | 结果 |
|---|---|
| `https://www.lcsc.com/product-image/C2649846.html` | **OK** — 库存 4002 + 价梯 |
| `https://www.lcsc.com/product-image/C3279487.html` | **OK** — 库存 13 + 价梯 |
| `https://www.lcsc.com/product-detail/C2649846.html` | 规格 OK；**库存未出现在静态抓取** |
| `https://www.lcsc.com/product-detail/C3279487.html` | 同上 |
| `https://wmsc.lcsc.com/wmsc/product/detail?...` | 404 JSON |
| `https://cart.lcsc.com/api/foreign/product/product-info?...` | TLS EOF |
| `https://jlcpcb.com/api/...getOnlineComponent?componentCode=C2649846` | 404 |

---

## 3. TBD 表（仍须人工闭合）

| 字段 | TVS1800DRVR (C2649846) | SQJQ980EL-T1_GE3 (C3279487) | 谁填 | 填完判据 |
|---|---|---|---|---|
| 实时库存 qty | **4002**（快照） | **13**（快照） | 采购再刷 | ≥ 本批需求或书面客供 |
| 单价 / 币种 | 见 §2 价梯 USD | 见 §2 价梯 USD | 同上 | 写入 lock unit_price + currency |
| MOQ / 整盘 | 3000 T&R（可散） | 2000 T&R（可散） | 同上 | 与 order_quantity 对齐 |
| JLCPCB 基本库 / 扩展库 | TBD（Extended 嫌疑） | TBD | 同上 | 扩展库须接受 setup fee |
| 交期 / 替代渠道 | 有货 ships now | **客供 / Digi-Key / Mouser 必做** | Fei | FET 书面渠道 |
| datasheet PDF 归档 | TBD → `docs/datasheet/TVS1800/` | TBD → `docs/datasheet/SQJQ980EL/` | 工程 | 文件存在 + 与 MPN 一致 |
| Vishay PAD Pattern 核对 | n/a（DRV drop-in） | TBD vs `pascal:Vishay_PowerPAK_8x8L_Dual` | 工程 | 结论写入 pre-schematic §1.2 |
| 旧料库存策略 | 口级 TVS2200 余料？ | SQJQ900E 客供余料？ | Fei 一句 | 本批换料 / 用完 / 报废 |
| lock stock_checked_at | TBD ISO8601 | TBD | 采购 | 核完且渠道落实后才可改 PASS |

**禁止：** 在渠道未落实时把 FET status 改回 PASS；把本快照当唯一发板依据（尤其 FET）。

---

## 4. 下一步

1. **FET：** 确认客供 `SQJQ980EL-T1_GE3` 或向 Digi-Key/Mouser/Vishay 询交期；勿依赖 LCSC 13 pcs。  
2. TVS：可按 §2 价梯备 ≥20 pcs（建议含余量）；采购回填 lock。  
3. 归档两份手册 PDF；PAD 核对后勾 pre-schematic §1。  
4. 脉冲判据见 [`f24-uis-pulse-plan-2026-10-23.md`](f24-uis-pulse-plan-2026-10-23.md)；通过前入口铜 NO-GO。

---

## 5. 供应冻结（2026-10-23）

Fei：**器件供应按已定供应商或足量确认；后续不再评估/确认供应。**

- 已锁：`TVS1800DRVR` + `SQJQ980EL-T1_GE3` + `SMAJ24CA` KEEP + `TVS2200DRVR` VIN KEEP。  
- LCSC C#（C2649846 / C3279487 等）已记；目录 ID 或历史库存数字**不是**门禁。  
- **跳过：** 再刷库存、改 lock→PASS、客供渠道催办、向 Fei 问货。  
- **仍 OPEN（非供应）：** PAD 几何、UIS/脉冲、入口铜 NO-GO、datasheet PDF 归档（工程卫生）。

