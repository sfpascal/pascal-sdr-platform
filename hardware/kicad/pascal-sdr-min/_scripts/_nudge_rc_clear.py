
"""Nudge leftover non-power R/C clear of USB/GPPO/HMI/B2B/M.2 hard keepouts."""
from __future__ import annotations
import math, re, uuid
from pathlib import Path
import importlib.util

ROOT = Path(r"C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform")
spec = importlib.util.spec_from_file_location(
    "p", str(ROOT / "hardware/kicad/pascal-sdr-min/_scripts/_place_rc_nonpower_layout2.py")
)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

LY2 = m.LY2
EDGE = m.EDGE
SAFE = m.SAFE
LOCKED = m.LOCKED_USB_GPPO
HMI = m.HMI_FIXED
CONN = {"J1301", "J1302", "J1303"}

LEFTOVERS = [
    "C0477","C0548","C0703","C0708","C0713","C1301","C1303","C1307","C1321",
    "C1401","C1402","C1403","C1405","C1406",
    "R0133","R0134","R0168","R0170","R0173","R0191","R0216","R0309","R0405",
    "R0507","R0711","R0713","R0722","R0723","R0725","R1200","R1301","R1303",
]


def hard_boxes(ly2p):
    boxes = []
    for r, d in ly2p.items():
        if r in LOCKED:
            hx, hy = (6.2, 5.2) if r.startswith("J01") else (4.0, 4.0)
        elif r in HMI:
            if r.startswith("SW"):
                hx, hy = 2.6, 2.3
            elif r.startswith("D"):
                hx, hy = 1.9, 1.6
            else:
                hx, hy = 4.2, 3.2
        elif r in ("J1301", "J1302"):
            hx, hy = 9.2, 5.7
        elif r == "J1303":
            hx, hy = 13.2, 6.7
        else:
            continue
        boxes.append((r, m.aabb(d["x"], d["y"], hx, hy)))
    return boxes


def free_slot(x0, y0, layer, hx, hy, boxes, occupied, prefer_dy=-1.0):
    """Spiral search for free position near x0,y0."""
    for rad in [i * 0.5 for i in range(0, 40)]:
        n = 1 if rad < 0.1 else max(8, int(2 * math.pi * rad / 0.5))
        for i in range(n):
            ang = 2 * math.pi * i / n
            # bias toward board center (away from bottom USB/HMI edge)
            x = x0 + rad * math.cos(ang)
            y = y0 + rad * math.sin(ang) + prefer_dy * rad * 0.35
            x, y = m.clamp_safe(x, y, hx, hy)
            box = m.aabb(x, y, hx, hy)
            hit = False
            for _, hb in boxes:
                if m.overlap(box, hb):
                    hit = True
                    break
            if hit:
                continue
            for ob in occupied:
                if ob[0] == layer and m.overlap(box, ob[1]):
                    hit = True
                    break
            if hit:
                continue
            return x, y
    return None


def set_at(block, x, y, rot):
    at_str = f"(at {x:.4f} {y:.4f}" + (f" {rot:g}" if abs(rot) > 1e-9 else "") + ")"
    return re.sub(r"\(at\s+[-\d.]+\s+[-\d.]+(?:\s+[-\d.]+)?\)", at_str, block, count=1)


def main():
    text = LY2.read_text(encoding="utf-8")
    # snapshot locks
    ly2p = m.extract_fps(text)
    lock_snap = {r: (ly2p[r]["x"], ly2p[r]["y"], ly2p[r]["rot"]) for r in LOCKED}

    boxes = hard_boxes(ly2p)
    # occupied = all non-leftover parts approx
    occupied = []
    for r, d in ly2p.items():
        if r in LEFTOVERS:
            continue
        hx, hy = m.pkg_half(d["fp"])
        occupied.append((d["layer"], m.aabb(d["x"], d["y"], hx * 0.9, hy * 0.9), r))

    # rewrite footprints in stream
    out = []
    last = 0
    i = 0
    moved = []
    while True:
        mm = re.search(r'\(footprint\s+"([^"]+)"', text[i:])
        if not mm:
            break
        start = i + mm.start()
        depth = 0
        j = start
        while j < len(text):
            if text[j] == "(":
                depth += 1
            elif text[j] == ")":
                depth -= 1
                if depth == 0:
                    j += 1
                    break
            j += 1
        block = text[start:j]
        rm = re.search(r'\(property\s+"Reference"\s+"([^"]+)"', block)
        ref = rm.group(1) if rm else ""
        if ref in LEFTOVERS:
            d = ly2p[ref]
            hx, hy = m.pkg_half(d["fp"])
            # prefer move inland (smaller Y toward center ~148)
            prefer = -1.0 if d["y"] > 170 else (1.0 if d["y"] < 110 else 0.0)
            # GNSS/top: push +Y inland from top GPPO
            if ref == "R1200" or d["y"] < 110:
                prefer = 1.0
            # left B2B: push +X
            slot = free_slot(d["x"], d["y"], d["layer"], hx, hy, boxes, occupied, prefer_dy=prefer)
            if slot is None:
                # try opposite layer
                alt_layer = "B.Cu" if d["layer"].startswith("F") else "F.Cu"
                slot2 = free_slot(d["x"], d["y"], alt_layer, hx, hy, boxes, occupied, prefer_dy=prefer)
                if slot2:
                    x, y = slot2
                    block = re.sub(r'\(layer\s+"[^"]+"\)', f'(layer "{alt_layer}")', block, count=1)
                    block = set_at(block, x, y, d["rot"])
                    occupied.append((alt_layer, m.aabb(x, y, hx, hy), ref))
                    moved.append((ref, d["x"], d["y"], d["layer"], x, y, alt_layer))
                else:
                    print("FAIL find slot", ref)
                    occupied.append((d["layer"], m.aabb(d["x"], d["y"], hx, hy), ref))
            else:
                x, y = slot
                block = set_at(block, x, y, d["rot"])
                occupied.append((d["layer"], m.aabb(x, y, hx, hy), ref))
                moved.append((ref, d["x"], d["y"], d["layer"], x, y, d["layer"]))
        out.append(text[last:start])
        out.append(block)
        last = j
        i = j
    out.append(text[last:])
    new_text = "".join(out)
    new_text = m.ensure_locked_flags(new_text)
    if new_text.count("(") != new_text.count(")"):
        raise SystemExit("paren imbalance")
    LY2.write_text(new_text, encoding="utf-8", newline="\n")

    verify = m.extract_fps(LY2.read_text(encoding="utf-8"))
    for r, snap in lock_snap.items():
        d = verify[r]
        if abs(d["x"] - snap[0]) > 1e-6 or abs(d["y"] - snap[1]) > 1e-6:
            raise SystemExit(f"lock moved {r}")
    # recount leftovers
    boxes2 = hard_boxes(verify)
    still = []
    for ref in LEFTOVERS:
        d = verify[ref]
        box = m.aabb(d["x"], d["y"], *m.pkg_half(d["fp"]))
        for name, hb in boxes2:
            if m.overlap(box, hb):
                still.append((ref, name, d["x"], d["y"], d["layer"]))
                break
    print("moved", len(moved), "still_overlap", len(still))
    for s in still:
        print(" STILL", s)
    for t in moved[:40]:
        print(" MOVE", t[0], f"({t[1]:.2f},{t[2]:.2f}){t[3]} -> ({t[4]:.2f},{t[5]:.2f}){t[6]}")

if __name__ == "__main__":
    main()
