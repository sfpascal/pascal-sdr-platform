# 2026-09-21 — 内存定案：改用 1 × D9WRW（单 rank 2 GB）

**目标：** 按用户确认，把内存从「2 × D9WQZ ×32 双 rank」改为「1 × D9WRW ×32 单 rank」，并同步所有冻结文档。

## 定案内容

| 项 | 值 |
|---|---|
| 器件 | **`MT53D512M32D2DS-053 AUT:D`**（丝印 **D9WRW**），1 颗 |
| 组织 | 512M×32 = 2 通道 × 16；`D2` = 512M16 × 2 die → **单 rank**，2 GB（16 Gb） |
| 电压 | `:D` 取 **LPDDR4 1.10 V VDDQ**（不用 LPDDR4X 0.6 V）；VDD1 1.8 V / VDD2 1.1 V，电源树不变 |
| 封装 | 200-ball WFBGA 10 × 14.5 × 0.8 mm（`DS`），与原 D9WQZ 同焊盘 |
| 速率 / 温度 | 3733 Mb/s（实际按 DS925 降频）；AUT:D −40 ~ +125 °C；Production |
| 校准 | 双 die 各一颗 ZQ：**ZQ0 / ZQ1 各 240 Ω → VDDQ**；FPGA 侧 ZQ 240 Ω → GND |
| 走线口径 | UG583 **Table 45（SDP，无 ECC）点对点** |

**改定理由**：原双封装双 rank 的 CA/CK/CS/CKE 是多点分支，UG583 无 ECC 的两张表都只覆盖单 BGA 负载，只能借 with-ECC 的片间段规则并自行仿真；换单封装单 rank 后直接落回 Table 45，器件少一颗、总线负载更轻、footprint 不用重画。

**纪律**：拓扑开工前定死，**不得**为“将来加第二颗”预留器件位——未贴片的分支桩同样损害 SI。

## 文件变更（均为 specs，session 归档不回改）

| 文件 | 改动 |
|---|---|
| `xazu4ev-min-system-feasibility.md` | 冻结表、判定表、方框图、§5.2 冻结配置、升级路径、§6.1 难度、§6.3 第 5 条、R2、基线声明 |
| `mpsoc-memory-selection-2026-09-16.md` | 结论行、推荐 BOM、改定理由段、速率段 |
| `minimum-system-hardware-framework.md` | 冻结基线、系统表、订货表、外设表、TE0820 对照段 |
| `handheld-terminal-min-system.md` | 上游基线行、内存行 |
| `te0820-xazu4ev-lpddr4-reference.md` | 抬头、对照表、§3.2 颗粒/ZQ/封装/布线 |
| `current-bom-min-system-map.md` | 外购件表 |
| `xazu3eg-vs-xazu4ev-sfvc784.md` | ×64 澄清段 |
| `lpddr4-routing-rules-ug583.md` | 前提行、§6 冲突 #4 关闭、§8 改为「拓扑定案」、**新增 §9 连接矩阵与适用规则** |
| `specs/README.md` | 基线描述 + 补登两份新文档 |

## 开放问题 / 下一步

1. 仍缺嘉立创 10 层 S1000-2M 1.6 mm 介质表与阻抗线宽表 → netclass 无法固化。
2. §6 其余冲突未关：阻抗口径（39/76 vs 100）、L8 过深、过孔预算 ≤2、L5/L8 参考平面、封装飞行时间。
3. 采购侧需重新核 D9WRW 的供货与价格（原 BOM 按 2 × D9WQZ 报）。
