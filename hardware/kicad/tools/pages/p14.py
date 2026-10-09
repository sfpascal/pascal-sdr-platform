"""Page 14: mechanical — 安装孔、屏蔽罩、测试点、基准点（无电气器件）。"""
from pagekit import Page, g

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
    pg.box(g(14), g(130), g(200), g(220), "基准点 / 测试点")
    pg.text("Fiducial ×3（对角+中心偏置）；TP 网名随电源/时钟页", g(20), g(160), size=1.5)
    pg.text("屏蔽罩焊盘：MPSoC / 9009 / AD9528 岛（尺寸壳体定稿后回填）", g(20), g(180), size=1.5)
    pg.box(g(210), g(28), g(330), g(220), "板框 / 壳体接口")
    pg.text("外形：近正方形 95–105 mm", g(220), g(60), size=1.5)
    pg.text("RF 口坐标：待用户（不影响电原理）", g(220), g(90), size=1.5)
    pg.text("FX23L / M.2 / Type-C / SSMP 开孔对齐壳体", g(220), g(120), size=1.5)
    return pg
