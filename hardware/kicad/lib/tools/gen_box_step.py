"""Write simple STEP AP214 models built only from axis-aligned boxes.

Used for packages that have no vendor or KiCad 3D model.  Each box is a
separate coloured solid; dimensions come from the package outline drawing
noted in MODELS.  Output goes to ../pascal.3dshapes/<name>.step.

    py -3 gen_box_step.py
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, "..", "pascal.3dshapes"))

BODY = (0.15, 0.15, 0.15)
METAL = (0.82, 0.82, 0.78)


def xqfn16_sot1161():
    # Nexperia SOT1161-1 (NXS0506 Rev 4.1 p16): D 1.8 x E 2.6, A 0.5 max, A3 0.127,
    # b 0.20, e 0.4, L 0.40; terminals flush with the body edge, 4 per side.
    D, E, A, A3, b, L = 1.8, 2.6, 0.5, 0.127, 0.2, 0.4
    boxes = [((-D / 2, -E / 2, 0.02), (D / 2, E / 2, A), BODY)]
    for i in range(4):
        t = -0.6 + 0.4 * i
        boxes.append(((-D / 2, t - b / 2, 0), (-D / 2 + L, t + b / 2, A3), METAL))
        boxes.append(((D / 2 - L, t - b / 2, 0), (D / 2, t + b / 2, A3), METAL))
        boxes.append(((t - b / 2, E / 2 - L, 0), (t + b / 2, E / 2, A3), METAL))
        boxes.append(((t - b / 2, -E / 2, 0), (t + b / 2, -E / 2 + L, A3), METAL))
    return boxes


def dfe322520f():
    # Murata DFE3225RFD spec J(E)TE243A-9104C p1: L 3.2 x W 2.5, T 2.0 max, electrodes 0.6 at both L ends.
    L, W, T, e, t = 3.2, 2.5, 2.0, 0.6, 0.03
    return [((-L / 2 + t, -W / 2, t), (L / 2 - t, W / 2, T), BODY),
            ((-L / 2, -W / 2, 0), (-L / 2 + e, W / 2, t), METAL),
            ((L / 2 - e, -W / 2, 0), (L / 2, W / 2, t), METAL),
            ((-L / 2, -W / 2, 0), (-L / 2 + t, W / 2, T), METAL),
            ((L / 2 - t, -W / 2, 0), (L / 2, W / 2, T), METAL)]


def lqh3np():
    # Murata O05E catalogue p74 LQH3NPN_ME: 3.0 x 3.0, T 1.4, bottom electrodes 0.8 at both ends.
    L, W, T, e, t = 3.0, 3.0, 1.4, 0.8, 0.03
    return [((-L / 2, -W / 2, t), (L / 2, W / 2, T), BODY),
            ((-L / 2, -1.35, 0), (-L / 2 + e, 1.35, t), METAL),
            ((L / 2 - e, -1.35, 0), (L / 2, 1.35, t), METAL)]


MODELS = {
    "Nexperia_SOT1161-1_XQFN-16_1.8x2.6mm_P0.4mm": xqfn16_sot1161,
    "L_Murata_DFE322520F": dfe322520f,
    "L_Murata_LQH3NP": lqh3np,
}


class Step:
    def __init__(self):
        self.lines, self.n = [], 0

    def add(self, s):
        self.n += 1
        self.lines.append(f"#{self.n}={s};")
        return f"#{self.n}"


def f(v):
    s = f"{v:.6f}".rstrip("0").rstrip(".")
    if s in ("-0", ""):
        s = "0"
    return s if "." in s else s + "."


def box(st, ctx_dirs, p0, p1):
    zdir, xdir = ctx_dirs
    xs, ys, zs = (p0[0], p1[0]), (p0[1], p1[1]), (p0[2], p1[2])
    V = {}
    for i in range(2):
        for j in range(2):
            for k in range(2):
                pt = st.add(f"CARTESIAN_POINT('',({f(xs[i])},{f(ys[j])},{f(zs[k])}))")
                V[(i, j, k)] = (st.add(f"VERTEX_POINT('',{pt})"), pt, (xs[i], ys[j], zs[k]))
    edges = {}

    def edge(a, b):
        key = tuple(sorted((a, b)))
        if key not in edges:
            pa, pb = V[key[0]][2], V[key[1]][2]
            d = tuple(pb[m] - pa[m] for m in range(3))
            ln = max(abs(c) for c in d)
            dr = st.add(f"DIRECTION('',({f(d[0] / ln)},{f(d[1] / ln)},{f(d[2] / ln)}))")
            vec = st.add(f"VECTOR('',{dr},{f(ln)})")
            line = st.add(f"LINE('',{V[key[0]][1]},{vec})")
            edges[key] = st.add(f"EDGE_CURVE('',{V[key[0]][0]},{V[key[1]][0]},{line},.T.)")
        return edges[key], key[0] == a

    faces_def = [
        ((0, 0, 0), [(0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)], (0, 0, -1), (1, 0, 0)),
        ((0, 0, 1), [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)], (0, 0, 1), (1, 0, 0)),
        ((0, 0, 0), [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)], (0, -1, 0), (1, 0, 0)),
        ((0, 1, 0), [(0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)], (0, 1, 0), (1, 0, 0)),
        ((0, 0, 0), [(0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)], (-1, 0, 0), (0, 1, 0)),
        ((1, 0, 0), [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)], (1, 0, 0), (0, 1, 0)),
    ]
    faces = []
    for org, loop, nrm, ref in faces_def:
        oes = []
        for a, b in zip(loop, loop[1:] + loop[:1]):
            e, fwd = edge(a, b)
            oes.append(st.add(f"ORIENTED_EDGE('',*,*,{e},{'.T.' if fwd else '.F.'})"))
        el = st.add(f"EDGE_LOOP('',({','.join(oes)}))")
        fb = st.add(f"FACE_OUTER_BOUND('',{el},.T.)")
        nd = st.add(f"DIRECTION('',({f(nrm[0])},{f(nrm[1])},{f(nrm[2])}))")
        rd = st.add(f"DIRECTION('',({f(ref[0])},{f(ref[1])},{f(ref[2])}))")
        ax = st.add(f"AXIS2_PLACEMENT_3D('',{V[org][1]},{nd},{rd})")
        pl = st.add(f"PLANE('',{ax})")
        faces.append(st.add(f"ADVANCED_FACE('',({fb}),{pl},.T.)"))
    sh = st.add(f"CLOSED_SHELL('',({','.join(faces)}))")
    return st.add(f"MANIFOLD_SOLID_BREP('',{sh})")


def write(name, boxes):
    st = Step()
    ac = st.add("APPLICATION_CONTEXT('core data for automotive mechanical design processes')")
    st.add(f"APPLICATION_PROTOCOL_DEFINITION('international standard','automotive_design',2000,{ac})")
    pc = st.add(f"PRODUCT_CONTEXT('',{ac},'mechanical')")
    pr = st.add(f"PRODUCT('{name}','{name}','',({pc}))")
    st.add(f"PRODUCT_RELATED_PRODUCT_CATEGORY('part',$,({pr}))")
    pdc = st.add(f"PRODUCT_DEFINITION_CONTEXT('part definition',{ac},'design')")
    pdf = st.add(f"PRODUCT_DEFINITION_FORMATION('','',{pr})")
    pd = st.add(f"PRODUCT_DEFINITION('design','',{pdf},{pdc})")
    pds = st.add(f"PRODUCT_DEFINITION_SHAPE('','',{pd})")
    lu = st.add("(LENGTH_UNIT() NAMED_UNIT(*) SI_UNIT(.MILLI.,.METRE.))")
    au = st.add("(NAMED_UNIT(*) PLANE_ANGLE_UNIT() SI_UNIT($,.RADIAN.))")
    su = st.add("(NAMED_UNIT(*) SI_UNIT($,.STERADIAN.) SOLID_ANGLE_UNIT())")
    um = st.add(f"UNCERTAINTY_MEASURE_WITH_UNIT(LENGTH_MEASURE(1.E-07),{lu},'distance_accuracy_value','')")
    ctx = st.add(f"(GEOMETRIC_REPRESENTATION_CONTEXT(3) GLOBAL_UNCERTAINTY_ASSIGNED_CONTEXT(({um})) "
                 f"GLOBAL_UNIT_ASSIGNED_CONTEXT(({lu},{au},{su})) REPRESENTATION_CONTEXT('',''))")
    o = st.add("CARTESIAN_POINT('',(0.,0.,0.))")
    z = st.add("DIRECTION('',(0.,0.,1.))")
    x = st.add("DIRECTION('',(1.,0.,0.))")
    ax0 = st.add(f"AXIS2_PLACEMENT_3D('',{o},{z},{x})")
    solids, styled, colours = [], [], {}
    for p0, p1, rgb in boxes:
        sol = box(st, (z, x), p0, p1)
        solids.append(sol)
        if rgb not in colours:
            c = st.add(f"COLOUR_RGB('',{f(rgb[0])},{f(rgb[1])},{f(rgb[2])})")
            fc = st.add(f"FILL_AREA_STYLE_COLOUR('',{c})")
            fa = st.add(f"FILL_AREA_STYLE('',({fc}))")
            sfa = st.add(f"SURFACE_STYLE_FILL_AREA({fa})")
            sss = st.add(f"SURFACE_SIDE_STYLE('',({sfa}))")
            ssu = st.add(f"SURFACE_STYLE_USAGE(.BOTH.,{sss})")
            colours[rgb] = st.add(f"PRESENTATION_STYLE_ASSIGNMENT(({ssu}))")
        styled.append(st.add(f"STYLED_ITEM('color',({colours[rgb]}),{sol})"))
    rep = st.add(f"ADVANCED_BREP_SHAPE_REPRESENTATION('{name}',({ax0},{','.join(solids)}),{ctx})")
    st.add(f"SHAPE_DEFINITION_REPRESENTATION({pds},{rep})")
    st.add(f"MECHANICAL_DESIGN_GEOMETRIC_PRESENTATION_REPRESENTATION('',({','.join(styled)}),{ctx})")
    hdr = ["ISO-10303-21;", "HEADER;",
           "FILE_DESCRIPTION(('Pascal SDR box model'),'2;1');",
           f"FILE_NAME('{name}.step','2026-10-08T00:00:00',(''),(''),'gen_box_step.py','gen_box_step.py','');",
           "FILE_SCHEMA(('AUTOMOTIVE_DESIGN { 1 0 10303 214 1 1 1 1 }'));", "ENDSEC;", "DATA;"]
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name + ".step"), "w", encoding="ascii", newline="\n") as fh:
        fh.write("\n".join(hdr + st.lines + ["ENDSEC;", "END-ISO-10303-21;"]) + "\n")
    return len(boxes)


def main():
    for name, fn in MODELS.items():
        print(name, "boxes", write(name, fn()))


if __name__ == "__main__":
    main()
