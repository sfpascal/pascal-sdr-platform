# 2026-09-23 — Micron D9WRW IBIS 下载入口

**目标：** 给用户可用的 Micron LPDDR4 IBIS 登录下载链接（本机无法代登）。

## 结论

- Micron 站点上独立「Simulation models」页（`…/simulation-models`）目前 **404**；模型挂在料号详情页 **Documents → Sim Model**，需登录后才完整显示。
- DigiKey 论坛确认代理**拿不到** Micron LPDDR4 IBIS，只能走 Micron 账号或 `DRAMSUPPORT@micron.com`。

## 提供的链接

- 本板：`MT53D512M32D2DS-053 AUT:D` 详情页  
  https://www.micron.com/products/memory/lpddr-components/lpddr4/part-catalog/part-detail/mt53d512m32d2ds-053-aut-d
- 同 die AIT 对照页、`my.micron.com` 同路径、支持邮箱见 `hardware/si/README.md`

## 文件

- 更新：`hardware/si/README.md`（缺口表改为可点链接 + 核对要点）

## 下一步

- 用户登录下载 IBIS（Die Rev D / 200-ball），放到 `D:\sim\models\micron_d9wrw\`
- 到位后做 LPDDR4 34 / 44 Ω 角点仿真
