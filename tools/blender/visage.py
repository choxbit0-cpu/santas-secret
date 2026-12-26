"""The other Santa's face. An old man's, starved, with the mouth hanging open. The game lets the jaw down the rest of the way when he comes for you. Run alone it draws only the head: visage.py out.png [side.png]"""
import sys, os, math, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo import *
from santa_util import ss, lerp, surf
G_ = .058                                                                                    # how far the jaw has come down
EYE = (.0305, -.0575, .0075); LIPZ = -.056; CH = -.112 - G_; MB = -.098 - G_                 # chin, bottom of the mouth

def sculpt(vox=.0021):
    f = Field((-.105, -.150, -.330), (.105, .125, .135), vox, 21); X, Y, Z = f.X, f.Y, f.Z; AX = np.abs(X); g = G_
    n1, n2, n3 = f.noise(.045, 3), f.noise(.014, 2), f.noise(.005, 1); el = lambda c, r, rot=None: f.ell(c, r, rot, AX); cp = lambda a, b, ra, rb=None: f.cap(a, b, ra, rb, AX)
    h = el((0, .020, .040), (.0675, .088, .082)); h = smax(h, -el((.105, -.040, .034), (.034, .052, .046)), .022)                                                    # skull, temples gone in
    h = smin(h, cp((.007, -.0785, .0205), (.032, -.0720, .0300), .0066, .0068), .024); h = smin(h, cp((.032, -.0705, .0290), (.055, -.044, .0200), .0068, .0050), .024)      # one long shelf of brow, low in the middle
    h = smin(h, el((0, -.0510, -.030), (.0320, .0350, .038)), .026)                                                                                                    # the teeth push the face out
    h = smin(h, cp((.026, -.073, -.0205), (.048, -.055, -.0165), .0072, .0066), .022); h = smin(h, cp((.048, -.055, -.0165), (.0610, -.012, -.0060), .0062, .0050), .018)       # cheekbone, one clean edge running back to the ear
    # the jaw: two struts and a chin, and what skin there is hung between them
    a, b, c = (.0565, .004, -.030), (.0500, -.012, -.060 - g * .62), (.0125, -.066, -.112 - g)
    h = smin(h, cp(a, b, .0088, .0092), .022); h = smin(h, cp(b, c, .0088, .0100), .020); h = smin(h, el((0, -.071, -.112 - g), (.0190, .0135, .0150)), .016); h = smax(h, -f.cap((0, -.090, -.108 - g), (0, -.086, -.122 - g), .0022), .006)
    sk = [((.0460, -.050, -.026), (.0385, -.050, -.090 - g * .55)), ((.0500, -.030, -.026), (.0430, -.030, -.082 - g * .55)), ((.0385, -.050, -.090 - g * .55), (.0220, -.062, -.104 - g))]
    for p, q in sk: h = smin(h, cp(p, q, .0086, .0080), .026)
    h = smax(h, -el((.0830, -.056, -.058 - g * .22), (.0290, .036, .034 + g * .26), Ry(.08)), .026)                                                                      # cheeks: nothing in them
    # sockets, then lids, then the slit between the lids
    h = smax(h, -el((.0315, -.108, .0055), (.0215, .054, .0170), Ry(.10)), .010); lid = el(EYE, (.0158, .0152, .0152)); h = smin(h, lid, .0050); h = smin(h, cp((.0165, -.0735, .0150), (.0445, -.0630, .0215), .0022, .0018), .0050)
    sl = el((EYE[0] + .0004, -.0770, EYE[2] + .0002), (.0136, .0190, .0092), Ry(.24)); h = smax(h, -np.maximum(sl, Y + .0585), .0018)
    for p, q, r0, r1 in (((.0150, -.0775, .0205), (.0440, -.0665, .0185), .0013, .0009), ((.0160, -.0800, -.0085), (.0450, -.0630, -.0090), .0013, .0008), ((.0190, -.0800, -.0150), (.0430, -.0640, -.0155), .0011, .0006), ((.0500, -.0520, .0070), (.0585, -.0360, .0110), .0009, .0004), ((.0500, -.0510, .0020), (.0585, -.0350, .0010), .0009, .0004)): h = smax(h, -cp(p, q, r0, r1), .0035)
    # nose: long, thin, broken once
    h = smin(h, f.cap((0, -.0800, .0200), (.0004, -.0915, .0010), .0044, .0048), .012); h = smin(h, f.cap((.0004, -.0915, .0010), (0, -.0990, -.0205), .0046, .0054), .009); h = smin(h, el((.0074, -.0890, -.0205), (.0048, .0092, .0052)), .0060)
    h = smax(h, -el((.0044, -.0945, -.0255), (.0030, .0066, .0050)), .0020); h = smax(h, -cp((.0155, -.0920, -.0140), (.0300, -.0750, -.0400), .0016, .0014), .0070); h = smax(h, -cp((.0300, -.0750, -.0400), (.0375, -.0600, -.0850), .0014, .0006), .0060)
    # the mouth. Broad under the nose, a little narrower at the bottom, flat where the teeth are
    zt, zb = LIPZ, -.098 - g; zc, hz = (zt + zb) / 2, (zt - zb) / 2; v = np.clip((Z - zc) / hz, -1.3, 1.3); W = .0325 - .0050 * v ** 2 + .0030 * v - .0022 * np.maximum(-v, 0); q = (np.abs(AX / W) ** 2.6 + np.abs(v) ** 3.2 + 1e-9) ** (1 / 2.8); mouth = (q - 1) * .030 + .0016 * n1 + .0007 * n2
    h = h - .0016 * np.exp(-((mouth - .0030) / .0030) ** 2) * (Y < -.035)                                                                                             # lips, what is left of them
    h = smax(h, -np.maximum(mouth, Y + .022 + .10 * np.maximum(np.abs(v) - .75, 0)), .0030)
    ang = np.arctan2(X / .03, (Z - zc) / hz); near = np.exp(-(np.maximum(mouth, 0) / .0135) ** 2) * (Y < -.02); h = h + (.0006 * np.cos(ang * 23 + n1 * 3.2) + .0004 * np.cos(ang * 51 + n2 * 2)) * near * ss(-.0005, .003, mouth)     # and it is cracked all the way round
    front = ss(-.02, -.05, Y); h = h + front * ss(.030, .040, Z) * .0005 * np.sin(Z * 720 + 3.2 * n1 + 60 * X ** 2 * 10)                                                     # forehead
    dr = ss(.004, .016, mouth) * ss(-.045, -.075, Z) * ss(.0, -.02, Y); h = h + dr * .0010 * np.sin(AX * 760 + 1.8 * n1 + Z * 12)                                       # skin pulled long
    h = smin(h, el((.0690, .012, -.002), (.0060, .0170, .0270), Rz(.35)), .006)
    neck = f.cap((0, .038, -.05), (0, .050, -.330), .028, .034); neck = smin(neck, cp((.030, .010, -.090), (.012, .018, -.330), .0056, .0060), .010); neck = smin(neck, f.ell((0, .006, -.235), (.0085, .0100, .0150)), .008); h = np.minimum(h, neck)
    return f, h + n1 * .0011 * ss(-.10, -.05, Z) + n2 * .0006 + np.abs(n3) * .0005, mouth, sl, lid, (n1, n2, n3)

def tint(f, h, V, N, mouth, sl, lid, n):
    n1, n2, n3 = n; s1, s2, s3 = (f.sample(q, V) for q in n); ax = np.abs(V[:, 0]); y, z = V[:, 1], V[:, 2]; m = f.sample(mouth, V); e = f.sample(sl, V); fr = ss(-.015, -.045, y); mix = lambda C, c, k: lerp(C, col(c), np.clip(k, 0, 1))
    C = lerp(col("#b3b8be"), col("#eef3f5"), ss(-.7, .7, s1)); C = mix(C, "#c9c0bd", ss(.2, 1.0, s2) * .25); C = mix(C, "#85878f", ss(.35, 1.1, -s1 + .4 * s2) * .45)
    C = mix(C, "#4d4a56", ss(.91, .985, 1 - np.abs(f.sample(f.noise(.030, 2), V))) * .34 * ss(-.20, -.05, z))                                                          # veins
    ey = np.exp(-(((ax - .0315) / .0215) ** 2 + ((z - .0050) / .0190) ** 2) ** 1.5) * fr; C = mix(C, "#1c1418", ey * .93); C = mix(C, "#6b1c17", np.exp(-((e - .0010) / .0016) ** 2) * fr * .70); C = mix(C, "#0a0506", ss(.0004, -.0012, e) * fr)
    C = mix(C, "#54403c", np.exp(-(((ax - .050) / .016) ** 2 + ((z + .085) / .060) ** 2)) * .45)                                                                   # the hollows
    C = mix(C, "#7c4a42", np.exp(-(((V[:, 0]) / .010) ** 2 + ((z + .019) / .012) ** 2)) * (y < -.087) * .45)                                                        # cold nose
    C = mix(C, "#3a100e", ss(.0085, .0012, m + .0022 * s2) * fr * .92); C = mix(C, "#120405", ss(.0016, -.0006, m) * ss(.01, -.02, y))
    chin = ss(MB + .024, MB + .004, z + .010 * s1) * ss(-.02, -.05, y) * ss(.040, .015, ax); C = mix(C, "#3f0c0a", chin * .80); run = ss(.30, .85, np.sin(V[:, 0] * 260 + s1 * 2.2) * .5 + .5 + .35 * s2) * fr * (m > .002) * ss(.030, .012, ax); C = mix(C, "#4a0d0a", run * ss(MB + .02, MB, z) * .8)
    for sx in (-1, 1): C = mix(C, "#100607", np.exp(-((V[:, 0] - sx * (.0300 + .0025 * np.sin(z * 90 + sx)) - .05 * sx * np.maximum(-z - .03, 0)) / (.0022 + .0012 * np.sin(z * 150 + sx * 2))) ** 2) * ss(-.004, -.012, z) * ss(-.135 - .03 * sx, -.07, z) * fr * .85)     # what has run out of the eyes
    C = mix(C, "#3b332c", ss(.4, 1.2, s1 - .3 * s2) * ss(.02, .05, z) * .5); C = mix(C, "#2c2420", ss(.15, 1.1, s2 + .5 * s1) * .35 * ss(-.10, .05, -y)); return np.clip(C, 0, 1) * .74 * (.35 + .65 * f.cavity(h, V, N, .006) ** 1.6)[:, None] * (f.cavity(h, V, N, .020) ** .5)[:, None]

def tooth(g, M, w, L, th, c, root="#3a1a12", point=0.):
    """A flat front, a rounded edge, brown where it goes in."""
    zs = np.array([-.30, .0, .35, .75, .93, 1.0]); ws = np.array([.72, .86, .98, 1.0 - .45 * point, .86 - .55 * point, .55 - .45 * point]); k = 8; a = np.arange(k) / k * 2 * np.pi + .39; cs, sn = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .6, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .6
    V = np.concatenate([np.stack([cs * w * .5 * u, sn * th * .5 * (1 - .25 * z), 0 * a - z * L], 1) for z, u in zip(zs, ws)] + [[[0, 0, -L * 1.02]]]); F = []; m = len(zs)
    for i in range(m - 1):
        for j in range(k): p, q = i * k + j, i * k + (j + 1) % k; F += [(p, p + k, q), (q, p + k, q + k)]
    F += [((m - 1) * k + j, m * k, (m - 1) * k + (j + 1) % k) for j in range(k)]; F = np.array(F); N = np.zeros_like(V); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); [np.add.at(N, F[:, i], fn) for i in range(3)]; N = norm(N)
    if (N[:k * m] * np.concatenate([np.stack([cs, sn, 0 * a], 1)] * m)).sum() < 0: F = F[:, ::-1]; N = -N
    t = np.append(np.repeat(zs, k), 1.); C = lerp(col(root), col(c), ss(-.05, .42, t)); C = lerp(C, col("#6a5232"), ss(.7, 1., t) * .35)
    with g.at(M): g.add(V, N, cubeuv(V, N, .05), C, F, "teeth")

def inside(rng):
    """Two rows with their gums, and nothing behind them."""
    up, lo = Geo(), Geo(); arch = lambda x, y0: y0 + 26 * x * x
    for g, z0, s, W, y0, big in ((up, LIPZ - .0010, 1, .0255, -.0830, 1.), (lo, -.0985 - G_, -1, .0225, -.0700, .92)):
        xs = np.linspace(-W * 1.08, W * 1.08, 17); g.tube([(x, arch(x, y0) + .0045, z0 + s * (.0034 + 3 * x * x)) for x in xs], [.0056] * 17, 8, "skin", "#4a1a17", cols=None)
        x = -W; i = 0; sizes = [.0052, .0056, .0062, .0070, .0064, .0082, .0084, .0064, .0068, .0060, .0056, .0052] if s > 0 else [.0054, .0056, .0060, .0052, .0050, .0052, .0050, .0060, .0056, .0054]; k = 2 * W / sum(sizes)
        for i, w0 in enumerate(sizes):
            w = w0 * k; xc = x + w / 2; x += w; gone = (s > 0 and i in (3, 9)) or (s < 0 and i in (2, 6)); canine = (s > 0 and i in (8,)) or (s < 0 and i in (7,)); L = w0 * 1.40 * big * rng.uniform(.72, 1.18) * (1.28 if canine else 1)
            if gone: L *= .28
            tn = math.atan(52 * xc); M = T(xc, arch(xc, y0) + .0008, z0 - s * .0022 + s * 3 * xc * xc) @ Rz(tn) @ Ry(rng.uniform(-.10, .10)) @ Rx(rng.uniform(-.10, .06) * s) @ (np.eye(4) if s > 0 else Rx(math.pi))
            tooth(g, M, w * .95, L, .0052, ("#8f8162", "#75643f", "#a0957a", "#5e4c30")[rng.integers(4)], point=.75 if canine else rng.uniform(.05, .55))
    b = Geo(); b.lathe([(.0385, 0), (.0370, .010), (.0300, .026), (.014, .038), (0, .041)], 24, (0, -.046, (LIPZ - .098 - G_) / 2), "black", "#ffffff", Rx(-math.pi / 2) @ S(1, 1.42, 1), 9, 0, ["#0b0303", "#070202", "#030101", "#010000", "#010000"]); return up, lo, b

def build(G, HT, headskin, rigid, BI, fine=1.):
    rng = np.random.default_rng(4); f, h, mouth, sl, lid, n = sculpt(); V, N, F = f.mesh(h, int(22000 * fine)); C = tint(f, h, V, N, mouth, sl, lid, n)
    with G.at(HT): G.add(V, N, cubeuv(V, N, .30), C, F, "skin", *headskin(V))
    def put(g, bone):
        a = g.arrays()
        with G.at(HT): [G.add(a[0], a[1], a[2], a[3], a[4][a[5] == i], m, *rigid(len(a[0]), bone)) for i, m in enumerate(g.mats)]
    for sx, nm in ((1, "eyeL"), (-1, "eyeR")): g = Geo(); g.ball(.0141, (sx * EYE[0], EYE[1], EYE[2]), 18, "wet", "#040303", None, (1, 1, 1), 0); put(g, nm)
    up, lo, back = inside(rng); put(up, "head"); put(lo, "jaw"); q = back.arrays(); k_ = ss(-.065, -.125, q[0][:, 2]); J_ = rigid(len(k_), "head")[0]; J_[:, 1] = BI["jaw"]
    with G.at(HT): G.add(q[0], -q[1], q[2], q[3], q[4][:, ::-1], "black", J_, np.stack([1 - k_, k_, 0 * k_, 0 * k_], 1))
    # hair ------------------------------------------------------------------------------------------------------------------------------------
    g_ = G_; ax = lambda p: np.abs(p[:, 0]); mo = lambda p: f.sample(mouth, p)
    def lock(cnt, dens, seed, L, w, segs, bone, c, away=.0, fwd=0., wav=.006, clump=70, sag=1.15, keep=.045, blood=0.):
        rr = np.random.default_rng(seed); P, Q = surf(V, N, F, cnt, dens, seed); k = len(P); t = np.linspace(0, 1, segs + 1); Ln = L(P) * rr.uniform(.55, 1.12, k); cl = np.round(P[:, 0] * clump) + 7 * np.round(P[:, 1] * clump); ph = np.sin(cl * 12.9) * 43.7; ph = (ph - np.floor(ph)) * 6.28; cx = np.round(P[:, 0] * clump) / clump; path = np.zeros((k, segs + 1, 3)); b = np.sin(np.minimum(t * 3.4, 1.57))
        path[..., 0] = P[:, None, 0] + (cx - P[:, 0])[:, None] * .75 * t + Q[:, None, 0] * .010 * b + np.sign(P[:, None, 0]) * away * t + wav * t * np.sin(t * 6 + ph[:, None]); path[..., 1] = P[:, None, 1] + Q[:, None, 1] * .010 * b + fwd * t + wav * .8 * t * np.sin(t * 5 + ph[:, None] * 1.7); path[..., 2] = P[:, None, 2] + Q[:, None, 2] * .004 * b - Ln[:, None] * t ** sag
        sd = np.where(P[:, :1] < 0, -1, 1); lim = keep * ss(MB - .020, MB - .002, path[..., 2]); path[..., 0] = sd * np.maximum(sd * path[..., 0], lim)                                          # none of it may hang across the mouth
        def byvert(U):
            J = np.zeros((len(U), 4), int); z = U[:, 2]
            if bone == "beard": d = ss(CH - .045, CH - .135, z); e = ss(CH - .135, CH - .275, z); J[:, 0], J[:, 1], J[:, 2] = BI["jaw"], BI["beard1"], BI["beard2"]; return J, np.stack([1 - d, d * (1 - e), d * e, 0 * d], 1)
            d = ss(-.12, -.22, z) * .7; e = ss(-.20, -.36, z) * .6; J[:, 0], J[:, 1], J[:, 2] = BI["head"], BI["neck"], BI["chest"]; return J, np.stack([1 - d, d * (1 - e), d * e, 0 * d], 1)
        dk = rr.uniform(0, 1, k)[:, None] ** 2; c0, c1 = col(c[0]) * (1 - .45 * dk), col(c[1]) * (1 - .35 * dk); q = np.clip((rr.random(k) < blood) * .9 + blood * 2 * ss(.022, .004, mo(P)), 0, .92)[:, None]; c1 = c1 * (1 - q) + col("#3a0b09") * q; c0 = c0 * (1 - q * .8) + col("#2a0706") * q * .8
        with G.at(HT): strands(G, P, None, Q, Ln, w * rr.uniform(.6, 1.25, k), segs, 0, 0, c0, c1, .12, soft=.62, path=path, skin=byvert, seed=seed, long=True)
    jawl = lambda p: ss(-.052, -.085, p[:, 2]) * ss(.036, .044, ax(p)) + 1.6 * ss(MB + .010, MB - .008, p[:, 2])                                                                        # along the bone, round the chin
    GREY = ("#66635f", "#c6c3bd"); lock(520, lambda p: jawl(p) * (mo(p) > .010) * (p[:, 1] < .004) * (p[:, 1] > -.095), 41, lambda p: .035 + .030 * ss(-.08, MB, p[:, 2]), .0100, 3, "beard", GREY, .004, -.006, .003, 110, 1.0, .043, .10)
    lock(560, lambda p: jawl(p) * (mo(p) > .008) * (p[:, 1] < .002) * (.35 + ss(MB + .03, MB - .01, p[:, 2])), 43, lambda p: .11 + .20 * ss(-.08, MB, p[:, 2]) * ss(.045, .010, ax(p)) + .05 * ss(-.08, MB, p[:, 2]), .0125, 6, "beard", GREY, -.002, -.012, .008, 60, 1.1, .046, .16)
    lock(260, lambda p: ss(-.026, -.008, p[:, 1]) * ss(.050, .058, ax(p)) * (p[:, 2] < .055) * (p[:, 2] > -.035), 42, lambda p: .20 + .14 * ss(.0, .05, p[:, 1]), .0135, 6, "hair", ("#57544f", "#aeaaa3"), .010, .010, .010, 45, 1.05, .050, .04)
    k = 150; rr = np.random.default_rng(12); sd = np.where(rr.random(k) < .5, -1, 1); u = rr.random(k) ** .8; t = np.linspace(0, 1, 7); P = np.stack([sd * (.0045 + .0225 * u), -.0850 + .0150 * u ** 1.6, -.0405 - .0060 * u + rr.normal(0, .0022, k)], 1); Ln = rr.uniform(.030, .125, k) * (.65 + .5 * u); path = np.zeros((k, 7, 3))   # moustache: parted, and hanging down either side of the mouth like curtains
    stray = rr.normal(0, 1, (k, 1)); out = (.0400 + .0110 * rr.random(k) - np.abs(P[:, 0]))[:, None]; path[..., 0] = P[:, None, 0] + sd[:, None] * out * np.sin(np.minimum(t * 3.2, 1.57)); path[..., 1] = P[:, None, 1] - .0050 * np.sin(np.minimum(t * 5, 3.14)) + (.0220 - .0140 * u)[:, None] * np.minimum(t * 1.8, 1) + rr.normal(0, .0015, (k, 1)); path[..., 0] += sd[:, None] * np.maximum(stray, -.2) * .0050 * t ** 2 + .0030 * t * np.sin(t * 7 + stray * 9); path[..., 2] = P[:, None, 2] - .0020 * np.sin(np.minimum(t * 3.2, 1.57)) - Ln[:, None] * np.maximum(t - .22, 0) ** 1.1
    with G.at(HT): strands(G, P, None, norm(np.stack([sd * .35, -np.ones(k), 0 * u], 1)), Ln, rr.uniform(.004, .009, k), 6, 0, 0, col(GREY[0]), col(GREY[1]), .16, soft=.6, path=path, skin=lambda P: rigid(len(P), "head"), seed=5, long=True)
    k = 120; rr = np.random.default_rng(9); sd = np.where(rr.random(k) < .5, -1, 1); u = rr.random(k); P = np.stack([sd * (.010 + .042 * u), -.0850 + .032 * u ** 2.2, .0240 + .0160 * u - .013 * u ** 3 + rr.normal(0, .0016, k)], 1); D = norm(np.stack([sd * (.9 + 0 * u), -.45 + 0 * u, .42 - .7 * u], 1) + rr.normal(0, .20, (k, 3)))
    with G.at(HT): strands(G, P, D, norm(np.stack([sd * .2, -np.ones(k), .4 + 0 * u], 1)), rr.uniform(.010, .020, k), rr.uniform(.005, .008, k), 3, .35, .25, col("#45403b"), col("#b5afa4"), .2, skin=lambda P: rigid(len(P), "head"))
    return V, N, F, f, mouth

if __name__ == "__main__":
    a = [q for q in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])]; clear(); G = Geo(); nul = lambda n: (np.zeros((n, 4), int), np.tile([1., 0, 0, 0], (n, 1)))
    class D(dict): __missing__ = lambda s, k: 0
    build(G, np.eye(4), lambda P: nul(len(P)), lambda n, b: nul(n), D()); print("tris", G.tris()); to_object(G)
    L = [((-.55, -.75, .45), 3.2, "#ffd9b0", .35), ((.6, .15, .25), 4.5, "#7fa8ff", .3), ((.25, -.9, -.35), .9, "#ffffff", .4)]
    render(a[0], (.10, -.95, -.02), (0, -.03, -.050), 80, (820, 1000), L, exposure=.4)
    if len(a) > 1: render(a[1], (-.62, -.75, .02), (0, -.03, -.050), 80, (820, 1000), L, exposure=.4)
