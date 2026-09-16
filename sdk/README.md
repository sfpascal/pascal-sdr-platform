# sdk

给上层应用或系统集成使用的 SDK（可选）。在接口稳定前保持精简：

```
sdk/
├── include/      # 公共头文件
├── src/          # 主机侧参考实现
└── examples/     # 最小可运行示例
```

射频控制与采样路径预计基于 libiio / IIO（ADRV9009）。在 Windows 主机补齐 libiio 之前，不要假定本目录可编译。
