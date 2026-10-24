# 锁料豁免草案：D9WRW / SGM3833B（2026-10-23）

> 状态：**本批已接受（供应冻结）** — 见 [`supply-freeze-confirmation-2026-10-23.md`](supply-freeze-confirmation-2026-10-23.md)（2026-10-23 Fei）。**不得**把 lifecycle 改成伪 Active/PASS；量产替代仍按 §3，但**不再**作供应门阻塞。  
> 依据：circuit-review F08；冻结表「锁料豁免」；[`amoled-power-sgm3833-2026-09-25.md`](amoled-power-sgm3833-2026-09-25.md)；unlocked-items EOL 表。

## 1. 对象

| MPN | 生命周期 | 本板角色 | 本批策略 |
|---|---|---|---|
| `MT53D512M32D2DS-053 AUT:D`（D9WRW） | **EOL** | LPDDR4 ×32 | **客供 / 手头料**；仅本批 |
| `SGM3833BYTQ16G/TR` | **NRND** | AMOLED 偏压 | **客供 / 手头料**；关注 SGM3851A 等替代路线图 |

## 2. 豁免条款（建议签字文）

1. 承认生命周期风险 **不等于** 本批已证明电气缺陷；本批允许装手头料。  
2. `sourcing_lock` 保持 **USER_REVIEW**，禁止 normalize 为 PASS。  
3. 量产 / 下一版必须：替代料评估门禁（容量/时序/封装/SWIRE 兼容）或正式 LTB 采购证明。  
4. 失效分析若指向 EOL/NRND 独有工艺问题，不追溯为「审计漏检伪 PASS」。

## 3. 替代路线图（非本批阻塞）

- DRAM：跟踪 Micron 推荐迁移料 + UG583 x32 拓扑复审。  
- AMOLED：`SGM3851A`（或当时 Active 替代）原理图差异表 + 屏厂电压窗。

## 4. 签字

- [x] Fei 同意本批豁免（日期：**2026-10-23**；路径=供应冻结确认，不再单独催签）  
- [ ] 或指定立即启动替代（写 MPN：__________）（非本批阻塞；本阶段不评估供应）

## 5. 供应门（2026-10-23）

供应维度已由 [`supply-freeze-confirmation-2026-10-23.md`](supply-freeze-confirmation-2026-10-23.md) **永久关闭**。本文保留替代路线图备忘；**禁止**再开 EOL/AVL/买家评估任务。
