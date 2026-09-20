# 2026-09-17 库存 BOM 抽入最小系统

- 日期：2026-09-17
- 目标：把 `docs/specs/current_bom.xlsx` 作为后续周边来源，映射进最小系统。

## 决策

库存当货架、不当贴片 BOM。采用：ADRV9009、AD9528、ADP5056、LP87525、LTM/TPSM 核电、MAX8902B、33.333 MHz、DC 座、FTSH/JTAG、电容电感。禁用：AD936、SI5345 当 SYSREF、LPDDR2/DDR3、ZU15EG。外购：XAZU3TEG-SFVD784、D9WQZ、122.88 VCXO、RGMII PHY、巴伦。

## 改动文件

- 新增 `docs/specs/current-bom-min-system-map.md`
- `docs/specs/minimum-system-hardware-framework.md` 电源树/外设/连接器按库存料号
- `docs/specs/README.md`、`hardware/README.md`

## 下一步

按外购缺口下单；原理图 01/02 页按 LP87525+ADP5056+MAX8902B 画。
