# Hirose DM3AT microSD 卡座

| 文件 | 内容 |
|------|------|
| `DM3AT-SF-PEJM5_CL06090031000_2d.pdf` | **现行** 2D 图纸 EDC-325165-00-00 rev 4（图章 2026-10-01，6 页，扫描图无文字层）：p1 外形 + **推荐 PCB 焊盘与禁布区** + 卡检测开关；p2 卷带 + 回流曲线；p3 触点时序、点胶区、壳体可压区；p5 注意事项 |
| `DM3AT_SF_PEJM5_CL0609_0031_0_00_2DDrawing_0000947170.pdf` | 同一图纸的旧下载件（图章 2026-08-01），内容同上，仅备查 |
| `430_19009_E.pdf` | Hirose PCN 430-19009（2019）：DM3 等系列批号标记由油墨/热印改为激光，**不影响性能与封装** |

- 来源：Hirose 官网 <https://www.hirose.com/en/product/p/CL0609-0031-0-00>（2026-10-06 用户手动下载；版权归 Hirose）。
- 本板锁定 `DM3AT-SF-PEJM5`：8 触点按压弹出，卡检测常开（插卡闭合），高 1.68 mm，1 万次，0.5 A，−25~85 °C。
- 回流：峰值 250 °C max、230 °C 以上 50 s、预热 150–200 °C 90–120 s，**最多 2 次**；钢网 0.12 mm。
- 不要整体清洗（弹出机构）；点胶只能在 p3 指定区域。
- KiCad 官方库：符号 `Connector:Micro_SD_Card_Det_Hirose_DM3AT`，封装 `Connector_Card:microSD_HC_Hirose_DM3AT-SF-PEJM5`（含 STEP）。2026-10-06 按 p1 推荐焊盘逐项核对，**焊盘与 5 个 F.Cu 禁布区全部一致**，可直接使用。仅右下屏蔽焊盘缺图纸上的 C0.15 倒角（可忽略），封装描述误写 “push-pull”（实为 push-push）。
- 3D：用 KiCad 官方 `${KICAD10_3DMODEL_DIR}/Connector_Card.3dshapes/microSD_HC_Hirose_DM3AT-SF-PEJM5.step`（随 KiCad 10 安装，官方封装已挂）。Hirose 原厂 IGES（`DM3AT-SF-PEJM5_CL06090031000_3diges.zip`，2026-10-07 用户提供）**不入库**：附带 `Read me.pdf` 规定 3D 模型不得分发 / 发布 / 修改，仅限个人非商业使用；本地参考件放 `D:\pascal-build\dm3at\`。
- 见 `docs/specs/handheld-terminal-min-system.md` §4.2、`docs/specs/sd-levelshift-gbe-2026-10-06.md`。
