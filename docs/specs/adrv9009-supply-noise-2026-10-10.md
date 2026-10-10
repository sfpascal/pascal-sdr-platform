# ADRV9009 模拟电源低噪声整改（2026-10-10）

> **结论**：用户选 **方案 A + 1.8 V 升级**，照 ADI 量产模块 ADRV9009-ZU11EG SOM 电源树：
> 9009 模拟 1.3 V 改由 `ADP1763ACPZ-1.3-R7`（3 A，2 µVrms）供电，前级新增 `TPS62913` #4 出 `1V65_PRE`；
> 9009 数字 1.3 V 继续由 `TPS62916` 独占；`1.8V_TX` / `1.8V_BB` 改 `ADM7154ACPZ-1.8-R7`（0.9 µVrms，PSRR 90 dB 至 200 kHz）；
> 合成器 / VCO 六个脚各走一路 0 Ω 回 `VDDA1P3_ANLG` 汇流点；`VDD_INTERFACE` 从 `1.8V_BB` 经磁珠分出。
> 审计过程见 [`docs/sessions/2026-10-10-5-adrv9009-supply-noise-check.md`](../sessions/2026-10-10-5-adrv9009-supply-noise-check.md)。

## 1. 依据

| 来源 | 要点 |
|---|---|
| ADRV9009 DS p99 | 上电：DIG 与模拟 1.3 V 同时上，或 DIG 先上；之后 1.8 V / 3.3 V / DES / SER；INTERFACE 任意 |
| ADRV9009 DS p106–107、Fig. 437 | 每个电源域从 1.3 V 模拟平面经 0 Ω（或 0.1 / 1 Ω）单独地屏蔽走线；INTERFACE、3.3 V 经磁珠；每脚 ≥ 100 nF |
| UG-1295 p115 | RF_SYNTH、CLOCK_SYNTH、RF_LO 与 VDDA_1P3_ANALOG 隔离 |
| ADRV9009-ZU11EG SOM（`hardware/imports/adrv9009-zu11eg/som/`） | `ADP5054` → 1.65 V → `ADP1763-1.3`（U23 / U24）；`ADM7154-1.8`（U22 / U43）；DIG 独立 buck |
| `docs/datasheet/ADP1763/adp1763.pdf` | VIN 1.10–1.98 V；3 A；2 µVrms；PSRR（3 A，VIN 1.7 V）59 dB @ 10 kHz、43 dB @ 100 kHz、37 dB @ 1 MHz；压差 95 / 145 mV @ 3 A；EN / PG 绝对最大 3.96 V；θ<sub>JA</sub> 51 °C/W |
| `docs/datasheet/ADM7154/adm7154.pdf` | VIN 2.3–5.5 V；600 mA；0.9 µVrms；PSRR 90 dB（200 Hz–200 kHz）、63 dB @ 1 MHz；C<sub>IN</sub> / C<sub>REG</sub> / C<sub>OUT</sub> ≥ 10 µF，C<sub>BYP</sub> / C<sub>REF</sub> 1 µF；EN 绝对最大 7 V；θ<sub>JA</sub> 36.7 °C/W |

## 2. 新电源树（03 页）

```
SYS ─┬─ TPS62916（U0301，1 MHz，RF_EN）→ 1P3_RF 1.310 V → FB0301 BLM31KN121 → VDDD1P3_DIG（9009 数字独占）
     ├─ TPS62913 #4（U0311，1 MHz，RF_EN）→ 1V65_PRE 1.659 V（5.36k / 4.99k）
     │     └ FB0302 BLM31KN121 → 1V65_LDO → ADP1763-1.3（U0312，EN←PG_1P3）→ VDDA1P3_ANLG
     │           ├ 0 Ω ×3 → VDDA1P3_BB / RX_TX / DES
     │           ├ FBMJ2125HS420（FB0303）→ VDDA1P3_SER
     │           ├ 0 Ω（+ 0.1 Ω DNP 测流位）→ VDDA1P3_RX_RF / RF_LO
     │           └ 0 Ω ×6 → VDDA1P3_RF_SYNTH / CLOCK_SYNTH / AUX_SYNTH / RF_VCO_LDO / CLOCK_VCO_LDO / AUX_VCO_LDO（新增）
     ├─ TPS62913 #1（U0303，1 MHz）→ 2V5_PRE 2.515 V（10.7k / 4.99k，原 2V1_PRE）
     │     ├ ADM7154-1.8（U0305，EN←PG_1P3A）→ 1.8V_TX
     │     ├ ADM7154-1.8（U0306，EN←PG_1P3A）→ 1.8V_BB → FB0305 BLM18KG471 → VDD_INTERFACE
     │     └ NCV59744（U0307，EN←PG_2V5，VBIAS 3V6_PRE）→ 1.8V_AD9545
     └─ TPS62913 #2 → 3V6_PRE → NCV59744 ×3（3P3V_CLK1 / VCXO EN←PG_1P3A；OCXO EN←OCXO_EN）
```

`2V5_PRE` 提到 2.5 V 是因为 `ADM7154` VIN ≥ 2.3 V（UVLO 上升 2.29 V）；`NCV59744`（AD9545）在 2.5 V 输入下照常工作（VBIAS − VOUT = 1.8 V ≥ 1.62 V）。

## 3. 时序

1. `RF_EN` 同时开 `U0301`（DIG）与 `U0311`（1V65）。两颗 PG 开漏线与成 `PG_1P3`（一只 47k 上拉到 PG_PU ≈ 3.0 V）。
2. `PG_1P3` → `ADP1763` EN；软启 C<sub>SS</sub> 10 nF ≈ 0.6 ms。DIG 先于或同时于模拟 1.3 V，满足 DS p99。
3. `ADP1763` PG → `PG_1P3A`（47k 上拉）→ `ADM7154` ×2 + `3P3V_CLK1` + `3P3V_VCXO` EN。1.8 V / 3.3 V 在 1.3 V 之后。
4. `VDD_INTERFACE` 跟 `1.8V_BB`，`RF_EN` 前仍为 0（io-interface-audit #12 不变）。

## 4. 预算与热

| 器件 | 输入 → 输出 | 电流（最坏） | 功耗 | 温升（θ<sub>JA</sub>） |
|---|---|---|---|---|
| ADP1763 | 1.64 V（扣磁珠 19 mV）→ 1.30 V | 2.07 A | 0.70 W | +36 °C（51 °C/W，需 EP 多过孔接地平面） |
| ADM7154 TX | 2.515 → 1.8 V | 0.455 A | 0.33 W | +12 °C |
| ADM7154 BB | 2.515 → 1.8 V | 0.08 A | 0.06 W | 可忽略 |
| NCV59744 AD9545 | 2.515 → 1.8 V | 0.44 A | 0.31 W | 与原 2.1 V 时相比 +0.18 W |

- `ADP1763` 余量：1.64 − 1.30 = 340 mV > 145 mV（3 A 最坏压差）。
- `TPS62916` 负载降到 DIG 1.54 A；`TPS62913` #4 负载 2.07 A（3 A 器件）。
- `2V5_PRE` 总负载 ≈ 1.0 A，与原 2V1 相同；buck 输入功率因预轨升高增加约 0.4 W 量级，由 LDO 发热吸收。

## 5. 去耦（09 页）

每个合成器 / VCO 网 100 nF + 1 µF（RF_VCO_LDO 两球 2 × 100 nF）；`VDDA1P3_ANLG` 汇流点 10 µF + `ADP1763` 输出 22 µF；`VDD_INTERFACE` 100 nF（CS 上拉与 `74LVC1G125` 也挂此网）。

## 6. 料号与器件编号

| 位号 | 料号 | 变化 |
|---|---|---|
| U0311 | `TPS62913RPUR` | 新增（TPS62913 共 4 颗），L0305 2.2 µH ~~`74438356022`~~ → `DFE322520FD-2R2M=P2`（10-10，`compact-parts-eval-2026-10-10.md` §2.2） |
| U0312 | `ADP1763ACPZ-1.3-R7`（JLC C658958） | 新增；封装 `VQFN-16-1EP_3x3mm_P0.5mm_EP1.6x1.6mm` |
| U0305 / U0306 | `ADM7154ACPZ-1.8-R7`（JLC C207443） | 由 `NCV59744` 改；封装 `DFN-8-1EP_3x3mm_P0.5mm_EP1.65x2.38mm` |
| FB0305 | `BLM18KG471SN1D` | 新增（1.8V_BB → VDD_INTERFACE） |
| `NCV59744` | — | 6 → 4 颗 |

03 页电容多了 12 颗，04 页电容起号 C0450 → C0465、05 页 C0500 → C0510（只改位号，电路不变）。

## 7. 未决

- ~~`ADP1763` EP 焊盘 1.6 × 1.6 取自 SOM BOM 焊盘名，ADI CP-16-22 封装图下载失败，下单前须对图核~~ → 10-10 晚已按 DS Rev E p21 CP-16-22 核过，PASS（[`footprint-audit`](footprint-audit-2026-10-08.md) §5.1 末）。
- JLC 两颗 ADI LDO 库存偏少，下单前复查或客供。
- 首板测 LO 杂散（±1 MHz 及谐波）与 `VDDA1P3_ANLG` 纹波；`FB0302` + 22 µF 谐振若明显，再加 RC 阻尼。
- `ADP1763` 0.7 W：布局时 EP 下打满过孔连内层地，远离 9009 / AD9528 热敏区。
- PCB：自动试排在 100 × 98 mm 放不下 6 颗 12 页器件（100 × 99 可放）。~~用户定：板框保持 100 × 98，PCB 不重排~~ → **10-10 晚用户要求尽可能缩板，整板重建为 86 × 93 mm（10-11 再缩到 82 × 96）**，U0311 / U0312 / L0305 / FB0305 等新器件已按当前网表全部入板，见 [`board-outline-floorplan-2026-10-10.md`](board-outline-floorplan-2026-10-10.md)。
