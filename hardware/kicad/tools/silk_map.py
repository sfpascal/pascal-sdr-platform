"""Hide silkscreen reference designators and rewrite the assembly refdes maps.

Positioning graphics and fiducials stay on F.SilkS / B.SilkS. Reference text
stays on the Fab layer. Outputs:

  hardware/kicad/pascal-sdr-min/assembly/refdes-top.pdf
  hardware/kicad/pascal-sdr-min/assembly/refdes-bottom.pdf

On the export copy, each Fab reference is sized to stay inside its own
courtyard, and no larger than 0.7 mm. The board file keeps the original
text size and position.
"""
import os
import shutil
import subprocess
import time

import pcbnew

import floorplan_pcb as fpl

ASSEMBLY = os.path.join(os.path.dirname(fpl.PCB), "assembly")
MIN_H_MM = 0.70
MIN_TH_MM = 0.11


def _mm(v):
    return pcbnew.ToMM(v)


def _text_box(item):
    bb = item.GetBoundingBox()
    return (_mm(bb.GetLeft()) - 100.0, _mm(bb.GetTop()) - 100.0,
            _mm(bb.GetRight()) - 100.0, _mm(bb.GetBottom()) - 100.0)


def _boxes_hit(a, b, gap=0.08):
    return a[0] < b[2] - gap and b[0] < a[2] - gap and a[1] < b[3] - gap and b[1] < a[3] - gap


def _courtyard(fp, back):
    fp.BuildCourtyardCaches()
    lyr = pcbnew.B_CrtYd if back else pcbnew.F_CrtYd
    poly = fp.GetCourtyard(lyr)
    if poly is None or not poly.OutlineCount():
        return None
    bb = poly.BBox()
    return (_mm(bb.GetLeft()) - 100.0, _mm(bb.GetTop()) - 100.0,
            _mm(bb.GetRight()) - 100.0, _mm(bb.GetBottom()) - 100.0)


def _apply_label(item, height, angle, cx, cy):
    item.SetTextAngle(angle)
    size = int(pcbnew.FromMM(height))
    item.SetTextSize(pcbnew.VECTOR2I(size, size))
    item.SetTextThickness(int(pcbnew.FromMM(0.10 if height >= 0.55 else 0.07)))
    item.SetPosition(pcbnew.VECTOR2I(int(pcbnew.FromMM(cx + 100.0)), int(pcbnew.FromMM(cy + 100.0))))
    box = _text_box(item)
    dx = cx - (box[0] + box[2]) / 2
    dy = cy - (box[1] + box[3]) / 2
    if abs(dx) > 0.01 or abs(dy) > 0.01:
        item.SetPosition(pcbnew.VECTOR2I(
            int(item.GetPosition().x + pcbnew.FromMM(dx)),
            int(item.GetPosition().y + pcbnew.FromMM(dy))))
    return _text_box(item)


def _fits(box, cy, margin=0.05):
    return (box[0] >= cy[0] + margin and box[1] >= cy[1] + margin
            and box[2] <= cy[2] - margin and box[3] <= cy[3] - margin)


def _best_fit(item, cy):
    """Largest text that stays inside the courtyard, up to 0.70 mm."""
    cx = (cy[0] + cy[2]) / 2
    cy_mid = (cy[1] + cy[3]) / 2
    chosen = None
    for angle in (pcbnew.ANGLE_0, pcbnew.ANGLE_90):
        lo, hi = 0.24, 0.70
        best_h, best_box = 0.24, None
        for _ in range(8):
            mid = (lo + hi) / 2
            box = _apply_label(item, mid, angle, cx, cy_mid)
            if _fits(box, cy):
                best_h, best_box = mid, box
                lo = mid
            else:
                hi = mid
        box = _apply_label(item, best_h, angle, cx, cy_mid)
        if chosen is None or best_h > chosen[0]:
            chosen = (best_h, angle, box)
    height, angle, _box = chosen
    return _apply_label(item, height, angle, cx, cy_mid), height


def spread_fab_refs(board):
    """Fit each Fab reference inside its own courtyard on this board object.

    The export copy is the only thing modified. A label inside its courtyard
    cannot cover a neighbor, because courtyards on the same side do not overlap.
    Parts that already fit keep a centered label up to 0.70 mm.
    """
    records = []
    shrunk = 0
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        for item in fp.GraphicalItems():
            if item.GetClass() != "PCB_TEXT" or "Fab" not in item.GetLayerName():
                continue
            if item.GetText() not in ("${REFERENCE}", ref):
                continue
            back = "B.Fab" in item.GetLayerName()
            cy = _courtyard(fp, back)
            if cy is None or (cy[2] - cy[0]) < 0.4 or (cy[3] - cy[1]) < 0.4:
                continue
            _box, height = _best_fit(item, cy)
            records.append((item, cy, back))
            if height < 0.69:
                shrunk += 1
    # Courtyard boxes can still graze. Shrink those few until the strings separate.
    for _round in range(4):
        boxes = [(rec, _text_box(rec[0])) for rec in records]
        hit = set()
        for i, a in enumerate(boxes):
            for j in range(i + 1, len(boxes)):
                b = boxes[j]
                if a[0][2] == b[0][2] and _boxes_hit(a[1], b[1], 0.02):
                    hit.add(i)
                    hit.add(j)
        if not hit:
            break
        for i in hit:
            item, cy, _back = records[i]
            height = max(0.22, _mm(item.GetTextHeight()) * 0.82)
            cx = (cy[0] + cy[2]) / 2
            cy_mid = (cy[1] + cy[3]) / 2
            _apply_label(item, height, item.GetTextAngle(), cx, cy_mid)
            shrunk += 1
    remain = 0
    final = [_text_box(rec[0]) for rec in records]
    sides = [rec[2] for rec in records]
    for i, a in enumerate(final):
        for j in range(i + 1, len(final)):
            if sides[i] == sides[j] and _boxes_hit(a, final[j], 0.02):
                remain += 1
    return len(records), shrunk, 0, remain


def raise_fab_refs(board):
    floor = pcbnew.FromMM(MIN_H_MM)
    thick = pcbnew.FromMM(MIN_TH_MM)
    raised = 0
    for fp in board.GetFootprints():
        for item in fp.GraphicalItems():
            if item.GetClass() != "PCB_TEXT" or "Fab" not in item.GetLayerName():
                continue
            if item.GetText() not in ("${REFERENCE}", fp.GetReference()):
                continue
            if item.GetTextHeight() >= floor:
                continue
            item.SetTextSize(pcbnew.VECTOR2I(int(floor), int(floor)))
            item.SetTextThickness(int(thick))
            raised += 1
    return raised


def save_export_board(board):
    os.makedirs(fpl.BUILD, exist_ok=True)
    tmp = os.path.join(fpl.BUILD, "silk-export.kicad_pcb")
    pro = os.path.splitext(fpl.PCB)[0] + ".kicad_pro"
    keep = open(pro, "rb").read()
    board.Save(tmp)
    open(pro, "wb").write(keep)
    return tmp


def copy_over(src, dst):
    for _ in range(4):
        try:
            shutil.copyfile(src, dst)
            return
        except OSError:
            time.sleep(0.4)
    bak = dst + ".old"
    os.replace(dst, bak)
    shutil.copyfile(src, dst)
    os.remove(bak)


def export_maps(board_path):
    cli = os.path.join(fpl.KICAD, "bin", "kicad-cli.exe")
    os.makedirs(ASSEMBLY, exist_ok=True)
    os.makedirs(fpl.BUILD, exist_ok=True)
    jobs = (
        ("refdes-top.pdf", ["--layers", "F.Fab,Edge.Cuts"]),
        ("refdes-bottom.pdf", ["--layers", "B.Fab,Edge.Cuts", "--mirror"]),
    )
    for name, extra in jobs:
        staged = os.path.join(fpl.BUILD, name)
        final = os.path.join(ASSEMBLY, name)
        subprocess.run(
            [cli, "pcb", "export", "pdf", "--mode-single", "-o", staged, *extra,
             "--exclude-value", "--crossout-DNP-footprints-on-fab-layers",
             "--black-and-white", "--scale", "0", board_path],
            check=True,
        )
        overlay = os.path.join(os.path.dirname(__file__), "amoled_overlay.py")
        if name == "refdes-top.pdf":
            subprocess.run(["py", "-3", overlay, staged], check=True)
        elif name == "refdes-bottom.pdf":
            subprocess.run(["py", "-3", overlay, staged, "bottom"], check=True)
        copy_over(staged, final)
        print(final)


def main():
    board = pcbnew.LoadBoard(fpl.PCB)
    hidden = 0
    for fp in board.GetFootprints():
        ref = fp.Reference()
        if ref.IsVisible():
            ref.SetVisible(False)
            hidden += 1
    if hidden:
        pro = os.path.splitext(fpl.PCB)[0] + ".kicad_pro"
        keep = open(pro, "rb").read()
        board.Save(fpl.PCB)
        open(pro, "wb").write(keep)
    still = sum(1 for fp in board.GetFootprints() if fp.Reference().IsVisible())
    raised = raise_fab_refs(board)
    moved, shrunk, _stuck, remain = spread_fab_refs(board)
    print(f"hidden {hidden}, still visible {still}, fab ref raised {raised}")
    print(f"fab ref fitted {moved}, shrunk {shrunk}, overlaps {remain}")
    export_maps(save_export_board(board))


if __name__ == "__main__":
    main()
