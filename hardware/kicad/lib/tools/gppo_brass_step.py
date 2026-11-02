"""Generate GPPO-JHD12 EdgeNotch STEP (AP214) from datasheet dims, brass colour.
KiCad model space (Y flipped vs footprint +y-into-board):
  body X[-1.5,1.5], Y[-4.2,1.4], Z[-1.5,1.5]
  pin tip Y=-5.6, dia 0.3
Dims: GPPO-JHD12.pdf / docs/specs eval — body 3x3x5.6, overhang 1.4, notch 4.2, pin 1.4.
"""
from pathlib import Path

out = Path(r"C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform\hardware\kicad\lib\pascal.3dshapes\RF_GPPO_Gwave_GPPO-JHD12_EdgeNotch_3.15x4.2mm.step")
# backup already exists from earlier

# Brass RGB ~ (0.78, 0.57, 0.22)
BR = (0.78, 0.57, 0.22)

def box(name, x0,x1,y0,y1,z0,z1):
    # 8 corners
    pts = [
        (x0,y0,z0),(x0,y0,z1),(x0,y1,z0),(x0,y1,z1),
        (x1,y0,z0),(x1,y0,z1),(x1,y1,z0),(x1,y1,z1),
    ]
    return pts

# Manifold box STEP writer (simple BREP like gen_box_step)
# Reuse style of existing gen_box_step but add pin cylinder as second box approx + brass color

def write_step(path, solids):
    # solids: list of (name, points[8], color)
    lines = []
    lines.append("ISO-10303-21;")
    lines.append("HEADER;")
    lines.append("FILE_DESCRIPTION(('Pascal SDR GPPO-JHD12 datasheet solid (brass)'),'2;1');")
    lines.append("FILE_NAME('RF_GPPO_Gwave_GPPO-JHD12_EdgeNotch_3.15x4.2mm.step','2026-11-03T01:00:00',(''),(''),'gppo_brass_step.py','gppo_brass_step.py','');")
    lines.append("FILE_SCHEMA(('AUTOMOTIVE_DESIGN { 1 0 10303 214 1 1 1 1 }'));")
    lines.append("ENDSEC;")
    lines.append("DATA;")
    n = 1
    def add(s):
        nonlocal n
        lines.append(f"#{n}={s}")
        cur = n; n += 1; return cur

    app = add("APPLICATION_CONTEXT('core data for automotive mechanical design processes')")
    add(f"APPLICATION_PROTOCOL_DEFINITION('international standard','automotive_design',2000,#{app})")
    pctx = add(f"PRODUCT_CONTEXT('',#{app},'mechanical')")
    prod = add("PRODUCT('GPPO-JHD12','Gwave GPPO-JHD12 EdgeNotch brass','',(#%d))" % pctx)
    add(f"PRODUCT_RELATED_PRODUCT_CATEGORY('part',$,(#{prod}))")
    pdctx = add(f"PRODUCT_DEFINITION_CONTEXT('part definition',#{app},'design')")
    pdf = add(f"PRODUCT_DEFINITION_FORMATION('','',#{prod})")
    pd = add(f"PRODUCT_DEFINITION('design','',#{pdf},#{pdctx})")
    pds = add(f"PRODUCT_DEFINITION_SHAPE('','',#{pd})")
    lu = add("(LENGTH_UNIT() NAMED_UNIT(*) SI_UNIT(.MILLI.,.METRE.))")
    au = add("(NAMED_UNIT(*) PLANE_ANGLE_UNIT() SI_UNIT($,.RADIAN.))")
    su = add("(NAMED_UNIT(*) SI_UNIT($,.STERADIAN.) SOLID_ANGLE_UNIT())")
    unc = add(f"UNCERTAINTY_MEASURE_WITH_UNIT(LENGTH_MEASURE(1.E-07),#{lu},'distance_accuracy_value','')")
    ctx = add(f"(GEOMETRIC_REPRESENTATION_CONTEXT(3) GLOBAL_UNCERTAINTY_ASSIGNED_CONTEXT((#{unc})) GLOBAL_UNIT_ASSIGNED_CONTEXT((#{lu},#{au},#{su})) REPRESENTATION_CONTEXT('',''))")
    o = add("CARTESIAN_POINT('',(0.,0.,0.))")
    dz = add("DIRECTION('',(0.,0.,1.))")
    dx = add("DIRECTION('',(1.,0.,0.))")
    ax = add(f"AXIS2_PLACEMENT_3D('',#{o},#{dz},#{dx})")

    styled = []
    items = []

    def solid_box(x0,x1,y0,y1,z0,z1, rgb):
        nonlocal styled, items
        # corners in order
        corners = [
            (x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),
            (x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1),
        ]
        vids = []
        for p in corners:
            cp = add(f"CARTESIAN_POINT('',({p[0]},{p[1]},{p[2]}))")
            vids.append(add(f"VERTEX_POINT('',#{cp})"))
        # edges along box
        # bottom 0-1-2-3, top 4-5-6-7
        edge_idx = []
        def edge(a,b):
            # line between corners a,b
            pa,pb = corners[a], corners[b]
            c1 = add(f"CARTESIAN_POINT('',({pa[0]},{pa[1]},{pa[2]}))")
            c2 = add(f"CARTESIAN_POINT('',({pb[0]},{pb[1]},{pb[2]}))")
            # direction
            d = (pb[0]-pa[0], pb[1]-pa[1], pb[2]-pa[2])
            dd = add(f"DIRECTION('',({d[0]},{d[1]},{d[2]}))")
            vec = add(f"VECTOR('',#{dd},1.)")
            line = add(f"LINE('',#{c1},#{vec})")
            # edge curve oriented
            ec = add(f"EDGE_CURVE('',#{vids[a]},#{vids[b]},#{line},.T.)")
            return ec
        # 12 edges
        E = [
            edge(0,1), edge(1,2), edge(2,3), edge(3,0),  # bottom
            edge(4,5), edge(5,6), edge(6,7), edge(7,4),  # top
            edge(0,4), edge(1,5), edge(2,6), edge(3,7),  # verticals
        ]
        def face(edge_refs, sense, plane_pt, normal, refdir):
            # edge_refs: list of (edge_id, orientation bool)
            oriented = []
            for eid, ori in edge_refs:
                oriented.append(add(f"ORIENTED_EDGE('',*,*,#{eid},.{'T' if ori else 'F'}. )"))
            loop = add("EDGE_LOOP('',(" + ",".join(f"#{i}" for i in oriented) + "))")
            fb = add(f"FACE_BOUND('',#{loop},.T.)")
            cp = add(f"CARTESIAN_POINT('',({plane_pt[0]},{plane_pt[1]},{plane_pt[2]}))")
            dn = add(f"DIRECTION('',({normal[0]},{normal[1]},{normal[2]}))")
            dr = add(f"DIRECTION('',({refdir[0]},{refdir[1]},{refdir[2]}))")
            plax = add(f"AXIS2_PLACEMENT_3D('',#{cp},#{dn},#{dr})")
            plane = add(f"PLANE('',#{plax})")
            return add(f"ADVANCED_FACE('',(#{fb}),#{plane},.T.)")
        faces = []
        # bottom z=z0 normal -Z
        faces.append(face([(E[0],True),(E[1],True),(E[2],True),(E[3],True)], True, (x0,y0,z0), (0,0,-1), (1,0,0)))
        # top z=z1 +Z
        faces.append(face([(E[4],True),(E[5],True),(E[6],True),(E[7],True)], True, (x0,y0,z1), (0,0,1), (1,0,0)))
        # y=y0 -Y
        faces.append(face([(E[0],True),(E[9],True),(E[4],False),(E[8],False)], True, (x0,y0,z0), (0,-1,0), (1,0,0)))
        # y=y1 +Y
        faces.append(face([(E[2],True),(E[11],True),(E[6],False),(E[10],False)], True, (x0,y1,z0), (0,1,0), (1,0,0)))
        # x=x0 -X
        faces.append(face([(E[3],True),(E[8],True),(E[7],False),(E[11],False)], True, (x0,y0,z0), (-1,0,0), (0,1,0)))
        # x=x1 +X
        faces.append(face([(E[1],True),(E[10],True),(E[5],False),(E[9],False)], True, (x1,y0,z0), (1,0,0), (0,1,0)))
        shell = add("CLOSED_SHELL('',(" + ",".join(f"#{f}" for f in faces) + "))")
        brep = add(f"MANIFOLD_SOLID_BREP('body',#{shell})")
        col = add(f"COLOUR_RGB('',{rgb[0]},{rgb[1]},{rgb[2]})")
        fac = add(f"FILL_AREA_STYLE_COLOUR('',#{col})")
        fas = add(f"FILL_AREA_STYLE('',(#{fac}))")
        ssf = add(f"SURFACE_STYLE_FILL_AREA(#{fas})")
        sss = add(f"SURFACE_SIDE_STYLE('',(#{ssf}))")
        ssu = add(f"SURFACE_STYLE_USAGE(.BOTH.,#{sss})")
        psa = add(f"PRESENTATION_STYLE_ASSIGNMENT((#{ssu}))")
        styled.append(add(f"STYLED_ITEM('brass',(#{psa}),#{brep})"))
        items.append(brep)
        return brep

    # Body 3x3x5.6
    solid_box(-1.5, 1.5, -4.2, 1.4, -1.5, 1.5, BR)
    # Pin as thin box approx Ø0.3 -> 0.3x0.3, Y -5.6..-4.2, centered Z slightly toward top copper (0..0.3) — use centered
    solid_box(-0.15, 0.15, -5.6, -4.2, -0.15, 0.15, BR)
    # Mate collar hint: Ø2.6 cylinder approx as box at mate end Y 0.9..1.4
    solid_box(-1.3, 1.3, 0.9, 1.4, -1.3, 1.3, BR)

    # shape representation
    sr = add("ADVANCED_BREP_SHAPE_REPRESENTATION('',(" + ",".join(f"#{i}" for i in items) + f"),#{ctx})")
    add(f"SHAPE_DEFINITION_REPRESENTATION(#{pds},#{sr})")
    # mechanical design styled
    add("MECHANICAL_DESIGN_GEOMETRIC_PRESENTATION_REPRESENTATION('',(" + ",".join(f"#{s}" for s in styled) + f"),#{ctx})")

    lines.append("ENDSEC;")
    lines.append("END-ISO-10303-21;")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("wrote", path, "bytes", path.stat().st_size)

write_step(out, None)

# Fix broken model paths on GPPO J1101/J1102 and SW1201-03 to ${KIPRJMOD}/...
pcb = Path(r"C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform\hardware\kicad\pascal-sdr-min\pascal-sdr-min-layout2.kicad_pcb")
t = pcb.read_text(encoding="utf-8")
t2 = t.replace('(model "/../lib/pascal.3dshapes/', '(model "${KIPRJMOD}/../lib/pascal.3dshapes/')
if t2 != t:
    pcb.write_text(t2, encoding="utf-8")
    print("normalized model paths", t.count('/../lib/'), "->", t2.count('/../lib/'))
else:
    print("no broken /../ paths")

# Verify STEP header
head = out.read_text(encoding="utf-8").splitlines()[:8]
print("\n".join(head))
