# ADI no-OS（本仓库本地副本）

上游：[analogdevicesinc/no-OS](https://github.com/analogdevicesinc/no-OS)  
本地：`firmware/no-OS/`（git submodule，浅克隆 `main`）  
文档：[developer.analog.com/docs/no-os](https://developer.analog.com/docs/no-os/)  
评估工程说明：[Wiki ADRV9009 no-OS setup](https://wiki.analog.com/resources/eval/user-guides/adrv9009/no-os-setup)

## 为什么放在这里

Pascal SDR 的射频是 **ADRV9009**。无操作系统时（Vitis 裸机 / 产测），官方驱动就是 no-OS 里的 **Talise API**，不要自己堆 SPI 寄存器。完整 no-OS 仓库还带 HAL、JESD204、IIO 与评估板工程，便于对照 ADI 参考，而不是只抽几个 `.c` 文件。

当前检出：`ec359044`（2026-09-14，`main`）。Talise API 版本宏 **3.6.2.1**（`api/talise_version.h`）。许可见子模块内 `LICENSE`、`LICENSE_ADI_BSD`；Talise 另有 `drivers/rf-transceiver/talise/api/LICENSE.txt`。

## 与 9009 相关的路径

```
firmware/no-OS/
├── drivers/rf-transceiver/talise/
│   ├── api/                 # Talise API（含 talise_reg_addr_macros.h）
│   ├── firmware/            # ARM / Stream 二进制头文件
│   ├── adrv9009.c|.h        # 封装
│   └── README.rst
└── projects/adrv9009/       # 评估板裸机工程（CMake、profiles、src）
```

不要改 `talise/api` 里 ADI 维护的源文件；板级 SPI/GPIO 写在本仓库 `firmware/vitis/` 的 HAL，或按 UG-1295 实现 `adi_hal`。TES 导出的 `talise_config.c` / `TaliseStream.bin` 放到工程 `profiles/`，不要直接改 API。

## 更新与检出

```text
git submodule update --init firmware/no-OS
git -C firmware/no-OS fetch --depth 1 origin main
git -C firmware/no-OS checkout origin/main
```

需要完整历史时去掉 `--depth`。克隆本仓库后若 `firmware/no-OS` 为空，执行 `git submodule update --init --recursive`。

Windows 上完整构建仍建议在 **WSL/Linux**（对齐 ADI Build Guide）。Vivado/Vitis 2025.2 的平台工程在 `firmware/vitis/`，不要把 no-OS 的 `build/` 提交进 git。
