# 2026-10-09 原理图层次框架 + MCU 状态灯 / 串口

- **标题**：原理图模块化框架；STM32G071 状态灯与串口；状态灯尽量小
- **目标**：建立"总图 → 模块 → 页"三层原理图框架；给监管 MCU 加外部可见的状态指示，并选最小可用的指示灯。

## 决定与约束

- **层次结构**（用户要求"要有个总图，子图在总图各个模块下"）：
  - 总图（A2）下挂 6 个模块图：M1 电源、M2 时钟、M3 MPSoC、M4 射频、M5 外设、M6 机械（A3）。
  - 模块图下挂 15 张页图（A3）。新增 05b PL IO 页，把 XAZU4EV 的 HP / HD bank 从 05 页拆出去。
- **连接规则**：
  - 电源轨用全局电源符号，不走层次端口。
  - 信号用 29 条层次总线（`bus_alias`，网络名 `NAME.MEMBER`）。同模块内跨页也经过模块图。
  - 接口约定见 `docs/specs/schematic-hierarchy-2026-10-09.md`。
- **MCU 状态指示**（用户选"双色灯 + SWCLK 复用串口"）：
  - 保持 WLCSP-25，不换封装。
  - PA0 / PA2 接红 / 绿双色灯。`FAN_EN` 让出 PA2，风扇开关 `TPS22918` 的 ON 改接 `SYS_PG`，需要停转时 PWM 设为 0 %。
  - PA14（SWCLK）在固件启动后复用为 `USART2_TX`，只发不收。调试时用 connect under reset；选项字节保持 `nBOOT_SEL` = 1。
  - 没选 `SK6805`：典型 VDD 5.2 V，开机前只有 3.3 V 常电，供不了。
- **指示灯选型**（用户要求"尽可能小"）：锁 `Kingbright APHB1608CGKSURKC`（1.6 × 0.8 × 0.5 mm，JLC C6506245）。
  - 红和黄绿都是 AlGaInP 芯片，20 mA 时 V<sub>F</sub> 最大 2.5 V，3.3 V 常电下有余量。
  - 更小的 1.0 × 1.0 mm RGB（ROHM `SMLP34RGBN1W3`、NationStar `FC-B1010RGBT-HG`）不选：绿色是 InGaN，V<sub>F</sub> 最大约 3.3 V，3.3 V 常电下最差批次可能不亮；NationStar 工作温度只到 −30 °C。
  - 两个阳极接 3.3V_ALWAYS，每个阴极各串一个电阻（绿 680 Ω、红 1.5 kΩ 初值），低电平点亮。之前写的"共阳经一个电阻"已改：两色共用一个电阻时，同时亮会被红色抢走电流。
  - 符号用自带 `Device:LED_Dual_KAKA`，脚号与器件一致。封装按手册推荐焊盘加进库生成器。
  - 备选 `LTST-C195KGJRKT`（C125104），焊盘不同。
- 05 页备注去掉了已取消的 `CVS-04TB` 拨码，改为 MODE 电阻默认值 + MCU 覆盖。

## 文件

- 新增 `hardware/kicad/tools/`：`kisch.py`、`frame_data.py`、`gen_frame.py`、`selftest.py`
- `hardware/kicad/pascal-sdr-min/`：
  - 重新生成总图和 01–14 页；
  - 新增 `M1_power` … `M6_mech`、`05b_mpsoc_pl_io`；
  - 更新 `.kicad_pro`。
- `hardware/kicad/lib/tools/gen_pascal_lib.py`：新增 `LED_Kingbright_APHB1608_1.6x0.8mm`，并生成到 `pascal.pretty/`。
- `docs/datasheet/APHB1608CGKSURKC/APHB1608CGKSURKC.pdf`（LFS）
- `.pcba-workflow/sourcing-lock.csv`：新增 D0115 一行。
- 文档：
  - 新增 `docs/specs/schematic-hierarchy-2026-10-09.md`；
  - `supervisor-mcu-2026-10-08.md` §3 / §3.1；
  - `kicad-library-readiness-2026-10-01.md` §8；
  - `connectors-fpc-b2b-fan`、`pl-bank-plan`、`boot-mode-bank503`、`power-tree-and-sequence`（风扇 ON = `SYS_PG`）；
  - `docs/specs/README.md`、`hardware/kicad/README.md`。
- 校验结果：
  - `selftest.py`：245 个跨页网络，0 问题。
  - ERC：29 个 `label_dangling` + 11 个 `unconnected_wire_endpoint`，空页阶段预期内。
  - 生成的封装经 `kicad-cli fp export svg` 解析通过。

- **`RF_EN` 球位**（用户确认）：W12（`IO_L11P_AD9P_44`，原备用 `pwr_status0`）。
  - 已改 `hardware/pinout/gen_io_plan.py`、`pascal_pl_pins.csv` / `.xdc`，并用 `gen_top.py` 重新生成 `firmware/hdl/pl/pascal_top.v`。
  - inout 口的 EMIO 编号因此后移一位，只影响点灯验证工程，没有软件按编号引用。
  - `PUDC_B` 为高，配置前 HD 脚高阻，靠 100 kΩ 下拉保持射频电源关断。
- 下一步先画 01 页（用户选定）。

## 待办

- 画 01 页：Option A 四个控制脚边画边定。
- D0115 库存只有 966，下单前复查；没有 3D 模型（锁料表 `model_3d_status = missing`）。
- 首板确认：两色亮度（调电阻）、`nBOOT_SEL`、风扇 PWM 0 % 是否停转。
- 选第一张开画的页图。
