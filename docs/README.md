# docs

设计文档、用户手册、规格书，以及开发过程存档。

**完整目录（按主题 + 权威顺序）：** [CATALOG.md](CATALOG.md)

| 路径 | 用途 |
|------|------|
| [CATALOG.md](CATALOG.md) | 产品设计沉淀总目录 |
| `environment/` | 本机工具链审计 |
| `datasheet/` | 原厂手册，一律按器件型号分目录（如 `datasheet/ADRV9009/`），根目录不放 PDF；不属单一器件的 ADI 技术文章放 `datasheet/ADI-articles/` |
| `sessions/` | Cursor 会话回溯（每次会话结束写入） |
| `specs/` | 产品与接口规格 |
| `manuals/` | 用户 / 生产手册 |

会话写入约定见 [sessions/README.md](sessions/README.md) 与仓库规则 `.cursor/rules/session-archive.mdc`。
