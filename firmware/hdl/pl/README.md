# PL 引脚 / 功耗验证工程

PS8（[`../ps8/ps8_bd.tcl`](../ps8/ps8_bd.tcl)）+ GEM3 EMIO → `gmii_to_rgmii` + 全部 PL 引脚 + `jesd204_phy` 4 × GTH @ 9.8304 Gb/s。用来验证引脚规划可实现、拿 `report_power` 功耗，不是产品 HDL。

| 文件 | 作用 |
|---|---|
| `bd_pl.tcl` | 在 PS8 BD 上加 EMIO GPIO、PL0 100 MHz、PL1 375 MHz、`gmii_to_rgmii`、`proc_sys_reset`，外引 RGMII / MDIO |
| `gen_top.py` | 读 `hardware/pinout/pascal_pl_pins.csv`，生成 `pascal_top.v` 与 `pascal_gth_timing.xdc` |
| `build_pl.tcl` | 建工程 → 综合 → 实现 → 报告（util / drc / timing / io / clock / ssn / power 典型 + 最坏 50 °C）→ `pascal_pl_routed.dcp` |
| `pascal_top.v`、`pascal_gth_timing.xdc` | 生成物，改引脚表后重新生成 |

## 用法

```powershell
py gen_top.py
cd D:/pascal-build/pl        # 构建目录，可用 $env:PASCAL_PL_OUT 改
D:\AMDDesignTools\2025.2\Vivado\bin\vivado.bat -mode batch -nojournal -log build_pl.log `
  -source <repo>/firmware/hdl/pl/build_pl.tcl
```

成功时日志末尾打印 `BUILD_DONE`，约 7 分钟。不要并发跑两个构建（共用目录会互相覆盖）。

## 注意

- 批处理模式不跑 PS 时钟求解：PL1 必须手写 IOPLL / 4 / 1（`PSU__OVERRIDE__BASIC_CLOCK 1`），`bd_pl.tcl` 会打印 `PL1_ACT` 核对。
- `gmii_to_rgmii` 在 UltraScale+ 上要求 `clkin` 375 MHz（IDELAYCTRL REFCLK）。
- `pascal_gth_timing.xdc` 重定义 `clk_pl_1` 为 2.667 ns，并对 MDIO 跨时钟加 `set_max_delay -datapath_only`。
- BD 用 `synth_checkpoint_mode None`、IP 用 `generate_synth_checkpoint false`，全局综合，否则顶层找不到 OOC 模块。

结果与功耗对比见 [`docs/specs/pl-build-power-2026-10-07.md`](../../../docs/specs/pl-build-power-2026-10-07.md)。
