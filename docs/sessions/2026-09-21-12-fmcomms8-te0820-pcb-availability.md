# 2026-09-21 — FMCOMMS8 / TE0820 PCB 与光绘可得性

**目标：** 确认能否下载 ADRV9009 FMC 子卡与 Trenz TE0820-05 的 PCB 原始文件或光绘 PDF。

## 决策与约束

### AD-FMCOMMS8-EBZ（双 9009 FMC）

- Wiki **匿名**仅有原理图 PDF + STP（已在 `hardware/imports/ad-fmcomms8-ebz/`）。
- 完整 **Allegro / PCB Layout / BOM** 在 `ad-fmcomms8-ebz-designsupport.zip`：analog.com 将其重定向到 **安全下载表单**（需姓名/邮箱/公司等），故自动化匿名拉取失败。
- Wiki 无独立 Gerber/`09_*`；GitHub 无完整镜像。

### Trenz TE0820-05-4DI81MA

- **公开可下且本仓已齐**：原理图 `SCH-…PDF`、装配图 `AD-…PDF`（顶/底贴装，公开侧最接近“布置/光绘查阅”的 PDF）、尺寸 `DIM-…PDF`、TRM、STEP、PCN。
- Trenz **不发布** Altium / Gerber / 叠层源文件（`HW_Design` 公开目录仅 STEP）。无“光绘 Gerber PDF/ZIP”可匿名拉。

## 变更文件

- 更新：`hardware/imports/ad-fmcomms8-ebz/README.md`（写明门禁与操作建议）
- 本归档：`docs/sessions/2026-09-21-12-fmcomms8-te0820-pcb-availability.md`

## 开放问题 / 下一步

1. 用户本机填 ADI Downloads Form 下 FMCOMMS8 `designsupport.zip` 放入 imports。
2. TE0820 继续以 SCH + AD 装配图做数字岛对照；勿期望官方 Gerber。
