"""Mesh toolkit. Geometry is kept as per-vertex numpy arrays (GPU layout), Z up, front = -Y.
Provides primitives, SDF sculpting (meshed by OpenVDB), hair/fur strands, skin weights, GLB export."""
import bpy, os, json, struct, math
import numpy as np
ROOT = os.environ["SS_ROOT"]; ASSETS = os.path.join(ROOT, "public", "assets")
R = np.random.default_rng(1893)
# metres covered by one texture tile
TILE = dict(floor=2.4, timber=1.1, pine=.7, brick=1.15, plaster=2.6, iron=.9, steel=.6, paint=.9, felt=.30, leather=.35, skin=.16, concrete=2.0, snowfield=2.6)

def col(h):
    """'#rrggbb' sRGB -> linear rgb"""
    if not isinstance(h, str): return np.array(h, float)
    c = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def norm(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def T(x=0, y=0, z=0): M = np.eye(4); M[:3, 3] = (x, y, z); return M
def Rx(a): c, s = math.cos(a), math.sin(a); M = np.eye(4); M[1:3, 1:3] = [[c, -s], [s, c]]; return M
def Ry(a): c, s = math.cos(a), math.sin(a); M = np.eye(4); M[0, 0] = c; M[0, 2] = s; M[2, 0] = -s; M[2, 2] = c; return M
def Rz(a): c, s = math.cos(a), math.sin(a); M = np.eye(4); M[:2, :2] = [[c, -s], [s, c]]; return M
def S(x, y=None, z=None): return np.diag([x, x if y is None else y, x if z is None else z, 1.])

class Geo:
    def __init__(s): s.V, s.N, s.UV, s.C, s.F, s.M, s.n, s.mats, s.J, s.W, s.stack = [], [], [], [], [], [], 0, [], [], [], [np.eye(4)]
    # transform stack ---------------------------------------------------------
    def at(s, *Ms):
        M = s.stack[-1]
        for m in Ms: M = M @ m
        s.stack.append(M); return s
    def __enter__(s): return s
    def __exit__(s, *a): s.stack.pop()
    def mat(s, m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def add(s, V, N, UV, C, F, mat, J=None, W=None):
        """F: (k,3) triangles."""
        M = s.stack[-1]; V = np.asarray(V, float) @ M[:3, :3].T + M[:3, 3]
        N = norm(np.asarray(N, float) @ np.linalg.inv(M[:3, :3])); F = np.asarray(F, int)
        if np.linalg.det(M[:3, :3]) < 0: F = F[:, ::-1]
        C = np.asarray(C, float); C = np.broadcast_to(C, (len(V), 3)) if C.ndim == 1 else C
        s.V.append(V); s.N.append(N); s.UV.append(np.asarray(UV, float)); s.C.append(np.array(C)); s.F.append(F + s.n)
        s.M.append(np.full(len(F), s.mat(mat)))
        s.J.append(np.zeros((len(V), 4), int) if J is None else J); s.W.append(np.tile([1., 0, 0, 0], (len(V), 1)) if W is None else W)
        s.n += len(V)
    def arrays(s): return [np.concatenate(a) for a in (s.V, s.N, s.UV, s.C, s.F, s.M, s.J, s.W)]
    def tris(s): return sum(len(f) for f in s.F)
    # primitives --------------------------------------------------------------
    def tint(s, c, var): return np.clip(col(c) * (1 + R.uniform(-var, var)), 0, 1.6)
    def box(s, size, c=(0, 0, 0), mat="timber", color="#ffffff", bevel=.008, rot=None, var=.12, uv=None):
        """Chamfered box with face-weighted normals. Grain follows the longest side."""
        h = np.array(size, float) / 2; b = min(bevel, h.min() * .8); V, N, UV, idx = [], [], [], {}
        long = int(np.argmax(h)); tile = uv or TILE.get(mat, 1); off = R.random(2)
        for ax in range(3):
            for sg in (-1, 1):
                o = [a for a in range(3) if a != ax]
                for i in (-1, 1):
                    for j in (-1, 1):
                        p = np.zeros(3); p[ax] = sg * h[ax]; p[o[0]] = i * (h[o[0]] - b); p[o[1]] = j * (h[o[1]] - b)
                        n = np.zeros(3); n[ax] = sg; idx[(ax, sg, *([i, j] if True else []))] = len(V)
                        V.append(p); N.append(n)
                        a, c2 = (o if (o[0] == long or long == ax) else o[::-1]); UV.append([p[a] / tile + off[0], p[c2] / tile + off[1]])
        def vid(ax, sgn):  # vertex belonging to face ax at the corner sgn
            o = [a for a in range(3) if a != ax]; return idx[(ax, sgn[ax], sgn[o[0]], sgn[o[1]])]
        F = []; V = np.array(V); N = np.array(N)
        def tri(a, b_, c_):
            n = np.cross(V[b_] - V[a], V[c_] - V[a]); F.append((a, b_, c_) if n @ (N[a] + N[b_] + N[c_]) > 0 else (a, c_, b_))
        def quad(a, b_, c_, d): tri(a, b_, c_); tri(a, c_, d)
        for ax in range(3):
            o = [a for a in range(3) if a != ax]
            for sg in (-1, 1):
                q = []
                for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    g = [0] * 3; g[ax] = sg; g[o[0]] = i; g[o[1]] = j; q.append(vid(ax, g))
                quad(*q)
            for i in (-1, 1):
                for j in (-1, 1):
                    a = [0] * 3; a[o[0]] = i; a[o[1]] = j; b2 = list(a); a[ax] = -1; b2[ax] = 1
                    quad(vid(o[0], a), vid(o[0], b2), vid(o[1], b2), vid(o[1], a))
        for i in (-1, 1):
            for j in (-1, 1):
                for k in (-1, 1): tri(*[vid(ax, (i, j, k)) for ax in range(3)])
        with s.at(T(*c), rot if rot is not None else np.eye(4)): s.add(V, N, UV, s.tint(color, var), F, mat)
    def lathe(s, prof, seg=24, c=(0, 0, 0), mat="paint", color="#ffffff", rot=None, sharp=.6, var=.06, colors=None, arc=1.0):
        """Revolve [(r,z),...] about Z. Points whose turn exceeds `sharp` rad get split normals."""
        P = np.array(prof, float); d = norm(np.diff(P, axis=0)); nn = np.stack([d[:, 1], -d[:, 0]], 1)
        pts, nrm, seg_of, L = [], [], [], np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        strips = []; cols = [col(x) for x in colors] if colors else None; VC = []
        for i in range(len(P)):
            if 0 < i < len(P) - 1:
                if math.acos(np.clip(nn[i - 1] @ nn[i], -1, 1)) > sharp or (cols is not None and not np.allclose(cols[i - 1], cols[i])):
                    pts += [i, i]; nrm += [nn[i - 1], nn[i]]; strips.append(len(pts) - 2); VC += [i - 1, i]; continue
                nrm.append(norm(nn[i - 1] + nn[i]))
            else: nrm.append(nn[0] if i == 0 else nn[-1])
            pts.append(i); VC.append(min(i, len(P) - 2))
        a = np.linspace(0, 2 * np.pi * arc, seg + 1); ca, sa = np.cos(a), np.sin(a); m = len(pts); pts = np.array(pts); nrm = np.array(nrm)
        r, z = P[pts, 0], P[pts, 1]; tile = TILE.get(mat, 1); rm = max(P[:, 0].max(), .01); off = R.random(2)
        V = np.stack([np.outer(ca, r), np.outer(sa, r), np.tile(z, (seg + 1, 1))], -1).reshape(-1, 3)
        N = np.stack([np.outer(ca, nrm[:, 0]), np.outer(sa, nrm[:, 0]), np.tile(nrm[:, 1], (seg + 1, 1))], -1).reshape(-1, 3)
        UV = np.stack([np.tile(L[pts] / tile, (seg + 1, 1)), np.repeat(a[:, None] * rm / tile, m, 1)], -1).reshape(-1, 2) + off
        F = []; split = set(strips)
        for j in range(m - 1):
            if j in split: continue
            for i in range(seg):
                A, B, C_, D = i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1
                if r[j] > 1e-6: F.append((A, B, C_) if r[j + 1] > 1e-6 else (A, B, D))
                if r[j + 1] > 1e-6: F.append((A, C_, D))
        t = s.tint(color, var); C = np.tile(np.array([cols[k] for k in VC]) * t, (seg + 1, 1)) if cols else t
        with s.at(T(*c), rot if rot is not None else np.eye(4)): s.add(V, N, UV, C, F, mat)
    def cyl(s, r, h, c=(0, 0, 0), seg=20, mat="paint", color="#ffffff", rot=None, bevel=.006, r2=None, var=.06):
        r2 = r if r2 is None else r2; b = min(bevel, r * .5, h * .4, max(r2, .002) * .5)
        s.lathe([(0, -h / 2), (r - b, -h / 2), (r, -h / 2 + b), (r2, h / 2 - b), (r2 - b, h / 2), (0, h / 2)], seg, c, mat, color, rot, .9, var)
    def ball(s, r, c=(0, 0, 0), seg=18, mat="paint", color="#ffffff", rot=None, sq=(1, 1, 1), var=.06):
        t = np.linspace(-np.pi / 2, np.pi / 2, seg // 2 + 1); M = S(*sq)
        s.lathe([(max(math.cos(a), 0) * r if abs(a) < 1.57 else 0, math.sin(a) * r) for a in t], seg, c, mat, color, (rot if rot is not None else np.eye(4)) @ M, 9, var)
    def tube(s, path, r, seg=10, mat="iron", color="#ffffff", closed=False, var=.06, cols=None, caps=True):
        P = np.array(path, float); n = len(P); r = np.broadcast_to(r, (n,)).astype(float); tile = TILE.get(mat, 1)
        t = norm(np.roll(P, -1, 0) - np.roll(P, 1, 0)) if closed else norm(np.gradient(P, axis=0))
        u = np.cross(t[0], [0, 0, 1.] if abs(t[0][2]) < .9 else [1., 0, 0]); u /= np.linalg.norm(u); us = []
        for k in range(n): u = u - (u @ t[k]) * t[k]; u /= np.linalg.norm(u); us.append(u)
        us = np.array(us); vs = np.cross(t, us); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        a = np.linspace(0, 2 * np.pi, seg + 1); N = us[:, None] * np.cos(a)[None, :, None] + vs[:, None] * np.sin(a)[None, :, None]
        V = P[:, None] + N * r[:, None, None]; UV = np.stack([np.repeat(L[:, None], seg + 1, 1) / tile, np.tile(a * r.max() / tile, (n, 1))], -1)
        F = []; m = seg + 1
        for i in range(n if closed else n - 1):
            i2 = (i + 1) % n
            for j in range(seg): F += [(i * m + j, i * m + j + 1, i2 * m + j + 1), (i * m + j, i2 * m + j + 1, i2 * m + j)]
        F = np.array(F); tc = s.tint(color, var); C = np.repeat(np.array([col(x) for x in cols]) * tc, m, 0) if cols is not None else tc
        s.add(V.reshape(-1, 3), N.reshape(-1, 3), UV.reshape(-1, 2), C, F, mat)
        if caps and not closed:
            for k, sg in ((0, -1), (n - 1, 1)):
                if r[k] < 1e-3: continue
                W = np.concatenate([V[k][:-1], P[k][None]]); f = [(j, (j + 1) % seg, seg) if sg < 0 else ((j + 1) % seg, j, seg) for j in range(seg)]
                f = np.array(f); nn = np.cross(W[f[0][1]] - W[f[0][0]], W[f[0][2]] - W[f[0][0]])
                if nn @ (t[k] * sg) < 0: f = f[:, ::-1]
                s.add(W, np.tile(t[k] * sg, (len(W), 1)), np.zeros((len(W), 2)), tc, f, mat)
    def poly(s, pts, depth, c=(0, 0, 0), mat="pine", color="#ffffff", rot=None, bevel=.004, var=.08):
        """Extruded 2D outline in XZ, thickness along Y. Uses Blender's curve fill for the caps."""
        cu = bpy.data.curves.new("p", "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = max(depth / 2 - bevel, 1e-4); cu.bevel_depth = bevel; cu.bevel_resolution = 0
        for ring in (pts if isinstance(pts[0][0], (list, tuple)) else [pts]):
            sp = cu.splines.new("POLY"); sp.points.add(len(ring) - 1); sp.use_cyclic_u = True
            for p, q in zip(sp.points, ring): p.co = (q[0], q[1], 0, 1)
        s._curve(cu, c, mat, color, rot, var)
    def text(s, body, size, depth=.004, c=(0, 0, 0), mat="paint", color="#ffffff", rot=None, align="CENTER", font=None, spacing=1.0, var=0, res=3):
        cu = bpy.data.curves.new("t", "FONT"); cu.body = body; cu.size = size; cu.extrude = depth / 2; cu.align_x = align; cu.align_y = "CENTER"; cu.space_line = spacing
        cu.resolution_u = res
        if font:
            p = os.path.join(os.environ.get("WINDIR", "C:/Windows"), "Fonts", font)
            if os.path.exists(p): cu.font = bpy.data.fonts.load(p, check_existing=True)
        s._curve(cu, c, mat, color, rot, var)
    def _curve(s, cu, c, mat, color, rot, var):
        o = bpy.data.objects.new("tmp", cu); bpy.context.scene.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o)
        V, F = mesh_arrays(me); bpy.data.meshes.remove(me)
        V = V[F].reshape(-1, 3); F = np.arange(len(V)).reshape(-1, 3); N = np.repeat(norm(np.cross(V[1::3] - V[::3], V[2::3] - V[::3])), 3, 0)
        tile = TILE.get(mat, 1); w = V.max(0) - V.min(0); UV = (V[:, :2] if w[0] >= w[1] else V[:, 1::-1]) / tile + R.random(2)
        with s.at(T(*c), rot if rot is not None else np.eye(4), Rx(math.pi / 2)): s.add(V, N, UV, s.tint(color, var), F, mat)
    def cloth(s, fn, nu, nv, mat, color, thick=0, var=0, cfn=None):
        """Parametric sheet fn(u,v)->xyz, u,v in 0..1. Double sided when thick>0."""
        v, u = np.meshgrid(np.linspace(0, 1, nv), np.linspace(0, 1, nu), indexing="ij"); P = np.stack(np.broadcast_arrays(*fn(u, v)), -1).astype(float)
        N = norm(np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0))); tile = TILE.get(mat, 1)
        lu = np.linalg.norm(np.diff(P, axis=1), axis=-1).sum(1).mean(); lv = np.linalg.norm(np.diff(P, axis=0), axis=-1).sum(0).mean(); UV = np.stack([u * lu / tile, v * lv / tile], -1).reshape(-1, 2)
        i = np.arange((nv - 1) * nu).reshape(nv - 1, nu)[:, :-1].ravel(); F = np.concatenate([np.stack([i, i + 1, i + nu + 1], 1), np.stack([i, i + nu + 1, i + nu], 1)])
        C = cfn(u, v).reshape(-1, 3) if cfn else s.tint(color, var); P = P.reshape(-1, 3); N = N.reshape(-1, 3)
        s.add(P + N * thick / 2, N, UV, C, F, mat); 
        if thick > 0: s.add(P - N * thick / 2, -N, UV, C, F[:, ::-1], mat)

def mesh_arrays(me):
    me.calc_loop_triangles(); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V)
    F = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", F); return V.reshape(-1, 3), F.reshape(-1, 3)

# --- strands (fur, hair, beard, needles) ---------------------------------------
def strands(g, P, D, Nrm, L, w, segs=3, droop=0., curl=0., c0="#777777", c1="#ffffff", cvar=.15, mat="fur", soft=.7, path=None, skin=None, seed=0, long=False):
    """Tapered ribbons rooted at P growing along D. Shading normals lean on the surface normal
    so that clumps read as soft volume. `path` (n,segs+1,3) overrides growth."""
    r = np.random.default_rng(seed + 7); n = len(P); L = np.broadcast_to(L, (n,)); w = np.broadcast_to(w, (n,)); t = np.linspace(0, 1, segs + 1)
    if path is None:
        cu = r.normal(0, 1, (n, 3)) * curl; path = P[:, None] + (D[:, None] + (cu[:, None] + np.array([0, 0, -droop])) * t[None, :, None]) * (t[None, :, None] * L[:, None, None])
    tan = norm(np.gradient(path, axis=1)); rnd = norm(Nrm + r.normal(0, .45, (n, 3))); side = norm(np.cross(tan, rnd[:, None]))
    prof = np.interp(t, [0, .3, 1], [.8, 1, 1]) if mat == "fur" else np.array([1 - x ** 1.7 for x in t]) * .92 + .08 * (t < .99); ww = (w[:, None] * prof[None]) * .5
    A = path - side * ww[..., None]; B = path + side * ww[..., None]; m = segs + 1
    V = np.concatenate([A, B], 1).reshape(-1, 3); nn = norm(np.cross(side, tan)); nn *= np.sign((nn * Nrm[:, None]).sum(-1, keepdims=True) + 1e-6)
    nn = norm(nn * (1 - soft) + Nrm[:, None] * soft); N = np.concatenate([nn, nn], 1).reshape(-1, 3)
    c0, c1 = col(c0) if isinstance(c0, str) else c0, col(c1) if isinstance(c1, str) else c1; k = (1 + r.uniform(-cvar, cvar, (n, 1, 1)))
    c0 = np.asarray(c0)[:, None] if np.ndim(c0) == 2 else c0; c1 = np.asarray(c1)[:, None] if np.ndim(c1) == 2 else c1
    cc = (c0 * (1 - t[None, :, None] ** .8) + c1 * t[None, :, None] ** .8) * k; cc = np.broadcast_to(cc, (n, m, 3)); C = np.concatenate([cc, cc], 1).reshape(-1, 3)
    UV = np.zeros((n, 2, m, 2)); co = r.integers(4, 8, n) if long else r.integers(0, 4, n); fl = r.integers(0, 2, n); UV[..., 1] = t * .985 + .005
    for k_ in (0, 1): UV[:, k_, :, 0] = ((co + np.where(fl == k_, .02, .98)) / 8)[:, None]
    UV = UV.reshape(-1, 2); base = np.arange(n)[:, None] * 2 * m; j = np.arange(segs); 
    f = np.concatenate([np.stack([j, j + m, j + m + 1], 1), np.stack([j, j + m + 1, j + 1], 1)[:None if mat == "fur" else -1]]); F = (base[:, :, None] + f[None]).reshape(-1, 3)
    J = W = None
    if skin: J, W = skin(V if skin.__name__ == "byvert" else np.repeat(P, 2 * m, 0))
    g.add(V, N, UV, np.clip(C, 0, 1), F, mat, J, W)

# --- SDF sculpting -------------------------------------------------------------
def smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
def smax(a, b, k): return -smin(-a, -b, k)
class Field:
    """Sampling grid with SDF helpers. d is the running distance field."""
    def __init__(s, lo, hi, vox, seed=0):
        s.lo, s.vox = np.array(lo, float), vox; n = np.ceil((np.array(hi) - s.lo) / vox).astype(int) + 1; s.n = n
        s.X, s.Y, s.Z = [a.astype(np.float32) for a in np.meshgrid(*[s.lo[i] + np.arange(n[i]) * vox for i in range(3)], indexing="ij")]; s.r = np.random.default_rng(seed)
    def ell(s, c, r, rot=None, X=None):
        x, y, z = (s.X if X is None else X) - c[0], s.Y - c[1], s.Z - c[2]
        if rot is not None: M = rot[:3, :3].T; x, y, z = [M[i, 0] * x + M[i, 1] * y + M[i, 2] * z for i in range(3)]
        q = np.sqrt((x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2); g = np.sqrt((x / r[0] ** 2) ** 2 + (y / r[1] ** 2) ** 2 + (z / r[2] ** 2) ** 2)
        return q * (q - 1) / np.maximum(g, 1e-5)
    def cap(s, a, b, ra, rb=None, X=None, ret_t=False):
        rb = ra if rb is None else rb; a, b = np.array(a, float), np.array(b, float); X = s.X if X is None else X; ba = b - a
        t = np.clip(((X - a[0]) * ba[0] + (s.Y - a[1]) * ba[1] + (s.Z - a[2]) * ba[2]) / (ba @ ba), 0, 1)
        d = np.sqrt((X - a[0] - ba[0] * t) ** 2 + (s.Y - a[1] - ba[1] * t) ** 2 + (s.Z - a[2] - ba[2] * t) ** 2) - (ra + (rb - ra) * t); return (d, t) if ret_t else d
    def noise(s, scale, octs=3, gain=.5):
        out = 0; amp = 1.
        for o in range(octs):
            cell = scale / 2 ** o; w = []; dims = []
            for i in range(3):
                x = np.arange(s.n[i]) * s.vox / cell + s.r.random(); k = np.floor(x).astype(int); f = x - k; f = f * f * (3 - 2 * f); M = np.zeros((s.n[i], k.max() + 2), np.float32)
                M[np.arange(len(x)), k] = 1 - f; M[np.arange(len(x)), k + 1] += f; w.append(M); dims.append(M.shape[1])
            L = s.r.uniform(-1, 1, dims).astype(np.float32); out = out + amp * np.einsum("ai,bj,ck,ijk->abc", *w, L, optimize=True); amp *= gain
        return out
    def sample(s, A, P):
        q = np.clip((P - s.lo) / s.vox, 0, s.n - 1.001); i = q.astype(int); f = q - i; o = 0
        for a in (0, 1):
            for b in (0, 1):
                for c in (0, 1):
                    o = o + A[i[:, 0] + a, i[:, 1] + b, i[:, 2] + c] * np.prod(np.where([a, b, c], f, 1 - f), 1)
        return o
    def grad(s, A, P, e=None):
        e = e or s.vox; return np.stack([s.sample(A, P + np.eye(3)[i] * e) - s.sample(A, P - np.eye(3)[i] * e) for i in range(3)], 1) / (2 * e)
    def mesh(s, d, target):
        """Isosurface -> decimated triangles, normals taken back from the field."""
        import openvdb
        g = openvdb.FloatGrid(1.0); b = s.vox * 4; g.copyFromArray(np.clip(d, -b, b).astype(np.float32)); pts, tr, qd = g.convertToPolygons(isovalue=0., adaptivity=0.)
        V = pts * s.vox + s.lo; f = np.concatenate([tr.astype(int), qd[:, [0, 1, 2]].astype(int), qd[:, [0, 2, 3]].astype(int)])
        me = bpy.data.meshes.new("sdf"); me.from_pydata(V.tolist(), [], f.tolist()); o = bpy.data.objects.new("sdf", me); bpy.context.scene.collection.objects.link(o)
        if len(f) > target:
            m = o.modifiers.new("d", "DECIMATE"); m.ratio = target / len(f); m2 = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); V, f = mesh_arrays(m2); bpy.data.meshes.remove(m2)
        bpy.data.objects.remove(o); bpy.data.meshes.remove(me); N = norm(s.grad(d, V)); fn = np.cross(V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]]); flip = (fn * N[f[:, 0]]).sum(1) < 0; f[flip] = f[flip][:, ::-1]
        return V, N, f
    def cavity(s, d, P, N, h=.012):
        """0 in creases, 1 on open surface."""
        o = 1.
        for k in (.4, 1., 2.2): o = np.minimum(o, np.clip(s.sample(d, P + N * h * k) / (h * k) * 1.05, 0, 1) * .75 + .25)
        return o
def cubeuv(V, N, tile):
    a = np.argmax(np.abs(N), 1); return np.where((a == 0)[:, None], V[:, [2, 1]], np.where((a == 1)[:, None], V[:, [2, 0]], V[:, [1, 0]])) / tile

# --- GLB writer ------------------------------------------------------------------
class GLB:
    """Minimal GLB container: static or skinned meshes, custom attributes, quantised normals."""
    def __init__(s): s.bin = bytearray(); s.j = dict(asset=dict(version="2.0", generator="santas-secret"), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], extensionsUsed=["KHR_mesh_quantization"], extensionsRequired=["KHR_mesh_quantization"]); s.mi = {}
    def acc(s, a, ctype, typ, target=None, normalized=False, mm=False):
        while len(s.bin) % 4: s.bin.append(0)
        a = np.ascontiguousarray(a); v = dict(buffer=0, byteOffset=len(s.bin), byteLength=a.nbytes)
        if target: v["target"] = target
        s.bin += a.tobytes(); s.j["bufferViews"].append(v); A = dict(bufferView=len(s.j["bufferViews"]) - 1, componentType=ctype, count=len(a), type=typ)
        if normalized: A["normalized"] = True
        if mm: A["min"], A["max"] = a.min(0).tolist(), a.max(0).tolist()
        s.j["accessors"].append(A); return len(s.j["accessors"]) - 1
    def material(s, n):
        if n not in s.mi: s.mi[n] = len(s.j["materials"]); s.j["materials"].append(dict(name=n))
        return s.mi[n]
    def node(s, name, root=True, **k):
        s.j["nodes"].append(dict(name=name, **k)); i = len(s.j["nodes"]) - 1
        if root: s.j["scenes"][0]["nodes"].append(i)
        return i
    def mesh(s, name, g, pos=(0, 0, 0), extra=None, skin=None, extras=None, uv2=None, parent=None):
        """g: Geo or arrays tuple. extra: dict name->(n,3|4) 0..1 arrays stored as normalised bytes."""
        V, N, UV, C, F, M, J, W = g.arrays() if isinstance(g, Geo) else g; mats = g.mats if isinstance(g, Geo) else extra.pop("_mats"); prims = []
        ax = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1)
        for mi in np.unique(M):
            f = F[M == mi]; u, inv = np.unique(f, return_inverse=True); f = inv.reshape(-1, 3); n8 = np.zeros((len(u), 4), np.int8); n8[:, :3] = np.round(norm(ax(N[u])) * 127)
            at = dict(POSITION=s.acc(ax(V[u]).astype(np.float32), 5126, "VEC3", 34962, mm=True)); at["NORMAL"] = s.acc(n8, 5120, "VEC3", 34962, True); s.j["accessors"][-1]["count"] = len(u); s.j["bufferViews"][-1]["byteStride"] = 4
            uv = UV[u].copy(); uv[:, 1] = -uv[:, 1]; at["TEXCOORD_0"] = s.acc(uv.astype(np.float32), 5126, "VEC2", 34962)
            if uv2 is not None: q = uv2[u].copy(); q[:, 1] = 1 - q[:, 1]; at["TEXCOORD_1"] = s.acc(np.round(np.clip(q, 0, 1) * 65535).astype(np.uint16), 5123, "VEC2", 34962, True)
            c = np.ones((len(u), 4)); c[:, :3] = np.sqrt(np.clip(C[u], 0, 1)); at["_TINT"] = s.acc(np.round(c * 255).astype(np.uint8), 5121, "VEC4", 34962, True)
            for k, a in (extra or {}).items():
                e = np.ones((len(u), 4)); e[:, :a.shape[1]] = a[u]; at[k] = s.acc(np.round(np.clip(e, 0, 1) * 255).astype(np.uint8), 5121, "VEC4", 34962, True)
            if skin is not None:
                w = W[u]; w = w / w.sum(1, keepdims=True); wb = np.round(w * 255).astype(int); wb[:, 0] += 255 - wb.sum(1); at["JOINTS_0"] = s.acc(J[u].astype(np.uint8), 5121, "VEC4", 34962); at["WEIGHTS_0"] = s.acc(wb.astype(np.uint8), 5121, "VEC4", 34962, True)
            prims.append(dict(attributes=at, indices=s.acc(f.ravel().astype(np.uint32), 5125, "SCALAR", 34963), material=s.material(g.mats[mi] if isinstance(g, Geo) else mats[mi])))
        s.j["meshes"].append(dict(name=name, primitives=prims)); k = dict(mesh=len(s.j["meshes"]) - 1)
        if skin is not None: k["skin"] = skin
        if any(pos): k["translation"] = [pos[0], pos[2], -pos[1]]
        if extras: k["extras"] = extras
        i = s.node(name, parent is None, **k)
        if parent is not None: s.j["nodes"][parent].setdefault("children", []).append(i)
        return i
    def skeleton(s, bones):
        """bones: [(name, parent|None, (x,y,z))]. Joints have identity rest rotation, so poses are in model axes."""
        ids = {}; pos = {n: np.array(p, float) for n, _, p in bones}; ax = lambda p: [p[0], p[2], -p[1]]
        for n, par, p in bones:
            ids[n] = s.node(n, par is None, translation=ax(pos[n] - (pos[par] if par else 0)))
            if par: s.j["nodes"][ids[par]].setdefault("children", []).append(ids[n])
        ib = np.tile(np.eye(4), (len(bones), 1, 1))
        for i, (n, _, p) in enumerate(bones): ib[i, 3, :3] = -np.array(ax(pos[n]))
        s.j.setdefault("skins", []).append(dict(joints=[ids[b[0]] for b in bones], inverseBindMatrices=s.acc(ib.reshape(-1, 16).astype(np.float32), 5126, "MAT4"))); return len(s.j["skins"]) - 1
    def save(s, path):
        while len(s.bin) % 4: s.bin.append(0)
        s.j["buffers"] = [dict(byteLength=len(s.bin))]; js = json.dumps(s.j, separators=(",", ":")).encode(); js += b" " * (-len(js) % 4)
        with open(path, "wb") as f: f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(js) + len(s.bin)) + struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", len(s.bin), 0x004E4942) + s.bin)
        print("wrote", os.path.basename(path), round(os.path.getsize(path) / 1e6, 2), "MB")

# --- preview in Blender -------------------------------------------------------------
def to_object(g, name="o", mats=None):
    V, N, UV, C, F, M, J, W = g.arrays() if isinstance(g, Geo) else g; me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    me.loops.add(len(F) * 3); me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, len(F) * 3, 3, dtype=np.int32))
    me.polygons.foreach_set("material_index", M.astype(np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); me.update(calc_edges=True)
    uv = me.uv_layers.new(name="UVMap"); uv.uv.foreach_set("vector", UV[F.ravel()].astype(np.float32).ravel()); ca = me.color_attributes.new("tint", "FLOAT_COLOR", "POINT"); ca.data.foreach_set("color", np.c_[C, np.ones(len(C))].astype(np.float32).ravel())
    me.normals_split_custom_set_from_vertices(N.astype(np.float32).tolist())
    for m in (mats or g.mats): me.materials.append(pbr(m))
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
EMIT = dict(glow=("#ffffff", 30), bulb=("#ffb45a", 14), ember=("#ff5a18", 6), window=("#5f86c8", 1.5), officeglass=("#ffb860", 2.5))
FLAT = dict(fur=.95, eye=.08, teeth=.35, needle=.8, snow=.9, black=.9, brass=.32, glass=.05, wet=.15)
def pbr(name):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "tint"
    if name in EMIT: b.inputs["Emission Color"].default_value = (*col(EMIT[name][0]), 1); b.inputs["Emission Strength"].default_value = EMIT[name][1]; b.inputs["Base Color"].default_value = (0, 0, 0, 1); return m
    if name in TILE:
        d = os.path.join(ASSETS, "tex"); tx = {}
        for k in "cnr":
            t = tx[k] = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f"{d}/{name}_{k}.webp", check_existing=True)
            if k != "c": t.image.colorspace_settings.name = "Non-Color"
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; nt.links.new(tx["c"].outputs[0], mx.inputs[6]); nt.links.new(at.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], b.inputs["Base Color"])
        nm = nt.nodes.new("ShaderNodeNormalMap"); nm.uv_map = "UVMap"; nt.links.new(tx["n"].outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], b.inputs["Normal"]); nt.links.new(tx["r"].outputs[0], b.inputs["Roughness"])
    elif name == "fur":
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(ASSETS, "tex", "hair.webp"), check_existing=True); t.image.alpha_mode = "CHANNEL_PACKED"; mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; nt.links.new(t.outputs[0], mx.inputs[6]); nt.links.new(at.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], b.inputs["Base Color"]); nt.links.new(t.outputs[1], b.inputs["Alpha"]); b.inputs["Roughness"].default_value = .9; b.inputs["Specular IOR Level"].default_value = .15
    else: nt.links.new(at.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = FLAT.get(name, .6)
    if name not in ("eye", "wet"): q = nt.nodes.new("ShaderNodeMath"); q.operation = "MULTIPLY"; q.use_clamp = True; q.inputs[1].default_value = 12; nt.links.new(at.outputs[2], q.inputs[0]); nt.links.new(q.outputs[0], b.inputs["Specular IOR Level"])   # as in the game: pitch black has no shine
    if name in ("iron", "steel", "brass"): b.inputs["Metallic"].default_value = .85
    return m
def render(path, cam, look, lens=50, size=(900, 1100), lights=(), world=(.02, .022, .03), engine="BLENDER_EEVEE", samples=32, exposure=0):
    from mathutils import Vector
    sc = bpy.context.scene; sc.render.engine = engine; sc.render.resolution_x, sc.render.resolution_y = size; sc.world = sc.world or bpy.data.worlds.new("w"); sc.world.use_nodes = True; sc.world.node_tree.nodes["Background"].inputs[0].default_value = (*world, 1)
    c = bpy.data.objects.get("cam") or bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); 
    if c.name not in sc.collection.objects: sc.collection.objects.link(c)
    c.data.lens = lens; c.data.clip_start = .02; c.location = cam; c.rotation_euler = (Vector(look) - Vector(cam)).to_track_quat("-Z", "Y").to_euler(); sc.camera = c
    for o in [o for o in bpy.data.objects if o.name.startswith("pl_")]: bpy.data.objects.remove(o)
    for p, e, cl, sz in lights:
        l = bpy.data.lights.new("pl_", "AREA"); l.energy = e; l.color = col(cl); l.size = sz; o = bpy.data.objects.new("pl_", l); o.location = p; o.rotation_euler = (Vector(look) - Vector(p)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o)
    sc.view_settings.view_transform = "AgX"; sc.view_settings.exposure = exposure; sc.render.image_settings.file_format = "PNG"; sc.render.filepath = path; bpy.ops.render.render(write_still=True)
def clear(): bpy.ops.wm.read_factory_settings(use_empty=True)
