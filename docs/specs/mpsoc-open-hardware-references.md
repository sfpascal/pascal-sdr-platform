# 基于 Zynq UltraScale+ MPSoC 的开源 / 公开 PCB 设计参考

检索日期 **2026-09-21**。目的：为本项目（XAZU4EV-SFVC784 + ADRV9009 + AD9528 单板，KiCad 10）找可对照的 **板级源文件**，不限于 XAZU4EV。

分两类：**A = 有开源许可 + 板图源文件**（可直接打开、可借鉴布局/叠层）；**B = 公开但需表单或只有 PDF**。

## A. 开源（含 PCB 源文件）

已于 **2026-09-21** 全部拉到 [`hardware/imports/mpsoc-open-hardware/`](../../hardware/imports/mpsoc-open-hardware/)（约 0.9 GB，**不入 git**）。

| 项目 | MPSoC / 形态 | 源文件格式 | 许可 | 本地 / 地址 |
|------|--------------|-----------|------|------|
| **Apollo SM（BU / CMS+ATLAS ATCA）** | Enclustra Mercury+ XU8（XCZU7EV）SoM 载板，ATCA | **KiCad**（27 `.kicad_sch` + `carrier.kicad_pcb`）+ **61 `.gbr` 光绘** + BOM + STEP | 仓内无 LICENSE，商用前需确认（BU EDF） | ✅ `apollo-lhc-apollosm-hw/` · <https://gitlab.com/apollo-lhc/hardware/apollosm-hw> |
| **Antmicro Kria K26 Devboard** | AMD Kria K26（ZU5EV 级）SoM 基板 | **KiCad 7**（19 `.kicad_sch` + `.kicad_pcb` + 96 封装 + STEP） | Apache-2.0 | ✅ `antmicro-kria-k26-devboard/` · <https://github.com/antmicro/kria-k26-devboard> |
| **Antmicro UltraScale+ Processing Module** | Enclustra Mercury+ XU1（ZU+）载板 | **Altium 14.1**（9 `.SchDoc` + `PCB.PcbDoc` + 库 + PDF/BOM） | Apache-2.0 | ✅ `antmicro-ultrascale-plus-processing-module/` · <https://github.com/antmicro/ultrascale-plus-processing-module> |
| **CERN OHWR DI/OT System Board ZU** | ZU+ 单板（PS/PL 双 DDR4、White Rabbit），3U | **Altium**（29 `.SchDoc` + `.PcbDoc` + manufacturing + SIM） | 硬件 CERN-OHL-W | ✅ `ohwr-diot-sb-zu-v2.0/`（tag v2.0） · <https://gitlab.com/ohwr/project/diot-sb-zu> |
| **CircuitValley Ultrabase** | Avnet UltraZed（ZU3EG）PCIe 载板 | **Altium**（26 `.SchDoc` + 2 `.PcbDoc`）+ `PCB_Gerber/*.zip` | CC BY 4.0 | ✅ `circuitvalley-ultrazed_base_boards/` · <https://github.com/circuitvalley/ultrazed_base_boards> |
| **CERN OHWR ZU-SoM** | ZU+ SoM，3×400-pin，与 DI/OT SB 兼容 | ❌ GitLab 仓只有 README；模块为商用件 | CERN-OHL-W（项目页声明） | <https://ohwr.org/projects/zu-som/> |
| **OpenAVSwitch** | Trenz TE0807（ZU+）载板，4K HDMI 切换 | ❌ 上游仓库已 **404**（删除/转私有） | — | — |
| **ultra96v2-design** | Ultra96-V2 | ❌ 只有 `.xsa` 与图片，无 PCB | 无 | ⚠️ `remidebord-ultra96v2-design/` · <https://github.com/remidebord/ultra96v2-design> |

## B. 公开但非开源许可（表单 / 仅 PDF）

| 来源 | 内容 | 门槛 |
|------|------|------|
| **AMD ZCU102 / ZCU104 / ZCU106** | **Allegro `.brd` + Gerber + 原理图 + BOM + XDC**（XTP454 / XTP485 等） | ❌ **2026-09-21 实测：账号 export compliance 校验失败，AMD 拒绝下载**（申诉入口 `account.amd.com/en/forms/export-compliance-review.html`） |
| **AMD Kria KV260 / KR260 / KD240** | Carrier Card Design Resources：原理图 + PCB layout 源 + 3D + BOM（UG1091 配套） | ❌ 同一账号门禁，未取到 |
| **AMD UG583 PCB 设计指南** | **v1.29（2025-12-23，381 页）**：参考叠层 p23、通用存储走线 p26、LPDDR4(PS) p69、**LPDDR4 HDI p92**、GTH/GTY 走线 p11 | ✅ [`docs/datasheet/MPSOC/ug583-ultrascale-pcb-design.pdf`](../datasheet/MPSOC/ug583-ultrascale-pcb-design.pdf) |
| **AMD 板级手册（免登录）** | UG1267 ZCU104 / UG1182 ZCU102 | ✅ [`hardware/imports/amd-docs/`](../../hardware/imports/amd-docs/) |
| **ADI ADRV2CRR-FMC** | Allegro 归档 + 光绘（本仓已存 `hardware/imports/adrv9009-zu11eg/carrier/pcb/`） | 公开直链 |
| **ADI AD-FMCOMMS8-EBZ** | Allegro + layout + BOM（双 ADRV9009 FMC） | ADI Downloads 表单 |
| **ALINX AXU4EV-P / AXU5EV-P** | **XCZU4EV-SFVC784**（与本项目同器件同封装）整机；GitHub 仅 Vivado 例程，原理图 PDF 随板 | 无 PCB 源 |
| **Trenz TE0820-05** | 原理图 PDF + 装配图 PDF + STEP（本仓已存） | 无 Gerber/Altium |
| **DESY DAMC-FMC2ZUP** | ZU+ FMC+ 载板，商用授权（CAENels），提供 BSP | 非开源 |

## 对本项目的用法建议

1. **KiCad 原生对照**优先看 **Apollo SM** 与 **Antmicro Kria K26 Devboard**：ZU+ 电源树、B2B/SoM 扇出、KiCad 层栈与规则组织方式可直接借鉴。
2. **DDR4/LPDDR4 与 GTH 布线权威值**：AMD 板级源文件因出口合规拿不到，改用三路替代——`ohwr-diot-sb-zu-v2.0`（ZU+ PS+PL 双 DDR4 的 Altium 原理图与 PCB）、`apollo-lhc-apollosm-hw`（KiCad + Gerber）、以及本仓 ADI 载板 Allegro `.brd`（本机 **KiCad 10 支持导入 Allegro `.brd`**，原理图不支持）；规则文字版以 **UG583 v1.29**（`docs/datasheet/MPSOC/`）为准，LPDDR4 走线看 p69 与 HDI 板 p92。
3. **Altium 生态**（DI/OT SB-ZU、Antmicro UltraScale+ Module）用于看电源时序、DDR4 拓扑与 SI 仿真配置；KiCad 10 无 Altium PCB→本地的完整无损路径，按 PDF/截图对照即可。
4. 与 ADRV9009 相关的 RF 布局仍以 ADI FMCOMMS8 / RF-SOM 原理图为准，见 [`../../hardware/imports/adrv9009-zu11eg/README.md`](../../hardware/imports/adrv9009-zu11eg/README.md)。
5. 引用任何一份资料前先确认许可：Apache-2.0 / CC BY / CERN-OHL-W 的义务不同，**AMD 与 ADI 的表单件不得再分发**，本仓只放自己重画的内容。
