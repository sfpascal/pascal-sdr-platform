"""Pascal SDR 布局试排 + 板框求解（用 KiCad 自带 python 跑，需要 pcbnew + numpy）。

    "D:\\Program Files\\KiCad\\10.0\\bin\\python.exe" hardware/kicad/tools/floorplan_pcb.py [--size WxH] [--write]

流程：kicad-cli 导出网表 → 按真实封装 courtyard 建占位网格（正 / 背两面）→
固定件（射频座、Type-C、键、FX23L、XAZU、9009、M.2、F9P、安装孔）按已冻结边位放下 →
其余件按“已放邻居的网络质心”就近放（GND 与大网不计），小件允许背面 →
从大到小试板框，取全部能放下的最小近正方形。--write 时生成 pascal-sdr-min.kicad_pcb
（带网络、符号路径，可直接在 KiCad 里“从原理图更新 PCB”继续细排）。

这是可行性与板框依据，不是最终布局：射频分腔、BGA 扇出、等长都要人工细排。
"""
import argparse
import json
import math
import os
import re
import subprocess
import sys

import numpy as np
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
KDIR = os.path.dirname(HERE)
PRJ = os.path.join(KDIR, "pascal-sdr-min")
SCH = os.path.join(PRJ, "pascal-sdr-min.kicad_sch")
PCB = os.path.join(PRJ, "pascal-sdr-min.kicad_pcb")
PLIB = os.path.join(KDIR, "lib", "pascal.pretty")
KICAD = r"D:\Program Files\KiCad\10.0"
KLIB = os.path.join(KICAD, "share", "kicad", "footprints")
BUILD = os.environ.get("PASCAL_PCB_OUT", r"D:\pascal-build\pcb")

G = 0.25            # 网格 mm
EDGE = 0.5          # 普通件到板边
RF_CLR = 0.6        # 射频岛件之间额外留白
RFD = 30.0          # 射频岛深度（射频短边往里）
WALL = 1.2          # 分腔墙宽
BIG_NET = 40        # 超过这么多节点的网不参与就近
# 嘉立创 HDI 一阶（JLCH101611Y1-2116）工艺下限，见 docs/specs/jlcpcb-fab-reply-2026-09-23.md
HDI_RULES = {
    "min_clearance": 0.089,             # 3.5 mil，低于此加难度费
    "min_track_width": 0.089,
    "min_connection": 0.089,
    "min_via_diameter": 0.275,          # 激光孔 0.125 + 2 x 0.075
    "min_via_annular_width": 0.075,
    "min_microvia_diameter": 0.275,
    "min_microvia_drill": 0.125,
    "min_through_hole_diameter": 0.15,  # 埋 / 通孔 0.15 档
    "min_hole_clearance": 0.17,         # 内层线到孔边 6.7 mil
    "min_hole_to_hole": 0.25,
    "min_copper_edge_clearance": 0.3,
}
HDI_DEFAULT_CLASS = {"clearance": 0.1, "track_width": 0.1, "via_diameter": 0.45, "via_drill": 0.2,
                     "microvia_diameter": 0.275, "microvia_drill": 0.125}
BOT_MAX_AREA = 12.0
BOT_MAX_DIM = 4.6
ORIGIN = (100.0, 100.0)  # 板左上角在 KiCad 画布上的位置

RF_SHEETS = {"10_adrv9009_rf", "09_adrv9009_digital", "03_power_rf_clk", "04_clocks", "11_gnss"}
TOP_ONLY = re.compile(r"^(J|SW|D12|BT|Y04|T)")
BOT_FIXED = {"J1303", "U1102", "J0601", "BT1101", "BT1201"}


# ---------------------------------------------------------------- netlist
def export_netlist():
    os.makedirs(BUILD, exist_ok=True)
    net = os.path.join(BUILD, "pascal.net")
    subprocess.run([os.path.join(KICAD, "bin", "kicad-cli.exe"), "sch", "export", "netlist",
                    "--format", "kicadsexpr", "-o", net, SCH], check=True, capture_output=True)
    return net


def parse_net(path):
    t = open(path, encoding="utf-8").read()
    comp_sec = t.split("(libparts", 1)[0]
    comps = []
    for b in re.split(r"\n\s*\(comp\s", comp_sec)[1:]:
        g = lambda k, d="": (re.search(r'\(%s "([^"]*)"\)' % k, b) or [None, d])[1]
        sp = re.search(r'\(sheetpath\s*\(names "([^"]*)"\)\s*\(tstamps "([^"]*)"\)', b)
        # 多单元器件为 (tstamps "u1" "u2" …)，KiCad 新建封装取第一个
        tail = b[sp.end():] if sp else b
        ts = re.search(r'\(tstamps\s+"([^"]*)"', tail)
        comps.append(dict(ref=g("ref"), val=g("value"), fp=g("footprint"),
                          sheet=(sp.group(1).strip("/").split("/")[-1] if sp else "root"),
                          path=(sp.group(2) if sp else "/") + (ts.group(1) if ts else "")))
    nets = {}
    for b in re.split(r"\n\s*\(net\s", t.split("(nets", 1)[1])[1:]:
        m = re.search(r'\(name "([^"]*)"\)', b)
        if m:
            nets[m.group(1)] = re.findall(r'\(node\s*\(ref "([^"]+)"\)\s*\(pin "([^"]*)"\)', b)
    return comps, nets


# ---------------------------------------------------------------- footprints
_lib = {}


def load_fp(fpid):
    if fpid not in _lib:
        lib, name = fpid.split(":", 1)
        p = PLIB if lib == "pascal" else os.path.join(KLIB, lib + ".pretty")
        fp = pcbnew.FootprintLoad(p, name)
        if fp is None:
            raise RuntimeError("missing footprint " + fpid)
        _lib[fpid] = fp
    return pcbnew.FOOTPRINT(_lib[fpid])


def flip(fp):
    try:
        fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    except (AttributeError, TypeError):
        fp.Flip(fp.GetPosition(), False)


_geo = {}


def geom(fpid, rot, back):
    """courtyard bbox (x0, y0, w, h) relative to the footprint origin for a placement state."""
    k = (fpid, rot, back)
    if k not in _geo:
        if back:
            # FOOTPRINT::Flip 需要挂在板上；左右翻面 = 绕原点 x 镜像
            x0, y0, w, h = geom(fpid, rot, False)
            _geo[k] = (-(x0 + w), y0, w, h)
            return _geo[k]
        if "TC2050" in fpid and rot == 0:
            _geo[k] = both_courtyards(fpid)
            return _geo[k]
        fp = load_fp(fpid)
        fp.SetPosition(pcbnew.VECTOR2I(0, 0))
        fp.SetOrientationDegrees(rot)
        fp.BuildCourtyardCaches()
        poly = fp.GetCourtyard(pcbnew.F_CrtYd)
        bb = poly.BBox() if poly.OutlineCount() else fp.GetBoundingBox(False)
        _geo[k] = (pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetTop()),
                   pcbnew.ToMM(bb.GetWidth()), pcbnew.ToMM(bb.GetHeight()))
    return _geo[k]


_pbox = {}


def _is_thru(p):
    return p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH) or p.IsOnLayer(pcbnew.B_Cu)


def padbox(fpid, rot, only_thru=False):
    """焊盘 + 孔的外包（正面、旋转后）。only_thru：只算 PTH / NPTH / 背面铜，没有则 None。"""
    k = (fpid, rot, only_thru)
    if k not in _pbox:
        # 游离封装上 pad.GetBoundingBox() 会溢出（自定义焊盘尤其），挂到临时板上再取
        tmp = pcbnew.BOARD()
        fp = load_fp(fpid)
        tmp.Add(fp)
        fp.SetPosition(pcbnew.VECTOR2I(0, 0))
        fp.SetOrientationDegrees(rot)
        xs, ys = [], []
        for p in fp.Pads():
            if only_thru and not _is_thru(p):
                continue
            bb = p.GetBoundingBox()
            xs += [pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetRight())]
            ys += [pcbnew.ToMM(bb.GetTop()), pcbnew.ToMM(bb.GetBottom())]
        tmp.Remove(fp)
        _pbox[k] = (min(xs), min(ys), max(xs), max(ys)) if xs else None
    return _pbox[k]


def thru_box(fpid, rot, back):
    """另一面要让出的区域 (x0, y0, x1, y1)，相对封装原点；没有穿板件则 None。"""
    if fpid.startswith("MountingHole") or "TC2050" in fpid:
        x0, y0, w, h = geom(fpid, rot, back)
        return (x0, y0, x0 + w, y0 + h)
    b = padbox(fpid, rot, True)
    if b is None or not back:
        return b
    return (-b[2], b[1], -b[0], b[3])


def both_courtyards(fpid):
    """TC2050 夹子之类：正 / 背 courtyard 外包（正面、0°）。"""
    fp = load_fp(fpid)
    fp.BuildCourtyardCaches()
    bb = None
    for ly in (pcbnew.F_CrtYd, pcbnew.B_CrtYd):
        poly = fp.GetCourtyard(ly)
        if poly.OutlineCount():
            b = poly.BBox()
            bb = b if bb is None else bb.Merge(b) or bb
    return (pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetTop()), pcbnew.ToMM(bb.GetWidth()), pcbnew.ToMM(bb.GetHeight()))


# ---------------------------------------------------------------- grid
class Side:
    def __init__(self, W, H):
        self.nx, self.ny = int(math.ceil(W / G)), int(math.ceil(H / G))
        self.occ = np.zeros((self.ny, self.nx), bool)

    def block(self, x0, y0, x1, y1):
        i0, j0 = max(0, int(math.floor(y0 / G))), max(0, int(math.floor(x0 / G)))
        i1, j1 = min(self.ny, int(math.ceil(y1 / G))), min(self.nx, int(math.ceil(x1 / G)))
        if i1 > i0 and j1 > j0:
            self.occ[i0:i1, j0:j1] = True


def free_mask(occ, hh, ww):
    ny, nx = occ.shape
    if hh > ny or ww > nx:
        return None
    S = np.zeros((ny + 1, nx + 1), np.int32)
    S[1:, 1:] = occ.cumsum(0).cumsum(1)
    win = S[hh:, ww:] - S[:-hh, ww:] - S[hh:, :-ww] + S[:-hh, :-ww]
    return win == 0


# ---------------------------------------------------------------- placer
class Placer:
    def __init__(self, W, H, comps, nets):
        self.W, self.H = W, H
        self.comps = {c["ref"]: c for c in comps}
        self.nets = nets
        self.pin_nets = {}
        for n, nodes in nets.items():
            if n in ("GND",) or len(nodes) > BIG_NET or len(nodes) < 2:
                continue
            for r, _ in nodes:
                self.pin_nets.setdefault(r, set()).add(n)
        self.side = {False: Side(W, H), True: Side(W, H)}
        self.zone = {False: Side(W, H), True: Side(W, H)}   # 非射频件禁区
        self.card = Side(W, H)                              # M.2 卡下方（背面只许低矮小件）
        self.pos = {}
        for s in (False, True):
            o = self.side[s]
            o.block(-1, -1, W + 1, EDGE)
            o.block(-1, H - EDGE, W + 1, H + 1)
            o.block(-1, -1, EDGE, H + 1)
            o.block(W - EDGE, -1, W + 1, H + 1)
            self.zone[s].block(0, 0, W, RFD + WALL / 2)

    # -- low level
    def put(self, ref, x, y, rot=0, back=False, clr=0.0, keep=True):
        c = self.comps[ref]
        x0, y0, w, h = geom(c["fp"], rot, back)
        if keep:
            self.side[back].block(x + x0 - clr, y + y0 - clr, x + x0 + w + clr, y + y0 + h + clr)
            tb = thru_box(c["fp"], rot, back)
            if tb:
                self.side[not back].block(x + tb[0], y + tb[1], x + tb[2], y + tb[3])
        self.pos[ref] = (float(x), float(y), int(rot), bool(back))

    def anchor(self, ref, default):
        pts = []
        for n in self.pin_nets.get(ref, ()):
            k = 1.0 / len(self.nets[n])
            for r, _ in self.nets[n]:
                if r != ref and r in self.pos:
                    pts.append((self.pos[r][0], self.pos[r][1], k))
        if not pts:
            return default
        s = sum(p[2] for p in pts)
        return (sum(p[0] * p[2] for p in pts) / s, sum(p[1] * p[2] for p in pts) / s)

    def auto(self, ref, ax, ay, sides=(False, True), bot_pen=3.0, top_pen=0.0):
        c = self.comps[ref]
        rf = c["sheet"] in RF_SHEETS
        clr = RF_CLR if c["sheet"] in ("10_adrv9009_rf",) else 0.0
        best = None
        for back in sides:
            for rot in (0, 90):
                x0, y0, w, h = geom(c["fp"], rot, back)
                if back and (w * h > BOT_MAX_AREA or max(w, h) > BOT_MAX_DIM) and ref not in BOT_FIXED:
                    continue
                occ = self.side[back].occ
                if thru_box(c["fp"], rot, back):
                    occ = occ | self.side[not back].occ
                if not rf:
                    occ = occ | self.zone[back].occ
                if back and max(w, h) > 2.2:
                    occ = occ | self.card.occ
                ww, hh = int(math.ceil((w + 2 * clr) / G)), int(math.ceil((h + 2 * clr) / G))
                m = free_mask(occ, hh, ww)
                if m is None or not m.any():
                    continue
                iy, ix = np.nonzero(m)
                cx = ix * G + (w + 2 * clr) / 2
                cy = iy * G + (h + 2 * clr) / 2
                d = np.hypot(cx - ax, cy - ay) + (bot_pen if back else top_pen)
                k = int(np.argmin(d))
                if best is None or d[k] < best[0]:
                    best = (d[k], ix[k] * G + clr - x0, iy[k] * G + clr - y0, rot, back, clr)
        if best is None:
            return False
        _, x, y, rot, back, clr = best
        self.put(ref, x, y, rot, back, clr)
        return True

    # -- fixed skeleton (边位见 docs/specs/rf-ssmp-edge-assignment-2026-09-25.md)
    def skeleton(self):
        W, H = self.W, self.H
        for i, (x, y) in enumerate([(3.6, 3.6), (W - 3.6, 3.6), (3.6, H - 3.6), (W - 3.6, H - 3.6)]):
            self.put(f"MH{i + 1}", x, y)
        # 射频短边（y = 0）：GNSS | RX1 RX2 | ORX1 ORX2 | TX1 TX2
        order = ["J1101", "J1003", "J1004", "J1005", "J1006", "J1001", "J1002"]
        x_first, x_last = 11.0, W - 11.0
        self.rf_x = [x_first + i * (x_last - x_first) / 6 for i in range(7)]
        for r, x in zip(order, self.rf_x):
            self.put(r, x, 0.0, 0, False, 0.3)
        for a, b in ((0, 1), (2, 3), (4, 5)):
            xm = (self.rf_x[a] + self.rf_x[b]) / 2
            self.side[False].block(xm - WALL / 2, 0, xm + WALL / 2, RFD - 16)
        self.side[False].block(0, RFD - WALL / 2, W, RFD + WALL / 2)
        self.put("U0901", W * 0.56, RFD - 10.5, 0, False, RF_CLR)
        # 数字岛：XAZU 居中、紧贴射频岛（GTH 朝 9009），LPDDR4 在左
        xz, yz = W * 0.5, RFD + 3 + 12.6
        # 270°：GTH 224（1–4 列）朝上对 9009，bank 504 DDR 朝左下对 LPDDR4，PS-GTR 朝右下对 M.2（0° 时恰好相反）
        self.put("U0501", xz, yz, 270)
        self.put("U0701", xz - 12.6 - 1.2 - 6.1, yz, 0, False)
        # FX23L 沿两长边
        ym = (RFD + H - 14) / 2 + 2
        self.put("J1301", 6.5, ym, 90)
        self.put("J1302", W - 6.5, ym, 90)
        # 背面 M.2：座紧贴 XAZU 投影下沿（不压 BGA 背面去耦 / 扇出），卡朝人机边，螺柱 (0, +28.25)
        ys = yz + 12.55 + 6.36 + 0.3
        self.put("J1303", xz, ys, 0, True)
        self.card.block(xz - 11.5, ys - 6.4, xz + 11.5, ys + 28.25 + 3)
        self.put("MH5", xz, ys + 28.25)
        # 人机短边（y = H）：Type-C ×2、Nano-Fit | M.2 螺柱 | 键 ×3、FPC、铷钟 GPPO
        # Type-C 口沿齐板边，但壳脚 / 焊盘铜离板边 >= 0.3 mm
        yc = min(H - 2.29, H - 0.3 - padbox(self.comps["J0101"]["fp"], 180)[3])
        self.put("J0101", 12.0, yc, 180)
        self.put("J0102", 25.0, yc, 180)
        self.put("J0103", 36.0, H - 13.43, 270)
        for i, r in enumerate(("SW1201", "SW1202", "SW1203")):
            self.put(r, xz + 8.0 + i * 6.0, H - 2.35, 180)
        self.put("J1201", W - 18.2, H - 3.2, 90)
        self.put("J1102", W - 9.0, H, 180, False, 0.3)
        # 背面：F9P 在 GNSS 角（避开 MH1 与 9009 投影）、TF / TC2050 靠人机边
        self.put("U1102", 14.5, 17.5, 0, True)
        # TF 让开 J1301 穿板脚（定位柱 / 背面焊盘）
        fx = thru_box(self.comps["J1301"]["fp"], 90, False)
        tf = geom(self.comps["J0601"]["fp"], 0, True)
        y_tf = H - 25.0
        hit_y = (y_tf + tf[1] < ym + fx[3]) and (ym + fx[1] < y_tf + tf[1] + tf[3])
        x_tf = max(13.5, 6.5 + fx[2] + 0.3 - tf[0]) if hit_y else 13.5
        self.put("J0601", x_tf, y_tf, 0, True)
        # TC2050-NL：正面贴片焊盘 + 背面夹子区，两面都占
        self.put("J0501", W - 24.0, H - 26.0, 0, False)
        return {"rf_x": self.rf_x}

    def fixed_overlaps(self):
        def hit(p, q):
            return p is not None and q is not None and p[0] < q[2] and q[0] < p[2] and p[1] < q[3] and q[1] < p[3]

        boxes = []
        for r, (x, y, rot, back) in self.pos.items():
            fp = self.comps[r]["fp"]
            x0, y0, w, h = geom(fp, rot, back)
            tb = thru_box(fp, rot, back)
            boxes.append((r, back, (x + x0, y + y0, x + x0 + w, y + y0 + h),
                          tb and (x + tb[0], y + tb[1], x + tb[2], y + tb[3])))
        out = []
        for i, a in enumerate(boxes):
            for b in boxes[i + 1:]:
                if a[1] == b[1]:
                    bad = hit(a[2], b[2])
                else:
                    bad = hit(a[3], b[2]) or hit(b[3], a[2])
                if bad:
                    out.append((a[0], b[0]))
        return out

    def run(self):
        self.skeleton()
        self.overlaps = self.fixed_overlaps()
        W, H = self.W, self.H
        u = self.pos["U0501"]
        sheet_anchor = {
            "10_adrv9009_rf": (W * 0.56, RFD * 0.4), "09_adrv9009_digital": self.pos["U0901"][:2],
            "03_power_rf_clk": (W * 0.86, RFD + 2), "04_clocks": (W * 0.24, RFD + 2),
            "05_mpsoc_power_cfg": u[:2], "05b_mpsoc_pl_io": u[:2], "07_lpddr4": self.pos["U0701"][:2],
            "08_gth_gtr": (u[0] + 15, u[1] + 6), "06_ps_mio": (u[0] - 14, u[1] + 14),
            "02_power_digital": (W * 0.84, RFD + 34), "02b_power_core": (W * 0.82, RFD + 18),
            "01_power_entry": (W * 0.22, H - 10), "01b_vin_efuse": (W * 0.48, H - 16),
            "01c_supervisor_mcu": (W * 0.62, H - 14), "11_gnss": (12, 15), "12_hmi": (W * 0.66, H - 8),
            "13_storage_m2": self.pos["J1303"][:2], "14_mechanical": (W / 2, H / 2), "root": (W / 2, H / 2),
        }
        pri = ["10_adrv9009_rf", "09_adrv9009_digital", "04_clocks", "03_power_rf_clk", "05_mpsoc_power_cfg",
               "07_lpddr4", "05b_mpsoc_pl_io", "08_gth_gtr", "02b_power_core", "02_power_digital", "06_ps_mio",
               "11_gnss", "13_storage_m2", "01_power_entry", "01b_vin_efuse", "01c_supervisor_mcu", "12_hmi",
               "14_mechanical", "root"]
        failed = []
        # 全局 Fiducial 先占三个角（非对称），否则会被小件挤掉
        for r, a in (("FID1", (6.0, H / 2)), ("FID2", (W - 8.0, RFD + 2.0)), ("FID3", (W / 2 - 8.0, H - 6.0))):
            if r in self.comps and not self.auto(r, *a, sides=(False,)):
                failed.append(r)
        rest = [c for r, c in self.comps.items() if r not in self.pos and not r.startswith("FID")]

        def key(c):
            x0, y0, w, h = geom(c["fp"], 0, False)
            p = pri.index(c["sheet"]) if c["sheet"] in pri else len(pri)
            return (0 if w * h > 20 else 1, p, -w * h, c["ref"])
        for c in sorted(rest, key=key):
            r = c["ref"]
            ax, ay = self.anchor(r, sheet_anchor.get(c["sheet"], (W / 2, H / 2)))
            if c["sheet"] == "05_mpsoc_power_cfg" and r.startswith("C"):
                ok = self.auto(r, ax, ay, bot_pen=0.0, top_pen=2.0)
            elif r.startswith("TP"):
                ok = self.auto(r, ax, ay, bot_pen=0.0, top_pen=4.0)
            else:
                ok = self.auto(r, ax, ay, sides=(False,) if TOP_ONLY.match(r) else (False, True))
            if not ok:
                failed.append(r)
        return failed

    def util(self):
        return {s: float(self.side[b].occ.mean()) for s, b in (("top", False), ("bottom", True))}


# ---------------------------------------------------------------- board writer
def write_board(pl, comps, nets, rf_x, path):
    W, H = pl.W, pl.H
    ox, oy = ORIGIN
    pro = os.path.splitext(path)[0] + ".kicad_pro"
    with open(pro, encoding="utf-8-sig") as f:
        orig = json.load(f)
    board = pcbnew.NewBoard(path)
    board.SetCopperLayerCount(10)
    ds = board.GetDesignSettings()
    ds.SetBoardThickness(pcbnew.FromMM(1.55))
    ni = {}
    for n in nets:
        it = pcbnew.NETINFO_ITEM(board, n)
        board.Add(it)
        ni[n] = it
    pin_net = {}
    for n, nodes in nets.items():
        for r, p in nodes:
            pin_net[(r, p)] = n
    for c in comps:
        x, y, rot, back = pl.pos[c["ref"]]
        fp = load_fp(c["fp"])
        lib, name = c["fp"].split(":", 1)
        fp.SetFPID(pcbnew.LIB_ID(lib, name))
        fp.SetReference(c["ref"])
        fp.SetValue(c["val"])
        try:
            fp.SetPath(pcbnew.KIID_PATH(c["path"]))
        except Exception:
            pass
        board.Add(fp)
        fp.SetPosition(pcbnew.VECTOR2I_MM(ox + x, oy + y))
        fp.SetOrientationDegrees(rot)
        if back:
            flip(fp)
        for pad in fp.Pads():
            n = pin_net.get((c["ref"], pad.GetNumber()))
            if n:
                pad.SetNet(ni[n])

    def seg(x0, y0, x1, y1):
        s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_SEGMENT)
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetWidth(pcbnew.FromMM(0.05))
        s.SetStart(pcbnew.VECTOR2I_MM(ox + x0, oy + y0))
        s.SetEnd(pcbnew.VECTOR2I_MM(ox + x1, oy + y1))
        board.Add(s)

    def edge_with_gaps(y, xs):
        x = 0.0
        for g in sorted(xs):
            seg(x, y, g - 1.575, y)
            x = g + 1.575
        seg(x, y, W, y)

    rb_x = pl.pos["J1102"][0]
    edge_with_gaps(0.0, rf_x)
    edge_with_gaps(H, [rb_x])
    seg(0, 0, 0, H)
    seg(W, 0, W, H)
    pcbnew.SaveBoard(path, board)
    try:
        pcbnew.GetSettingsManager().UnloadProject(board.GetProject(), False)
    except Exception:
        pass
    with open(pro, encoding="utf-8") as f:
        saved = json.load(f)
    # NewBoard / SaveBoard 会重写 .kicad_pro（改 schematic / sheets 等）：只取 board / net_settings，其余还原
    out = dict(orig)
    out["board"] = saved["board"]
    out["net_settings"] = saved["net_settings"]
    out["board"]["design_settings"]["rules"].update(HDI_RULES)
    for cl in out["net_settings"]["classes"]:
        if cl.get("name") == "Default":
            cl.update(HDI_DEFAULT_CLASS)
    tmp = pro + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
        f.write("\n")
    os.replace(tmp, pro)


# ---------------------------------------------------------------- main
def try_size(W, H, comps, nets):
    pl = Placer(W, H, comps, nets)
    failed = pl.run()
    return pl, failed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", help="固定板框 WxH（mm），不搜索")
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    comps, nets = parse_net(export_netlist())
    print(f"components {len(comps)}  nets {len(nets)}")
    if a.size:
        W, H = map(float, a.size.lower().split("x"))
        pl, failed = try_size(W, H, comps, nets)
        best = (W, H, pl, failed)
    else:
        best = None
        for S in (100, 98, 96, 94, 92, 90, 88):
            pl, failed = try_size(S, S, comps, nets)
            print(f"  {S}x{S}: unplaced {len(failed)} {failed[:8]}  fixed overlaps {pl.overlaps}  util {pl.util()}")
            if failed or pl.overlaps:
                break
            best = (S, S, pl, failed)
        if best is None:
            sys.exit("104 mm 也放不下")
        S = best[0]
        for W, H in ((S, S - 2), (S - 2, S), (S, S - 1), (S - 1, S)):
            pl, failed = try_size(W, H, comps, nets)
            print(f"  {W}x{H}: unplaced {len(failed)}  fixed overlaps {pl.overlaps}")
            if not failed and not pl.overlaps and W * H < best[0] * best[1]:
                best = (W, H, pl, failed)
    W, H, pl, failed = best
    rep = {"W": W, "H": H, "unplaced": failed, "fixed_overlaps": pl.overlaps, "util": pl.util(), "rf_x": pl.rf_x,
           "fixed": {r: pl.pos[r] for r in ("MH1", "MH2", "MH3", "MH4", "MH5", "J1101", "J1003", "J1004", "J1005",
                                             "J1006", "J1001", "J1002", "J1102", "J0101", "J0102", "J0103", "SW1201",
                                             "SW1202", "SW1203", "J1201", "J1301", "J1302", "J1303", "U0501", "U0701",
                                             "U0901", "U1102", "J0601", "J0501")}}
    os.makedirs(BUILD, exist_ok=True)
    json.dump(rep, open(os.path.join(BUILD, "floorplan.json"), "w"), indent=1)
    print(f"BOARD {W} x {H} mm  unplaced {failed}  util {pl.util()}")
    if a.write:
        write_board(pl, comps, nets, pl.rf_x, PCB)
        print("wrote", PCB)


if __name__ == "__main__":
    main()
