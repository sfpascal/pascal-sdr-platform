"""Page 10: ADRV9009 RF — unit 1 + TCM1-83X+ ×6 + JL-SSMP ×7（ORx 器件 DNP）。

π 匹配位按 DNP 占位；天线频段待定不影响原理图结构。
"""
import symgeom
from pagekit import C0402, R0402, Page, g

RC_START = (1100, 1100)
FP_9009 = "pascal:ADI_BC-196-13_CSP-BGA-196_12x12mm_Layout14x14_P0.8mm_Pad0.3556mm_NSMD"
FP_TCM = "RF_Mini-Circuits:Mini-Circuits_DB1627"
FP_SSMP = "pascal:RF_GPPO_Gwave_GPPO-JHD12_EdgeNotch_3.15x4.2mm"  # 同外形 JL-SSMP-JHD02B
U = "pascal:ADRV9009BBCZ"


def draw(sheet, inst):
    pg = Page(sheet, inst, RC_START)
    pg.text("ADRV9009 射频：TCM1-83X+ ×6 + π DNP；座 GPPO-JHD12 / JL-SSMP-JHD02B ×7（ORx 链 DNP）。",
            g(16), g(16), size=1.5)

    pg.box(g(14), g(24), g(140), g(150), "U0901 单元1 — RF 口")
    U1 = pg.part(U, g(70), g(90), "U0901", "ADRV9009BBCZ", FP_9009, unit=1, label_side="t")
    t1 = {}
    for num, nm, _et, u, *_ in symgeom.pins(U):
        if u != 1:
            continue
        m = {
            "TX1_OUT+": "TX1_P", "TX1_OUT-": "TX1_N",
            "TX2_OUT+": "TX2_P", "TX2_OUT-": "TX2_N",
            "RX1_IN+": "RX1_P", "RX1_IN-": "RX1_N",
            "RX2_IN+": "RX2_P", "RX2_IN-": "RX2_N",
            "ORX1_IN+": "ORX1_P", "ORX1_IN-": "ORX1_N",
            "ORX2_IN+": "ORX2_P", "ORX2_IN-": "ORX2_N",
            "RBIAS": "ADRV_RBIAS",
        }
        t1[num] = m.get(nm)  # 其余 VTUNE / EXT_LO / AUX NC
    pg.pins(U1, t1, n=1, keep=tuple(k for k, v in t1.items() if v))
    pg.passive("R", g(110), g(50), "14.3k 1%", R0402, "ADRV_RBIAS", "GND")

    # chains — refs T101.. / J101..
    chains = [
        ("TX1", g(170), g(50), "TX1_P", "TX1_N", False),
        ("TX2", g(170), g(95), "TX2_P", "TX2_N", False),
        ("RX1", g(170), g(140), "RX1_P", "RX1_N", False),
        ("RX2", g(170), g(185), "RX2_P", "RX2_N", False),
        ("ORX1", g(170), g(230), "ORX1_P", "ORX1_N", True),
        ("ORX2", g(170), g(275), "ORX2_P", "ORX2_N", True),
    ]
    # fix refs manually in loop
    for i, (tag, x, y, p, n, dnp) in enumerate(chains, start=1):
        pg.box(x - g(8), y - g(18), x + g(70), y + g(18), tag + (" DNP" if dnp else ""))
        T = pg.part("pascal:TCM1-83X+", x + g(16), y, f"T100{i}", "TCM1-83X+", FP_TCM, dnp=dnp)
        mid, ant = f"{tag}_BAL", f"{tag}_ANT"
        pg.pins(T, {"3": p, "2": n, "5": mid, "4": "GND", "1": None, "6": None},
                n=1, keep=("3", "2", "5", "4"))
        pg.passive("C", x + g(36), y - g(8), "DNP", C0402, mid, ant, dnp=True)
        pg.passive("C", x + g(36), y + g(8), "DNP", C0402, ant, "GND", dnp=True)
        pg.passive("R", x + g(48), y, "0 DNP", R0402, mid, ant, dnp=True)
        J = pg.part("Connector:Conn_Coaxial", x + g(62), y, f"J100{i}", "JL-SSMP-JHD02B", FP_SSMP, dnp=dnp)
        pg.pins(J, {"1": ant, "2": "GND"}, n=1)

    # 7th connector = RB/spare already on 04/11; optional cal port
    pg.box(g(14), g(160), g(140), g(210), "校准 / 备用 SSMP（可选）")
    J7 = pg.part("Connector:Conn_Coaxial", g(50), g(185), "J1007", "JL-SSMP-JHD02B", FP_SSMP, dnp=True)
    pg.pins(J7, {"1": None, "2": "GND"}, n=1, keep=("2",))
    pg.text("ORx 巴伦+座 DNP；π 全 DNP 待天线频段", g(18), g(204), size=1.27)
    return pg
