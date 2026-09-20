# TES / Talise：4-lane（2TX+2RX）验证路径

日期：2026-09-19（更新：无完整评估套件）。对应冻结方案 [`xazu4ev-min-system-feasibility.md`](../specs/xazu4ev-min-system-feasibility.md)。

## 本机 / 手头现状

| 项 | 状态 |
|----|------|
| TES | 已装，可开 GUI（离线改 profile / 看文档） |
| Configuration Wizard + MCR 9.7 | 已装，可导出 `talise_config` |
| **完整开发板**（ADRV9009-W + FPGA 载板） | **没有** |
| 手头料 | 库存散件（9009、AD9528、电源等），见 [`current_bom.xlsx`](../specs/current_bom.xlsx) |

**结论：当前无法做物理 JESD 建链。** TES 连板需要官方评估卡 USB + 载板比特；只有二手独立元件时，建链只能发生在 **自研最小系统 PCB 贴片之后**。

## 现在值得做的事（无评估板）

1. **Wizard 离线导出 4-lane profile**  
   TX/RX 200 MHz @245.76；RX L=2、TX L=2、ORx Framer 关闭。产出放进  
   `firmware/no-OS/projects/adrv9009/profiles/…_2tx2rx/`，供日后 no-OS / HDL 对照。  
   这只是参数与固件准备，**不等于建链成功**。

2. **推进自研板**（唯一能建链的硬件）  
   冻结方案：XAZU4EV + 4 GTH + 2×D9WQZ + AD9528 + 9009，10 层。  
   散料用法见 [`current-bom-min-system-map.md`](../specs/current-bom-min-system-map.md)。

3. **TES 仅作学习**  
   可看校准顺序、JESD 状态页含义、Help（Talise.chm）；不要假设能 Connect 到板子。

## 有板后的建链（自研板，不是 TES 评估卡）

1. 电源 / JTAG 认到 XAZU4EV → UART  
2. LPDDR4 memtest  
3. AD9528 锁相（245.76 DEV_CLK）  
4. Talise 初始化（no-OS + 上一步导出的 4-lane profile）  
5. **4 lane JESD SYNC**（2TX+2RX）  
6. 单音 / 环回  

调试口是 **JTAG + UART**，不是 TES 评估卡 USB。第一版不做 USB→SPI / CmdServer 去硬接 TES GUI。

## 相对官方 200 MHz profile 的 lane 改动（固件预备）

| 字段 | 官方默认 | 本板 2TX+2RX |
|------|----------|----------------|
| `framerA.serializerLanesEnabled` | `0x03` | 保持 |
| `framerB`（ORx） | `0x0C` | `M=0`，mask `0x00` |
| `deframerA.deserializerLanesEnabled` | `0x0F` | **`0x03`** |

FPGA 侧须同步改 ADI HDL lane 例化；仅改 C 文件不够。

## 明确不做

- 飞线把裸 9009 BGA 接到随便一块 FPGA「先建链」  
- 把库存「9009 带板」当成完整 TES 套件（缺配套载板/镜像/USB 栈则连不上）  
- 无时钟树与比特时在 TES 里点 Initialize 指望成功  

## 建议优先级

1. Wizard 导出 `_2tx2rx` profile（可立刻做）  
2. KiCad 原理图 / 10 层叠层按可行性分析开画  
3. 外购：`XAZU4EV-SFVC784`、D9WQZ、122.88 VCXO、PHY、巴伦  
4. 首板贴片后再做 JESD 建链  
