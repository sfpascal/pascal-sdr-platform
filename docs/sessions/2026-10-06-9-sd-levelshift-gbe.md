# 2026-10-06（9）TF 卡电平转换器评估 + 扩展板网口路径

目标：开发板必装 TF 卡、扩展板后续可能有千兆网口，评估电平转换器件及对 MIO 的影响。

## 结论与约束

- MIO 统一 1.8 V，TF 卡初始化必须 3.3 V，SD 启动只能 SD1-LS（1110）+ SD 3.0 电平转换器，占 MIO39–51。
- 推荐 Nexperia **`NXS0506GU`**（XQFN16 0.4 mm）：自动方向、SDR104 208 MHz、内置 70 kΩ 上拉/串阻/EMI/ESD；车规需求则用 `NXS0506GU-Q100`。WLCSP 版 `NXS0506UP`（0.35 mm）不选。
- 排除：`TXS0206A`（60 MHz）、`IP4856CX25`（停产）。备选 TI `SN74AXC4T774` + `SN74AXC2T45`（用 MPSoC DIR 脚，料多）。
- 外围必须：VCCB 3.3/1.8 V 选择器（SEL 控制，复位默认 3.3 V）；卡 VDD 负载开关（SD1 bus power 控制，下拉；保证软重启后卡重新上电）。两颗均未选型，不臆造型号。
- DIR 脚（MIO40–42）悬空或 100 kΩ 下拉，不能他用。首版先跑 HS 50 MHz，SDR104 作为 bring-up 验证项。
- MIO：SD1-LS 后约 77/78。网口三条路：MIO RGMII / **EMIO + PL GMII-to-RGMII（推荐，回收 14 根）** / 空闲 PS-GTR 做 SGMII（需 125 MHz 级参考时钟，待核）。

## 用户决定

- 转换器锁 **`NXS0506GU`**（不用 Q100）。
- 网口锁 **G2**：GEM → EMIO → PL GMII-to-RGMII → HP bank 1.8 V → B2B；规格书 §3.3 表中 GEM 行改 0 MIO，MIO 余约 15 根。

## 文件

- 新建 `docs/specs/sd-levelshift-gbe-2026-10-06.md`
- 新建 `docs/datasheet/NXS0506/README.md`（PDF 因 Nexperia 站 TLS 失败未入库）
- 修改 `docs/specs/handheld-terminal-min-system.md`（§3.3 约束、§4.2 TF）
- 索引：`docs/specs/README.md`、`docs/CATALOG.md`、`docs/datasheet/README.md`

## 待办

- 扩展 B2B 引脚表中给 RGMII/MDIO 指定 HP bank（与其它 PL I/O 同 bank 成组）。
- 手动下载 NXS0506 规格书与 AN90037 入库；确认后建符号与封装。
- 选型 VCCB 选择器、卡 VDD 负载开关；Vivado 中读出 SEL / bus power 的 MIO 号与极性。
