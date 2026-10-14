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
# C4908 已由 PLACEMENTS 固定在 AD9545 旁，不再参与 REPACK。
REPACK = {"C0180", "C1281"}
FORCE_REBUILD = {"L1001", "L1002", "L1003", "L1004", "L1101"}

# 经 courtyard 搜索确认的固定位置：RF GU1604 + 布线前归位（VCXO/去耦/ULPI/体电容）。
# 由 place_pre_route.py 与 RF 冻结坐标合并；勿在未重搜时手改。
PLACEMENTS = {
    "C0202": (154.995, 178.775, True, 0.0),
    "C0204": (162.345, 174.645, False, 0.0),
    "C0210": (169.455, 182.255, False, 90.0),
    "C0330": (162.525, 177.025, True, 0.0),
    "C0331": (170.205, 177.755, False, 0.0),
    "C0412": (171.845, 191.895, True, 90.0),
    "C0419": (178.595, 191.895, True, 0.0),
    "C0439": (156.5, 124.0, True, 90.0),
    "C0500": (148.7, 148.5, True, 90.0),
    "C0502": (145.55, 140.15, True, 90.0),
    "C0506": (148.65, 135.55, True, 90.0),
    "C0569": (155.595, 173.345, False, 0.0),
    "C0570": (158.595, 173.345, False, 90.0),
    "C1282": (155.195, 183.995, True, 90.0),
    "C4901": (146.45, 163.25, True, 0.0),
    "C4902": (148.1, 163.65, True, 90.0),
    "C4903": (144.85, 165.75, True, 90.0),
    "C4904": (142.7, 156.45, True, 0.0),
    "C4905": (142.6, 155.25, True, 0.0),
    "C4906": (144.4, 155.95, True, 90.0),
    "C4907": (143.05, 154.05, True, 0.0),
    "C4908": (149.0, 167.85, True, 90.0),
    "C4909": (132.7, 166.4, True, 0.0),
    "C4910": (146.8, 156.45, True, 0.0),
    "C4911": (149.1, 156.35, True, 0.0),
    "C4912": (147.0, 155.2, True, 0.0),
    "C4920": (157.425, 150.425, False, 90.0),
    "C4921": (145.425, 144.925, True, 90.0),
    "C4922": (139.925, 137.425, True, 90.0),
    "C4923": (144.925, 150.425, True, 90.0),
    "C4924": (143.425, 150.425, True, 90.0),
    "C4925": (137.925, 135.425, True, 90.0),
    "C4926": (144.425, 152.425, True, 0.0),
    "C4927": (136.925, 138.925, True, 90.0),
    "C4928": (179.925, 147.925, False, 0.0),
    "C4929": (135.925, 134.925, True, 0.0),
    "C4930": (134.925, 136.425, True, 0.0),
    "C4931": (134.925, 140.425, True, 0.0),
    "C4932": (133.425, 134.925, True, 0.0),
    "C4933": (132.925, 136.925, True, 90.0),
    "C4934": (152.425, 162.425, True, 0.0),
    "FB0201": (168.995, 193.195, True, 90.0),
    "FID1": (106.048, 148.046, False, 0.0),
    "FID10": (160.42, 119.5, False, 0.0),
    "FID2": (174.048, 132.046, False, 0.0),
    "FID3": (139.798, 189.796, False, 0.0),
    "FID4": (106.5, 191.5, True, 0.0),
    "FID5": (135.5, 184.625, True, 0.0),
    "FID6": (104.5, 132.5, True, 0.0),
    "FID7": (135.015, 129.155, False, 0.0),
    "FID8": (127.455, 162.936, True, 0.0),
    "FID9": (155.24, 108.392, False, 0.0),
    "L1001": (161.5, 117.5, True, 0.0),
    "L1002": (161.5, 123.0, True, 0.0),
    "L1003": (132.75, 123.0, True, 180.0),
    "L1004": (132.75, 117.5, True, 180.0),
    "L1101": (108.75, 110.75, False, 270.0),
    "R0205": (160.475, 187.265, False, 0.0),
    "R0206": (163.475, 187.265, False, 0.0),
    "R0210": (166.475, 187.265, False, 0.0),
    "R0213": (170.475, 180.265, False, 0.0),
    "R0426": (163.5, 128.75, True, 90.0),
    "R0430": (163.5, 126.5, True, 90.0),
    "R0730": (133.5, 156.6, True, -90.0),
    "R0731": (133.5, 154.1, True, -90.0),
    "R0732": (141.0, 148.6, True, -90.0),
    "R0733": (134.5, 151.1, True, -90.0),
    "R0734": (132.0, 154.1, True, -90.0),
    "R0735": (133.0, 151.6, True, -90.0),
    "R0736": (130.5, 159.6, True, -90.0),
    "R0737": (134.0, 149.1, True, 0.0),
    "R0738": (130.5, 154.1, True, -90.0),
    "TP0365": (151.8, 149.85, True, 0.0),
    "TP0462": (147.15, 140.75, True, 0.0),
    "TP1435": (148.35, 142.75, True, 0.0),
    "TP1444": (144.0, 139.75, True, 0.0),
    "TP1446": (165.0, 122.6, True, 180.0),
    "TP1448": (165.0, 126.0, True, 180.0),
    "TP1450": (165.0, 119.4, True, 180.0),
    "TP1452": (166.75, 123.0, True, 180.0),
    "U0213": (123.5, 136.0, False, 0.0),
    "U0802": (138.0, 155.0, True, 0.0),
    "Y0401": (161.375, 181.5, False, 0.0),
    "Y0402": (154.43, 141.43, True, 90.0),
    "Y0404": (127.85, 159.95, True, 0.0),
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
