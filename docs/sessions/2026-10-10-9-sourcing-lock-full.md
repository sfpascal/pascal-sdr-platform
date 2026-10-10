# 2026-10-10（9）锁料表补全、去未确认点

- 日期：2026-10-10
- 会话：继续把能做的做完，锁料表尽量不留未确认点
- 目标：网表全部贴装件进 `.pcba-workflow/sourcing-lock.csv`，证据补齐，剩下的只留真正需要用户拍板的采购 / 货源问题

## 结果

- 锁料表 216 行，覆盖网表 976 个贴装位号（对比结果：无缺失、无多余）；10 板物料合计约 USD 32 376。
- 状态：203 行 PASS，13 行 USER_REVIEW；校验器剩 13 条错误，全部是真实的采购 / 生命周期问题（见下），不是表格缺项。
- 3D：PCB 加锁料表涉及的 93 种封装 92 种模型核对通过；剩 Y0501（PCB 里还是旧 `Crystal_SMD_2012`），GUI 从原理图更新 PCB 后消失。

## 决定与约束

- 1P3_RF 反馈电阻 3.21 k / 4.99 k 是 E192 值，嘉立创无料；改 E96 **1.37 k / 2.15 k**（R2 ≤ 5 kΩ，TPS62916 手册 p21）→ 1.3098 V。±1 % 后 1.297–1.323 V；上沿余 7 mV（原 0），扣磁珠 14 mV + 走线 5 mV 后下沿 1.278 V，仍在 9009 的 1.267–1.33 V 内。
- TX 扼流 `LQW18AN43NJ00D` 无货，改同值 2 % 的 `LQW18AN43NG00D`（C113126）。
- 钽电容：型号仍按 `passive-cap-policy` §3；嘉立创现货够 10 板就嘉立创贴（`10TPB220ML` C347545、`6TPE220MI` C129173），不够用库存客供（`4TPB68M` C1-0053 ×10）。
- `AD9528BCPZ` 改 `-REEL7`（C481893，库存 666），作为同料包装替代登记。
- `NXS0506GUX` 认可 `-Q100X` 为替代（用户 10-06 锁定）。
- `ADRV9009BBCZ` 用库存 C1-0088 ×25 客供，PASS。
- 原厂直购有货的：`AD9545BCPZ`（ADI 133 颗）、`STM6601CM2DDM6F`（ST 8969 颗）、`ADM7154ACPZ-1.8-R7`（ADI 1686 颗）。
- `ZED-F9P-15B`：分销仅 IBS（非授权）294 颗。
- 库：`TI_DCU0008A` F.Fab X / Y 写反，按 pca9306 p31 修正，重生成库。

## 改动文件

- 工具：`hardware/kicad/tools/sourcing_lock.py`（新，refresh / add / check3d；别名表、钽电容货源逻辑、按 C 码合并、旧位号回落、VERTEX_POINT 包围盒、KiCad 变换 + courtyard 判据）、`hardware/kicad/tools/pcb_3d.py`（SUBST 加 ADM7154 / ADP1763 同体模型）。
- 原理图生成器：`pages/p03.py`（U0301 反馈 1.37k / 2.15k，标题 1.310 V）、`pages/p10.py`（LQW18AN43NG00D）；`lib/tools/gen_pascal_lib.py`（DCU0008A F.Fab）。
- 锁料：`.pcba-workflow/sourcing-lock.csv`、`.pcba-workflow/sourcing-reserve-dnp.csv`（新，U0802 `TUSB1044RNQR` DNP 预留）。
- 文档同步（原理图改动规则）：
  - 电源树 `power-tree-and-sequence-2026-10-08.html`：1P3_RF 1.315 → 1.310 V（树、器件表、电压预算行）。
  - `power-budget-2026-09-25.md`：§7 树、稳压器表、反馈分压表。
  - `small-parts-lock-2026-10-07.md`：9009 电压预算段。
  - `handheld-terminal-min-system.md`：电源树 mermaid 节点。
  - `adrv9009-supply-noise-2026-10-10.md`：树图电压；ADP1763 封装待核项已关闭。
  - `passive-cap-policy-2026-10-07.md`：§3 末钽电容货源口径；§4.2 0402 批量锁完成、1P3_RF 反馈电阻。
  - `footprint-audit-2026-10-08.md`：§5.1 末补 check3d 判据、DCU0008A 修正、ADP1763 / ADM7154 封装核对与 3D 借用。
  - 时钟树 `clock-tree-2026-10-10.html`、时钟类 spec：已查无需改（本次未动时钟器件 / 频率）。
  - `power-architecture` / `power-sequence` / `mpsoc-*`：已查无需改（无 1.315 / 3.21k 残留，时序未变）。
  - `rg "1\.315 ?V|3\.21 ?k|LQW18AN43NJ"` 仅剩改动说明里的历史值。
- 本机临时（不入库）：`D:\pascal-build\deps\`（apply_review.py、探测脚本、手册页渲染、锁料表备份 `lock_before*.csv`）。

## 用户决定（会末 AskQuestion）与写回

- LPDDR4 `MT53D512M32D2DS-053 AUT:D`：保留，贸易商买（不换 AUT:B）。
- `STM32G071EBY6TR`：嘉立创贴 5 板，余 5 板客供 / 后补。
- `MT25QU01G`（RW320）、`ML414H`、`XAZU4EV`、`SGM3833B`：用户库存够 10 板。
- `ROM1490X`、`CVHD-950X`、`VCC1-H3D`、`UT12113`、`GPPO-JHD12`、`RV-3028-C7`：按现型号直购。
- `AD9528BCPZ-REEL7` 包装替代、`ZED-F9P-15B` 走 IBS：均接受。

写回后锁料表：207 PASS / 8 BLOCKED（等采购到货：STM32 余 5、CVHD-950X、LPDDR4、RV-3028、ROM1490X、VCC1-H3D、UT12113、GPPO）/ 1 USER_REVIEW（`SGM3833B` NRND，本批用库存，下批需后继型号）。校验器剩余错误全部是"BLOCKED + 库存低于订货量"，外加 LPDDR4 的 EOL，都等到货后更新。`passive-cap-policy` §4.1 订货确认行同步。脚本 `D:\pascal-build\deps\apply_user_1010.py`，备份 `lock_before_user1010.csv`。

## 会中曾列的未闭合项（已由上节决定）

| 位号 | 料号 | 问题 |
|---|---|---|
| U0701 | `MT53D512M32D2DS-053 AUT:D` | 嘉立创标 EOL，只剩贸易商；是否换 `MT53E512M32D1ZW-046 AUT:B` |
| U0501 | `XAZU4EV-1SFVC784Q` | Avnet 0 库存、52 周、约 $2495；货源待定 |
| U0110 | `STM32G071EBY6TR` | 授权渠道 0、53 周；嘉立创仅 5 颗（需 10） |
| U0601 / U0602 | `MT25QU01GBBB8E12-0AUT` | 用户库存 RW320，数量未知 |
| BT1101 / BT1201 | `ML414H IV01E` | 客供数量未知 |
| U1211 | `RV-3028-C7` | 嘉立创 0 库存，需外购 |
| U1201 | `SGM3833BYTQ16G/TR` | NRND，库存 0 |
| Y0402 | `CVHD-950X-122.880` | 库存 0，需工厂订货 |
| Y0404 | `VCC1-H3D-33M3333000` | Microchip 0、25 周 |
| Y0401 / J0101–J0102 / J1001–J1004、J1101–J1102 | `ROM1490X` / `UT12113-1240H-7H` / `GPPO-JHD12` | 需向 Rakon / FIT / Gwave 直购 |
| U0401 | `AD9528BCPZ-REEL7` | 包装替代，待用户确认（USER_REVIEW，不报错） |

其它：

- KiCad GUI"从原理图更新 PCB"：同步封装替换和新增件（1.37k / 2.15k、LQW18 NG、ADP1763 / ADM7154 等），之后重跑 `pcb_3d.py`。
- 用户要求后已提交（含 08 号会话的 3D 模型 / 锁料工具改动）；`.gitignore` 放行 `.pcba-workflow/sourcing-reserve-dnp.csv`。
