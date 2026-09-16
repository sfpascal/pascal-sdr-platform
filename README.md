# Pascal SDR Platform

基于 **Zynq UltraScale+ XA MPSoC（xazu2eg / xazu3eg）+ ADRV9009** 的 SDR 硬件、固件、结构件与工业产品全栈仓库。

## 目录

```
pascal-sdr-platform/
├── firmware/        # 固件与嵌入式源码 (Zynq PS/PL)
├── hardware/        # 原理图、PCB（本仓库以 KiCad 10 为准）
├── enclosure/       # 外壳工业设计、3D 模型 (SolidWorks / STEP / STL)
├── docs/            # 设计文档、手册、规格书、会话存档
└── sdk/             # 提供给上层开发的 SDK（可选）
```

EDA 以本机 **KiCad 10.0** 为准。若后续导入 Altium / Allegro 资料，放到 `hardware/imports/` 并在对应 README 中说明来源。

## 本机工具（已核对，2026-09-16）

| 领域 | 软件 | 状态 |
|------|------|------|
| FPGA / 嵌入式 | Vivado 2025.2、Vitis 2025.2 | 已安装，含 xazu2eg / xazu3eg |
| 结构件 | SolidWorks 2019 SP04 | 已安装，MCP 可连接 |
| 电路 | KiCad 10.0.0 | 已安装 |
| 版本管理 | Git 2.52 + Git LFS 3.7.1 | 已安装 |

完整环境审计与缺口清单见 [docs/environment/host-audit-2026-09-16.md](docs/environment/host-audit-2026-09-16.md)。

## 会话回溯

每次 Cursor 会话结束时，应在 `docs/sessions/` 留下 Markdown 记录。规则见 `.cursor/rules/session-archive.mdc`。

## 许可

仓库根目录 `LICENSE` 当前为 CC0 1.0。产品规格、第三方 IP（AMD、ADI）与客户文档的授权以各自条款为准，不要把许可证文件提交进 git。
