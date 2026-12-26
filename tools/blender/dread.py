"""Faces for the things that hunt. One starved human head, pulled into a different shape for each of them.
Head space: origin between the ears, face towards -Y, eyes near z 0, about .2 tall. Scale it up when placing it."""
import math, numpy as np
from geo import *
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def lerp(a, b, t): t = np.asarray(t)[..., None]; return np.asarray(a) * (1 - t) + np.asarray(b) * t
PALE = ("#a39c8e", "#d6d0c2")

def skull(f, gape=.05, wide=.030, eye=(.031, .008), er=(.0215, .0195), long=0., nose=1., grin=0., thin=1., torn=0., jaw=True):
    """gape: how far the jaw has dropped. wide: half width of the mouth. grin: corners pulled up and back. torn: strings of cheek left across it.
    Returns the field and the pieces a caller paints by: mouth, sockets, noise."""
    X, Y, Z = f.X, f.Y, f.Z; AX = np.abs(X); n1, n2, n3 = f.noise(.05, 3), f.noise(.016, 2), f.noise(.006, 1); el = lambda c, r, rot=None: f.ell(c, r, rot, AX); cp = lambda a, b, ra, rb=None: f.cap(a, b, ra, rb, AX); g = gape
    h = el((0, .018, .030 + long * .4), (.069 * thin, .090, .076 + long)); h = smax(h, -el((.104 * thin, -.040, .030), (.030, .058, .050)), .018)                                                    # sunken temples
    h = smin(h, cp((.012, -.076, .029), (.050 * thin, -.056, .031), .0085, .0070), .024); h = smin(h, cp((.032, -.080, -.021), (.060 * thin, -.034, -.012), .0070, .0070), .024); h = smin(h, el((0, -.058, -.038), (.034, .041, .036)), .022)
    if jaw:
        h = smin(h, cp((.052 * thin, -.004, -.034), (.044 * thin, -.022, -.080 - g * .8), .0085, .0085), .030); h = smin(h, cp((.044 * thin, -.022, -.082 - g * .8), (.006, -.074, -.100 - g), .0090, .0115), .020); h = smin(h, el((.003, -.077, -.102 - g), (.013, .011, .010)), .014)
        h = smin(h, cp((.050 * thin, -.034, -.020), (.041 * thin, -.034, -.086 - g * .8), .0085, .0075), .030); h = smax(h, -el((.071 * thin, -.056, -.056 - g * .35), (.021, .034, .026 + g * .45)), .014)                      # cheeks fallen in
    if jaw: h = smin(h, el((0, -.030, -.070 - g * .52), (.045 * thin, .049, .040 + g * .56)), .016); h = smax(h, -el((.073 * thin, -.050, -.052 - g * .40), (.024, .040, .022 + g * .42)), .022)                      # skin, drawn tight from the cheekbone to the jaw
    if nose > 0: h = smin(h, cp((0, -.086, .020), (0, -.092 - .020 * nose, -.016), .0050, .0082), .012); h = smin(h, el((.0085, -.094 - .010 * nose, -.019), (.0058, .009, .0060)), .006); h = smax(h, -el((.0048, -.100 - .010 * nose, -.026), (.0032, .006, .0042)), .003)
    else: h = smax(h, -el((.0062, -.092, -.014), (.0066, .028, .0135), Ry(.28)), .004)                                                                                                  # no nose, only where it was
    sock = el((eye[0], -.104, eye[1]), (er[0], .042, er[1])); h = smax(h, -sock, .012)
    zz = Z - grin * 13 * X ** 2; zc, hz = -.066 - g * .5, .0045 + g * .56; q = np.sqrt((AX / wide) ** 2 + ((zz - zc) / hz) ** 2 + 1e-9); mouth = (q - 1) * min(wide, hz) * .9 + .0035 * n1 * (g > .02); inner = np.maximum(mouth, Y + .030)
    if torn: inner = np.maximum(inner, -np.minimum.reduce([f.cap((x, -.080 + abs(x) * .6, -.030), (x * .8 + .004, -.082 + abs(x) * .6, -.105 - g), .0022, .0013) for x in (-.030, -.021, .018, .034)]) + 0 * X)
    h = smax(h, -inner, .0035); lip = np.exp(-(mouth / .0035) ** 2) * (Y < -.02); h = h - lip * .0016
    for a, b, r0 in (((.014, -.106, -.022), (.036 + grin * .02, -.074, -.062), .0020), ((.018, -.094, .000), (.040, -.072, -.012), .0016), ((.022, -.086, .046), (.050, -.066, .042), .0014), ((.004, -.090, .040), (.007, -.088, .056), .0016)): h = smax(h, -cp(a, b, r0, .0006), .005)
    h = h + n1 * .0020 + n2 * .0011 + np.abs(n3) * .0004; return h, mouth, sock, (n1, n2)

def paint(f, h, V, N, mouth, sock, n, tone=PALE, blood=.6, bruise="#4a3a48", vein="#5a4a5e", crack=0.):
    n1, n2 = n; s1, s2 = f.sample(n1, V), f.sample(n2, V); C = lerp(col(tone[0]), col(tone[1]), ss(-.6, .7, s1)); C = lerp(C, col(tone[0]) * .55, ss(.35, 1.1, s2 + s1 * .5) * .55)
    v = ss(.90, .985, 1 - np.abs(f.sample(f.noise(.034, 2), V))); C = lerp(C, col(vein), v * .38); sk = f.sample(sock, V); C = lerp(C, col(bruise), ss(.020, .002, sk) * .72); C = lerp(C, col("#040203"), ss(.0050, -.0040, sk))
    if crack: q = np.abs(f.sample(f.noise(.055, 2), V)); C = lerp(C, col("#0a0706"), ss(.045, .012, q) * crack); C = lerp(C, col("#6a4c30"), ss(.75, .85, s1 + .4 * s2) * crack)
    m = f.sample(mouth, V); front = ss(-.005, -.03, V[:, 1]); C = lerp(C, col("#451210"), ss(.013, .001, m + .004 * s2) * blood * front); C = lerp(C, col("#050202"), ss(.0010, -.0012, m) * ss(.02, -.01, V[:, 1]))
    run = ss(.25, .8, np.sin(V[:, 0] * 210 + s1 * 2) * .5 + .5 + .4 * s2) * ss(.03, -.02, V[:, 2] + .085) * front * (m > 0); C = lerp(C, col("#3a0a08"), run * blood * .75)
    return C * (f.cavity(h, V, N, .007) ** 1.5)[:, None]

def teeth(g, wide, ztop, zbot, r, grin=0., n=12, size=1., y0=-.080, curve=11., tone=("#b8a67e", "#8c7650", "#d0c29c"), up=True, down=True, gap=.10):
    """Real ones: each a slightly different size, none quite straight, set in gums."""
    for z, s, on in ((ztop, -1, up), (zbot, 1, down)):
        if not on: continue
        y1 = y0 + (.012 if s > 0 else 0); P = [(x, y1 + .0070 + curve * x * x, z + grin * 13 * x * x - s * .003) for x in np.linspace(-wide, wide, 13)]; g.tube(P, .0042 * size, 7, "wet", "#3a100e")
        for i in range(n):
            if r.random() < gap: continue
            x = (i + .5) / n * 2 * wide - wide; big = 1.25 if abs(x) < wide * .22 else 1.35 if abs(abs(x) - wide * .55) < wide * .10 else 1.; L = .0088 * size * big * r.uniform(.82, 1.15) * (1 if s < 0 else .85); w = wide / n * 1.02 * r.uniform(.88, 1.06)
            M = T(x, y1 + .0035 + curve * x * x, z + grin * 13 * x * x) @ Rz(math.atan(2 * curve * x)) @ Rx(r.uniform(-.16, .16)) @ Ry(r.uniform(-.12, .12)); c = tone[r.integers(len(tone))]
            with g.at(M): g.lathe([(0, -.35), (.80, -.30), (1, .10), (.94, .62), (.70, .92), (0, 1)], 10, (0, 0, 0), "teeth", c, S(w, .0036 * size, s * L), .9)

def pit(g, e, k=1., glint="#e8f0ff", deep=.004):
    """An eye that is mostly not there: a wet black ball well back in the hole."""
    g.ball(.0165 * k, (e[0], -.062 + deep, e[1]), 18, "wet", "#050304", None, (1, 1, 1), 0)
def stare(g, e, iris=("#5a6a70", "#9aa8a8"), white="#cfc6b4", k=1., pupil=.10, deep=0.):
    """An eye with no lids at all, and hardly any pupil."""
    a = np.array([0, pupil, pupil + .03, .27, .31, .37, .75, 1.15, 1.6, 3.1]); c = ["#020202", "#020202", iris[0], iris[1], "#1a1614", white, "#c8ac98", "#9a4a3c", "#5a1814", "#3a0e0c"]; g.lathe([(math.sin(t) * .0175 * k, -math.cos(t) * .0175 * k) for t in a], 22, (e[0], -.0620 + deep, e[1]), "eye", "#ffffff", Rx(-math.pi / 2), 9, 0, c)

if __name__ == "__main__":
    import sys
    G_ = Geo(); r = np.random.default_rng(13); K = [dict(gape=.012, wide=.046, grin=.9, er=(.0225, .0215)), dict(gape=.105, wide=.031, nose=0, long=.004, thin=.92), dict(gape=.060, wide=.026, torn=1, er=(.024, .024)), dict(gape=.075, wide=.036, nose=.5, thin=.86, er=(.021, .024)), dict(gape=.03, wide=.050, grin=1.3, nose=0, er=(.026, .028), eye=(.034, .010))]
    for i, k in enumerate(K):
        f = Field((-.115, -.150, -.250), (.115, .130, .145), .0026, 3 + i); h, m, sk, n = skull(f, **k); V, N, F = f.mesh(h, 16000); C = paint(f, h, V, N, m, sk, n)
        with G_.at(T((i - 2) * .235, 0, 0)):
            G_.add(V, N, cubeuv(V, N, TILE["skin"]), C, F, "skin"); w, g_, gr = k["wide"], k["gape"], k.get("grin", 0); teeth(G_, w * .88, -.0600 + g_ * .04 + .002, -.0725 - g_ * .98, r, gr, 14 if w > .04 else 10); e = k.get("eye", (.031, .008))
            for s in (-1, 1): (stare if i in (0, 3) else pit)(G_, (s * e[0], e[1]))
    clear(); to_object(G_); render(sys.argv[1], (0, -2.2, -.03), (0, 0, -.045), 60, (1500, 560), [((-.5, -1.6, .45), 20, "#fff0d8", .10), ((1.4, .5, .6), 10, "#6f96e8", .3)], exposure=.4, world=(.004, .005, .008))
