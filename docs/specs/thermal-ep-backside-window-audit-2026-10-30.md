# Thermal EP backside window audit — 2026-10-30

> **Authority:** Fei t64u + t65u — 功率 EP：对面同尺寸焊盘 + 阻焊开窗 + 窗上禁件 + 热过孔；**优先改元件库**。
> **时区：** Asia/Shanghai（CST，UTC+8）
> **归档：** 20261030-173118
> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`
> **Backup:** `D:\pascal-build\pcb\pascal-sdr-min.before-thermal-ep-sexpr-20261030-172756.kicad_pcb`
> **Commit：** (pending)
> **P0：** 未开；人机锁保持。


## 结论（铜窗 vs 摆放）

**对面同尺寸焊盘 + 阻焊开窗 + 热过孔：37/37 条目均为 Y**（表内 Opp/Mask/Via 全过）。

当前 **FAIL 仅因「窗上有件」**，不是缺铜窗：

1. **J1303（M.2 座，背面）** 压到最多顶面 PMIC 热窗（约 9 处）— 结构级冲突，需挪电源区或开 M.2 避让槽/改堆叠。
2. **对贴 MicroSiP 对**（U0205↔U0207、U0208↔U0209、U0210↔U0211）互占对方热窗 — 不宜正对叠放。
3. 其它硬件/锁件：J0601、J0102、Y0402、U0501、L0202、R0110、D1211/D1215、FID6 等 — 见检查表 Action。

软件已尽量挪开；人机/连接器未动。

**库结论：** 需要改，且已改 — `pascal.pretty` 原装补 ThermalBack；系统库 6 个 fork 为 `*_ThermalBack` 并重挂原理图/符号/页脚本。

## 规则

1. 有散热 EP 的功率/电源封装：对面 **同尺寸** 铜焊盘 + **阻焊开窗**。
2. 开窗上禁放元件；EP 下热过孔连通。
3. **优先改 `pascal.pretty`**；系统库封装 **fork** 为 `*_ThermalBack` 再改。
4. 库内模式对齐 KiCad ThermalVias，并强制 `B.Mask` 开窗（Fei）。

## 库变更

- patched pascal:TI_RGZ0048B_VQFN-48-1EP_7x7mm_P0.5mm_EP4.1x4.1mm | B.Cu=2 B.Mask=2 thru=16 heatsink=17
- patched pascal:TI_SIL0008C_MicroSiP-8-1EP_2.8x3mm_P0.65mm_EP1.1x1.9mm_SMD | B.Cu=2 B.Mask=2 thru=2 heatsink=3
- patched pascal:TI_DRV0006A_WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm | B.Cu=2 B.Mask=2 thru=2 heatsink=3
- patched pascal:TI_RNQ0040A_WQFN-40-1EP_6x4mm_P0.4mm_EP4.7x2.7mm | B.Cu=2 B.Mask=2 thru=15 heatsink=16
- patched pascal:TI_RKS0020A_VQFN-20-1EP_2.5x4.5mm_P0.5mm_EP1x3mm | B.Cu=2 B.Mask=2 thru=3 heatsink=4
- patched pascal:onsemi_485DB_QFN-20-1EP_5x5mm_P0.65mm_EP3.3x3.3mm | B.Cu=2 B.Mask=2 thru=9 heatsink=10
- patched pascal:Microchip_32QFN-5x5B_QFN-32-1EP_5x5mm_P0.5mm_EP3.3x3.3mm | B.Cu=2 B.Mask=2 thru=9 heatsink=10
- patched pascal:Renesas_NLG24P1_VFQFPN-24-1EP_4x4mm_P0.5mm_EP2.45x2.45mm | B.Cu=2 B.Mask=2 thru=4 heatsink=5
- patched pascal:SGMicro_TQFN-16-1EP_3x3mm_P0.5mm_EP1.7x1.7mm | B.Cu=2 B.Mask=2 thru=4 heatsink=5
- patched pascal:Vishay_PowerPAK_8x8L_Dual | B.Cu=3 B.Mask=3 thru=48 heatsink=50
- patched pascal:MPS_MPM3860_QFN-24_4x6mm | B.Cu=3 B.Mask=3 thru=10 heatsink=12
- fork Package_DFN_QFN:DFN-8-1EP_3x3mm_P0.5mm_EP1.65x2.38mm -> pascal:DFN-8-1EP_3x3mm_P0.5mm_EP1.65x2.38mm_ThermalBack | B.Mask=1 thru=6
- fork Package_DFN_QFN:VQFN-16-1EP_3x3mm_P0.5mm_EP1.6x1.6mm -> pascal:VQFN-16-1EP_3x3mm_P0.5mm_EP1.6x1.6mm_ThermalBack | B.Mask=1 thru=4
- fork Package_DFN_QFN:QFN-48-1EP_7x7mm_P0.5mm_EP5.6x5.6mm -> pascal:QFN-48-1EP_7x7mm_P0.5mm_EP5.6x5.6mm_ThermalBack | B.Mask=1 thru=25
- fork Package_DFN_QFN:Texas_REF0038A_WQFN-38-2EP_6x4mm_P0.4 -> pascal:Texas_REF0038A_WQFN-38-2EP_6x4mm_P0.4_ThermalBack | B.Mask=2 thru=8
- fork Package_CSP:LFCSP-72-1EP_10x10mm_P0.5mm_EP5.3x5.3mm -> pascal:LFCSP-72-1EP_10x10mm_P0.5mm_EP5.3x5.3mm_ThermalBack | B.Mask=1 thru=36
- fork Package_SON:Texas_DSG0008A_WSON-8-1EP_2x2mm_P0.5mm_EP0.9x1.6mm_ThermalVias -> pascal:Texas_DSG0008A_WSON-8-1EP_2x2mm_EP0.9x1.6mm_ThermalBack | B.Mask=1 thru=2

## PCB 注入日志（节选）

- (see prior inject; bottom EP repaired for U0305/06/12)

## 汇总

| 项 | 数 |
|---|---|
| EP 条目 | 37 |
| PASS | 8 |
| FAIL | 29 |
| Soft 挪位 | 3 |
| Pads/vias injected | 286 |
| FP remapped | 10 |

## 检查表

| Ref | Side | Footprint | EP net | Opp pad same-size? | Mask open? | Via count | Parts on window? | Status | Action taken |
|---|---|---|---|---|---|---|---|---|---|
| D0101 | B | `TI_DRV0006A_WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6` | `GND` | Y | Y | 2/2 | J0102 | **FAIL** | RESIDUAL hard/HMI/connector: J0102 |
| D0102 | B | `TI_DRV0006A_WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6` | `GND` | Y | Y | 2/2 | — | **PASS** | — |
| D0112 | B | `TI_DRV0006A_WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6` | `GND` | Y | Y | 2/2 | D1211,R0110 | **FAIL** | RESIDUAL hard/HMI/connector: D1211,R0110 |
| Q0110 | F | `Vishay_PowerPAK_8x8L_Dual` | `/M1_POWER/01b_vin_efuse/NF_IN` | Y | Y | 24/24 | J0601 | **FAIL** | RESIDUAL hard/HMI/connector: J0601 |
| Q0110 | F | `Vishay_PowerPAK_8x8L_Dual` | `/M1_POWER/01b_vin_efuse/NF_D2` | Y | Y | 24/24 | J0601 | **FAIL** | RESIDUAL hard/HMI/connector: J0601 |
| U0101 | F | `Texas_REF0038A_WQFN-38-2EP_6x4mm_P0.4_Therma` | `GND` | Y | Y | 5/5 | U0603 | **FAIL** | RESIDUAL hard/HMI/connector: U0603 |
| U0101 | F | `Texas_REF0038A_WQFN-38-2EP_6x4mm_P0.4_Therma` | `unconnected-(U0101-DRAIN-Pad40)` | Y | Y | 4/4 | U0603 | **FAIL** | RESIDUAL hard/HMI/connector: U0603 |
| U0102 | F | `Texas_REF0038A_WQFN-38-2EP_6x4mm_P0.4_Therma` | `GND` | Y | Y | 5/5 | — | **PASS** | — |
| U0102 | F | `Texas_REF0038A_WQFN-38-2EP_6x4mm_P0.4_Therma` | `unconnected-(U0102-DRAIN-Pad40)` | Y | Y | 4/4 | — | **PASS** | — |
| U0201 | B | `TI_DRV0006A_WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6` | `GND` | Y | Y | 2/2 | D1215 | **FAIL** | RESIDUAL hard/HMI/connector: D1215 |
| U0203 | F | `TI_RGZ0048B_VQFN-48-1EP_7x7mm_P0.5mm_EP4.1x4` | `GND` | Y | Y | 16/16 | J1303 | **FAIL** | RESIDUAL hard/HMI/connector: J1303 |
| U0204 | F | `MPS_MPM3860_QFN-24_4x6mm` | `/M1_POWER/02b_power_core/MPM_SW` | Y | Y | 5/5 | J1303 | **FAIL** | RESIDUAL hard/HMI/connector: J1303 |
| U0204 | F | `MPS_MPM3860_QFN-24_4x6mm` | `VCCINT` | Y | Y | 5/5 | J1303 | **FAIL** | RESIDUAL hard/HMI/connector: J1303 |
| U0205 | F | `TI_SIL0008C_MicroSiP-8-1EP_2.8x3mm_P0.65mm_E` | `GND` | Y | Y | 2/2 | U0214,U0207,J1303 | **FAIL** | RESIDUAL hard/HMI/connector: U0214,U0207,J1303 |
| U0206 | B | `TI_SIL0008C_MicroSiP-8-1EP_2.8x3mm_P0.65mm_E` | `GND` | Y | Y | 2/2 | — | **PASS** | — |
| U0207 | B | `TI_SIL0008C_MicroSiP-8-1EP_2.8x3mm_P0.65mm_E` | `GND` | Y | Y | 2/2 | U0205 | **FAIL** | RESIDUAL hard/HMI/connector: U0205 |
| U0208 | F | `TI_SIL0008C_MicroSiP-8-1EP_2.8x3mm_P0.65mm_E` | `GND` | Y | Y | 2/2 | U0209 | **FAIL** | RESIDUAL hard/HMI/connector: U0209 |
| U0209 | B | `TI_SIL0008C_MicroSiP-8-1EP_2.8x3mm_P0.65mm_E` | `GND` | Y | Y | 2/2 | U0208 | **FAIL** | RESIDUAL hard/HMI/connector: U0208 |
| U0210 | B | `TI_SIL0008C_MicroSiP-8-1EP_2.8x3mm_P0.65mm_E` | `GND` | Y | Y | 2/2 | U0211 | **FAIL** | RESIDUAL hard/HMI/connector: U0211 |
| U0211 | F | `TI_SIL0008C_MicroSiP-8-1EP_2.8x3mm_P0.65mm_E` | `GND` | Y | Y | 2/2 | U0210 | **FAIL** | RESIDUAL hard/HMI/connector: U0210 |
| U0305 | B | `DFN-8-1EP_3x3mm_P0.5mm_EP1.65x2.38mm_Thermal` | `(none)` | Y | Y | 6/6 | — | **PASS** | — |
| U0306 | B | `DFN-8-1EP_3x3mm_P0.5mm_EP1.65x2.38mm_Thermal` | `(none)` | Y | Y | 6/6 | U0310,U0401 | **FAIL** | RESIDUAL hard/HMI/connector: U0310,U0401 |
| U0307 | F | `onsemi_485DB_QFN-20-1EP_5x5mm_P0.65mm_EP3.3x` | `GND` | Y | Y | 9/9 | L0202,J1303 | **FAIL** | RESIDUAL hard/HMI/connector: L0202,J1303 |
| U0308 | F | `onsemi_485DB_QFN-20-1EP_5x5mm_P0.65mm_EP3.3x` | `GND` | Y | Y | 9/9 | Y0402 | **FAIL** | RESIDUAL hard/HMI/connector: Y0402 |
| U0309 | F | `onsemi_485DB_QFN-20-1EP_5x5mm_P0.65mm_EP3.3x` | `GND` | Y | Y | 9/9 | C0405,J1303 | **FAIL** | RESIDUAL hard/HMI/connector: J1303; RESIDUAL soft: C0405 |
| U0310 | F | `onsemi_485DB_QFN-20-1EP_5x5mm_P0.65mm_EP3.3x` | `GND` | Y | Y | 9/9 | U0306,U0312 | **FAIL** | RESIDUAL hard/HMI/connector: U0306,U0312 |
| U0312 | B | `VQFN-16-1EP_3x3mm_P0.5mm_EP1.6x1.6mm_Thermal` | `(none)` | Y | Y | 4/4 | U0310 | **FAIL** | RESIDUAL hard/HMI/connector: U0310 |
| U0401 | F | `LFCSP-72-1EP_10x10mm_P0.5mm_EP5.3x5.3mm_Ther` | `GND` | Y | Y | 36/36 | Y0402 | **FAIL** | RESIDUAL hard/HMI/connector: Y0402 |
| U0402 | F | `QFN-48-1EP_7x7mm_P0.5mm_EP5.6x5.6mm_ThermalB` | `GND` | Y | Y | 25/25 | J1303 | **FAIL** | RESIDUAL hard/HMI/connector: J1303 |
| U0403 | F | `Renesas_NLG24P1_VFQFPN-24-1EP_4x4mm_P0.5mm_E` | `GND` | Y | Y | 4/4 | J1303 | **FAIL** | RESIDUAL hard/HMI/connector: J1303 |
| U0606 | F | `Microchip_32QFN-5x5B_QFN-32-1EP_5x5mm_P0.5mm` | `GND` | Y | Y | 9/9 | J1303 | **FAIL** | RESIDUAL hard/HMI/connector: J1303 |
| U0801 | B | `TI_RKS0020A_VQFN-20-1EP_2.5x4.5mm_P0.5mm_EP1` | `GND` | Y | Y | 3/3 | U0213 | **FAIL** | RESIDUAL hard/HMI/connector: U0213 |
| U0802 | B | `TI_RNQ0040A_WQFN-40-1EP_6x4mm_P0.4mm_EP4.7x2` | `GND` | Y | Y | 15/15 | U0501 | **FAIL** | RESIDUAL hard/HMI/connector: U0501 |
| U1201 | B | `SGMicro_TQFN-16-1EP_3x3mm_P0.5mm_EP1.7x1.7mm` | `GND` | Y | Y | 4/4 | — | **PASS** | — |
| U1204 | F | `Texas_DSG0008A_WSON-8-1EP_2x2mm_EP0.9x1.6mm_` | `GND` | Y | Y | 2/2 | — | **PASS** | — |
| U1205 | F | `Texas_DSG0008A_WSON-8-1EP_2x2mm_EP0.9x1.6mm_` | `GND` | Y | Y | 2/2 | — | **PASS** | — |
| U1206 | F | `Texas_DSG0008A_WSON-8-1EP_2x2mm_EP0.9x1.6mm_` | `GND` | Y | Y | 2/2 | FID6 | **FAIL** | RESIDUAL hard/HMI/connector: FID6 |

## FAIL / 残留

- **D0101** (TVS1800DRVR): parts_on_window; parts=['J0102']; actions=['RESIDUAL hard/HMI/connector: J0102']
- **D0112** (TVS2200DRVR): parts_on_window; parts=['D1211', 'R0110']; actions=['RESIDUAL hard/HMI/connector: D1211,R0110']
- **Q0110** (SQJQ980EL): parts_on_window; parts=['J0601']; actions=['RESIDUAL hard/HMI/connector: J0601']
- **Q0110** (SQJQ980EL): parts_on_window; parts=['J0601']; actions=['RESIDUAL hard/HMI/connector: J0601']
- **U0101** (TPS25730DREFR): parts_on_window; parts=['U0603']; actions=['RESIDUAL hard/HMI/connector: U0603']
- **U0101** (TPS25730DREFR): parts_on_window; parts=['U0603']; actions=['RESIDUAL hard/HMI/connector: U0603']
- **U0201** (TPS72012QDRVRQ1): parts_on_window; parts=['D1215']; actions=['RESIDUAL hard/HMI/connector: D1215']
- **U0203** (TPS65400QRGZRQ1): parts_on_window; parts=['J1303']; actions=['RESIDUAL hard/HMI/connector: J1303']
- **U0204** (MPM3860GQW-Z): parts_on_window; parts=['J1303']; actions=['RESIDUAL hard/HMI/connector: J1303']
- **U0204** (MPM3860GQW-Z): parts_on_window; parts=['J1303']; actions=['RESIDUAL hard/HMI/connector: J1303']
- **U0205** (TPS82085SILR): parts_on_window; parts=['U0214', 'U0207', 'J1303']; actions=['RESIDUAL hard/HMI/connector: U0214,U0207,J1303']
- **U0207** (TPS82085SILR): parts_on_window; parts=['U0205']; actions=['RESIDUAL hard/HMI/connector: U0205']
- **U0208** (TPS82085SILR): parts_on_window; parts=['U0209']; actions=['RESIDUAL hard/HMI/connector: U0209']
- **U0209** (TPS82085SILR): parts_on_window; parts=['U0208']; actions=['RESIDUAL hard/HMI/connector: U0208']
- **U0210** (TPS82085SILR): parts_on_window; parts=['U0211']; actions=['RESIDUAL hard/HMI/connector: U0211']
- **U0211** (TPS82085SILR): parts_on_window; parts=['U0210']; actions=['RESIDUAL hard/HMI/connector: U0210']
- **U0306** (ADM7154ACPZ-1.8-R7): parts_on_window; parts=['U0310', 'U0401']; actions=['RESIDUAL hard/HMI/connector: U0310,U0401']
- **U0307** (NCV59744MNADJTBG): parts_on_window; parts=['L0202', 'J1303']; actions=['RESIDUAL hard/HMI/connector: L0202,J1303']
- **U0308** (NCV59744MNADJTBG): parts_on_window; parts=['Y0402']; actions=['RESIDUAL hard/HMI/connector: Y0402']
- **U0309** (NCV59744MNADJTBG): parts_on_window; parts=['C0405', 'J1303']; actions=['RESIDUAL hard/HMI/connector: J1303', 'RESIDUAL soft: C0405']
- **U0310** (NCV59744MNADJTBG): parts_on_window; parts=['U0306', 'U0312']; actions=['RESIDUAL hard/HMI/connector: U0306,U0312']
- **U0312** (ADP1763ACPZ-1.3-R7): parts_on_window; parts=['U0310']; actions=['RESIDUAL hard/HMI/connector: U0310']
- **U0401** (AD9528BCPZ): parts_on_window; parts=['Y0402']; actions=['RESIDUAL hard/HMI/connector: Y0402']
- **U0402** (AD9545BCPZ): parts_on_window; parts=['J1303']; actions=['RESIDUAL hard/HMI/connector: J1303']
- **U0403** (9FGV0241AKILFT): parts_on_window; parts=['J1303']; actions=['RESIDUAL hard/HMI/connector: J1303']
- **U0606** (USB3320C-EZK-TR): parts_on_window; parts=['J1303']; actions=['RESIDUAL hard/HMI/connector: J1303']
- **U0801** (HD3SS3212IRKSR): parts_on_window; parts=['U0213']; actions=['RESIDUAL hard/HMI/connector: U0213']
- **U0802** (TUSB1044RNQR): parts_on_window; parts=['U0501']; actions=['RESIDUAL hard/HMI/connector: U0501']
- **U1206** (TMP1075DSGR): parts_on_window; parts=['FID6']; actions=['RESIDUAL hard/HMI/connector: FID6']

## Assembly

silk_map exit=0
