# 2026-09-19 TES 建链验证启动

- 日期：2026-09-19
- 目标：本机已装 Talise/TES，启动 4-lane 建链验证路径。

## 决策与现状

- TES 与 Configuration Wizard 均可启动；MCR 9.7 已装在 D:。
- PnP **无**评估板 USB/JTAG/COM → 物理 JESD 建链尚不可做。
- 可先做：Wizard 导出 2TX+2RX profile；有板后按 TES 流程验证 TX L=2 重打包。

## 改动文件

- `docs/environment/tes-4lane-link-bringup.md`
- 本会话存档

## 下一步

用户接入 ADRV9009 评估套件后，用 TES 改 lane 并导出 profile；需要时在 no-OS 新建 `…_2tx2rx` profile 目录。
