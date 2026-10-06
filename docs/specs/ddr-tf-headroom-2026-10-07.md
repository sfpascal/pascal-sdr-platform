# LPDDR4 速率上限与 TF 卡扩展性复核 — 2026-10-07

状态：**结论稿**。不改硬件；LPDDR4 速率是软件参数（PS8 / `psu_init`），可在首板验证后调整。

依据：DS925 v1.23 Table 30（PS DDR Performance）和 Table 45（SD/SDIO Interface）；UG1085 Table 11-1（Boot Modes）；NXS0506 手册 Rev 4.1 Table 4、Table 10 和 §14.1；PS8 实测见 [`firmware/hdl/ps8/`](../../firmware/hdl/ps8/README.md)。

## 1. LPDDR4 能否再提速

### 1.1 上限

| 限制来源 | 上限 |
|---|---|
| 颗粒 `MT53D512M32D2DS-053`（-053 档） | 3733 Mb/s |
| **DS925 Table 30**：LPDDR4，SFVC784，单 rank 封装，-1Q | **2400 Mb/s**（双 rank 封装为 2133） |
| Vivado 2025.2 PS8 | 接受 `LPDDR4_2400` / 1200 MHz（10-07 实测） |

**结论：最高只能到 2400 Mb/s。** 瓶颈在 MPSoC 的 PS DDR 控制器和 PHY，与颗粒无关。DS925 Table 30 中 -1 到 -3 各速度档在 SFVC784 上的 LPDDR4 上限都是 2400，所以换速度档也不能更快。另外，LPDDR4 只支持 32 bit 接口（Table 30 注 5），也没有加宽的办法。

D9WRW 是 2 个 die 组成的单 rank 器件，适用 2400 这一行。将来如果为了扩容换成**双 rank** 颗粒，上限会回到 2133。

### 1.2 带宽账

峰值 = 32 bit × 速率 / 8；有效带宽按约 70% `[估]` 计（LPDDR4 读写切换、刷新、bank 冲突）。

| | 2133 | 2400 |
|---|---|---|
| 峰值 | 8.5 GB/s | 9.6 GB/s |
| 有效（约 70%） | ~6.0 GB/s | ~6.7 GB/s |

| 场景 | DDR 流量 | 2133 占用 | 2400 占用 |
|---|---|---|---|
| 满速 RX 进内存（2 RX @ 245.76 MSPS，16 bit I/Q，写 2.0 GB/s）+ NVMe 排空（读 0.8 GB/s）+ 系统约 0.5 GB/s | ~3.3 GB/s | 55% | 49% |
| 上一行再加 2 TX 从内存回放（假设同为 245.76 MSPS，读 2.0 GB/s） | ~5.3 GB/s | **88%** | 79% |

只收不发时，2133 有足够余量；全双工满速回放加落盘这种最坏情况下，2400 能多出约 12% 的余量。

### 1.3 建议

1. **PCB 按 2400 设计约束**：长度匹配、过孔数、SI 仿真都以 2400（UI 417 ps）为目标。`hardware/si/lpddr4_corner.py` 用的是 3733 的 UI，更严，可以覆盖 2400。
2. **固件首板用 2133**：现有 PS8 配置已 validate；bring-up 时先看 DDR 校准和 memtest 的余量。
3. **验证后改 2400**：只需改 PS8 的 4 个参数（`firmware/hdl/ps8/README.md`），硬件不动。判据：高低温下 DDR 校准通过、`memtester` / 满速 DMA 长时间压测零错误。

## 2. TF（microSD，SD 3.0 UHS-I）是否够用

### 2.1 速率链路

| 环节 | 上限 | 依据 |
|---|---|---|
| PS SD 控制器 | SDR104，200 MHz（约 100 MB/s） | DS925 Table 45 |
| `NXS0506GU` 电平转换器 | SDR104，208 MHz（104 MB/s） | NXS0506 Table 4 |
| PS8 时钟 | SDIO1 参考时钟 200 MHz | 10-07 Vivado |
| microSD 卡本身 | UHS-I 卡持续写入约 30–90 MB/s（V30 到 A2 / V90） | 卡厂规格，`[估]` |

**主要风险在 SDR104 的回环时延。** NXS0506 单向延迟典型 5.4 ns、最大 9.4 ns（VCCA = VCCB = 1.8 V），时钟发出到数据返回要经过两次转换器，约 11–19 ns，相当于 200 MHz 下 2–4 个时钟周期。SDR104 有采样点调谐（CMD19），固定延迟可以被校正；但 DS925 要求输入有效窗口 ≥ 0.5 UI（2.5 ns），转换器延迟随温度漂移会吃掉这部分余量。

- 目标：SDR104（约 100 MB/s）。
- 保底：SDR50（100 MHz，50 MB/s）。如果首板高低温下 SDR104 调谐不稳，可在设备树中去掉 `sd-uhs-sdr104` 降档，硬件不变。
- 布局：NXS0506 §14.1 规定走线 < 8 cm 时无信号完整性劣化。MIO → NXS0506 → 卡座都按短线、50 Ω 布线，保留 0 Ω 串阻。

### 2.2 按用途核对

| 用途 | 需求 | TF 是否够 |
|---|---|---|
| 启动（SD1-LS） | BOOT.BIN 约 20–30 MB `[估]`，ROM 先以 3.3 V 默认 / 高速模式读取 | **够**，约 1–2 s |
| 根文件系统 / 应用 / 配置 / 日志 | 几到几十 GB，随机读写 | **够**；SDXC 最大 2 TB，建议用 A1 / A2 卡 |
| 窄带 IQ 录制（2 通道，16 bit I/Q，每采样 8 B） | 30 MB/s 对应约 3.7 MSPS；90 MB/s 对应约 11 MSPS | **够**：GNSS、窄带通信、频谱监测 |
| 宽带 IQ 录制（≥ 15 MSPS） | ≥ 120 MB/s | **不够**，走 NVMe（Gen2 ×2，约 800 MB/s）或 USB3（约 400 MB/s），见 [`handheld-terminal-min-system.md`](handheld-terminal-min-system.md) §8 |
| 数据离线拷出 | 可插拔 | **够**，TF 的优势 |

### 2.3 已评估、不采用的扩展方案

| 方案 | 结论 | 原因 |
|---|---|---|
| UHS-II / UHS-III TF | 不可行 | PS 的 SD 控制器只支持 SD 3.0（UHS-I），没有 UHS-II PHY |
| microSD Express（走 PCIe） | 不可行 | PS 只有一个 PCIe 控制器，已被 NVMe ×2 占用；空闲的 GTR Lane3 不能再组成第二个 Root Port |
| SDUC（> 2 TB） | 不可行 | 需要 SD 7.0 主机；SD 3.0 主机只到 SDXC（2 TB） |
| 加 eMMC 启动盘 | 不采用 | UG1085 Table 11-1：eMMC 启动只能用 MIO[22:13]，与用户键、I2C0、UART0/1、`PSHOLD` 冲突；只作数据盘时不如 NVMe |
| TF 槽接 SDIO 模块（如 Wi-Fi） | 可行，但不规划 | SD1 本身支持 SDIO；本机无线需求未定 |

### 2.4 结论

**TF 够用，不改硬件。** 它负责启动、系统盘、窄带录制和数据拷出。宽带高速存储由 NVMe 承担，这一分工已在规格书 §8 定下。TF 能继续提升的只有一项：首板实测 SDR104，不稳就降到 SDR50。

## 3. 待办

| 项 | 状态 |
|---|---|
| LPDDR4 PCB 约束按 2400 设定 | 布线时执行 |
| 首板 DDR 余量测试后评估改 2400 | OPEN（首板） |
| SDR104 高低温调谐稳定性 | OPEN（首板），保底 SDR50 |
| 设备树：去掉 `no-1-8-v`、保留 `disable-wp`，按实测决定是否加 `sd-uhs-sdr104` | 软件阶段 |
