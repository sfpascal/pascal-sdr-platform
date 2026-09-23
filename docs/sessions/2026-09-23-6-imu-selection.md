# 2026-09-23 — IMU 选型：ISM330DHCX

**目标：** 加速度计不用库存，重新选择，要求 6 轴或 9 轴。

## 定案

- **6 轴 IMU：ST `ISM330DHCXTR`**（工业级，LGA-14L 2.5×3×0.86 mm）
  - 加速度计噪声 **60 µg/√Hz typ**（100 max）、陀螺 5 mdps/√Hz
  - ODR 最高 **6667 Hz**、FIFO **9 KB**、VDD 1.71–3.6 V / VDDIO 1.62–3.6 V、−40~+105 °C
  - I²C 0x6A/0x6B 或 SPI 10 MHz；带传感器 hub、MLC、FSM
  - ST 官网 Active，$6.01 @500
- **9 轴扩展：ST `LIS2MDLTR`** 磁力计（LGA-12 2×2，1.71–3.6 V，默认 0x1E），挂 ISM330DHCX 的传感器 hub 辅助 I²C，**首版留焊盘 DNP**
- **接口：SPI → PL**（AXI Quad SPI，6 根 PL I/O，**0 MIO**）

## 关键理由

1. **需要几 kHz 的 ODR**：风扇叶片通过频率在 1–2 kHz 量级，6.667 kHz ODR 的奈奎斯特 3.3 kHz 能覆盖。
2. **FIFO 深度是决定项**：ISM330DHCX 9 KB，仅开加速度计时约存 0.2 s；TDK `IIM-42652` / `ICM-42688-P` 只有 2 KB。
3. **单片 9 轴全部否决**：`ICM-20948` 已 EOL（PCN-000570，最后下单 2026-04-15 已过，最后发货 2026-10-30）；`LSM9DS1` 已停产；`BMX160` 渠道状态不明。ST 与 TDK 官方都推荐"6 轴 + 分立磁力计"。
4. **本机不需要磁力计**：板上风扇、功率电感、OCXO 加热、屏蔽罩钢材都会把读数污染成干扰，实验室仪器也不需要航向——所以 6 轴锁定，9 轴只留焊盘。
5. **不走共享 I²C**：仅加速度计 6.667 kHz 时约 47 kB/s，加上 I²C 每字节 ACK 与寻址开销后**超过 400 kbit/s**，还会挤掉温感和 AD9545 的访问。
6. **走 PL 而不是 PS SPI**：MIO 只剩 7 根。判据与温感相同——"PL 未加载时这个功能是否必须工作"：超温保护必须（→ MIO），振动记录不必（→ PL）。
7. PL 侧顺带获得**时间戳能力**：FIFO 水位中断由 PL 里与 AD9545 时基同源的计数器打时间戳，直接对齐射频采集时间轴。

## 否决的 6 轴候选

`IIM-42652`（FIFO 2 KB；但**支持外部时钟输入**，留作备选——若需亚毫秒级时间对齐可换它）、`ICM-42688-P`（消费级、FIFO 2 KB）、`ASM330LHH`（**VDD 最低 2.0 V，不能挂 1.8 V 轨**）、`ADXL355`（只有 3 轴）。

## 文件创建 / 变更

- 新增：`docs/specs/imu-selection-2026-09-23.md`
- 更新：`docs/specs/handheld-terminal-min-system.md`（§3.3 MIO 表 IMU 行；§11 新增 18c；§13 已决表新增 IMU 行）
- 更新：`docs/specs/power-architecture-2026-09-22.md`（§5 MIO 表、§7 传感器表与说明）
- 更新：`docs/specs/current-bom-min-system-map.md`（库存 MPU 系列降为台架对照；§5.6 外购；§6.5 闭合）
- 更新：`docs/specs/bom-audit-2026-09-23.md`（§3.1 第 8 项闭合）
- 更新：`docs/specs/sensor-selection-2026-09-23.md`（待确认第 4 项闭合）
- 更新：`docs/specs/README.md`

## 待确认

Linux `st_lsm6dsx` 驱动对 ISM330DHCX 的内核版本与 PetaLinux 2025.2 是否包含；传感器 hub 挂 LIS2MDL 的配置流程写进固件契约；库存与价格（按此前要求未查嘉立创）。
