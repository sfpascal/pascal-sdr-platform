"""XAZU4EV 电源分配布局：U0501 朝向、BGA 背面去耦、内层平面分区。

依据 docs/specs/mpsoc-pdn-layout-2026-10-10.md（AR39033 / UG583 去耦距离 + JLCH101611Y1-2116 叠层）。
在已有 PCB 上就地修改，不重排整板；可重复运行。

用法（KiCad 自带 python）：
  "D:\\Program Files\\KiCad\\10.0\\bin\\python.exe" hardware/kicad/tools/pdn_mpsoc.py
"""
from __future__ import annotations

import math
import os
import re
import shutil
import sys
from collections import defaultdict

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PRJ = os.path.join(os.path.dirname(HERE), "pascal-sdr-min")
PCB = os.path.join(PRJ, "pascal-sdr-min.kicad_pcb")
PRO = os.path.join(PRJ, "pascal-sdr-min.kicad_pro")

MM = pcbnew.FromMM
TO = pcbnew.ToMM

# 0° 时 GTH 224 朝 LPDDR4、bank 504 背对它；270° 后 GTH 朝 9009（上），DDR 朝 LPDDR4（左下），PS-GTR 朝 M.2（右下）
U_ROT = 270
LPDDR4_DY = 4.0          # LPDDR4 下移，对齐 DDR 球所在的下半区
PITCH = 0.8
BODY = 11.6              # BGA 背面保留给去耦的半宽（球阵 ±10.8 + 0.8）
sys.path.insert(0, HERE)
from floorplan_pcb import M2_STUD, RFD, WALL  # noqa: E402

RF_Y = 0.0               # 射频岛下沿（画布坐标）+ 半墙；main() 按板框取
BOARD = (0.0, 0.0, 0.0, 0.0)  # 板框（画布坐标）；main() 由 Edge.Cuts 取
EDGE = 0.5

# 去耦对象：MPSoC 电源轨（按优先级）
RAILS = ["VCCINT", "VCC_PSINTFP", "VCC_PSINTLP", "VCCINT_IO", "VCCINT_VCU", "VCC_PSPLL",
         "VCC_PSDDR_PLL", "VCCADC_1V8", "MGTAVCC", "MGTAVTT", "PS_MGTRAVCC", "PS_MGTRAVTT",
         "1.8V_DIG", "VCCO_HD_3V3"]
MGT = {"MGTAVCC", "MGTAVTT", "PS_MGTRAVCC", "PS_MGTRAVTT"}


def short(n):
    return n.rsplit("/", 1)[-1]


def val_rank(v):
    v = v.split("/")[0]
    if v.startswith("10uF"):
        return 0
    if v[0].isdigit() and "uF" in v:
        return 1
    if v.startswith("100nF"):
        return 2
    return 3


def flip(fp):
    try:
        fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    except (AttributeError, TypeError):
        fp.Flip(fp.GetPosition(), False)


def crt(fp):
    """courtyard bbox (x0, y0, x1, y1) mm，按当前面。"""
    fp.BuildCourtyardCaches()
    lay = pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd
    poly = fp.GetCourtyard(lay)
    if poly.OutlineCount():
        b = poly.BBox()
    else:
        b = fp.GetBoundingBox(False)
    return (TO(b.GetX()), TO(b.GetY()), TO(b.GetRight()), TO(b.GetBottom()))


def hit(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


class Occ:
    def __init__(self):
        self.cells = defaultdict(list)

    def _keys(self, r):
        for i in range(int(r[0] // 2), int(r[2] // 2) + 1):
            for j in range(int(r[1] // 2), int(r[3] // 2) + 1):
                yield i, j

    def add(self, r):
        for k in self._keys(r):
            self.cells[k].append(r)

    def free(self, r):
        return not any(hit(r, o) for k in self._keys(r) for o in self.cells[k])


SENSE = "VCCINT_SNS"


def sync_sense(b, fps):
    """只同步 VCCINT 远端采样网：补 R0517（球下 0 Ω）/ R0354（兜底 100 Ω），改 MPM3860 分压上电阻的焊盘网。
    其余原理图改动仍走 KiCad「从原理图更新 PCB」。"""
    import floorplan_pcb as fpl
    comps, nets = fpl.parse_net(fpl.export_netlist())
    nodes = nets.get(SENSE) or nets.get("/" + SENSE)
    if not nodes:
        raise SystemExit(f"netlist has no {SENSE}")
    vname = next(f.GetNetname() for f in fps["U0501"].Pads() if short(f.GetNetname()) == "VCCINT")
    sname = vname[: len(vname) - len("VCCINT")] + SENSE
    ni = b.FindNet(sname)
    if ni is None:
        ni = pcbnew.NETINFO_ITEM(b, sname)
        b.Add(ni)
    vnet = b.FindNet(vname)
    byref = {c["ref"]: c for c in comps}
    added = []
    for ref, _pin in nodes:
        if ref in fps:
            continue
        c = byref[ref]
        fp = fpl.load_fp(c["fp"])
        lib, name = c["fp"].split(":", 1)
        fp.SetFPID(pcbnew.LIB_ID(lib, name))
        fp.SetReference(ref)
        fp.SetValue(c["val"])
        fp.SetPath(pcbnew.KIID_PATH(c["path"]))
        b.Add(fp)
        fps[ref] = fp
        added.append(ref)
    pin_net = {}
    for n, nd in nets.items():
        for r, p in nd:
            pin_net[(r, p)] = n
    for ref, _pin in nodes:
        for p in fps[ref].Pads():
            n = short(pin_net.get((ref, p.GetNumber()), ""))
            if n == SENSE:
                p.SetNet(ni)
            elif n == "VCCINT":
                p.SetNet(vnet)
    return [r for r, _ in nodes], added


def main():
    pro_bak = PRO + ".pdnbak"
    shutil.copyfile(PRO, pro_bak)
    b = pcbnew.LoadBoard(PCB)
    global BOARD, RF_Y
    eb = b.GetBoardEdgesBoundingBox()
    BOARD = tuple(round(TO(v), 1) for v in (eb.GetLeft(), eb.GetTop(), eb.GetRight(), eb.GetBottom()))
    RF_Y = BOARD[1] + RFD + WALL / 2
    fps = {f.GetReference(): f for f in b.GetFootprints()}
    sense_refs, sense_added = sync_sense(b, fps)
    u = fps["U0501"]
    u.SetOrientationDegrees(U_ROT)
    cx, cy = TO(u.GetPosition().x), TO(u.GetPosition().y)

    # ---------------- LPDDR4 下移（正面无冲突时）
    m = fps["U0701"]
    if abs(TO(m.GetPosition().y) - cy) < 0.01:
        front = Occ()
        for r, f in fps.items():
            if r != "U0701" and not f.IsFlipped():
                front.add(crt(f))
        x0, y0, x1, y1 = crt(m)
        if front.free((x0, y0 + LPDDR4_DY, x1, y1 + LPDDR4_DY)):
            m.SetPosition(pcbnew.VECTOR2I_MM(TO(m.GetPosition().x), cy + LPDDR4_DY))
            print(f"U0701 下移 {LPDDR4_DY} mm")
        else:
            print("U0701 下移会压到正面器件，保持原位")

    # ---------------- 球位 / 网络
    nets = {}
    ball = {}
    for p in u.Pads():
        n = short(p.GetNetname())
        nets.setdefault(n, p.GetNet())
        ix = round((TO(p.GetPosition().x) - cx + 10.8) / PITCH)
        iy = round((TO(p.GetPosition().y) - cy + 10.8) / PITCH)
        ball[(ix, iy)] = n

    def bxy(k):
        return cx - 10.8 + k[0] * PITCH, cy - 10.8 + k[1] * PITCH

    # 地端可落在 GND 球或空脚球（空脚无 L1–L9 过孔，L10→L9 微孔直接接地）；斜向球对 1.13 mm 同样落在 0402 焊盘内
    segs = defaultdict(list)  # rail -> [(rail_ball, gnd_ball)]
    for k, n in ball.items():
        if n not in RAILS:
            continue
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            g = (k[0] + d[0], k[1] + d[1])
            gn = ball.get(g, "")
            if gn == "GND" or gn.startswith("unconnected"):
                segs[n].append((k, g))
    cent = {}
    for n in RAILS:
        pts = [bxy(k) for k, v in ball.items() if v == n]
        cent[n] = (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))

    # ---------------- 去耦电容集合
    caps = []
    for r, f in fps.items():
        if not r.startswith("C") or len(f.Pads()) != 2:
            continue
        ns = [short(p.GetNetname()) for p in f.Pads()]
        if "GND" not in ns:
            continue
        rail = [n for n in ns if n != "GND"]
        if len(rail) != 1 or rail[0] not in RAILS:
            continue
        rail = rail[0]
        fid = f.GetFPIDAsString()
        if "1210" in fid or ":CP_" in fid:
            continue  # 330 µF / 聚合物：背面放不下（板框 §3），留在正面原位，距 BGA 1–4 in 即可
        pre = r[:3]
        if pre in ("C05", "C06") or (pre == "C09" and rail in MGT):
            caps.append((r, rail))
    capset = {r for r, _ in caps}

    region = (cx - BODY, cy - BODY, cx + BODY, cy + BODY)
    # 背面 BGA 投影里的其它器件全部移出
    movers = []
    for r, f in fps.items():
        if r in capset or r == "U0501" or not f.IsFlipped():
            continue
        if hit(crt(f), region):
            movers.append(r)
    # BGA 外 7 mm 一圈的背面小阻容先腾出，让去耦 / RTC 晶振先占近位，之后放回原位附近
    RING = BODY + 7.0
    ring = []
    for r, f in fps.items():
        if r in capset or r in movers or r in sense_refs or not f.IsFlipped():
            continue
        if not (r[0] in "RC" or r.startswith("FB")) or len(f.Pads()) > 3 or any(p.HasHole() for p in f.Pads()):
            continue
        c = crt(f)
        if (c[2] - c[0]) * (c[3] - c[1]) > 4.5:
            continue  # 只腾 0603 及以下；1210 等大件腾出后满板难再找整块空位
        p = f.GetPosition()
        if max(abs(TO(p.x) - cx), abs(TO(p.y) - cy)) <= RING and crt(f)[1] >= RF_Y:
            ring.append(r)

    # ---------------- 背面占位（不含要动的件）
    occ = Occ()
    j = fps["J1303"]
    jx, jy = TO(j.GetPosition().x), TO(j.GetPosition().y)
    sx, sy = TO(fps["MH5"].GetPosition().x), TO(fps["MH5"].GetPosition().y)
    if abs(sx - jx) > abs(sy - jy):     # 横放：卡沿 x
        d = 1 if sx > jx else -1
        xs = sorted((jx - d * 6.4, jx + d * (M2_STUD + 3)))
        card = (xs[0], jy - 11.5, xs[1], jy + 11.5)
    else:
        d = 1 if sy > jy else -1
        ys = sorted((jy - d * 6.4, jy + d * (M2_STUD + 3)))
        card = (jx - 11.5, ys[0], jx + 11.5, ys[1])
    for r, f in fps.items():
        if r in capset or r in movers or r in ring or r == "U0501":
            continue
        if f.IsFlipped():
            occ.add(crt(f))
        else:
            # 正面件在背面的 courtyard（如 TC2050 夹子区）
            f.BuildCourtyardCaches()
            bc = f.GetCourtyard(pcbnew.B_CrtYd)
            if bc.OutlineCount():
                bb = bc.BBox()
                occ.add((TO(bb.GetX()), TO(bb.GetY()), TO(bb.GetRight()), TO(bb.GetBottom())))
            for p in f.Pads():
                if p.HasHole() or p.IsOnLayer(pcbnew.B_Cu):
                    bb = p.GetBoundingBox()
                    occ.add((TO(bb.GetX()) - 0.2, TO(bb.GetY()) - 0.2, TO(bb.GetRight()) + 0.2, TO(bb.GetBottom()) + 0.2))

    def to_back(f):
        if not f.IsFlipped():
            flip(f)

    # ---------------- 1) 0402 去耦：跨在「电源球—相邻地球」上，两端盘中孔
    def pose_on_seg(f, rail, s):
        a, g = bxy(s[0]), bxy(s[1])
        f.SetPosition(pcbnew.VECTOR2I_MM((a[0] + g[0]) / 2, (a[1] + g[1]) / 2))
        best = None
        for rot in range(0, 360, 45):
            f.SetOrientationDegrees(rot)
            err = 0.0
            for p in f.Pads():
                tgt = a if short(p.GetNetname()) == rail else g
                err += math.hypot(TO(p.GetPosition().x) - tgt[0], TO(p.GetPosition().y) - tgt[1])
            if best is None or err < best[0]:
                best = (err, rot)
        f.SetOrientationDegrees(best[1])
        return best[0]

    used_balls = set()
    placed = defaultdict(list)

    def seg_rects(f):
        out = []
        for p in f.Pads():
            bb = p.GetBoundingBox()
            out.append((TO(bb.GetX()) - 0.08, TO(bb.GetY()) - 0.08, TO(bb.GetRight()) + 0.08, TO(bb.GetBottom()) + 0.08))
        return out

    # 远端采样 0 Ω：VCCINT 端落在最靠核心中心的 VCCINT 球，另一端优先落空脚球（无 L1–L9 过孔，采样线由此打孔出去）
    tie = fps["R0517"]
    to_back(tie)
    vc = cent["VCCINT"]
    tie_ok = False
    for s in sorted(segs["VCCINT"], key=lambda s: (not ball[s[1]].startswith("unconnected"),
                                                    s[0][0] != s[1][0] and s[0][1] != s[1][1],
                                                    math.hypot(bxy(s[0])[0] - vc[0], bxy(s[0])[1] - vc[1]))):
        if pose_on_seg(tie, "VCCINT", s) > 0.25:
            continue
        rects = seg_rects(tie)
        if all(occ.free(rc) for rc in rects):
            for rc in rects:
                occ.add(rc)
            used_balls.update(s)
            tie_ok = True
            break
    if not tie_ok:
        raise SystemExit("R0517 无可用 VCCINT 球对")

    small = [(r, rail) for r, rail in caps if "0402" in fps[r].GetFPIDAsString()]
    # µF 档按可用球对稀缺度先放（PSDDR_PLL / PSPLL 只有 2–3 球）；100 nF 档按电源轨优先级
    def order(t):
        rk = val_rank(fps[t[0]].GetValue())
        return (rk, len(segs[t[1]]) if rk < 2 else 0, RAILS.index(t[1]), t[0])

    small.sort(key=order)
    big = [(r, rail) for r, rail in caps if (r, rail) not in small]
    spill = []
    for r, rail in small:
        f = fps[r]
        to_back(f)
        cands = []
        for s in segs[rail]:
            if s[0] in used_balls or s[1] in used_balls:
                continue
            if s[0][0] != s[1][0] and s[0][1] != s[1][1] and \
                    ({(s[0][0], s[1][1]), (s[1][0], s[0][1])} & used_balls):
                continue
            mid = ((bxy(s[0])[0] + bxy(s[1])[0]) / 2, (bxy(s[0])[1] + bxy(s[1])[1]) / 2)
            spread = min((math.hypot(mid[0] - q[0], mid[1] - q[1]) for q in placed[rail]), default=99.0)
            dc = math.hypot(mid[0] - cent[rail][0], mid[1] - cent[rail][1])
            cands.append((-min(spread, 3.2), dc, s, mid))
        cands.sort(key=lambda t: (t[0], t[1]))
        ok = False
        for _, _, s, mid in cands:
            if pose_on_seg(f, rail, s) > 0.25:
                continue
            # 球下按 IPC 最紧档：焊盘外扩 0.08 mm 互不相碰（0.8 mm 节距相邻两排焊盘净距 0.18 mm）
            rects = []
            for p in f.Pads():
                bb = p.GetBoundingBox()
                rects.append((TO(bb.GetX()) - 0.08, TO(bb.GetY()) - 0.08, TO(bb.GetRight()) + 0.08, TO(bb.GetBottom()) + 0.08))
            if all(occ.free(rc) for rc in rects):
                for rc in rects:
                    occ.add(rc)
                used_balls.update(s)
                if s[0][0] != s[1][0] and s[0][1] != s[1][1]:
                    used_balls.update({(s[0][0], s[1][1]), (s[1][0], s[0][1])})
                placed[rail].append(mid)
                ok = True
                break
        if not ok:
            spill.append((r, rail))

    # ---------------- 2) 大电容 / 放不下的 0402 / 移出的器件：BGA 外圈找空位
    forbid_region = region

    # 正面占位（背面放不下时退到正面）：正面件 courtyard + 背面件的穿板焊盘
    front = Occ()
    for r, f in fps.items():
        if r in capset or r in movers or r in ring:
            continue
        if not f.IsFlipped():
            front.add(crt(f))
        else:
            for p in f.Pads():
                if p.HasHole():
                    bb = p.GetBoundingBox()
                    front.add((TO(bb.GetX()) - 0.2, TO(bb.GetY()) - 0.2, TO(bb.GetRight()) + 0.2, TO(bb.GetBottom()) + 0.2))

    def legal(rect, f, back=True):
        if rect[0] < BOARD[0] + EDGE or rect[1] < BOARD[1] + EDGE or rect[2] > BOARD[2] - EDGE or rect[3] > BOARD[3] - EDGE:
            return False
        if rect[1] < RF_Y or hit(rect, forbid_region):
            return False
        if not back:
            return front.free(rect)
        if hit(rect, card) and max(rect[2] - rect[0], rect[3] - rect[1]) > 2.2:
            return False
        return occ.free(rect)

    on_front = []

    def place_near(f, tx, ty, rmax=26.0, step=0.25):
        state = (f.GetPosition(), f.GetOrientationDegrees(), f.IsFlipped())
        # 先背面、再正面；都满时半径加倍（大容量去耦距 BGA 1–4 in 即可）
        for rm in (rmax, 2 * rmax):
            if _place_near(f, tx, ty, rm, step):
                return True
            if _place_near(f, tx, ty, rm, step, back=False):
                on_front.append(f.GetReference())
                return True
        if f.IsFlipped() != state[2]:
            flip(f)
        f.SetOrientationDegrees(state[1])
        f.SetPosition(state[0])
        return False

    def _place_near(f, tx, ty, rmax, step, back=True):
        if back:
            to_back(f)
        elif f.IsFlipped():
            flip(f)
        offs = {}
        for rot in (0, 90):
            f.SetOrientationDegrees(rot)
            f.SetPosition(pcbnew.VECTOR2I_MM(0, 0))
            offs[rot] = crt(f)
        n = int(rmax / step)
        pts = sorted(((i * step, j * step) for i in range(-n, n + 1) for j in range(-n, n + 1)),
                     key=lambda p: p[0] * p[0] + p[1] * p[1])
        for dx, dy in pts:
            if dx * dx + dy * dy > rmax * rmax:
                break
            x, y = tx + dx, ty + dy
            for rot, o in offs.items():
                rect = (x + o[0], y + o[1], x + o[2], y + o[3])
                if legal(rect, f, back):
                    f.SetOrientationDegrees(rot)
                    f.SetPosition(pcbnew.VECTOR2I_MM(x, y))
                    (occ if back else front).add(rect)
                    return True
        return False

    def edge_target(px, py, extra=1.5):
        dx, dy = px - cx, py - cy
        if abs(dx) < 1e-3 and abs(dy) < 1e-3:
            dx = 1.0
        s = (BODY + extra) / max(abs(dx), abs(dy))
        return cx + dx * s, cy + dy * s

    regpos = {}
    for r, f in fps.items():
        if r.startswith("U02") or r.startswith("U03"):
            for p in f.Pads():
                n = short(p.GetNetname())
                if n in RAILS and n not in regpos:
                    regpos[n] = (TO(f.GetPosition().x), TO(f.GetPosition().y))

    # 移出件的目标：与它同网的 BGA 球的方向；没有直连球的按原位方向
    upads = defaultdict(list)
    for p in u.Pads():
        n = p.GetNetname()
        if short(n) not in ("GND",) and not short(n).startswith("unconnected"):
            upads[n].append((TO(p.GetPosition().x), TO(p.GetPosition().y)))

    def mover_target(f):
        pts = [q for p in f.Pads() for q in upads.get(p.GetNetname(), [])]
        if pts:
            return edge_target(sum(q[0] for q in pts) / len(pts), sum(q[1] for q in pts) / len(pts), 1.0)
        p = f.GetPosition()
        return edge_target(TO(p.x), TO(p.y), 2.0)

    def rank_mover(r):
        if r.startswith("Y") or (r.startswith("C") and any(upads.get(p.GetNetname()) and "RTC" in p.GetNetname() for p in fps[r].Pads())):
            return 0  # RTC 晶振及负载电容
        if r.startswith("FB"):
            return 1
        return 3

    failed = []
    big.sort(key=lambda t: (RAILS.index(t[1]), -val_rank(fps[t[0]].GetValue())))
    queue = [(rank_mover(r), r, None) for r in movers if rank_mover(r) < 2]
    queue += [(2, r, rail) for r, rail in big]
    queue += [(2.5, r, rail) for r, rail in spill]
    queue += [(3, r, None) for r in movers if rank_mover(r) >= 2]
    queue.sort(key=lambda t: t[0])
    for _, r, rail in queue:
        if rail:
            px, py = cent[rail]
            if math.hypot(px - cx, py - cy) < 4.0 and rail in regpos:
                px, py = regpos[rail]
            tx, ty = edge_target(px, py)
        else:
            tx, ty = mover_target(fps[r])
        if not place_near(fps[r], tx, ty, rmax=30.0):
            failed.append(r)
    for r in ring:
        p = fps[r].GetPosition()
        if not place_near(fps[r], TO(p.x), TO(p.y), rmax=30.0):
            failed.append(r)

    # 采样兜底 100 Ω：放在分压上电阻旁、同一面（正面另起占位表）
    top = next(r for r in sense_refs if r not in ("R0354", "R0517"))
    fb, sb = fps[top], fps["R0354"]
    if sb.IsFlipped() != fb.IsFlipped():
        flip(sb)
    if sb.IsFlipped():
        if not place_near(sb, TO(fb.GetPosition().x), TO(fb.GetPosition().y), rmax=10.0):
            failed.append("R0354")
    else:
        fo = Occ()
        for r, f in fps.items():
            if r != "R0354" and not f.IsFlipped():
                fo.add(crt(f))
        sb.SetOrientationDegrees(fb.GetOrientationDegrees())
        sb.SetPosition(pcbnew.VECTOR2I_MM(0, 0))
        o = crt(sb)
        fx, fy = TO(fb.GetPosition().x), TO(fb.GetPosition().y)
        pts = sorted(((i * 0.25, j * 0.25) for i in range(-40, 41) for j in range(-40, 41)),
                     key=lambda q: q[0] * q[0] + q[1] * q[1])
        for dx, dy in pts:
            rect = (fx + dx + o[0], fy + dy + o[1], fx + dx + o[2], fy + dy + o[3])
            if rect[1] >= RF_Y and rect[0] > BOARD[0] + EDGE and rect[2] < BOARD[2] - EDGE \
                    and rect[3] < BOARD[3] - EDGE and fo.free(rect):
                sb.SetPosition(pcbnew.VECTOR2I_MM(fx + dx, fy + dy))
                break
        else:
            failed.append("R0354")

    # ---------------- 3) 平面
    for z in list(b.Zones()):
        if z.GetZoneName().startswith("PDN_") or z.GetZoneName() == "MPSOC_DECAP":
            b.Remove(z)

    # 背面球下去耦规则区（.kicad_dru 里 courtyard 放宽只在此区内生效）
    ra = pcbnew.ZONE(b)
    ra.SetIsRuleArea(True)
    ra.SetZoneName("MPSOC_DECAP")
    ra.SetLayer(pcbnew.B_Cu)
    for fn in ("SetDoNotAllowTracks", "SetDoNotAllowVias", "SetDoNotAllowPads", "SetDoNotAllowFootprints",
               "SetDoNotAllowZoneFills", "SetDoNotAllowCopperPour"):
        if hasattr(ra, fn):
            getattr(ra, fn)(False)
    ol = ra.Outline()
    ol.NewOutline()
    for x, y in ((region[0], region[1]), (region[2], region[1]), (region[2], region[3]), (region[0], region[3])):
        ol.Append(pcbnew.VECTOR2I_MM(x, y))
    b.Add(ra)

    def zone(name, layer, net, pts, prio):
        z = pcbnew.ZONE(b)
        z.SetZoneName(name)
        z.SetLayer(layer)
        z.SetNet(net)
        z.SetAssignedPriority(prio)
        z.SetMinThickness(MM(0.1))
        z.SetLocalClearance(MM(0.17))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
        ol = z.Outline()
        ol.NewOutline()
        for x, y in pts:
            ol.Append(pcbnew.VECTOR2I_MM(x, y))
        b.Add(z)

    def rect(x0, y0, x1, y1):
        return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

    gnd = nets["GND"]
    full = rect(BOARD[0] + 0.3, BOARD[1] + 0.3, BOARD[2] - 0.3, BOARD[3] - 0.3)
    # L2 / L4 / L7 / L9 整板地；L6 电源分割，余下铺地
    for lay, nm in ((pcbnew.In1_Cu, "L2"), (pcbnew.In3_Cu, "L4"), (pcbnew.In6_Cu, "L7"), (pcbnew.In8_Cu, "L9"),
                    (pcbnew.In5_Cu, "L6")):
        zone(f"PDN_GND_{nm}", lay, gnd, full, 0)

    # VCCINT：核心球区 + 向右 8.4 mm 宽通道到 MPM3860（U0204）输出
    vi = [bxy(k) for k, v in ball.items() if v == "VCCINT"]
    vx0, vx1 = min(p[0] for p in vi) - 0.6, max(p[0] for p in vi) + 0.6
    vy0, vy1 = min(p[1] for p in vi) - 0.6, max(p[1] for p in vi) + 0.6
    reg = fps["U0204"]
    rx0, ry0, rx1, ry1 = crt(reg)
    xa = cx + BODY
    # 球阵内通道比核心上下各宽一排（右侧多为空脚，开孔少）；出 BGA 后再加宽到 ±1.6
    zone("PDN_VCCINT_L6", pcbnew.In5_Cu, nets["VCCINT"], [
        (vx0, vy0), (vx1, vy0), (vx1, vy0 - 0.8), (xa, vy0 - 0.8), (xa, vy0 - 1.6),
        (rx0 - 4.0, vy0 - 1.6), (rx0 - 4.0, min(ry0, vy0 - 1.6) - 3.0),
        (rx1 + 1.0, min(ry0, vy0 - 1.6) - 3.0), (rx1 + 1.0, max(ry1, vy1 + 1.6) + 6.0),
        (rx0 - 4.0, max(ry1, vy1 + 1.6) + 6.0), (rx0 - 4.0, vy1 + 1.6), (xa, vy1 + 1.6), (xa, vy1 + 0.8),
        (vx1, vy1 + 0.8), (vx1, vy1), (vx0, vy1)], 20)

    # 1.1V（VCCO_PSDDR / LPDDR4 VDD2·VDDQ）：DDR 球区 + 到 LPDDR4 的走廊 + 向下到 TPS65400 / L0202
    di = [bxy(k) for k, v in ball.items() if "DDR" in v or v == "1.1V"]
    dx0, dx1 = min(p[0] for p in di) - 0.6, max(p[0] for p in di) + 0.6
    dy0, dy1 = min(p[1] for p in di) - 0.6, max(p[1] for p in di) + 0.6
    mx0, my0, mx1, my1 = crt(m)
    lx, ly = TO(fps["L0202"].GetPosition().x), TO(fps["L0202"].GetPosition().y)
    zone("PDN_1V1_L6", pcbnew.In5_Cu, nets["1.1V"], [
        (mx0 - 0.5, my0 - 0.5), (cx - BODY, my0 - 0.5), (cx - BODY, dy0), (dx1, dy0), (dx1, dy1 + 0.6),
        (lx + 3.0, dy1 + 0.6), (lx + 3.0, ly + 3.0), (lx - 3.0, ly + 3.0), (lx - 3.0, my1 + 0.5),
        (mx0 - 0.5, my1 + 0.5)], 20)

    b.BuildConnectivity()
    pcbnew.SaveBoard(PCB, b)
    shutil.copyfile(pro_bak, PRO)
    os.remove(pro_bak)

    # ---------------- 报告
    print(f"{SENSE}: {' '.join(sense_refs)}（新增 {' '.join(sense_added) or '无'}）；R0517 @ "
          f"({TO(tie.GetPosition().x):.2f}, {TO(tie.GetPosition().y):.2f})，R0354 @ "
          f"({TO(sb.GetPosition().x):.2f}, {TO(sb.GetPosition().y):.2f})")
    print(f"U0501 → {U_ROT}°；去耦 {len(caps)} 颗（0402 {len(small)}，其中球下 {len(small) - len(spill)}；外圈 {len(big) + len(spill)}）；移出 {len(movers)} 件")
    for rail in RAILS:
        n = sum(1 for r, rr in small if rr == rail and (r, rr) not in spill)
        tot = sum(1 for _, rr in caps if rr == rail)
        print(f"  {rail:14s} 球下 {n:2d} / 共 {tot:2d}  可用球对 {len(segs[rail])}")
    if spill:
        print("0402 未进球下：", " ".join(r for r, _ in spill))
    if on_front:
        print("背面无位、改放正面：", " ".join(on_front))
    if failed:
        print("未找到空位：", " ".join(failed))
        sys.exit(1)
    txt = open(PCB, encoding="utf-8").read()
    assert "(stackup" in txt, "stackup lost"
    print("OK")


if __name__ == "__main__":
    main()
