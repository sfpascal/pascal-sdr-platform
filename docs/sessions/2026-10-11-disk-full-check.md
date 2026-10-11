# 2026-10-11 磁盘写满后的文件核对

核对磁盘写满时有没有把原有文件删掉或写坏。

## 结论

这次写满时主动删过、后来已经补回的是三份：风扇承认书 `docs/datasheet/KDB0305HA3/KDB0305HA3-00.pdf`（重新下载，979950 字节），以及两张位号图。`amoled_overlay.py` 当时被写空，现已按风扇框重写，不是空文件。

工作区里另外三份手册不在磁盘上，但这次写满之前的状态里就已经是删除：

- `hardware/imports/amd-docs/ug1182-zcu102-eval-bd.pdf`（5.2 MB）
- `hardware/imports/amd-docs/ug1267-zcu104-eval-bd.pdf`（4.5 MB）
- `hardware/imports/mpsoc-open-hardware/.../APOLLO_MECH Model (1).pdf`（58 KB）

三份都是 Git LFS 指针。对象还在 `.git/lfs/objects` 里。提交前已从 HEAD 检回，不把这次删除写进仓库。

没有发现被截成空文件的已跟踪文件。PCB 相对 HEAD 仍是 1123 个封装，只改了 `J1201`（立式屏座）和 `J1202`（立式风扇座）的封装、位置和脚网。`.kicad_pro` 比屏座更换前的副本多了 KiCad 写入的 ERC / 原理图默认段，九个网络类的内容没有变。

## 还没做

没有。三份手册已经检回。
