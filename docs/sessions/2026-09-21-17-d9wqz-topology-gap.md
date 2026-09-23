# 2026-09-21 — D9WQZ 组织核实与双封装双 rank 拓扑缺口

**目标：** 接 UG583 规则页的待办，核清 D9WQZ 实际组织，判定 §6.3「双 rank T 型」该怎么写。

## 核实结果

- Micron 汽车级 LPDDR4/LPDDR4X 手册（`MT53E256M32D2DS` 系列）：`256M32` = 2 通道 × 16 I/O；`D2` = `256M16 × 2 die`；封装框图为 **Dual-Die, Dual-Channel, Single-Rank (x32)**；1 GB（8 Gb），-053 = 3733 Mb/s，200-ball WFBGA 10 × 14.5 × 0.8 mm。
- 即 **单颗 D9WQZ = x32 单 rank**，`D2` 是双 die 双通道、不是双 rank。因此原选型「2 × D9WQZ = ×32 双 rank 2 GB」**成立**，对应 UG1075 `32-bit 2Rank`。

## 新发现的问题

UG583 无 ECC 的两张连接/走线表都只假定**一颗 BGA 负载**：Table 45（SDP）单封装单 rank；Table 46（DDP）**单封装内双 die 双 rank**，走线仍是点对点。本板是**两颗物理封装**共享 CA/CK/CS/CKE，属多点分支，**无现成规则可套**。

电气形态最接近的是 with-ECC 拓扑（主器件 + ECC 器件两颗封装），可借鉴：

- `L3` 片间 ≤ 1.5 in（单端 52 Ω / CK 差分 93 Ω）
- `L4/L5` stub ≤ 0.5 in（单端 50 Ω / 差分 93 Ω）
- 远端端接：CA / CK / CS **40 Ω 到 GND**；CKE 160 Ω/160 Ω
- 过孔上限放宽到 3–4；最大长度 CA_A 7.0 / CA_B 8.5 / CS·CKE 9.0 / Data 6.2 in
- DQ/DQS 在双 rank 下同样出现分支，ECC 表按点对点给，**必须仿真自证**

## 结论与建议（未改冻结项）

从走线可证性看，替代方案 **A：1 × D9WRW（2 GB ×32 单封装单 rank）** 明显优于 **B：2 × D9WQZ**：A 可直接套 Table 45 点对点，无分支、无 40 Ω 端接网络、总线负载更轻。建议在叠层/选型评审上重新对比。若坚持 B，把片间段规则写进 DRC 并在发板前跑通道仿真。

**`D9WRW` 已核实（同日）**：`MT53D512M32D2DS-053 AUT:D`，手册为「Automotive LPDDR4/LPDDR4X」统一器件，`:D` 在 **1.10 V VDDQ 即标准 LPDDR4**（不需要 4X 的 0.6 V），VDD1 1.8 V / VDD2 1.1 V 与现有电源树一致；2 GB（16 Gb）、512M32 = 2 通道 × 16、`D2` = 512M16 × 2 die 故仍是**单 rank**；3733 Mb/s；AUT:D −40 ~ +125 °C；封装 **200-ball WFBGA 10 × 14.5 × 0.8 mm，与 D9WQZ 完全同焊盘**。

→ A 方案的前置疑虑全部解除：不换电源树、不换 footprint、器件数减半、回到 UG583 点对点覆盖内。唯一约束是**拓扑要开工前定**：为 B 预留的第二器件位即使不贴片，CA/CK 的分支桩仍损害 SI，不能「先按 B 画后减料」。

## 文件变更

- 更新：`docs/specs/lpddr4-routing-rules-ug583.md`（新增 §8：组织核实、覆盖缺口、ECC 段规则借鉴、A/B 路线对比；§6 冲突 #4 改为已核）
- 更新：`docs/specs/mpsoc-memory-selection-2026-09-16.md`（推荐 BOM 段下加走线侧复核注记）
- 本归档：`docs/sessions/2026-09-21-17-d9wqz-topology-gap.md`

## 下一步

1. 选型评审拍板 A / B。
2. 仍等嘉立创 10 层 S1000-2M 1.6 mm 介质表与阻抗线宽表，回填 netclass。
3. 若走 B，补一份双 rank 分支拓扑图与端接网络到规则页。
