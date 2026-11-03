
"""Clear non-power R/C overlapping J1301/J1302/J1303 keepouts."""
from __future__ import annotations
import math, re
from pathlib import Path
import importlib.util

ROOT = Path(r"C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform")
spec = importlib.util.spec_from_file_location(
    "p", str(ROOT / "hardware/kicad/pascal-sdr-min/_scripts/_place_rc_nonpower_layout2.py")
)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

LY2 = m.LY2
TARGETS = {"J1301", "J1302", "J1303"} | m.LOCKED_USB_GPPO | m.HMI_FIXED


def boxes_for(ly2p):
    out = []
    for r, d in ly2p.items():
        if r not in TARGETS:
            continue
        if r.startswith("J01"):
            hx, hy = 6.2, 5.2
        elif r in m.LOCKED_USB_GPPO:
            hx, hy = 4.0, 4.0
        elif r in ("J1301", "J1302"):
            hx, hy = 9.2, 5.7
        elif r == "J1303":
            hx, hy = 13.2, 6.7
        elif r.startswith("SW"):
            hx, hy = 2.6, 2.3
        elif r.startswith("D"):
            hx, hy = 1.9, 1.6
        else:
            hx, hy = 4.2, 3.2
        out.append((r, m.aabb(d["x"], d["y"], hx, hy)))
    return out


def free_slot(x0, y0, layer, hx, hy, boxes, occupied):
    cx = (m.EDGE[0] + m.EDGE[2]) / 2
    cy = (m.EDGE[1] + m.EDGE[3]) / 2
    for rad in [i * 0.45 for i in range(0, 50)]:
        n = 1 if rad < 0.1 else max(8, int(2 * math.pi * rad / 0.45))
        for i in range(n):
            ang = 2 * math.pi * i / n
            x = x0 + rad * math.cos(ang)
            y = y0 + rad * math.sin(ang)
            # bias to board center
            if rad > 0:
                x += 0.25 * (cx - x0) / (abs(cx - x0) + abs(cy - y0) + 1) * rad
                y += 0.25 * (cy - y0) / (abs(cx - x0) + abs(cy - y0) + 1) * rad
            x, y = m.clamp_safe(x, y, hx, hy)
            box = m.aabb(x, y, hx, hy)
            if any(m.overlap(box, hb) for _, hb in boxes):
                continue
            if any(ol == layer and m.overlap(box, ob) for ol, ob, _ in occupied):
                continue
            return x, y
    return None


def set_at(block, x, y, rot):
    at_str = f"(at {x:.4f} {y:.4f}" + (f" {rot:g}" if abs(rot) > 1e-9 else "") + ")"
    return re.sub(r"\(at\s+[-\d.]+\s+[-\d.]+(?:\s+[-\d.]+)?\)", at_str, block, count=1)


def main():
    text = LY2.read_text(encoding="utf-8")
    ly2p = m.extract_fps(text)
    sch = m.extract_sch_rc()
    minp = m.extract_fps(m.MIN.read_text(encoding="utf-8"))
    include, defer, reasons = m.classify(sch, minp)
    lock_snap = {r: (ly2p[r]["x"], ly2p[r]["y"], ly2p[r]["rot"]) for r in m.LOCKED_USB_GPPO}

    boxes = boxes_for(ly2p)
    # find offenders among include R/C
    offenders = []
    for r in include:
        if r not in ly2p:
            continue
        d = ly2p[r]
        box = m.aabb(d["x"], d["y"], *m.pkg_half(d["fp"]))
        for name, hb in boxes:
            if m.overlap(box, hb):
                offenders.append(r)
                break
    print("offenders", len(offenders))

    occupied = []
    for r, d in ly2p.items():
        if r in offenders:
            continue
        hx, hy = m.pkg_half(d["fp"])
        occupied.append((d["layer"], m.aabb(d["x"], d["y"], hx * 0.85, hy * 0.85), r))

    out = []
    last = 0
    i = 0
    moved = 0
    failed = []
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
        if ref in offenders:
            d = ly2p[ref]
            hx, hy = m.pkg_half(d["fp"])
            slot = free_slot(d["x"], d["y"], d["layer"], hx, hy, boxes, occupied)
            if slot is None:
                alt = "B.Cu" if d["layer"].startswith("F") else "F.Cu"
                slot = free_slot(d["x"], d["y"], alt, hx, hy, boxes, occupied)
                if slot:
                    x, y = slot
                    block = re.sub(r'\(layer\s+"[^"]+"\)', f'(layer "{alt}")', block, count=1)
                    block = set_at(block, x, y, d["rot"])
                    occupied.append((alt, m.aabb(x, y, hx, hy), ref))
                    moved += 1
                else:
                    failed.append(ref)
                    occupied.append((d["layer"], m.aabb(d["x"], d["y"], hx, hy), ref))
            else:
                x, y = slot
                block = set_at(block, x, y, d["rot"])
                occupied.append((d["layer"], m.aabb(x, y, hx, hy), ref))
                moved += 1
        out.append(text[last:start])
        out.append(block)
        last = j
        i = j
    out.append(text[last:])
    new_text = m.ensure_locked_flags("".join(out))
    if new_text.count("(") != new_text.count(")"):
        raise SystemExit("paren")
    LY2.write_text(new_text, encoding="utf-8", newline="\n")

    verify = m.extract_fps(LY2.read_text(encoding="utf-8"))
    for r, snap in lock_snap.items():
        d = verify[r]
        if abs(d["x"] - snap[0]) > 1e-6 or abs(d["y"] - snap[1]) > 1e-6:
            raise SystemExit(f"lock moved {r}")
    boxes2 = boxes_for(verify)
    still = []
    for r in include:
        if r not in verify:
            continue
        d = verify[r]
        box = m.aabb(d["x"], d["y"], *m.pkg_half(d["fp"]))
        for name, hb in boxes2:
            if m.overlap(box, hb):
                still.append((r, name))
                break
    # gasket
    gasket = []
    for r in include:
        d = verify[r]
        hx, hy = m.pkg_half(d["fp"])
        x, y = d["x"], d["y"]
        if x - hx < m.EDGE[0] + m.GASKET or x + hx > m.EDGE[2] - m.GASKET or y - hy < m.EDGE[1] + m.GASKET or y + hy > m.EDGE[3] - m.GASKET:
            gasket.append(r)
    print("moved", moved, "failed", failed, "still", len(still), "gasket", len(gasket))
    print("still sample", still[:20])

if __name__ == "__main__":
    main()
