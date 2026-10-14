"""Page 14: mechanical — 安装孔、屏蔽罩、测试点、基准点（无电气器件）。"""
from pagekit import Page, g

TP_RAILS = (
    "SYS", "5V_DIG", "3.3V_DIG", "1.8V_DIG", "1.1V", "3.3V_ALWAYS", "1V8_AON", "VCCO_HD_3V3",
    "VCCINT", "VCC_PSINTFP", "VCC_PSINTLP", "VCCINT_IO", "VCCINT_VCU", "VCC_PSPLL",
    "MGTAVCC", "MGTAVTT", "PS_MGTRAVCC", "3V6_PRE", "2V5_PRE", "1P3_RF", "1V65_PRE", "VDDA1P3_ANLG",
    "1.8V_TX", "1.8V_BB", "1.8V_AD9545", "3P3V_CLK1", "3P3V_VCXO", "3P3V_OCXO", "3V3_SSD",
    "GND", "GND", "GND", "GND",
)

RC_START = (1500, 1500)


def draw(sheet, inst):
    pg = Page(sheet, inst, RC_START)
    pg.text("机械：安装孔 / 屏蔽罩焊盘 / 测试点 / 基准点。板框约 95–105 mm 近正方形。",
            g(16), g(20), size=1.5)
    pg.box(g(14), g(28), g(200), g(120), "M2 铜柱 ×5（⌀2.2 孔 / ⌀4.0 焊盘接 GND）")
    for i, name in enumerate(("MH1", "MH2", "MH3", "MH4", "MH5")):
        mh = pg.part("Mechanical:MountingHole_Pad", g(36 + i * 34), g(70), name, "M2",
                     "MountingHole:MountingHole_2.2mm_M2_Pad_Via")
        pg.conn(mh, "1", "GND")
    pg.text("MH1–4 扩展板四角，MH5 两座之间；定位非对称（偏 3 mm）", g(20), g(100), size=1.27)
    pg.box(g(14), g(130), g(200), g(220), "基准点 / 屏蔽罩")
    # FID1–3 正面全局；FID4–6 背面全局；FID7–8 XAZU 局部；FID9–10 ADRV9009 局部
    for i in range(10):
        col, row = i % 5, i // 5
        pg.part(
            "Mechanical:Fiducial",
            g(28 + col * 34),
            g(148 + row * 28),
            f"FID{i + 1}",
            "Fiducial",
            "Fiducial:Fiducial_1mm_Mask2mm",
        )
    pg.text(
        "Fiducial ×10：全局 F×3+B×3，局部 U0501×2 + U0901×2（⌀1 mm / 开窗 2 mm）",
        g(20),
        g(205),
        size=1.27,
    )
    pg.text("屏蔽罩焊盘：MPSoC / 9009 / AD9528 岛（尺寸壳体定稿后回填）", g(20), g(214), size=1.27)
    pg.box(g(210), g(28), g(330), g(220), "板框 / 壳体接口")
    pg.text("外形：近正方形 95–105 mm", g(220), g(60), size=1.5)
    pg.text("RF 口坐标：待用户（不影响电原理）", g(220), g(90), size=1.5)
    pg.text("FX23L / M.2 / Type-C / SSMP 开孔对齐壳体", g(220), g(120), size=1.5)

    # Ø0.50 mm round pads. Order of TP_RAILS is frozen: TP1401–TP1433 stay on those nets.
    more = (
        "VIN", "5V_BIAS", "PG_PU", "VDDD1P3_DIG", "1V65_LDO", "VDDA_3P3", "VDD_INTERFACE",
        "VDDA1P3_BB", "VDDA1P3_RX_TX", "VDDA1P3_DES", "VDDA1P3_SER", "VDDA1P3_RX_RF", "VDDA1P3_RF_LO",
        "VDDA1P3_RF_SYNTH", "VDDA1P3_CLOCK_SYNTH", "VDDA1P3_AUX_SYNTH",
        "VDDA1P3_RF_VCO_LDO", "VDDA1P3_CLOCK_VCO_LDO", "VDDA1P3_AUX_VCO_LDO",
    )
    items = [(f"TP{1401 + i}", net) for i, net in enumerate(TP_RAILS)]
    items += [(f"TP{1434 + i}", net) for i, net in enumerate(more)]
    cols = 9
    rows = (len(items) + cols - 1) // cols
    pg.box(g(14), g(228), g(330), g(244 + 30 * rows), "电源测试点（Ø0.50 mm，上电时序 / 纹波探测）")
    for i, (ref, net) in enumerate(items):
        pg.tp(g(30 + 34 * (i % cols)), g(250 + 30 * (i // cols)), ref, net)
    return pg
