# F14 丝印 / 手册文案（LABEL，受控 stub）

> **契约：** `F14=LABEL` 已签（2026-10-24）。  
> **原理图警示（已落地，须与丝印一致）：** `p05.py` / `05_mpsoc_power_cfg`：  
> `F14=LABEL: Pascal DEBUG / NOT std Cortex / pin9=UART0.RX`  
> **本文：** 布局可直接抄的 **PCB 丝印字符串** + 手册禁止项；**不**改网络；SPLIT 不排。  
> 关联：[f13-f15-interface-contracts-2026-10-23.md](f13-f15-interface-contracts-2026-10-23.md)；F12 I2；Fei 确认包 §1.16。

---

## 1. PCB 丝印 — 强制字符串（布局照抄）

**锚点：** `J0501`（TC2050 风格 10-pin）旁，**F.SilkS**（若顶面无空则 **B.SilkS** 镜像可读），在 courtyard **外** ≥0.5 mm，字高建议 **1.0–1.2 mm**，线宽约 0.15 mm。

### 1.1 主文案（三行，与原理图警示对齐）

```
Pascal DEBUG
NOT std Cortex
pin9=UART0.RX
```

| 行 | 精确字符串（ASCII） | 含义 |
|---|---|---|
| 1 | `Pascal DEBUG` | 本口为 Pascal 专用调试定义 |
| 2 | `NOT std Cortex` | **不是**标准 Cortex 10-pin 探针口 |
| 3 | `pin9=UART0.RX` | pin9 = UART0.RX（非 GNDDetect） |

### 1.2 空间不够时的单行备用（仍须含 pin9）

```
PASCAL DBG pin9=UART_RX
```

### 1.3 可选第四行（有空再加）

```
NO std 10pin probe
```

### 1.4 布局检查单（进 Gerber 前）

- [ ] 字符串与上表 **逐字**一致（含大小写 / `pin9`）  
- [ ] 不压过焊盘、过孔、J0501 courtyard  
- [ ] 1 脚标记仍在；丝印不暗示「标准 ARM 口」  
- [ ] 与原理图 `F14=LABEL: … pin9=UART0.RX` 同义（允许换行，禁止改 pin 含义）

---

## 2. 装配 / 手册禁止项（必写进受控手册）

1. **禁止**使用标准 Cortex 10-pin 探针（把 pin9 当 GNDDetect）直接扣上 J0501。  
2. **禁止**标准探针与外部 UART TX **同时**接到本口。  
3. 仅使用 **Pascal 专用转接**（针定义与本板一致；pin9 = `UART0.RX`）。  
4. 烧录/串口线序以本板网表为准，不以 ARM 标准 10-pin 图替代。

手册建议标题：`§ DEBUG 口（J0501）— 非标准 Cortex`。

---

## 3. 跟踪勾选

- [x] 原理图警示文案（`p05.py`，2026-10-25）  
- [x] **PCB 丝印精确字符串已定稿**（本文 §1，2026-10-26）  
- [ ] 丝印字符串进入 PCB 文字层（布局时照抄 §1.1）  
- [ ] 装配说明 / bring-up 手册收入 §2  
- [ ] F12 契约「接口丝印/说明书 I2」勾选

---

## 4. 修订

| 日期 | 内容 |
|---|---|
| 2026-10-24 | LABEL 落地 stub |
| 2026-10-25 | 原理图加 F14 警示文案（不改网络） |
| 2026-10-26 | 定稿布局用精确丝印三行 + 检查单；与 sch 警示对齐 |
