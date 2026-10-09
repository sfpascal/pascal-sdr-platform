"""Extract pad / mask / stencil geometry from TI "EXAMPLE BOARD LAYOUT" PDF pages.

TI land-pattern pages are vector drawings: solid blue (0, .5, 1) = copper,
dashed blue = metal under solder mask, green = solder-mask opening, red (on the
stencil page) = paste aperture.  Shapes are converted to millimetres about the
package centre and written to ../src/land/<name>.json, which gen_pascal_lib.py
consumes.  Needs PyMuPDF (fitz) and the datasheet PDFs (Git LFS).

Scale is calibrated per page from a known pad pitch (TI's printed "SCALE: nnX"
is not reliable after page fitting).  Origin is the centre of the bounding box
of all solid shapes of the page (all three packages are symmetric in extent).

    py -3 extract_ti_land.py
"""
import json
import math
import os

import fitz

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
DS = os.path.join(REPO, "docs", "datasheet")
OUT = os.path.join(HERE, "..", "src", "land")

BLUE = (0.0, 0.5, 1.0)
GREEN = (0.43, 0.87, 0.0)
RED = (1.0, 0.0, 0.0)

# name -> (pdf, land page, stencil page, pad pitch in mm used for calibration,
#          y limit in pt that excludes the "SOLDER MASK DETAILS" figures below the land pattern)
JOBS = {
    "TI_RPY0014A": ("TPS62916-Q1/tps62916-q1.pdf", 36, 37, 0.5, 420),
    "TI_RPW0010A": ("TPS25947/tps25947.pdf", 73, 74, 0.45, 420),
    "TI_RPU0010A": ("TPS62913/tps62913.pdf", 39, 40, 0.5, 420),
}


def _near(c, ref, tol=0.03):
    return c is not None and all(abs(a - b) <= tol for a, b in zip(c, ref))


def segments(page, color):
    out = []
    for g in page.get_drawings():
        if not _near(g.get("color"), color):
            continue
        for it in g["items"]:
            if it[0] == "l":
                out.append(("l", (it[1].x, it[1].y), (it[2].x, it[2].y)))
            elif it[0] == "c":
                out.append(("c", (it[1].x, it[1].y), (it[4].x, it[4].y)))
            elif it[0] == "re":
                r = it[1]
                pts = [(r.x0, r.y0), (r.x1, r.y0), (r.x1, r.y1), (r.x0, r.y1)]
                for i in range(4):
                    out.append(("l", pts[i], pts[(i + 1) % 4]))
    return out


def clusters(segs, tol=0.6):
    parent = list(range(len(segs)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    ends = sorted([(s[1], i) for i, s in enumerate(segs)] + [(s[2], i) for i, s in enumerate(segs)])
    for a in range(len(ends)):
        for b in range(a + 1, len(ends)):
            if ends[b][0][0] - ends[a][0][0] > tol:
                break
            if abs(ends[b][0][1] - ends[a][0][1]) <= tol:
                parent[find(ends[a][1])] = find(ends[b][1])
    groups = {}
    for i, s in enumerate(segs):
        groups.setdefault(find(i), []).append(s)
    return list(groups.values())


def polygon(cl, tol=0.6):
    """Chain a closed outline and return its sharp-corner vertices (rounded corners removed)."""
    segs = list(cl)
    loop = [segs.pop(0)]
    cur = loop[0][2]
    while segs:
        for i, s in enumerate(segs):
            if math.dist(s[1], cur) <= tol:
                loop.append(s)
                cur = s[2]
                segs.pop(i)
                break
            if math.dist(s[2], cur) <= tol:
                loop.append((s[0], s[2], s[1]))
                cur = s[1]
                segs.pop(i)
                break
        else:
            return None
    lines = [s for s in loop if s[0] == "l" and math.dist(s[1], s[2]) > 0.3]
    verts = []
    n = len(lines)
    for i in range(n):
        (x1, y1), (x2, y2) = lines[i][1], lines[i][2]
        (x3, y3), (x4, y4) = lines[(i + 1) % n][1], lines[(i + 1) % n][2]
        d = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        if abs(d) < 1e-6:
            verts.append((x2, y2))
            continue
        t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / d
        verts.append((x1 + t * (x2 - x1), y1 + t * (y2 - y1)))
    return verts


def _bbox(cl):
    xs = [p[0] for s in cl for p in s[1:]]
    ys = [p[1] for s in cl for p in s[1:]]
    return (min(xs), min(ys), max(xs), max(ys))


def shapes(page, color, ymax, dashed=False):
    """dashed=False: closed outlines.  dashed=True: TI draws the dashed "metal under
    solder mask" outline as many short solid strokes; those leftovers are re-clustered
    with a wider gap tolerance and returned as rectangles."""
    res = []
    segs = [s for s in segments(page, color) if max(s[1][1], s[2][1]) < ymax]
    good, small = [], []
    for cl in clusters(segs):
        b = _bbox(cl)
        (good if b[2] - b[0] >= 3 and b[3] - b[1] >= 3 else small).append(cl)
    if dashed:
        for cl in clusters([s for c in small for s in c], tol=3.5):
            b = _bbox(cl)
            if b[2] - b[0] >= 3 and b[3] - b[1] >= 3:
                res.append({"bbox": b, "poly": None})
        return res
    for cl in good:
        bbox = _bbox(cl)
        poly = polygon(cl)
        rect = poly is not None and len(poly) == 4
        res.append({"bbox": bbox, "poly": None if rect else poly})
    return res


def calibrate(sh, pitch_mm):
    """pt/mm from the smallest repeated centre spacing of equally sized shapes."""
    cs = sorted(((s["bbox"][0] + s["bbox"][2]) / 2, (s["bbox"][1] + s["bbox"][3]) / 2,
                 s["bbox"][2] - s["bbox"][0], s["bbox"][3] - s["bbox"][1]) for s in sh)
    best = None
    for i, a in enumerate(cs):
        for b in cs[i + 1:]:
            if abs(a[2] - b[2]) > 0.3 or abs(a[3] - b[3]) > 0.3 or abs(a[0] - b[0]) > 0.5:
                continue
            d = abs(a[1] - b[1])
            if d > 1 and (best is None or d < best):
                best = d
    return best / pitch_mm


def to_mm(sh, org, k):
    out = []
    for s in sh:
        x0, y0, x1, y1 = s["bbox"]
        d = {"rect": [round((x0 - org[0]) / k, 4), round((y0 - org[1]) / k, 4),
                      round((x1 - org[0]) / k, 4), round((y1 - org[1]) / k, 4)]}
        if s["poly"]:
            d["poly"] = [[round((x - org[0]) / k, 4), round((y - org[1]) / k, 4)] for x, y in s["poly"]]
        out.append(d)
    return out


def origin(sh):
    xs = [v for s in sh for v in (s["bbox"][0], s["bbox"][2])]
    ys = [v for s in sh for v in (s["bbox"][1], s["bbox"][3])]
    return ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2)


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, (pdf, land, sten, pitch, ymax) in JOBS.items():
        doc = fitz.open(os.path.join(DS, pdf))
        p = doc[land - 1]
        cu = shapes(p, BLUE, ymax)
        k = calibrate(cu, pitch)
        org = origin(cu)
        data = {
            "source": f"docs/datasheet/{pdf} p{land} (land) / p{sten} (stencil)",
            "pt_per_mm_land": round(k, 3),
            "copper": to_mm(cu, org, k),
            "metal_under_mask": to_mm(shapes(p, BLUE, ymax, dashed=True), org, k),
            "mask_opening": to_mm(shapes(p, GREEN, ymax), org, k),
        }
        ps = doc[sten - 1]
        red = shapes(ps, RED, ymax)
        ks = calibrate(red, pitch)
        data["pt_per_mm_stencil"] = round(ks, 3)
        data["paste"] = to_mm(red, origin(red), ks)
        with open(os.path.join(OUT, name + ".json"), "w", encoding="utf-8") as f:
            json.dump(data, f, indent=1)
        print(name, "copper", len(data["copper"]), "paste", len(data["paste"]), "k", data["pt_per_mm_land"], data["pt_per_mm_stencil"])


if __name__ == "__main__":
    main()
