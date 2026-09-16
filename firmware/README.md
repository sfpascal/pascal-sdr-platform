# firmware

Zynq PS/PL 固件与嵌入式软件。建议子目录（按需创建，避免把 Vivado 生成目录提交进 git）：

```
firmware/
├── hdl/          # PL：RTL、约束、TCL、ADI HDL 封装
├── vitis/        # PS：裸机 / FreeRTOS 应用、平台工程脚本
├── linux/        # PetaLinux / Yocto / meta-adi（在 Linux/WSL 中构建）
└── boot/         # BOOT.BIN、device tree、启动说明（产物用 Git LFS）
```

目标器件：`xazu2eg` / `xazu3eg`（Automotive Zynq UltraScale+）。封装以原理图选型为准，Vivado 2025.2 已收录 `sbva484` / `sfva625` / `sfvc784`。

配套射频：Analog Devices ADRV9009。HDL 参考设计以 [analogdevicesinc/hdl](https://github.com/analogdevicesinc/hdl) 为准，版本必须与 Vivado 2025.2 对齐后再锁定。
