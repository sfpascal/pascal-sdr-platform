# F30 DIFF_TERM_ADV 证据摘录（2026-10-23）

> 门禁：PL 接收端 `FSYSREF` / `TX_SYNC` / `TX_SYNC1` 须各有且仅有一个 100 Ω 差分端接，并由综合后 I/O 报告证明。  
> 本文件把已有 Vivado `report_io` 结果归档进仓库，避免只记在 `D:\pascal-build`。

## 1. 结论

| 项 | 状态 |
|---|---|
| XDC 约束 | **已写**：`hardware/pinout/pascal_pl_pins.xdc` 对三对 `set_property DIFF_TERM_ADV TERM_100` |
| HDL 避免双端接 | **已写**：`firmware/hdl/pl/pascal_top.v` 三处 `IBUFDS #(.DIFF_TERM("FALSE"))`，注释要求端接只走 XDC |
| 构建脚本 | `firmware/hdl/pl/build_pl.tcl` 第 31 行载入 `pascal_pl_pins.xdc`，第 43 行 `report_io -file $root/io.rpt` |
| 综合后 I/O 报告 | **已有**：`D:\pascal-build\pl\io.rpt`（2026-10-10 02:28 Asia/Shanghai），Vivado 2025.2，`pascal_top` / `xazu4ev-sfvc784-1Q-q` |
| 三对 Input Termination | 均为 **`100Ohm Differential`**（见下表） |
| 外部并联 100 Ω | 原理图侧约定不另加（避免并成 50 Ω） |

**门禁证据项：可通过。** 不因此冻结 FSYSREF/TX SYNC 铜（高速铜仍 NO-GO，另受 F06/叠层/SI 约束）。

## 2. 报告摘录（`D:\pascal-build\pl\io.rpt`）

| Pin | Signal | Bank | Use | IO Standard | Input Termination |
|---|---|---|---|---|---|
| L3 | `adrv9009_sysref_p` | 65 HP | INPUT | LVDS | 100Ohm Differential |
| L2 | `adrv9009_sysref_n` | 65 HP | INPUT | LVDS | 100Ohm Differential |
| K4 | `tx_sync_p` | 65 HP | INPUT | LVDS | 100Ohm Differential |
| K3 | `tx_sync_n` | 65 HP | INPUT | LVDS | 100Ohm Differential |
| H4 | `tx_sync_1_p` | 65 HP | INPUT | LVDS | 100Ohm Differential |
| H3 | `tx_sync_1_n` | 65 HP | INPUT | LVDS | 100Ohm Differential |

对应网名：`REFCLK.FSYSREF_P/N` ← AD9528 OUT6；`JSYNC.TX_SYNC_P/N` ← 9009 SYNCOUT0；`TX_SYNC1_P/N` ← 9009 SYNCOUT1。

## 3. 新鲜度与建议动作

| 文件 | mtime (Asia/Shanghai) | 相对 io.rpt |
|---|---|---|
| `D:\pascal-build\pl\io.rpt` | 2026-10-10 02:28 | 基线 |
| `build_pl.tcl` | 2026-10-10 02:07 | 早于报告 |
| `pascal_top.v` | 2026-10-12 07:05 | 晚于报告（注释/其他；三对 IBUFDS DIFF_TERM 仍为 FALSE） |
| `pascal_pl_pins.xdc` | 2026-10-13 23:34 | 晚于报告（含屏 DRIVE 12 等；三对 DIFF_TERM_ADV 行仍在） |

**建议（可选刷新，非阻塞书面关证）：** 在装有 Vivado 2025.2 的机器上重跑一次，把新 `io.rpt` 拷进仓库或 `docs/specs/assets/`。

```text
# Vivado 在本机：D:\AMDDesignTools\2025.2\Vivado\bin\vivado.bat
cd C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform\firmware\hdl\pl
# 若尚未 gen：py gen_top.py
set PASCAL_PL_OUT=D:\pascal-build\pl
D:\AMDDesignTools\2025.2\Vivado\bin\vivado.bat -mode batch -source build_pl.tcl
# 验收：新 io.rpt 中上述 6 脚 Input Termination 仍为 100Ohm Differential
```

PATH 里通常没有 `vivado`；须用上述绝对路径，或先 `settings64.bat`。

## 4. 仍未由 F30 关闭的事项

- FSYSREF 须真正进入 JESD204 SYSREF 路径（当前 HDL 有 XOR/GPIO 同步用途，功能验收另计）。
- 板级差分幅度 / 共模 / 波形：首板测。
- F06（FPGA→9009 SYNCIN 共模）独立门禁。
