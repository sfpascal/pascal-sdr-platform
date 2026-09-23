# 源文档地图

不引用、不入库原 PDF。回查时用网盘路径  
`D:\BaiduNetdiskDownload\as2528\CE29一博科技PCB\一博科技PCB设计指导书.pdf`。

| 章 | 内容 | overlay |
|----|------|---------|
| 1 | 信号名词：CPU 总线、PCI、PCIe、PHY、音视频、串口/网口/光口/USB/JTAG | 只作历史名词表；速率见 corrections |
| 2 | 布局原则、日系间距、BGA/压接/极性/热/板边/邮票孔/基准点 | verified-rules 布局节 |
| 3 | 布线顺序、电源地、20H、时钟差分、线宽距、fanout 图 | 规则采用，20H/线宽表降级 |
| 4.1 | −48 V、模块、缓启、开关电源、LDO | 电源原则采用；−48 V 非本板 |
| 4.2 | 无源/有源晶体、时钟驱动 | 采用；Rf vs 匹配见 corrections |
| 4.3 | 串口、网口、光口、JTAG、USB、音视频 | 接口表 |
| 4.4 | SDRAM/DDR/PCI/PCIe | 整节 DATED，本板不用 |
| 4.5 | 手机射频 | 50 Ω/短路径采用；keepout 按模组 |
| 4.6 | AD/DA | 分区原则采用 |
| 5 | 丝印、尺寸、Drill Notes、叠层、钻带光绘 | 意图采用；Allegro/274-D/镜像废弃 |

元数据：拟制 2006-06-05，审核 王灿钟 / 朱兴建 2006-08-05，PDF Distiller 2006-08-10，作者栏 `tcm`。
