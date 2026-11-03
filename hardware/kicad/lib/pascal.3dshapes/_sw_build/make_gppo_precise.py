#!/usr/bin/env python3
"""Precise GPPO-JHD12 (Gwave) end-launch approx for KiCad 3D.

Datasheet dims (mm): body length 5.6 (=1.4 off-board + 4.2 on-board), width 3,
height 3, mating dome Ø4, bottom flat 2.6 with R0.3, side tabs 0.18 / 0.3 below
shoulder, interface pin Ø0.3, PCB signal lead 0.4 x 1.4 past body.

KiCad model space: X left-right, Y +into board from edge origin, Z up.
Body Y[-1.4,+4.2], pin tip Y=+5.6, Z[0,3]. Offset (0,0,0).

Built with CadQuery/OCCT (arcs + mating bore). Source of truth script kept next
to the STEP under pascal.3dshapes/_sw_build/.
"""
from __future__ import annotations

import math
import os

import cadquery as cq

Y_MATE = -1.4
Y_BODY_BACK = 4.2
Y_PIN_TIP = 5.6
BODY_LEN = Y_BODY_BACK - Y_MATE  # 5.6

W_BODY = 3.0
W_BOTTOM = 2.6
R_BOTTOM = 0.3
H_BODY = 3.0
R_DOME = 2.0
Z_DOME_C = H_BODY - R_DOME  # 1.0

TAB_T = 0.18
TAB_BELOW = 0.3
TAB_OUT = 0.30
TAB_INSET = 0.35

CAVITY_R = 1.0
CAVITY_DEPTH = 1.6
PIN_R = 0.15
PIN_PROTRUDE = 0.15
# shallow face recess ring (outer conductor lip)
LIP_R = 1.35
LIP_DEPTH = 0.25

SIGNAL_W = 0.4
SIGNAL_T = 0.20
SIGNAL_Z0 = 0.05

OUT = "/workspace/gppo/build/RF_GPPO_Gwave_GPPO-JHD12_EdgeNotch_3.15x4.2mm.step"

x_side = W_BODY / 2.0
x_flat = W_BOTTOM / 2.0
z_shoulder = Z_DOME_C + math.sqrt(R_DOME**2 - x_side**2)


def box_at(x0, x1, y0, y1, z0, z1):
    return (
        cq.Workplane("XY")
        .workplane(offset=z0)
        .center((x0 + x1) / 2.0, (y0 + y1) / 2.0)
        .rect(abs(x1 - x0), abs(y1 - y0))
        .extrude(z1 - z0)
    )


def main():
    print(f"z_shoulder={z_shoulder:.4f}")

    # Profile in XY (x->X, y->Z). Bottom corners as true quarter-circle via threePointArc.
    br_mid = (
        x_flat + R_BOTTOM * math.cos(-math.pi / 4),
        R_BOTTOM + R_BOTTOM * math.sin(-math.pi / 4),
    )
    bl_mid = (
        -x_flat + R_BOTTOM * math.cos(-3 * math.pi / 4),
        R_BOTTOM + R_BOTTOM * math.sin(-3 * math.pi / 4),
    )

    body = (
        cq.Workplane("XY")
        .moveTo(-x_flat, 0)
        .lineTo(x_flat, 0)
        .threePointArc(br_mid, (x_side, R_BOTTOM))
        .lineTo(x_side, z_shoulder)
        .threePointArc((0.0, H_BODY), (-x_side, z_shoulder))
        .lineTo(-x_side, R_BOTTOM)
        .threePointArc(bl_mid, (-x_flat, 0))
        .close()
        .extrude(BODY_LEN)
        .rotate((0, 0, 0), (1, 0, 0), 90)
        .translate((0, BODY_LEN + Y_MATE, 0))
    )

    tab_z1 = z_shoulder - TAB_BELOW
    tab_z0 = tab_z1 - TAB_T
    ty0, ty1 = Y_MATE + TAB_INSET, Y_BODY_BACK - TAB_INSET
    body = body.union(box_at(x_side, x_side + TAB_OUT, ty0, ty1, tab_z0, tab_z1))
    body = body.union(box_at(-x_side - TAB_OUT, -x_side, ty0, ty1, tab_z0, tab_z1))

    # XZ extrude goes -Y in this CQ build: create at 0 then shift.
    def y_cyl(radius, y0, y1):
        length = y1 - y0
        # solid occupies Y[-length,0] then shift by y1
        return (
            cq.Workplane("XZ")
            .center(0, Z_DOME_C)
            .circle(radius)
            .extrude(length)
            .translate((0, y1, 0))
        )

    # Face lip recess + main cavity (shell look)
    body = body.cut(y_cyl(LIP_R, Y_MATE, Y_MATE + LIP_DEPTH))
    body = body.cut(y_cyl(CAVITY_R, Y_MATE, Y_MATE + CAVITY_DEPTH))

    # Interface center pin
    pin_y0 = Y_MATE - PIN_PROTRUDE
    pin_y1 = Y_MATE + CAVITY_DEPTH + 0.5
    body = body.union(y_cyl(PIN_R, pin_y0, pin_y1))

    # Signal lead onto pad
    body = body.union(
        box_at(
            -SIGNAL_W / 2,
            SIGNAL_W / 2,
            Y_BODY_BACK - 0.3,
            Y_PIN_TIP,
            SIGNAL_Z0,
            SIGNAL_Z0 + SIGNAL_T,
        )
    )

    solid = body.combine()
    bb = solid.val().BoundingBox()
    print(
        f"FINAL X[{bb.xmin:.3f},{bb.xmax:.3f}] "
        f"Y[{bb.ymin:.3f},{bb.ymax:.3f}] Z[{bb.zmin:.3f},{bb.zmax:.3f}]"
    )
    assert bb.ymin <= Y_MATE - PIN_PROTRUDE + 0.01
    assert abs(bb.ymax - Y_PIN_TIP) < 0.05
    assert bb.zmax > 2.95
    assert bb.xmax <= x_side + TAB_OUT + 0.05

    # Copper body — render gold/brass in KiCad 3D (Fei: 金色)
    GOLD = cq.Color(0.86, 0.58, 0.22, 1.0)
    assy = cq.Assembly()
    assy.add(solid, name="GPPO_JHD12_Cu", color=GOLD)
    assy.save(OUT, exportType="STEP")
    print("wrote gold STEP", OUT, os.path.getsize(OUT), "bytes")
    cq.exporters.export(solid, "/workspace/gppo/build/gppo_preview.stl")


if __name__ == "__main__":
    main()
