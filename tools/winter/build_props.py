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
HC = Vector((CX, 3.6, -24.95)); HR = 2.85
def on_head(dx, dz, out=0.0):
    dy = -math.sqrt(max(0.0, HR*HR - dx*dx - dz*dz)); return HC + Vector((dx, dy, dz))*(1 + out/HR)
B0 = ball('sm_ball0', (CX, 5.6, -36.2), 4.6, 1); B1 = ball('sm_ball1', (CX, 4.6, -31.4), 3.8, 2); HD = ball('sm_head', (CX, 3.6, -24.95), 2.85, 3, sq=1.0)
def headcol(i, v, n):
    c = snowcol(i, v, n); w = 0.0
    for sx_ in (-1, 1):
        q = on_head(1.70*sx_, -0.85); w = max(w, math.exp(-((v - q).length/0.80)**2))
    return tuple(c[j]*(1 - 0.75*w) + (1.0, 0.50, 0.58)[j]*0.75*w for j in range(3))
for o in (B0, B1): finish(o, 'sm_snow@s', snowcol, uvs=4.0, sharp=0, ao=True, reach=2.5, k=0.45)
finish(HD, 'sm_snow@s', headcol, uvs=4.0, sharp=0, ao=True, reach=2.5, k=0.45)
def on_head(dx, dz, out=0.0):
    dy = -math.sqrt(max(0.0, HR*HR - dx*dx - dz*dz)); return HC + Vector((dx, dy, dz))*(1 + out/HR)
# (v1205, Eric: "Make the face look good and not shit. In blender") THE FACE, after the classic drawn snowman face (big round dark eyes with
# a spark of light in each, rosy cheeks, a smile of coal set in a curve that lifts at its ends): eyes of polished coal, rounded and a
# little tall, pressed into the snow; seven small coals for the smile; rosy cheeks in the snow's colour.
# (v1206, Eric: "Don't use vector shit as ref material on 3D games") re-made after PHOTOS of real snowmen and 3D renders, not clip art:
# real lumps of coal, dull and broken-edged, no glint; uneven pieces for the smile
def press(o, c, d):
    """turn a piece so its local -y faces out along d (the head's surface), set at c"""
    d = d.normalized(); up = Vector((0, 0, 1)); X = up.cross(-d).normalized() if abs(d.z) < 0.95 else Vector((1, 0, 0)); Z = (-d).cross(X).normalized() * -1
    Y = -d; Z = X.cross(Y); R = Matrix(((X.x, Y.x, Z.x, 0), (X.y, Y.y, Z.y, 0), (X.z, Y.z, Z.z, 0), (0, 0, 0, 1)))
    o.data.transform(Matrix.Translation(c) @ R); o.data.update(); return o
def pebble(name, r, sx, sy, sz, sub=3):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    sd = Vector((random.random()*9, random.random()*9, 0))
    for v in bm.verts: v.co = Vector((v.co.x*r*sx, v.co.y*r*sy, v.co.z*r*sz))*(1 + 0.16*fbm(v.co*1.6 + sd, 3) + 0.05*fbm(v.co*5.0 + sd, 2))     # a broken lump of coal
    return mesh_obj(name, bm)
eyes = []; shine = []
for k_, sx_ in enumerate((-1, 1)):
    c_ = on_head(0.92*sx_, 0.78, -0.10); d_ = c_ - HC
    eyes.append(press(pebble('sm_eye%d' % k_, 0.40, 1.0, 0.55, 1.22), c_, d_))
[o_.select_set(o_ in eyes) for o_ in bpy.data.objects]; bpy.context.view_layer.objects.active = eyes[0]; bpy.ops.object.join(); finish(eyes[0], 'sm_eye@s', lambda i, v, n: tuple(c*(0.8 + 0.5*fbm(v*9, 2)) for c in (0.07, 0.07, 0.08)), sharp=35, ao=False)
co = []
for k_ in range(7):
    a_ = (k_ - 3)/3; c_ = on_head(1.25*a_, -2.30 + 0.45*a_*a_, -0.04)
    co.append(press(pebble('sm_smile%d' % k_, (0.20 - 0.03*abs(a_))*random.uniform(0.85, 1.15), 1.0, 0.7, random.uniform(0.75, 1.05), 2), c_, c_ - HC))
[o_.select_set(o_ in co) for o_ in bpy.data.objects]; bpy.context.view_layer.objects.active = co[0]; bpy.ops.object.join(); finish(co[0], 'sm_coal@s', flat((0.07, 0.08, 0.10)), sharp=30, ao=False)
# the carrot: out of the middle of his face, pointing out over the path and to his left; its top is the ledge (G-15), so its middle
# line rises as it narrows; ringed with the grooves carrots have
z5 = ztop('nose'); NP = []
# (v1206, Eric: "Why would a snow man have a shiny nose" / "A carrot is not made of glass") a REAL carrot, after photos of carrots: dull,
# not glossy; a slightly lumpy, uneven taper with a gentle bend; uneven rings around it where it grew (shallow grooves at irregular
# spacing, some only part way round); little root-hair pits and lines; orange that varies, paler between the rings, darker in them and
# toward the tip; the cut end pushed into his face
crng = random.Random(41); grooves = []
u_ = 0.04
while u_ < 0.97:
    grooves.append((u_, crng.uniform(0.010, 0.022), crng.uniform(0.5, 1.0), crng.uniform(0, 6.28), crng.uniform(0.35, 1.0))); u_ += crng.uniform(0.035, 0.075)
def cr(u): return 0.09 + 0.66*(1 - u)**1.1
NN = 70
for i in range(NN):
    u = i/(NN - 1); r = cr(u)*(1 + 0.035*math.sin(u*17 + 1.3) + 0.02*math.sin(u*41))
    NP.append((Vector((CX + 0.5 + 4.9*u, 1.4 - 2.6*u, 0)), r, u))
for p, r, u in NP: p.z = z5 - cr(u) - 0.02 - 0.10*u*u                                            # its line follows its top; the tip droops a little
def csec(i, u):
    p, r, uu = NP[i]; pts = []
    for q in range(20):
        a = q/20*6.2832; k = 1.0
        for (gu, gw, gd, ga, gspan) in grooves:                                                     # the rings it grew with: grooves, some only part way round
            if abs(uu - gu) < gw*2.5:
                cov = 0.5 + 0.5*math.cos(a - ga); cov = 1.0 if gspan > 0.85 else max(0.0, (cov - (1 - gspan))/gspan)
                k -= 0.045*gd*cov*math.exp(-((uu - gu)/gw)**2)
        k *= 1 + 0.025*math.sin(a*3 + uu*9) + 0.015*math.sin(a*5 - uu*13)                              # not perfectly round
        pts.append((r*k*math.cos(a), r*k*math.sin(a)))
    return pts
nose = loft_path('sm_nose', [q[0] for q in NP], csec, up=Vector((0, 0, 1)), tip1=0.07)
CAX0 = NP[0][0]; CAX1 = NP[-1][0]
def carcol(i, v, n):
    d = CAX1 - CAX0; u = max(0.0, min(1.0, (v - CAX0).dot(d)/d.length_squared))
    base_ = (0.90, 0.42, 0.08); g = 0.0
    for (gu, gw, gd, ga, gspan) in grooves: g = max(g, gd*math.exp(-((u - gu)/(gw*1.3))**2))
    f = 0.92 + 0.10*fbm(v*7.0, 2) - 0.10*u - 0.28*g
    c = tuple(base_[q]*f for q in range(3))
    if fbm(v*16.0 + Vector((3, 1, 0)), 2) > 0.62: c = (c[0]*0.62, c[1]*0.50, c[2]*0.45)              # root-hair pits
    return c
finish(nose, 'sm_carrot@nose', carcol, sharp=0, ao=False)
# ---- the top hat: brim (G-18) and crown (G-21), pulled down a little forward on his head ----
HZ = ztop('brim'); HT = ztop('top'); HP = Vector((CX, 1.9, HZ - 0.30))
bm = bmesh.new(); hp = [(0.0, HT - 0.02), (2.40, HT - 0.02), (2.58, HT - 0.10), (2.66, HT - 0.30), (2.55, HZ + 0.55), (2.50, HZ + 0.02), (5.12, HZ + 0.02), (5.30, HZ - 0.06),
                        (5.36, HZ - 0.18), (5.20, HZ - 0.30), (2.45, HZ - 0.30), (2.30, HZ - 0.30), (0.0, HZ - 0.30)]
ns = 48; rs = []
for (r, z) in hp:
    rs.append([bm.verts.new((HP.x + r*math.cos(q/ns*6.2832), HP.y + r*math.sin(q/ns*6.2832), z + (0.10*(r/5.3)**6*abs(math.cos(q/ns*6.2832)) if r > 4.5 else 0.0))) for q in range(ns)])
for a, b in zip(rs, rs[1:]):
    for q in range(ns): bm.faces.new((a[q], b[q], b[(q + 1) % ns], a[(q + 1) % ns]))
hat = mesh_obj('sm_hat', bm); bpy.context.view_layer.objects.active = hat; hat.select_set(True); bpy.ops.mesh.remove_doubles if False else None
finish(hat, 'sm_hat@hat', lambda i, v, n: tuple(c*(0.9 + 0.12*fbm(v*2.5, 2)) for c in (0.11, 0.12, 0.16)), sharp=55, ao=False)
band = loft_path('sm_band', [Vector((HP.x + 2.60*math.cos(a), HP.y + 2.60*math.sin(a), HZ + 0.42)) for a in [q/64*6.2832 for q in range(65)]], lambda i, u: rounded([(-0.04, -0.40), (0.07, -0.40), (0.07, 0.40), (-0.04, 0.40)], 0.03, 1), up=Vector((0, 0, 1)), cap0=False, cap1=False)
finish(band, 'sm_band@hat', flat((0.82, 0.10, 0.14)), sharp=60, ao=False)
# a sprig of holly tucked in the band, on the side toward the path: three leaves, three berries
hl = []; hb = Vector((HP.x + 1.35, HP.y - 2.30, HZ + 0.50))
for k_, ang in enumerate((-0.5, 0.6, 1.6)):
    d = Vector((math.cos(ang), -0.25, math.sin(ang)*0.8)).normalized(); bmh = bmesh.new(); pts = []
    for j in range(13):
        u = j/12; w = 0.30*math.sin(u*math.pi)*(1 + 0.25*math.sin(u*math.pi*5)); pts.append((u, w))
    up_ = Vector((0, -1, 0)); sd = d.cross(up_).normalized(); top = [bmh.verts.new(hb + d*0.95*u + sd*w + up_*0.04*math.sin(u*math.pi)) for (u, w) in pts]; bot = [bmh.verts.new(hb + d*0.95*u - sd*w) for (u, w) in pts]
    for j in range(12): bmh.faces.new((top[j], top[j + 1], bot[j + 1], bot[j]))
    hl.append(mesh_obj('sm_holly%d' % k_, bmh))
for k_ in range(3):
    o_ = rock('sm_berry%d' % k_, 0.15, 1, 1, 1, seed=240 + k_, sub=2); o_.data.transform(Matrix.Translation(hb + Vector((0.12*(k_ - 1), -0.12, 0.10*(k_ % 2))))); hl.append(o_)
[o_.select_set(o_ in hl) for o_ in bpy.data.objects]; bpy.context.view_layer.objects.active = hl[0]; bpy.ops.object.join()
finish(hl[0], 'sm_holly@hat', lambda i, v, n: (0.78, 0.08, 0.10) if (v - hb).length < 0.32 and abs(v.y - (hb.y - 0.12)) < 0.2 and v.z > hb.z - 0.1 and (v - hb).length < 0.30 else (0.06, 0.32, 0.14), sharp=40, ao=False)
# ---- the scarf: a thick knitted roll round his neck, a fat knot in front (G-12), one end hanging down his front, the other blown
# out to his right and frozen stiff (G-9), icicles under it ----
SC = Vector((CX, 4.1, -28.25))
ringp = [SC + Vector((2.55*math.cos(a), 2.55*math.sin(a), 0.18*math.sin(a))) for a in [q/72*6.2832 for q in range(73)]]
wrap = loft_path('sm_wrap', ringp, lambda i, u: [((0.42 + 0.06*math.cos(a*2))*math.cos(a)*(1 + 0.05*math.cos(u*6.2832*28)), 0.72*math.sin(a)) for a in [q/14*6.2832 for q in range(14)]], up=Vector((0, 0, 1)), cap0=False, cap1=False)
zk = ztop('knot'); KC = Vector((CX + 0.1, 0.85, zk - 0.64))
knot = fuse([(tuple(KC), 0.64, (2.35, 1.35, 1.0)), (tuple(KC + Vector((-0.75, 0.25, -0.15))), 0.55, (1.2, 1.2, 1.05)), (tuple(KC + Vector((0.8, 0.25, -0.2))), 0.55, (1.2, 1.2, 1.0)),
             (tuple(KC + Vector((0.2, 1.1, 0.10))), 0.6, (2.0, 1.0, 0.9))], 0.06, smooth=3, tris=2400, name='sm_knot')
zs_ = [v.co.z for v in knot.data.vertices]; mx_ = max(zs_)
for v in knot.data.vertices:
    if v.co.z > zk - 0.35: v.co.z = zk - 0.35 + (v.co.z - (zk - 0.35))*(0.35/max(0.01, mx_ - (zk - 0.35)))     # its top packed flat at the ledge
knot.data.update()
hang = loft_path('sm_hang', curve([KC + Vector((0.7, 0.1, -0.4)), KC + Vector((1.05, -0.05, -1.6)), KC + Vector((1.2, 0.05, -3.0))], 16), lambda i, u: rounded([(-0.13, -0.62), (0.13, -0.62), (0.13, 0.62), (-0.13, 0.62)], 0.08, 2), up=Vector((0, -1, 0)))
zt_ = ztop('knot')
# the free end of the scarf blown straight out in the wind, flat face to us, frozen stiff: its top edge (crusted with snow) is the
# ledge, level with the top of the knot (G-12)
TP = [Vector((CX - 1.0 - 5.4*u, 0.55 - 0.5*u, zt_ - 0.66 - (0.06*math.sin(u*9.0) if u > 0.85 else 0.0))) for u in [k/24 for k in range(25)]]
tail = loft_path('sm_tail', TP, lambda i, u: [(0.20*math.cos(a), 0.64*math.sin(a)) for a in [q/18*6.2832 for q in range(18)]], up=Vector((0, 1, 0)))
fr = []
for (tp, dirv, ax) in ((KC + Vector((1.2, 0.05, -3.0)), Vector((0, 0, -1)), Vector((1, 0, 0))), (TP[-1], Vector((-1, 0, -0.15)), Vector((0, 0, 1)))):
    for k_ in range(6):
        o_ = (k_ - 2.5)/2.5*0.52; p0 = tp + ax*o_; fr.append(loft_path('sm_fr', [p0, p0 + dirv*0.34 + Vector((0, 0, -0.03))], lambda i, u: ring(0.06, 0.05, 6), up=Vector((0, 0, 1)) if dirv.z == 0 else Vector((0, -1, 0)), tip1=0.03))
def sccol(i, v, n):
    if n is not None and n.z > 0.6 and v.x < CX - 2.4 and abs(v.z - zt_) < 0.25: return (0.92, 0.96, 1.0)          # snow crusted along the frozen end's top edge
    k = (v.x*2.2 + v.z*1.4)
    return (0.95, 0.93, 0.88) if (k % 3.0) < 0.9 else (0.10, 0.36, 0.34)
for o_, nm in ((wrap, 'sm_scarf@s'), (hang, 'sm_scarf@s')): pass
[o_.select_set(o_ in [wrap, hang] + fr[:6]) for o_ in bpy.data.objects]; bpy.context.view_layer.objects.active = wrap; bpy.ops.object.join()
KN = lambda v: ((v.x + v.y)*2.0, v.z*2.6)
finish(wrap, 'sm_scarf@s', sccol, sharp=0, ao=False, uvf=KN)
finish(knot, 'sm_scarf@knot', sccol, sharp=0, ao=False, uvf=KN)
[o_.select_set(o_ in [tail] + fr[6:]) for o_ in bpy.data.objects]; bpy.context.view_layer.objects.active = tail; bpy.ops.object.join()
finish(tail, 'sm_scarf@tail', sccol, sharp=0, ao=False, uvf=KN)
ic = []
for k_, x_ in enumerate((CX - 2.6, CX - 3.9, CX - 5.2)):
    ln = (0.45, 0.7, 0.35)[k_]; o_ = loft_path('sm_icicle', [Vector((x_, 0.05, zt_ - 1.20)), Vector((x_ + 0.02, 0.05, zt_ - 1.20 - ln))], lambda i, u: ring(0.13, 0.12, 7, wob=0.1, seed=k_), up=Vector((0, 1, 0)), tip1=0.0); ic.append(o_)
[o_.select_set(o_ in ic) for o_ in bpy.data.objects]; bpy.context.view_layer.objects.active = ic[0]; bpy.ops.object.join(); finish(ic[0], 'sm_ice@tail', (0.80, 0.92, 1.0), sharp=0, ao=False)
# ---- the mittens: big, puffy, knitted; a full palm turned up (its top is the ledge), a fat thumb out toward the path, a ribbed
# cuff with a white band where the arm goes in. Built along +X from the cuff (0) to the fingertips (Lm), its top at Z = 0 ----
def mitten2(name, Lm=5.6, Wd=2.6, Th=1.9, seed=0):
    prof = []
    for i in range(49):
        X = i/48*Lm; u = X/Lm
        if u < 0.26: w, t, rib = Wd*0.74, Th*0.95, 0.035
        elif u < 0.32: s_ = (u - 0.26)/0.06; w, t, rib = Wd*(0.74 - 0.04*s_), Th*(0.95 - 0.05*s_), 0.035*(1 - s_)
        elif u < 0.86: s_ = (u - 0.32)/0.54; w, t, rib = Wd*(0.70 + 0.30*math.sin(min(1.0, s_*1.4)*math.pi*0.5)), Th*(0.90 + 0.10*math.sin(s_*math.pi)), 0.0
        else: s_ = (u - 0.86)/0.14; k = math.sqrt(max(0.0, 1 - s_*s_)); w, t, rib = Wd*max(0.04, k), Th*max(0.05, k**0.8), 0.0
        prof.append((X, w, t, rib))
    bm = bmesh.new(); n = 32; rings = []
    for (X, w, t, rib) in prof:
        r = []
        for k in range(n):
            a = k/n*6.2832; c_, s_ = math.cos(a), math.sin(a); e = 2.8
            y = w/2*math.copysign(abs(c_)**(2/e), c_); z = t/2*math.copysign(abs(s_)**(2/e), s_); kk = 1 + rib*math.cos(a*22)
            if z > 0: z *= 0.62                                                   # the palm side flatter: the hand open, turned up
            r.append(bm.verts.new((X, y*kk, z*kk - t*0.10)))
        rings.append(r)
    for A, Bq in zip(rings, rings[1:]):
        for k in range(n): bm.faces.new((A[k], A[(k + 1) % n], Bq[(k + 1) % n], Bq[k]))
    for R_, end in ((rings[0], 0), (rings[-1], 1)):
        c = bm.verts.new(sum((v.co for v in R_), Vector())/n + Vector(((0.01 if end else -0.01), 0, 0)))
        for k in range(n): bm.faces.new((R_[k], R_[(k + 1) % n], c) if end else (R_[(k + 1) % n], R_[k], c))
    hand = mesh_obj(name + '_h', bm)
    tb = []
    for j in range(9):
        u = j/8; p = Vector((Lm*0.36, Wd*0.30, 0.05)).lerp(Vector((Lm*0.44, Wd*0.38, 1.25)), u); tb.append((tuple(p), 0.52*(1 - 0.30*u**2), (1.0, 0.85, 1.0)))     # the thumb, standing up off the back of the hand by the wrist
    thumb = fuse(tb, 0.05, smooth=2, tris=4000, name=name + '_t')
    [o_.select_set(o_ in (hand, thumb)) for o_ in bpy.data.objects]; bpy.context.view_layer.objects.active = hand; bpy.ops.object.join(); o = hand
    m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = 0.055; bpy.ops.object.modifier_apply(modifier='r')
    m = o.modifiers.new('s', 'SMOOTH'); m.iterations = 4; m.factor = 0.5; bpy.ops.object.modifier_apply(modifier='s')
    for v in o.data.vertices:                                                         # the cuff's ribs again (the remesh softened them)
        if v.co.x < Lm*0.255 and v.co.x > 0.04:
            a_ = math.atan2(v.co.z, v.co.y); v.co += v.normal*(0.030*math.cos(a_*22))
    zt = max(v.co.z for v in o.data.vertices if v.co.x > Lm*0.55 or v.co.x < Lm*0.25); o.data.transform(Matrix.Translation((0, 0, -zt))); o.data.update()     # (the palm's top is the ledge; the thumb rises above it)
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1.0, 9000/max(1, len(o.data.polygons))); bpy.ops.object.modifier_apply(modifier='d')
    m = o.modifiers.new('t', 'TRIANGULATE'); bpy.ops.object.modifier_apply(modifier='t'); o.select_set(False); o.name = name
    return o
def mcol(Lm):
    def f(i, v, n_):
        X = v.x; b = max(0.0, min(1.0, (X - Lm*0.16)/0.06))*max(0.0, min(1.0, (Lm*0.225 - X)/0.06))
        r = (0.66, 0.08, 0.12) if X < Lm*0.26 else (0.84, 0.11, 0.15)
        return tuple(r[q] + ((0.95, 0.94, 0.90)[q] - r[q])*b for q in range(3))
    return f
def place_mitten(o, cuff, fdir, flip_thumb):
    """cuff: where its cuff end sits (top at the ledge); fdir: +1 fingers toward +x, -1 toward -x; thumb toward the path (-y)"""
    M = Matrix.Identity(4)
    if fdir < 0: M = Matrix.Rotation(math.pi, 4, 'Z')                                  # turned round: fingers to -x, thumb then to +y ...
    if fdir < 0: M = Matrix.Scale(-1, 4, Vector((0, 1, 0))) @ M                        # ... mirrored back so the thumb still comes out toward the path
    o.data.transform(Matrix.Translation(cuff) @ M)
    if fdir < 0: o.data.flip_normals()
    o.data.update()
PIV = {}
LmL = 5.0; zL = ztop('mL'); cuffL = Vector((LG['mL']['c1'] + 1 + 0.5, 0.1, zL)); mL = mitten2('sm_mitL', LmL); place_mitten(mL, cuffL, -1, False)
finish(mL, 'sm_knit@mL', mcol(LmL), sharp=0, ao=False, uvf=lambda v: (v.x*0.9, (v.y + v.z)*1.2)); PIV['mL'] = cuffL
zR = ztop('mR'); cuffR = Vector((LG['mR']['c0'] - 0.5, 0.1, zR)); mR = mitten2('sm_mitR', LmL); place_mitten(mR, cuffR, 1, False)
finish(mR, 'sm_knit@mR', mcol(LmL), sharp=0, ao=False, uvf=lambda v: (v.x*0.9, (v.y + v.z)*1.2)); PIV['mR'] = cuffR
# (the mittens' colours were made along their own X before they were turned; recolour by distance from the cuff)
for o_, cf in ((mL, cuffL), (mR, cuffR)):
    me = o_.data; ca = me.color_attributes['Col']; f_ = mcol(LmL)
    ca.data.foreach_set('color', np.array([(*f_(0, Vector((abs(v.co.x - cf.x), 0, 0)), None), 1.0) for v in me.vertices], float).ravel())
# ---- the arms: clean branches, gently bent at the elbow, tapering from the shoulder into the cuff; one short twig off each ----
C1 = Vector((CX, 4.6, -31.4))
def arm(name, sh_dir, cuff, seed):
    """(Eric: "Arms fucking outright like a snowman. With gloves outright on them"; "Sticks for the arms") a straight stick out of
    his side into the mitten's cuff: one straight piece, round, an even slight taper, no bend, no twist, no knots"""
    sh = C1 + Vector(sh_dir).normalized()*3.3; cin = cuff + Vector((0.0, 0.0, -0.95)) + Vector((1 if cuff.x < CX else -1, 0, 0))*0.5
    path = [sh.lerp(cin, u/16) for u in range(17)]
    def sec(i, u): r = 0.50 + (0.38 - 0.50)*u; return [(r*math.cos(q/16*6.2832), r*math.sin(q/16*6.2832)) for q in range(16)]
    return loft_path(name, path, sec, up=Vector((0, 0, 1)))
aL = arm('sm_armL', (-0.90, -0.40, -0.10), cuffL, 31); aR = arm('sm_armR', (0.90, -0.40, 0.10), cuffR, 33)
[o_.select_set(o_ in (aL, aR)) for o_ in bpy.data.objects]; bpy.context.view_layer.objects.active = aL; bpy.ops.object.join()
finish(aL, 'sm_wood@s', lambda i, v, n: (0.40, 0.29, 0.21), sharp=0, ao=False)
zb = ztop('ball'); BC = Vector(((LG['ball']['c0'] + LG['ball']['c1'] + 1)/2, 0.3, zb - 1.75)); sb = ball('sm_snowball', tuple(BC), 1.75, 7, sq=1.0)
finish(sb, 'sm_snow@ball', snowcol, uvs=4.0, sharp=0, ao=False); PIV['ball'] = BC + Vector((0, 0, 1.75))
PIV['tail'] = Vector((CX - 1.0, 0.5, zt_)); PIV['knot'] = Vector((CX, 0.85, zk)); PIV['nose'] = Vector((CX + 0.4, 1.6, z5)); PIV['hat'] = HP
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
preview(os.path.join(OUT, 'snowman_preview.png'), [(EX['at']['snowman']['x'], -48, -26, 86, 0), (EX['at']['snowman']['x'] + 26, -38, -22, 84, 34), (EX['at']['snowman']['x'] + 3, -10, -25, 90, 12)], res=(520, 640), tex=False)
