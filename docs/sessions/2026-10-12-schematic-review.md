# 2026-10-12 原理图全量复审

## 目标

结合现行 SDR 设计规格、器件 datasheet 与应用手册完成全量审计，并修复所有可由原理图、PCB、固件契约、锁料和文档直接关闭的问题。

## 决策与约束

- 原理图只修改生成器/库源后重生成，不手改生成的 `.kicad_sch`。
- 当前 PCB 为精排但 0 走线；同步时保持所有既有器件坐标不动，只删除撤销件、加入新件并更新网络。
- 浪涌、环路、热、频段匹配和高速 SI 必须在最终 PCB/成板条件下验证，不能用文档伪造关闭。
- 结果由 `BLOCKED` 改为 `CONDITIONAL PASS`：已知原理图连接缺陷为 0，物理验证项保留为门禁。

## 主要结论

- 修正 T1001–T1006：pin2 直连 GND，pin1/6 NC；TX 加 C1150/C1151 10 µF；ORX 加 C1152–C1155 串联预留，与 0 Ω直通位按匹配/SI 二选一。
- AD9545 10 MHz 改单端 AC REFA，REFAA NC，固件同步；3 dB π 的 `RB_PI` 节点由 R0465 49.9 Ω实装终端，固定工作范围限定为 0～+8 dBm；T0401/差分负腿仅保留 DNP 历史占位并在锁料中设为 0 装配、`USER_REVIEW`；PPS 分压改 1.00 kΩ/1.21 kΩ。
- AD9545/AD9528 新增逐脚/逐组 100 nF 去耦 C4901–C4934。
- RV-3028 后备链新增 330 Ω 与三处 100 nF；LM74700 ANODE 新增 22 nF。
- USB3320 ID 接 VDD33；ULPI DATA/STP 增加 30 Ω源端串阻；SD R0720–R0725 保持 0 Ω调试位，结合 NXS0506GU 内置约 22.5/15 Ω串阻，避免首装 30 Ω过阻尼。
- J1202 锁完整料号 `50207-00471-001`；入库 ZED-F9P-15B 数据表与集成手册。
- D9WRW EOL、SGM3833B NRND 行从 PASS 改为 USER_REVIEW。
- PS_REF_CLK 边沿、显示/JESD 电平极限、风扇 0%停转、浪涌、环路/热和高速 SI 继续作为首板或 PCB 冻结门禁。

完整分级记录写入 `.pcba-workflow/circuit-review.md`。逐类细项和结论见 `docs/specs/schematic-audit-2026-10-12.md`。

## 验证结果

- KiCad 10 ERC：除历史 `pin_not_connected` 自检噪声外，仅 4 条既有 `pin_to_pin` warning。
- `selftest.py`：25 sheets，242/242 层次网通过。
- `conncheck.py`：4125 个 intent pins，0 missing、0 conflict、0 short、0 open。
- 复核 TPD4E02B04 官方符号：pin 3 与隐藏 pin 8 同坐标并同接 GND，排除悬空误报。
- 电源树已核查，LM74700 与 RTC 内容已同步，本轮 10 MHz/SD 回改不影响电源树；时钟树已同步 10 MHz 单端 REFA、49.9 Ω终端、0～+8 dBm 范围和 PPS 分压；相关 RF、USB、连接器、被动件 spec 已同步。
- PCB 已同步新增 46 件、删除 16 件并刷新网络/铺铜；DRC 结果记录在本会话最终验证中。
- 修复精排板由复制封装遗留的 UUID 重复：6305 个封装/焊盘对象重复数由 3519 降为 0，避免 DRC 把相距很远的对象误判为同一项。
- PCB DRC：除未布线造成的 499 个 `unconnected_items` 外，0 error；78 条 warning 为既有半孔/丝印/库差异及铺铜孤岛提示。
- 正反面位号对照图已重出并目检；风扇进/出风箭头、J1202/铝槽框和八个射频口标注保留。

## 文件创建或修改

- 修改 `p01b.py`、`p04.py`、`p06.py`、`p10.py`、`p12.py`、TCM1-83X 引脚源、`frame_data.py` 与生成原理图。
- 修改 `pascal_ad9545.c`；新增 `sync_pcb_from_schematic.py` 并同步 PCB。
- 修改 `.pcba-workflow/sourcing-lock.csv`、`sourcing_lock.py` 与 `.pcba-workflow/circuit-review.md`。
- 更新电源树、时钟树、RF/USB/连接器/被动件规格、审计表、目录与本会话记录。
- 新增 ZED-F9P-15B 原厂 PDF 两份。
- 重出 `hardware/kicad/pascal-sdr-min/assembly/refdes-top.pdf` 与 `refdes-bottom.pdf`。

## 开放问题 / 下一步

1. PCB 冻结前完成 PDN/环路、热、浪涌及 LPDDR4/JESD/PCIe/USB SI。
2. 首板测 PS_REF_CLK 边沿、显示/JESD 电平、风扇 0%停转和 AD9545 10 MHz 输入范围。
3. 固件 bring-up 前落实 RV-3028、SGM3833、M.2 与 AD9528/ADRV9009 的寄存器/时序契约。
4. 量产前归档 J1201/J1202 官方客户图并做首件插合核验。
