"""Small mesh kit for the Supermarket world. Game space: x = column, d = depth away from the camera, u = up (= -row).
Every builder returns (V[n,3] in local x,d,u, F[m,3], C[n,3] colour, A[n] ao) ready to place."""
import numpy as np, math

def rng(seed): return np.random.default_rng(seed)

def rot_x(a): c, s = math.cos(a), math.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def rot_y(a): c, s = math.cos(a), math.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rot_z(a): c, s = math.cos(a), math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def euler(yaw=0, pitch=0, roll=0):
    """yaw about up (u, index 2), pitch about x, roll about d"""
    return rot_z(yaw) @ rot_x(pitch) @ rot_y(roll)

def smooth_noise(P, seed=0, freq=1.0):
    """cheap smooth value noise from a few random sines, P [n,3] -> [n] in about -1..1"""
    r = rng(seed); out = np.zeros(len(P))
    for k in range(6):
        w = r.normal(size=3) * freq * (1 + k * 0.6); ph = r.uniform(0, 6.283)
        out += np.sin(P @ w + ph) / (1 + k * 0.5)
    return out / 2.6

class Part:
    """one piece of geometry: verts, tris, colour, ao"""
    def __init__(self, V, F, C=None, A=None, UV=None):
        self.V = np.asarray(V, float); self.F = np.asarray(F, np.int64).reshape(-1, 3)
        n = len(self.V)
        self.C = np.ones((n, 3)) if C is None else (np.broadcast_to(np.asarray(C, float), (n, 3)).copy())
        self.A = np.ones(n) if A is None else np.broadcast_to(np.asarray(A, float), (n,)).copy()
        self.UV = None if UV is None else np.asarray(UV, float).reshape(n, 2).copy()
    def copy(self): return Part(self.V.copy(), self.F.copy(), self.C.copy(), self.A.copy(), None if self.UV is None else self.UV.copy())
    def xf(self, M=None, t=None, s=None):
        p = self.copy()
        if s is not None: p.V = p.V * np.asarray(s, float)
        if M is not None: p.V = p.V @ np.asarray(M).T
        if t is not None: p.V = p.V + np.asarray(t, float)
        if s is not None and np.prod(np.broadcast_to(np.asarray(s, float), (3,))) < 0: p.F = p.F[:, ::-1]
        return p
    def tint(self, c): p = self.copy(); p.C = np.clip(p.C * np.asarray(c, float), 0, 1); return p
    def shade(self, k): p = self.copy(); p.A = np.clip(p.A * k, 0, 1); return p

def join(parts):
    Vs, Fs, Cs, As, UVs = [], [], [], [], []; o = 0; anyuv = any(getattr(p, "UV", None) is not None for p in parts)
    for p in parts:
        Vs.append(p.V); Fs.append(p.F + o); Cs.append(p.C); As.append(p.A); o += len(p.V)
        if anyuv: UVs.append(p.UV if p.UV is not None else np.zeros((len(p.V), 2)))
    if not Vs: return Part(np.zeros((0, 3)), np.zeros((0, 3), int))
    return Part(np.vstack(Vs), np.vstack(Fs), np.vstack(Cs), np.concatenate(As), np.vstack(UVs) if anyuv else None)

# ---------------------------------------------------------------- primitives
def grid_faces(nu, nv, wrap_u=True, flip=False):
    """quads of an (nu x nv) vertex grid, index = i*nv + j, i around (u), j along (v)"""
    F = []
    iu = nu if wrap_u else nu - 1
    for i in range(iu):
        i2 = (i + 1) % nu
        for j in range(nv - 1):
            a, b, c, d = i * nv + j, i2 * nv + j, i2 * nv + j + 1, i * nv + j + 1
            F += [[a, b, c], [a, c, d]] if not flip else [[a, c, b], [a, d, c]]
    return np.array(F, np.int64)

def revolve(profile, n=20, radial=None, axis_up=True):
    """profile: list of (r, z) bottom to top (r 0 at the poles is fine). radial(theta, t, r, z) -> r multiplier.
    returns Part plus (theta, t) per vertex"""
    prof = np.asarray(profile, float); m = len(prof)
    th = np.linspace(0, 2 * math.pi, n + 1)                               # a seam column, so a skin can wrap
    seg = np.hypot(np.diff(prof[:, 0]), np.diff(prof[:, 1])); arc = np.concatenate([[0], np.cumsum(seg)]); arc = arc / max(arc[-1], 1e-9)
    TH, T = np.meshgrid(th, np.linspace(0, 1, m), indexing='ij'); _, AR = np.meshgrid(th, arc, indexing='ij')
    R = np.broadcast_to(prof[:, 0], (n + 1, m)).copy(); Z = np.broadcast_to(prof[:, 1], (n + 1, m)).copy()
    if radial is not None: R = R * radial(TH % (2 * math.pi), T, R, Z)
    R[-1] = R[0]
    V = np.stack([R * np.cos(TH), R * np.sin(TH), Z], -1).reshape(-1, 3)
    F = grid_faces(n + 1, m, False)
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    ok = np.linalg.norm(np.cross(b - a, c - a), axis=1) > 1e-9
    p = Part(V, F[ok], UV=np.stack([(TH / (2 * math.pi)).reshape(-1), AR.reshape(-1)], -1)); p.th = (TH % (2 * math.pi)).reshape(-1); p.t = T.reshape(-1)
    return weld(p, keep=('th', 't'))

def weld(p, tol=1e-6, keep=()):
    """merge coincident verts (poles) so normals come out smooth; a seam (same place, other uv) is kept"""
    key = np.round(p.V / tol).astype(np.int64)
    if p.UV is not None: key = np.concatenate([key, np.round(p.UV / 1e-5).astype(np.int64)], 1)
    _, idx, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    q = Part(p.V[idx], inv.reshape(-1)[p.F], p.C[idx], p.A[idx], None if p.UV is None else p.UV[idx])
    for k in keep: setattr(q, k, getattr(p, k)[idx])
    a, b, c = q.F[:, 0], q.F[:, 1], q.F[:, 2]
    q.F = q.F[(a != b) & (b != c) & (a != c)]
    return q

def tube(path, radii, n=8, section=None, caps=True):
    """a tube along path [k,3]; radii [k]; section(theta) -> radius multiplier"""
    P = np.asarray(path, float); k = len(P); radii = np.broadcast_to(np.asarray(radii, float), (k,))
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12
    ref = np.array([0.0, 0, 1.0])
    if abs(T[0] @ ref) > 0.9: ref = np.array([1.0, 0, 0])
    N = np.zeros_like(P); B = np.zeros_like(P)
    n0 = np.cross(T[0], ref); n0 /= np.linalg.norm(n0); N[0] = n0; B[0] = np.cross(T[0], n0)
    for i in range(1, k):        # parallel transport
        v = N[i - 1] - T[i] * (N[i - 1] @ T[i]); v /= np.linalg.norm(v) + 1e-12; N[i] = v; B[i] = np.cross(T[i], v)
    th = np.linspace(0, 2 * math.pi, n + 1)
    sec = np.ones(n + 1) if section is None else section(th % (2 * math.pi)); sec[-1] = sec[0]
    V = np.zeros((n + 1, k, 3))
    for i in range(n + 1):
        V[i] = P + (N * math.cos(th[i]) + B * math.sin(th[i])) * (radii * sec[i])[:, None]
    V = V.reshape(-1, 3); F = grid_faces(n + 1, k, False, flip=True)
    tt = np.tile(np.linspace(0, 1, k), n + 1)
    p = Part(V, F, UV=np.stack([np.repeat(th / (2 * math.pi), k), tt], -1)); p.th = np.repeat(th % (2 * math.pi), k); p.t = tt
    if caps:
        parts = [p]
        for end, flip in ((0, False), (k - 1, True)):
            ring = [i * k + end for i in range(n)]
            Vc = np.vstack([V[ring], P[end:end + 1]]); Fc = [[i, (i + 1) % n, n] if not flip else [(i + 1) % n, i, n] for i in range(n)]
            parts.append(Part(Vc, Fc, UV=np.tile([0.5, float(end > 0)], (n + 1, 1))))
        q = join(parts); q.th = np.concatenate([p.th, np.zeros(2 * (n + 1))]); q.t = np.concatenate([p.t, np.zeros(n + 1), np.ones(n + 1)])
        return weld(q, keep=('th', 't'))
    return p

def box(hx, hd, hu, bevel=0.0):
    """a hard-edged box centred at 0 (unshared corners so its faces stay flat); bevel>0 chamfers the edges"""
    if bevel <= 0:
        V, F = [], []
        for ax in range(3):
            for sg in (-1, 1):
                a1, a2 = (ax + 1) % 3, (ax + 2) % 3; h = [hx, hd, hu]; o = len(V)
                for s1, s2 in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    v = [0, 0, 0]; v[ax] = sg * h[ax]; v[a1] = s1 * h[a1]; v[a2] = s2 * h[a2]; V.append(v)
                F += [[o, o + 1, o + 2], [o, o + 2, o + 3]] if sg > 0 else [[o, o + 2, o + 1], [o, o + 3, o + 2]]
        return Part(V, F)
    # chamfered: 6 inset faces + 12 edge strips + 8 corner tris, all flat
    b = bevel; h = np.array([hx, hd, hu]); V, F = [], []
    def quad(pts, flip=False):
        o = len(V); V.extend(pts); F.extend([[o, o + 1, o + 2], [o, o + 2, o + 3]] if not flip else [[o, o + 2, o + 1], [o, o + 3, o + 2]])
    def corner(sx, sd, su, ax):   # the point on face 'ax' nearest corner (sx,sd,su)
        s = np.array([sx, sd, su], float); p = s * (h - b); p[ax] = s[ax] * h[ax]; return p
    for ax in range(3):
        a1, a2 = (ax + 1) % 3, (ax + 2) % 3
        for sg in (-1, 1):
            pts = []
            for s1, s2 in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                s = [0, 0, 0]; s[ax] = sg; s[a1] = s1; s[a2] = s2; pts.append(corner(*s, ax))
            quad(pts, flip=sg < 0)
    for ax in range(3):            # edges running along ax
        a1, a2 = (ax + 1) % 3, (ax + 2) % 3
        for s1 in (-1, 1):
            for s2 in (-1, 1):
                def pt(sa, face):
                    s = [0, 0, 0]; s[ax] = sa; s[a1] = s1; s[a2] = s2; return corner(*s, face)
                pts = [pt(-1, a1), pt(1, a1), pt(1, a2), pt(-1, a2)]
                quad(pts, flip=(s1 * s2) < 0)
    for sx in (-1, 1):
        for sd in (-1, 1):
            for su in (-1, 1):
                o = len(V); V.extend([corner(sx, sd, su, 0), corner(sx, sd, su, 1), corner(sx, sd, su, 2)])
                F.append([o, o + 1, o + 2] if sx * sd * su > 0 else [o, o + 2, o + 1])
    return Part(V, F)

def sheet(fn, nu, nv, double=False):
    """a surface fn(u,v)->(x,d,u) on [0,1]^2"""
    U, Vv = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij')
    P = fn(U, Vv).reshape(-1, 3); F = grid_faces(nu, nv, False)
    uv = np.stack([U.reshape(-1), Vv.reshape(-1)], -1)
    p = Part(P, F, UV=uv); p.u = U.reshape(-1); p.v = Vv.reshape(-1)
    if double:
        q = Part(P, F[:, ::-1], UV=uv); j = join([p, q]); j.u = np.concatenate([p.u, p.u]); j.v = np.concatenate([p.v, p.v]); return j
    return p

def normals(p):
    N = np.zeros_like(p.V); a, b, c = p.V[p.F[:, 0]], p.V[p.F[:, 1]], p.V[p.F[:, 2]]
    fn = np.cross(b - a, c - a)
    for k in range(3): np.add.at(N, p.F[:, k], fn)
    return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)

def lerp(a, b, t): return np.asarray(a, float) + (np.asarray(b, float) - np.asarray(a, float)) * np.asarray(t)[..., None]
def sstep(a, b, x): t = np.clip((np.asarray(x) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def hexc(h): h = h.lstrip('#'); c = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]); return c ** 2.2 if False else c

def densify(prof, step):
    """add points along a revolve profile so color bands have rings to land on"""
    out = [prof[0]]
    for a, b in zip(prof[:-1], prof[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, int(L / step))
        for k in range(1, n + 1): t = k / n; out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out

def smooth_normals(V, F, tol=1e-5):
    """vertex normals that ignore seams: verts at the same place share one; where two faces back to back meet (a leaf,
    a sheet drawn both sides) their sum cancels, so each keeps its own side's"""
    key = np.round(V / tol).astype(np.int64); _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.reshape(-1)
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; fn = np.cross(b - a, c - a)
    own = np.zeros((len(V), 3))
    for k in range(3): np.add.at(own, F[:, k], fn)
    G = np.zeros((inv.max() + 1, 3)); Gm = np.zeros(inv.max() + 1)
    np.add.at(G, inv, own); np.add.at(Gm, inv, np.linalg.norm(own, axis=1))
    N = G[inv]; ok = np.linalg.norm(N, axis=1) > 0.5 * Gm[inv]
    N = np.where(ok[:, None], N, own)
    return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)
def atlas_uv(p, name, kind_u=None):
    """put a part's own (u, v) into an atlas cell"""
    from textures import uv_into
    _, uv = uv_into(name, p.UV[:, 0], p.UV[:, 1]); q = p.copy(); q.UV = uv; return q

_tube0=tube
def tube(path,radii,n=8,section=None,caps=True):
    """the old tube, its faces always looking out"""
    p=_tube0(path,radii,n,section,caps); P=np.asarray(path,float); a,b,c=p.V[p.F[:,0]],p.V[p.F[:,1]],p.V[p.F[:,2]]; N=np.cross(b-a,c-a); m=(a+b+c)/3
    seg=P[1:]-P[:-1]; L2=(seg**2).sum(1)+1e-12; t=np.clip(((m[:,None]-P[None,:-1])*seg[None]).sum(2)/L2,0,1); q=P[None,:-1]+t[...,None]*seg[None]; dd=((m[:,None]-q)**2).sum(2); k=dd.argmin(1); o=m-q[np.arange(len(m)),k]
    bad=(N*o).sum(1)<0; ends=np.abs((N*o).sum(1))<1e-9; bad&=~ends; tn=lambda v:v/(np.linalg.norm(v)+1e-12); e0,e1=tn(P[0]-P[1]),tn(P[-1]-P[-2]); nr=((m-P[0])**2).sum(1)<((m-P[-1])**2).sum(1); bad|=ends&(np.where(nr,N@e0,N@e1)<0); p.F[bad]=p.F[bad][:,::-1]; return p
