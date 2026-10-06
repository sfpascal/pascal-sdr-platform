# 2026-10-06 会话 3：122.88 MHz VCXO 选型（CDI 页面 + Crystek）

- **日期**：2026-10-06
- **标题**：VCXO Crystek / CDI 选型与相噪评估
- **目标**：在用户给的 CDI VCXO 页面上找一颗买得到、相噪不劣于 Taitien A0145 的 122.88 MHz VCXO 给 AD9528 PLL1，只出推荐，不改锁。

## 做了什么

1. 用 curl 抓取 CDI 页面全部 5 页（107 条）并解析。**页面上没有 Crystek**，厂商只有 Mercury / Tai-Saw / Taitien。122.88 MHz 的料共 5 颗：`VTEMALJANF`（现锁）、`VLEUWLJTNF`、`VKESAIVATNF`、`VKJSACLATNF`、`VTJSACVATNF`；详情页都显示库存 0、需询价。
2. 从 CDI 下载 Taitien XO-0171（VLEU）、XO-0121（VLCU）、XO-0053（VT 标准型 LVPECL/LVDS）规格书。
3. 用户要 Crystek，于是转到 Crystek 官网 VCXO 列表（25 个型号），筛出能做 122.88 MHz 的 3.3 V 型号，下载 CVHD-950、CVPD-922、CVHD-037X、CVPD-037X、CVPD-920 规格书。
4. 读规格书：CVHD-950 p1 有 `CVHD-950X-122.880` 实测曲线（−114.3 / −138.5 / −152.9 / −161.4 dBc/Hz @100 Hz/1k/10k/100k，43.8 fs）；CVPD-922 p1 有 122.880 MHz 实测曲线（−114.7 / −143.2 / −154.1 / −160.1，66 fs）；VLEU 给 100 MHz 的 Max 值（−115 / −140 / −160 / −168）。
5. 相噪评估：用 CVHD-950 单体实测和 AD9528 Fig 12 / Fig 16 相减，得到 AD9528 自身附加噪声，再与各候选叠加，估算经 AD9528 后的 122.88 MHz、DEV_CLK 245.76 MHz 和 2.4576 GHz 本振相噪，对比 A0145（Fig 13）、CVHD-950（Fig 12）和现锁 VTEMALJANF。
6. 用浏览器查 Digi-Key：`CVHD-950X-122.880` 有 3,820 片现货，$24.39 @1；`CVHD-037X-122.88` 有 535 片现货，$20.62；CVPD-922 的 122.88 MHz 不在 Digi-Key。Mouser 打不开；VLEU 在 Digi-Key 的查询被 Cloudflare 拦下。

## 决策与约束

- **推荐首选 Crystek `CVHD-950X-122.880`**：它是 AD9528 手册的基准 VCXO，相噪达标（PLL1 直出比 A0145 好 3.4–9.4 dB），Digi-Key 有现货，输出是 3.3 V CMOS，与现锁 VTEM 的单端直连接法相同。代价：14.2 × 9.14 × 5.3 mm、4 焊盘，没有 E/D 脚，VC 输入阻抗 51 kΩ，`VCXO_VT` 串阻要 ≤ 1 kΩ。
- 备选 1：Taitien `VLEUWLJTNF-122.880000`。相噪按 Max 值也达标，高 3.6 mm，但牵引 ±25 ppm 与总稳定度 ±25 ppm 相同、余量为零，三处数据（规格书 / 编码表 / CDI）互相矛盾，且库存 0。
- 备选 2：Crystek `CVPD-922X-122.880`（LVPECL，须 AC 耦合，88 mA，分销商没有）。
- `CVHD-037X-122.88` 与 VTEM 同焊盘同脚位，但 100 Hz / 1 kHz 处不达标，只能算比 VTEM 好的“同焊盘改善款”。
- 页面上的 VK / VT 标准型因温度、供电或相噪被排除。
- **按用户要求不改锁、不改 KiCad 库**（`gen_pascal_lib.py` 未动），现锁仍为 `VTEMALJANF-122.880000`。没有提交 git。

## 改动文件

- 新增 `docs/specs/vcxo-crystek-cdi-2026-10-06.md`（评估：结论、候选对比、AD9528 对照、相噪表、接法、厂家问题、门禁）
- 新增 `docs/datasheet/Crystek-VCXO/`：`CVHD-950.pdf`、`CVPD-922.pdf`、`CVHD-037X.pdf`、`CVPD-037X.pdf`、`CVPD-920.pdf`、`README.md`
- 新增 `docs/datasheet/Taitien-VL/`：`XO-0171-VLEU-Type.pdf`、`XO-0121-VLCU-Type.pdf`、`README.md`
- 新增 `docs/datasheet/VTEM/XO-0053-VT-LVPECL-LVDS-Type.pdf`；修改 `docs/datasheet/VTEM/README.md`（加一行）
- 修改 `docs/datasheet/README.md`、`docs/specs/README.md`、`docs/CATALOG.md`（规格表、datasheet 表、会话区 `3-vcxo-crystek-cdi`）
- 新增本会话记录
- 临时文件在 `D:\pascal-build\crystek\`（抓取的网页、解析脚本、相噪计算脚本 `pn_calc.py`），不入库

## 待办 / 待确认

1. **用户拍板**：是否把 VCXO 从 `VTEMALJANF-122.880000` 改为 `CVHD-950X-122.880`；若改，需要：新建 9×14 4 焊盘封装和符号、删 `VCXO_EN`、更新功耗预算（25 mA max）、按 Kv = 25 ppm/V 重算 PLL1 环路、确认 5.3 mm 高度能放进壳体。
2. 是否同时做 CVHD-950 / VLEU 共用封装（脚序相同，焊盘行距不同）。
3. 问 Crystek：卷带料号与交期、0.15–3.15 V 内的最小牵引量和 Kv 范围、VC 输入阻抗结构、g 灵敏度、PSRR、有无更矮的同性能封装、CVPD-922X 的渠道。
4. 问 Taitien：VLEU 的牵引 / APR 以哪个为准、稳定度分项、122.88 MHz 实测相噪、交期与价格。
5. 下单前在 Digi-Key / Mouser 复查库存和价格。
