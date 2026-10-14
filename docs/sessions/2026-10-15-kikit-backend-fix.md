# 2026-10-15 — KiKit 后端修复

**目标：** 消除 KiCad 打开工程时的 “KiKit installation not found / No KiKit backend found” 报错。

## 决策与约束

- 根因不是缺 PCM 插件（`Documents\KiCad\10.0\3rdparty\plugins\com_github_yaqwsx_kikit` 已在），而是 KiCad 自带 Python 的 `pip` 损坏：`site-packages` 里 `pip` 被重命名为 `~ip`（常见于 Windows 上升级 pip 中断）。
- 用 KiCad Command Prompt（`kicad-cmd.bat`）环境安装后端，不改仓库工程文件。
- **不要**再对 KiCad 内置 pip 执行 `pip install --upgrade pip`，以免再次触发 `~ip` 损坏。

## 已做操作

1. 将 `D:\Program Files\KiCad\10.0\bin\Lib\site-packages\~ip` 与 `~ip-23.2.1.dist-info` 恢复为 `pip` / `pip-23.2.1.dist-info`。
2. 在 KiCad Command Prompt 中执行：`python -m pip install kikit` → 安装 **kikit 1.8.1** 及依赖。
3. 验证：`kikit --help` 正常；`import pcbnew; import kikit` 成功。

## 文件变更

- 无仓库源码变更；仅本机 KiCad 10.0 Python 环境。
- 本会话记录：`docs/sessions/2026-10-15-kikit-backend-fix.md`

## 后续

- 完全退出并重新打开 KiCad 后再开工程，确认弹窗消失。
- 若仍提示，确认是用 `D:\Program Files\KiCad\10.0` 启动，而不是另一套 KiCad 安装。
