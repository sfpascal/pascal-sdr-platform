# 2026-09-16 仓库引导与本机环境审计

- 日期：2026-09-16
- 会话：Zynq and ADRV9009 SDR design
- 目标：确认全栈目录、检查本机预装工具是否覆盖 xazu2/3eg + ADRV9009 开发，并把会话纳入仓库回溯。

## 结论

1. 按约定建立 `firmware/`、`hardware/`、`enclosure/`、`docs/`、`sdk/`。电路以 **KiCad 10** 为准（用户目录注释中的 Altium/Allegro 仅作外来导入）。
2. **Vivado 2025.2 / Vitis 2025.2 / SolidWorks 2019 SP04 / KiCad 10.0 均已安装且版本匹配。** Vivado 器件表含 `xazu2eg`、`xazu3eg`。SolidWorks 经 MCP 连接为 27.4.0。
3. 全栈仍缺：**Linux 构建主机（WSL 无发行版）**、**PetaLinux**、**ADI TES / libiio / HDL 参考**，以及 **磁盘空闲不足**。详见 `docs/environment/host-audit-2026-09-16.md`。
4. 后续会话由 `.cursor/rules/session-archive.mdc` 约束，结束时写入 `docs/sessions/`。

## 改动文件

- 顶层 `README.md`、`.gitignore`、`.gitattributes`（Git LFS 模式）
- `.cursor/rules/session-archive.mdc`、`repo-layout.mdc`
- `firmware/` `hardware/` `enclosure/` `sdk/` `docs/` 说明
- 本文件与环境审计

## 下一步

- 用户确认后提交 git（本次未提交、未推送）
- 安装 WSL Ubuntu + PetaLinux 2025.2，并核对 ADI HDL 与 2025.2 的兼容分支
- 工程目录与临时目录迁到 D:，清理磁盘
- 选定 xazu2 vs xazu3 封装与 ADRV9009 时钟/JESD 方案后写入 `docs/specs/`
