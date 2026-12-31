#!/usr/bin/env python3
"""Supermarket: Eric's Dino Nuggets (his Meshy model of three nuggets and his ROAR! I'M FROZEN box art).
 - the texture tex/mk_dino.jpg, 2 x 2 cells of 1024: the nuggets' own skin, the box's front, its side, its top flap
 - nugget(i): the triceratops (0), stegosaurus (1), T-rex (2), split out of his file and cut to ~3600 faces each in
   Blender (dino/nuggets_split.json, by /tmp/dino_split.py), feet at 0, centred, about 2.6 tiles long
 - the box, whole and torn open: a ragged hole low in its front, flaps of printed card bent out, dark inside
 - crumbs of breading for when one is beaten"""
import os, json, math
import numpy as np
from PIL import Image
from meshlib import *
from textures import uv_into

HERE = os.path.dirname(os.path.abspath(__file__)); DD = os.path.join(HERE, "..", "dino"); TEX = os.path.join(HERE, "..", "tex")
BOX_SRC = "/mnt/user-data/uploads/56b417f4-image.jpg"
CROPS = {"front": (1187, 493, 1974, 1307), "side": (1974, 493, 2234, 1307), "top": (1193, 168, 1968, 493)}
SCALE = 5.0                                                                    # his model's units -> tiles
HEAD = [1, -1, -1]                                                             # which way each one's head points (+x)

def build_tex():
    S = 1024; A = Image.new("RGB", (2 * S, 2 * S))
    A.paste(Image.open(os.path.join(DD, "Image_0.png")).convert("RGB").resize((S, S), Image.LANCZOS), (0, 0))
    src = Image.open(os.path.join(DD, "box_src.jpg")).convert("RGB")
    A.paste(src.crop(CROPS["front"]).resize((S, S), Image.LANCZOS), (S, 0))
    A.paste(src.crop(CROPS["side"]).resize((S, S), Image.LANCZOS), (0, S))
    A.paste(src.crop(CROPS["top"]).rotate(180).resize((S, S), Image.LANCZOS), (S, S))
    A.save(os.path.join(TEX, "mk_dino.jpg"), quality=88)

_SPLIT = None
def nugget(i, eyes=False):
    global _SPLIT
    if _SPLIT is None: _SPLIT = json.load(open(os.path.join(DD, "nuggets_split.json")))
    d = _SPLIT["n%d" % i]; P = np.array(d["pos"]) * SCALE; uv = np.array(d["uv"])
    P[:, 0] -= (P[:, 0].min() + P[:, 0].max()) / 2; P[:, 1] -= (P[:, 1].min() + P[:, 1].max()) / 2; P[:, 2] -= P[:, 2].min()
    F = np.arange(len(P)).reshape(-1, 3)
    p = Part(P, F, UV=uv_into("dino_nug", uv[:, 0], uv[:, 1])[1]); p.C[:] = 1; p.A[:] = 1
    p.A = 0.7 + 0.3 * sstep(0.0, 0.6, P[:, 2])
    if not eyes: return {"dx_matte": p}
    # googly eyes on its head (Eric: "more fun and quirky"): two white domes, big black pupils, a glint, stuck on its front
    hd = HEAD[i]; xs = P[:, 0] * hd; xe = xs.max() - 0.62
    band = np.abs(xs - xe) < 0.35; ztop = P[band, 2].max() if band.any() else P[:, 2].max()
    yf = P[band, 1].min() if band.any() else P[:, 1].min()
    parts = []
    for k, dx in enumerate((-0.2, 0.2)):
        cxe = (xe + dx * (1 if k else 1)) * hd; cz = ztop - 0.36 + (0.04 if k else 0); r = 0.24 if k else 0.21
        w = revolve([(0, 0), (r * 0.7, r * 0.05), (r, r * 0.45), (r * 0.8, r * 0.85), (0, r * 0.95)], 12).xf(M=rot_x(math.pi / 2), t=[cxe, yf + 0.05, cz]); w.C[:] = [0.98, 0.98, 0.98]
        pu = revolve([(0, 0), (r * 0.5, r * 0.05), (r * 0.55, r * 0.2), (0, r * 0.25)], 10).xf(M=rot_x(math.pi / 2), t=[cxe + 0.05 * hd, yf - r * 0.85, cz - 0.03]); pu.C[:] = [0.04, 0.04, 0.05]
        gl = revolve([(0, 0), (r * 0.14, 0), (0, r * 0.08)], 6).xf(M=rot_x(math.pi / 2), t=[cxe - 0.04, yf - r * 1.1, cz + 0.07]); gl.C[:] = [1, 1, 1]
        for q in (w, pu, gl): q.UV = None; q.A[:] = 1
        parts += [w, pu, gl]
    return {"dx_matte": p, "matte": join(parts)}

def box_parts2(W=10.4, H=10.8, D=3.6):
    """(Eric: "The box looks bad ... make this more fun and quirky") the carton standing on the freezer floor, closed by
    its four top flaps - printed on top (the box's top art), plain card under - that fly open when the nuggets come out.
    Base centre at 0, front at -D/2. Returns name -> {mat: Part}: body, inside, flapF/flapB (the long flaps, front and
    back, each half the depth), flapL/flapR (the short end flaps, under them), all closed."""
    from groc import ubox
    hw, hd = W / 2, D / 2
    body = ubox(hw, hd, H / 2, "dino_front", {"back": (0.06, 0.06, 0.94, 0.94, "dino_side"), "left": (0, 0, 1, 1, "dino_side"), "right": (0, 0, 1, 1, "dino_side"),
                                             "front": (0, 0, 1, 1), "bottom": (0.2, 0.2, 0.3, 0.3, "dino_side"), "top": (0.5, 0.5, 0.51, 0.51)}).xf(t=[0, 0, H / 2])
    fz = body.V[body.F].mean(1); body = Part(body.V, body.F[fz[:, 2] < H - 1e-4], body.C, body.A, body.UV); body.C[:] = 1; body.A[:] = 1   # open top
    ins = box(hw - 0.06, hd - 0.06, H / 2 - 0.03); ins.F = ins.F[:, ::-1]; ins = ins.xf(t=[0, 0, H / 2]); ins.C[:] = [0.36, 0.33, 0.28]; ins.A[:] = 1
    fz = ins.V[ins.F].mean(1); ins = Part(ins.V, ins.F[fz[:, 2] < H - 0.1], ins.C, ins.A)
    rim = []
    for (xa, xb, da, db) in ((-hw, hw, -hd, -hd + 0.06), (-hw, hw, hd - 0.06, hd), (-hw, -hw + 0.06, -hd, hd), (hw - 0.06, hw, -hd, hd)):
        q = box((xb - xa) / 2, (db - da) / 2, 0.03).xf(t=[(xa + xb) / 2, (da + db) / 2, H - 0.03]); q.C[:] = [0.78, 0.74, 0.66]; q.A[:] = 1; rim.append(q)
    out = {"body": {"dx_matte": body}, "inside": {"matte": join([ins] + rim)}}
    t = 0.07
    def flap(x0, x1, d0, d1, u, cell_rect):
        top = Part([[x0, d0, u + t], [x1, d0, u + t], [x1, d1, u + t], [x0, d1, u + t]], [[0, 1, 2], [0, 2, 3]],
                   UV=uv_into("dino_top", np.array([cell_rect[0], cell_rect[2], cell_rect[2], cell_rect[0]]), np.array([cell_rect[1], cell_rect[1], cell_rect[3], cell_rect[3]]))[1]); top.C[:] = 1; top.A[:] = 1
        und = box((x1 - x0) / 2, (d1 - d0) / 2, t / 2).xf(t=[(x0 + x1) / 2, (d0 + d1) / 2, u + t / 2]); und.C[:] = [0.80, 0.76, 0.68]; und.A[:] = 1
        return {"dx_matte": top, "matte": und}
    out["flapL"] = flap(-hw, -hw + hd * 0.9, -hd + 0.05, hd - 0.05, H - 0.01, (0.0, 0.0, 0.18, 1.0))
    out["flapR"] = flap(hw - hd * 0.9, hw, -hd + 0.05, hd - 0.05, H - 0.01, (0.82, 0.0, 1.0, 1.0))
    out["flapF"] = flap(-hw, hw, -hd, 0.0, H + t, (0.0, 0.0, 1.0, 0.5))
    out["flapB"] = flap(-hw, hw, 0.0, hd, H + t, (0.0, 0.5, 1.0, 1.0))
    return out

def box_parts(W=11.6, H=12.0, D=3.8):
    """the box, base at 0, front at -D/2: 'body' (back, sides, top, bottom), 'front' (whole), 'torn' (front with its
    hole and flaps, the dark inside, three nuggets in there). Each a dict mat -> Part."""
    from groc import ubox
    hw, hd, hh = W / 2, D / 2, H / 2
    body = ubox(hw, hd, hh, "dino_front", {"back": (0.06, 0.06, 0.94, 0.94, "dino_side"), "left": (0, 0, 1, 1, "dino_side"), "right": (0, 0, 1, 1, "dino_side"),
                                          "top": (0, 0, 1, 1, "dino_top"), "bottom": (0.2, 0.2, 0.3, 0.3, "dino_side"), "front": (0.5, 0.5, 0.51, 0.51)})
    body = body.xf(t=[0, 0, hh]); body.C[:] = 1; body.A[:] = 1
    # drop the body's front face: the front is its own piece
    fz = body.V[body.F].mean(1); keep = fz[:, 1] > -hd + 1e-4; body = Part(body.V, body.F[keep], body.C, body.A, body.UV)
    def front_uv(x, z): return uv_into("dino_front", np.clip(x / W + 0.5, 0, 1), np.clip(z / H, 0, 1))[1]
    fr = Part([[-hw, -hd, 0], [hw, -hd, 0], [hw, -hd, H], [-hw, -hd, H]], [[0, 1, 2], [0, 2, 3]], UV=front_uv(np.array([-hw, hw, hw, -hw]), np.array([0, 0, H, H])))
    fr.C[:] = 1; fr.A[:] = 1
    # torn: a ragged hole low and to the middle, the card round it bent out in flaps
    r = rng(808); n = 28; cx, cz = 0.4, 3.4
    ang = np.linspace(0, 2 * np.pi, n, endpoint=False)
    rad = np.array([1.0 + 0.28 * math.sin(a * 3 + 1) + r.uniform(-0.22, 0.22) for a in ang])
    hx = cx + np.cos(ang) * 3.2 * rad; hz = np.clip(cz + np.sin(ang) * 2.6 * rad, 0.35, H - 0.4)
    # the outer edge, sampled where the rays from the hole's middle meet the panel's edge
    ox = []; oz = []
    for a in ang:
        dx, dz = math.cos(a), math.sin(a); tx = (hw - cx) / dx if dx > 0 else ((-hw - cx) / dx if dx < 0 else 1e9)
        tz = (H - cz) / dz if dz > 0 else ((0 - cz) / dz if dz < 0 else 1e9); t = min(tx, tz); ox.append(cx + dx * t); oz.append(cz + dz * t)
    ox, oz = np.array(ox), np.array(oz)
    V = []; F = []
    for k in range(n): V.append([hx[k], -hd, hz[k]])
    for k in range(n): V.append([ox[k], -hd, oz[k]])
    for k in range(n):
        a, b = k, (k + 1) % n; F += [[a, n + a, n + b], [a, n + b, b]]
    # the panel's four corners, so the ring reaches them
    corners = [[-hw, 0], [hw, 0], [hw, H], [-hw, H]]
    for (x_, z_) in corners:
        a_ = math.atan2(z_ - cz, x_ - cx) % (2 * np.pi); k = int(a_ / (2 * np.pi) * n) % n
        V.append([x_, -hd, z_]); ci = len(V) - 1; F.append([n + k, ci, n + (k + 1) % n])
    V = np.array(V, float)
    torn = Part(V, np.array(F)[:, ::-1], UV=front_uv(V[:, 0], V[:, 2])); torn.C[:] = 1; torn.A[:] = 1
    # make the ring face out (-d)
    N = np.cross(torn.V[torn.F[:, 1]] - torn.V[torn.F[:, 0]], torn.V[torn.F[:, 2]] - torn.V[torn.F[:, 0]]); flip = N[:, 1] > 0; torn.F[flip] = torn.F[flip][:, ::-1]
    flaps = []; backs = []
    for k in range(0, n, 3):                                                   # a flap off every few segments of the hole's edge
        k2 = (k + 3) % n; a = np.array([hx[k], -hd, hz[k]]); b = np.array([hx[k2], -hd, hz[k2]])
        mid = (a + b) / 2; inward = np.array([cx, -hd, cz]) - mid; L = np.linalg.norm(inward); inward /= max(L, 1e-6)
        # the card that was over the hole, torn and peeled back outward: its grey inside toward us, its print to the box
        tip = mid - inward * r.uniform(0.9, 1.5) + np.array([0, -r.uniform(0.8, 1.4), 0])
        q = Part([a, b, tip], [[0, 1, 2]], UV=front_uv(np.array([a[0], b[0], mid[0] + inward[0] * 1.2]), np.array([a[2], b[2], mid[2] + inward[2] * 1.2])))
        bk = Part([a, b, tip], [[0, 1, 2]]); bk.C[:] = [0.80, 0.76, 0.68]; bk.A[:] = 0.85; backs.append(bk)
    inside = rbox_simple(W - 0.3, D - 0.3, H - 0.3, [0.30, 0.28, 0.25]).xf(t=[0, 0, H / 2])
    frost = []
    for k in range(40):
        fz = revolve([(0, 0), (r.uniform(0.2, 0.5), 0), (0, r.uniform(0.05, 0.15))], 6).xf(t=[r.uniform(-hw + 0.6, hw - 0.6), r.uniform(-hd + 0.5, hd - 0.5), 0.2]); fz.C[:] = [0.92, 0.95, 1.0]; frost.append(fz)
    inn = []
    for k, (x_, z_, yw) in enumerate(((-1.6, 1.0, 0.3), (1.8, 1.4, -0.2), (0.3, 2.6, 0.6))):
        nn = nugget(k)["dx_matte"]; inn.append(nn.xf(M=euler(yw, 0, 0.2 * (k - 1)), t=[x_, -0.6, z_]))
    return {"body": {"dx_matte": body}, "front": {"dx_matte": fr},
            "torn": {"dx_matte": join([torn] + flaps + inn), "matte": join(backs + [inside] + frost)}}

def rbox_simple(w, d, h, col):
    """an inside-out box (its faces looking in): the dark inside of the carton"""
    p = box(w / 2, d / 2, h / 2); p.F = p.F[:, ::-1]
    fy = p.V[p.F].mean(1)[:, 1]; p = Part(p.V, p.F[fy > -d / 2 + 1e-4]); p.C[:] = col; p.A[:] = 1; return p   # no front: we look in

def crumb(seed):
    """a crumb of breading: a lumpy golden-brown nub"""
    r = rng(seed); p = revolve([(0, 0), (0.22, 0.02), (0.26, 0.12), (0.18, 0.24), (0, 0.27)], 7, lambda TH, T, R_, Z: 1 + 0.25 * np.sin(TH * 3 + seed) * np.sin(T * 5))
    p.UV = None; p.C[:] = np.array([0.86, 0.58, 0.24]) * r.uniform(0.85, 1.1); return {"waxy": p}
def card_scrap(seed):
    """a scrap of torn green carton"""
    r = rng(seed); L = r.uniform(0.6, 1.1)
    def f(U, V): return np.stack([(U - .5) * L, V * L * .7, 0.08 * np.sin(U * 7 + seed)], -1)
    p = sheet(f, 3, 3, double=True); p.UV = None; p.C[:] = [0.16, 0.38, 0.18] if seed % 2 else [0.94, 0.52, 0.12]; return {"paper": p}

if __name__ == "__main__":
    import shutil
    shutil.copy(BOX_SRC, os.path.join(DD, "box_src.jpg")); build_tex(); print("tex ok")
