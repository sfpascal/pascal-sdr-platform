"""Hide silkscreen reference designators and rewrite the assembly refdes maps.

Positioning graphics and fiducials stay on F.SilkS / B.SilkS. Reference text
stays on the Fab layer. Outputs:

  hardware/kicad/pascal-sdr-min/assembly/refdes-top.pdf
  hardware/kicad/pascal-sdr-min/assembly/refdes-bottom.pdf

On the export copy, each Fab reference is sized to stay inside the Fab
body, and no larger than 0.7 mm. A DNP cross is drawn inside that body
with a gap around the reference. The PDF then fills that body with light
gray and marks each test point with a light-blue disc. The board file is
left unchanged.
"""
import json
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


def _fab_body(fp, back):
    """Union of Fab graphics other than the reference text."""
    want = "B.Fab" if back else "F.Fab"
    box = None
    for item in fp.GraphicalItems():
        if item.GetLayerName() != want or item.GetClass() == "PCB_TEXT":
            continue
        b = _text_box(item)
        box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]),
                                    max(box[2], b[2]), max(box[3], b[3]))
    return box


def _usable(box):
    if box is None:
        return False
    w, h = box[2] - box[0], box[3] - box[1]
    return max(w, h) >= 0.8 and min(w, h) >= 0.30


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


def _fits(box, cy, margin=0.08):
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


def _add_seg(fp, x0, y0, x1, y1, layer):
    seg = pcbnew.PCB_SHAPE(fp)
    seg.SetShape(pcbnew.SHAPE_T_SEGMENT)
    seg.SetStart(pcbnew.VECTOR2I(int(pcbnew.FromMM(x0 + 100.0)), int(pcbnew.FromMM(y0 + 100.0))))
    seg.SetEnd(pcbnew.VECTOR2I(int(pcbnew.FromMM(x1 + 100.0)), int(pcbnew.FromMM(y1 + 100.0))))
    seg.SetLayer(layer)
    seg.SetWidth(int(pcbnew.FromMM(0.10)))
    fp.Add(seg)


def _runs_outside(p, q, hole):
    """Pieces of segment p-q that stay outside the text hole."""
    def inside(x, y):
        return hole is not None and hole[0] <= x <= hole[2] and hole[1] <= y <= hole[3]
    steps = 20
    runs = []
    cur = None
    for i in range(steps + 1):
        t = i / steps
        pt = (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
        if inside(*pt):
            if cur and len(cur) >= 2:
                runs.append((cur[0], cur[-1]))
            cur = None
        elif cur is None:
            cur = [pt]
        else:
            cur.append(pt)
    if cur and len(cur) >= 2:
        runs.append((cur[0], cur[-1]))
    return [r for r in runs if abs(r[0][0] - r[1][0]) + abs(r[0][1] - r[1][1]) >= 0.22]


def mark_dnp(board):
    """Draw a DNP cross inside the Fab body, broken around the reference.

    KiCad's plot cross follows the courtyard, so it sticks out of the body
    and covers the neighbor. This mark stays on the body.
    """
    marked = 0
    for fp in board.GetFootprints():
        if not fp.IsDNP():
            continue
        back = fp.GetLayer() == pcbnew.B_Cu
        body = _fab_body(fp, back)
        if not _usable(body):
            continue
        short = min(body[2] - body[0], body[3] - body[1])
        # Chamfered bodies (baluns) need a deeper inset or the diagonal leaves the octagon.
        inset = 0.10 if short < 2.2 else max(0.55, short * 0.18)
        box = (body[0] + inset, body[1] + inset, body[2] - inset, body[3] - inset)
        if box[2] - box[0] < 0.3 or box[3] - box[1] < 0.2:
            continue
        hole = None
        for item in fp.GraphicalItems():
            if item.GetClass() != "PCB_TEXT" or "Fab" not in item.GetLayerName():
                continue
            if item.GetText() not in ("${REFERENCE}", fp.GetReference()):
                continue
            b = _text_box(item)
            hole = (b[0] - 0.06, b[1] - 0.06, b[2] + 0.06, b[3] + 0.06)
            break
        layer = pcbnew.B_Fab if back else pcbnew.F_Fab
        corners = (
            ((box[0], box[1]), (box[2], box[3])),
            ((box[0], box[3]), (box[2], box[1])),
        )
        for p, q in corners:
            for a, b in _runs_outside(p, q, hole):
                _add_seg(fp, a[0], a[1], b[0], b[1], layer)
        marked += 1
    return marked


def _fab_shape_count(fp, back):
    want = "B.Fab" if back else "F.Fab"
    return sum(1 for item in fp.GraphicalItems()
               if item.GetLayerName() == want and item.GetClass() != "PCB_TEXT")


def _edge_gap(pt, body):
    return min(pt[0] - body[0], body[2] - pt[0], pt[1] - body[1], body[3] - pt[1])


def _symbol_obstacles(fp, back, body):
    """Fab strokes that are a symbol, not the body outline or a pin-1 chamfer.

    A stroke counts when both ends sit inboard of the outline. Chamfer ends
    stay on the outline, so an empty centre is not treated as a symbol.
    """
    want = "B.Fab" if back else "F.Fab"
    obstacles = []
    for item in fp.GraphicalItems():
        if item.GetLayerName() != want or item.GetClass() == "PCB_TEXT":
            continue
        shape = item.GetShape()
        if shape == pcbnew.SHAPE_T_SEGMENT:
            a, b = _board_pt(item.GetStart()), _board_pt(item.GetEnd())
            if _edge_gap(a, body) <= 0.30 and _edge_gap(b, body) <= 0.30:
                continue
            box = (min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))
        elif shape in (pcbnew.SHAPE_T_CIRCLE, pcbnew.SHAPE_T_ARC):
            c = _board_pt(item.GetCenter())
            if _edge_gap(c, body) <= 0.45:
                continue
            box = _text_box(item)
        else:
            box = _text_box(item)
            inset = 0.35
            if (box[0] <= body[0] + inset or box[1] <= body[1] + inset
                    or box[2] >= body[2] - inset or box[3] >= body[3] - inset):
                continue
        obstacles.append((box[0] - 0.06, box[1] - 0.06, box[2] + 0.06, box[3] + 0.06))
    return obstacles


def _hits_any(box, obstacles):
    return any(_boxes_hit(box, ob, 0.0) for ob in obstacles)


def _clear_of_symbols(board):
    """Keep an empty body labelled in its middle. Move a label off a symbol.

    The old rule treated every multi-stroke outline as a symbol and parked the
    reference beside the body. A rectangle drawn as five segments then lost
    the empty centre. A real symbol (diode, crystal mark) stays covered only
    when the label cannot sit inside without crossing it.
    """
    rows = []
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        back = fp.GetLayer() == pcbnew.B_Cu
        body = _fab_body(fp, back)
        for item in fp.GraphicalItems():
            if item.GetClass() != "PCB_TEXT" or "Fab" not in item.GetLayerName():
                continue
            if item.GetText() not in ("${REFERENCE}", ref):
                continue
            obstacles = _symbol_obstacles(fp, back, body) if _usable(body) else []
            rows.append([item, back, body, obstacles])
    boxes = [(_text_box(row[0]), "B" if row[1] else "F") for row in rows]
    bodies = []
    for fp in board.GetFootprints():
        back = fp.GetLayer() == pcbnew.B_Cu
        body = _fab_body(fp, back)
        if body:
            bodies.append((body, "B" if back else "F"))
    moved = 0
    for i, (item, back, body, obstacles) in enumerate(rows):
        if not obstacles or not _usable(body):
            continue
        side = "B" if back else "F"
        cur = _text_box(item)
        if _fits(cur, body, 0.04) and not _hits_any(cur, obstacles):
            continue
        cx = (body[0] + body[2]) / 2
        cy = (body[1] + body[3]) / 2
        placed = False
        passes = []
        for height in (0.62, 0.48, 0.36, 0.28):
            probe = _apply_label(item, height, pcbnew.ANGLE_0, cx, cy)
            tw, th = probe[2] - probe[0], probe[3] - probe[1]
            inside_spots = []
            if body[2] - body[0] > tw + 0.16 and body[3] - body[1] > th + 0.16:
                steps = 4
                for ix in range(steps + 1):
                    for iy in range(steps + 1):
                        x = body[0] + tw / 2 + 0.08 + (body[2] - body[0] - tw - 0.16) * ix / steps
                        y = body[1] + th / 2 + 0.08 + (body[3] - body[1] - th - 0.16) * iy / steps
                        inside_spots.append((x, y))
            gap = 0.25
            outside_spots = (
                (cx, body[3] + gap + th / 2),
                (cx, body[1] - gap - th / 2),
                (body[2] + gap + tw / 2, cy),
                (body[0] - gap - tw / 2, cy),
            )
            passes.append((height, inside_spots, True))
            passes.append((height, outside_spots, False))
        # Inside spots first, at every size, before any outside spot.
        passes.sort(key=lambda p: 0 if p[2] else 1)
        for height, spots, want_inside in passes:
            for x, y in spots:
                trial = _apply_label(item, height, pcbnew.ANGLE_0, x, y)
                inside = _fits(trial, body, 0.04)
                if want_inside != inside:
                    continue
                if not inside and (trial[0] < 0 or trial[2] > 82 or trial[1] < -2 or trial[3] > 98):
                    continue
                if not inside and any(s == side and _boxes_hit(trial, b, 0.06) for b, s in bodies):
                    continue
                if inside and _hits_any(trial, obstacles):
                    continue
                if any(j != i and s == side and _boxes_hit(trial, ob, 0.06) for j, (ob, s) in enumerate(boxes)):
                    continue
                boxes[i] = (trial, side)
                moved += 1
                placed = True
                break
            if placed:
                break
        if not placed:
            _best_fit(item, body)
            boxes[i] = (_text_box(item), side)
    return moved


def spread_fab_refs(board):
    """Fit each Fab reference inside the Fab body on this board object.

    The export copy is the only thing modified. The label stays off the
    body outline. Parts with no usable body fall back to the courtyard.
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
            cy = _fab_body(fp, back)
            if not _usable(cy):
                cy = _courtyard(fp, back)
            if cy is None or (cy[2] - cy[0]) < 0.4 or (cy[3] - cy[1]) < 0.4:
                continue
            _box, height = _best_fit(item, cy)
            records.append((item, cy, back, fp))
            if height < 0.69:
                shrunk += 1
    shrunk += _clear_of_symbols(board)
    # Strings that still touch shrink in place. Do not pull a parked label back onto its symbol.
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
            item = records[i][0]
            height = max(0.22, _mm(item.GetTextHeight()) * 0.82)
            cur = _text_box(item)
            _apply_label(item, height, item.GetTextAngle(),
                         (cur[0] + cur[2]) / 2, (cur[1] + cur[3]) / 2)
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


def _board_pt(p):
    return (round(_mm(p.x) - 100.0, 3), round(_mm(p.y) - 100.0, 3))


def _hull(points):
    pts = sorted({(round(x, 3), round(y, 3)) for x, y in points})
    if len(pts) <= 2:
        return []

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower = []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def _fab_outline(fp, back):
    """Closed Fab outline of one footprint, in board millimetres."""
    want = "B.Fab" if back else "F.Fab"
    rects = []
    polys = []
    ends = []
    for item in fp.GraphicalItems():
        if item.GetLayerName() != want or item.GetClass() == "PCB_TEXT":
            continue
        shape = item.GetShape()
        if shape == pcbnew.SHAPE_T_RECT:
            a, b = _board_pt(item.GetStart()), _board_pt(item.GetEnd())
            rects.append([(a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1])])
        elif shape == pcbnew.SHAPE_T_POLY:
            chain = item.GetPolyShape().Outline(0)
            polys.append([_board_pt(chain.CPoint(i)) for i in range(chain.PointCount())])
        elif shape == pcbnew.SHAPE_T_SEGMENT:
            ends.append(_board_pt(item.GetStart()))
            ends.append(_board_pt(item.GetEnd()))
    if rects:
        return rects
    if polys:
        return polys
    hull = _hull(ends)
    return [hull] if len(hull) >= 3 else []


def _tp_disc(fp):
    """Center and radius of a test point, from its courtyard circle."""
    back = fp.GetLayer() == pcbnew.B_Cu
    want = "B.Courtyard" if back else "F.Courtyard"
    for item in fp.GraphicalItems():
        if item.GetLayerName() != want or item.GetShape() != pcbnew.SHAPE_T_CIRCLE:
            continue
        c = _board_pt(item.GetCenter())
        r = _mm(item.GetRadius())
        if r >= 0.3:
            return c[0], c[1], round(r, 3)
    box = _courtyard(fp, back)
    if box is None:
        return None
    r = min(box[2] - box[0], box[3] - box[1]) / 2
    if r < 0.3:
        return None
    return (box[0] + box[2]) / 2, (box[1] + box[3]) / 2, round(r, 3)


def write_assembly_marks(board):
    """DNP body outlines and test-point discs for the PDF overlay."""
    dnp = {"F": [], "B": []}
    tp = {"F": [], "B": []}
    for fp in board.GetFootprints():
        back = fp.GetLayer() == pcbnew.B_Cu
        side = "B" if back else "F"
        ref = fp.GetReference()
        if ref.startswith("TP"):
            disc = _tp_disc(fp)
            if disc:
                tp[side].append(disc)
            continue
        if not fp.IsDNP():
            continue
        for poly in _fab_outline(fp, back):
            if len(poly) >= 3:
                dnp[side].append(poly)
    path = os.path.join(fpl.BUILD, "assembly-marks.json")
    os.makedirs(fpl.BUILD, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump({"dnp": dnp, "tp": tp}, fh)
    print(f"dnp fills F {len(dnp['F'])} B {len(dnp['B'])}, tp discs F {len(tp['F'])} B {len(tp['B'])}")
    return path


def _project_pro(pcb_path):
    """Prefer sibling .kicad_pro; layoutN boards share the main project file."""
    cand = os.path.splitext(pcb_path)[0] + ".kicad_pro"
    if os.path.isfile(cand):
        return cand
    return os.path.splitext(fpl.PCB)[0] + ".kicad_pro"


def _save_keep_pro(board, pcb_path):
    """Save board without leaving an orphan sibling .kicad_pro for layoutN."""
    pro = _project_pro(pcb_path)
    sibling = os.path.splitext(pcb_path)[0] + ".kicad_pro"
    keep = open(pro, "rb").read()
    existed = os.path.isfile(sibling)
    board.Save(pcb_path)
    open(pro, "wb").write(keep)
    if sibling != os.path.normpath(pro) and not existed and os.path.isfile(sibling):
        os.remove(sibling)


def save_export_board(board, pcb_path=None):
    pcb_path = pcb_path or fpl.PCB
    os.makedirs(fpl.BUILD, exist_ok=True)
    tmp = os.path.join(fpl.BUILD, "silk-export.kicad_pcb")
    _save_keep_pro(board, tmp)
    # drop orphan pro next to the export copy if pcbnew created one
    orphan = os.path.splitext(tmp)[0] + ".kicad_pro"
    if os.path.isfile(orphan):
        os.remove(orphan)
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


def export_maps(board_path, name_suffix=""):
    cli = os.path.join(fpl.KICAD, "bin", "kicad-cli.exe")
    os.makedirs(ASSEMBLY, exist_ok=True)
    os.makedirs(fpl.BUILD, exist_ok=True)
    jobs = (
        (f"refdes-top{name_suffix}.pdf", ["--layers", "F.Fab,Edge.Cuts"], False),
        (f"refdes-bottom{name_suffix}.pdf", ["--layers", "B.Fab,Edge.Cuts", "--mirror"], True),
    )
    for name, extra, bottom in jobs:
        staged = os.path.join(fpl.BUILD, name)
        final = os.path.join(ASSEMBLY, name)
        subprocess.run(
            [cli, "pcb", "export", "pdf", "--mode-single", "-o", staged, *extra,
             "--exclude-value", "--black-and-white", "--scale", "0", board_path],
            check=True,
        )
        overlay = os.path.join(os.path.dirname(__file__), "amoled_overlay.py")
        if bottom:
            subprocess.run(["py", "-3", overlay, staged, "bottom"], check=True)
        else:
            subprocess.run(["py", "-3", overlay, staged], check=True)
        copy_over(staged, final)
        print(final)


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description="Hide silk refs and export assembly refdes PDFs")
    ap.add_argument("--pcb", default=fpl.PCB, help="path to .kicad_pcb (default: main board)")
    ap.add_argument("--suffix", default="", help="PDF name suffix, e.g. -layout2")
    args = ap.parse_args(argv)
    pcb_path = os.path.abspath(args.pcb)
    if not os.path.isfile(pcb_path):
        raise SystemExit(f"PCB not found: {pcb_path}")
    board = pcbnew.LoadBoard(pcb_path)
    hidden = 0
    for fp in board.GetFootprints():
        ref = fp.Reference()
        if ref.IsVisible():
            ref.SetVisible(False)
            hidden += 1
    if hidden:
        _save_keep_pro(board, pcb_path)
    still = sum(1 for fp in board.GetFootprints() if fp.Reference().IsVisible())
    raised = raise_fab_refs(board)
    moved, shrunk, _stuck, remain = spread_fab_refs(board)
    print(f"pcb {pcb_path}")
    print(f"hidden {hidden}, still visible {still}, fab ref raised {raised}")
    write_assembly_marks(board)
    marked = mark_dnp(board)
    print(f"fab ref fitted {moved}, shrunk {shrunk}, overlaps {remain}, dnp marks {marked}")
    export_maps(save_export_board(board, pcb_path), name_suffix=args.suffix)


if __name__ == "__main__":
    main()
