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

# LPDDR4 布线前 34/39/44 Ω 角点（简化 Ron/ODT/C_comp + T 线）
D:\sim\venv\Scripts\python.exe hardware\si\lpddr4_corner.py
# 输出：D:\sim\runs\lpddr4_corner\write_falling_corners.png 与 summary.json

# PyBERT 图形界面
D:\sim\venv\Scripts\python.exe -m pybert
```

### LPDDR4 角点脚本说明

| 文件 | 作用 |
|---|---|
| `materials.py` | S1000-2M / JLC Er、`Y1-2116` L5/L8、Z₀ 角点、Ron/ODT/C_comp |
| `tline.py` | 延时与一阶铜损、ngspice `T` 线网表片段 |
| `lpddr4_corner.py` | 写方向下降沿扫 Z₀×长度 |

**限制（刻意）：** KiCad KIBIS 主要支持 IBIS 2.1；Micron `z11m` 是 **IBIS 5.0**，不能直接塞进 ngspice。角点脚本用 IBIS 里读出的 **40 Ω / C_comp≈0.8 pF** 做通道，量化板厂 ±5 Ω 反射风险，**不是**完整 IBIS 眼图签核。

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
| ~~Micron D9WRW IBIS~~ | — | ✅ **已到位**：用 **`z11m`**（见下），不要用 `z19m` |

### Micron IBIS 下载入口（需登录）

Micron 的独立「Simulation models」导航页目前是 **404**；模型挂在料号详情页的 **Documents → Sim Model**。

| 用途 | 链接 |
|---|---|
| **首选：本板料号** `MT53D512M32D2DS-053 AUT:D` | https://www.micron.com/products/memory/lpddr-components/lpddr4/part-catalog/part-detail/mt53d512m32d2ds-053-aut-d |
| 同 die 工业温区（AIT，便于对照） | https://www.micron.com/products/memory/lpddr-components/lpddr4/part-catalog/part-detail/mt53d512m32d2ds-053-ait-d |
| 登录后同一路径（`my.micron.com`） | https://my.micron.com/products/memory/lpddr-components/lpddr4/part-catalog/part-detail/mt53d512m32d2ds-053-aut-d |
| 注册 / 登录 | 页面右上角 **Sign in**（工作邮箱；个人邮箱常被拒） |
| 找不到 IBIS 时邮件申请 | `DRAMSUPPORT@micron.com`（写明完整 MPN + 要 IBIS / HSPICE） |
| DigiKey 已确认无代理权 | [论坛](https://forum.digikey.com/t/ibis-model-for-lpddr4-from-micron/26268) —— 不要找代理要 |

登录后在 Documents 里找 **Sim Model**（同类料号常见为 zip，内含 `.ibs`；标题常写 *WT/AT/IT … Die Rev. D, 200b*）。确认：

1. **Die Rev = D**（与 `…:D` 一致）
2. **200-ball / x32 DDP**（不要下成别的 ball count）
3. 优先下 **IBIS**；Verilog 是功能仿真，SI 用不上

下完解压到 `D:\sim\models\micron_d9wrw\`。

**已核验（2026-09-24）**：`z11m-ibis.zip` 符合本板；`z19m-ibis.zip` 是 2Gb Die Rev A，**不用**。

| 用途 | 文件 |
|---|---|
| SI 主模型（1.1 V VDDQ，汽车温区，匹配 AUT） | `z11m/z11m_1p1v_at.ibs` |
| Component 名 | **`MT53D512M32D2DS`**（200-ball DDP WFBGA） |
| 备选更宽温区（−40…125 °C） | `z11m_1p1v_ut.ibs` |
| LPDDR4X 0.6 V | 本板不用（我们是 LPDDR4 1.1 V） |
| 片上去耦（仿真时外挂） | `z11m_ondie_decoupling_*.ckt` |

| 缺什么 | 影响 | 获取 |
|---|---|---|
| AMD GTH IBIS-AMI | JESD 链路的 FPGA 侧（缺时用 PyBERT 通用 CTLE/DFE/FFE 代替） | AMD 网站，可能受出口合规限制 |
| ~~生益 S1000-2M Dk/Df~~ | — | ✅ 已写入 `materials.py`（SPDR 4.49/0.016；仿真默认用 JLC Er 4.25） |
| 独立版 ngspice 命令行 | 无（已用 KiCad 的 `ngspice.dll` 替代） | SourceForge 对命令行下载返回 403，需浏览器手动下载 |
