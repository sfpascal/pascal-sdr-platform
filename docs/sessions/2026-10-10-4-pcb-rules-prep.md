# 2026-10-10 PCB 开布前置：文档 / ERC / 叠层 / netclass

**目标**：完成开布前第 1、2 步——修正过时技能文档与 ERC，录入叠层与阻抗网络类，LPDDR4 差分改名。

## 决策与约束

- M.2 `Bus_M.2_Socket_M` 的 REFCLK 脚在官方符号里是 Output（主机侧建模）；本板由 9FGV0241 DIF1 驱动，嵌入副本时改成 `passive`，不改官方库。
- LPDDR4 CK / DQS 网络从 `_T_A/_C_A` 改为 `_A_P/_A_N`（及 B 通道），以便 KiCad 差分对布线器识别。
- CHA 字节组 → `LPDDR4_*_L5`；CHB + CA + CK → `LPDDR4_*_L8`。
- 叠层 Dk / tanδ 暂用 4.5 / 0.02，板厂回签后改。

## 文件（未提交）

- `hardware/kicad/tools/kisch.py`：`PIN_RETYPE`（M.2 REFCLK → passive）
- `hardware/kicad/tools/pages/p07.py` + `07_lpddr4.kicad_sch`：差分改名
- `13_storage_m2.kicad_sch`：嵌入符号 REFCLK 类型
- `hardware/kicad/tools/pcb_rules.py`（新）：叠层 + 9 个 netclass + 30 条匹配 + PCB 网名同步
- `.kicad_pcb` / `.kicad_pro`：叠层与 netclass
- `.cursor` / `.agents` 下 `pascal-sdr-pcb` 技能：JESD 8 lane、板框 100×98、叠层代号、08 页 lane 表
- `board-outline-floorplan`、`pcb-readiness-audit`、`hardware/kicad/README` 同步

## 验证

| 项 | 结果 |
|---|---|
| conncheck | 3973 脚，缺失 / 冲突 / 开路 0 |
| selftest | problems 0 |
| ERC | **0 错误**（原 2 个 Output–Output 已消；剩 4 警告） |
| PCB DRC | **0 错误**；未连线 499（未布线） |
| LPDDR4 网名 | 12 个 `_P/_N`；旧 `_T_/_C_` 0 |

## 待办

- 人工审查布局（第 3 步）→ 铺铜 / BGA 扇出 → 关键线手工布
- 主射频天线频段 / s1p（挡 `rf_match`）
- 板厂回签叠层后回填 Dk / tanδ
- `enclosure/` 2D 草图
