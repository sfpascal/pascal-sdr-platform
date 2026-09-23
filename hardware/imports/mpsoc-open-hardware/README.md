# MPSoC 开源硬件参考（本地镜像）

Zynq UltraScale+ MPSoC 的第三方开源板级设计，**只作对照**，不改画、不进产品 BOM。索引与许可说明见 [`docs/specs/mpsoc-open-hardware-references.md`](../../../docs/specs/mpsoc-open-hardware-references.md)。

本目录**只有 PDF（原理图 / 装配图 / 机械图，走 LFS）与 antmicro 两个工程的 `LICENSE` 入库**；压缩包、EDA 源文件与软件树约 0.9 GB，**不入 git**（见同级 `.gitignore`），且各自有上游仓库，需要时按下表重新拉取。PDF 的许可以下表「许可」列为准。

## 已下载（2026-09-21）

| 目录 | 板 / MPSoC | 源文件 | 许可 | 上游 |
|------|------------|--------|------|------|
| `apollo-lhc-apollosm-hw/` | Apollo SM，ATCA 载板，Mercury+ XU8（XCZU7EV） | **KiCad**（27 `.kicad_sch` + `carrier.kicad_pcb`）+ **61 个 `.gbr` 光绘** + BOM + STEP | 仓内未带 LICENSE，用前确认（BU EDF） | <https://gitlab.com/apollo-lhc/hardware/apollosm-hw> |
| `antmicro-kria-k26-devboard/` | Kria K26 SoM 基板 | **KiCad 7**（19 `.kicad_sch` + 1 `.kicad_pcb` + 96 `.kicad_mod` + STEP） | Apache-2.0 | <https://github.com/antmicro/kria-k26-devboard> |
| `antmicro-ultrascale-plus-processing-module/` | Mercury+ XU1（ZU+）载板 | **Altium**（9 `.SchDoc` + `PCB.PcbDoc` + 库）+ 原理图 PDF/BOM | Apache-2.0 | <https://github.com/antmicro/ultrascale-plus-processing-module> |
| `ohwr-diot-sb-zu-v2.0/` | CERN DI/OT ZU+ 系统板（PS/PL 双 DDR4 + White Rabbit） | **Altium**（29 `.SchDoc` + `DIOT_System_Board.PcbDoc`）+ manufacturing + SIM | 硬件 CERN-OHL-W（仓内另带 GPL/MIT 供 gw/sw） | <https://gitlab.com/ohwr/project/diot-sb-zu>（tag `v2.0`） |
| `circuitvalley-ultrazed_base_boards/` | UltraZed（ZU3EG）PCIe 载板 | **Altium**（26 `.SchDoc` + 2 `.PcbDoc`）+ `PCB_Gerber/*.zip` | CC BY 4.0 | <https://github.com/circuitvalley/ultrazed_base_boards> |
| `remidebord-ultra96v2-design/` | Ultra96-V2 | **无 PCB**，仅 `.xsa` + 图片 | 无 | <https://github.com/remidebord/ultra96v2-design> |

## 未能下载

| 项目 | 原因 |
|------|------|
| OpenAVSwitch（TE0807 KiCad 载板） | 上游仓库已 **404**（删除或转私有） |
| OHWR ZU-SoM | GitLab 仓只有 `README.md`；模块为商用件，设计文件不在公开仓 |
| AMD ZCU102/104/106 Allegro + Gerber | 直链 301 跳 `account.amd.com` 登录 + design-license 表单 |
| AMD Kria KV260/KR260/KD240 载板源 | 产品页表单 |
| ADI AD-FMCOMMS8-EBZ designsupport | ADI Downloads 表单（见 `../ad-fmcomms8-ebz/README.md`） |

## 重新拉取

```powershell
# GitHub
curl.exe -L -o <name>.zip https://codeload.github.com/<owner>/<repo>/zip/HEAD
# GitLab（含 OHWR）
curl.exe -L -o <name>.zip "https://gitlab.com/api/v4/projects/<url-encoded-path>/repository/archive.zip?sha=<ref>"
```
