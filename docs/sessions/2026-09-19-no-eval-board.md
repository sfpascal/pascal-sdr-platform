# 2026-09-19 无评估板时的验证边界

- 日期：2026-09-19
- 目标：确认手头只有二手散件、无完整开发板时，建链验证怎么走。

## 决策

物理 JESD 建链推迟到自研最小系统贴片之后。TES 仅离线学习；Wizard 可先导出 4-lane profile。不尝试飞线裸片或把残板当 TES 套件。

## 改动文件

- 重写 `docs/environment/tes-4lane-link-bringup.md`
- 本会话存档

## 下一步

Wizard 导出 2TX+2RX profile；开 KiCad；下单外购缺口料。
