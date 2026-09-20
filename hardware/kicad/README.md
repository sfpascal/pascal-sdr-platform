# kicad

计划工程：`pascal-sdr-min/`（尚未建库）。分页与封装约定见 [`docs/specs/minimum-system-hardware-framework.md`](../../docs/specs/minimum-system-hardware-framework.md) 第 12 节。XAZU4EV 数字岛可对照 Trenz TE0820，但 LPDDR4 页必须新画，见 [`docs/specs/te0820-xazu4ev-lpddr4-reference.md`](../../docs/specs/te0820-xazu4ev-lpddr4-reference.md)。第 07/09 页（GTH、9009 数字）对照 [`docs/specs/adrv9009-zu11eg-jesd-reference.md`](../../docs/specs/adrv9009-zu11eg-jesd-reference.md)。

`lib/` 放 MPSoC / ADRV9009 / AD9528 的原理图库与封装，不要把临时焊盘直接铺到板边。

审图与布局调用 Cursor skill `pascal-sdr-pcb`（额外门禁在 `sdr-gates.md`），打样 DFM 对照 [`docs/specs/jlcpcb-hdi-prototype-process.md`](../../docs/specs/jlcpcb-hdi-prototype-process.md)。不要对 JESD / LPDDR4 / RF 把自动布线当完成。