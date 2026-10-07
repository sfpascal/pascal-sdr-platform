# Nexperia NXS0506 SD 3.0 电平转换器

| 文件 | 内容 |
|------|------|
| `NXS0506-2933463.pdf` | 规格书 Rev 4.1（2024-07-31）：引脚 Table 3（WLCSP16 / XQFN16 两列）、自动使能、延时、SOT1161-1（XQFN16）外形 p16 |
| `SOT1161-1.pdf` | Nexperia 封装资料 SOT1161-1（2022-06-15）：外形 + **回流焊盘图 Fig 2**（`pascal:Nexperia_SOT1161-1_XQFN-16_1.8x2.6mm_P0.4mm` 的依据） |
| `AN90037.pdf` | 应用笔记《NXS0506 SD-card voltage level translator》：VCCA / VCCB / VSD 三轨说明 |

- 来源：Nexperia 官网（AN90037 为 2026-10-06 用户手动下载；规格书 Rev 4.1 与 SOT1161-1 为 2026-10-08 下载；版权归 Nexperia）。
- 10-08 纠错：此前入库的 `NXS0506-2933463.pdf` 实际是 Rev 2（2022-03），只含 WLCSP 的 `NXS0506UP`，`GU` 型号要到 Rev 3 才加入；已替换为 Rev 4.1。
- 本板锁定 `NXS0506GU`（XQFN16 0.4 mm，1.8×2.6 mm，−40~85 °C）。
- 评估见 `docs/specs/sd-levelshift-gbe-2026-10-06.md`。
