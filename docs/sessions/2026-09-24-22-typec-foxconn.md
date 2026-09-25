# 2026-09-24 — 富士康 Type-C 座选型

**目标：** 在 FIT 官网 ZC3206 目录中按「加厚可靠、插拔稳定」锁定 Type-C 母座订货号。

## 决策

- **锁 `UT12113-1250C-7H` ×2**（C1/C2 同料）
- 官网：USB4 母座，R/A Dual SMT，C/H 2.50 mm，本体 8.8×9.45×4.22 mm，5 A / 48 V，1 万次，TID 6141，插拔 5–20 / 8–20 N
- 目录里标 USB 3.1 Gen1 的 `UT12123-3030F` / `10309` 是 IPX8 超薄沉板（C/H 0.25/0.37），不满足加厚
- USB 2.0 座否决（无 SS）
- USB4 母座向下兼容本板 USB 3.1 Gen1 5 Gb/s + PD
- 同族矮一档备选：`1230H`（2.25）→ `1160E`（1.60）；封装不同
- SPEC/DRAWING 需官网登录，封装未冻；LCSC 未见 `1250C`

## 文件

- 选型：`docs/specs/typec-foxconn-ut12113-2026-09-24.md`
- 回写 handheld §4.1 / §11 / §13、就绪度、bom-audit、current-bom、CATALOG、specs README

## 未决

向 FIT 要 DRAWING/3D 再建 KiCad 封装；壳体开口按 C/H 2.50；原理图全面开画仍 BLOCKED（OCXO、电流预算、壳体射频口）。
