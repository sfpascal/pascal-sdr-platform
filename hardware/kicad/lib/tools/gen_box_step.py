"""Write simple STEP AP214 models built only from axis-aligned boxes.

Used for packages that have no vendor or KiCad 3D model.  Each box is a
separate coloured solid; dimensions come from the package outline drawing
noted in MODELS.  Output goes to ../pascal.3dshapes/<name>.step.

    py -3 gen_box_step.py
"""
import math
import os
import re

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

# Single-box bodies for footprints on the board with no vendor or KiCad model.
# footprint id: (body X, body Y, max height, source[, z bottom]).  The box takes its
# orientation and centre from the footprint F.Fab outline (F.CrtYd if none); X/Y are
# swapped to follow the outline's long axis.  X/Y given as two (x, y) corners place the
# box directly in footprint coordinates.  Output: pascal.3dshapes/<footprint>.step
# Run gen_pascal_lib.py again afterwards so pascal footprints pick the boxes up.
BOXES = {
    "Button_Switch_SMD:SW_Push_1P1T-MP_NO_Horizontal_Alps_SKRTLAE010": (4.5, 3.4, 3.3, "Alps SKRTLAE010 drawing, incl. actuator"),
    "Package_CSP:LFCSP-72-1EP_10x10mm_P0.5mm_EP5.3x5.3mm": (10.0, 10.0, 1.0, "ADI CP-72-6 outline p1"),
    "Package_CSP:ST_WLCSP-25_2.3x2.48mm_Layout5x5_P0.4mm": (2.30, 2.48, 0.59, "STM32G071 DS p112"),
    "Package_DFN_QFN:TDFN-12_2x3mm_P0.5mm": (3.0, 2.0, 0.8, "STM6601 DS p43"),
    "Package_SON:MicroCrystal_C7_SON-8_1.5x3.2mm_P0.9mm": (1.5, 3.2, 0.8, "RV-3028-C7 DS p1"),
    "Package_SON:Texas_DPY0002A_0.6x1mm_P0.65mm": (0.6, 1.0, 0.45, "TPD1E10B06 DS p19"),
    "RF_GPS:ublox_ZED": (22.0, 17.0, 2.6, "u-blox ZED-F9P integration manual"),
    "RF_Mini-Circuits:Mini-Circuits_CD542_H2.84mm": (7.87, 5.59, 2.84, "Mini-Circuits CD542 case"),
    "RF_Mini-Circuits:Mini-Circuits_DB1627": (3.81, 4.06, 4.06, "Mini-Circuits DB1627 case"),
    "Sensor_Humidity:Sensirion_DFN-4_1.5x1.5mm_P0.8mm_SHT4x_NoCentralPad": (1.5, 1.5, 0.79, "SHT4x DS p15"),
    "pascal:ADI_BC-196-13_CSP-BGA-196_12x12mm_Layout14x14_P0.8mm_Pad0.3556mm_NSMD": (12.0, 12.0, 1.27, "ADRV9009 DS p127"),
    "pascal:Battery_ML414H_IV01E": (4.8, 4.8, 1.77, "Panasonic ML414H, dia 4.8 incl. tabs"),
    "pascal:LED_Kingbright_APHB1608_1.6x0.8mm": (1.6, 0.8, 0.65, "Kingbright APHB1608 drawing"),
    "pascal:LED_SK6805-1515_1.5x1.5mm": (1.5, 1.5, 0.75, "SK6805-1515 DS"),
    "pascal:L_Wurth_WE-MAPI_4020": (4.1, 4.1, 2.1, "Wurth 74438356022 DS"),
    "pascal:Mini-Circuits_GU1604_TCCH-80": (3.81, 3.81, 3.81, "Mini-Circuits GU1604 Rev W"),
    "pascal:MPS_MPM3860_QFN-24_4x6mm": (4.0, 6.0, 1.65, "MPM3860 DS p19"),
    "pascal:Micron_TBGA-24_6x8mm_Layout5x5_P1.0mm_Pad0.4mm": (6.0, 8.0, 1.2, "MT25QU01G DS p12"),
    "pascal:Micron_WFBGA-200_10x14.5mm_Layout12x22_P0.8x0.65mm_Pad0.35mm": (10.0, 14.5, 0.8, "MT53D512M32D2DS DS p25"),
    "pascal:Molex_Nano-Fit_105314-xx04_2x02_P2.50mm_Horizontal_SD105314": (5.94, 8.4, 9.14, "Molex SD-105314 housing"),
    "pascal:OCXO_ROM1490X_14.2x9.2mm": (14.2, 9.2, 6.7, "ROM1490X DS"),
    "pascal:Oscillator_Crystek_CVHD-950_14.2x9.14mm": (14.2, 9.14, 5.3, "Crystek CVHD-950 DS"),
    "pascal:Oscillator_Microchip_VCC1_LDFN-4_7.0x5.0mm": (7.0, 5.0, 1.9, "Microchip VCC1 DS"),
    "pascal:Oscillator_YXC_YSO110TR_3.2x2.5mm": (3.2, 2.5, 1.2, "OT322524MJBA4SL DS p3"),
    "pascal:Oscillator_YXC_YSO110TR_2.0x1.6mm": (2.0, 1.6, 0.9, "OT322524MJBA4SL DS p2"),
    # body drawn on F.Fab as 3.0 x 5.6 from y -1.4 (past the board edge) to 4.2; 3.0 tall, centred in the notch
    "pascal:RF_GPPO_Gwave_GPPO-JHD12_EdgeNotch_3.15x4.2mm": ((-1.5, -1.4), (1.5, 4.2), 1.67, "GPPO-JHD12 F.Fab body", -1.33),
    "pascal:R_Vishay_WSL2726_Kelvin": (6.9, 6.6, 2.99, "Vishay WSL2726 DS, 3 mOhm 2.79+0.2"),
    "pascal:TI_RKS0020A_VQFN-20-1EP_2.5x4.5mm_P0.5mm_EP1x3mm": (2.5, 4.5, 1.0, "HD3SS3212 DS RKS0020A"),
    "pascal:TI_RPU0010A_VQFN-HR-10_2x2mm": (2.0, 2.0, 1.0, "TPS62913 DS RPU0010A"),
    "pascal:TI_RPW0010A_VQFN-HR-10_2x2mm": (2.0, 2.0, 1.0, "TPS25947 DS RPW0010A"),
    "pascal:TI_RPY0014A_VQFN-HR-14_3x2.5mm": (3.0, 2.5, 1.0, "TPS62916 DS RPY0014A"),
    "pascal:TI_SIL0008C_MicroSiP-8-1EP_2.8x3mm_P0.65mm_EP1.1x1.9mm_SMD": (2.8, 3.0, 1.33, "TPS82085 DS SIL0008C"),
    "pascal:TI_YFF0009_DSBGA-9_1.36x1.36mm_Layout3x3_P0.4mm": (1.36, 1.36, 0.625, "TPD2S300 DS YFF0009"),
    "pascal:USB_C_Receptacle_FIT_UT12113-1240H-7H": (9.4, 9.15, 4.4, "FIT DWG 327-0000-3928 shell"),
    "pascal:Vishay_PowerPAK_8x8L_Dual": (8.1, 8.0, 1.9, "SQJQ900E DS PowerPAK 8x8L"),
    "pascal:Xilinx_SFVC784_23x23mm_Layout28x28_P0.8mm_Pad0.4mm_NSMD": (23.0, 23.0, 3.32, "UG1075 v1.13 p254"),
}

KICAD_FP = os.environ.get("KICAD10_FOOTPRINT_DIR", r"D:\Program Files\KiCad\10.0\share\kicad\footprints")
PASCAL_FP = os.path.abspath(os.path.join(HERE, "..", "pascal.pretty"))


def sexpr(txt):
    toks = re.findall(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()]+', txt)
    st = [[]]
    for t in toks:
        if t == "(":
            st.append([])
        elif t == ")":
            e = st.pop()
            st[-1].append(e)
        else:
            st[-1].append(t.strip('"'))
    return st[0][0]


def outline(fpid):
    lib, name = fpid.split(":", 1)
    path = os.path.join(PASCAL_FP if lib == "pascal" else os.path.join(KICAD_FP, lib + ".pretty"), name + ".kicad_mod")
    with open(path, encoding="utf-8") as fh:
        tree = sexpr(fh.read())
    pts = {"F.Fab": [], "F.CrtYd": []}
    rects = []
    for e in tree:
        if not (isinstance(e, list) and e and e[0] in ("fp_line", "fp_rect", "fp_poly", "fp_circle", "fp_arc")):
            continue
        sub = {s[0]: s[1:] for s in e[1:] if isinstance(s, list) and s}
        layer = (sub.get("layer") or [""])[0]
        if layer not in pts:
            continue
        xy = lambda k: (float(sub[k][0]), float(sub[k][1]))
        if e[0] == "fp_circle":
            (cx, cy), (ex, ey) = xy("center"), xy("end")
            r = math.hypot(ex - cx, ey - cy)
            pts[layer] += [(cx - r, cy - r), (cx + r, cy + r)]
        elif e[0] == "fp_poly":
            pts[layer] += [(float(p[1]), float(p[2])) for p in sub["pts"] if p[0] == "xy"]
        else:
            pts[layer] += [xy(k) for k in ("start", "mid", "end") if k in sub]
            if e[0] == "fp_rect" and layer == "F.Fab":
                rects.append([xy("start"), xy("end")])
    if rects:
        # body rectangle; pin-1 arrows and edge markers would widen a plain bbox
        p = max(rects, key=lambda r: abs((r[1][0] - r[0][0]) * (r[1][1] - r[0][1])))
        return min(p[0][0], p[1][0]), min(p[0][1], p[1][1]), max(p[0][0], p[1][0]), max(p[0][1], p[1][1]), "F.Fab"
    p = pts["F.Fab"] or pts["F.CrtYd"]
    xs, ys = [a for a, _ in p], [b for _, b in p]
    return min(xs), min(ys), max(xs), max(ys), "F.Fab" if pts["F.Fab"] else "F.CrtYd"


def body_box(fpid, spec):
    X, Y, H, _src = spec[:4]
    z0 = spec[4] if len(spec) > 4 else 0.0
    if isinstance(X, tuple):
        (x0, y0), (x1, y1) = X, Y
        return [((x0, -y1, z0), (x1, -y0, H), BODY)], ""
    x0, y0, x1, y1, layer = outline(fpid)
    w, h = x1 - x0, y1 - y0
    if (w - h) * (X - Y) < 0:
        X, Y = Y, X
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    note = ""
    if abs(w - X) > 0.5 or abs(h - Y) > 0.5:
        note = f"  ({layer} {w:.2f}x{h:.2f} vs datasheet {X}x{Y})"
    # KiCad footprints are Y-down, STEP models Y-up
    return [((cx - X / 2, -cy - Y / 2, z0), (cx + X / 2, -cy + Y / 2, H), BODY)], note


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
    for fpid, spec in BOXES.items():
        boxes, note = body_box(fpid, spec)
        write(fpid.split(":", 1)[1], boxes)
        print(fpid, f"H {spec[2]}" + note)


if __name__ == "__main__":
    main()
