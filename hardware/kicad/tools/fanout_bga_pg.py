"""BGA power/GND via-in-pad fanout (no signal copper).

Per docs/specs/mpsoc-pdn-layout-2026-10-10.md §6 and pcb-layout-handbook:
  each power/GND ball: L1–L2 laser microvia stacked on L2–L9 buried via.
  L9–L10 microvia only when a back-side decap pad shares the ball net nearby.

KiCad 10: always SetWidth(layer, size) / GetFrontWidth(); never GetWidth()
without a layer (triggers wx assert in pcb_track.cpp).

Dry-run by default; pass --write to save. Optional --ref U0501.
Pass --repair to re-apply per-layer widths on existing fanout vias.
"""
from __future__ import annotations

import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parents[3]
BOARD = ROOT / "hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb"
OUT_JSON = Path(r"D:/pascal-build/pcb/fanout_bga_pg.json")

UVIA_DRILL = 0.125
UVIA_DIA = 0.275
BURIED_DRILL = 0.15
BURIED_DIA = 0.30

L1, L2, L9, L10 = pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In8_Cu, pcbnew.B_Cu
REFS_DEFAULT = ("U0501", "U0701", "U0901")
GND_RE = re.compile(r"(^|/)(GND|AGND|DGND|PGND|GNDA)(/|$)", re.I)
PWR_HINT = re.compile(
    r"(VCC|VDD|VCCO|AVDD|DVDD|MGT|PS_MG|1\.?1V|1\.?8V|2\.?5V|3\.?3V|3V3|5V|"
    r"VTT|VREF|VDDA|VDDD|ELV|IOVCC|VIN)",
    re.I,
)
SKIP_NET = re.compile(r"^unconnected-", re.I)


def short(n: str) -> str:
    return n.rsplit("/", 1)[-1] if n else ""


def is_gnd(n: str) -> bool:
    return bool(GND_RE.search(n) or short(n).upper() in {"GND", "AGND", "DGND", "PGND"})


def is_pwr(n: str) -> bool:
    if not n or SKIP_NET.match(n) or is_gnd(n):
        return False
    return bool(PWR_HINT.search(short(n)))


def via_key(x_nm: int, y_nm: int, top: int, bot: int) -> tuple:
    return (x_nm, y_nm, top, bot)


def copper_layers_between(top: int, bot: int):
    a, b = (top, bot) if top < bot else (bot, top)
    # Copper layer ids are even: F=0, B=2, In1=4 ... In8=18
    return list(range(a, b + 1, 2))


def configure_via(v, vtype, top, bot, drill_mm, dia_mm, netcode):
    v.SetViaType(vtype)
    v.SetLayerPair(top, bot)
    v.SetDrill(pcbnew.FromMM(drill_mm))
    dia = pcbnew.FromMM(dia_mm)
    for lay in copper_layers_between(top, bot):
        v.SetWidth(lay, dia)
    # Front width helper used by some UI paths
    try:
        v.SetFrontWidth(dia)
    except Exception:
        pass
    if netcode:
        v.SetNetCode(netcode)
    try:
        v.SanitizeLayers()
    except Exception:
        pass


def existing_vias(board) -> set[tuple]:
    out = set()
    for t in board.GetTracks():
        if t.Type() != pcbnew.PCB_VIA_T:
            continue
        v = pcbnew.Cast_to_PCB_VIA(t)
        out.add(via_key(v.GetX(), v.GetY(), v.TopLayer(), v.BottomLayer()))
    return out


def add_via(board, x_nm, y_nm, netcode, vtype, top, bot, drill_mm, dia_mm, have: set):
    k = via_key(x_nm, y_nm, top, bot)
    if k in have:
        return False
    v = pcbnew.PCB_VIA(board)
    v.SetPosition(pcbnew.VECTOR2I(x_nm, y_nm))
    configure_via(v, vtype, top, bot, drill_mm, dia_mm, netcode)
    board.Add(v)
    have.add(k)
    return True


def foreign_b_pad_near(board, x_mm: float, y_mm: float, netname: str, clear_mm=0.42) -> bool:
    for fp in board.GetFootprints():
        if not fp.IsFlipped():
            continue
        for p2 in fp.Pads():
            pn = p2.GetNetname() or ""
            if pn == netname:
                continue
            x2, y2 = pcbnew.ToMM(p2.GetPosition().x), pcbnew.ToMM(p2.GetPosition().y)
            if math.hypot(x2 - x_mm, y2 - y_mm) < clear_mm:
                return True
    return False


def has_back_decap(board, pad, netname: str, max_mm=1.2) -> bool:
    px, py = pcbnew.ToMM(pad.GetPosition().x), pcbnew.ToMM(pad.GetPosition().y)
    if foreign_b_pad_near(board, px, py, netname):
        return False
    for fp in board.GetFootprints():
        if not fp.IsFlipped():
            continue
        ref = fp.GetReference()
        if not ref or ref[0] not in "CRL":
            continue
        for p2 in fp.Pads():
            if (p2.GetNetname() or "") != netname:
                continue
            x2, y2 = pcbnew.ToMM(p2.GetPosition().x), pcbnew.ToMM(p2.GetPosition().y)
            if math.hypot(x2 - px, y2 - py) <= max_mm:
                return True
    return False


def repair_widths(board) -> int:
    """Re-apply per-layer widths on all vias (fixes KiCad 10 padstack)."""
    n = 0
    for t in board.GetTracks():
        if t.Type() != pcbnew.PCB_VIA_T:
            continue
        v = pcbnew.Cast_to_PCB_VIA(t)
        top, bot = v.TopLayer(), v.BottomLayer()
        drill = pcbnew.ToMM(v.GetDrill())
        # infer diameter from front width if present
        try:
            dia = pcbnew.ToMM(v.GetFrontWidth())
        except Exception:
            dia = UVIA_DIA if v.GetViaType() == pcbnew.VIATYPE_MICROVIA else BURIED_DIA
        if dia <= 0:
            dia = UVIA_DIA if abs(drill - UVIA_DRILL) < 1e-6 else BURIED_DIA
        configure_via(v, v.GetViaType(), top, bot, drill, dia, v.GetNetCode())
        n += 1
    return n


def purge_l10_foreign_hits(board, clear_mm=0.42) -> int:
    """Drop L9–L10 microvias whose B.Cu pad would short/clearance a foreign pad.

    VIP L1–L2 / buried L2–L9 stay; only the optional back-side stub is removed
    when a different-net SMD pad sits too close on B.Cu.
    """
    pads = []
    for fp in board.GetFootprints():
        if not fp.IsFlipped():
            continue
        for p in fp.Pads():
            pads.append(
                (
                    pcbnew.ToMM(p.GetPosition().x),
                    pcbnew.ToMM(p.GetPosition().y),
                    p.GetNetname() or "",
                )
            )
    doomed = []
    for t in board.GetTracks():
        if t.Type() != pcbnew.PCB_VIA_T:
            continue
        v = pcbnew.Cast_to_PCB_VIA(t)
        if v.TopLayer() != L9 or v.BottomLayer() != L10:
            continue
        vx, vy = pcbnew.ToMM(v.GetX()), pcbnew.ToMM(v.GetY())
        vn = v.GetNetname() or ""
        for px, py, pn in pads:
            if pn == vn:
                continue
            if math.hypot(px - vx, py - vy) < clear_mm:
                doomed.append(v)
                break
    for v in doomed:
        board.Remove(v)
    return len(doomed)


def main() -> int:
    write = "--write" in sys.argv
    repair = "--repair" in sys.argv
    purge = "--purge-l10" in sys.argv
    refs = list(REFS_DEFAULT)
    if "--ref" in sys.argv:
        i = sys.argv.index("--ref")
        refs = [sys.argv[i + 1]]

    board = pcbnew.LoadBoard(str(BOARD))
    ds = board.GetDesignSettings()
    for attr, val in (("m_MicroViasAllowed", True), ("m_BlindBuriedViaAllowed", True)):
        if hasattr(ds, attr):
            setattr(ds, attr, val)

    if repair or purge:
        n_rep = repair_widths(board) if repair else 0
        n_pur = purge_l10_foreign_hits(board) if purge else 0
        if repair:
            print(f"repaired {n_rep} vias")
        if purge:
            print(f"purged {n_pur} L9-L10 vias near foreign B pads")
        if write:
            nvia = 0
            try:
                nvia = sum(1 for t in board.GetTracks() if t.Type() == pcbnew.PCB_VIA_T)
            except TypeError:
                nvia = -1  # SWIG may invalidate Tracks() after Remove()
            board.Save(str(BOARD))
            print("saved", BOARD, "vias", nvia)
        else:
            print("dry-run repair/purge; re-run with --write")
        return 0

    have = existing_vias(board)
    stats = defaultdict(int)
    details = []

    for ref in refs:
        fp = board.FindFootprintByReference(ref)
        if fp is None:
            print(f"{ref}: MISSING")
            continue
        n_gnd = n_pwr = n_skip = 0
        for pad in fp.Pads():
            net = pad.GetNetname() or ""
            if SKIP_NET.match(net) or not net:
                n_skip += 1
                continue
            if not (is_gnd(net) or is_pwr(net)):
                n_skip += 1
                continue
            if is_gnd(net):
                n_gnd += 1
            else:
                n_pwr += 1
            x, y = pad.GetPosition().x, pad.GetPosition().y
            netcode = pad.GetNetCode()
            if add_via(
                board, x, y, netcode, pcbnew.VIATYPE_MICROVIA, L1, L2, UVIA_DRILL, UVIA_DIA, have
            ):
                stats["uvia_L1L2"] += 1
            if add_via(
                board, x, y, netcode, pcbnew.VIATYPE_BURIED, L2, L9, BURIED_DRILL, BURIED_DIA, have
            ):
                stats["buried_L2L9"] += 1
            if has_back_decap(board, pad, net):
                if add_via(
                    board,
                    x,
                    y,
                    netcode,
                    pcbnew.VIATYPE_MICROVIA,
                    L9,
                    L10,
                    UVIA_DRILL,
                    UVIA_DIA,
                    have,
                ):
                    stats["uvia_L9L10"] += 1
                    details.append({"ref": ref, "pad": pad.GetNumber(), "net": net, "L10": True})
        print(f"{ref}: GND={n_gnd} PWR={n_pwr} skip={n_skip}")

    # Always normalize padstacks after create
    repaired = repair_widths(board)
    print("added", dict(stats), "padstacks normalized", repaired)
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(
        json.dumps({"stats": dict(stats), "L10_examples": details[:40]}, indent=2),
        encoding="utf-8",
    )
    print("wrote", OUT_JSON)

    if write:
        board.Save(str(BOARD))
        print("saved", BOARD)
        nvia = sum(1 for t in board.GetTracks() if t.Type() == pcbnew.PCB_VIA_T)
        print("total vias now", nvia)
    else:
        print("dry-run ok; re-run with --write to save")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
