# F06 探点检查表 vs 原理图（2026-10-24）

> **路径：** 已定 `F06=PROBE`（[f06-close-path-2026-10-23.md](f06-close-path-2026-10-23.md)）。  
> **本文：** 纸面核对网名/页次/探点缺口；**不**关闭 F06；**不**冻 SYNCIN 铜。  
> **依据：** `09_adrv9009_digital.kicad_sch` / `05b_mpsoc_pl_io.kicad_sch`；`p09.py` / `p05b.py`。

---

## 1. 网名对齐（close-path → 原理图）

| close-path 旧称 | 原理图 / 层次标签（现行） | 9009 脚 | 方向 |
|---|---|---|---|
| `rx_sync_p` / `rx_sync_n` | **`JSYNC.RX_SYNC_P` / `JSYNC.RX_SYNC_N`**（= SYNCIN0±） | SYNCIN0 | FPGA→9009 |
| `rx_os_sync_p` / `rx_os_sync_n` | **`JSYNC.ORX_SYNC_P` / `JSYNC.ORX_SYNC_N`**（= SYNCIN1±） | SYNCIN1 | FPGA→9009 |

PL 端口生成器仍用 `rx_sync_*` / `rx_os_sync_*` 名，经 `p05b` 映射到 `JSYNC.*`。**量测与丝印探点一律用 `JSYNC.*`。**

非 F06 对象（勿混）：`JSYNC.TX_SYNC_*` / `TX_SYNC1_*`（9009→FPGA SYNCOUT）。

---

## 2. 原理图页次

| 网 | 出现页 | 探点现状（纸面） |
|---|---|---|
| `JSYNC.RX_SYNC_P/N` | `05b` + **`09_adrv9009_digital`** | **原理图已加** `TP0962`/`TP0963`（2026-10-24）；**PCB 布局靠近 SYNCIN 球仍 OPEN** |
| `JSYNC.ORX_SYNC_P/N` | 同上 | **原理图已加** `TP0964`/`TP0965`；布局仍 OPEN |

**原理图：** 已落地（`p09.py` → 09 页）。**布局：** 须把四焊盘放到 U0901 SYNCIN 近端；关闭 F06 仍要首板示波。未改端接、未加 AC 耦、未冻 SYNCIN 铜。

---

## 3. 首板量测勾选（台架；现全空）

| ID | 项 | 页/网 | 纸面 | 台架 |
|---|---|---|---|---|
| P0 | 探点已进原理图 | JSYNC.RX/ORX ×4 → TP0962–65 | ☑ 原理图 | — |
| P0b | PCB 布局靠 SYNCIN 球 | 同上 | ☐ 布局 OPEN | — |
| P1 | VCCO_HP / 9009 轨在规范；`LVDS_PRE_EMPHASIS=FALSE` | XDC | ☑ 文档有 | ☐ |
| P2 | 内部 100 Ω；无外部并联 100 Ω | F30/契约 | ☑ | ☐ |
| P3 | RX：单端 min/max、共模、差分、脉宽 | `JSYNC.RX_SYNC_*` | — | ☐ |
| P4 | ORX：同上 | `JSYNC.ORX_SYNC_*` | — | ☐ |
| P5 | 单脚落在 0.825–1.675 V；差分 ≥±100 mV | 判据 close-path §2.3 | — | ☐ |

全部 P3–P5 PASS → 可关 F06；此前 **SYNCIN 最终铜 NO-GO**。

---

## 4. 纸面 / 原理图动作

1. [x] 网名与页次核对。  
2. [x] 原理图增量：`TP0962–65` 挂 `JSYNC.RX/ORX_SYNC_*`（`p09.py` / `09_adrv9009_digital.kicad_sch`）。  
3. [ ] **PCB 布局**：四 TP 靠近 U0901 SYNCIN 球（仍 OPEN）。  
4. [ ] 挂 F12 bring-up 示波条（close-path §2.4）。  
5. [ ] 首板 P3–P5 示波 → 才可关 F06。

### 4.1 位号对照

| Ref | Net | 页 |
|---|---|---|
| TP0962 | `JSYNC.RX_SYNC_P` | 09 ADRV9009 digital |
| TP0963 | `JSYNC.RX_SYNC_N` | 09 |
| TP0964 | `JSYNC.ORX_SYNC_P` | 09 |
| TP0965 | `JSYNC.ORX_SYNC_N` | 09 |

封装：`pascal:TestPoint_Pad_D0.5mm`（与 TP0961 同）。

---

## 5. 修订

| 日期 | 内容 |
|---|---|
| 2026-10-24 | 初版：对齐 `JSYNC.*`；确认无 SYNC 专用 TP |
| 2026-10-24 | **F06_ADD_4_PROBES**：原理图加 TP0962–65；布局仍 OPEN；未冻铜 |
