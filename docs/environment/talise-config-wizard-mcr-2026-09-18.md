# Talise Configuration Wizard 启动失败（MATLAB Runtime 9.7）

- 日期：2026-09-18
- 程序：`C:\Users\ThinkPad\Documents\Talise_Configuration_Wizard_2.5_ExeOnly\Talise_Configuration_wizard.exe`（v2.5.0.0）
- 报错：`Could not find version 9.7 of the MATLAB Runtime` / `mclmcrrt9_7.dll`

## 原因

这是 MATLAB Compiler 打出来的独立 exe，**必须**加载同版本 Runtime，不能用更新的 MATLAB Runtime 顶替。

| 项 | 实测 |
|----|------|
| 随包 `readme.txt` | 要求 **MATLAB Runtime 9.7（R2019b）** |
| 包装形式 | 目录名 `ExeOnly`：只有 exe，**没有** `MCRInstaller.exe` |
| 本机 MATLAB / MCR | `C:\Program Files\MATLAB`、`MATLAB Runtime` 均不存在；PATH 无 `mclmcrrt` |
| 磁盘 | C: 约 26 GB 空闲，D: 约 96 GB 空闲 |

9.7 ≠ 9.8/9.14/R2024。装错大版本仍然会要 `mclmcrrt9_7.dll`。

TES（`D:\Program Files (x86)\Analog Devices\ADRV9009 Transceiver Evaluation Software`）是 .NET，**不依赖**这套 Runtime。

## 修复

1. 打开 MathWorks Runtime 页，选 **R2019b (9.7) / Windows 64-bit**：  
   https://www.mathworks.com/products/compiler/matlab-runtime.html  
   免费，不需要 MATLAB 许可证。
2. 解压 zip，管理员运行 `setup.exe`。安装目录改到 **D:**（例如 `D:\MATLAB\MATLAB_Runtime\v97`），不要再占 C:。
3. 确认存在：`<install>\runtime\win64\mclmcrrt9_7.dll`，且该目录在系统 PATH。安装器一般会写 PATH；若手动拷贝过目录，需自己加。
4. **注销或重启**后再双击向导（已打开的 Explorer 读不到新 PATH）。
5. 若仍报同样错：不要装更新的 Runtime；检查是否装成 32-bit；用 `where.exe mclmcrrt9_7.dll` 确认能找到。

R2019b Runtime 大约 2 GB 级。不要下完整 MATLAB，除非本来就要仿真。

## 可选绕过

只改 TES 里现成 profile、导出 `talise_config.c` / Stream，可先用 TES，不必开 Filter Wizard。自定义 FIR / 2+2 lane profile 仍建议把 Wizard 跑起来。
