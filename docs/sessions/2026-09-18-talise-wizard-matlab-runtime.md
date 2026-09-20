# 2026-09-18 Talise Configuration Wizard 缺 MCR

- 日期：2026-09-18
- 标题：Talise_Configuration_wizard 启动报错
- 目标：根据截图定位原因并给出可执行修复。

## 决策与约束

- 根因：exe 要 **MATLAB Runtime 9.7（R2019b）** 的 `mclmcrrt9_7.dll`；本机未装 MATLAB/MCR。用户用的是 2.5 **ExeOnly** 包，不含安装器。
- 修复：只装 R2019b Win64 Runtime，路径放到 D:，重启后再开向导。不能用更新大版本 Runtime 替代。
- TES 已装在 `D:\Program Files (x86)\Analog Devices\...`，与此无关。

## 改动文件

- `docs/environment/talise-config-wizard-mcr-2026-09-18.md`
- 本会话存档

## 未决 / 下一步

- 用户本机安装 MCR（需管理员、约 2 GB）
- 装好后出 8-lane 与 2+2 lane 的 ADRV9009 profile
