"""将生成原理图的器件、属性和网络同步到尚未布线的精排 PCB。

现有封装只更新属性和焊盘网络，不改坐标、层或旋转；删除原理图已撤掉的封装；
新增封装按功能锚点就近放到无 courtyard 冲突的位置。此脚本只适用于当前 0 走线阶段。

用法（KiCad 10 Python）：
  python sync_pcb_from_schematic.py --dry-run
  python sync_pcb_from_schematic.py --write
  python sync_pcb_from_schematic.py --write --fix-uuids  # 一次性修复历史复制封装 UUID
"""
from __future__ import annotations

import os
import sys

import pcbnew

import floorplan_pcb as fpl


ANCHORS = {
    "C0180": "U0116",
    **{f"C49{i:02d}": "U0402" for i in range(1, 13)},
    **{f"C49{i:02d}": "U0401" for i in range(20, 35)},
    **{f"R073{i}": "U0501" for i in range(0, 9)},
    "C1150": "T1005",
    "C1151": "T1006",
    "C1152": "T1003",
    "C1153": "T1003",
    "C1154": "T1004",
    "C1155": "T1004",
    "R1280": "U1211",
    "C1280": "U1211",
    "C1281": "U1211",
    "C1282": "BT1201",
}
REPACK = {"C0180", "C1281", "C4908"}
FORCE_REBUILD = {"L1001", "L1002", "L1003", "L1004", "L1101"}

# 经 courtyard 搜索确认的 RF 局部固定位置。GU1604 不能沿用原 0603 坐标；
# TX choke 位于 U0901 背面两侧、GNSS choke 位于 RF 直通线左侧。
# TP1450 是电源测试点，为右侧 TX choke 让位。
PLACEMENTS = {
    "L1001": (161.5, 117.5, True, 0.0),
    "L1002": (161.5, 123.0, True, 0.0),
    "L1003": (132.75, 123.0, True, 180.0),
    "L1004": (132.75, 117.5, True, 180.0),
    "L1101": (108.75, 110.75, False, 270.0),
    "TP1450": (165.0, 119.4, True, 180.0),
    "TP1446": (165.0, 122.6, True, 180.0),
    "C0439": (156.5, 124.0, True, 90.0),
    "R0426": (163.5, 128.75, True, 90.0),
    "R0430": (163.5, 126.5, True, 90.0),
    "TP1448": (165.0, 126.0, True, 180.0),
    "TP1452": (166.75, 123.0, True, 180.0),
}


def mm(v: int) -> float:
    return pcbnew.ToMM(v)


def box(fp: pcbnew.FOOTPRINT) -> tuple[float, float, float, float]:
    """返回当前层 courtyard 外包；无 courtyard 时退回封装外包。"""
    fp.BuildCourtyardCaches()
    layer = pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd
    poly = fp.GetCourtyard(layer)
    bb = poly.BBox() if poly.OutlineCount() else fp.GetBoundingBox(False)
    return mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())


def hit(a, b, gap=0.15):
    return not (
        a[2] + gap <= b[0]
        or b[2] + gap <= a[0]
        or a[3] + gap <= b[1]
        or b[3] + gap <= a[1]
    )


def reset_footprint_uuids(fp: pcbnew.FOOTPRINT):
    """库封装复制构造会保留 UUID；加入既有板前必须连同子项全部重置。"""
    fp.ResetUuid()
    for seq in (fp.Pads(), fp.GraphicalItems(), fp.Zones(), fp.GetFields()):
        for item in seq:
            item.ResetUuid()


def candidates(cx: float, cy: float):
    """按距离递增给出 0.8 mm 网格候选点。"""
    step = 0.8
    for ring in range(1, 41):
        for ix in range(-ring, ring + 1):
            for iy in (-ring, ring):
                yield cx + ix * step, cy + iy * step
        for iy in range(-ring + 1, ring):
            for ix in (-ring, ring):
                yield cx + ix * step, cy + iy * step


def main() -> int:
    write = "--write" in sys.argv
    if write == ("--dry-run" in sys.argv):
        raise SystemExit("指定且只指定 --dry-run 或 --write")

    comps, nets = fpl.parse_net(fpl.export_netlist())
    sch = {c["ref"]: c for c in comps if c["fp"]}
    pin_net = {(r, p): n for n, nodes in nets.items() for r, p in nodes}
    board = pcbnew.LoadBoard(fpl.PCB)
    if len(board.GetTracks()):
        raise SystemExit("PCB 已有走线，拒绝自动同步；请改用 KiCad 从原理图更新 PCB")

    by_ref = {fp.GetReference(): fp for fp in board.GetFootprints()}
    rebuild = FORCE_REBUILD | {
        ref for ref in set(by_ref) & set(sch)
        if by_ref[ref].GetFPIDAsString() != sch[ref]["fp"]
    }
    gone = sorted((set(by_ref) - set(sch)) | rebuild)
    new = sorted((set(sch) - set(by_ref)) | rebuild)
    print("删除：", " ".join(gone) or "无")
    print("新增：", " ".join(new) or "无")
    if not write:
        return 0

    if "--fix-uuids" in sys.argv:
        for fp in by_ref.values():
            reset_footprint_uuids(fp)

    pro = os.path.splitext(fpl.PCB)[0] + ".kicad_pro"
    with open(pro, "rb") as f:
        keep_pro = f.read()

    # pcbnew.SWIG 在 Remove() 后会使同一批次取得的其它封装包装器失效；
    # 先完成全部读取/更新，最后再统一删除。
    gone_fp = [by_ref.pop(ref) for ref in gone]

    # 先移动需要给新 RF 器件让位的既有器件；新/重建封装在后面按同一表落位。
    for ref, (x, y, back, angle) in PLACEMENTS.items():
        fp = by_ref.get(ref)
        if fp is None:
            continue
        if fp.IsFlipped() != back:
            fpl.flip(fp)
        fp.SetPosition(pcbnew.VECTOR2I_MM(x, y))
        fp.SetOrientationDegrees(angle)
        print(f"{ref}: 固定放置 ({x:.2f}, {y:.2f}) {'B' if back else 'F'} {angle:.0f}°")

    net_items = {}
    for name in nets:
        item = board.FindNet(name)
        if item is None:
            item = pcbnew.NETINFO_ITEM(board, name)
            board.Add(item)
        net_items[name] = item

    # 先更新所有保留器件；不替换封装，以免改变已有精排几何。
    for ref, fp in by_ref.items():
        c = sch[ref]
        fp.SetReference(ref)
        fp.SetValue(c["val"])
        fp.SetDNP(c["dnp"])
        fp.SetPath(pcbnew.KIID_PATH(c["path"]))
        for pad in fp.Pads():
            name = pin_net.get((ref, pad.GetNumber()))
            if name:
                pad.SetNet(net_items[name])
            else:
                pad.SetNetCode(0)

    edge = board.GetBoardEdgesBoundingBox()
    limits = (
        mm(edge.GetLeft()) + 0.4,
        mm(edge.GetTop()) + 0.4,
        mm(edge.GetRight()) - 0.4,
        mm(edge.GetBottom()) - 0.4,
    )
    occupied = {False: [], True: []}
    for ref, fp in by_ref.items():
        if ref in REPACK:
            continue
        occupied[fp.IsFlipped()].append(box(fp))
        # PTH/NPTH 和双面铜焊盘会占用两面；只看同面 courtyard 会把背面
        # 小件放进正面按键/连接器的孔和阻焊开窗。
        for pad in fp.Pads():
            if (
                pad.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH)
                or (pad.IsOnLayer(pcbnew.F_Cu) and pad.IsOnLayer(pcbnew.B_Cu))
            ):
                bb = pad.GetBoundingBox()
                pb = (mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom()))
                occupied[False].append(pb)
                occupied[True].append(pb)

    # 已同步过的特殊件也可在后续运行中按改进后的孔占位规则重新就近排布。
    for ref in sorted(REPACK & set(by_ref)):
        fp = by_ref[ref]
        anchor = by_ref[ANCHORS[ref]]
        ap = anchor.GetPosition()
        ax, ay = mm(ap.x), mm(ap.y)
        placed = False
        for back in (anchor.IsFlipped(), not anchor.IsFlipped()):
            if fp.IsFlipped() != back:
                fpl.flip(fp)
            for x, y in candidates(ax, ay):
                fp.SetPosition(pcbnew.VECTOR2I_MM(x, y))
                bb = box(fp)
                if (
                    bb[0] < limits[0]
                    or bb[1] < limits[1]
                    or bb[2] > limits[2]
                    or bb[3] > limits[3]
                    or any(hit(bb, ob) for ob in occupied[back])
                ):
                    continue
                occupied[back].append(bb)
                placed = True
                print(f"{ref}: 重新邻近放置 ({x:.2f}, {y:.2f}) {'B' if back else 'F'}")
                break
            if placed:
                break
        if not placed:
            raise RuntimeError(f"{ref}: 无避开穿板孔的邻近空位")

    # 新件优先与锚点同面；若同面拥挤则试另一面，既有器件绝不移动。
    for ref in new:
        c = sch[ref]
        fixed = PLACEMENTS.get(ref)
        anchor = by_ref.get(ANCHORS.get(ref, ""))
        if fixed is None and anchor is None:
            raise RuntimeError(f"{ref}: 未定义有效功能锚点")
        fp = fpl.load_fp(c["fp"])
        reset_footprint_uuids(fp)
        lib, name = c["fp"].split(":", 1)
        fp.SetFPID(pcbnew.LIB_ID(lib, name))
        fp.SetReference(ref)
        fp.SetValue(c["val"])
        fp.SetDNP(c["dnp"])
        fp.SetPath(pcbnew.KIID_PATH(c["path"]))
        board.Add(fp)
        fp.Reference().SetVisible(False)
        placed = False
        if fixed is not None:
            x, y, back, angle = fixed
            if fp.IsFlipped() != back:
                fpl.flip(fp)
            fp.SetPosition(pcbnew.VECTOR2I_MM(x, y))
            fp.SetOrientationDegrees(angle)
            bb = box(fp)
            if (
                bb[0] < limits[0]
                or bb[1] < limits[1]
                or bb[2] > limits[2]
                or bb[3] > limits[3]
                or any(hit(bb, ob) for ob in occupied[back])
            ):
                raise RuntimeError(f"{ref}: 固定 RF 位置与现有 courtyard 冲突")
            occupied[back].append(bb)
            placed = True
        else:
            fp.SetOrientationDegrees(anchor.GetOrientationDegrees())
            ap = anchor.GetPosition()
            ax, ay = mm(ap.x), mm(ap.y)
            for back in (anchor.IsFlipped(), not anchor.IsFlipped()):
                if fp.IsFlipped() != back:
                    fpl.flip(fp)
                for x, y in candidates(ax, ay):
                    fp.SetPosition(pcbnew.VECTOR2I_MM(x, y))
                    bb = box(fp)
                    if (
                        bb[0] < limits[0]
                        or bb[1] < limits[1]
                        or bb[2] > limits[2]
                        or bb[3] > limits[3]
                        or any(hit(bb, ob) for ob in occupied[back])
                    ):
                        continue
                    occupied[back].append(bb)
                    placed = True
                    break
                if placed:
                    break
        if not placed:
            raise RuntimeError(f"{ref}: 锚点 {anchor.GetReference()} 周边无空位")
        for pad in fp.Pads():
            net = pin_net.get((ref, pad.GetNumber()))
            if net:
                pad.SetNet(net_items[net])
            else:
                pad.SetNetCode(0)
        by_ref[ref] = fp
        source = "固定 RF 位置" if fixed is not None else f"{anchor.GetReference()} 邻近"
        print(f"{ref}: {source} ({mm(fp.GetPosition().x):.2f}, {mm(fp.GetPosition().y):.2f}) "
              f"{'B' if fp.IsFlipped() else 'F'}")

    for fp in gone_fp:
        board.Remove(fp)
    if len(board.Zones()):
        pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    board.Save(fpl.PCB)
    with open(pro, "wb") as f:
        f.write(keep_pro)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
