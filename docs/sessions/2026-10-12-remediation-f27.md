# 2026-10-12 整改方案第一批落地

目标：按 `pcb-remediation-plan-2026-10-12.md` 先关闭有明确电路动作的项目，不在缺少仿真或机械图时改射频和保护取值。

## 决策与约束

- F27 已修：J1303 的 PET（49/47、37/35）接主机 TX 隔直后的 `M2_PET`，PER（43/41、31/29）直连主机 RX。P/N 未单独反相。
- F30 不另加外部 100 Ω。`pascal_pl_pins.xdc` 已对 FSYSREF 和两对 TX SYNC 设置 `DIFF_TERM_ADV TERM_100`，`build_pl.tcl` 会载入；`IBUFDS DIFF_TERM` 保持 FALSE，避免端接成 50 Ω。综合后的 I/O 报告仍待下次 PL 实现。
- F28/F29 尚未改 43 nH 和 18 pF。首轮官方模型扫频确认：43 nH 到约 277 MHz 才达到两腿差分 150 Ω；18 pF 在 75 MHz 的 TX 联合路径约损 5.48 dB，RX 仅电容路径约损 3.78 dB。TX 100 pF、RX 220 pF 只作为下一轮实物 S2P 候选，未直接改板。
- 锁料恢复用户 10-10 已批准的 `LQW18AN43NG00D` / C113126，并修正 MPN、链接和说明；NJ 是评估对照，不是当前装料。
- F05 静态门已推进：同一 `1.8V_DIG` 下，AMD `HP_LVCMOS18_S_12` 对 RM67162 的最小 DC 高低裕量约 +342 mV，TE 反向也通过；不加转换器。面板无 IBIS/输入电容，40 MHz 动态门仍 OPEN。
- F06 复核确认 ADRV9009 SYNCIN 自带 100 Ω。AMD DS925 典型单脚 1.075/1.425 V 通过，但独立最坏低脚 0.773 V 比下限低 52 mV；需 ISSO-capable 仿真或台架关闭。F24、F25、J1201/J1202 正式图、BGA 扇出和 VCXO/去耦归位本轮未改。
- netclass 增为 10 类。补上 9009 侧 JESD、GTH0 参考、USB 座侧 SS、USB2 D±、PCIe 两侧和 LPDDR4 CKE/CS；`M2_PERST_3V3`、`AD9528_SYSREF_REQ`、`GTR_RREF` 不再误入阻抗类。

## 验证

- `gen_frame.py --selftest`：25 张图。
- `conncheck.py`：4125 个意图脚，missing/conflict/short/open 均为 0。
- PCB：J1303 八个高速脚网络与上表一致；走线仍为 0。本轮未改位号、层或坐标，位号对照图未重出。
- `rf_frontend_sweep.py`：Murata NG/NJ S2P、ADI TX S1P 读取成功；输出 JSON 与 PNG 到 `D:\sim\runs\rf_frontend_sweep`。
- `interface_dc_margin.py`：输出 F05 LVCMOS18 静态 I/V 和 F06 DS925 独立边界到 `D:\sim\runs\interface_dc_margin`；无效的 LVDS 单端 I/V 解法未作为结论。
- 已查电源树和时钟树：没有新增电源轨或时钟频率，HTML 无需改。

## 文件

- `hardware/kicad/tools/pages/p13.py`
- `hardware/kicad/tools/pcb_rules.py`
- `hardware/kicad/pascal-sdr-min/13_storage_m2.kicad_sch`
- `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`
- `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pro`
- `hardware/pinout/pascal_pl_pins.xdc`
- `firmware/hdl/pl/pascal_top.v`
- `.pcba-workflow/sourcing-lock.csv`
- `hardware/si/rf_frontend_sweep.py`
- `hardware/si/interface_dc_margin.py`
- `hardware/si/README.md`
- `docs/specs/rf-frontend-simulation-2026-10-12.md`
- `docs/specs/interface-margin-simulation-2026-10-12.md`
- 审计、准入、整改方案、目录和本记录

## 下一步

1. 决定 75 MHz–6 GHz 是否要求同一 BOM；取得候选 C0G、宽带 choke 和 TCM1-83X+ 复数 S 参数后做第二轮联合仿真，再决定分频段装料或宽带 bias-tee。
2. 下次综合 PL 时导出三对 LVDS 的 I/O 属性，确认 `DIFF_TERM_ADV=TERM_100`。
3. VCXO、时钟去耦、ULPI 串阻和 1.8 V 体电容归位后，才能重新申请普通低速布线。
