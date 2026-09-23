# 2026-09-23 — 本机 SI 仿真能力评估

**目标：** 回答"能否在本机做 SI 仿真"。

## 本机现状（已实查）

| 项 | 状态 |
|---|---|
| 商业 SI 工具（HyperLynx / ADS / Sigrity / SIwave / Keysight / Ansys） | 无 |
| ngspice | KiCad 10 自带 `D:\Program Files\KiCad\10.0\bin\ngspice.dll`；KiCad 仿真器支持 IBIS（KIBIS） |
| MPSoC IBIS | `D:\AMDDesignTools\2025.2\Vivado\data\parts\xilinx\zynquplus\public\ibis\zynquplus.ibs`（124 MB，693 个模型）。PS DDR 为 Synopsys DWC PHY：`PS_LPDDR4_DQ_OUT40 → DWC_D5MPL4_40`、`PS_LPDDR4_DQ_IN40 → DWC_D5MPL4_80ODT40`、`PS_LPDDR4_DQS_OUT40/IN40 → DWC_D5MQL4_40 / _80ODT40`、`PS_LPDDR4_CK_OUT40 / CKE_OUT40 → DWC_D5MCL4_40` |
| ADRV9009 IBIS-AMI | `hardware/imports/ADRV9009_Design_File_Package/.../IBIS AMI/` 两个 zip：serializer `tgen3v1_tx_64.dll` + `.ami` + `tx_ff/ss/tt.s4p` + 封装 `.s16p`；deserializer `AnalogDevices_rgen0v1_64.dll` + `.ami` + 片上端接 `.s4p` + 封装 `.s16p`。**Windows 64 位 DLL 齐全** |
| Python | PATH 上的 `python` 是其它工具的 venv（无 pip、无 numpy）；另有 `C:\Users\ThinkPad\AppData\Local\Python\bin\python.exe`。需在 D: 新建专用 venv |
| 硬件 | i7-1185G7，31.7 GB RAM |

## 结论

**能做，免费工具链可覆盖，缺两份外部模型：**

1. **Micron D9WRW（MT53D512M32D2DS）IBIS**：Micron 官网，需账号登录下载。
2. **AMD GTH IBIS-AMI**：AMD 网站，可能受出口合规限制（此前设计文件下载已被拒）。缺失时用 PyBERT 通用 CTLE/DFE/FFE 代替，结果偏保守。

| 链路 | 可行性 | 工具 |
|---|---|---|
| LPDDR4（PS ↔ D9WRW） | ✅（补 Micron IBIS 后） | ngspice + IBIS + 有损传输线；扫 34 / 44 Ω 角点 |
| JESD 9009 → GTH | ⚠ 部分（GTH 侧通用均衡替代） | PyBERT + ADI AMI |
| JESD GTH → 9009 | ⚠ 部分 | 同上 |
| USB3 / PCIe | 仅通道级插损 / 回损 | scikit-rf |
| 叠孔 / 过孔 S 参数 | ✅ | openEMS（3D FDTD） |

限制：无自动版图抽取，通道需手工搭建（布线前做参数扫描，布线后回填实际长度）；属风险评估，非签核。板材 S1000-2M 的 Dk/Df 需从数据手册取值。

## 建议顺序

1. **LPDDR4 34 / 44 Ω 角点仿真**（对应已登记风险，PS 侧模型本机已有）。
2. JESD（取决于 GTH AMI 能否取得）。

## 待决

- 是否开始搭环境：`D:\sim\` 下建 venv（numpy / scipy / scikit-rf / PyBERT）+ 下载 openEMS。
- Micron D9WRW IBIS 由用户登录下载。
