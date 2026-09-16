# 2026-09-17 引入 ADI no-OS 子模块

- 日期：2026-09-17
- 目标：将 https://github.com/analogdevicesinc/no-OS 下载到本仓库固件目录并说明用法。

## 决策

以 **git submodule**（浅克隆 `main`）放在 `firmware/no-OS/`，避免把 5951 个上游文件直接摊进本仓历史。说明写在 `firmware/NO-OS.md`。当前提交 `ec359044`。

## 改动文件

- `.gitmodules`、`firmware/no-OS`（子模块）
- `firmware/NO-OS.md`、`firmware/README.md`
- `docs/datasheet/adrv9009-register-and-debug.md`
- `.cursor/rules/repo-layout.mdc`

未执行 commit（`git submodule add` 已暂存 `.gitmodules` 与 gitlink）。
