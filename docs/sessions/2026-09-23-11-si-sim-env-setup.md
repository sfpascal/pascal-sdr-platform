# 2026-09-23 — 在 D: 盘搭建 SI 仿真环境

**目标：** 按上一轮评估，在 `D:\sim\` 搭建免费 SI 工具链并逐项自检。

## 结果：全部组件自检通过

| 组件 | 版本 | 自检 |
|---|---|---|
| 主环境 `D:\sim\venv` | Python 3.12.13（uv 管理） | — |
| ngspice（KiCad 10 自带 `ngspice.dll`） | **ngspice-46** | RC 瞬态 τ = 1.001 ps（理论 1.000 ps）✅ |
| scikit-rf | 2.0.1 | 读入 ADRV9009 serializer 封装 16 端口 s16p（DC–32 GHz）✅ |
| ADRV9009 AMI DLL | tgen3v1_tx_64 / rgen0v1_64 | 均可加载，导出 `AMI_Init/GetWave/Close` ✅ |
| pyibis-ami | 9.3.0 | 解析 .ami（TX 14 / RX 16 个模型参数）；**实际调用 TX `AMI_Init` @9.8304 Gb/s 得到冲激响应** ✅ |
| Zynq US+ IBIS | Vivado 2025.2 `zynquplus.ibs` | 5 个 PS LPDDR4 缓冲器模型齐全 ✅ |
| PyBERT | **PipBERT 11.0.0**（David Banas） | 可导入 ✅ |
| openEMS 环境 `D:\sim\venv-ems` | Python 3.11 + openEMS 0.0.36 / CSXCAD 0.6.3 | 开路集总端口 \|S11\| ≈ 0 dB ✅，引擎 ≈73 MCells/s |

D:\sim 共约 3.4 GB（其中 uv 缓存 1.8 GB 可删）。

## 过程中踩到并处理的问题

1. **系统只有 Python 3.14**，PyBERT 依赖的 Traits/Chaco/Enable 与 openEMS wheel 均不支持 → 用 `uv` 在 `D:\sim\tools\python\` 装独立 CPython 3.12 与 3.11，不动系统环境。
2. **PyPI 上的 `pybert` 是无关包**：首次 `pip install pybert` 装到了 `pybert 0.0.2`（guofei9987 的中文 NLP BERT 训练代码）。发现版本号异常后核查元数据确认，已卸载；真正的 PyBERT 包名是 **`PipBERT`**。已写入 `hardware/si/README.md` 警示。
3. **PyPI 官方源下载 PySide6 卡死**（约 0.7 MB/s 后停滞，uv 进程 CPU 不再增长）→ 杀掉后改用清华镜像 + `UV_HTTP_TIMEOUT=120`，3 分钟装完。
4. **SourceForge 对命令行下载返回 403**（Cloudflare 拦截，响应体为 "no"）→ 不装独立 ngspice，改用 KiCad 自带的 `ngspice.dll`，写了最小 ctypes 封装 `hardware/si/ngspice_shared.py`。
5. **openEMS 官方 wheel 只有 cp310/cp311** → 单独建 3.11 环境 + `D:\sim\ems.cmd` 包装器设置 DLL 路径。
6. openEMS 冒烟测试初版预期写错（把孤立集总端口当成匹配负载），实际它看到的是开路、全反射 \|S11\| ≈ 0 dB，物理正确；已改正预期。

## 文件

- 新增：`hardware/si/README.md`（布局、用法、重建步骤、缺口）
- 新增：`hardware/si/ngspice_shared.py`（KiCad ngspice.dll 的 ctypes 封装）
- 新增：`hardware/si/check_env.py`（主环境 7 项自检）
- 新增：`hardware/si/check_openems.py`（openEMS 自检）
- 本机（不入库）：`D:\sim\` 全部内容、`D:\sim\ems.cmd`

## 缺口 / 下一步

- **Micron D9WRW IBIS**：需用户登录 Micron 官网下载，放 `D:\sim\models\micron_d9wrw\`。到位后即可做 LPDDR4 34 / 44 Ω 角点仿真。
- 生益 S1000-2M 的 Dk/Df 频变数据。
- AMD GTH IBIS-AMI（JESD 链路 FPGA 侧，缺时用通用均衡代替）。
