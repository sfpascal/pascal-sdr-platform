# 2026-09-21 — GitHub/Gitee 补搜 RF-SOM Gerber

**目标：** 官网无 SOM Gerber 时，改查 GitHub、Gitee（及 GitCode/GitLab）是否有镜像可拉。

## 决策与约束

- **GitHub：** 仓库检索无 `*gerber* / *allegro* / *pcb*` 与 ADRV9009-ZU11EG/048949/ADRV2CRR 的命中；`org:analogdevicesinc adrv9009` 仅风扇守护进程。`hdl/projects/adrv9009zu11eg` 仍只有 HDL。Code Search / 网页搜索遇 API rate limit，但仓库级检索已覆盖制造包关键词。
- **Gitee：** 网页检索触发安全验证；公开搜索引擎结果无 ZU11EG Gerber/Allegro 镜像（仅 AD936x 开源板、通用 Cadence 库等无关项）。
- **AtomGit/GitCode：** `ADRV9009-ZU11EG` 仓库结果 **0**。
- **结论不变：** RF-SOM Gerber 无公开镜像可拉；本仓继续只用已有 Wiki PDF/机械 + 载板 `carrier/pcb/fab/`（非 SOM）。

## 变更文件

- 更新：`hardware/imports/adrv9009-zu11eg/README.md`（补充第三方托管检索结论）
- 本归档：`docs/sessions/2026-09-21-11-github-gitee-som-gerber.md`

## 开放问题 / 下一步

1. 需要 SOM fab 时走 ADI FAE；勿依赖社区镜像。
2. 产品板 Gerber 以本仓 KiCad 释放为准。
