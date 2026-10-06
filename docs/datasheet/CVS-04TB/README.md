# Nidec CVS 系列拨码开关

| 文件 | 内容 |
|------|------|
| `nidec-cvs.pdf` | Nidec Components CVS 系列 1 mm 节距贴片滑动拨码目录（4 页）：料号编码、电气/机械/环境参数、外形、推荐 PCB 焊盘（p3）、卷带规格 |

- 来源：<https://www.nidec-components.com/e/catalog/switch/cvs.pdf>（2026-10-06 下载）。版权归 Nidec Components Corporation。
- 本板用 `CVS-04TB`（4 位，2000 片/卷）作 `PS_MODE[3:0]` 启动模式拨码；500 片/卷为 `CVS-04TB-1`。
- KiCad 封装：`pascal:SW_DIP_SPSTx04_Nidec_CVS-04TB_5.0x6.1mm_P1.0mm`（按 p3 CVS-04B 推荐焊盘）。
- 评估见 `docs/specs/boot-mode-bank503-2026-10-06.md`。
