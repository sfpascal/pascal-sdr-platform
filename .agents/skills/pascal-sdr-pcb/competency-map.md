# Competency map (human vs this board)

[Maker Skill Trees](https://github.com/sjpiper145/MakerSkillTree) 的 PCB Design 树（Cyber City Circuits & Steph Piper，CC BY-NC-SA 4.0）是 **73 格人类经历清单**，不是 Cursor skill，也不是本板的 DRC/发板门禁。本文件用其**分层思路**重写本仓库需要的能力，不复制其六边形文案。

## 对本板有用的层次

创客树底部的「会装 EDA、会读原理图、会找封装、会导出 Gerber、会多层、会 BGA、会 ENIG、会工厂贴片、会示波器」是工程师入门。本板把同一条轴接到专业 SDR：

| 阶 | 本仓库要求 | 创客树大约停在 |
|----|------------|----------------|
| 0 工具 | KiCad 10 工程、库、ERC/DRC、Git 不管备份文件 | 安装软件、第一次下单 |
| 1 原理图 | 12 页功能分页、电源树、复位、SPI 分片选 | 读原理图、导入 PCB |
| 2 工艺 | 10 层阻抗、HDI/0.8 mm BGA、ENIG | 「超过 2 层」、BGA 一格 |
| 3 数字岛 | LPDDR4 ×32、QSPI 1.8 V、USB-C、JTAG（网口不做） | 带 MCU 的板 |
| 4 高速 | GTH 9.8304 / 4.9152 Gb/s、JESD204B、SYSREF 窗口 | 无对应格 |
| 5 射频 | 9009 巴伦匹配、完整地、GPPO-JHD12 座 | 无对应格（业余无线电树是 ham，不是 transceiver PCB） |
| 6 电源 | MPSoC 多轨 + 9009 模拟 LDO 时序 | 按电流算线宽 |
| 7 量产移交 | 叠层报告、BOM 盒号、CPL、上电跳步 | 工厂组装、文档 |
| 8 实测 | Talise CLKPLL、JESD 建链、单音环回 | 万用表/示波器/逻辑分析仪 |

## 不要当任务跟踪的创客条目

化学蚀刻、铣铜板、铝基板、软硬结合、任意阻焊颜色、PCB 徽章、OSHWA 注册、超声波清洗、焊锅、在线卖板、RGB LED/蜂鸣器/显示屏练习件。这些与 `pascal-sdr-min` 发板无关。

「使用自动布线」在创客树是进阶格；在本板是 **JESD/LPDDR4/RF 的失败模式**。

## Agent 不替代的人活

- 0.8 mm BGA 扇出与板厂 HDI 能力确认
- 阻抗 coupon 与板厂叠层签字
- 9009 匹配网络的 VNA / 频谱验收
- 第一颗贵器件的跳步上电
- 嘉立创 HDI 激光孔径 / 阻抗表回签；整机板框（70×50 只是下单栏）
- 非该工艺单的板厂例外与量产叠层签字

Keitark 技能负责把上述证据写成 `PASS`/`BLOCKED`/`USER_REVIEW`，不负责用创客清单「点亮」格子。
