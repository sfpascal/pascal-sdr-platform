"""Page 13: M.2 NVMe + FX23L-60S ×2（精确脚号 per connectors-fpc-b2b-fan §2.1）。"""
from pagekit import C0402, R0402, Page, g

RC_START = (1400, 1400)
FP_M2 = "pascal:TE_M.2_1-2199230-x_M-Key_Socket_H4.2mm"
FP_FX = "pascal:Hirose_FX23L-60S-0.5SV"
FP_1T45 = "pascal:TI_DBV0006A_SOT-23-6"
U_FX = "pascal:FX23L-60S-0.5SV"
U_M2 = "Connector:Bus_M.2_Socket_M"


def _gnd_slots(n, step=3, start=1):
    return {start + i * step for i in range(n)}


def j1301_signal_table():
    """42×1.8 V I/O + VCCO_66 + 17×GND → pins 1–60."""
    sig = [
        "RGMII.RXC", "RGMII.RX_CTL", "RGMII.RXD0", "RGMII.RXD1", "RGMII.RXD2", "RGMII.RXD3",
        "RGMII.TXC", "RGMII.TX_CTL", "RGMII.TXD0", "RGMII.TXD1", "RGMII.TXD2", "RGMII.TXD3",
        "RGMII.MDC", "RGMII.MDIO",
    ]
    for n in list(range(1, 13)) + [16, 17]:
        sig.append(f"B2B_HP66.L{n}P")
        sig.append(f"B2B_HP66.L{n}N")
    assert len(sig) == 42
    gnd = _gnd_slots(17, step=3, start=1)  # 1,4,…,49
    vio = 60
    t, si = {}, 0
    for p in range(1, 61):
        if p in gnd:
            t[str(p)] = "GND"
        elif p == vio:
            t[str(p)] = "1.8V_DIG"
        else:
            t[str(p)] = sig[si]
            si += 1
    assert si == 42
    return t


def j1302_signal_table():
    """GTR3 + HD45/46 + VCCO_HD + GND → pins 1–60（§2.1 高速区靠 1 号端）。"""
    t = {
        "1": "GND", "2": "GTR3.TX_P", "3": "GTR3.TX_N", "4": "GND",
        "5": "GTR3.RX_P", "6": "GTR3.RX_N", "7": "GND",
        "31": "GND", "32": "GTR3.REFCLK_P", "33": "GTR3.REFCLK_N", "34": "GND",
    }
    low = []
    for n in range(1, 13):
        low.append(f"B2B_HD45.L{n}P")
        low.append(f"B2B_HD45.L{n}N")
    for n in range(1, 7):
        low.append(f"B2B_HD46.L{n}P")
        low.append(f"B2B_HD46.L{n}N")
    low.append("VCCO_HD_3V3")
    assert len(low) == 37
    free = [p for p in list(range(8, 31)) + list(range(35, 61)) if str(p) not in t]
    # 12 GND among free; rest = 37 low-speed
    gnd_free = set(free[i] for i in range(0, 36, 3)[:12])  # 12 slots
    assert len(gnd_free) == 12
    li = 0
    for p in free:
        if p in gnd_free:
            t[str(p)] = "GND"
        else:
            t[str(p)] = low[li]
            li += 1
    assert li == 37 and len(t) == 60
    return t


def fx_power_table():
    return {"P1": "SYS", "P3": "SYS", "P2": "3.3V_DIG", "P4": "5V_DIG",
            "MP": "GND"}


def m2_table():
    """Key-M ×2：lane0/1 ↔ PCIE；电源 3V3_SSD；控制 M2.*。"""
    t = {
        "2": "3V3_SSD", "4": "3V3_SSD", "12": "3V3_SSD", "14": "3V3_SSD",
        "16": "3V3_SSD", "18": "3V3_SSD", "70": "3V3_SSD", "72": "3V3_SSD", "74": "3V3_SSD",
        "1": "GND", "3": "GND", "9": "GND", "15": "GND", "21": "GND", "27": "GND",
        "33": "GND", "39": "GND", "45": "GND", "51": "GND", "57": "GND",
        "71": "GND", "73": "GND", "75": "GND",
        # M.2 规范以主机为视角：49/47、37/35 = PET = 主机 TX（经 220 nF）；
        # 43/41、31/29 = PER = 主机 RX，模块侧隔直，主板不再串联电容。
        "49": "M2_PET0_P", "47": "M2_PET0_N",
        "43": "PCIE.RX0_P", "41": "PCIE.RX0_N",
        "37": "M2_PET1_P", "35": "M2_PET1_N",
        "31": "PCIE.RX1_P", "29": "PCIE.RX1_N",
        "55": "M2.REFCLK_P", "53": "M2.REFCLK_N",
        "50": "M2_PERST_3V3", "52": "M2_CLKREQ_N",
    }
    assert t["49"] == "M2_PET0_P" and t["47"] == "M2_PET0_N"
    assert t["37"] == "M2_PET1_P" and t["35"] == "M2_PET1_N"
    assert t["43"] == "PCIE.RX0_P" and t["41"] == "PCIE.RX0_N"
    assert t["31"] == "PCIE.RX1_P" and t["29"] == "PCIE.RX1_N"
    assert "M2_PERST" not in t["49"] and "M2_PERST" not in t["43"]
    for num, nm, *_ in __import__("symgeom").pins(U_M2):
        if num not in t:
            t[num] = None
    return t


def draw(sheet, inst):
    pg = Page(sheet, inst, RC_START)
    pg.text("M.2 2230 M-key + FX23L×2。脚号：connectors-fpc-b2b-fan §2.1；GTR3 AC 靠连接器。",
            g(16), g(16), size=1.5)

    # --- M.2 ---
    pg.box(g(14), g(24), g(200), g(130), "J1303 M.2 Key-M（TE 1-2199230-5）")
    M = pg.part(U_M2, g(90), g(78), "J1303", "1-2199230-5", FP_M2, label_side="t")
    mt = m2_table()
    pg.pins(M, mt, n=1, keep=tuple(mt.keys()))
    pg.passive("C", g(28), g(40), "10uF/10V", C0402, "3V3_SSD", "GND")
    pg.passive("C", g(44), g(40), "100nF/10V", C0402, "3V3_SSD", "GND")
    pg.passive("R", g(160), g(50), "10.0k", R0402, "M2_PERST_3V3", "GND")
    pg.text("CLKREQ# 10k→3V3_SSD，不接 MIO（防倒灌）", g(150), g(104), size=1.27)
    for k, (lane, pol) in enumerate((("0", "P"), ("0", "N"), ("1", "P"), ("1", "N"))):
        pg.passive("C", g(170), g(70 + 7 * k), "220nF/16V", C0402, f"PCIE.TX{lane}_{pol}",
                   f"M2_PET{lane}_{pol}", horiz=True)
    pg.text("主机 TX AC 220 nF（模块 TX 的 AC 在模块上）", g(150), g(100), size=1.27)

    # PERST 1.8→3.3
    pg.box(g(210), g(24), g(318), g(90), "PERST# LVC1T45（1.8→3V3_SSD）")
    L = pg.part("Logic_LevelTranslator:SN74LVC1T45DBV", g(250), g(55), "U1301",
                "SN74LVC1T45DBVR", FP_1T45, dy=7.62)
    # VCCA / VCCB sit one pin apart: stagger the stubs so the two rail names do not overlap
    pg.conn(L, "1", "1.8V_DIG", 1)
    pg.conn(L, "6", "3V3_SSD", 4)
    pg.pins(L, {"2": "GND",
                "3": "M2.PERST_N", "4": "M2_PERST_3V3", "5": "1.8V_DIG"},
            n=1, keep=("3", "4", "5"))
    pg.text("PERST#≥100 ms；REFCLK=9FGV DIF1 直连（无 AC）", g(214), g(82), size=1.27)

    # --- J1301 ---
    pg.box(g(14), g(140), g(200), g(320), "J1301 FX23L — bank66 + RGMII（1.8 V）")
    t1 = j1301_signal_table()
    J1 = pg.part(U_FX, g(90), g(230), "J1301", "FX23L-60S-0.5SV", FP_FX, unit=1, label_side="t")
    # 信号/地交错，禁止 side-tie
    pg.pins(J1, t1, n=1, keep=tuple(t1.keys()))
    J1p = pg.part(U_FX, g(170), g(160), "J1301", "FX23L-60S-0.5SV", FP_FX, unit=2, label_side="t")
    pw = fx_power_table()
    pg.pins(J1p, pw, n=1, keep=tuple(pw.keys()))

    # --- J1302 ---
    pg.box(g(210), g(100), g(400), g(320), "J1302 FX23L — HD45/46 + GTR3（3.3 V）")
    J2 = pg.part(U_FX, g(300), g(210), "J1302", "FX23L-60S-0.5SV", FP_FX, unit=1, label_side="t")
    t2 = j1302_signal_table()
    # GTR TX / REFCLK go through AC caps — connector-side nets
    t2c = dict(t2)
    t2c["2"] = "GTR3_TX_P_J"
    t2c["3"] = "GTR3_TX_N_J"
    t2c["32"] = "GTR3_REFCLK_P_J"
    t2c["33"] = "GTR3_REFCLK_N_J"
    pg.pins(J2, t2c, n=1, keep=tuple(t2c.keys()))
    J2p = pg.part(U_FX, g(370), g(120), "J1302", "FX23L-60S-0.5SV", FP_FX, unit=2, label_side="t")
    pg.pins(J2p, pw, n=1, keep=tuple(pw.keys()))
    pg.text("F15=COLD: J1301/J1302 COLD PLUG ONLY; NO LIVE INSERT; NO BACKFEED", g(214), g(92), size=1.2)

    # AC coupling near J1302
    pg.box(g(210), g(324), g(400), g(380), "GTR3 AC（TX 0.1 µF @座；REFCLK 0.01 µF @MPSoC 侧见 08）")
    pg.passive("C", g(240), g(348), "100nF/10V", C0402, "GTR3.TX_P", "GTR3_TX_P_J")
    pg.passive("C", g(270), g(348), "100nF/10V", C0402, "GTR3.TX_N", "GTR3_TX_N_J")
    pg.passive("C", g(310), g(348), "10nF/10V", C0402, "GTR3.REFCLK_P", "GTR3_REFCLK_P_J")
    pg.passive("C", g(340), g(348), "10nF/10V", C0402, "GTR3.REFCLK_N", "GTR3_REFCLK_N_J")
    pg.text("RX AC 在扩展板发送端；P1+P3=SYS / P2=3.3V_DIG / P4=5V_DIG", g(214), g(372), size=1.27)

    pg.passive("R", g(160), g(116), "10.0k", R0402, "3V3_SSD", "M2_CLKREQ_N")
    return pg
