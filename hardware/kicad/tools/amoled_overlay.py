"""Stamp the front refdes map.

Board millimetres match floorplan: origin at the RF-edge left corner, y toward
the USB edge. Red is the HD191001C33 glass on the board, and also the 30 mm
fan pocket below the tall crystals. Green is the hole through the 5 mm plate over
the vertical screen socket. Yellow marks the three LEDs. Brown is the fan
header courtyard. Blue is the slot in the aluminum over that header. The LEDs
are on the front, outside the screen socket, and show through the plate hole.
The bottom map is mirrored. LEDs, fan, header and slot are drawn on both maps,
with the glyphs left upright.
RF port names sit just outside the board edge: GNSS, RX1, RX2, ORX1, ORX2,
TX1, TX2 on the RF edge, and 10MHz on the rubidium port.
"""
import json
import os
import sys

import fitz

BOARD_W = 82.0
BOARD_H = 96.0
# glass on the board, tail on the plate, plate hole, FXZT body outline
# Socket anchor (63.16, 90.30). Glass and tail follow it, so the tail length is unchanged.
# The hole still runs to the board edge so the LEDs below the socket stay visible.
GLASS = (51.96, 14.13, 75.36, 65.45)
TAIL = (58.06, 65.45, 68.26, 86.30)
OPENING = (55.76, 86.30, 70.00, 96.00)
BODY = (56.76, 88.88, 69.56, 91.72)
# KDB0305HA3-00 nominal 30 mm body. Top edge is 3 mm below the Y0402
# body (fab ends at y = 40.37), so the pocket is not over the tall cans.
FAN = (1.5, 43.37, 31.5, 73.37)
# J1202 courtyard at (3.5, 20.3), rotation 90. Long side runs with the left edge.
FAN_CONN = (2.345, 17.315, 5.145, 23.285)
# Header body 5.38 x 1.70 plus 0.8 mm. The cell side stops at 23.65 so it
# stays 0.14 mm clear of the BT1101 courtyard.
FAN_SLOT = (1.85, 16.81, 5.15, 23.65)
# function label, connector x, connector y. Text is drawn off the board.
PORTS = (
    ("GNSS", 11.0, 0.0),
    ("RX1", 21.0, 0.0),
    ("RX2", 31.0, 0.0),
    ("ORX1", 41.0, 0.0),
    ("ORX2", 51.0, 0.0),
    ("TX1", 61.0, 0.0),
    ("TX2", 71.0, 0.0),
    ("10MHz", 73.0, 96.0),
)
# courtyard of the LEDs on the front, board mm
LEDS = (
    ("D1202", (58.025, 92.91, 60.115, 95.00)),
    ("D1201", (62.115, 92.91, 64.205, 95.00)),
    ("D0115", (66.205, 93.31, 68.515, 95.00)),
)


def board_frame(page):
    verticals = []
    for dr in page.get_drawings():
        for it in dr["items"]:
            if it[0] != "l":
                continue
            a, b = it[1], it[2]
            if abs(a.x - b.x) > 1.0 or abs(a.y - b.y) < 300:
                continue
            verticals.append((abs(a.y - b.y), a.x, min(a.y, b.y), max(a.y, b.y)))
    verticals.sort(reverse=True)
    left, right = sorted(verticals[:2], key=lambda t: t[1])
    x0, y0 = left[1], min(left[2], right[2])
    x1, y1 = right[1], max(left[3], right[3])
    return x0, y0, (x1 - x0) / BOARD_W, (y1 - y0) / BOARD_H


def rect(frame, box, mirror=False):
    if mirror:
        box = (BOARD_W - box[2], box[1], BOARD_W - box[0], box[3])
    x0, y0, sx, sy = frame
    return fitz.Rect(x0 + box[0] * sx, y0 + box[1] * sy,
                     x0 + box[2] * sx, y0 + box[3] * sy)


def _pdf_pt(frame, x, y, mirror):
    x0, y0, sx, sy = frame
    if mirror:
        x = BOARD_W - x
    return fitz.Point(x0 + x * sx, y0 + y * sy)


def draw_marks(page, frame, mirror, pdf_path):
    """Light gray DNP bodies and light-blue test-point discs, behind the strokes."""
    path = os.path.join(os.path.dirname(pdf_path), "assembly-marks.json")
    if not os.path.isfile(path):
        return
    data = json.load(open(path, encoding="utf-8"))
    side = "B" if mirror else "F"
    shape = page.new_shape()
    for poly in data.get("dnp", {}).get(side, []):
        shape.draw_polyline([_pdf_pt(frame, x, y, mirror) for x, y in poly])
        shape.finish(fill=(0.78, 0.78, 0.78), color=None, closePath=True, width=0)
    for cx, cy, radius in data.get("tp", {}).get(side, []):
        c = _pdf_pt(frame, cx, cy, mirror)
        shape.draw_circle(c, radius * frame[2])
        shape.finish(fill=(0.55, 0.78, 0.95), color=None, closePath=True, width=0)
    shape.commit(overlay=False)


def draw_ports(page, frame, mirror):
    """Name each RF port in the margin, outside the board outline."""
    x0, y0, sx, sy = frame
    for text, x, y in PORTS:
        if mirror:
            x = BOARD_W - x
        # Snout of a GPPO hangs about 1.7 mm past the edge. Sit the label beyond that.
        label_y = -3.4 if y < 48 else BOARD_H + 3.4
        cx = x0 + x * sx
        cy = y0 + label_y * sy
        page.insert_textbox(
            fitz.Rect(cx - 22, cy - 6, cx + 22, cy + 6),
            text, fontsize=7, fontname="helv", color=(0, 0, 0),
            align=fitz.TEXT_ALIGN_CENTER,
        )


def _arrow(page, frame, tail, head, color, mirror):
    """Board-mm arrow. X is mirrored with the bottom sheet so it keeps the physical edge."""
    a = _pdf_pt(frame, tail[0], tail[1], mirror)
    b = _pdf_pt(frame, head[0], head[1], mirror)
    vx, vy = b.x - a.x, b.y - a.y
    length = (vx * vx + vy * vy) ** 0.5
    if length < 1:
        return
    ux, uy = vx / length, vy / length
    px, py = -uy, ux
    barb = 7.0
    wing = 3.2
    left = fitz.Point(b.x - ux * barb + px * wing, b.y - uy * barb + py * wing)
    right = fitz.Point(b.x - ux * barb - px * wing, b.y - uy * barb - py * wing)
    shape = page.new_shape()
    shape.draw_line(a, b)
    shape.draw_line(b, left)
    shape.draw_line(b, right)
    shape.finish(color=color, width=1.5)
    shape.commit()


def _label(page, frame, box, text, size, color, mirror, font="helv"):
    r = rect(frame, box, mirror=mirror)
    page.insert_textbox(
        fitz.Rect(r.x0, r.y0, r.x1, r.y1),
        text, fontsize=size, fontname=font, color=color, align=fitz.TEXT_ALIGN_CENTER,
    )


def stamp(path, bottom=False):
    doc = fitz.open(path)
    page = doc[0]
    frame = board_frame(page)
    glass, tail, opening, body = (rect(frame, b) for b in (GLASS, TAIL, OPENING, BODY))
    # PDF y grows upward. Lowering the mediabox origin adds space under the
    # drawing and leaves PyMuPDF's top-left coordinates where they are.
    extra_y = glass.y1 + 16 - page.rect.y1
    extra_x = glass.x1 + 12 - page.rect.x1
    if extra_y > 0 or extra_x > 0:
        mb = page.mediabox
        page.set_mediabox(fitz.Rect(mb.x0, mb.y0 - max(extra_y, 0),
                                    mb.x1 + max(extra_x, 0), mb.y1))
    draw_marks(page, frame, mirror=bottom, pdf_path=path)
    shape = page.new_shape()
    if not bottom:
        shape.draw_rect(glass)
        shape.finish(color=(0.8, 0, 0), fill=(1, 0.55, 0.55), width=1.4,
                     fill_opacity=0.28, stroke_opacity=1)
        shape.draw_rect(tail)
        shape.finish(color=(0.8, 0, 0), fill=(1, 0.35, 0.35), width=1.1,
                     fill_opacity=0.35, stroke_opacity=1)
        shape.draw_rect(opening)
        shape.finish(color=(0.0, 0.45, 0.15), fill=(0.55, 0.9, 0.55), width=1.6,
                     fill_opacity=0.45, stroke_opacity=1)
        shape.draw_rect(body)
        shape.finish(color=(0.0, 0.35, 0.1), width=1.2, stroke_opacity=1)
    for _name, box in LEDS:
        grown = (box[0] - 0.35, box[1] - 0.35, box[2] + 0.35, box[3] + 0.35)
        shape.draw_rect(rect(frame, grown, mirror=bottom))
        shape.finish(color=(0.72, 0.45, 0.0), fill=(1, 0.82, 0.1), width=1.6,
                     fill_opacity=0.22, stroke_opacity=1)
    shape.draw_rect(rect(frame, FAN, mirror=bottom))
    shape.finish(color=(0.75, 0, 0), fill=(1, 0.40, 0.40), width=1.7,
                 fill_opacity=0.16, stroke_opacity=1)
    shape.draw_rect(rect(frame, FAN_SLOT, mirror=bottom))
    shape.finish(color=(0.05, 0.20, 0.70), fill=(0.45, 0.65, 1.0), width=1.5,
                 fill_opacity=0.35, stroke_opacity=1)
    shape.draw_rect(rect(frame, FAN_CONN, mirror=bottom))
    shape.finish(color=(0.42, 0.20, 0.06), fill=(0.62, 0.40, 0.22), width=1.5,
                 fill_opacity=0.40, stroke_opacity=1)
    shape.commit()
    draw_ports(page, frame, mirror=bottom)
    # Label face is the intake and faces the cavity. On that face the outlet
    # arrow points at one edge and the leads leave the opposite corner. Rotated
    # so the outlet leaves the left board edge; the leads then sit at the
    # bottom-right corner.
    _arrow(page, frame, (18.0, 52.0), (4.2, 52.0), (0.55, 0, 0), bottom)
    _label(page, frame, (4.4, 47.6, 16.5, 51.2), "出风", 8, (0.55, 0, 0), bottom, font="china-s")
    _label(page, frame, (16.8, 47.6, 31.2, 51.2), "进风", 8, (0.15, 0.15, 0.45), bottom, font="china-s")
    _label(page, frame, (16.2, 54.6, 31.2, 58.4), "铭牌朝腔", 7, (0.15, 0.15, 0.45), bottom, font="china-s")
    _label(page, frame, (1.5, 66.5, 31.5, 71.2), "FAN", 9, (0.7, 0, 0), bottom)
    _label(page, frame, (0.30, 14.45, 5.40, 16.62), "J1202", 5, (0.42, 0.20, 0.06), bottom)
    _label(page, frame, (0.30, 12.20, 5.40, 14.37), "铝槽", 5, (0.05, 0.20, 0.70), bottom, font="china-s")
    if bottom:
        tmp = path + ".tmp"
        doc.save(tmp, garbage=4, deflate=True)
        doc.close()
        os.replace(tmp, path)
        print("overlay", path)
        return
    page.insert_textbox(
        fitz.Rect(glass.x0, glass.y0 + glass.height * 0.42,
                  glass.x1, glass.y0 + glass.height * 0.58),
        "AMOLED\nHD191001C33",
        fontsize=8, fontname="helv", color=(0.7, 0, 0), align=fitz.TEXT_ALIGN_CENTER,
    )
    page.insert_textbox(
        fitz.Rect(opening.x0, opening.y0 + 2, opening.x1, body.y0),
        "plate hole",
        fontsize=6, fontname="helv", color=(0.0, 0.35, 0.1), align=fitz.TEXT_ALIGN_CENTER,
    )
    tmp = path + ".tmp"
    doc.save(tmp, garbage=4, deflate=True)
    doc.close()
    os.replace(tmp, path)
    print("overlay", path)


if __name__ == "__main__":
    stamp(sys.argv[1], bottom=len(sys.argv) > 2 and sys.argv[2] == "bottom")
