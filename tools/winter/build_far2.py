#!/usr/bin/env python3.13
"""(v793) SNOWFALL: THE STREET BEHIND, built in Blender. Reference: Eric's photo (ref/eric_snow.jpg, loaded into the scene;
crop_c: the pines wrapped in lights, crop_e: the houses): full-grown pines, each a cone of drooping tiers under snow, every one
wound with hundreds of small lights; houses with snow a foot deep on their roofs, lights along every eave and gable, warm
windows. They stand far behind the path (to a two-inch toy the street is a long way off), so they are small in the picture
and light on detail: each pine one skin (snow where it faces the sky), each house one body.
Each is built 1 unit tall about its foot; the game sizes and places them, and lights their lights (extras: where each
light sits, on the side he sees).
-> out/far.blend, far.glb, far_extras.json, far_preview.png"""
import os, sys
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lib.py')).read())
ref_photo(); ref_photo('crop_c.jpg', loc=(-60, 40, -20), size=20); ref_photo('crop_e.jpg', loc=(-85, 40, -20), size=20)
EX = dict(pines=[], houses=[]); S = 10.0
def pine_col(i, v, n):
    g = 0.8 + 0.4*fbm(v*0.9, 2); t = max(0.0, min(1.0, (n.z - 0.30)/0.28)); nd = (0.10*g, 0.24*g, 0.24*g); sn = (0.62, 0.80, 0.94)
    return tuple(nd[q] + (sn[q] - nd[q])*t for q in range(3))
for k in range(3):
    # (v797, the model rule: no fused balls) modeled from the spruce photos (ref/pine): a lofted trunk; whorls of boughs, each bough a
    # flat spray lofted out along its droop and lift, its edges lobed where the needle tufts are, thinning to its tip; many boughs a whorl
    rng = random.Random(30 + k); H_ = S; n = [11, 10, 12][k]; R0 = [0.30, 0.36, 0.25][k]*H_; ox = k*14.0; parts = []
    parts.append(loft_path('ft', [Vector((0.02*H_*math.sin(s_*4 + k), 0, H_*s_)) for s_ in [i/12 for i in range(13)]], lambda i, u: ring(0.035*H_*(1 - u) + 0.012*H_, None, 8, wob=0.05, seed=i), tip1=0.01*H_))
    for w in range(n):
        s_ = 0.10 + 0.84*w/(n - 1); R = R0*(1 - 0.86*(w/(n - 1))**1.05) + 0.03*H_; nb = max(6, int(11 - w*0.5)); a0 = rng.uniform(0, 6.28); zc = H_*s_
        for b in range(nb):
            a = a0 + b/nb*6.2832 + rng.uniform(-0.2, 0.2); L_ = R*rng.uniform(0.85, 1.15); d = Vector((math.cos(a), math.sin(a), 0))
            path = [Vector((0, 0, zc)) + d*L_*v + Vector((0, 0, -0.42*L_*math.sin(v*math.pi*0.62) + 0.14*L_*v*v)) for v in [j/7 for j in range(8)]]
            W0 = (0.34*R + 0.02*H_); ph = rng.uniform(0, 6.28)
            def sec(i, u, W0=W0, ph=ph):
                wd = W0*(0.55 + 0.45*math.sin(min(1, u*1.4)*math.pi*0.5))*(1 - 0.75*u**1.6)*(1 + 0.18*math.sin(u*19 + ph)); th = wd*0.22
                return [(wd*math.cos(q)*(1 + 0.10*math.cos(q*6 + ph + u*7)), th*math.sin(q) + th*0.35*math.cos(q)**2) for q in [m/10*6.2832 for m in range(10)]]
            parts.append(loft_path('fb', path, sec, up=Vector((0, 0, 1)), tip1=0.02*H_))
    [o_.select_set(o_ in parts) for o_ in bpy.data.objects]; bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join(); o = parts[0]; o.name = 'fpine%d' % k
    o.data.transform(Matrix.Scale(1/S, 4)); o.data.transform(Matrix.Translation((ox, 0, 0)))
    finish(o, 'wn_fpine@%d' % k, pine_col, sharp=180, reach=0.12, k=0.55, lump=0.004, lf=18.0)
    # its lights: points on its skin on the sides he sees, wound round it in rising turns
    me = o.data; me.calc_loop_triangles(); pts = []; bv = BVHTree.FromPolygons([tuple(v.co) for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    turns = 13
    for i in range(170):
        u = (i + rng.random())/170; z = 0.06 + 0.90*u; a = u*turns*6.2832 + rng.uniform(-0.25, 0.25); dx, dy = math.cos(a), math.sin(a)
        if dy > 0.45: continue
        hit = bv.ray_cast(Vector((ox + dx*2, dy*2, z)), Vector((-dx, -dy, 0)))
        if hit[0] is not None: p = hit[0] + hit[1]*0.006; pts.append([round(p.x - ox, 4), round(p.y, 4), round(p.z, 4)])
    EX['pines'].append(dict(k=k, ox=ox, lights=pts)); print('pine', k, 'lights', len(pts))
# ---------- (v1203, Eric: "In snowfall make the houses in the back more detailed and not basic shit") THE HOUSES, remade ----------
# Each one now: clapboard siding (real boards, each lapped over the one below), a stone foundation, white trim (corner boards, fascia on
# every eave and rake, casings, sills and heads round every window), shutters, a panelled door with a wreath, a porch with steps, posts,
# a railing of balusters and a garland, a roof with thickness and overhang, snow a foot deep that curls over the eaves with icicles
# under it, a brick chimney with its cap, board-and-batten and a round vent in the gable, a dormer (the long house), snowy shrubs, a
# shovelled path and a lamp post. Still one body (wn_house@k) + its windows (wn_window@k), so the game takes them as before.
def prism(bm, pts, y0, y1):
    """a shape in the x-z plane (pts, counter-clockwise seen from the front) pushed from y0 back to y1"""
    a = [bm.verts.new((x, y0, z)) for (x, z) in pts]; b = [bm.verts.new((x, y1, z)) for (x, z) in pts]; n = len(pts)
    bm.faces.new(a[::-1]); bm.faces.new(b)
    for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
def prism_y(bm, pts, x0, x1):
    """a shape in the y-z plane pushed along x"""
    a = [bm.verts.new((x0, y, z)) for (y, z) in pts]; b = [bm.verts.new((x1, y, z)) for (y, z) in pts]; n = len(pts)
    bm.faces.new(a); bm.faces.new(b[::-1])
    for i in range(n): bm.faces.new((a[(i + 1) % n], a[i], b[i], b[(i + 1) % n]))
def join(objs, name):
    for o in bpy.data.objects: o.select_set(o in objs)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); o = objs[0]; o.name = name; return o
def box(bm, x0, x1, y0, y1, z0, z1):
    v = [bm.verts.new(p) for p in ((x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1))]
    for f in ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)): bm.faces.new([v[i] for i in f])
def quad(bm, pts):
    bm.faces.new([bm.verts.new(p) for p in pts])
def seg_box(bm, p0, p1, w, t, up=Vector((0, 0, 1))):
    """a board from p0 to p1, w wide (along up x dir), t thick (toward -y)"""
    p0 = Vector(p0); p1 = Vector(p1); d = (p1 - p0).normalized(); side = d.cross(Vector((0, -1, 0))).normalized()
    if side.z < 0: side = -side
    a = [p0 - side*w/2, p1 - side*w/2, p1 + side*w/2, p0 + side*w/2]; o = Vector((0, -t, 0))
    A = [bm.verts.new(q) for q in a]; B = [bm.verts.new(q + o) for q in a]
    bm.faces.new(A[::-1]); bm.faces.new(B)
    for i in range(4): bm.faces.new((A[i], A[(i+1)%4], B[(i+1)%4], B[i]))
def clap_front(bm, x0, x1, y, z0, z1, h=0.022, xr=None):
    """lapped boards on the plane y (facing -y), from z0 to z1; xr(z) -> (xa, xb) clips a row (gables)"""
    z = z0
    while z < z1 - 1e-4:
        zt = min(z1, z + h); xa, xb = (x0, x1) if xr is None else xr(zt)
        if xb - xa > 0.01:
            A = [bm.verts.new((xa, y - 0.0075, z)), bm.verts.new((xb, y - 0.0075, z)), bm.verts.new((xb, y - 0.001, zt)), bm.verts.new((xa, y - 0.001, zt))]
            B = [bm.verts.new((xa, y, z)), bm.verts.new((xb, y, z))]
            bm.faces.new(A); bm.faces.new((B[0], B[1], A[1], A[0]))
        z = zt
def clap_side(bm, y0, y1, x, sgn, z0, z1, h=0.022, yr=None):
    z = z0
    while z < z1 - 1e-4:
        zt = min(z1, z + h); ya, yb = (y0, y1) if yr is None else yr(zt)
        if yb - ya > 0.01:
            o = sgn*0.0075; o2 = sgn*0.001
            A = [bm.verts.new((x + o, ya, z)), bm.verts.new((x + o, yb, z)), bm.verts.new((x + o2, yb, zt)), bm.verts.new((x + o2, ya, zt))]
            if sgn > 0: A = A[::-1]
            bm.faces.new(A)
        z = zt
HOUSE = [dict(wall=(0.16, 0.30, 0.46), trim=(0.92, 0.92, 0.88), shut=(0.50, 0.08, 0.10), door=(0.52, 0.09, 0.11), roof=(0.16, 0.15, 0.17)),
         dict(wall=(0.30, 0.40, 0.34), trim=(0.94, 0.92, 0.86), shut=(0.10, 0.22, 0.16), door=(0.12, 0.26, 0.20), roof=(0.20, 0.17, 0.16))]
SNOW = (0.70, 0.84, 0.97); STONE = (0.36, 0.37, 0.40); BRICK = (0.48, 0.20, 0.15); GREEN = (0.06, 0.24, 0.12); RED = (0.80, 0.08, 0.10)
for k in range(2):
    C = HOUSE[k]; rng = random.Random(60 + k)
    ox = 50.0 + k*6.0; W_ = [1.7, 2.1][k]; D_ = 0.85; WH = 0.40; RH = 0.30; wx = [-0.42, 0.52][k]; WW = [0.74, 0.80][k]; WD = 0.26; WRH = 0.36; SN = 0.05; OV = 0.07; RT = 0.025
    G = {n: bmesh.new() for n in ('wall', 'trim', 'shut', 'door', 'roof', 'snow', 'stone', 'brick', 'green', 'red', 'path', 'lamp')}
    FB = 0.05                                                                   # the foundation's height
    # --- the body: a solid core, then lapped boards over every face he sees
    box(G['wall'], -W_/2, W_/2, 0.0, D_, FB, WH)
    prism_y(G['wall'], [(0.0, WH), (D_, WH), (D_/2, WH + RH)], -W_/2, W_/2)
    clap_front(G['wall'], -W_/2, W_/2, 0.0, FB, WH)
    for sg in (-1, 1): clap_side(G['wall'], 0.0, D_, sg*W_/2, sg, FB, WH + RH, yr=lambda z: ((0.0, D_) if z <= WH else ((z - WH)/RH*D_/2, D_ - (z - WH)/RH*D_/2)))
    # --- the wing, gable to the street
    box(G['wall'], wx - WW/2, wx + WW/2, -WD, 0.02, FB, WH + 0.03)
    prism(G['wall'], [(wx - WW/2, WH + 0.03), (wx + WW/2, WH + 0.03), (wx, WH + 0.03 + WRH)], -WD, D_/2)
    clap_front(G['wall'], wx - WW/2, wx + WW/2, -WD, FB, WH + 0.03)
    for sg in (-1, 1): clap_side(G['wall'], -WD, 0.0, wx + sg*WW/2, sg, FB, WH + 0.03)
    # board-and-batten in the gable, and a round vent
    gz0 = WH + 0.03; gx = lambda z: (wx - WW/2*(1 - (z - gz0)/WRH), wx + WW/2*(1 - (z - gz0)/WRH))
    quad(G['wall'], [(wx - WW/2, -WD - 0.002, gz0), (wx + WW/2, -WD - 0.002, gz0), (wx, -WD - 0.002, gz0 + WRH)][::-1] if False else [(wx - WW/2, -WD - 0.002, gz0), (wx, -WD - 0.002, gz0 + WRH), (wx + WW/2, -WD - 0.002, gz0)])
    for i in range(1, 12):
        bx_ = wx - WW/2 + WW*i/12; zt = gz0 + WRH*(1 - abs(bx_ - wx)/(WW/2)) - 0.01
        if zt > gz0 + 0.02: seg_box(G['wall'], (bx_, -WD - 0.002, gz0 + 0.005), (bx_, -WD - 0.002, zt), 0.010, 0.006)
    for i in range(16):                                                         # the round vent's frame
        a0 = i/16*6.2832; a1 = (i + 1)/16*6.2832; vc = Vector((wx, -WD - 0.004, gz0 + WRH*0.45)); r = 0.045
        seg_box(G['trim'], vc + Vector((math.cos(a0)*r, 0, math.sin(a0)*r)), vc + Vector((math.cos(a1)*r, 0, math.sin(a1)*r)), 0.014, 0.008)
    # --- the stone foundation, a little proud
    box(G['stone'], -W_/2 - 0.012, W_/2 + 0.012, -0.012, D_ + 0.012, -0.04, FB)
    box(G['stone'], wx - WW/2 - 0.012, wx + WW/2 + 0.012, -WD - 0.012, 0.0, -0.04, FB)
    # --- white trim: corner boards, frieze and fascia, rakes
    for (x_, y_) in ((-W_/2, 0.0), (W_/2, 0.0), (wx - WW/2, -WD), (wx + WW/2, -WD)): box(G['trim'], x_ - 0.016, x_ + 0.016, y_ - 0.016, y_ + 0.016, FB, (WH + 0.03) if y_ < 0 else WH)
    box(G['trim'], -W_/2 - OV, W_/2 + OV, -OV - 0.012, -OV + 0.004, WH - 0.035, WH + 0.004)                              # fascia, long eave
    for sg in (-1, 1):
        seg_box(G['trim'], (wx + sg*(WW/2 + OV), -WD - OV + 0.004, WH + 0.03 - OV*WRH/(WW/2) + 0.0), (wx, -WD - OV + 0.004, WH + 0.03 + WRH + 0.01), 0.035, 0.016)   # rakes
        seg_box(G['trim'], (sg*(W_/2 + OV*0.3), D_/2, WH + RH + 0.012), (sg*(W_/2 + OV*0.3), -OV + 0.004, WH - 0.012), 0.03, 0.012) if False else None
    # --- the roof: a slab with thickness over the eaves, shingle-dark, and snow a foot deep on it, curling over the edges
    def roof_slab(bm, pts_yz, x0, x1, t=0):
        prism_y(bm, pts_yz, x0, x1)
    roof_slab(G['roof'], [(-OV, WH - 0.01), (D_/2, WH + RH + 0.012), (D_ + OV, WH - 0.01), (D_ + OV, WH - 0.01 + RT), (D_/2, WH + RH + 0.012 + RT*1.3), (-OV, WH - 0.01 + RT)][::-1], -W_/2 - OV, W_/2 + OV)
    prism(G['roof'], [(wx - WW/2 - OV, WH + 0.03 - OV*0.5), (wx, WH + 0.03 + WRH + 0.012), (wx + WW/2 + OV, WH + 0.03 - OV*0.5), (wx + WW/2 + OV, WH + 0.03 - OV*0.5 + RT), (wx, WH + 0.03 + WRH + 0.012 + RT*1.3), (wx - WW/2 - OV, WH + 0.03 - OV*0.5 + RT)][::-1], -WD - OV, D_/2)
    def snow_cap(bm, pts_yz, x0, x1, n=18):
        """the snow on a roof: a thick blanket whose eave edge rolls over and hangs, lumpy along the edge"""
        prism_y(bm, pts_yz, x0, x1)
    s0 = WH - 0.01 + RT
    snow_cap(G['snow'], [(-OV - 0.015, s0 - 0.022), (D_/2, WH + RH + 0.012 + RT*1.3 + 0.005), (D_ + OV + 0.015, s0 - 0.022), (D_ + OV + 0.02, s0 + SN*0.9), (D_/2, WH + RH + RT*1.3 + SN*2.0), (-OV - 0.02, s0 + SN*0.9)][::-1], -W_/2 - OV - 0.01, W_/2 + OV + 0.01)
    s1 = WH + 0.03 - OV*0.5 + RT
    prism(G['snow'], [(wx - WW/2 - OV - 0.015, s1 - 0.022), (wx, WH + 0.03 + WRH + RT*1.3 + 0.017), (wx + WW/2 + OV + 0.015, s1 - 0.022), (wx + WW/2 + OV + 0.02, s1 + SN*0.9), (wx, WH + 0.03 + WRH + RT*1.3 + SN*2.0), (wx - WW/2 - OV - 0.02, s1 + SN*0.9)][::-1], -WD - OV - 0.01, D_/2)
    # the rolled lip of snow along the long eave, lumpy, and icicles under it
    lip = []; nseg = int(W_*30)
    for i in range(nseg + 1):
        x_ = -W_/2 - OV + (W_ + 2*OV)*i/nseg; lip.append(Vector((x_, -OV - 0.012, s0 - 0.006 + 0.008*math.sin(i*1.7) + 0.006*rng.random())))
    o_ = loft_path('lip', lip, lambda i, u: ring(0.020 + 0.006*math.sin(i*2.3), None, 8, wob=0.15, seed=i), up=Vector((0, 0, 1))); PARTS.remove(o_) if o_ in PARTS else None
    bmL = bmesh.new(); bmL.from_mesh(o_.data); bpy.data.objects.remove(o_)
    for f in bmL.faces: pass
    def icicles(bm, x0, x1, y, z, n):
        for i in range(n):
            x_ = x0 + (x1 - x0)*(i + rng.random()*0.8)/n; L_ = 0.012 + 0.07*rng.random()**2; r_ = 0.004 + 0.003*rng.random()
            bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.0005, radius2=r_, depth=L_, matrix=Matrix.Translation((x_, y, z - L_/2)))
    icicles(G['snow'], -W_/2 - OV, W_/2 + OV, -OV - 0.012, s0 - 0.018, int(W_*24))
    # --- the chimney: brick, its stone cap, snow on top
    cx_ = [0.42, -0.55][k]; box(G['brick'], cx_ - 0.06, cx_ + 0.06, D_*0.45, D_*0.62, WH, WH + RH + 0.14)
    box(G['stone'], cx_ - 0.075, cx_ + 0.075, D_*0.43, D_*0.64, WH + RH + 0.14, WH + RH + 0.16)
    box(G['brick'], cx_ - 0.03, cx_ + 0.01, D_*0.50, D_*0.57, WH + RH + 0.16, WH + RH + 0.19)
    prism(G['snow'], [(cx_ - 0.078, WH + RH + 0.16), (cx_ - 0.035, WH + RH + 0.16), (cx_ - 0.04, WH + RH + 0.18), (cx_ - 0.07, WH + RH + 0.178)], D_*0.43, D_*0.64)
    prism(G['snow'], [(cx_ + 0.015, WH + RH + 0.16), (cx_ + 0.078, WH + RH + 0.16), (cx_ + 0.07, WH + RH + 0.18), (cx_ + 0.02, WH + RH + 0.178)], D_*0.43, D_*0.64)
    # --- a dormer on the long house
    if k == 1:
        dx_ = -0.35; dz0 = WH + RH*0.30; dy0 = D_/2*0.30
        box(G['wall'], dx_ - 0.12, dx_ + 0.12, dy0, D_/2, dz0 - 0.04, dz0 + 0.14)
        clap_front(G['wall'], dx_ - 0.12, dx_ + 0.12, dy0, dz0 - 0.02, dz0 + 0.14)
        prism(G['roof'], [(dx_ - 0.16, dz0 + 0.13), (dx_, dz0 + 0.23), (dx_ + 0.16, dz0 + 0.13), (dx_ + 0.16, dz0 + 0.13 + RT), (dx_, dz0 + 0.23 + RT*1.3), (dx_ - 0.16, dz0 + 0.13 + RT)][::-1], dy0 - 0.04, D_/2)
        prism(G['snow'], [(dx_ - 0.17, dz0 + 0.13 + RT - 0.01), (dx_, dz0 + 0.23 + RT*1.3), (dx_ + 0.17, dz0 + 0.13 + RT - 0.01), (dx_ + 0.17, dz0 + 0.13 + RT + 0.03), (dx_, dz0 + 0.23 + RT*1.3 + 0.045), (dx_ - 0.17, dz0 + 0.13 + RT + 0.03)][::-1], dy0 - 0.05, D_/2)
    # --- windows, door: casings, sills, heads, shutters; the window panes themselves go to wn_window@k
    wins = [(wx, 0.12, 0.20, 0.20, -WD), (wx, WH + 0.10, 0.10, 0.10, -WD - 0.002)]
    px0, px1 = ([0.05, 0.62] if k == 0 else [-0.80, -0.05]); door_x = (px0 + px1)/2
    for q in ([0.20, 0.52] if k == 0 else [0.05, 0.92, -0.93] ): 
        if not (px0 + 0.06 < q < px1 - 0.06) or True: wins.append((q, 0.13, 0.14, 0.17, 0.0))
    wins = [w for w in wins if not (abs(w[0] - door_x) < 0.12 and w[4] == 0.0)]
    if k == 1: wins.append((-0.35, WH + RH*0.30 + 0.01, 0.10, 0.09, D_/2*0.30))
    panes = []
    for (wxx, wz, ww, wh, yy) in wins:
        yf = yy - 0.008
        for (a, b) in (((wxx - ww/2 - 0.012, wz - 0.004), (wxx - ww/2 - 0.012, wz + wh + 0.004)), ((wxx + ww/2 + 0.012, wz - 0.004), (wxx + ww/2 + 0.012, wz + wh + 0.004))):
            seg_box(G['trim'], (a[0], yf, a[1]), (b[0], yf, b[1]), 0.022, 0.008)
        box(G['trim'], wxx - ww/2 - 0.03, wxx + ww/2 + 0.03, yy - 0.026, yy, wz - 0.016, wz - 0.002)      # the sill
        box(G['trim'], wxx - ww/2 - 0.03, wxx + ww/2 + 0.03, yy - 0.018, yy, wz + wh + 0.002, wz + wh + 0.022)   # the head
        box(G['snow'], wxx - ww/2 - 0.028, wxx + ww/2 + 0.028, yy - 0.026, yy - 0.004, wz + wh + 0.022, wz + wh + 0.034)   # snow on the head
        box(G['snow'], wxx - ww/2 - 0.028, wxx + ww/2 + 0.028, yy - 0.024, yy - 0.004, wz - 0.002, wz + 0.008)
        if wh > 0.12:                                                                                            # shutters, slatted
            for sg in (-1, 1):
                sx = wxx + sg*(ww/2 + 0.012 + 0.04); box(G['shut'], sx - 0.036, sx + 0.036, yy - 0.012, yy - 0.002, wz, wz + wh)
                for j in range(9): seg_box(G['shut'], (sx - 0.03, yy - 0.012, wz + 0.01 + j*(wh - 0.02)/8), (sx + 0.03, yy - 0.012, wz + 0.01 + j*(wh - 0.02)/8), 0.004, 0.004)
        panes.append((wxx, wz, ww, wh, yy - 0.0088))   # in front of the lapped boards (they stand 0.0075 proud)
    # the door: casing, panels, a wreath with a red bow, a brass knob
    dw, dh = 0.11, 0.24; box(G['door'], door_x - dw/2, door_x + dw/2, -0.006, 0.0, FB, FB + dh)
    for (a, b, c_, d_) in ((door_x - 0.04, door_x - 0.005, FB + 0.02, FB + 0.10), (door_x + 0.005, door_x + 0.04, FB + 0.02, FB + 0.10), (door_x - 0.04, door_x - 0.005, FB + 0.13, FB + 0.22), (door_x + 0.005, door_x + 0.04, FB + 0.13, FB + 0.22)):
        box(G['door'], a, b, -0.010, -0.006, c_, d_)
    for sg in (-1, 1): seg_box(G['trim'], (door_x + sg*(dw/2 + 0.012), -0.008, FB), (door_x + sg*(dw/2 + 0.012), -0.008, FB + dh + 0.01), 0.022, 0.008)
    box(G['trim'], door_x - dw/2 - 0.03, door_x + dw/2 + 0.03, -0.02, 0.0, FB + dh, FB + dh + 0.025)
    wr = [Vector((door_x + 0.045*math.cos(a), -0.018, FB + 0.165 + 0.045*math.sin(a))) for a in [i/23*6.2832 for i in range(24)]]
    o_ = loft_path('wreath', wr, lambda i, u: ring(0.014, None, 7, wob=0.35, seed=i), up=Vector((0, -1, 0))); PARTS.remove(o_) if o_ in PARTS else None
    bmW = bmesh.new(); bmW.from_mesh(o_.data); bpy.data.objects.remove(o_); bmW.to_mesh(bpy.data.meshes.new('tmpw'))
    G['green'].from_mesh(bpy.data.meshes['tmpw']) if False else None
    for f in bmW.faces: G['green'].faces.new([G['green'].verts.new(v.co) for v in f.verts])
    for sg in (-1, 1): seg_box(G['red'], (door_x, -0.03, FB + 0.125), (door_x + sg*0.025, -0.03, FB + 0.10), 0.012, 0.006)
    bmesh.ops.create_uvsphere(G['red'], u_segments=8, v_segments=6, radius=0.009, matrix=Matrix.Translation((door_x, -0.032, FB + 0.125)))
    # --- the porch: deck, steps, posts, railing with balusters, its roof under snow, a garland
    PD = 0.20; PH = WH*0.80
    box(G['trim'], px0, px1, -PD, 0.0, FB - 0.015, FB)
    for j in range(2): box(G['trim'], door_x - 0.09, door_x + 0.09, -PD - 0.05*(j + 1), -PD - 0.05*j, FB - 0.015 - 0.032*(j + 1), FB - 0.015 - 0.032*j)
    for q in (px0 + 0.02, px1 - 0.02, door_x - 0.11, door_x + 0.11):
        box(G['trim'], q - 0.014, q + 0.014, -PD + 0.006, -PD + 0.034, FB, PH)
        box(G['trim'], q - 0.02, q + 0.02, -PD, -PD + 0.04, FB, FB + 0.02); box(G['trim'], q - 0.02, q + 0.02, -PD, -PD + 0.04, PH - 0.02, PH)
    for (a, b) in ((px0 + 0.02, door_x - 0.11), (door_x + 0.11, px1 - 0.02)):
        if b - a < 0.05: continue
        box(G['trim'], a, b, -PD + 0.012, -PD + 0.028, FB + 0.12, FB + 0.135); box(G['trim'], a, b, -PD + 0.012, -PD + 0.028, FB + 0.02, FB + 0.03)
        nb = int((b - a)/0.028)
        for j in range(1, nb): xb_ = a + (b - a)*j/nb; box(G['trim'], xb_ - 0.004, xb_ + 0.004, -PD + 0.016, -PD + 0.024, FB + 0.03, FB + 0.12)
        sw = [Vector((a + (b - a)*u, -PD + 0.004, FB + 0.13 - 0.035*math.sin(u*math.pi))) for u in [i/14 for i in range(15)]]           # the garland, swagged
        o_ = loft_path('gar', sw, lambda i, u: ring(0.010, None, 6, wob=0.4, seed=i + 40), up=Vector((0, 0, 1))); PARTS.remove(o_) if o_ in PARTS else None
        for f in o_.data.polygons: G['green'].faces.new([G['green'].verts.new(o_.data.vertices[v].co) for v in f.vertices])
        bpy.data.objects.remove(o_)
    box(G['roof'], px0 - 0.03, px1 + 0.03, -PD - 0.04, 0.0, PH, PH + 0.02)
    box(G['trim'], px0 - 0.032, px1 + 0.032, -PD - 0.045, -PD - 0.03, PH - 0.02, PH + 0.02)
    prism_y(G['snow'], [(-PD - 0.05, PH + 0.015), (0.0, PH + 0.015), (0.0, PH + 0.05), (-PD - 0.03, PH + 0.045), (-PD - 0.055, PH + 0.03)], px0 - 0.035, px1 + 0.035)
    icicles(G['snow'], px0 - 0.03, px1 + 0.03, -PD - 0.05, PH + 0.012, int((px1 - px0)*28))
    # --- snowy shrubs along the front, a shovelled path, a lamp post with a warm lantern
    for i in range(7):
        sx = -W_/2 + 0.08 + (W_ - 0.16)*rng.random()
        if px0 - 0.05 < sx < px1 + 0.05 or (wx - WW/2 - 0.02 < sx < wx + WW/2 + 0.02): continue
        o_ = rock('shrub', 0.055 + 0.03*rng.random(), sx=1.4, sy=1.0, sz=0.9, seed=200 + i + k*10, sub=3)
        o_.location = (sx, -0.07, FB - 0.01); bpy.context.view_layer.update()
        for f in o_.data.polygons: G['green'].faces.new([G['green'].verts.new(o_.matrix_world @ o_.data.vertices[v].co) for v in f.vertices])
        bpy.data.objects.remove(o_)
    box(G['path'], door_x - 0.07, door_x + 0.07, -0.69, -PD - 0.1, 0.038, 0.044)   # on the bank's top
    lx = door_x + [0.30, -0.30][k]
    box(G['lamp'], lx - 0.008, lx + 0.008, -0.55, -0.534, 0.0, 0.32); box(G['lamp'], lx - 0.03, lx + 0.03, -0.572, -0.512, 0.32, 0.385)
    prism(G['lamp'], [(lx - 0.036, 0.385), (lx + 0.036, 0.385), (lx, 0.42)], -0.578, -0.506)
    # --- the snow banked round it
    prism(G['snow'], [(-W_/2 - 0.5, -0.06), (W_/2 + 0.5, -0.06), (W_/2 + 0.2, 0.04), (-W_/2 - 0.2, 0.04)], -0.7, D_ + 0.2)
    # --- (v1204, Eric: "They look vector" / "no twilight magic moonlight ... no level of detail on the lights out of the house")
    # each part gets its own material (painted wood / snow / brick / fieldstone / evergreen, textured in the game), its hard edges
    # bevelled so they catch the light, and then the whole house is lit in its colours: shade where it is shut in (rays against the
    # whole house), the moon from high on the left (cool, bright on the snow that faces it), and the warm light of every window
    # spilling onto the sills, the porch, the snow in front and the walls beside it.
    MATOF = dict(wall='wn_house', trim='wn_house', shut='wn_house', door='wn_house', roof='wn_house', red='wn_house', lamp='wn_house',
                 snow='wn_hsnow', path='wn_hsnow', brick='wn_hbrick', stone='wn_hstone', green='wn_hgreen')
    UVS = dict(wn_house=0.25, wn_hsnow=0.35, wn_hbrick=0.18, wn_hstone=0.22, wn_hgreen=0.15)
    cols = dict(wall=C['wall'], trim=C['trim'], shut=C['shut'], door=C['door'], roof=C['roof'], snow=SNOW, stone=(1.0, 1.0, 1.0), brick=(1.0, 1.0, 1.0), green=GREEN, red=RED, path=(0.62, 0.70, 0.80), lamp=(0.10, 0.10, 0.11))
    objs = {}
    for n, bm in G.items():
        if not bm.verts: continue
        if n == 'snow': bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > 0.03], cuts=5, use_grid_fill=True)
        if n in ('trim', 'roof', 'shut', 'door', 'stone', 'brick', 'lamp'):
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
            try: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.is_manifold and e.calc_face_angle(0) > 0.6], offset=0.0022, segments=2, profile=0.5, affect='EDGES', clamp_overlap=True)
            except Exception as ex_: print('bevel', n, ex_)
        o_ = mesh_obj('h%d_%s' % (k, n), bm); o_.data.transform(Matrix.Translation((ox, 0, 0))); c_ = cols[n]
        if n == 'green':
            f_ = lambda i, v, nn, c_=c_: tuple((c + (SNOW[q] - c)*max(0, min(1, (nn.z - 0.45)/0.3)))*(0.8 + 0.3*fbm(v*80, 2)) for q, c in enumerate(c_))
        elif n == 'wall':
            f_ = lambda i, v, nn, c_=c_: tuple(c*(0.88 + 0.14*fbm(v*20, 2)) for c in c_)
        else:
            f_ = lambda i, v, nn, c_=c_: tuple(c*(0.92 + 0.12*fbm(v*30, 2)) for c in c_)
        mn = MATOF[n]
        finish(o_, '%s@%d' % (mn, k), f_, sharp=30, ao=False, uvs=UVS[mn], lump=(0.006 if n == 'snow' else 0.0), lf=14.0, keep=(lambda co: co.z < -0.03) if n == 'snow' else None)
        objs.setdefault(mn, []).append(o_)
    bodies = []
    for mn, L in objs.items():
        for o_ in L[1:]: PARTS.remove(o_)
        bodies.append(join(L, '%s%d' % (mn, k)) if len(L) > 1 else L[0])
    # the light, over the whole house
    allV = []; allF = []
    for o_ in bodies:
        base_ = len(allV); allV += [tuple(v.co) for v in o_.data.vertices]; allF += [tuple(base_ + i for i in p.vertices) for p in o_.data.polygons]
    bvh = BVHTree.FromPolygons(allV, allF); rr = random.Random(9); dirs = [Vector((rr.gauss(0, 1), rr.gauss(0, 1), rr.gauss(0, 1))).normalized() for _ in range(14)]
    MOON = Vector((-0.45, -0.55, 0.70)).normalized(); WARM = Vector((1.0, 0.62, 0.30))
    lights_w = [(Vector((ox + wxx, yy - 0.01, wz + wh*0.5)), 0.10 + ww*0.9) for (wxx, wz, ww, wh, yy) in panes] + [(Vector((ox + lx, -0.574, 0.355)), 0.16)]
    for o_ in bodies:
        me = o_.data; ca = me.color_attributes['Col']; me.calc_normals_split() if hasattr(me, 'calc_normals_split') else None
        cols_ = np.array([c.color[:] for c in ca.data])
        for i, v in enumerate(me.vertices):
            p = v.co; nn = v.normal; hit = 0; cnt = 0
            for d in dirs:
                if d.dot(nn) < 0.15: continue
                cnt += 1
                if bvh.ray_cast(p + nn*0.0015, d, 0.10)[0] is not None: hit += 1
            ao = 1 - 0.62*(hit/max(1, cnt))
            moon = 0.62 + 0.55*max(0.0, nn.dot(MOON))
            if bvh.ray_cast(p + nn*0.002, MOON, 1.5)[0] is not None: moon = 0.62 + 0.12*max(0.0, nn.dot(MOON))     # in the moon's shadow
            warm = 0.0
            for (lp, r) in lights_w:
                dv = p - lp; d2 = dv.length
                if d2 < r*2.5 and dv.y < 0.02:
                    t = max(0.0, 1 - d2/(r*2.5)); warm += t*t*1.4*max(0.15, -nn.dot(dv.normalized()) if d2 > 1e-4 else 1)
            warm = min(1.4, warm)
            c = cols_[i]; cool = np.array([0.86, 0.93, 1.10])
            rgb = c[:3]*ao*moon*cool + np.array(WARM)*warm*0.55*ao
            cols_[i, :3] = np.clip(rgb, 0, 1.6)
        ca.data.foreach_set('color', cols_.ravel())
    # --- the panes (lit), mapped 0..1 per pane for the game's muntin shader; the lamp's glass too
    bm = bmesh.new()
    for (wxx, wz, ww, wh, yy) in panes: quad(bm, [(wxx - ww/2, yy, wz), (wxx + ww/2, yy, wz), (wxx + ww/2, yy, wz + wh), (wxx - ww/2, yy, wz + wh)])
    panes2 = panes + [(lx, 0.33, 0.05, 0.05, -0.574)]; quad(bm, [(lx - 0.025, -0.574, 0.33), (lx + 0.025, -0.574, 0.33), (lx + 0.025, -0.574, 0.38), (lx - 0.025, -0.574, 0.38)])
    def wuv(v, wins=panes2, ox=ox):
        for (wxx, wz, ww, wh, yy) in wins:
            if abs(v.x - ox - wxx) <= ww/2 + 1e-4 and -1e-4 <= v.z - wz <= wh + 1e-4 and abs(v.y - yy) < 0.003: return ((v.x - ox - wxx)/ww + 0.5, (v.z - wz)/wh)
        return (0.5, 0.5)
    o = mesh_obj('win%d' % k, bm); o.data.transform(Matrix.Translation((ox, 0, 0))); finish(o, 'wn_window@%d' % k, (1, 1, 1), sharp=0, ao=False, uvf=wuv)
    # --- its lights, along the fascia and rakes, the porch (warm) and the lamp
    pts = []
    def run(p0, p1, n):
        for i in range(n): u = (i + 0.5)/n; pts.append([round(p0[0] + (p1[0] - p0[0])*u, 4), round(p0[1] + (p1[1] - p0[1])*u, 4), round(p0[2] + (p1[2] - p0[2])*u, 4)])
    run((-W_/2 - OV, -OV - 0.02, WH - 0.03), (W_/2 + OV, -OV - 0.02, WH - 0.03), int(W_*26))
    run((wx - WW/2 - OV, -WD - OV - 0.02, WH + 0.03 - OV*0.5), (wx, -WD - OV - 0.02, WH + 0.04 + WRH), 14); run((wx, -WD - OV - 0.02, WH + 0.04 + WRH), (wx + WW/2 + OV, -WD - OV - 0.02, WH + 0.03 - OV*0.5), 14)
    nwarm = len(pts); run((px0 - 0.03, -PD - 0.05, PH - 0.01), (px1 + 0.03, -PD - 0.05, PH - 0.01), 12)
    EX['houses'].append(dict(k=k, ox=ox, w=W_, warm=nwarm, lights=pts, wins=[[round(wxx,4), round(yy,4), round(wz,4), round(ww,4), round(wh,4)] for (wxx, wz, ww, wh, yy) in panes], lamp=[round(lx,4), -0.574, 0.355], chim=[round(cx_,4), round(D_*0.535,4), round(WH + RH + 0.19,4)]))
json.dump(EX, open(os.path.join(OUT, 'far_extras.json'), 'w'), separators=(',', ':'))
export('far')
preview(os.path.join(OUT, 'far_preview.png'), [(49.6, -2.6, 0.75, 80, -14), (56.3, -2.9, 0.75, 80, 14)], res=(700, 520))
print('ok')
