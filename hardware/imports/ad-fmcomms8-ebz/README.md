# AD-FMCOMMS8-EBZ（导入源）

双 ADRV9009 FMC 射频子卡。与 ADRV9009-ZU11EG RF-SOM + ADRV2CRR-FMC 同属 ADI 多通道原型系统；对本项目价值是 **9009 RF 走线 / 匹配 / 去耦** 参考（非 ZU + 9009 单板）。

版权属 Analog Devices, Inc.。

入口：

- Wiki：[AD-FMCOMMS8-EBZ](https://wiki.analog.com/resources/eval/user-guides/ad-fmcomms8-ebz)（现重定向到 developer.analog.com）
- 产品页：[EVAL-AD-FMCOMMS8-EBZ](https://www.analog.com/en/resources/evaluation-hardware-and-software/evaluation-boards-kits/eval-ad-fmcomms8-ebz.html)
- 设计包：`ad-fmcomms8-ebz-designsupport.zip`（约 15 MB；宣称含 Schematic / PCB Layout / BOM / Allegro）

## 本目录已拉（匿名/Wiki）

| 文件 | 字节 | 说明 |
|------|------|------|
| `02_057106a_top.pdf` | 290 053 | Wiki 原理图 PDF |
| `08_057106a.zip` | 9 877 | Wiki；内含 `08_057106a.stp` |

## PCB 原始文件 / 光绘 — 能否下？

| 资料 | 状态 |
|------|------|
| Allegro / Gerber / Layout（`designsupport.zip`） | **有，但需 ADI 安全下载表单**（`form.analog.com/.../cftlsecuredownload.aspx`）。curl 匿名直链会挂起/0 B；浏览器打开会被重定向到必填 First/Last/Email/Company 等字段后才能下。 |
| Wiki 单独 Gerber / `08_*_BRD` / `09_*` artwork zip | **404**（无镜像） |
| GitHub 镜像 | **无** 完整 designsupport 仓库（仅无关测试脚本） |

**操作建议：** 本机浏览器打开上述 ZIP 直链 → 填 ADI Downloads Form → 把包放到本目录 → 解压后应有 Allegro 工程与 layout。本代理不能代填个人/公司信息完成该门禁下载。

单片 FMC（`ADRV9009-W/PCBZ`）的芯片级设计包通常走 [Integrated RF Agile Transceiver Design Resources](https://www.analog.com/en/design-center/landing-pages/001/integrated-rf-agile-transceiver-design-resources.html) / myAnalog，同样非匿名。
