# 2026-09-25 — 各轨最坏电流预算

**目标：** 逐轨汇总手册最坏电流，得出 PMIC 通道占用、LDO 颗数、预轨电压与 PD 三档功率；手册按器件入库。

## 决策与发现

- 15 V 档全功能稳态最坏 ≈ 32 W，NVMe 峰值 ≈ 39 W，< 45 W 合约；9 V 档射频必须关；12 V 档限 NVMe。
- `NCV59748` 是双轨 LDO（VIN 0.8–5.5 V + VBIAS，压差 60 mV）。现「5 V → LDO」方案 LDO 合计烧 4–4.6 W；建议 `TPS62913` #1/#2 改出 **2.1 V / 3.6 V 预轨**，LDO 热降到 ≈ 0.55 W，`NCV59748` 定 ×6。`USER_REVIEW`。
- `AD9545` 核电 1.8 V（IVDD max 430 mA）；XOA 直通路径必须交流耦合、≤ 1.2 V 瞬时、推荐 0.8 V p-p → 3.3 V CMOS 需 ≈ 4:1 衰减（实贴）。
- `TPS62916` 15 V→1.3 V 禁 2.2 MHz（t<sub>ON</sub> 39 ns vs min 35 ns），锁 1 MHz。
- `LP87524-Q1` 四路单相各 4 A；VCCINT 估 3.0 A `[XPE]`，> 3.4 A 则换 `LP87523-Q1`。
- **更正**：`PS_MGTRAVTT` 为 1.8 V（DS925 Table 2），`mpsoc-te0820` 页第 5 颗 `TPS82085` 「1.2 V → PS_MGTRAVTT」错误；`VCC_PSPLL` 1.2 V 需新增小 LDO。
- M.2 NVMe 峰值 2.5–2.8 A 不能挂 SW4（2 A）或 5V_DIG（SW1 将超 4 A）→ 第 3 颗 `TPS62913` @3.3 V 专供 M.2 + TF（案 A）。
- 屏：IOVCC 1.8V_DIG、VCI 直接 3.3 V、ELVDD/ELVSS 由 SWIRE 电源 IC 产生（待选）。
- 仓库原 LPDDR4「手册」是分销商 3 页摘要且标 Obsolete；真手册入库 `D9WRW/`，`AUT:D` 生命周期待核。
- MPSoC 各轨为估值，冻结前必须跑 XPE。

## 文件

- 新建 `docs/specs/power-budget-2026-09-25.md`
- 新建 `docs/datasheet/{AD9545,LP87524-Q1,TPS82085,TPS62913,TPS62916-Q1,NCV59748,TPS25730,ADS7953-Q1,USB3320,HD3SS3212,ISM330DHCX,SHT40,TMP1075,ZED-F9P,MT25QU01G,D9WRW}/` 与 `MPSOC/ds925-zynq-ultrascale-plus.pdf`
- 改 `mpsoc-te0820-tps82085-2026-09-24.md`、`rf-clk-buck-vcxo-2026-09-24.md` 顶部更正框；`power-architecture-2026-09-22.md` §9 第 3/4 项
- 改 `docs/datasheet/README.md`、`docs/CATALOG.md`、`docs/specs/README.md`

## 未决 / 下一步

1. XPE 复核 MPSoC 六轨；2. 用户裁定预轨方案与 M.2 案 A/B/C；3. 锁 AMOLED 电源 IC、F9P 3.0 V LDO、RTC LDO、`VCC_PSPLL` 1.2 V LDO 型号；4. 补 A0145 VCXO、9FGV0241 电流；5. 核 D9WRW `AUT:D` 生命周期。
