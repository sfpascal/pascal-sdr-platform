# 2026-09-24 — 免费 SI 软件能否用于本板

**目标：** 评估 PyBERT、QucsStudio/Qucs-S、FEMM、Saturn、Sonnet Lite 对本板 SI 的可用性。

## 结论

都能用一部分，都不能签核。PyBERT（PipBERT）已在 `D:\sim`；射频匹配优先 QucsStudio；FEMM 仅单层直流压降；Saturn 手算；Sonnet Lite 仅小块平面（6 口 / 2 信号层）。

## 文件

- 新增 `docs/specs/si-free-tools-2026-09-24.md`
- `docs/specs/README.md`、`docs/CATALOG.md` 索引

## 下一步

不强制安装；若做 9009 匹配再装 QucsStudio + Sonnet Lite。JESD 全 AMI 仍待商业求解器或 GTH AMI。
