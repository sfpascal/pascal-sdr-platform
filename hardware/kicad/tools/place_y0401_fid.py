"""Place Y0401 out of RF island; add back/local fiducials.

Fast courtyard search. Dry-run default; --write saves PCB + JSON.
Does not move U0203/BGAs/VCXO/critical decaps.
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
OUT_JSON = Path(r"D:/pascal-build/pcb/placements_y0401_fid.json")
RF_Y = 130.5
GAP = 0.15
VCXO = (154.43, 141.43)
FID_FP = "Fiducial:Fiducial_1mm_Mask2mm"
# Do not clear power inductors (L*) for the OCXO pocket.
SOFT = re.compile(r"^(TP|C|R|D|FB|RT)\d")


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


def set_pose(fp, x, y, back, ang):
    if fp.IsFlipped() != back:
        fp.Flip(fp.GetPosition(), False)
    fp.SetPosition(pcbnew.VECTOR2I_MM(x, y))
    fp.SetOrientationDegrees(ang)


def load_fp(fpid: str):
    lib, name = fpid.split(":", 1)
    for base in (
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


def main() -> int:
    write = "--write" in sys.argv
    b = pcbnew.LoadBoard(str(BOARD))
    by = {f.GetReference(): f for f in b.GetFootprints()}
    edge = b.GetBoardEdgesBoundingBox()
    nm = pcbnew.ToMM
    limits = (
        nm(edge.GetLeft()) + 0.4,
        nm(edge.GetTop()) + 0.4,
        nm(edge.GetRight()) - 0.4,
        nm(edge.GetBottom()) - 0.4,
    )

    hard = {
        "U0501",
        "U0701",
        "U0901",
        "U0401",
        "U0402",
        "U0203",
        "Y0402",
        "Y0404",
        "Y0401",
        "L0203",
        "C0569",
        "C0570",
    }
    hard |= {f"C49{i:02d}" for i in range(1, 35)}
    hard |= {f"R073{i}" for i in range(9)}
    for r in by:
        if r.startswith(("J", "MH", "BT", "FID", "L")) or r.startswith("U") or r.startswith("Y"):
            hard.add(r)

    u0402 = (nm(by["U0402"].GetPosition().x), nm(by["U0402"].GetPosition().y))
    u0501 = (nm(by["U0501"].GetPosition().x), nm(by["U0501"].GetPosition().y))
    u0901 = (nm(by["U0901"].GetPosition().x), nm(by["U0901"].GetPosition().y))

    placements: dict[str, tuple] = {}
    orig: dict[str, tuple] = {}

    def snap(ref):
        if ref in orig or ref not in by:
            return
        fp = by[ref]
        orig[ref] = (fp.GetPosition(), fp.IsFlipped(), fp.GetOrientationDegrees())

    def restore_all():
        for ref, (pos, back, ang) in orig.items():
            fp = by.get(ref)
            if fp is None:
                continue
            if fp.IsFlipped() != back:
                fp.Flip(fp.GetPosition(), False)
            fp.SetPosition(pos)
            fp.SetOrientationDegrees(ang)

    def occ_lists(ignore=()):
        out = {False: [], True: []}
        for r, fp in by.items():
            if r in ignore:
                continue
            if r in placements:
                set_pose(fp, *placements[r])
                out[placements[r][2]].append(box(fp))
            else:
                out[fp.IsFlipped()].append(box(fp))
        return out

    def occ_named(ignore=()):
        """Named boxes for blocker diagnosis."""
        out = {False: [], True: []}
        for r, fp in by.items():
            if r in ignore:
                continue
            if r in placements:
                set_pose(fp, *placements[r])
                out[placements[r][2]].append((r, box(fp)))
            else:
                out[fp.IsFlipped()].append((r, box(fp)))
        return out

    def is_free(bb, back, occ):
        if bb[0] < limits[0] or bb[1] < limits[1] or bb[2] > limits[2] or bb[3] > limits[3]:
            return False
        return not any(hit(bb, ob) for ob in occ[back])

    y0401 = by["Y0401"]
    snap("Y0401")

    # Probe courtyard deltas for orientation/side without full search first
    print("searching Y0401...", flush=True)
    best = None
    # 1 mm grid, prefer closer to U0402
    for max_dist in (20, 28, 36, 44):
        named = occ_named(ignore={"Y0401"})
        for back in (False, True):
            for ang in (0.0, 90.0, 180.0, 270.0):
                x = limits[0] + 8
                while x <= limits[2] - 8:
                    y = RF_Y + 5
                    while y <= limits[3] - 5:
                        if math.hypot(x - u0402[0], y - u0402[1]) > max_dist:
                            y += 1.0
                            continue
                        if back and math.hypot(x - VCXO[0], y - VCXO[1]) < 12:
                            y += 1.0
                            continue
                        set_pose(y0401, x, y, back, ang)
                        bb = box(y0401)
                        if bb[0] < limits[0] or bb[1] < limits[1] or bb[2] > limits[2] or bb[3] > limits[3]:
                            y += 1.0
                            continue
                        bl = [r for r, ob in named[back] if hit(bb, ob)]
                        if any(r in hard for r in bl):
                            y += 1.0
                            continue
                        if any(not SOFT.match(r) for r in bl):
                            y += 1.0
                            continue
                        if len(bl) > 14:
                            y += 1.0
                            continue
                        score = (
                            len(bl),
                            math.hypot(x - u0402[0], y - u0402[1]),
                            x,
                            y,
                            back,
                            ang,
                            tuple(sorted(bl)),
                        )
                        if best is None or score < best:
                            best = score
                        y += 1.0
                    x += 1.0
        if best is not None:
            print(f"found within {max_dist} mm", flush=True)
            break
        print(f"none within {max_dist} mm", flush=True)

    if best is None:
        raise RuntimeError("no Y0401 site")

    n, d, x, y, back, ang, bl = best
    print(f"Y0401 target ({x:.2f},{y:.2f}) {'B' if back else 'F'} {ang:.0f} d={d:.2f} n={n} {list(bl)}", flush=True)

    soft_list = list(bl)
    for ref in soft_list:
        snap(ref)

    # Place Y0401 with soft ignored
    set_pose(y0401, x, y, back, ang)
    occ = occ_lists(ignore={"Y0401"} | set(soft_list))
    if not is_free(box(y0401), back, occ):
        raise RuntimeError("Y0401 still blocked")
    placements["Y0401"] = (x, y, back, ang)
    print(f"Y0401: ({x:.2f}, {y:.2f}) {'B' if back else 'F'} {ang:.0f}°", flush=True)

    pending = set(soft_list)

    def rehome(ref):
        fp = by[ref]
        op, oback, oang = orig[ref]
        ax, ay = nm(op.x), nm(op.y)
        best_r = None
        # Local rings first, then whole digital area
        searches = [
            (ax, ay, 12),
            (ax, ay, 25),
            (ax, ay, 40),
            (u0402[0], u0402[1] + 20, 45),
            ((limits[0] + limits[2]) / 2, (RF_Y + limits[3]) / 2, 60),
        ]
        for cx, cy, max_d in searches:
            named2 = occ_named(ignore={ref} | pending)
            occ2 = {False: [ob for _, ob in named2[False]], True: [ob for _, ob in named2[True]]}
            for bside in (oback, not oback):
                for aang in (float(oang), 0.0, 90.0, 180.0, 270.0):
                    xx = max(limits[0] + 1, cx - max_d)
                    while xx <= min(limits[2] - 1, cx + max_d) + 0.01:
                        yy = max(RF_Y + 0.5, cy - max_d)
                        while yy <= min(limits[3] - 1, cy + max_d) + 0.01:
                            if math.hypot(xx - cx, yy - cy) > max_d:
                                yy += 1.0
                                continue
                            if bside and math.hypot(xx - VCXO[0], yy - VCXO[1]) < 10:
                                yy += 1.0
                                continue
                            set_pose(fp, xx, yy, bside, aang)
                            if is_free(box(fp), bside, occ2):
                                # prefer near original
                                cand = (
                                    math.hypot(xx - ax, yy - ay),
                                    xx,
                                    yy,
                                    bside,
                                    aang,
                                )
                                if best_r is None or cand < best_r:
                                    best_r = cand
                            yy += 1.0
                        xx += 1.0
            if best_r:
                break
        if best_r is None:
            raise RuntimeError(f"rehome failed {ref}")
        pose = (best_r[1], best_r[2], best_r[3], best_r[4])
        placements[ref] = pose
        pending.discard(ref)
        set_pose(fp, *pose)
        print(f"{ref}: ({pose[0]:.2f}, {pose[1]:.2f}) {'B' if pose[2] else 'F'} {pose[3]:.0f}°", flush=True)

    for ref in soft_list:
        rehome(ref)

    def ensure_fid(ref):
        if ref in by:
            return by[ref]
        fp = load_fp(FID_FP)
        reset_uuids(fp)
        lib, name = FID_FP.split(":", 1)
        fp.SetFPID(pcbnew.LIB_ID(lib, name))
        fp.SetReference(ref)
        fp.SetValue("Fiducial")
        b.Add(fp)
        try:
            fp.Reference().SetVisible(False)
        except Exception:
            pass
        by[ref] = fp
        print(f"{ref}: created", flush=True)
        return fp

    def place_global_fid(ref, tx, ty, tback):
        fp = ensure_fid(ref)
        snap(ref)
        best_f = None
        seeds = [
            (tx, ty),
            (limits[0] + 3, limits[3] - 3),
            (limits[2] - 3, limits[3] - 3),
            (limits[0] + 3, RF_Y + 3),
            (limits[2] - 3, RF_Y + 3),
            (limits[0] + 3, (RF_Y + limits[3]) / 2),
            (limits[2] - 3, (RF_Y + limits[3]) / 2),
            ((limits[0] + limits[2]) / 2, limits[3] - 3),
        ]
        for sx, sy in seeds:
            occ0 = occ_lists(ignore={ref})
            for dx in [i * 0.5 for i in range(-40, 41)]:
                for dy in [i * 0.5 for i in range(-40, 41)]:
                    xx, yy = sx + dx, sy + dy
                    if not (
                        limits[0] + 1.2 <= xx <= limits[2] - 1.2
                        and limits[1] + 1.2 <= yy <= limits[3] - 1.2
                    ):
                        continue
                    if tback and yy < RF_Y:
                        continue
                    if tback and math.hypot(xx - VCXO[0], yy - VCXO[1]) < 10:
                        continue
                    set_pose(fp, xx, yy, tback, 0.0)
                    if is_free(box(fp), tback, occ0):
                        cand = (math.hypot(xx - tx, yy - ty), xx, yy)
                        if best_f is None or cand < best_f:
                            best_f = cand
            if best_f is not None and best_f[0] < 10:
                break
        if best_f is None:
            raise RuntimeError(f"{ref} global failed")
        pose = (best_f[1], best_f[2], tback, 0.0)
        placements[ref] = pose
        set_pose(fp, *pose)
        print(f"{ref}: ({pose[0]:.2f}, {pose[1]:.2f}) {'B' if tback else 'F'}", flush=True)

    def place_local_fid(ref, cx, cy, min_y=None, prefer_back=False):
        """Place near BGA on a ring; allow front then back."""
        fp = ensure_fid(ref)
        snap(ref)
        best_f = None
        for back in ((True, False) if prefer_back else (False, True)):
            occ0 = occ_lists(ignore={ref})
            for rad in (13.0, 14.5, 16.0, 17.5, 19.0, 21.0, 23.0):
                for deg in range(0, 360, 10):
                    rad_a = math.radians(deg)
                    xx = cx + rad * math.cos(rad_a)
                    yy = cy + rad * math.sin(rad_a)
                    if not (
                        limits[0] + 1.2 <= xx <= limits[2] - 1.2
                        and limits[1] + 1.2 <= yy <= limits[3] - 1.2
                    ):
                        continue
                    if min_y is not None and yy < min_y:
                        continue
                    if back and math.hypot(xx - VCXO[0], yy - VCXO[1]) < 10:
                        continue
                    set_pose(fp, xx, yy, back, 0.0)
                    if is_free(box(fp), back, occ0):
                        cand = (abs(rad - 14.5), xx, yy, back)
                        if best_f is None or cand < best_f:
                            best_f = cand
                if best_f is not None:
                    break
            if best_f is not None:
                break
        if best_f is None:
            raise RuntimeError(f"{ref} local failed")
        pose = (best_f[1], best_f[2], best_f[3], 0.0)
        placements[ref] = pose
        set_pose(fp, *pose)
        print(f"{ref}: ({pose[0]:.2f}, {pose[1]:.2f}) {'B' if pose[2] else 'F'}", flush=True)

    # Keep existing front globals
    for ref in ("FID1", "FID2", "FID3"):
        fp = by[ref]
        snap(ref)
        placements[ref] = (
            nm(fp.GetPosition().x),
            nm(fp.GetPosition().y),
            fp.IsFlipped(),
            float(fp.GetOrientationDegrees()),
        )
        print(f"{ref}: keep ({placements[ref][0]:.2f}, {placements[ref][1]:.2f})", flush=True)

    place_global_fid("FID4", 106.5, 190.0, True)
    place_global_fid("FID5", 174.0, 190.0, True)
    place_global_fid("FID6", 106.5, 132.5, True)
    # U0501 straddles island edge; allow local FIDs slightly into y<130.5 if needed
    place_local_fid("FID7", u0501[0], u0501[1], min_y=RF_Y - 4)
    place_local_fid("FID8", u0501[0], u0501[1], min_y=RF_Y - 4)
    # Force FID8 away from FID7
    if math.hypot(
        placements["FID8"][0] - placements["FID7"][0],
        placements["FID8"][1] - placements["FID7"][1],
    ) < 12:
        fp = by["FID8"]
        f7 = placements["FID7"]
        best_f = None
        for back in (False, True):
            occ0 = occ_lists(ignore={"FID8"})
            for rad in (13.0, 15.0, 17.0, 19.0, 22.0):
                for deg in range(0, 360, 8):
                    xx = u0501[0] + rad * math.cos(math.radians(deg))
                    yy = u0501[1] + rad * math.sin(math.radians(deg))
                    if yy < RF_Y:
                        continue
                    if not (
                        limits[0] + 1.2 <= xx <= limits[2] - 1.2
                        and limits[1] + 1.2 <= yy <= limits[3] - 1.2
                    ):
                        continue
                    if back and math.hypot(xx - VCXO[0], yy - VCXO[1]) < 10:
                        continue
                    set_pose(fp, xx, yy, back, 0.0)
                    if not is_free(box(fp), back, occ0):
                        continue
                    sep = math.hypot(xx - f7[0], yy - f7[1])
                    if sep < 12:
                        continue
                    cand = (-sep, xx, yy, back)
                    if best_f is None or cand < best_f:
                        best_f = cand
        if best_f is None:
            raise RuntimeError("FID8 separation failed")
        placements["FID8"] = (best_f[1], best_f[2], best_f[3], 0.0)
        set_pose(fp, *placements["FID8"])
        print(
            f"FID8: ({placements['FID8'][0]:.2f}, {placements['FID8'][1]:.2f}) "
            f"{'B' if placements['FID8'][2] else 'F'} (resep)",
            flush=True,
        )

    place_local_fid("FID9", u0901[0], u0901[1])
    place_local_fid("FID10", u0901[0], u0901[1])
    if math.hypot(
        placements["FID10"][0] - placements["FID9"][0],
        placements["FID10"][1] - placements["FID9"][1],
    ) < 8:
        fp = by["FID10"]
        f9 = placements["FID9"]
        best_f = None
        for back in (False, True):
            occ0 = occ_lists(ignore={"FID10"})
            for rad in (10.0, 12.0, 14.0, 16.0, 18.0):
                for deg in range(0, 360, 8):
                    xx = u0901[0] + rad * math.cos(math.radians(deg))
                    yy = u0901[1] + rad * math.sin(math.radians(deg))
                    if not (
                        limits[0] + 1.2 <= xx <= limits[2] - 1.2
                        and limits[1] + 1.2 <= yy <= limits[3] - 1.2
                    ):
                        continue
                    set_pose(fp, xx, yy, back, 0.0)
                    if not is_free(box(fp), back, occ0):
                        continue
                    sep = math.hypot(xx - f9[0], yy - f9[1])
                    if sep < 8:
                        continue
                    cand = (-sep, xx, yy, back)
                    if best_f is None or cand < best_f:
                        best_f = cand
        if best_f is None:
            raise RuntimeError("FID10 separation failed")
        placements["FID10"] = (best_f[1], best_f[2], best_f[3], 0.0)
        set_pose(fp, *placements["FID10"])
        print(
            f"FID10: ({placements['FID10'][0]:.2f}, {placements['FID10'][1]:.2f}) "
            f"{'B' if placements['FID10'][2] else 'F'} (resep)",
            flush=True,
        )

    yx, yy, yb, _ = placements["Y0401"]
    assert yy >= RF_Y
    print(
        f"CHECK Y0401-U0402 {math.hypot(yx-u0402[0], yy-u0402[1]):.2f} "
        f"side={'B' if yb else 'F'}",
        flush=True,
    )

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(
        json.dumps({k: list(v) for k, v in sorted(placements.items())}, indent=2),
        encoding="utf-8",
    )
    print("wrote", OUT_JSON, "count", len(placements), flush=True)

    if write:
        b.Save(str(BOARD))
        print("saved", BOARD, flush=True)
    else:
        restore_all()
        print("dry-run ok; re-run with --write to save", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
