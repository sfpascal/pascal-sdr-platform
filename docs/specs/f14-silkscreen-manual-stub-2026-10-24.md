# F14 丝印 / 手册文案草稿（LABEL，2026-10-24）

> **契约：** `F14=LABEL` 已签（2026-10-24）。  
> **本文：** 落地文案 stub；**不**改原理图网络；SPLIT 不排。  
> 关联：[f13-f15-interface-contracts-2026-10-23.md](f13-f15-interface-contracts-2026-10-23.md)；F12 I2。

---

## 1. 丝印（建议，中英择一或双语短）

**位置：** `J0501`（TC2050 风格 10-pin）旁，courtyard 外可读。

```
Pascal DEBUG
NOT std Cortex
pin9=UART0.RX
```

备用更短：`PASCAL DBG / pin9=UART_RX`

## 2. 装配 / 手册禁止项（必写）

1. **禁止**使用标准 Cortex 10-pin 探针（把 pin9 当 GNDDetect）直接扣上 J0501。  
2. **禁止**标准探针与外部 UART TX **同时**接到本口。  
3. 仅使用 **Pascal 专用转接**（针定义与本板一致；pin9 = `UART0.RX`）。  
4. 烧录/串口线序以本板网表为准，不以 ARM 标准 10-pin 图替代。

## 3. 跟踪勾选

- [x] 原理图警示文案（`p05.py` / `05_mpsoc_power_cfg`：`F14=LABEL: Pascal DEBUG / NOT std Cortex / pin9=UART0.RX`，2026-10-25）
- [ ] 丝印字符串进入 PCB 文字层（布局时）  
- [ ] 装配说明 / bring-up 手册收入 §2  
- [ ] F12 契约「接口丝印/说明书 I2」勾选

## 4. 修订

| 日期 | 内容 |
|---|---|
| 2026-10-24 | LABEL 落地 stub |
| 2026-10-25 | 原理图加 F14 警示文案（不改网络） |
