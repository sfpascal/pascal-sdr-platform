# hardware

原理图与 PCB。本仓库电路设计工具为 **KiCad 10.0**（`D:\Program Files\KiCad\10.0`）。

```
hardware/
├── kicad/        # 原理图、PCB、封装、工程库
├── fabrication/  # Gerber、钻孔、贴装坐标、叠层（发布时归档）
└── imports/      # 若有 Altium / Allegro 外来资料，仅作导入源
```

不要把 `*-backups/`、`fp-info-cache`、自动保存文件提交进 git。3D 外壳配合见 `enclosure/`。
