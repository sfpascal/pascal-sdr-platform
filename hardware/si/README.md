# 本机 SI 仿真环境

仿真脚本放本目录（入库）；环境、模型副本与仿真数据放 `D:\sim\`（不入库）。

## D:\sim 布局

| 路径 | 内容 |
|---|---|
| `D:\sim\venv\` | **主环境**，Python 3.12：numpy / scipy / matplotlib / pandas / scikit-rf 2.0.1 / pyibis-ami 9.3.0 / **PipBERT 11.0.0**（PySide6 GUI） |
| `D:\sim\venv-ems\` | **openEMS 环境**，Python 3.11：openEMS 0.0.36 + CSXCAD 0.6.3（官方 wheel 只有 cp310/cp311） |
| `D:\sim\ems.cmd` | 在 openEMS 环境里跑脚本的包装器（设置 `CSXCAD_INSTALL_PATH` 与 DLL 路径） |
| `D:\sim\tools\python\` | uv 管理的独立 CPython 3.11 / 3.12（不动系统 Python） |
| `D:\sim\tools\openEMS_x\openEMS\` | openEMS v0.0.36 Windows 版 |
| `D:\sim\models\adrv9009_ami\` | ADRV9009 IBIS-AMI（`tx_serializer` / `rx_deserializer`，含 64 位 DLL、.ami、.s4p、封装 .s16p） |
| `D:\sim\runs\` | 仿真输出 |
| `D:\sim\cache\` | uv 下载缓存（可删） |

直接引用、不复制的模型：

| 模型 | 路径 |
|---|---|
| Zynq US+ 全 I/O IBIS（含 PS LPDDR4：`DWC_D5MPL4_40` / `_80ODT40`、`DWC_D5MQL4_*`、`DWC_D5MCL4_40`） | `D:\AMDDesignTools\2025.2\Vivado\data\parts\xilinx\zynquplus\public\ibis\zynquplus.ibs` |
| ngspice 共享库（ngspice-46，KiCad 10 自带） | `D:\Program Files\KiCad\10.0\bin\ngspice.dll` |

## 用法

```powershell
# 主环境自检（ngspice / scikit-rf / ADI AMI / pyibis-ami / Zynq IBIS / PipBERT）
D:\sim\venv\Scripts\python.exe hardware\si\check_env.py

# openEMS 自检
D:\sim\ems.cmd hardware\si\check_openems.py

# PyBERT 图形界面
D:\sim\venv\Scripts\python.exe -m pybert
```

`ngspice_shared.py` 是 KiCad `ngspice.dll` 的最小 ctypes 封装（加载网表、运行、取向量），用于 LPDDR4 这类 IBIS + 传输线瞬态仿真。

## 重建步骤

```powershell
$env:UV_CACHE_DIR="D:\sim\cache\uv"; $env:UV_PYTHON_INSTALL_DIR="D:\sim\tools\python"
$env:UV_INDEX_URL="https://pypi.tuna.tsinghua.edu.cn/simple"; $env:UV_HTTP_TIMEOUT="120"
uv venv D:\sim\venv --python 3.12
uv pip install --python D:\sim\venv\Scripts\python.exe numpy scipy matplotlib pandas scikit-rf pyibis-ami PipBERT
uv venv D:\sim\venv-ems --python 3.11
uv pip install --python D:\sim\venv-ems\Scripts\python.exe numpy h5py matplotlib scipy
uv pip install --python D:\sim\venv-ems\Scripts\python.exe <openEMS>\python\CSXCAD-0.6.3-cp311-cp311-win_amd64.whl
uv pip install --python D:\sim\venv-ems\Scripts\python.exe <openEMS>\python\openEMS-0.0.36-cp311-cp311-win_amd64.whl
```

> ⚠ PyPI 上的 **`pybert`（0.0.2）是无关的 NLP BERT 包**，真正的 PyBERT 包名是 **`PipBERT`**。

## 缺口

| 缺什么 | 影响 | 获取 |
|---|---|---|
| **Micron D9WRW（MT53D512M32D2DS）IBIS** | LPDDR4 仿真的颗粒侧 | Micron 官网，需账号登录下载，放到 `D:\sim\models\micron_d9wrw\` |
| AMD GTH IBIS-AMI | JESD 链路的 FPGA 侧（缺时用 PyBERT 通用 CTLE/DFE/FFE 代替） | AMD 网站，可能受出口合规限制 |
| 生益 S1000-2M 的 Dk / Df（按频率） | 传输线损耗建模 | 生益数据手册 |
| 独立版 ngspice 命令行 | 无（已用 KiCad 的 `ngspice.dll` 替代） | SourceForge 对命令行下载返回 403，需浏览器手动下载 |
