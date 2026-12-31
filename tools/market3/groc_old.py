"""The groceries, from photos (Wikimedia Commons: a tin can, an open dozen in a pulp carton, sliced bread in its bag,
cereal boxes, jam jars, a gable-top milk carton, a cheese wedge), and Eric's Junie Juice label (his own art) on a soda can
and on 2 L bottles. Printed surfaces are gx_<surface>, laid from the grocery atlas (textures.py) by uv.
Sizes are real, 1 tile = 1.5 in: a soup can 2 5/8 x 4 in, a 12 oz can 2.6 x 4.8 in, a 2 L bottle 4.3 x 12.4 in,
a dozen eggs 12 x 4 in, a loaf 10 x 5 in, a cereal box 8 x 12 x 2 in."""
import numpy as np, math
from meshlib import *

def _uvc(p, name):
    return atlas_uv(p, name)
def ubox(hx, hd, hu, name, faces):
    """a box whose faces each take a rectangle of an atlas cell: faces = {face: (u0, v0, u1, v1[, cell])}, face in
    'front' (-d), 'back', 'left' (-x), 'right', 'top', 'bottom'; faces not named take the cell's corner. Each face reads
    the right way round from outside (the back and left run their u the other way)."""
    from textures import uv_into
    V, F, UV = [], [], []
    spec = {"front": (1, -1, 0, 2), "back": (1, 1, 0, 2), "left": (0, -1, 1, 2), "right": (0, 1, 1, 2), "top": (2, 1, 0, 1), "bottom": (2, -1, 0, 1)}
    h = [hx, hd, hu]
    for f, (ax, sg, a1, a2) in spec.items():
        r = faces.get(f, (0.01, 0.01, 0.03, 0.03)); cn = r[4] if len(r) > 4 else name; o = len(V); uvf = []
        for s1, s2, uu, vv in ((-1, -1, 0, 0), (1, -1, 1, 0), (1, 1, 1, 1), (-1, 1, 0, 1)):
            v = [0, 0, 0]; v[ax] = sg * h[ax]; v[a1] = s1 * h[a1]; v[a2] = s2 * h[a2]; V.append(v)
            if f in ("back", "left"): uu = 1 - uu
            uvf.append([r[0] + (r[2] - r[0]) * uu, r[1] + (r[3] - r[1]) * vv])
        uvf = np.array(uvf); UV += uv_into(cn, uvf[:, 0], uvf[:, 1])[1].tolist()
        tri = [[o, o + 1, o + 2], [o, o + 2, o + 3]]
        n = np.cross(np.subtract(V[o + 1], V[o]), np.subtract(V[o + 2], V[o]))
        if n[ax] * sg < 0: tri = [[o, o + 2, o + 1], [o, o + 3, o + 2]]
        F += tri
    return Part(V, F, UV=np.array(UV))

def soup_can(seed=0):
    """a tin can: the double seam at top and bottom, rolled beads round the body, a paper label between, rings in the lid"""
    r = rng(seed); R_, H = 0.875, 2.67
    prof = [(0, 0.04), (R_ * 0.80, 0.0), (R_ * 0.96, 0.02), (R_, 0.08), (R_ * 0.97, 0.14), (R_ * 0.97, H - 0.14), (R_, H - 0.08), (R_ * 0.96, H - 0.02), (R_ * 0.80, H), (0, H - 0.05)]
    tin = revolve(densify(prof, 0.08), 28); tin.C[:] = [0.80, 0.82, 0.84]; tin.UV = None
    rings = []
    for rr in (0.25, 0.45, 0.62):                                                   # lid rings
        q = revolve([(rr - 0.04, H - 0.05), (rr, H - 0.035), (rr + 0.04, H - 0.05)], 28); q.C[:] = [0.70, 0.72, 0.74]; q.UV = None; rings.append(q)
    lab = revolve([(R_ * 0.985, 0.16), (R_ * 0.985 + 0.012, 0.18)] + [(R_ * 0.99, 0.18 + k * (H - 0.36) / 8) for k in range(1, 8)] + [(R_ * 0.985 + 0.012, H - 0.18), (R_ * 0.985, H - 0.16)], 32)
    beads = 0.012 * np.cos(np.linspace(0, 1, len(lab.V)) * 0)                     # label stands just proud of the beads
    lab.UV[:, 1] = (lab.V[:, 2] - 0.16) / (H - 0.32); lab = _uvc(lab, "beany"); lab.C[:] = 1
    return {"metal": join([tin] + rings), "gx_matte": lab}

def soda_can(seed=0, lod=1):
    """a 12 oz aluminum can with Eric's Junie Juice label printed all round: domed base, straight wall, the necked
    shoulder, the rim, a stay-on tab"""
    R_, H = 0.87, 3.22
    prof = [(0, 0.22), (R_ * 0.55, 0.10), (R_ * 0.78, 0.0), (R_ * 0.90, 0.02), (R_, 0.20), (R_, H - 0.52), (R_ * 0.96, H - 0.38), (R_ * 0.84, H - 0.20),
            (R_ * 0.80, H - 0.06), (R_ * 0.82, H - 0.02), (R_ * 0.80, H), (R_ * 0.74, H - 0.05), (0, H - 0.07)]
    if not lod: prof = [(0, 0.1), (R_ * 0.85, 0.0), (R_, 0.20), (R_, H - 0.52), (R_ * 0.82, H - 0.15), (R_ * 0.80, H), (0, H - 0.07)]
    p = revolve(densify(prof, 0.06) if lod else prof, 32 if lod else 9)
    z = p.V[:, 2]
    p.UV[:, 1] = sstep(0.20, H - 0.52, z)
    body = _uvc(p, "junie"); body.C[:] = 1
    # the bare metal top and bottom: split off by face
    fz = body.V[body.F].mean(1)[:, 2]; met = (fz < 0.21) | (fz > H - 0.51)
    top = Part(body.V, body.F[met], np.full((len(body.V), 3), [0.84, 0.86, 0.88])); top.UV = None
    prt = Part(body.V, body.F[~met], body.C, body.A, body.UV)
    tab = box(0.22, 0.30, 0.02, 0.02).xf(t=[0, 0.12, H - 0.04]); tab.C[:] = [0.78, 0.80, 0.82]
    hole = revolve([(0, 0), (0.10, 0), (0.10, 0.012), (0, 0.012)], 10).xf(t=[0, 0.26, H - 0.05]); hole.C[:] = [0.6, 0.62, 0.64]; hole.UV = None
    return {"gx_waxy": prt, "metal": join([top, tab, hole])}

def soda_bottle(seed=0, lod=1):
    """a 2 L PET bottle of Junie Juice: the petaloid foot, the body, the shoulder up to the neck and its cap; orange soda
    showing through the clear plastic above and below the label"""
    R_, H = 1.45, 8.3
    prof = [(0, 0.10), (R_ * 0.4, 0.0), (R_ * 0.75, 0.10), (R_, 0.55), (R_, 4.7), (R_ * 0.92, 5.4), (R_ * 0.55, 6.8), (R_ * 0.30, 7.6), (R_ * 0.30, 7.9), (R_ * 0.34, 7.95), (R_ * 0.34, 8.3), (0, 8.3)]
    p = revolve(densify(prof, 0.25) if lod else densify(prof, 1.0), 24 if lod else 10, lambda TH, T, R, Z: 1 + 0.06 * np.cos(5 * TH) * sstep(0.12, 0.0, Z / H))
    z = p.V[:, 2]; p.UV[:, 1] = sstep(1.4, 4.4, z)
    lab = (z > 1.35) & (z < 4.45)
    q = _uvc(p, "junie"); q.C[:] = 1
    fz = q.V[q.F].mean(1)[:, 2]; lf = (fz > 1.4) & (fz < 4.4)
    label = Part(q.V, q.F[lf], q.C, q.A, q.UV)
    rest = Part(q.V, q.F[~lf], np.where((q.V[:, 2] > 7.9)[:, None], np.array([0.92, 0.40, 0.14]), np.array([0.98, 0.62, 0.22]))); rest.UV = None
    return {"gx_waxy": label, "glass": rest}

def cereal_box(seed=0):
    """Eric's Quin Qibble Cereal: his front on both faces, the maze spine on the sides, the spine's top on top"""
    return {"gx_matte": ubox(2.7, 0.7, 3.4, "cereal_front", {"front": (0, 0, 1, 1), "back": (0, 0, 1, 1), "left": (0, 0, 1, 1, "cereal_side"),
            "right": (0, 0, 1, 1, "cereal_side"), "top": (0.1, 0.86, 0.9, 0.99, "cereal_side"), "bottom": (0.1, 0.01, 0.9, 0.1, "cereal_side")})}

def milk_carton(seed=0):
    """a half-gallon gable top: the square body printed all round, the two sloped roof panels meeting at the sealed fin,
    the triangular gable ends, the screw cap on one roof panel"""
    W_, Hb, Hr = 1.25, 5.2, 1.15
    body = ubox(W_, W_, Hb / 2, "milk_front", {"front": (0, 0, 1, 1), "back": (0, 0, 1, 1, "milk_nutri"), "left": (0, 0, 1, 1, "milk_side"), "right": (0, 0, 1, 1, "milk_side"),
                "top": (0.4, 0.4, 0.6, 0.6, "milk_top"), "bottom": (0.4, 0.4, 0.6, 0.6, "milk_top")}).xf(t=[0, 0, Hb / 2])
    roof = []
    for sg in (-1, 1):
        V = [[-W_, sg * W_, Hb], [W_, sg * W_, Hb], [W_, 0, Hb + Hr], [-W_, 0, Hb + Hr]]
        F = [[0, 1, 2], [0, 2, 3]] if sg < 0 else [[0, 2, 1], [0, 3, 2]]
        q = Part(V, F, UV=np.array([[0.03, 0.15], [0.97, 0.15], [0.97, 0.95], [0.03, 0.95]]) if sg < 0 else np.array([[0.97, 0.15], [0.03, 0.15], [0.03, 0.95], [0.97, 0.95]])); roof.append(_uvc(q, "milk_top"))
    gab = []
    for sx in (-1, 1):
        V = [[sx * W_, -W_, Hb], [sx * W_, W_, Hb], [sx * W_, 0, Hb + Hr]]
        q = Part(V, [[0, 1, 2]] if sx > 0 else [[0, 2, 1]], UV=np.array([[0.3, 0.1], [0.7, 0.1], [0.5, 0.3]])); gab.append(_uvc(q, "milk_side"))
    fin = box(W_ + 0.02, 0.06, 0.28, 0.02).xf(t=[0, 0, Hb + Hr + 0.22]); fin.C[:] = [0.95, 0.95, 0.93]
    cap = revolve([(0, 0), (0.36, 0), (0.36, 0.28), (0.30, 0.32), (0, 0.32)], 12).xf(M=rot_x(-0.80), t=[0.45, -0.60, Hb + 0.62]); cap.C[:] = [0.20, 0.42, 0.84]; cap.UV = None
    for q in [body] + roof + gab: q.C[:] = 1
    return {"gx_matte": join([body] + roof + gab), "matte": fin, "plastic": cap}

def egg_carton(seed=0):
    """an open dozen: the pulp tray with its twelve cups and the cone posts between, the eggs in it, the lid hinged open
    behind with its printed label"""
    r = rng(seed); L, Wd = 7.6, 2.6
    def tray(Uu, Vv):
        x = (Uu - 0.5) * L; d = (Vv - 0.5) * Wd
        cu = np.abs(np.sin(Uu * math.pi * 6)) ** 0.8 * np.abs(np.sin(Vv * math.pi * 2)) ** 0.8
        e = np.minimum(np.minimum(Uu, 1 - Uu) * 40, 1) * np.minimum(np.minimum(Vv, 1 - Vv) * 14, 1)
        return np.stack([x, d, 1.25 - 1.0 * cu * e], -1)
    t = sheet(tray, 49, 17, double=True); t.UV = np.stack([t.u, t.v], -1); t = _uvc(t, "eggs"); t.C[:] = 1; t.A = 0.55 + 0.45 * sstep(0.2, 1.2, t.V[:, 2])
    walls = []
    for (cx, cd, hx, hd) in ((0, -Wd / 2, L / 2, 0.06), (0, Wd / 2, L / 2, 0.06), (-L / 2, 0, 0.06, Wd / 2), (L / 2, 0, 0.06, Wd / 2)):
        q = ubox(hx, hd, 0.6, "eggs", {f: (0.05, 0.05, 0.95, 0.3) for f in ("front", "back", "left", "right", "top")}).xf(t=[cx, cd, 0.7]); q.C[:] = 1; walls.append(q)
    eggs = []
    egg = revolve([(0, 0), (0.42, 0.10), (0.58, 0.42), (0.56, 0.80), (0.40, 1.12), (0.18, 1.28), (0, 1.32)], 12)
    for i in range(6):
        for j in range(2):
            e = egg.xf(M=euler(r.uniform(0, 6), r.uniform(-0.12, 0.12), r.uniform(-0.12, 0.12)), t=[(i + 0.5) / 6 * L - L / 2, (j + 0.5) / 2 * Wd - Wd / 2, 0.45]); e.UV = None
            e.C[:] = [0.97, 0.95, 0.90] if r.random() < 0.7 else [0.86, 0.68, 0.48]; e.A = 0.6 + 0.4 * sstep(0.4, 1.6, e.V[:, 2]); eggs.append(e)
    def lid(Uu, Vv):
        x = (Uu - 0.5) * L; dm = np.abs(np.sin(Uu * math.pi * 6)) ** 0.7 * np.abs(np.sin(Vv * math.pi * 2)) ** 0.7 * 0.5
        e = np.minimum(np.minimum(Uu, 1 - Uu) * 26, 1) * np.minimum(np.minimum(Vv, 1 - Vv) * 10, 1)
        return np.stack([x, (Vv - 0.5) * Wd, (0.5 + dm) * e ** 0.5], -1)
    l = sheet(lid, 37, 13, double=True); l.UV = np.stack([l.u, l.v], -1); l = _uvc(l, "eggs"); l.C[:] = 1
    l = l.xf(M=rot_x(-1.9), t=[0, Wd / 2 + 0.1, 1.2])                                   # hinged open, tipped back
    return {"gx_paper": join([t, l] + walls), "matte": join(eggs)}

def bread_loaf(seed=0):
    def loaf(Uu, Vv):
        ang = Vv * 2 * math.pi; w = 1.55; hh = 1.3
        cs = np.cos(ang); sn = np.sin(ang); top = sn > 0
        r_ = np.where(top, 1.0 + 0.16 * np.abs(sn) ** 0.5, 1.0 / np.maximum(np.maximum(np.abs(cs), np.abs(sn)), 0.72))
        x = (Uu - 0.5) * 6.4; e = np.minimum(np.minimum(Uu, 1 - Uu) * 7, 1)
        ee = np.sqrt(np.clip(e, 0, 1)) * 0.94 + 0.04
        return np.stack([x, cs * r_ * w * ee, 1.35 + sn * r_ * hh * ee], -1)
    lf = sheet(loaf, 48, 24); lf.UV = np.stack([lf.u, lf.v], -1); lf = _uvc(lf, "bread"); lf.C[:] = 1
    lf.A = 0.7 + 0.3 * sstep(0.3, 2.4, lf.V[:, 2])
    tie = tube([[3.2, 0, 1.4], [3.7, 0, 1.45], [4.3, 0.1, 1.6]], [0.9, 0.22, 0.5], 10); tie.C[:] = [0.92, 0.90, 0.84]; tie.UV = None
    clip = box(0.12, 0.3, 0.3).xf(t=[3.72, 0, 1.45]); clip.C[:] = [0.86, 0.16, 0.14]
    return {"gx_plastic": lf, "plastic": tie, "matte": clip}

def jam_jar(seed=0):
    prof = [(0, 0), (0.95, 0), (1.05, 0.12), (1.08, 2.0), (0.98, 2.3), (0.84, 2.38), (0.84, 2.5), (0, 2.5)]
    jar = revolve(densify(prof, 0.12), 24); z = jar.V[:, 2]
    jar.UV[:, 1] = sstep(0.15, 2.05, z); j = _uvc(jar, "jar"); j.C[:] = 1
    lid = revolve(densify([(0, 2.5), (0.92, 2.5), (0.94, 2.58), (0.94, 2.96), (0.86, 3.0), (0, 3.0)], 0.1), 24, lambda TH, T, R_, Z: 1 + 0.012 * np.cos(24 * TH)); lid.C[:] = [0.90, 0.72, 0.30]; lid.UV = None
    return {"gx_waxy": j, "metal": lid}

def cheese_wedge(seed=0):
    vs = np.array([[-1.7, -1.3, 0], [-1.7, 1.3, 0], [1.7, 0, 0], [-1.7, -1.3, 1.9], [-1.7, 1.3, 1.9], [1.7, 0, 1.9]])
    parts = []
    for f in ([0, 1, 2], [3, 5, 4], [0, 3, 4, 1], [1, 4, 5, 2], [2, 5, 3, 0]):
        pts = vs[f]; uv = np.c_[(pts[:, 0] + 1.7) / 3.4, (pts[:, 2] + pts[:, 1] * 0.3 + 0.5) / 2.8]
        q = Part(pts, [[0, 1, 2]] if len(f) == 3 else [[0, 1, 2], [0, 2, 3]], UV=uv); parts.append(q)
    ch = _uvc(join(parts), "cheese"); ch.C[:] = 1
    rind = Part(vs[[0, 3, 4, 1]] + [-0.02, 0, 0], [[0, 1, 2], [0, 2, 3]]); rind.C[:] = [0.84, 0.44, 0.12]
    holes = []
    for (hx, hu, hr) in ((-0.6, 1.0, 0.3), (0.3, 0.6, 0.22), (-1.0, 0.45, 0.18), (0.9, 1.2, 0.16)):
        h_ = revolve([(0, 0), (hr, 0), (hr * 0.6, -0.1), (0, -0.14)], 10).xf(M=rot_x(math.pi / 2), t=[hx, -1.3 * (1 - (hx + 1.7) / 3.4) - 0.02, hu]); h_.C[:] = [0.80, 0.60, 0.16]; h_.UV = None; holes.append(h_)
    return {"gx_waxy": ch, "matte": join([rind] + holes)}

def ice_tub(seed=0, h=3.4, r=1.85):
    prof = [(0, 0), (r * 0.90, 0), (r * 0.93, 0.12), (r, h - 0.62), (r * 1.04, h - 0.60), (r * 1.06, h - 0.50), (r * 1.06, h - 0.06), (r * 1.02, h), (0, h)]
    p = revolve(densify(prof, 0.3), 24); z = p.V[:, 2]
    p.UV[:, 1] = sstep(0.1, h - 0.65, z); q = _uvc(p, "tub"); q.C[:] = 1
    lid = (z > h - 0.62)
    lc = [[0.86, 0.20, 0.36], [0.52, 0.32, 0.20], [0.90, 0.66, 0.20], [0.22, 0.60, 0.40]][seed % 4]
    q.C = np.where(lid[:, None], np.array(lc), q.C)
    return q

ITEMS = {"can": soup_can, "soda": soda_can, "cereal": cereal_box, "milk": milk_carton, "eggs": egg_carton, "bread": bread_loaf, "jar": jam_jar, "cheese": cheese_wedge}
