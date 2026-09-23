# 2026-09-21 — 本机 KiCad Allegro 导入能力核查

**目标：** 检查本机 KiCad 是否支持 Allegro PCB/原理图转成本地格式。

## 决策与约束

- 本机已装 **KiCad 10.0.0-1**（`D:\Program Files\KiCad\10.0`，注册表 `DisplayVersion=10.0.0-1`）。
- **PCB：支持** — `_pcbnew.dll` 内含 `PCB_IO_ALLEGRO::LoadBoard`，可导入 Cadence Allegro `.brd`（官方称约 16–23；&lt;16.0 需先在 Allegro 重存）。
- **原理图：不支持导入** — `_eeschema.dll` 仅有 “Export netlist in Allegro format”（KiCad→Allegro 网表导出），无 Allegro/Cadence 原理图（`.csa` 等）导入器。
- 无独立 Allegro 库导入；与 [KiCad Import Formats](https://dev-docs.kicad.org/en/import-formats/) 表一致：Allegro = Schematic No / PCB Yes / Library No。

## 变更文件

- 本会话仅环境核查；无工程文件修改。
- 归档：`docs/sessions/2026-09-21-9-kicad-allegro-import.md`

## 开放问题 / 下一步

1. 可用 UI：`Pcbnew → File → Import → Non-KiCad Board File…` 指向 `hardware/imports/adrv9009-zu11eg/carrier/pcb/` 解压出的 `08_048950c.brd` 做试导入（大板，仅作对照，非产品板）。
2. 载板 `20_048950c_archive` 里的 `.csa` 原理图页无法直接进 KiCad；对照继续用 PDF。
