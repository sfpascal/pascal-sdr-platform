# 2026-09-22-4 一博 PCB 指导书抽象为 skill

日期：2026-09-22  
标题：将 CE29 一博科技 PCB 设计指导书抽象为 Cursor skill 并校验  
目标：从网盘内部稿抽出可执行的 DFM/布局 overlay，标出错误与过时项，避免覆盖本板 HDI/LPDDR4/JESD 冻结。

## 决策与约束

- 源文件仅一份：`D:\BaiduNetdiskDownload\as2528\CE29一博科技PCB\一博科技PCB设计指导书.pdf`（Ver 1.0，2006-08-10，66 页，Allegro/Distiller，密级机密）。**不入库、不摘录原文、不复制插图。**
- 新 skill：`.cursor/skills/yibo-pcb-design-guide/`。定位是 `$pcb-layout-review` / `$pascal-sdr-pcb` 的 overlay，不是发板门禁。
- 冲突优先级：仓库冻结规格 > 器件手册与 IPC/JEDEC/USB-IF/PCI-SIG > 本 skill 已校验规则 > 一博原文。
- 校验结论（摘要）：
  - **可用**：布局顺序、BGA 背面去耦几何、基准点 1 mm/2 mm 开窗、3W 定义、以太网变压器挖空、USB 90 Ω、VGA 75 Ω、立碑/热焊盘、LDO 功耗与散热焊盘核对、阻焊桥 4 mil。
  - **错误**：USB/HDMI 把 Mb/s、Gb/s 写成 MB/GB；PCIe「10 GB/s」超出 2006 Gen1；SDRAM「无延迟」；音频 75 Ω 差分；1 MΩ 称为晶体匹配电阻；载流表 `.090` 应为 `.030`；20 mil 2 oz 电流低于 1 oz；缺基准点「不共线」条款。
  - **过时且与本板冲突**：RS-274-D、底层 Film mirrored、默认 HASL、BGA 绿油塞孔禁盘中孔、表层禁时钟、DDR1/PCI 等长、20H 当辐射主手段、6/7 mil 当最小工艺。
- 载流改走 IPC-2152；20H 降为可选内缩，主推边沿地缝合过孔。

## 文件

- 新增 `.cursor/skills/yibo-pcb-design-guide/SKILL.md`
- 新增 `verified-rules.md`、`corrections.md`、`vintage-and-conflicts.md`、`source-map.md`
- 更新 `.cursor/skills/README.md`、`pascal-sdr-pcb/SKILL.md`、`docs/specs/pcb-design-skills-comparison.md`
- 抽取文本与页图仅在 gitignore 的 `.pcba-workflow/`，不提交

## 未决 / 下一步

- 布局冻结时按 `verified-rules.md` 过一遍间距、基准点、电源 fanout；HDI 线宽仍只跟嘉立创工艺单。
- 若以后补 USB/RJ45/JTAG，用本 overlay 的接口节，不用原文速率数字。
- 不要把网盘 PDF 拷进 `docs/` 或 `hardware/`。
