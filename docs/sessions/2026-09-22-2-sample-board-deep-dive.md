# 2026-09-22 — 样板深挖：Allegro 导入打通 + 阻抗/AMI/电源/朝向全项落地

**目标：** 把上一轮列的 6 项下一步全部做完。

## 1. KiCad Allegro 导入：从"失败"改判为**可用**

上一轮判定导入不可用是错的——问题只在 **wx 断言是模态弹窗**。正确姿势：

```python
import wx; wx.DisableAsserts(); app = wx.App(False)
import pcbnew
brd = pcbnew.LoadBoard(path, pcbnew.PCB_IO_MGR.ALLEGRO)
```

结果：ADRV9009-W Rev B **3.5 s** 解析完；ADRV2CRR-FMC 载板 `08_048950c.brd` **7.4 s** 解析完（266.75 × 139.74 mm / 14 层 / 1020 元件 / 27923 段 / 3514 过孔 / 1180 网络）。未知对象只是警告，解析器会跳过。

**KiCad 10 对 Allegro PCB 的导入能力在本机确认可用**，此前 `2026-09-21-9-kicad-allegro-import.md` 的结论（PCB 可导、原理图不可导）成立，且现在有了可脚本化的路径。

## 2. 布局实测（9009 样板）

- **板框 148.49 × 69.14 mm / 14 层 / 2.03 mm**，只放一片 9009 + AD9528 + 四路 buck。→ 我们手持板目标 140 × 68 mm 要在 10 层里再塞 MPSoC/LPDDR4/NVMe/GNSS/PD/屏，密度差距是量级性的。
- 高速走线集中在 **L5 / L7 / L8**（2.19 / 2.71 / 2.56 m，合计约占全板 65 %）；**6 个地层除 20 mil 板框线外零走线**，每层 1 个 zone 完整铺铜。
- RF 差分段：`RX*_BAL±` 在 **TOP**、`ORX*_BAL±` 在 **BOTTOM**，长度仅 **1.0–1.6 mm，8 mil 宽，不换层无过孔**；巴伦中心到 BGA 球 **RX/ORX 11.2–12.2 mm、TX 10.0 mm**。
- **9009 扇出密度**：包围盒 20.57 × 21.24 mm = 437 mm²，盒内 **303 个过孔**（6 mil ×175、10 mil ×106、8 mil ×22），**0.69 孔/mm²**。

## 3. 端口阻抗（s1p 实算）

差分串联等效、参考面在焊球：RX/ORX 在 500 MHz 约 110 Ω、1 GHz 约 97–100 Ω、3 GHz 约 53–55 Ω、5–6 GHz 降到 33–46 Ω；**TX 低得多**（1 GHz 48.6 Ω、2.375 GHz 26.6 Ω，3 GHz 以上转感性）。→ 1:1 巴伦在 1 GHz 附近接近天然匹配，2 GHz 以上必须补匹配；TX 需要阻抗变换（解释了样板 TX 支路的 43 nH + NP0 组合）。本项目频段未冻结，匹配值待定频后算。

## 4. IBIS-AMI 资产与关键参数

包内齐全（`.ibs` + `.ami` + 32/64 位 `.dll`/`.so` + 片上 `.s4p` + 封装 `.s16p` + 认证报告）。读出：`TX_Deemph` 0–7、`TX_Vswing` 0–7、`Tx_Dj/Rj/DCD/Sj` 4.05/0.40/0.24/8.39 ps、`Tr/Tf` 15 ps、`EQ_Config` 0–4、**`Coupling_Config` 默认 AC（收端片内可 AC 耦合）**、`Rx` 灵敏度 50 mV、CDR `Rj` 0.028 UI / `Mean` 0.039 UI、`Rx_Dj` 0.0625 UI。

**仿真本身必须外部工具**（ADS/SIPro、Sigrity、HyperLynx、SiSoft QCD），本机没有；资产已就位可直接接。注意：收端有片内 AC 耦合选项，但样板仍放外部 0.01 µF 并要求靠 FPGA 端——照做。

## 5. 电源树合并

`minimum-system-hardware-framework.md` 新增 **§7.1**：9009 的 **1.3 V 在球级切成 7 条轨**（`VDDA1P3_SER/DES`、`VDD1P3_DIG` 各 2 球，`_RX_TX/_RX_RF/_RF_LO/_BB` 各 1 球），因此原框图「MAX8902B：1.3 V 9009」单轨**不成立**，须按样板做法：一颗 buck 出 1.3 V 主轨再用铁氧体（120/470/30 Ω）分域，`VDD_INTERFACE` 留 LDO 后级位。

## 6. 9009 朝向建议

分析文档新增 **§13**：A 排（4 路接收输入）朝板边/射频座；`SYSREF_IN±`+`SYNCINB` 所在左侧朝 AD9528 与 MPSoC；因 `SYNCOUTB` 在右侧，**MPSoC 宜正对 9009 的一条长边**而非斜对角；AD9528 放 9009 左侧。状态 `[建议]`，待布局评审冻结。

## 7. 板厂提问清单

`jlcpcb-hdi-prototype-process.md` 新增 **§5.1**：拿样板实测值去问嘉立创（10 mil/20 mil 主通孔、8 mil 密区、**6 mil = 0.15 mm 扇出孔**、内层 3.6/4.5 mil 线宽、外层 15.5 mil、92 % 过孔是地、盲埋孔跨层能力）。**关键风险**：若激光孔只能 ≥0.2 mm 且只跨 L1–L2，0.8 mm BGA 的 escape 需重排，会反推叠层分配。

## 文件创建 / 变更

- 新增脚本：`hardware/scripts/adrv9009_port_impedance.py`、`allegro_import_test.py`、`adrv9009_layout_measure.py`
- 更新：`docs/specs/adrv9009-w-pcbz-sample-circuit-analysis.md`（§10 导入姿势改判、新增 §10.7 布局实测、§11 阻抗、§12 AMI、§13 朝向建议、§14 下一步）
- 更新：`docs/specs/minimum-system-hardware-framework.md`（新增 §7.1）
- 更新：`docs/specs/jlcpcb-hdi-prototype-process.md`（新增 §5.1）
- 工作产物（不入仓）：`D:\PascalSDR-work\allegro-import-test\*.kicad_pcb`
- 本归档：`docs/sessions/2026-09-22-2-sample-board-deep-dive.md`

## 下一步

1. 频段冻结后按 §11 阻抗表算 RX/TX 匹配值，填 0201 预留位。
2. 找一台带 IBIS-AMI 的仿真器跑 4 lane 9.83 Gb/s 通道。
3. 向嘉立创问 §5.1 清单，拿到激光孔径与介质表后：固化 LPDDR4 netclass、重算 9009/MPSoC 扇出。
4. 布局评审冻结 9009 朝向（§13）与 ORX 巴伦是否放底面。
