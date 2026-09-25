# firmware

Zynq PS/PL 固件与嵌入式软件。建议子目录（按需创建，避免把 Vivado 生成目录提交进 git）：

```
firmware/
├── hdl/          # PL：RTL、约束、TCL、ADI HDL 封装
├── vitis/        # PS：裸机 / FreeRTOS 应用、平台工程脚本
├── no-OS/        # ADI 裸机框架（git submodule，含 Talise / ADRV9009）
├── linux/        # PetaLinux / Yocto / meta-adi（在 Linux/WSL 中构建）
└── boot/         # BOOT.BIN、device tree、启动说明（产物用 Git LFS）
```

ADI [no-OS](https://github.com/analogdevicesinc/no-OS) 的本地说明见 [NO-OS.md](NO-OS.md)。

目标器件：**`XAZU4EV-1SFVC784Q`**（Automotive Zynq UltraScale+，2026-09-16 改定；`xazu2eg` / `xazu3eg` 无 PL GTH，已弃）。Vivado 2025.2 已收录 `sfvc784`。JESD 4 lane 9.83 Gb/s 用 GTH Quad 224，40-bit 内部数据路径。

配套射频：Analog Devices ADRV9009。HDL 参考设计以 [analogdevicesinc/hdl](https://github.com/analogdevicesinc/hdl) 为准，版本必须与 Vivado 2025.2 对齐后再锁定。
