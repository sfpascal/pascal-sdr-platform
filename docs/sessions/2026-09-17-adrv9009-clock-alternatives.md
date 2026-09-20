# 2026-09-17 ADRV9009 时钟芯片替代评估

- 日期：2026-09-17
- 目标：判断除 AD9528 外是否有更合适的板级时钟。

## 决策

单片 ADRV9009 第一版继续用 AD9528。HMC7044 抖动更好、电平更全，适合多片同步或同板 GSPS 转换器，不作为当前默认。LTC6952 停产在即；AD9545 不能当 DEV_CLK/SYSREF 源头。

## 改动文件

- 新增 `docs/specs/adrv9009-clock-chip-selection.md`
- `docs/specs/ad9528-vs-ad9250.md`、`docs/datasheet/ADRV9009/README.md` 增加交叉引用

## 下一步

原理图按 AD9528 + 122.88 MHz VCXO，至少四路：9009 DEV_CLK/SYSREF、FPGA GTH/SYSREF。
