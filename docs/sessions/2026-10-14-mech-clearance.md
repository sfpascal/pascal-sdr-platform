# 2026-10-14 机械净空与阻焊规则

- 日期：2026-10-14
- 标题：五项干涉修复 + mech_clearance 入 skill
- 目标：清 M.2 螺柱/TF 出口/GPPO/U0101 背面与 T0401–传感器间距，并评估四条工艺要求写入门禁

## 规则评估（已写入）

| 要求 | 结论 | 落点 |
|---|---|---|
| 检查安装孔与器件干涉 | **正确**；螺丝孔背面贴片、卡槽出口、热焊盘投影必查；不得为清孔移动冻结锚点 | `sdr-gates.md` → `mech_clearance` |
| 竖直边 1.5 mm 禁布线，铺铜镀金+均匀过孔 | **正确（收窄）**：禁一般信号；必须铺铜+缝合过孔；连接器/GPPO 推出除外；不是旧「板边 5 mm」 | handbook §4.1 + gate |
| 电源背面散热铜开窗无绿油 | **正确** | gate + handbook |
| 射频走线无绿油 | **采纳为本板规则**（`RF_50`/GPPO 推出）；发板前阻焊层目视 | `rf_match` + handbook |

## 决定和约束

- 螺丝孔 keepout：**仅背面** r=3.2 mm（正面 BGA/DRAM 与 MH5 投影相交时不挪锚点）。
- 曾误移 `U0501`/`J0101`，已从 HEAD 恢复；冻结表写入脚本。
- `T0401` +2.5 mm → x=110.605；与 U1204/5/6 courtyard 间隙 ≈2.66 mm。

## 验证（清障后）

- MH5/MH4 背面贴片命中：0（FID 除外）
- J0601 TF +y 出口：0
- J1102 背面：0
- U0101 背面投影：0
- U0501/J0101 等冻结坐标：与 HEAD 一致

## 文件

- `pascal-sdr-min.kicad_pcb`（约 37 个周边位姿）
- `fix_mech_interferences.py`、`sync_pcb_from_schematic.py` PLACEMENTS
- `.cursor/skills/pascal-sdr-pcb/sdr-gates.md`、`SKILL.md`
- `docs/specs/pcb-layout-handbook-2026-10-11.md`
- 位号对照图已重出
- 原理图未改；电源树/时钟树 HTML 已查无需改

## 未决

1. 左右 1.5 mm 边带铺铜与缝合过孔尚未在铜上实施（规则已立，布线/平面阶段做）。
2. RF/功率散热阻焊开窗待布线时在 KiCad 规则或手工开窗落实。
3. `Y0404` 相对 MH5 已外移，距 U0401 宜再目视。
