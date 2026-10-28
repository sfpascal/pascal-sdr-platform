"""Place F06 TP0962-65 near U0901 SYNCIN and F04 TP0463 near U0501 PS_REF_CLK.

Low-speed trial placement only. Does NOT route JESD/SYNCIN/LPDDR final copper.
Does NOT change freeze docs. Dry-run default; --write saves PCB + JSON.

Under-BGA back-side TPs already exist on this board; occupancy uses same-side
footprint courtyards only (not every BGA ball AABB), matching prior TP practice.
Picks the closest free cell within MAX_DIST.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parents[3]
BOARD = ROOT / "hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb"
OUT_JSON = Path(r"D:/pascal-build/pcb/placements_probe_f04_f06.json")
FPID = "pascal:TestPoint_Pad_D0.5mm"
GAP = 0.10
STEP = 0.20
MAX_DIST = {
    "TP0962": 6.0,
    "TP0963": 6.0,
    "TP0964": 6.0,
    "TP0965": 6.0,
    "TP0463": 8.0,
}

PROBES = {
    "TP0962": (
        "U0901",
        "M4",
        "/JSYNC.RX_SYNC_P",
        "JSYNC.RX_SYNC_P",
        "/69c972df-5c66-45a5-9c95-f5e6be31673d/8fd18ff9-9bff-50c3-bc65-a102ca04225e/0a65ca3b-6a7c-5c2c-b809-d238cd1cd80d",
        True,
    ),
    "TP0963": (
        "U0901",
        "M3",
        "/JSYNC.RX_SYNC_N",
        "JSYNC.RX_SYNC_N",
        "/69c972df-5c66-45a5-9c95-f5e6be31673d/8fd18ff9-9bff-50c3-bc65-a102ca04225e/0a65ca3b-6a7c-5c2c-b809-d238cd1cd80d",
        True,
    ),
    "TP0964": (
        "U0901",
        "L4",
        "/JSYNC.ORX_SYNC_P",
        "JSYNC.ORX_SYNC_P",
        "/69c972df-5c66-45a5-9c95-f5e6be31673d/8fd18ff9-9bff-50c3-bc65-a102ca04225e/0a65ca3b-6a7c-5c2c-b809-d238cd1cd80d",
        True,
    ),
    "TP0965": (
        "U0901",
        "L3",
        "/JSYNC.ORX_SYNC_N",
        "JSYNC.ORX_SYNC_N",
        "/69c972df-5c66-45a5-9c95-f5e6be31673d/8fd18ff9-9bff-50c3-bc65-a102ca04225e/0a65ca3b-6a7c-5c2c-b809-d238cd1cd80d",
        True,
    ),
    "TP0463": (
        "U0501",
        "R16",
        "/REFCLK.PS_REF_CLK",
        "REFCLK.PS_REF_CLK",
        "/69c972df-5c66-45a5-9c95-f5e6be31673d/4e450f67-2476-5f73-8cce-46d8259d40aa/bb747bec-c5c9-5df9-90e1-48f22f76f953",
        True,
    ),
}

HARD_SKIP_PAD_AABB = {"U0501", "U0901", "U0701", "U0401", "U0402"}


def box(fp):
    fp.BuildCourtyardCaches()
    layer = pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd
    poly = fp.GetCourtyard(layer)
    bb = poly.BBox() if poly.OutlineCount() else fp.GetBoundingBox(False)
    return (
        pcbnew.ToMM(bb.GetLeft()),
        pcbnew.ToMM(bb.GetTop()),
        pcbnew.ToMM(bb.GetRight()),
        pcbnew.ToMM(bb.GetBottom()),
    )


def hit(a, b, gap=GAP):
    return not (
        a[2] + gap <= b[0]
        or b[2] + gap <= a[0]
        or a[3] + gap <= b[1]
        or b[3] + gap <= a[1]
    )


def load_fp(fpid: str):
    lib, name = fpid.split(":", 1)
    for base in (
        ROOT / "hardware/kicad/lib",
        Path(r"D:\Program Files\KiCad\10.0\share\kicad\footprints"),
        Path(r"C:\Program Files\KiCad\10.0\share\kicad\footprints"),
    ):
        pretty = base / f"{lib}.pretty"
        if pretty.is_dir():
            fp = pcbnew.FootprintLoad(str(pretty), name)
            if fp:
                return fp
    raise RuntimeError(f"cannot load {fpid}")


def reset_uuids(fp):
    fp.ResetUuid()
    for seq in (fp.Pads(), fp.GraphicalItems(), fp.Zones(), fp.GetFields()):
        for item in seq:
            item.ResetUuid()


def pad_xy(fp, number: str):
    for p in fp.Pads():
        if p.GetNumber() == number:
            return pcbnew.ToMM(p.GetPosition().x), pcbnew.ToMM(p.GetPosition().y)
    raise RuntimeError(f"{fp.GetReference()} missing pad {number}")


def main() -> int:
    write = "--write" in sys.argv
    board = pcbnew.LoadBoard(str(BOARD))
    by = {f.GetReference(): f for f in board.GetFootprints()}
    nm = pcbnew.ToMM
    edge = board.GetBoardEdgesBoundingBox()
    limits = (
        nm(edge.GetLeft()) + 0.4,
        nm(edge.GetTop()) + 0.4,
        nm(edge.GetRight()) - 0.4,
        nm(edge.GetBottom()) - 0.4,
    )

    occupied = {False: [], True: []}
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        occupied[fp.IsFlipped()].append(box(fp))
        if ref in HARD_SKIP_PAD_AABB:
            continue
        for pad in fp.Pads():
            if pad.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH) or (
                pad.IsOnLayer(pcbnew.F_Cu) and pad.IsOnLayer(pcbnew.B_Cu)
            ):
                bb = pad.GetBoundingBox()
                pb = (nm(bb.GetLeft()), nm(bb.GetTop()), nm(bb.GetRight()), nm(bb.GetBottom()))
                occupied[False].append(pb)
                occupied[True].append(pb)

    net_items = {}
    for name in {p[2] for p in PROBES.values()}:
        item = board.FindNet(name)
        if item is None:
            item = pcbnew.NETINFO_ITEM(board, name)
            board.Add(item)
        net_items[name] = item

    results = {}
    for ref, (aref, padn, net, val, path, prefer_back) in PROBES.items():
        anchor = by[aref]
        ax, ay = pad_xy(anchor, padn)
        max_dist = MAX_DIST[ref]

        if ref in by:
            fp = by[ref]
            try:
                occupied[fp.IsFlipped()].remove(box(fp))
            except ValueError:
                pass
            created = False
        else:
            fp = load_fp(FPID)
            reset_uuids(fp)
            lib, name = FPID.split(":", 1)
            fp.SetFPID(pcbnew.LIB_ID(lib, name))
            fp.SetReference(ref)
            board.Add(fp)
            created = True
            by[ref] = fp

        fp.SetValue(val)
        fp.SetPath(pcbnew.KIID_PATH(path))
        try:
            fp.Reference().SetVisible(False)
        except Exception:
            pass

        best = None  # (dist, x, y, back)
        backs = (True, False) if prefer_back else (False, True)
        # denser local grid
        n = int(max_dist / STEP) + 1
        for back in backs:
            if fp.IsFlipped() != back:
                fp.Flip(fp.GetPosition(), False)
            fp.SetOrientationDegrees(180.0 if back else 0.0)
            for ix in range(-n, n + 1):
                for iy in range(-n, n + 1):
                    x = ax + ix * STEP
                    y = ay + iy * STEP
                    dist = ((x - ax) ** 2 + (y - ay) ** 2) ** 0.5
                    if dist > max_dist:
                        continue
                    if best is not None and dist >= best[0]:
                        continue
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
                    best = (dist, x, y, back)

        if best is None:
            raise RuntimeError(
                f"{ref}: no free spot within {max_dist} mm of {aref}.{padn} ({ax:.3f},{ay:.3f})"
            )

        dist, x, y, back = best
        if fp.IsFlipped() != back:
            fp.Flip(fp.GetPosition(), False)
        fp.SetPosition(pcbnew.VECTOR2I_MM(x, y))
        fp.SetOrientationDegrees(180.0 if back else 0.0)
        occupied[back].append(box(fp))
        for pad in fp.Pads():
            pad.SetNet(net_items[net])

        results[ref] = {
            "created": created,
            "x": round(x, 3),
            "y": round(y, 3),
            "back": back,
            "net": net,
            "anchor": f"{aref}.{padn}",
            "anchor_xy": [round(ax, 3), round(ay, 3)],
            "dist_mm": round(dist, 3),
            "footprint": FPID,
        }
        print(
            f"{ref}: {'NEW' if created else 'MOVE'} ({x:.3f},{y:.3f}) "
            f"{'B' if back else 'F'} net={net} d={dist:.2f}mm -> {aref}.{padn}"
        )

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"json: {OUT_JSON}")
    if write:
        # re-check lock
        try:
            fs = open(BOARD, "r+b")
            fs.close()
        except OSError as e:
            raise SystemExit(f"PCB locked, quit KiCad first: {e}")
        board.Save(str(BOARD))
        print(f"saved: {BOARD}")
    else:
        print("dry-run only (pass --write to save)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
