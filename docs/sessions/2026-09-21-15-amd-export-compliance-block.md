# 2026-09-21 — AMD 板级资料受出口合规拦截与替代方案

**目标：** 用 AMD 账号下载 ZCU104 Allegro+Gerber、ZCU102/ZCU106 原理图源、Kria 载板 layout。

## 结果与决策

- 用户在 Cursor 浏览器完成 AMD 登录，下载被拒：**“your account has failed export compliance verification”**。该拦截作用于账号，对所有 `design-license` 文件生效，故 ZCU104/ZCU102/ZCU106/Kria 全部拿不到。申诉入口：`account.amd.com/en/forms/export-compliance-review.html`（结果与时限不可控，不作为路径依赖）。
- 公开镜像检索：ZCU10x 的 Allegro/Gerber **无可信公开镜像**（CSDN/第三方压缩包不采信）。
- 改取 **免登录**的等效资料并落地 `hardware/imports/amd-docs/`：`ug1267-zcu104-eval-bd.pdf`、`ug1182-zcu102-eval-bd.pdf`（板级手册镜像）。
- **UG583 由用户自行下载到 `docs/datasheet/MPSOC/ug583-ultrascale-pcb-design.pdf`，实为 v1.29（2025-12-23，381 页）**，含 LPDDR4(PS) p69 / LPDDR4 ECC p78 / **LPDDR4 HDI p92** / 参考叠层 p23 / GTH 走线 p11；本会话临时抓的 v1.13 镜像已删除，避免版本混淆。
- 量化对照改走已在本地的三套：DI/OT SB-ZU（ZU+ 双 DDR4，Altium）、Apollo SM（KiCad + 61 张 Gerber）、ADI ADRV2CRR-FMC（Allegro `.brd` + 14 层光绘，KiCad 10 可导入）。

## 文件创建 / 变更

- 新增：`hardware/imports/amd-docs/README.md`、`.gitignore`
- 新增（不入库）：上述 3 份 PDF（约 26 MB）
- 更新：`docs/specs/mpsoc-open-hardware-references.md`（B 类表格标注出口合规拒绝；用法建议改为替代三路）
- 本归档：`docs/sessions/2026-09-21-15-amd-export-compliance-block.md`

## 开放问题 / 下一步

1. 若确需 ZCU104 原始板图：提交出口合规复核，或由境外合规主体账号获取。
2. LPDDR4 走线规则以 docs.amd.com 在线 UG583 最新版为准，必要时把关键表格摘录进 `docs/specs/`（注明出处，不整册转存）。
3. 下一步可用 KiCad 10 导入 ADI 载板 `.brd`，配合 DI/OT 的 DDR4 页做本板数字岛叠层与长度匹配草案。
