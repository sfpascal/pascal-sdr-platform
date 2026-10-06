# 2026-10-07-5 LPDDR4 速率上限与 TF 扩展性复核

- 日期：2026-10-07
- 会话：LPDDR4 能否再提速；TF（SD 3.0）从扩展性角度是否够用
- 目标：用 DS925 / UG1085 / NXS0506 手册给出可追溯结论，必要时调整设计。

## 决策与约束

1. **LPDDR4 上限 2400 Mb/s**：DS925 Table 30 规定 SFVC784 单 rank LPDDR4 在各速度档都是 2400；双 rank 为 2133。颗粒 -053 能跑 3733，但用不满。LPDDR4 只支持 32 bit。
2. **PCB 按 2400 设计约束，首板固件用 2133**，验证余量后再改 2400，只改软件参数。只收不发时，2133 的 DDR 占用约 55%；全双工满速回放加落盘时约 88%，2400 可降到约 79%。
3. **TF 够用，不改硬件**。控制器（DS925 Table 45）和 NXS0506 都支持 SDR104（约 100 MB/s）。风险在转换器回环延迟约 11–19 ns 及其温漂，保底降到 SDR50（50 MB/s）。TF 负责启动、系统、窄带录制（2 通道 16 bit 时约 4–11 MSPS）和数据拷出；宽带走 NVMe。
4. 不采用的扩展方案：
   - UHS-II：控制器只支持 SD 3.0。
   - microSD Express：唯一的 PCIe 控制器已给 NVMe。
   - SDUC：需要 SD 7.0 主机。
   - eMMC 启动：UG1085 规定只能用 MIO[22:13]，与现有分配冲突。

## 文件

- 新增 `docs/specs/ddr-tf-headroom-2026-10-07.md`
- 修改 `docs/specs/te0820-xazu4ev-lpddr4-reference.md`（速率写死为上限 2400）、`docs/specs/README.md`、`docs/CATALOG.md`
- 新增本会话记录

## 待办

- 布线：LPDDR4 约束按 2400。
- 首板：DDR 高低温余量测试后评估改 2400；SDR104 调谐稳定性测试，不稳就降 SDR50。
