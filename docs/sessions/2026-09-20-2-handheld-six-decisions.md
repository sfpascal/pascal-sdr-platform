# 2026-09-20 手持终端六项定案落地

- 日期：2026-09-20
- 标题：外部电源 / 实验室环境 / MIPI / 天线外接 / u-blox RTK / 不做 Wi-Fi
- 目标：把用户六项产品定案写入 `docs/specs/handheld-terminal-min-system.md`，并重算 MIO、板框、验证与未决表。

## 决策与约束

1. **功耗**：路线 A —— 外部电源（USB-C PD）受电，本版不做电池；连带允许 AD9545 系统时钟优先选 **OCXO**。
2. **使用环境**：实验室或空旷实验场地；IP / 声噪 / 销售合规暂不限制。
3. **显示**：定 **MIPI DSI 1 lane**（PL + 1.2 V HP bank），QSPI 路线作废。
4. **天线**：主射频 + GNSS **全部外接**；板上取消天线净空区；布局第一优先级改为壳体射频口 + 板上座子。
5. **GNSS**：品牌 **u-blox**，要求 **cm/mm 级 RTK**；RTCM 改正经 **USB-C 上位机 → PS UART → 模组**。
6. **Wi-Fi**：**确认不做**；数据与控制统一走 USB-C + 上位机；消除 Wi-Fi TX→宽带 RX 共存风险，释放 8 根 MIO。

## 文件变更

- `docs/specs/handheld-terminal-min-system.md`
  - §1.1 / §1.2 / §1.3、§2、§3.3 MIO 重算（约 64/78）
  - §4.8 MIPI、§4.15 不做 Wi-Fi、§4.16 RTK/RTCM、§4.16.1 优先 OCXO
  - §5 电源树去掉 Wi-Fi；§6 固件契约；§7 验证项去 Wi-Fi 共存、加 RTK
  - §9 布局优先级修订；射频座改为 **8 × MHF4L**（含 GNSS）
  - §11 选型、§12 合规、§13 已决/未决、§14 板框下调为约 **160 × 70 mm**、§15 覆盖表
- `docs/sessions/2026-09-20-2-handheld-six-decisions.md`（本文件）

## 未决 / 下一步

1. 明确 holdover 时长与允许漂移 → 锁 OCXO 档次
2. `$qualify-pcba-sourcing` 筛 u-blox RTK 具体 MPN
3. 壳体射频口位置（主射频 / GNSS / 铷钟）与 `enclosure/` 对齐
4. 主射频外接天线按封面频段选型
5. holdover / MPN / 壳体口位定后，再开原理图 03 页以后与布局
