# 2026-10-07 全板未锁定项审计

目标：整体评估现有硬件设计还有哪些信息未锁定。

## 结论

- 主芯片、电源主链、时钟链、射频链、USB、启动、TF、按键、Type-C 座、射频座已锁。
- 最大缺口是**设计输入**：Vivado 逐脚 / bank 规划、整板上电时序 + `PS_POR_B` 监控器、XPE 复核——三者都还没做；原理图 15 页仍为空页，`sourcing-lock.csv` 不存在。
- 约 20 项小器件无料号（LDO、电平转换、比较器、分流放大器、晶体、MOSFET、9009 磁珠、新电源链电感等）。
- 连接器：M.2 2230 座、33P FPC 座、DF40、风扇座未锁；DF40 因网口 G2 **必须保留**。
- 需用户拍板 8 项，首要是壳体射频口坐标（挡布局）和 HD bank 是否 3.3 V（挡引脚规划）。

## 顺带修正的文档漂移

- `boot-mode-bank503-2026-10-06.md`：SD 转换器“MPN 未选”改为已锁 `NXS0506GU`，Gate 改 PASS。
- `schematic-readiness-2026-10-01.md`：DF40“是否保留未定”改为必须保留；页首加指向新总表。
- `handheld-terminal-min-system.md` §11：#6 `SK6812` 改为已锁 `SK6805-1515`（1.8 → 5 V 转换必需）；#10 DF40 必须保留。

## 文件

- 新建 `docs/specs/unlocked-items-audit-2026-10-07.md`
- 修改上述三份文档；索引 `docs/specs/README.md`、`docs/CATALOG.md`

## 待办

- 用户定 HD bank 电压 → Vivado I/O 规划 → XPE → 上电时序文档。
- 小器件批量选型 + `sourcing-lock.csv`。
