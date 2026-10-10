"""Hide silkscreen reference designators and rewrite the assembly refdes maps.

Positioning graphics and fiducials stay on F.SilkS / B.SilkS. Reference text
stays on the Fab layer. Outputs:

  hardware/kicad/pascal-sdr-min/assembly/refdes-top.pdf
  hardware/kicad/pascal-sdr-min/assembly/refdes-bottom.pdf
"""
import os
import subprocess
import sys

import pcbnew

import floorplan_pcb as fpl

ASSEMBLY = os.path.join(os.path.dirname(fpl.PCB), "assembly")


def export_maps():
    cli = os.path.join(fpl.KICAD, "bin", "kicad-cli.exe")
    os.makedirs(ASSEMBLY, exist_ok=True)
    jobs = (
        ("refdes-top.pdf", ["--layers", "F.Fab,Edge.Cuts"]),
        ("refdes-bottom.pdf", ["--layers", "B.Fab,Edge.Cuts", "--mirror"]),
    )
    for name, extra in jobs:
        out = os.path.join(ASSEMBLY, name)
        subprocess.run(
            [cli, "pcb", "export", "pdf", "--mode-single", "-o", out, *extra,
             "--exclude-value", "--crossout-DNP-footprints-on-fab-layers",
             "--black-and-white", "--scale", "0", fpl.PCB],
            check=True,
        )
        print(out)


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
    print(f"hidden {hidden}, still visible {still}")
    export_maps()


if __name__ == "__main__":
    main()
