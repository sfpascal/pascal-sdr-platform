"""Clear courtyard overlaps listed in a DRC JSON by nudging SOFT parts only.

Also keeps pad clearance vs through/back-flashed pads (avoids recreating shorts).
Locks R0110 at (114,180) F.

  python fix_courtyard_from_drc.py --drc D:/pascal-build/pcb/drc_report_2026-10-15f.json --write
"""
from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parents[3]
BOARD = ROOT / "hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb"
OUT = Path(r"D:/pascal-build/pcb/courtyard_from_drc.json")
RF_Y = 130.5
CY_GAP = 0.15
PAD_GAP = 0.10
SOFT = re.compile(r"^(TP|C|R|D|FB)\d")
PROTECTED = re.compile(
    r"^(U0501|U0701|U0901|U0101|U0102|R0110|J0101|J0102|J0103|J0601|J110[1-8]|"
    r"J1201|J1202|J1301|J1302|J1303|MH\d|FID\d+|SW\d+|BT\d+|Y0402|T0401)$"
)


def nm(v):
    return pcbnew.ToMM(v)


def cy_box(fp):
    fp.BuildCourtyardCaches()
    layer = pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd
    poly = fp.GetCourtyard(layer)
    bb = poly.BBox() if poly.OutlineCount() else fp.GetBoundingBox(False)
    return nm(bb.GetLeft()), nm(bb.GetTop()), nm(bb.GetRight()), nm(bb.GetBottom())


def pad_box(p):
    bb = p.GetBoundingBox()
    return nm(bb.GetLeft()), nm(bb.GetTop()), nm(bb.GetRight()), nm(bb.GetBottom())


def hit(a, c, gap):
    return not (
        a[2] + gap <= c[0]
        or c[2] + gap <= a[0]
        or a[3] + gap <= c[1]
        or c[3] + gap <= a[1]
    )


def set_pose(fp, x, y, back, ang):
    if fp.IsFlipped() != back:
        fp.Flip(fp.GetPosition(), False)
    fp.SetPosition(pcbnew.VECTOR2I_MM(x, y))
    fp.SetOrientationDegrees(ang)


def pad_on_back(p):
    try:
        return p.IsOnLayer(pcbnew.B_Cu)
    except Exception:
        return False


def pad_on_front(p):
    try:
        return p.IsOnLayer(pcbnew.F_Cu)
    except Exception:
        return False


def refs_from(text):
    return re.findall(r"\b([A-Z]{1,3}\d{3,4}|MH\d|J\d{4}|U\d{4}|Y\d{4}|TP\d+)\b", text)


def main() -> int:
    write = "--write" in sys.argv
    drc_path = Path(r"D:/pascal-build/pcb/drc_report_2026-10-15f.json")
    if "--drc" in sys.argv:
        drc_path = Path(sys.argv[sys.argv.index("--drc") + 1])
    d = json.loads(drc_path.read_text(encoding="utf-8"))
    movers = set()
    for v in d.get("violations", []):
        if v.get("type") != "courtyards_overlap":
            continue
        blob = " ".join(i.get("description", "") for i in v.get("items") or [])
        for r in refs_from(blob):
            if SOFT.match(r) and not PROTECTED.match(r):
                movers.add(r)
    print(f"DRC courtyard movers={len(movers)} from {drc_path}", flush=True)

    b = pcbnew.LoadBoard(str(BOARD))
    by = {f.GetReference(): f for f in b.GetFootprints()}
    if "R0110" in by:
        set_pose(by["R0110"], 114.0, 180.0, False, 0.0)
    edge = b.GetBoardEdgesBoundingBox()
    limits = (
        nm(edge.GetLeft()) + 0.5,
        nm(edge.GetTop()) + 0.5,
        nm(edge.GetRight()) - 0.5,
        nm(edge.GetBottom()) - 0.5,
    )

    cy = {}
    on_layer = {False: [], True: []}

    def rebuild():
        cy.clear()
        on_layer[False].clear()
        on_layer[True].clear()
        for r, f in by.items():
            cy[r] = (cy_box(f), f.IsFlipped())
            for p in f.Pads():
                bb = pad_box(p)
                net = p.GetNetname() or ""
                if pad_on_front(p):
                    on_layer[False].append((r, bb, net))
                if pad_on_back(p):
                    on_layer[True].append((r, bb, net))

    rebuild()

    def free(ref, back):
        f = by[ref]
        bb = cy_box(f)
        if bb[0] < limits[0] or bb[1] < limits[1] or bb[2] > limits[2] or bb[3] > limits[3]:
            return False
        for r2, (b2, back2) in cy.items():
            if r2 == ref or back2 != back:
                continue
            if hit(bb, b2, CY_GAP):
                return False
        # pad vs copper on same side as part
        for p in f.Pads():
            pb = pad_box(p)
            net = p.GetNetname() or ""
            side = back
            if back and not pad_on_back(p):
                continue
            if (not back) and not pad_on_front(p):
                continue
            for r2, b2, n2 in on_layer[side]:
                if r2 == ref:
                    continue
                if not hit(pb, b2, PAD_GAP):
                    continue
                if net and n2 == net:
                    continue
                return False
        return True

    moved = []
    failed = []
    for ref in sorted(movers):
        if ref not in by:
            continue
        f = by[ref]
        ox, oy = nm(f.GetPosition().x), nm(f.GetPosition().y)
        oa, ob = float(f.GetOrientationDegrees()), f.IsFlipped()
        # skip if already free
        set_pose(f, ox, oy, ob, oa)
        cy[ref] = (cy_box(f), ob)
        if free(ref, ob):
            continue
        best = None
        for back in (ob, not ob):
            for ang in (oa, 0.0, 90.0):
                for rad, step in ((10, 0.5), (18, 1.0)):
                    n = int(rad / step)
                    for ix in range(-n, n + 1):
                        for iy in range(-n, n + 1):
                            dx, dy = ix * step, iy * step
                            if math.hypot(dx, dy) > rad:
                                continue
                            x, y = ox + dx, oy + dy
                            if y < RF_Y and oy >= RF_Y:
                                continue
                            set_pose(f, float(x), float(y), back, ang)
                            cy[ref] = (cy_box(f), back)
                            if free(ref, back):
                                cand = (0 if back == ob else 1, math.hypot(dx, dy), x, y, back, ang)
                                if best is None or cand[:2] < best[:2]:
                                    best = cand
                    if best and best[1] <= 4:
                        break
                if best and best[1] <= 4:
                    break
            if best and best[1] <= 4:
                break
        if best is None:
            for y in [RF_Y + 1.0 + j * 1.5 for j in range(42)]:
                if y > limits[3] - 0.5:
                    break
                for x in [limits[0] + 1.0 + i * 1.5 for i in range(50)]:
                    if x > limits[2] - 0.5:
                        break
                    for ang in (0.0, 90.0):
                        for back in (True, False):
                            set_pose(f, float(x), float(y), back, ang)
                            cy[ref] = (cy_box(f), back)
                            if free(ref, back):
                                best = (3, 99, x, y, back, ang)
                                break
                        if best and best[0] == 3:
                            break
                    if best and best[0] == 3:
                        break
                if best and best[0] == 3:
                    break
        if best is None:
            set_pose(f, ox, oy, ob, oa)
            cy[ref] = (cy_box(f), ob)
            failed.append(ref)
            print(f"  FAIL {ref}", flush=True)
            continue
        set_pose(f, float(best[2]), float(best[3]), best[4], best[5])
        rebuild()
        moved.append(ref)
        print(f"  moved {ref} -> {best[2]:.2f},{best[3]:.2f} back={best[4]}", flush=True)

    # recount courtyard pairs
    left = 0
    for back in (False, True):
        refs = [r for r, (_b, bk) in cy.items() if bk == back]
        for i, a in enumerate(refs):
            for c in refs[i + 1 :]:
                if hit(cy[a][0], cy[c][0], CY_GAP):
                    left += 1
    OUT.write_text(
        json.dumps({"moved": moved, "failed": failed, "courtyard_pairs_left": left}, indent=2),
        encoding="utf-8",
    )
    print(f"moved={len(moved)} failed={failed} courtyard_pairs≈{left}", flush=True)

    if write:
        pcbnew.ZONE_FILLER(b).Fill(b.Zones())
        pro = BOARD.with_suffix(".kicad_pro")
        pro_bytes = pro.read_bytes()
        b.Save(str(BOARD))
        pro.write_bytes(pro_bytes)
        print("saved", flush=True)
        # update PLACEMENTS for moved
        sync = ROOT / "hardware/kicad/tools/sync_pcb_from_schematic.py"
        text = sync.read_text(encoding="utf-8")
        for ref in moved:
            f = by[ref]
            line = (
                f'    "{ref}": ({nm(f.GetPosition().x):.3f}, {nm(f.GetPosition().y):.3f}, '
                f"{f.IsFlipped()}, {f.GetOrientationDegrees():.1f}),"
            )
            pat = re.compile(rf'^(\s*)"{re.escape(ref)}"\s*:\s*\([^)]+\),', re.M)
            if pat.search(text):
                text = pat.sub(line, text, count=1)
            else:
                text = text.replace("PLACEMENTS = {\n", "PLACEMENTS = {\n" + line + "\n", 1)
        # R0110
        f = by["R0110"]
        line = (
            f'    "R0110": ({nm(f.GetPosition().x):.3f}, {nm(f.GetPosition().y):.3f}, '
            f"{f.IsFlipped()}, {f.GetOrientationDegrees():.1f}),"
        )
        text = re.sub(r'^(\s*)"R0110"\s*:\s*\([^)]+\),', line, text, count=1, flags=re.M)
        sync.write_text(text, encoding="utf-8")
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import pcb_rules

        pcb_rules.write_pro()
    else:
        print("dry-run", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
