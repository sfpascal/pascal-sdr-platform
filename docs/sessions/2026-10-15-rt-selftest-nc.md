# 2026-10-15 优化 RT* ERC（No-Connect）

**目标：** 消除自检探针 `RT*` 造成的大量 `pin_not_connected`，让 ERC 能看真问题。

## 决策

- `RT*` 是层次总线探针，不是 BOM 电阻；悬空脚 2 打 **No-Connect**。
- `in_bom` / `on_board` 改为 `no`，避免进板/进料。
- 生成器 `gen_frame.py` `selftest_resistors` 同步：以后 `--selftest` 也带 NC。

## 结果

| 检查 | 前 | 后 |
|---|---|---|
| ERC `pin_not_connected` | ~408（全 RT*） | **0** |
| ERC 总条数 | 412 | 146（其它既有类：层次标签/电源脚等） |
| `selftest.py` | 242 网 0 问题 | **仍 0 问题** |

脚本：`hardware/kicad/tools/fix_rt_selftest_nc.py`（已 `--write` 15 张业务页）。

## 文档

- 电源树 / 时钟树 HTML：已查无需改（仅探针 NC/BOM 标志，无网表改动）。
- 位号对照图：未重出（PCB 位号/坐标未因本项改变）。

## 未决

- 余下 ERC（`hier_label_mismatch`、`power_pin_not_driven`、`label_dangling` 等）是层次/电源符风格问题，与本次无关，可另开清理。
