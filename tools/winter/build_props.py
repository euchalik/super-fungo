#!/usr/bin/env python3.13
"""(v793) SNOWFALL: THE THINGS IN THE SNOW, built in Blender. Reference: Eric's photo (ref/eric_snow.jpg, loaded into the scene,
with its crops: crop_a the fence and its bulbs, crop_c the mailbox, crop_e the houses and the little snowman).
In place in the level:
- THE FENCE: split-rail, dark weathered timber, a thick round cap of snow on every post and a pillow along every rail. The
  rails are the ledges: the snow on each is packed flat exactly along its tiles. A fat cord swags under each rail with the
  big bulbs hanging from it.
- THE BOULDERS frozen into the pond, snow on their flat tops (the ledges).
- THE MAILBOX, behind the path by the start: a tunnel-top box on a post, its flag up, a deep cap of snow.
Each about its own origin (the game puts them where they go):
- BULB: the photo's big faceted bulb, glass on a socket, hanging from its top.
- SNOWMAN: three balls of rolled snow; his head apart (it turns to watch) with his hat, coal eyes and carrot; scarf, mittens.
- SLED: a wooden sled on two runners that curl up in front; the deck's top is where he stands.
- FLOES: three slabs of ice for the creek, snow on their flat tops.
- PILES: two heaps of shoveled snow.
- STAR: for the top of the last tree.
-> out/props.blend, props.glb, props_extras.json, props_preview.png"""
import os, sys
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lib.py')).read())
ref_photo(); ref_photo('crop_a.jpg', loc=(-60, 40, -20), size=20); ref_photo('crop_c.jpg', loc=(-85, 40, -20), size=20)
for k_, n_ in enumerate(('ph/n04604644_worm_fence.jpg', 'ph/n03710193_mailbox.jpg', 'ph/n03218198_dogsled.jpg', 'ph/n02860847_bobsled.jpg', 'crop_e.jpg')): ref_photo(n_, loc=(-140 - 26*k_, 40, -20), size=20)   # split-rail fence, mailbox, sleds, the photo's snowman
BARK = os.path.join(HERE, '..', '..', 'orbit', 'out', 'tx_bark.jpg'); ROCK = os.path.join(HERE, '..', '..', 'orbit', 'out', 'tx_boulder.jpg')
EX = dict(bulbs=[], at={})
def snow_col(i, v, n):
    t = max(0.0, n.z)**1.3; g = 0.93 + 0.07*fbm(v*1.6, 2); lo = (0.60, 0.77, 0.98); hi = (0.97, 0.99, 1.0); return tuple((lo[q] + (hi[q] - lo[q])*t)*g for q in range(3))
def snow_fin(o, name, sharp=80): return finish(o, name, snow_col, uvs=5.0, lump=0.02, lf=3.0, sharp=sharp, ao=False, uvf=lambda v: (v.x/5.0, v.y/5.0))
def flat(v): return lambda i, co, n: tuple(c*(0.86 + 0.20*fbm(co*2.0, 2)) for c in v)
def pad(name, xa, xb, y0, y1, zt, th=0.5, mname='wn_pad', seed=1):
    """packed snow whose top IS the ledge (flat at zt) along the tiles, rolling over at its ends and its front and back (v797: no
    squared ends: it rounds down past the tiles' ends, as the large pines' snow does, within the platform rule)"""
    rng = random.Random(seed); sb = []; yc = (y0 + y1)/2; ry = (y1 - y0)/2; nb_ = int(math.ceil((xb - xa - 0.3)/0.32))
    for i in range(nb_ + 1):
        sb.append(((xa + 0.15 + (xb - xa - 0.3)*i/nb_, yc + rng.uniform(-0.05, 0.05), zt - th*0.42), 1.0, (0.36, ry*1.10*rng.uniform(0.98, 1.05), th)))
    o = fuse(sb, 0.06, smooth=2, tris=int(500 + 160*(xb - xa)), name=name)
    for v in o.data.vertices:
        dx = max(xa - v.co.x, v.co.x - xb, 0.0); dy = max((y0 + 0.25) - v.co.y, v.co.y - (y1 - 0.25), 0.0)
        allow = zt - 0.25*(dx/0.15)**2 - 0.6*dy**1.3
        if v.co.z > allow or (dx == 0 and dy == 0 and v.co.z > zt - 0.10 and v.normal.z > 0.5): v.co.z = allow
    return finish(o, mname, snow_col, uvs=5.0, sharp=80, ao=False, uvf=lambda v: (v.x/5.0, v.y/5.0))
def timber(name, p0, p1, w, d, seed=0, tris=500, mname='wn_wood', split=None):
    """(v797) a length of weathered timber, modeled: a split rail is a wedge as it came off the log (one face the bark side, rounded;
    two faces split flat), a post a worn square; lofted along its length with a bow, a twist, grain and checks (cracks) opened in it"""
    P0, P1 = Vector(p0), Vector(p1); vert = abs((P1 - P0).normalized().z) > 0.9; rr = random.Random(seed)
    if split if split is not None else not vert:
        sec = [(-w*0.50, -d*0.48), (w*0.42, -d*0.50), (w*0.52, -d*0.05)] + [(w*0.50*math.cos(a), d*0.50*math.sin(a)*0.98) for a in [0.25 + k*0.22 for k in range(12)]]
        sec = rounded(sec, r=min(w, d)*0.08, seg=1)
    else:
        sec = rounded([(-w/2, -d/2), (w/2, -d/2), (w/2, d/2), (-w/2, d/2)], r=min(w, d)*0.14, seg=2)
    o = board(name, P0, P1, sec, seed=seed, check=3)
    ax = (P1 - P0).normalized()
    return finish(o, mname, lambda i, v, n: tuple(c*(0.70 + 0.5*fbm(v*1.2, 3)) for c in (0.62, 0.56, 0.52)), img=BARK, sharp=48, uvf=lambda v: ((v - P0).dot(ax)/2.4, (v.x + v.y + v.z - (v - P0).dot(ax)*(ax.x + ax.y + ax.z))/1.2))
# ================= (v797, Eric: "make the gloves something that is actually modeled on blender") A KNITTED MITTEN =================
# From the mitten photo (ref/ph/n03775071_mitten.jpg, in the scene): a flat knitted hand with a rounded top, the thumb set out from
# its side partway up, a long ribbed cuff. Built as a loft of cross-sections up its length (each a flattened round, as a mitten
# lies), the thumb lofted the same way along its own curve, the two joined into one surface (remeshed fine, then smoothed), ribs
# cut into the cuff, a white band knitted in at the top of the cuff, the knit itself in the picture it wears (tx_knit.jpg).
ref_photo('ph/n03775071_mitten.jpg', loc=(-115, 40, -20), size=20)
def loft(prof, n=28, cx=0.0, axis=None):
    """prof: [(z, w, t, rib)] -> rings (superellipse cross-sections) up z, closed at both ends"""
    bm = bmesh.new(); rings = []
    for (z, w, t, rib) in prof:
        r = []
        for k in range(n):
            a = k/n*6.2832; c, s_ = math.cos(a), math.sin(a); e = 2.6
            x = w/2*math.copysign(abs(c)**(2/e), c); y = t/2*math.copysign(abs(s_)**(2/e), s_)
            k_ = 1 + rib*math.cos(a*24)
            r.append(bm.verts.new((cx + x*k_, y*k_, z)))
        rings.append(r)
    for A, B in zip(rings, rings[1:]):
        for k in range(n): bm.faces.new((A[k], A[(k + 1) % n], B[(k + 1) % n], B[k]))
    for R, top in ((rings[0], False), (rings[-1], True)):
        c = bm.verts.new((sum(v.co.x for v in R)/n, sum(v.co.y for v in R)/n, R[0].co.z + (0.004 if top else -0.004)))
        for k in range(n): bm.faces.new((R[k], R[(k + 1) % n], c) if top else (R[(k + 1) % n], R[k], c))
    return bm
def mitten_obj(name, L, mname):
    prof = []
    for i in range(61):
        z = i/60
        if z < 0.34: w, t, rib = 0.43 - 0.03*z/0.34, 0.31 - 0.03*z/0.34, 0.035          # the cuff, ribbed
        elif z < 0.40: u = (z - 0.34)/0.06; w, t, rib = 0.40 - 0.01*u, 0.28 - 0.01*u, 0.035*(1 - u)   # the wrist
        elif z < 0.86: u = (z - 0.40)/0.46; w, t, rib = 0.39 + 0.15*math.sin(u*math.pi*0.62), 0.27 + 0.05*math.sin(u*math.pi*0.7), 0.0
        else: u = (z - 0.86)/0.14; k = math.sqrt(max(0.0, 1 - u*u)); w, t, rib = (0.39 + 0.15*math.sin(math.pi*0.62))*max(0.03, k), (0.27 + 0.05*math.sin(math.pi*0.7))*max(0.03, k), 0.0
        prof.append((z, w, t, rib))
    bm = loft(prof); hand = mesh_obj(name + '_hand', bm)
    # the thumb: lofted along its own curve out of the side of the palm and up
    tb = bmesh.new(); base = Vector((0.19, 0.0, 0.44)); d0 = Vector((0.80, 0.0, 0.60)).normalized(); d1 = Vector((0.30, -0.05, 0.95)).normalized(); n = 18; rings = []
    for i in range(15):
        u = i/14; d = d0.lerp(d1, u).normalized(); p = base + (d0*0.10*u + d1*0.24*u) + d0*0.02
        sd = d.cross(Vector((0, 1, 0))).normalized(); up = sd.cross(d).normalized(); k = 1.0 if u < 0.72 else math.sqrt(max(0.0, 1 - ((u - 0.72)/0.28)**2))
        rw, rt = 0.075*max(0.12, k), 0.060*max(0.12, k)
        rings.append([tb.verts.new(p + sd*rw*math.cos(a) + up*rt*math.sin(a)) for a in [q/n*6.2832 for q in range(n)]])
    for A, B in zip(rings, rings[1:]):
        for k in range(n): tb.faces.new((A[k], A[(k + 1) % n], B[(k + 1) % n], B[k]))
    tb.faces.new(rings[0][::-1]); tip = tb.verts.new(sum((v.co for v in rings[-1]), Vector())/n + d1*0.01)
    for k in range(n): tb.faces.new((rings[-1][k], rings[-1][(k + 1) % n], tip))
    thumb = mesh_obj(name + '_thumb', tb)
    for o_ in (hand, thumb): o_.data.transform(Matrix.Scale(L, 4))
    # one surface: the thumb grown out of the palm
    for o_ in bpy.data.objects: o_.select_set(o_ in (hand, thumb))
    bpy.context.view_layer.objects.active = hand; bpy.ops.object.join(); o = hand
    m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = 0.011*L; bpy.ops.object.modifier_apply(modifier='r')
    m = o.modifiers.new('s', 'SMOOTH'); m.iterations = 3; m.factor = 0.5; bpy.ops.object.modifier_apply(modifier='s')
    vg = o.vertex_groups.new(name='tip'); vg.add([v.index for v in o.data.vertices if v.co.z/L > 0.86], 1.0, 'REPLACE')     # the rounded top: smoothed more, no pucker where the rings closed
    m = o.modifiers.new('st', 'SMOOTH'); m.iterations = 14; m.factor = 0.7; m.vertex_group = 'tip'; bpy.ops.object.modifier_apply(modifier='st')
    for v in o.data.vertices:                                                         # the cuff's ribs: knit two, purl two, all the way round
        z = v.co.z/L
        if z < 0.345:
            a_ = math.atan2(v.co.x, v.co.y); k = min(1.0, (0.345 - z)/0.02)*min(1.0, z/0.02 + 0.3)
            v.co += v.normal*(0.016*L*math.cos(a_*26)*k)
    o.data.update()
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1.0, 12000/max(1, len(o.data.polygons))); bpy.ops.object.modifier_apply(modifier='d')
    m = o.modifiers.new('t', 'TRIANGULATE'); bpy.ops.object.modifier_apply(modifier='t'); o.select_set(False); o.name = name
    def col(i, v, n_):
        z = v.z/L
        b = max(0.0, min(1.0, (z - 0.262)/0.012))*max(0.0, min(1.0, (0.335 - z)/0.012))    # the white band knitted in at the top of the cuff
        r = (0.62, 0.09, 0.14) if z < 0.34 else (0.80, 0.12, 0.18)
        return tuple(r[q] + ((0.94, 0.93, 0.90)[q] - r[q])*b for q in range(3))
    finish(o, mname, col, sharp=0, ao=False, uvf=lambda v: (v.x/L*3.0 + (0.5 if v.y < 0 else 0.0), v.z/L*2.2))     # the stitches run up its length on both faces, as knitting does
    return o
def orient(o, at, d, up, along=0.5, unit=False):
    """lay a mitten (built up +z from its cuff) along d with the back of the hand toward up; its point along*length lands at 'at'"""
    zs = [v.co.z for v in o.data.vertices]; Lz = max(zs); d = d.normalized(); Y = (up - d*up.dot(d)).normalized(); X = Y.cross(d)
    R = Matrix(((X.x, Y.x, d.x, 0), (X.y, Y.y, d.y, 0), (X.z, Y.z, d.z, 0), (0, 0, 0, 1)))
    o.data.transform(Matrix.Translation(at) @ R @ Matrix.Translation((0, 0, -Lz*along)))
# ================= THE FENCE =================
F = L['fence']; gzf = gz(22.5); x0, x1 = F['c0'], F['c1'] + 1
for k, px in enumerate(F['posts']):
    top = -(min(F['rows'])) + 1.15; o = timber('post%d' % k, (px, 2.15, gz(px) - 1.2), (px, 2.15, top), 1.55, 1.5, seed=k, tris=700)
    cap = fuse([((px, 2.15, top + 0.20), 1.0, (1.02, 1.0, 0.62)), ((px + 0.1, 2.1, top + 0.45), 0.62, (1.0, 1.0, 0.7))], 0.07, smooth=2, tris=320, name='postcap%d' % k); snow_fin(cap, 'wn_snowfix')
    drift = fuse([((px, 1.9, gz(px) + 0.05), 1.5, (1.15, 1.0, 0.36))], 0.09, smooth=2, tris=160, name='postdrift%d' % k); snow_fin(drift, 'wn_snowfix')
for k, row in enumerate(F['rows']):
    zt = -row; timber('rail%d' % k, (x0 + 0.45, 0.45, zt - 0.78), (x1 - 0.45, 0.45, zt - 0.78), 1.0, 2.3, seed=10 + k, tris=900)
    pad('railpad%d' % k, x0, x1, -0.78, 1.5, zt, th=0.52, seed=20 + k)
    # the cord under it, swagging from hook to hook, and its bulbs
    hooks = [x0 + 0.5 + i*(x1 - x0 - 1.0)/4 for i in range(5)]; pts = []; CY = -0.72 if zt - gzf > 4.5 else 1.72        # (the lower rail's string hangs behind it: nothing in front of him as he walks under)
    for a, b in zip(hooks, hooks[1:]):
        for j in range(12):
            u = j/12; pts.append(Vector((a + (b - a)*u, CY, zt - 1.38 - 0.55*math.sin(u*math.pi))))
    pts.append(Vector((hooks[-1], CY, zt - 1.38)))
    bm = bmesh.new(); ring_prev = None; R_ = 0.13
    for i, p in enumerate(pts):
        t = (pts[min(len(pts) - 1, i + 1)] - pts[max(0, i - 1)]).normalized(); up = Vector((0, 1, 0)); sdv = t.cross(up).normalized()
        rg_ = [bm.verts.new(p + (up*math.cos(a) + sdv*math.sin(a))*R_) for a in [q/6*6.2832 for q in range(6)]]
        if ring_prev:
            for q in range(6): bm.faces.new((ring_prev[q], ring_prev[(q + 1) % 6], rg_[(q + 1) % 6], rg_[q]))
        ring_prev = rg_
    o = mesh_obj('cord%d' % k, bm); finish(o, 'wn_cord', (0.10, 0.16, 0.14), sharp=70, ao=False)
    ln = 0.0; nxt = 0.55; cols = ['teal', 'ice', 'teal', 'white']
    for a, b in zip(pts, pts[1:]):
        seg = (b - a).length
        while nxt <= ln + seg:
            p = a.lerp(b, (nxt - ln)/seg); EX['bulbs'].append(dict(g='fence', x=round(p.x, 3), y=round(p.y, 3), z=round(p.z - 0.05, 3), c=cols[len(EX['bulbs']) % 4], r=round(random.Random(len(EX['bulbs'])).uniform(-0.3, 0.3), 2), s=1.0)); nxt += 1.15
        ln += seg
# ================= THE BOULDERS in the pond =================
for k, R in enumerate(L['rock']):
    rng = random.Random(50 + k); xa, xb = R['c'], R['c'] + R['w']; zt = -R['row']; zi = L['pond']['h'] - G; xc = (xa + xb)/2
    hh = (zt - 0.22) - (zi - 0.6); o = rock('rock%d' % k, 1.0, sx=1.25, sy=1.45, sz=hh/2, seed=50 + k, flat_top=hh/2*0.80)
    zs = [v.co.z for v in o.data.vertices]; o.data.transform(Matrix.Translation((xc, 0.3, (zt - 0.22) - max(zs))))      # its flat top just under the snow on it
    finish(o, 'wn_rock', lambda i, v, n: tuple(c*(0.8 + 0.3*fbm(v*1.5, 3)) for c in (0.80, 0.86, 0.94)), img=ROCK, uvs=2.2, lump=0.05, lf=2.4, sharp=45)
    pad('rockpad%d' % k, xa, xb, -0.85, 1.5, zt, th=0.50, seed=60 + k)
# ================= THE MAILBOX (behind the path by the start) =================
MB = L['mailbox']; mx, my, mh = MB['x'], MB['d'], MB['h']; mz = json.load(open(os.path.join(OUT, 'terrain_extras.json')))['mbH'] - G - 0.1        # (the snow's height back there, from the terrain's build)
timber('mb_post', (mx, my, mz - 1.5), (mx, my, mz + mh*0.60), 1.7, 1.7, seed=71, tris=700)
timber('mb_arm', (mx - 2.6, my, mz + mh*0.60), (mx + 2.6, my, mz + mh*0.60), 0.9, 1.9, seed=72, tris=500)
bm = bmesh.new(); prof = []; bw, bh, bl = 2.1, 2.6, 6.4; zb = mz + mh*0.60 + 0.45                              # the box: a tunnel (flat floor, straight sides, a round roof), along x
for i in range(13): a = math.pi*i/12; prof.append((math.cos(a)*bw, bh*0.55 + math.sin(a)*bw*0.86))
prof = [(bw, 0.0)] + prof + [(-bw, 0.0)]
rings = []
for x in (-bl/2, -bl/2 + 0.25, bl/2 - 0.25, bl/2):
    k_ = 0.94 if abs(x) == bl/2 else 1.0; rings.append([bm.verts.new((mx + x, my + py*k_, zb + pz*k_ + (1 - k_)*bh*0.5)) for (py, pz) in prof])
for a, b in zip(rings, rings[1:]):
    for q in range(len(prof)): bm.faces.new((a[q], a[(q + 1) % len(prof)], b[(q + 1) % len(prof)], b[q]))
bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
o = mesh_obj('mb_box', bm); finish(o, 'wn_metal', flat((0.16, 0.22, 0.30)), sharp=35, reach=2.0)
cap = fuse([((mx + rng_x, my, zb + bh*0.55 + bw*0.86 + 0.25), 1.0, (1.5, bw*1.05, 0.85)) for rng_x in (-2.2, -1.1, 0, 1.1, 2.2)], 0.11, smooth=2, tris=700, name='mb_cap'); snow_fin(cap, 'wn_snowfix')
fl1 = board('mb_flagarm', (mx + 1.2, my - bw - 0.16, zb + 0.4), (mx + 1.2, my - bw - 0.16, zb + bh + 1.7), rounded([(-0.14, -0.05), (0.14, -0.05), (0.14, 0.05), (-0.14, 0.05)], 0.03, 1), seed=73)
fl2 = board('mb_flagplate', (mx + 1.05, my - bw - 0.16, zb + bh + 1.25), (mx + 2.45, my - bw - 0.16, zb + bh + 1.25), rounded([(-0.45, -0.05), (0.45, -0.05), (0.45, 0.05), (-0.45, 0.05)], 0.12, 2), seed=74)
piv_ = rock('mb_flagpin', 0.16, sx=1, sy=0.6, sz=1, seed=75, sub=2); piv_.data.transform(Matrix.Translation((mx + 1.2, my - bw - 0.24, zb + 0.55)))
for o_ in (fl1, fl2, piv_): finish(o_, 'wn_red', flat((0.90, 0.16, 0.20)), sharp=40, ao=False)
drift = fuse([((mx, my - 0.4, mz - 0.3), 2.6, (1.2, 1.0, 0.4))], 0.12, smooth=2, tris=200, name='mb_drift'); snow_fin(drift, 'wn_snowfix')
# ================= things about their own origins =================
SLOT = [-40.0]
def slot(name, extra=None):
    x = SLOT[0]; SLOT[0] -= 12.0; EX['at'][name] = dict(x=x, **(extra or {})); return x
def place(objs, x):
    for o in objs: o.data.transform(Matrix.Translation((x, 0, 0)))
# ---- the bulb: the photo's big faceted bulb (a C9), hanging from its top ----
bx = slot('bulb'); bm = bmesh.new(); NS = 10; rings = []
PR = [(0.0, 0.115), (-0.20, 0.125), (-0.24, 0.16), (-0.36, 0.235), (-0.52, 0.27), (-0.70, 0.24), (-0.86, 0.165), (-0.97, 0.07)]
def lathe(bm, prof, ns, cap_top=True, tip=None):
    rs = [[bm.verts.new((r*math.cos(q/ns*6.2832 + 0.3), r*math.sin(q/ns*6.2832 + 0.3), z)) for q in range(ns)] for (z, r) in prof]
    for a, b in zip(rs, rs[1:]):
        for q in range(ns): bm.faces.new((a[q], b[q], b[(q + 1) % ns], a[(q + 1) % ns]))
    if cap_top: bm.faces.new(rs[0][::-1])
    if tip is not None:
        t = bm.verts.new((0, 0, tip))
        for q in range(ns): bm.faces.new((rs[-1][q], t, rs[-1][(q + 1) % ns]))
    return rs
lathe(bm, PR[2:], NS, cap_top=True, tip=-1.02); glass = mesh_obj('bulb_glass', bm)
finish(glass, 'wn_bulb', (1, 1, 1), sharp=0, ao=False);
for p in glass.data.polygons: p.use_smooth = False                                           # faceted, as the photo's are
bm = bmesh.new(); lathe(bm, [(0.02, 0.10), (0.0, 0.125), (-0.22, 0.135), (-0.26, 0.17)], 8, cap_top=True); sock = mesh_obj('bulb_socket', bm); finish(sock, 'wn_socket', (0.10, 0.20, 0.17), sharp=40, ao=False)
place([glass, sock], bx)
# ---- (v1205, Eric: "Rethink how we play on snow man. Remake the arms and gloves to not look like a twisted shit. They should
# climbable the hat and head etc and gloves should be big") THE SNOWMAN, built IN PLACE: he stands just behind the path and is the
# climb. Each step up him is a real part of him reaching out over the path, its top exactly at its ledge (layout.py SNOWMAN.ledges):
# his left mitten held out low, palm up (row G-3); his right mitten held out, palm up (G-6); the end of his scarf blown out and frozen
# stiff, icicles under it (G-9); the knot of his scarf (G-12); his carrot (G-15); the brim of his top hat (G-18); its crown (G-21).
# Three balls of rolled snow leaning a little toward the path (a big fellow looking down at the little one climbing him); arms of
# clean branch, gently bent, tapering, no knots or wobble; big puffy knitted mittens (a full palm, a fat thumb, a ribbed cuff with a
# white band); a thick knitted scarf; coal eyes, smile and buttons; a top hat with a red band and a sprig of holly.
SM = L['snowman']; CX = SM['x']; LG = {q['k']: q for q in SM['ledges']}; rng = random.Random(5)
def ztop(k): return -LG[k]['row']
def ball(name, c, r, seed, sq=0.97):
    """a ball of rolled snow: round, smooth, broad shallow swellings where it packed unevenly, a fine grain of snow over it"""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5 if r > 3.5 else 4, radius=1.0)
    for v in bm.verts:
        d = v.co.normalized(); k = 1 + 0.030*fbm(d*1.6 + Vector((seed*3.1, 0, 0)), 3) + 0.006*fbm(d*7.0 + Vector((0, seed, 0)), 2)
        v.co = Vector((d.x*r*k, d.y*r*k, d.z*r*k*sq)) + Vector(c)
    return mesh_obj(name, bm)
def snowcol(i, v, n):
    t = max(0.0, n.z)**1.2; g = 0.94 + 0.06*fbm(v*0.9, 2); lo = (0.66, 0.80, 0.98); hi = (0.98, 0.99, 1.0); return tuple((lo[q] + (hi[q] - lo[q])*t)*g for q in range(3))
# (v1208, Eric: "Your animated one was honestly better it just had shitty mittens and arms"; "The hat is shit. The face is crooked shit";
# "The hat is floating. Nothing is this perfect in the world. It should look like a fucking snowman"; and his two photos of real snowmen)
# HE IS THE SNOWMAN HE WAS (v1204), whole and exactly as he stood: one fused body, his head sunk into it, his coal face, his carrot in
# the middle of it pointing out at us, his buttons, his scarf (assets/props_v1204.gltf). New on him, after Eric's photos:
#  - a black felt hat pushed down onto his head: tilted, its crown dented and leaning, its brim floppy, snow lying on it
#  - two stick arms poked into his sides, pointing up and out, a big knitted mitten stuck upright on the end of each
# Fungo climbs him in depth (index.html steps him back onto each part): mitten tops and scarf (G-12), hat brim (G-15), hat top (G-18).
OLDX = 52.0; Db = SM['bd']; Zb = -(LG['scarf']['row']) - 13.15                                # his scarf's top lies at its ledge
before = set(bpy.data.objects); mbefore = set(bpy.data.materials); bpy.ops.import_scene.gltf(filepath='/home/claude/main/winter/tools/assets/props_v1204.gltf')
for m_ in set(bpy.data.materials) - mbefore: m_.name = '_old_' + m_.name                 # (the old file's materials must not take the names the rest of this build uses)
OLD = {}; new_ = list(set(bpy.data.objects) - before)
for o in new_:
    nm = o.name.split('.')[0] if o.type == 'MESH' else ''
    if nm in ('sm_body', 'sm_head', 'sm_coal', 'sm_btn', 'sm_nose') and nm not in OLD: o.data = o.data.copy(); o.data.transform(o.matrix_world); OLD[nm] = o
for o in new_:
    if o in OLD.values(): o.parent = None; o.matrix_world = Matrix.Identity(4)
for o in new_:
    if o not in OLD.values(): bpy.data.objects.remove(o, do_unlink=True)
for nm, mt in (('sm_body', 'sm_snow@s'), ('sm_btn', 'sm_coal@s'), ('sm_head', 'sm_snow@head'), ('sm_coal', 'sm_eye@head'), ('sm_nose', 'sm_carrot@head')):
    o = OLD[nm]; me = o.data; me.transform(Matrix.Translation((CX + OLDX, Db, Zb))); me.update(); me.materials.clear(); me.materials.append(mat(mt, None))
    if me.color_attributes: me.color_attributes.active_color = me.color_attributes[0]
PARTS.extend(OLD.values())
# his carrot: the one he had, its colour a real carrot's (dull orange, darker in its rings and toward the tip)
_nz = OLD['sm_nose'].data; _ca = _nz.color_attributes[0] if _nz.color_attributes else _nz.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
_ys = [v.co.y for v in _nz.vertices]; _y0, _y1 = max(_ys), min(_ys)
def _cc(v):
    u = (v.co.y - _y0)/(_y1 - _y0); f = (0.92 + 0.16*fbm(v.co*5.0, 2) - 0.14*u)*(1 - 0.22*max(0.0, math.sin(u*38.0))**8)
    return (0.95*f, 0.40*f, 0.07*f, 1.0)
if _ca.domain == 'POINT': _ca.data.foreach_set('color', np.array([_cc(v) for v in _nz.vertices], float).ravel())
else: _ca.data.foreach_set('color', np.array([_cc(_nz.vertices[l.vertex_index]) for l in _nz.loops], float).ravel())
def W(x, y, z): return Vector((CX + x, Db + y, Zb + z))                                       # a point given in his own measure (z up from his foot)
for o_ in (OLD['sm_nose'],):
    vs = [v.co for v in o_.data.vertices]; print('NOSE x', round(min(v.x for v in vs) - CX, 2), round(max(v.x for v in vs) - CX, 2), 'rows', round(-max(v.z for v in vs), 2), round(-min(v.z for v in vs), 2), 'y', round(min(v.y for v in vs), 2))
# ---- THE HAT ----
HB = W(0.0, 0.0, 15.80); hrng = random.Random(8)
def hat_pt(r, z, a, brim):
    x = r*math.cos(a); y = r*math.sin(a); d = Vector((math.cos(a), math.sin(a), z*0.6))
    if brim > 0:                                                                              # a floppy brim: it waves, droops at one side, is not a true circle
        k = 1 + brim*(0.035*math.sin(a*2 + 1.0) + 0.03*fbm(d*1.1 + Vector((4, 0, 0)), 2)); x *= k; y *= k
        z += brim*(0.11*math.sin(a*2 + 0.7) + 0.07*math.sin(a*3 + 2.1) + 0.09*fbm(d*1.7, 2) - 0.10*max(0.0, math.cos(a - 2.4))**3)
    if z > 0.3:                                                                               # the crown: soft felt, a dent pushed in, leaning a little
        k = 1 + 0.045*fbm(d*1.25 + Vector((0, 7, 0)), 3); da = math.atan2(math.sin(a + 1.0), math.cos(a + 1.0))
        k -= 0.11*math.exp(-(da/0.55)**2 - ((z - 1.9)/0.7)**2); x *= k; y *= k; x += 0.05*z; y -= 0.03*z
        if z > 2.6: z -= 0.26*math.exp(-(x/0.55)**2)*max(0.0, 1 - (r/2.5)**2)**0.5 + 0.05*fbm(Vector((x, y, 0))*1.3, 2)     # the crease along its top
    return Vector((x, y, z))
HPROF = [(0.25, 0.0, 0), (2.38, 0.0, 0), (3.2, -0.01, 0.6), (3.62, 0.0, 1), (3.80, 0.05, 1), (3.86, 0.13, 1), (3.78, 0.22, 1), (3.3, 0.24, 0.7), (2.66, 0.25, 0.15), (2.54, 0.33, 0),
         (2.50, 0.9, 0), (2.47, 1.6, 0), (2.43, 2.2, 0), (2.38, 2.62, 0), (2.26, 2.84, 0), (2.02, 2.97, 0), (1.5, 3.02, 0), (0.8, 3.02, 0), (0.25, 3.02, 0)]
HROT = Matrix.Rotation(math.radians(-5.0), 4, 'X') @ Matrix.Rotation(math.radians(2.2), 4, 'Y') @ Matrix.Rotation(math.radians(20), 4, 'Z')      # tipped back, a touch to one side
def hatW(p): return HB + (HROT @ p)
bm = bmesh.new(); ns = 64; rs = []
for (r, z, br) in HPROF: rs.append([bm.verts.new(hatW(hat_pt(r, z, q/ns*6.2832, br))) for q in range(ns)])
for a_, b_ in zip(rs, rs[1:]):
    for q in range(ns): bm.faces.new((a_[q], b_[q], b_[(q + 1) % ns], a_[(q + 1) % ns]))
c0_ = bm.verts.new(hatW(Vector((0, 0, 0.0)))); c1_ = bm.verts.new(hatW(hat_pt(0.0, 3.02, 0.0, 0)))
for q in range(ns): bm.faces.new((rs[0][(q + 1) % ns], rs[0][q], c0_)); bm.faces.new((rs[-1][q], rs[-1][(q + 1) % ns], c1_))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); hat = mesh_obj('sm_hat', bm)
def feltcol(i, v, n):
    c = 0.105*(0.80 + 0.55*fbm(v*2.2, 3)); f = 0.0
    if n is not None and n.z > 0.35: f = max(0.0, min(1.0, (fbm(v*2.6 + Vector((9, 0, 0)), 3) + 0.05)*3.0))*min(1.0, (n.z - 0.35)*2.5)*0.75     # snow dusted on it
    return (c + (0.86 - c)*f, c + (0.91 - c)*f, c*1.12 + (1.0 - c*1.12)*f)
finish(hat, 'sm_hat@hat', feltcol, sharp=0, ao=False)
bm = bmesh.new(); rs = []
for (off, z) in ((0.0, 0.34), (0.06, 0.36), (0.07, 0.88), (0.0, 0.92)):
    rs.append([bm.verts.new(hatW(hat_pt(2.50 + off, z, q/ns*6.2832, 0))) for q in range(ns)])
for a_, b_ in zip(rs, rs[1:]):
    for q in range(ns): bm.faces.new((a_[q], b_[q], b_[(q + 1) % ns], a_[(q + 1) % ns]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); band = mesh_obj('sm_band', bm); finish(band, 'sm_band@hat', lambda i, v, n: tuple(c*(0.8 + 0.4*fbm(v*5, 2)) for c in (0.42, 0.06, 0.08)), sharp=40, ao=False)
def snowlump(name, balls, top, voxel=0.07, tris=1800, flat=0.22):
    o = fuse(balls, voxel, smooth=3, tris=tris, name=name); zs_ = [v.co.z for v in o.data.vertices]; mx_ = max(zs_)
    for v in o.data.vertices:
        if v.co.z > mx_ - flat: v.co.z = mx_ - flat + (v.co.z - (mx_ - flat))*0.35                # lying flat where it settled
    mx_ = max(v.co.z for v in o.data.vertices); o.data.transform(Matrix.Translation((0, 0, top - mx_))); o.data.update(); return o
ztopH = -LG['top']['row']; zbrim = -LG['brim']['row']; hs = []
tc = hatW(Vector((0.14, -0.08, 2.9)))
hs.append(snowlump('sm_hsnow0', [(tuple(tc + Vector((0.1, 0.2, 0))), 1.0, (2.05, 1.9, 0.30))] + [(tuple(tc + Vector((1.5*math.cos(a), 1.5*math.sin(a), -0.05))), hrng.uniform(0.5, 0.8), (1.25, 1.25, 0.34)) for a in (0.3, 1.2, 2.3, 3.4, 4.3, 5.3)]
                   + [(tuple(tc + Vector((-1.9, -1.2, -0.25))), 0.55, (1.0, 1.0, 0.7)), (tuple(tc + Vector((2.0, 0.9, -0.2))), 0.5, (1.0, 1.0, 0.6))], ztopH, tris=2600))
for k_, sx_ in enumerate((-1, 1)):
    bc = hatW(Vector((3.15*sx_, 0.1, 0.25)))
    hs.append(snowlump('sm_hsnow%d' % (k_ + 1), [(tuple(bc + Vector((0, yy, 0))), rr_, (0.95, 1.2, 0.30)) for (yy, rr_) in ((-0.9, 0.55), (0.0, 0.70), (0.9, 0.6), (1.7, 0.45))], zbrim, tris=1200, flat=0.12))
[o_.select_set(o_ in hs) for o_ in bpy.data.objects]; bpy.context.view_layer.objects.active = hs[0]; bpy.ops.object.join(); finish(hs[0], 'sm_snow@hat', snowcol, uvs=4.0, sharp=0, ao=False)
# ---- THE SCARF (v1209, Eric: "the gloves and the scarf are boxes... why so yuck?"): after his photos, a thick soft knitted scarf wound once
# round his neck: a fat band of cloth lying on his shoulders, folded along its length, bunched (never the same width twice), sagging
# under his chin; tied at the front to his left, both ends hanging down his front over the curve of his body, soft and a little
# rumpled, fringed. Its top (where it lies on his shoulders) is the ledge Fungo stands on ----
from mathutils.bvhtree import BVHTree
_bm = OLD['sm_body'].data; BVH = BVHTree.FromPolygons([v.co.copy() for v in _bm.vertices], [tuple(p.vertices) for p in _bm.polygons])
def body_r(a, z):
    """how far his body's surface stands from his axis, at height z (his own measure) in the direction a"""
    o = W(12*math.cos(a), 12*math.sin(a), z); hit = BVH.ray_cast(o, Vector((-math.cos(a), -math.sin(a), 0.0)), 12.0)
    return 12.0 - hit[3] if hit[0] is not None else 0.0
def sweep(name, frames, sec, closed=False):
    bm = bmesh.new(); rings = []; n = len(frames)
    for i, (P, A, B) in enumerate(frames): rings.append([bm.verts.new(P + A*a + B*b) for (a, b) in sec(i, i/(n if closed else n - 1))])
    m = len(rings[0])
    for R0, R1 in list(zip(rings, rings[1:])) + ([(rings[-1], rings[0])] if closed else []):
        for q in range(m): bm.faces.new((R0[q], R0[(q + 1) % m], R1[(q + 1) % m], R1[q]))
    if not closed:
        for R_ in (rings[0], rings[-1]):
            c = bm.verts.new(sum((v.co for v in R_), Vector())/m)
            for q in range(m): bm.faces.new((R_[q], R_[(q + 1) % m], c))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return mesh_obj(name, bm)
def cloth(ha, hb, ph, e=2.3, m=24, crease=0.10):
    """a folded band of cloth in section: soft and rounded, creased along its length"""
    pts = []
    for q in range(m):
        t = q/m*6.2832; c_, s_ = math.cos(t), math.sin(t); k = 1 - crease*max(0.0, math.sin(3*t + ph))**2 - 0.05*max(0.0, math.sin(5*t - ph*1.7))**2
        pts.append((ha*k*math.copysign(abs(c_)**(2/e), c_), hb*k*math.copysign(abs(s_)**(2/e), s_)))
    return pts
SCR = 3.22; SCZ = 13.15 - 0.62; AK = math.radians(-62.0)                                      # the ring's radius; its middle line; where it is tied
def ring_at(a):
    da = math.atan2(math.sin(a + 1.5708), math.cos(a + 1.5708)); sag = 0.42*math.exp(-(da/0.27)**2)       # sagging under his chin: his smile shows
    R = SCR + 0.10*math.sin(2*a + 0.6) + 0.05*math.sin(5*a); z = SCZ - sag + (0.05*math.sin(3*a + 1.0) if math.sin(a) > 0.2 else 0.0)
    rad = Vector((math.cos(a), math.sin(a), 0.0)); return W(R*math.cos(a), R*math.sin(a), z), rad
fr = []
for i in range(120):
    a = i/120*6.2832; P, rad = ring_at(a); A = (rad + Vector((0, 0, 0.32))).normalized(); B = (Vector((0, 0, 1)) - rad*0.32).normalized(); fr.append((P, A, B))
def ringsec(i, u):
    a = u*6.2832; hb = 0.64*(1 + 0.10*math.sin(3*a + 1.3) + 0.06*math.sin(7*a)); return cloth(0.50*(1 + 0.08*math.sin(4*a + 0.5)), hb, 2.0*math.sin(2*a) + 0.8)
ringo = sweep('sm_scarf_ring', fr, ringsec, closed=True)
PK, radK = ring_at(AK); tanK = Vector((-math.sin(AK), math.cos(AK), 0.0))
knot = fuse([(tuple(PK + radK*0.30 + Vector((0, 0, -0.10))), 0.80, (1.0, 1.0, 1.0)), (tuple(PK + radK*0.42 + tanK*0.30 + Vector((0, 0, -0.52))), 0.60, (1.0, 1.0, 1.0)),
             (tuple(PK + radK*0.38 - tanK*0.32 + Vector((0, 0, -0.50))), 0.56, (1.0, 1.0, 1.0)), (tuple(PK + radK*0.12 + Vector((0, 0, 0.28))), 0.58, (1.0, 1.0, 0.8))], 0.06, smooth=3, tris=2200, name='sm_scarf_knot')
for v in knot.data.vertices: v.co += v.normal*(0.05*fbm(v.co*2.0, 3) - 0.05*max(0.0, math.sin(v.co.z*9.0 + v.co.x*3.0))**4)      # wound cloth: folds round it
knot.data.update()
def tail(name, a0, drift, z0, z1, out, seed, hw=0.70):
    rr = random.Random(seed); fr_ = []; n = 34; ph = rr.uniform(0, 6.28)
    for i in range(n):
        u = i/(n - 1); z = z0 + (z1 - z0)*u; a = a0 + drift*(z0 - z)*(1 + 0.25*math.sin(u*4 + ph)); rad = Vector((math.cos(a), math.sin(a), 0.0)); tan = Vector((-math.sin(a), math.cos(a), 0.0))
        r = max(body_r(a - 0.10, z), body_r(a, z), body_r(a + 0.10, z)) + 0.24 + out*(1 - 0.4*u) + 0.07*math.sin(u*8 + ph) + (0.5*(1 - u/0.12)**2 if u < 0.12 else 0.0)
        fr_.append((W(r*math.cos(a), r*math.sin(a), z), tan, rad))
    def sec(i, u):
        w = hw*(0.72 + 0.28*min(1.0, u/0.15))*(1 + 0.06*math.sin(u*9 + ph)); pts = []
        for (a_, b_) in cloth(w, 0.20, ph + u*3.0, e=2.8, m=24, crease=0.0):
            x_ = a_/w; pts.append((a_, b_ + 0.10*(1 - x_*x_) + 0.05*math.sin(x_*4.0 + u*6 + ph)))                 # bowed and rumpled across, never flat
        return pts
    o = sweep(name, fr_, sec); Pe, tan, rad = fr_[-1]; fr2 = []
    for k in range(9):                                                                           # the fringe: strands of yarn, each hanging its own way
        off = (k - 4)/4*hw*0.92; L_ = rr.uniform(0.42, 0.62); sw = rr.uniform(-0.08, 0.08); p0 = Pe + tan*off + rad*0.08 + Vector((0, 0, 0.05))
        frm = [(p0 + Vector((0, 0, -L_*t)) + tan*sw*t*t + rad*0.05*t, tan, rad) for t in [j/5 for j in range(6)]]
        fr2.append(sweep(name + 'f%d' % k, frm, lambda i, u: [((0.075 - 0.03*u)*math.cos(q/7*6.2832), (0.075 - 0.03*u)*math.sin(q/7*6.2832)) for q in range(7)]))
    [o_.select_set(o_ in [o] + fr2) for o_ in bpy.data.objects]; bpy.context.view_layer.objects.active = o; bpy.ops.object.join(); return o, z1
t1, e1 = tail('sm_scarf_t1', AK + 0.10, 0.045, 12.25, 7.9, 0.0, 51); t2, e2 = tail('sm_scarf_t2', AK - 0.12, -0.05, 12.25, 9.3, 0.26, 52, hw=0.66)
def scarfcol(ze):
    def f(i, v, n):
        zl = v.z - Zb; g = 0.86 + 0.22*fbm(v*1.5, 2)
        if ze is not None:
            d = zl - ze
            if d < 0.02: return (0.90*g, 0.87*g, 0.80*g) if (int((v.x + v.y)*6.0) % 2 == 0) else (0.74*g, 0.09*g, 0.12*g)
            if 0.35 < d < 0.72 or 1.02 < d < 1.39: return (0.92*g, 0.89*g, 0.82*g)
        return (0.78*g, 0.09*g, 0.12*g)
    return f
SUV = lambda v: (math.atan2(v.y - Db, v.x - CX)*2.6, (v.z - Zb)*1.1)
finish(ringo, 'sm_scarf@s', scarfcol(None), sharp=0, ao=False, uvf=SUV); finish(knot, 'sm_scarf@s', scarfcol(None), sharp=0, ao=False, uvf=SUV)
finish(t1, 'sm_scarf@s', scarfcol(e1), sharp=0, ao=False, uvf=SUV); finish(t2, 'sm_scarf@s', scarfcol(e2), sharp=0, ao=False, uvf=SUV)
# ---- THE MITTENS (v1209): big, soft, stuffed knitted mittens, round everywhere: a narrow ribbed cuff gathered at the wrist, the hand
# swelling out from it to a rounded top, a fat thumb to the inside; a little slouched. Stuck upright on the ends of the sticks ----
def mitten4(name, side, seed):
    def w_(z):
        if z < 0.90: return 0.98 + 0.06*math.exp(-((z - 0.08)/0.10)**2)
        if z < 1.10: return 0.98 - 0.10*math.sin((z - 0.90)/0.20*math.pi)
        if z < 2.15: s = (z - 1.10)/1.05; return 0.98 + 0.46*(s*s*(3 - 2*s))
        s = min(1.0, (z - 2.15)/1.42); return 1.44*max(0.0, 1 - s*s)**0.5
    def t_(z):
        if z < 1.10: return 0.68
        if z < 2.15: s = (z - 1.10)/1.05; return 0.68 + 0.14*(s*s*(3 - 2*s))
        s = min(1.0, (z - 2.15)/1.42); return 0.82*max(0.0, 1 - s*s)**0.42
    balls = []; z = 0.16
    while z < 3.46:
        w, t = w_(z), t_(z)
        if w > 0.2: balls.append(((0.0, 0.0, z), 1.0, (w, t, 0.30)))
        z += 0.10
    for j in range(8):
        u = j/7; p = Vector((0.80, -0.02, 1.42)).lerp(Vector((1.98, -0.10, 2.50)), u) + Vector((0.10*math.sin(u*math.pi), 0, 0)); balls.append(((p.x*side, p.y, p.z), 0.50 - 0.07*u, (1.0, 0.92, 1.0)))
    o = fuse(balls, 0.055, smooth=3, tris=6500, name=name)
    for v in o.data.vertices:
        z = v.co.z
        if 0.06 < z < 0.90:                                                                     # the cuff's ribs
            a = math.atan2(v.co.y/0.68, v.co.x/0.98); v.co += Vector((v.co.x, v.co.y, 0)).normalized()*0.035*math.cos(a*22)*min(1.0, (z - 0.06)/0.1, (0.90 - z)/0.1)
        else: v.co += v.normal*0.03*fbm(v.co*1.7 + Vector((seed, 0, 0)), 3)                       # stuffed, a little lumpy
        if z > 1.0: v.co.y -= 0.05*(z - 1.0)**2; v.co.x += side*0.02*(z - 1.0)**2                   # slouching forward
    o.data.update(); return o
# (Eric: "Why are the gloves up? Why can't you make this natural looking?") each mitten is ON its stick, the way a mitten pushed onto a
# stick sits: in line with it, pointing out and a little up, its thumb hanging down, drooping a touch at the fingertips, the flat of
# the hand to us. Fungo stands along the top of its fingers
PIV = {}; CUF = {}
for key, out, tilt, yaw, roll, tipx, seed in (('mL', -1, 9.0, 9.0, 8.0, LG['mL']['c0'] - 0.5, 3), ('mR', 1, 7.0, -11.0, -6.0, LG['mR']['c1'] + 1.5, 4)):
    q = LG[key]; hand = mitten4('sm_' + key, 1, seed); th = math.radians(tilt)
    ez = Vector((out*math.cos(th), 0.0, math.sin(th))); ex = Vector((out*math.sin(th), 0.0, -math.cos(th))); ey = ez.cross(ex)      # its length out along the stick; its thumb down
    R_ = Matrix(((ex.x, ey.x, ez.x, 0), (ex.y, ey.y, ez.y, 0), (ex.z, ey.z, ez.z, 0), (0, 0, 0, 1)))
    M_ = Matrix.Rotation(math.radians(yaw), 4, 'Z') @ R_ @ Matrix.Rotation(math.radians(roll), 4, 'Z') @ Matrix.Scale(1.04, 4); hand.data.transform(M_)
    xs_ = [v.co.x for v in hand.data.vertices]; dx_ = tipx - (min(xs_) if out < 0 else max(xs_))
    zt_ = max(v.co.z for v in hand.data.vertices if q['c0'] + 0.3 < v.co.x + dx_ < q['c1'] + 0.7)
    T_ = Matrix.Translation((dx_, q['d'][0], -q['row'] - zt_)); hand.data.transform(T_); hand.data.update(); MI = (T_ @ M_).inverted()
    finish(hand, 'sm_knit@' + key, (1, 1, 1), sharp=0, ao=False, uvf=lambda v: (v.x*0.9 + v.y*0.5, v.z*1.2))
    me = hand.data; ca = me.color_attributes[0]; cols = []
    for v in me.vertices:
        l = MI @ v.co; g = 0.86 + 0.22*fbm(v.co*1.4 + Vector((seed, 0, 0)), 2)
        if l.z < 0.93: a = math.atan2(l.y/0.68, l.x/0.98); g2 = g*(0.90 + 0.10*math.cos(a*22)); cols.append((0.93*g2, 0.90*g2, 0.83*g2, 1.0))
        else: cols.append((0.80*g, 0.10*g, 0.13*g, 1.0))
    if ca.domain == 'POINT': ca.data.foreach_set('color', np.array(cols, float).ravel())
    else: ca.data.foreach_set('color', np.array([cols[l.vertex_index] for l in me.loops], float).ravel())
    cc = (T_ @ M_) @ Vector((0, 0, 0.45)); CUF[key] = cc; PIV[key] = cc.copy()
# ---- THE ARMS: sticks. Each one straight piece of branch poked into his side, up and out; bark; a knot or two where a twig snapped off ----
def arm(name, p0, p1, seed, r0=0.34, r1=0.24):
    rr = random.Random(seed); knots = [(rr.uniform(0.30, 0.42), rr.uniform(0, 6.28)), (rr.uniform(0.60, 0.72), rr.uniform(0, 6.28))]
    path = [p0.lerp(p1, u/40) for u in range(41)]
    def sec(i, u):
        r = r0 + (r1 - r0)*u; pts = []
        for q in range(14):
            a_ = q/14*6.2832; k = 1 + 0.05*math.sin(a_*5 + u*23) + 0.04*math.sin(u*47 + a_*2)
            for (ku, ka) in knots: k += 0.40*math.exp(-((u - ku)/0.022)**2)*max(0.0, math.cos(a_ - ka))**6
            pts.append((r*k*math.cos(a_), r*k*math.sin(a_)))
        return pts
    o = loft_path(name, path, sec, up=Vector((0, 0, 1))); d = (p1 - p0).normalized(); X = d.cross(Vector((0, 0, 1))).normalized(); Y = d.cross(X)
    finish(o, 'sm_wood@s', lambda i, v, n: tuple(c*(0.78 + 0.35*fbm(v*2.2, 3)) for c in (0.42, 0.31, 0.22)), img=BARK, sharp=0, ao=False,
           uvf=lambda v: (math.atan2((v - p0).dot(Y), (v - p0).dot(X))/6.2832, (v - p0).dot(d)*0.45))
    return o
arm('sm_armL', W(-3.2, -0.8, 10.55), CUF['mL'], 31); arm('sm_armR', W(3.2, -0.8, 10.75), CUF['mR'], 33)
zb = ztop('ball'); BC = Vector(((LG['ball']['c0'] + LG['ball']['c1'] + 1)/2, 0.3, zb - 1.75)); sb = ball('sm_snowball', tuple(BC), 1.75, 7, sq=1.0)
finish(sb, 'sm_snow@ball', snowcol, uvs=4.0, sharp=0, ao=False); PIV['ball'] = BC + Vector((0, 0, 1.75))
PIV['head'] = W(0, 0, 14.3); PIV['hat'] = W(0, 0, 15.9)
EX['at']['snowman'] = dict(x=CX, piv={k: [round(v.x, 3), round(v.y, 3), round(v.z, 3)] for k, v in PIV.items()})
# ---- the sled: deck top at z = 0.62 (where he stands), runners on the snow at z = 0 ----
lx = slot('sled'); SW = L['sled']['w']; DZ = 0.62
# the deck: one board (three planks' worth: the seams are scored into it), its top dead flat
bm = bmesh.new(); XS_ = [-SW/2 + SW*i/16 for i in range(17)]; YS_ = [-0.80 + 2.1*j/12 for j in range(13)]; tv = {}; bvv = {}
for i, x in enumerate(XS_):
    for j, y in enumerate(YS_):
        seam = min(abs(y - (-0.10)), abs(y - 0.60)) < 0.06; tv[(i, j)] = bm.verts.new((x, y, DZ)); bvv[(i, j)] = bm.verts.new((x*0.985, 0.25 + (y - 0.25)*0.97, DZ - 0.22))
for i in range(16):
    for j in range(12):
        bm.faces.new((tv[(i, j)], tv[(i + 1, j)], tv[(i + 1, j + 1)], tv[(i, j + 1)])); bm.faces.new((bvv[(i, j)], bvv[(i, j + 1)], bvv[(i + 1, j + 1)], bvv[(i + 1, j)]))
for i in range(16): bm.faces.new((tv[(i, 0)], bvv[(i, 0)], bvv[(i + 1, 0)], tv[(i + 1, 0)])); bm.faces.new((tv[(i + 1, 12)], bvv[(i + 1, 12)], bvv[(i, 12)], tv[(i, 12)]))
for j in range(12): bm.faces.new((tv[(0, j + 1)], bvv[(0, j + 1)], bvv[(0, j)], tv[(0, j)])); bm.faces.new((tv[(16, j)], bvv[(16, j)], bvv[(16, j + 1)], tv[(16, j + 1)]))
deck = mesh_obj('sl_deck', bm)
def deck_col(i, v, n):
    seam = min(abs(v.y - (-0.10)), abs(v.y - 0.60)) < 0.07; g = (0.45 if seam else 1.0)*(0.80 + 0.35*fbm((v.x*0.6, v.y*4.0, 0.0), 3)); return (0.95*g, 0.80*g, 0.62*g)
finish(deck, 'wn_sledwood', deck_col, img=BARK, uvs=2.0, sharp=30, ao=False, uvf=lambda v: (v.y/1.6, v.x/3.2)); parts = [deck]
# the runners (the bobsled/dogsled photos): flat strips on edge, lofted along the snow and curling up and back over in front;
# the knees standing from runner to deck, the cross-bars under the deck: worn boards
rs_ = []
for yy in (-0.62, 1.12):
    path = curve([(-SW/2 - 0.15, yy, 0.10), (0.0, yy, 0.08), (SW/2 - 0.2, yy, 0.10), (SW/2 + 0.50, yy, 0.26), (SW/2 + 0.80, yy, 0.62), (SW/2 + 0.62, yy, 0.98), (SW/2 + 0.20, yy, 1.04)], 40)
    rs_.append(loft_path('sl_run', path, lambda i, u: rounded([(-0.10, -0.06), (0.10, -0.06), (0.10, 0.06), (-0.10, 0.06)], 0.03, 1), up=Vector((0, 1, 0))))
    for xx in (-SW/2 + 0.55, 0.0, SW/2 - 0.55): rs_.append(board('sl_knee', (xx, yy, 0.14), (xx, yy + (0.10 if yy < 0 else -0.10), DZ - 0.20), rounded([(-0.09, -0.07), (0.09, -0.07), (0.09, 0.07), (-0.09, 0.07)], 0.025, 1), seed=int(xx*10)))
for xx in (-SW/2 + 0.55, SW/2 - 0.55): rs_.append(board('sl_bar', (xx, -0.62, DZ - 0.25), (xx, 1.12, DZ - 0.25), rounded([(-0.10, -0.06), (0.10, -0.06), (0.10, 0.06), (-0.10, 0.06)], 0.025, 1), seed=7))
[o_.select_set(o_ in rs_) for o_ in bpy.data.objects]; bpy.context.view_layer.objects.active = rs_[0]; bpy.ops.object.join(); ro = rs_[0]; ro.name = 'sl_runners'
finish(ro, 'wn_sledred', flat((0.86, 0.15, 0.18)), sharp=40)
place(parts + [ro], lx)
# ---- the floes ----
for k, Fl in enumerate(L['floe']):
    fx_ = slot('floe%d' % k, dict(w=Fl['w'])); rng = random.Random(90 + k); w = Fl['w']; bm = bmesh.new(); n = 14; top = []; bot = []
    for i in range(n):
        a = i/n*6.2832; cx_, cy_ = math.cos(a), math.sin(a); ex = max(abs(cx_), 1e-6); k_ = (abs(cx_)**6 + abs(cy_)**6)**(-1/6.0)*rng.uniform(0.97, 1.0)
        x = w/2 + cx_*k_*w/2*1.30; y = 0.4 + cy_*k_*1.45; x = max(0.0, min(w, x)); top.append(bm.verts.new((x, y, 0.0))); bot.append(bm.verts.new((w/2 + (x - w/2)*0.86, 0.3 + (y - 0.3)*0.86, -0.62)))
    bm.faces.new(top); bm.faces.new(bot[::-1])
    for i in range(n): bm.faces.new((top[i], bot[i], bot[(i + 1) % n], top[(i + 1) % n]))
    bmesh.ops.bevel(bm, geom=[e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-6 and e.verts[0].co.z > -0.1], offset=0.04, segments=2, affect='EDGES')
    for v in bm.verts:
        if v.co.z > -0.03: v.co.z = min(0.0, v.co.z)
    o = mesh_obj('floe%d' % k, bm)
    finish(o, 'wn_floe@%d' % k, lambda i, v, n: (0.95, 0.98, 1.0) if n.z > 0.5 else tuple(c*(0.8 + 0.3*fbm(v*2, 2)) for c in (0.42, 0.74, 0.86)), sharp=30, ao=False, uvf=lambda v: (v.x/3.0, v.y/3.0)); place([o], fx_)
# ---- the piles ----
for k in range(2):
    px_ = slot('pile%d' % k); rng = random.Random(100 + k)
    o = fuse([((0, 0.2, 0.30), 1.0, (1.08, 1.05, 0.66))] + [((rng.uniform(-0.7, 0.7), 0.2 + rng.uniform(-0.6, 0.6), rng.uniform(0.1, 0.6)), rng.uniform(0.3, 0.5), (1.2, 1.2, 0.9)) for _ in range(7)], 0.06, smooth=2, tris=1500, name='pile%d' % k)
    for v in o.data.vertices: v.co.z = max(v.co.z, -0.12)
    snow_fin(o, 'wn_pile@%d' % k); place([o], px_)
# ---- the star ----
stx = slot('star'); bm = bmesh.new(); ft = []; bk = []; N5 = 5
for i in range(N5*2):
    a = i/(N5*2)*6.2832 + math.pi/2; r = 1.0 if i % 2 == 0 else 0.46; ft.append(bm.verts.new((r*math.cos(a), -0.10, r*math.sin(a)))); bk.append(bm.verts.new((r*math.cos(a), 0.10, r*math.sin(a))))
cf = bm.verts.new((0, -0.34, 0)); cb = bm.verts.new((0, 0.34, 0))
for i in range(N5*2):
    j = (i + 1) % (N5*2); bm.faces.new((cf, ft[i], ft[j])); bm.faces.new((cb, bk[j], bk[i])); bm.faces.new((ft[i], bk[i], bk[j], ft[j]))
o = mesh_obj('star', bm); finish(o, 'wn_star', (1, 1, 1), sharp=0, ao=False)
for p in o.data.polygons: p.use_smooth = False
place([o], stx)
json.dump(EX, open(os.path.join(OUT, 'props_extras.json'), 'w'), separators=(',', ':'))
export('props')
preview(os.path.join(OUT, 'props_preview.png'), [(22.5, -36, 22), (82, -39.5, 16), (7, -32, 34)], res=(560, 560), tex=True)
preview(os.path.join(OUT, 'props_preview2.png'), [(EX['at']['bulb']['x'], -0.5, 3), (EX['at']['snowman']['x'] - 1, -30, 46), (EX['at']['sled']['x'], 0.5, 8), (EX['at']['floe0']['x'] + 1, -0.2, 7), (EX['at']['pile0']['x'], 0.4, 6), (EX['at']['star']['x'], 0, 6)], res=(360, 420), tex=True)
print('ok bulbs', len(EX['bulbs']))
preview(os.path.join(OUT, 'snowman_preview.png'), [(CX, -40, -31, 88, 0), (CX + 20, -30, -28, 84, 34), (CX + 2.0, -12, -29.0, 90, 8), (CX - 7.0, -12, -29.5, 90, 0)], res=(520, 640), tex=False)
