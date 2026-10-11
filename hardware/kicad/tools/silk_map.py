"""Hide silkscreen reference designators and rewrite the assembly refdes maps.

Positioning graphics and fiducials stay on F.SilkS / B.SilkS. Reference text
stays on the Fab layer. Outputs:

  hardware/kicad/pascal-sdr-min/assembly/refdes-top.pdf
  hardware/kicad/pascal-sdr-min/assembly/refdes-bottom.pdf

Fab ${REFERENCE} text shorter than 0.7 mm is raised only in the export copy.
The board file keeps the footprint's original size.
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
        # D1201 / D1202 sit against L1201. A 0.7 mm "D120x" runs into that
        # inductor, so slide those two labels toward the board edge.
        if fp.GetReference() in ("D1201", "D1202"):
            dx = pcbnew.FromMM(1.1)
            for item in fp.GraphicalItems():
                if item.GetClass() != "PCB_TEXT" or "Fab" not in item.GetLayerName():
                    continue
                if item.GetText() not in ("${REFERENCE}", fp.GetReference()):
                    continue
                item.SetPosition(pcbnew.VECTOR2I(int(item.GetX()) - int(dx), int(item.GetY())))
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
        if name == "refdes-top.pdf":
            overlay = os.path.join(os.path.dirname(__file__), "amoled_overlay.py")
            subprocess.run(["py", "-3", overlay, staged], check=True)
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
    print(f"hidden {hidden}, still visible {still}, fab ref raised {raised}")
    export_maps(save_export_board(board))


if __name__ == "__main__":
    main()
