# 环境审计（本机）

- 日期：2026-09-16
- 机器：Windows 11（Build 22621），Intel i7-1185G7（4C/8T），内存 31.7 GB
- 磁盘：C: 约 29.5 GB 空闲 / 300 GB；D: 约 53.7 GB 空闲 / 654 GB

## 预装三项：满足目标器件开发

| 工具 | 实测 | 结论 |
|------|------|------|
| Vivado 2025.2 | `D:\AMDDesignTools\2025.2\Vivado`，器件表含 `azynquplus` → **xazu2eg / xazu3eg**（sbva484 / sfva625 / sfvc784） | 满足 PL / 仿真（xsim） |
| Vitis 2025.2.0 | `D:\AMDDesignTools\2025.2\Vitis`（build 2025.2.0-6295257-666），含 `aarch64-none-elf-gcc`、`aarch64-linux-gnu-gcc`、Cortex-R5 工具链 | 满足 PS 裸机 / 用户态交叉编译 |
| SolidWorks 2019 SP04 | `D:\Program Files\SOLIDWORKS Corp\SOLIDWORKS\SLDWORKS.exe`，文件版本 27.4.0.0072；MCP 连接成功（27.4.0） | 满足结构件 |
| KiCad 10.0 | `D:\Program Files\KiCad\10.0`，产品版本 10.0.0（安装包 10.0.0-1），含符号/封装/3D | 满足电路 |

另已安装：Git 2.52.0、Git LFS 3.7.1、DocNav 2025.2、Model Composer、Xilinx 线缆驱动、Digilent Software 1.5.8、SolidWorks Simulation / Electrical / PCB / Flow Simulation、3ds Max 2027、SketchUp 2026、Python 3.14.3、Node 24.14.1、GitHub CLI。许可证文件存在于 `D:\AMDDesignTools\lic`（未读取内容、不入库）。

## 缺口（建议补齐后才算全栈闭环）

**必须（否则无法做 Linux BSP / ADRV9009 参考流程）**

1. **WSL2 + Ubuntu 22.04 或 24.04**：当前 WSL 无发行版。PetaLinux 2025.2（须与 Vivado 同年）和 ADI `linux` / `meta-adi` 只能在 Linux 上构建。
2. **PetaLinux 2025.2**（装在 WSL 或独立 Linux 主机）：Windows 上的 Vitis 不能替代完整 Linux 镜像构建。
3. **ADI ADRV9009 工具与源码**：未发现 Analog Devices 安装目录、TES、IIO Oscilloscope、`libiio` / `iio_info`。需要：
   - Transceiver Evaluation Software（TES）或 ACE 中对应 ADRV9009 支持
   - libiio + IIO Oscilloscope（主机调试）
   - `analogdevicesinc/hdl`（与 2025.2 兼容的分支，**ADI 官方 HDL 往往滞后 Vivado，需单独验证**）
4. **磁盘空间**：C: 仅约 30 GB 空闲，D: 约 54 GB 空闲。UltraScale+ 综合/实现很容易占满。工程与 `TEMP`/`TMP` 应放到 D:，并至少再腾出 100 GB 级空间。
5. **把 `python` 从 Hermes venv 挪开**：当前 PATH 上的 `python` 指向 `hermes-agent\venv`（3.11），系统可用的是 **Python 3.14.3**。脚本应使用 `py -3.14` 或绝对路径，避免误用代理虚拟环境。

**强烈建议**

| 项目 | 原因 |
|------|------|
| CMake + Ninja | 主机侧 SDK / libiio 示例构建；PATH 上没有 cmake/gcc/make |
| 串口终端（PuTTY / Tera Term / MobaXterm） | Zynq UART 调试，当前未发现 |
| 官方 Python 加入用户 PATH 的优先级高于 venv | 减少脚本跑错解释器 |
| 将 Vivado 工程目录固定在 D: | 避免 C: 写满导致综合中断 |
| JTAG 硬件实测 | 驱动已装（Digilent + Xilinx cable），本次未插板，PnP 列表为空 |

**可选**

| 项目 | 原因 |
|------|------|
| MATLAB + Communications / DSP | 滤波器、ADRV9009 配置与仿真；本机未装完整 MATLAB。**MATLAB Runtime 9.7 + TES + Configuration Wizard 已可用**，见 [talise-config-wizard-mcr-2026-09-18.md](talise-config-wizard-mcr-2026-09-18.md)、[tes-4lane-link-bringup.md](tes-4lane-link-bringup.md) |
| Docker | 可复现的 SDK / CI 构建 |
| Visual Studio Build Tools | 仅当要在 Windows 上编译原生主机库；Vitis 已自带交叉编译器 |
| KiCad 与 SolidWorks 的 STEP 协同流程 | 结构–PCB 干涉检查 |

## 机器能力备注

i7-1185G7 + 32 GB 内存可以跑 xazu2/3eg，但综合会偏慢；建议 Vivado 并行作业数不要超过 4–6。车规 XA 器件在 Vivado ML 中随生产器件提供，2025.2 器件表已包含目标型号。是否具备对应 **license feature** 需在 Vivado License Manager 中确认（本次未启动 GUI、未解析 `.lic`）。
