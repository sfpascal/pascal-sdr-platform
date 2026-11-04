# layout2 回退为人机交互（HMI）仅板 · 2026-11-04

## 原因
Fei：PCB 上元件布局过于混乱，要求回退到板上**只有人机交互元件**的版本。

## 操作
- **方式**：文件级还原（非整仓 hard-reset）。
- **还原源**：`ae024231`（`lock USB J0101/J0102 and GPPO footprints on layout2 (restore after Fei save)`）中的
  `hardware/kicad/pascal-sdr-min/pascal-sdr-min-layout2.kicad_pcb`
- **保留**：其后的库修复 `8a3199e`（`Button_Switch_SMD` Alps orphan scale/rotate）不动。
- **撤销内容**（相对本地未推放置提交）：
  - `ca77a93` 摆上的 MPSoC / LPDDR4 / ADRV + 24 颗电源 IC
  - `09362ad` 摆上的约 612 颗非电源阻容
- **同步删除**（避免误当现行落位）：
  - `assembly/fp-positions-layout2-core-pmic-20261104.csv`
  - `assembly/fp-positions-layout2-rc-nonpower-20261104.csv`
- 历史纪要 `docs/specs/layout2-core-pmic-place-2026-11-04.md`、`layout2-rc-place-2026-11-04.md` 仍保留作过程记录；**现行板以本回退为准**。
- `_scripts` 下放置脚本未删（不改板面）；未布铜变更。

## 还原后板面
- **封装数**：36（与 `ae02423` 一致）
- **位号**：D0115, D1201–02, FID1–10, J0101–02, J1001–06, J1101–02, J1201–02, J1301–03, MH1–4, MH5_3D, SW1201–03
- **无**：U0501 / U0701 / U0901 / 电源 U01xx–U03xx / R* / C* 簇
- **锁定**：USB `J0101` `J0102`；GPPO `J1001`–`J1006` `J1101` `J1102`（足迹+3D 与源提交一致）
- 边 ≥1.5 mm 屏蔽带 / Edge.Cuts 随源 PCB 一并还原
- 无 orphan `pascal-sdr-min-layout2.kicad_pro`

## Git
- 本地新提交（本文件所在 commit）；**未推送**（Fei 未说「推送」）。
- 相对 `origin/main`（`ae02423`）：ahead 仍含库修复 + 本回退（原 place 两笔的板面效果已抵消）。
