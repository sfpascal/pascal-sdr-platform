# 2026-09-21 — 拉取 MPSoC 开源硬件到本地

**目标：** 把上一轮检索到的 ZU+ MPSoC 开源板级设计全部下载到本地。

## 决策与约束

- 落地目录 `hardware/imports/mpsoc-open-hardware/`，以 **归档（zip）下载 + 就地解压** 方式保存，不做 git submodule/clone，避免嵌套仓库。
- 合计约 **0.9 GB**；`.gitattributes` 会把 `*.zip`/`*.pdf` 塞进 LFS，因此在该目录加 `.gitignore`（只保留 `README.md`），**内容不入库**，需要时按 README 的命令重拉。C: 剩余 44.7 GB，容量安全。
- 成功 5 项：Apollo SM（KiCad + 61 张 `.gbr` 光绘）、Antmicro Kria K26 Devboard（KiCad 7）、Antmicro UltraScale+ Processing Module（Altium）、CERN DI/OT SB-ZU v2.0（Altium + manufacturing + SIM）、CircuitValley Ultrabase（Altium + Gerber zip）。
- 空项 1：`remidebord/ultra96v2-design` 实际只有 `.xsa` 与图片，无 PCB。
- 失败 2：OpenAVSwitch 上游 **404**（已删/转私有）；OHWR ZU-SoM 仓内只有 README（商用模块）。
- AMD ZCU10x / Kria 载板源文件直链 **301 → account.amd.com 登录 + design-license 表单**，无法自动化；ADI FMCOMMS8 同样是表单件。

## 文件创建 / 变更

- 新增：`hardware/imports/mpsoc-open-hardware/README.md`、`.gitignore`
- 新增（不入库）：上述 5 个工程的 zip 与解压目录
- 更新：`docs/specs/mpsoc-open-hardware-references.md`（标注本地路径与下载状态）
- 本归档：`docs/sessions/2026-09-21-14-mpsoc-open-hardware-download.md`

## 开放问题 / 下一步

1. Apollo SM 无 LICENSE 文件，借鉴具体布局前需向 BU EDF 确认许可。
2. 需要 AMD ZCU104 Allegro + Gerber 时由用户登录 AMD 账号下载；本机 KiCad 10 可导入 `.brd`。
3. 可先用 KiCad 10 打开 Apollo SM 与 Kria devboard，量 ZU+ 电源树/SoM 扇出与层栈设置。
