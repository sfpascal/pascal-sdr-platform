# Nexperia PMEG4030ER 40 V / 3 A 肖特基（CFP3 / SOD-123W）

| 文件 | 内容 |
|------|------|
| `PMEG4030ER.pdf` | 2023-01-23 产品手册：V<sub>R</sub> 40 V、I<sub>F(AV)</sub> 3 A、V<sub>F</sub> 540 mV max @ 3 A、I<sub>FSM</sub> 50 A（8.3 ms）；Table 2 脚 1 = K（标记条）、脚 2 = A |

- 来源：<https://assets.nexperia.com/documents/data-sheet/PMEG4030ER.pdf>（2026-10-10 下载，版权归 Nexperia）。
- 用途：Type-C VBUS 对地肖特基 D0103 / D0104 及 SYS DNP 位 D0116（10-10 由 `SS34` SMA 改），见 `docs/specs/compact-parts-eval-2026-10-10.md` §7。
- 封装：KiCad 自带 `Diode_SMD:Nexperia_CFP3_SOD-123W` 与 3D；脚序与 `Device:D_Schottky`（1 K / 2 A）一致。
