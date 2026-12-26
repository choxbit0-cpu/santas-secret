"""The Nutcracker once it has stepped down from its niche. What stands there by day is paint; this is what was under it.
Every part's origin is its pivot, so the runtime can move it like clockwork. usage: nutcracker.py [preview <prefix>]"""
import sys
from dread import *
from toys import pi
D = {}; r = np.random.default_rng(22); COAT, COATD, GOLD, BLK, IV, IRON = "#561310", "#240807", "#8a6628", "#0d0a0a", "#9a917c", "#6a6560"
HIP, KNEE, SHO, ELB, WRI, NECK = .84, .44, 1.47, .94, .40, 1.60; UP, LONG = .17, .07                       # UP: how much further off the ground the hips are than the body was drawn for. LONG: extra neck
PIV = dict(torso=(0, 0, HIP), head=(0, 0, NECK), jaw=(0, -.02, NECK + .14), spring=(0, 0, NECK - .07), key=(0, .15, 1.30), eyeL=(.0589, -.150, NECK + .275), eyeR=(-.0589, -.150, NECK + .275), **{k + n: (s * x, y, z) for k, s in (("L", 1), ("R", -1)) for n, x, y, z in (("_thigh", .080, 0, HIP), ("_shin", .092, -.012, KNEE + .09), ("_arm", .235, 0, SHO), ("_fore", .262, .015, ELB))})
def part(n): D[n] = Geo(); p = PIV[n]; D[n].at(T(-p[0], -p[1], -p[2])); return D[n]
def spindle(g, a, b, r0, r1, c, mat="paint"):
    """Thin turned limb with the paint worn off along it."""
    a, b = np.array(a, float), np.array(b, float); t = np.linspace(0, 1, 26); w = r0 + (r1 - r0) * t + .007 * np.sin(t * pi) + .010 * np.exp(-((t - .06) / .03) ** 2) + .010 * np.exp(-((t - .94) / .03) ** 2) - .006 * np.exp(-((t - .14) / .03) ** 2)
    g.tube(a + (b - a) * t[:, None], w, 14, mat, c, cols=["#ffffff" if r.random() < .86 else "#9a8a7a" for _ in t], var=.1)
def splinter(g, p, n_, L=.05): [g.box((.006, .004, L * r.uniform(.5, 1.2)), (p[0] + r.uniform(-.02, .02), p[1], p[2] + r.uniform(-.02, .02)), "pine", "#8a6a48", .0008, Rz(math.atan2(n_[0], -n_[1])) @ Rx(r.uniform(-.5, .1)) @ Ry(r.uniform(-.4, .4))) for _ in range(5)]
def weep(g, p, L, w=.006): g.tube([(p[0], p[1], p[2]), (p[0] + .002, p[1] - .002, p[2] - L * .5), (p[0] - .001, p[1], p[2] - L)], [w * .5, w * .6, w], 6, "wet", "#260504")

# torso: a narrow barrel, the coat split down the front with the works showing ---------------------------------------------------------------
g = part("torso"); f = Field((-.27, -.20, .74), (.27, .20, 1.62), .006, 4); X, Y, Z = f.X, f.Y, f.Z; n1, n2 = f.noise(.10, 3), f.noise(.025, 2); th = np.arctan2(X, -Y); rad = np.sqrt(X ** 2 + (Y / .74) ** 2); prof = np.interp(Z, [.76, .84, .92, .99, 1.06, 1.13, 1.30, 1.46, 1.55, 1.60], [.120, .135, .090, .060, .066, .104, .165, .200, .150, .060]); d = (rad - prof) * .8; shell = np.maximum(d, -(d + .012)); shell = np.maximum(shell, np.abs(Z - 1.18) - .42)
split = np.maximum(np.abs(X + .012 * np.sin(Z * 23) + .02 * n1) - .046 * ss(.98, 1.16, Z) * ss(1.54, 1.40, Z) - .004, Y); shell = np.maximum(shell, -split); [shell := np.maximum(shell, -(f.ell(c, q) + .012 * n1)) for c, q in (((.12, -.12, 1.10), (.035, .06, .05)), ((-.15, -.08, 1.36), (.03, .06, .06)), ((.10, .10, 1.42), (.05, .05, .05)))]
shell = shell + n1 * .003 + n2 * .001; V, N, F = f.mesh(shell, 11000); s1, s2 = f.sample(n1, V), f.sample(n2, V); C = lerp(col(COAT), col(COATD), ss(-.3, .9, s1 + .3 * s2)); C = lerp(C, col("#7a5c40"), ss(.62, .80, s2 + .4 * s1) * .8); C = lerp(C, col("#050303"), ss(.012, .0, f.sample(split, V)) * .8); g.add(V, N, cubeuv(V, N, TILE["paint"]), C * f.cavity(shell, V, N, .012)[:, None], F, "paint")
g.lathe([(0, .80), (.070, .80), (.040, .98), (.044, 1.07), (.08, 1.2), (.13, 1.4), (.09, 1.52), (0, 1.54)], 20, (0, .01, 0), "black", "#040202", S(1, .7, 1)); g.tube([(math.sin(k * .9) * .032, -.066 + .012 * math.cos(k * 1.7), 1.06 + k * .017) for k in range(24)], .015, 9, "wet", "#3a0b09"); g.tube([(.02 * math.sin(k * 1.3), -.082, 1.10 + k * .03) for k in range(11)], .0055, 6, "steel", "#8a8a90"); [weep(g, (x, -.118, z), L) for x, z, L in ((.03, 1.14, .13), (-.028, 1.10, .17), (.0, 1.05, .10))]
for i in range(5):                                                                                    # frogging, most of it hanging
    z = 1.13 + i * .068; w = float(np.interp(z, [1.12, 1.30, 1.46], [.108, .165, .195])) * .72
    for s in (-1, 1):
        if (i, s) in ((1, 1), (3, -1)): continue
        g.tube([(s * .055, -.137 - i * .002, z - .008), (s * w * .7, -.128, z), (s * w, -.100, z + .004)], .0065, 6, "paint", GOLD); g.ball(.011, (s * .062, -.140, z - .006), 9, "brass", "#6a5024")
g.lathe([(.060, 0), (.072, .01), (.072, .05), (.060, .06)], 28, (0, 0, .965), "leather", "#2a211a", S(1, .76, 1)); g.box((.055, .014, .060), (0, -.058, .995), "brass", "#6a5024", .006)
for s in (-1, 1): g.lathe([(0, 0), (.055, .0), (.088, .012), (.080, .036), (0, .058)], 18, (s * .215, 0, 1.495), "paint", GOLD, Ry(s * .22)); [g.cyl(.0055, r.uniform(.04, .11), (s * .220 + math.cos(a) * .078, math.sin(a) * .078, 1.455), 5, "paint", GOLD) for a in np.linspace(0, 2 * pi, 15, endpoint=False) if r.random() < .75]; g.cyl(.030, .10, (s * .205, 0, SHO), 12, "iron", IRON, Ry(pi / 2)); g.cyl(.045, .05, (s * .080, 0, HIP - .01), 14, "iron", IRON)
g.cyl(.034, .05, (0, .125, 1.30), 14, "brass", "#6a5024", Rx(pi / 2))
def tails(u, v, th=0.):                                                                               # the skirts of the coat, open in front, worn to rags at the bottom
    a = (u - .5) * pi * 1.72 + pi / 2; w = .066 + .012 * v + .070 * v ** 1.4 + .010 * v * np.sin(a * 9 + 1); L = .37 + .035 * np.sin(a * 7) + .022 * np.sin(a * 17 + 2); return np.cos(a) * w, np.sin(a) * w * .84, .985 - v * L
g.cloth(tails, 72, 16, "paint", COAT, .007, .10); g.cloth(lambda u, v: (tails(u, .985 + 0 * v)[0], tails(u, .985 + 0 * v)[1], tails(u, .955 + .045 * v)[2]), 72, 2, "paint", GOLD, .010, .1)
g = part("spring"); t = np.linspace(0, 1, 150); g.tube([(math.cos(x * 58) * .036, math.sin(x * 58) * .036, NECK - .07 + x * .21) for x in t], .0055, 6, "steel", "#8a8a90"); g.tube([(math.sin(x * 9) * .014, .0, NECK - .07 + x * .23) for x in t[::10]], .017, 9, "wet", "#3a0b09")

# head: porcelain over something that was alive. the mouth never closes; the block in it does ------------------------------------------------------
HS, HC = 1.72, np.array([0, -.035, NECK + .30]); HT = T(*HC) @ S(HS); g = part("head")
PIV.update({"eye" + n: tuple(HC + np.array([s * .031, -.060, .008]) * HS) for n, s in (("L", 1), ("R", -1))}); PIV["jaw"] = (0, -.02, float(HC[2] - .13 * HS))
f = Field((-.115, -.150, -.275), (.115, .130, .145), .0024, 22); X, Y, Z = f.X, f.Y, f.Z; AX = np.abs(X); h, _, sk, n = skull(f, gape=0., wide=.02, thin=.90, nose=1.15, eye=(.031, .008), er=(.0235, .0250), jaw=False)
def rbox(c, b, k): q = [np.abs(v - o) - (w - k) for v, o, w in zip((X, Y, Z), c, b)]; return np.sqrt(sum(np.maximum(v, 0) ** 2 for v in q)) + np.minimum(np.maximum.reduce(q), 0) - k
lower = rbox((0, -.026, -.150), (.0475 - 0, .050, .098), .013) + .0012 * n[0]; lower = smax(lower, AX - (.0475 + .085 * np.maximum(Z + .115, 0)), .006); h = smin(h, lower, .016)              # below the nose he is only carpentry: a post with a slot in it
slot = np.maximum(rbox((0, -.070, -.166), (.0335, .062, .098), .003), -Z - .260); h = smax(h, -slot, .002); V, N, F = f.mesh(h, 20000); C = paint(f, h, V, N, slot, sk, n, ("#b9b09c", "#ece5d4"), .55, "#120c0c", "#8a7a68", .85)
q = V; ax = np.abs(q[:, 0]); fr = q[:, 1] < -.03; rouge = np.exp(-((np.c_[ax, q[:, 1:]] - [.047, -.068, -.036]) ** 2).sum(1) / .00016); C = lerp(C, col("#7a1712"), rouge * .85)
must = np.exp(-((q[:, 2] + .0515 - .16 * ax + 2.4 * ax ** 2) / (.0062 - .06 * ax)) ** 2) * (ax < .058) * fr; C = lerp(C, col("#080606"), np.clip(must * 1.4, 0, 1)); brow = np.exp(-((q[:, 2] - .034 - .42 * (ax - .030)) / .0036) ** 2) * (ax > .010) * (ax < .058) * fr; C = lerp(C, col("#080606"), np.clip(brow * 1.4, 0, 1) * .95)
for s in (-1, 1): run = np.exp(-((q[:, 0] - s * (.031 + .003 * np.sin(q[:, 2] * 90))) / .0036) ** 2) * ss(-.012, -.026, q[:, 2]) * ss(-.24, -.05, q[:, 2]) * fr; C = lerp(C, col("#1a0504"), run * .9)
def pegs(g, y, z, up, n=6, W=.0305):                                                                   # square ones, like piano keys, and like piano keys not all there
    for i in range(n):
        if (i, up) in ((4, 1), (1, 0)): L = .010
        else: L = r.uniform(.0225, .0275)
        x = (i + .5) / n * 2 * W - W; g.box((2 * W / n * .90, .0095, L), (x, y + 6 * x * x, z + (-1 if up else 1) * L / 2), "teeth", ("#cbb98e", "#a8926a", "#ddd0a8")[r.integers(3)], .0014, Ry(r.uniform(-.05, .05)))
with g.at(HT):
    g.add(V, N, cubeuv(V, N, .34), C, F, "paint"); pegs(g, -.0660, -.0660, 1); g.box((.066, .012, .010), (0, -.060, -.0660), "wet", "#3a0f0d", .003); g.box((.066, .004, .196), (0, -.0125, -.164), "black", "#010000", .001)
    [g.cyl(.0065, .108, (0, -.012, z), 12, "iron", IRON, Ry(pi / 2)) for z in (-.118,)]; [g.ball(.0095, (s * .0505, -.012, -.118), 10, "brass", GOLD, None, (.6, 1, 1)) for s in (-1, 1)]
with g.at(HT, T(.003, .012, .050), Ry(.045), Rx(-.09)):                                                # the shako: tall, straight, and somebody's idea of smart
    g.lathe([(0, .0), (.074, .0), (.0755, .012), (.0700, .150), (.0790, .262), (.0835, .270), (.0835, .284), (.060, .288), (0, .289)], 30, (0, 0, 0), "felt", "#151112", S(1, 1.16, 1), var=.12)
    for z, w in ((.004, .0775), (.256, .0815)): g.lathe([(w - .004, 0), (w, .002), (w, .016), (w - .004, .018)], 30, (0, 0, z), "brass", GOLD, S(1, 1.16, 1))
    g.lathe([(0, .013), (.055, .007), (.066, -.004), (0, -.008)], 20, (0, -.072, .006), "leather", "#0e0b0a", Rx(.34)); g.poly([(0, -.034), (.022, -.012), (.026, .016), (.012, .012), (0, .034), (-.012, .012), (-.026, .016), (-.022, -.012)], .006, (0, -.0845, .150), "brass", GOLD, Rx(-.03), .002)
    g.tube([(0, -.092, .250), (.002, -.098, .330), (.010, -.090, .390), (.024, -.074, .424)], [.013, .017, .013, .004], 10, "felt", "#5a100d")
n_ = 300; a = r.uniform(-.12 * pi, 1.12 * pi, n_); P = np.stack([np.cos(a) * .064, .018 + np.sin(a) * .086, r.uniform(-.015, .050, n_)], 1); Q = norm((P - [0, .018, .02]) * [1, 1, .2]); t = np.linspace(0, 1, 7); Ln = r.uniform(.16, .30, n_); cl = np.round(a * 6) * 1.9; path = P[:, None] + Q[:, None] * (np.sin(np.minimum(t * 2.6, 1.57)) * .010)[None, :, None] + np.stack([.007 * t * np.sin(t * 5 + cl[:, None]), .010 * t + .008 * t * np.sin(t * 4 + cl[:, None] * 2), -Ln[:, None] * t ** 1.1], -1)
with g.at(HT): strands(g, P, None, Q, Ln, r.uniform(.007, .013, n_), 6, 0, 0, "#0b0908", "#2e2925", .3, soft=.5, path=path, long=True)
for nme, s in (("eyeL", 1), ("eyeR", -1)): g = part(nme); g.at(HT); g.ball(.0165, (s * .031, -.060, .008), 18, "wet", "#030202", None, (1, 1, 1), 0); g.ball(.0019, (s * .031, -.0762, .008), 8, "glow", "#f0ead8")                 # two holes, and one small light in the bottom of each, which moves
g = part("jaw"); g.at(HT); g.box((.0600, .052, .066), (0, -.044, -.262), "paint", "#c9bfa9", .005); g.box((.0560, .010, .012), (0, -.071, -.2335), "paint", "#5a100d", .003); pegs(g, -.0660, -.2300, 0); g.box((.0560, .030, .010), (0, -.050, -.2300), "wet", "#3a0f0d", .003); [weep(g, (x, -.0715, -.240), L, .0016) for x, L in ((-.020, .045), (.006, .030), (.021, .052))]; g.box((.016, .060, .014), (0, -.006, -.262), "iron", IRON, .003)
n_ = 210; P = np.stack([r.uniform(-.027, .027, n_), r.uniform(-.072, -.030, n_), r.uniform(-.298, -.288, n_)], 1); N_ = np.tile([0, -1., 0], (n_, 1)); strands(g, P, norm(N_ * .15 + [0, 0, -1]), N_, r.uniform(.05, .17, n_), r.uniform(.006, .011, n_), 5, .2, .06, "#5f594e", "#3a100c", .25, long=True)
g = part("key"); g.cyl(.012, .15, (0, .215, 1.30), 12, "brass", "#7a5c28", Rx(pi / 2)); [g.tube([(s * .075 + math.cos(a) * .066, .285, 1.30 + math.sin(a) * .048) for a in np.linspace(0, 2 * pi, 22, endpoint=False)], .010, 8, "brass", "#7a5c28", True) for s in (-1, 1)]

# limbs -------------------------------------------------------------------------------------------------------------------------------------
for k, s in (("L", 1), ("R", -1)):
    g = part(k + "_thigh"); K_ = KNEE + .09 - UP; spindle(g, (s * .080, 0, HIP - .02), (s * .092, -.012, K_ + .03), .042, .026, IV); g.ball(.036, (s * .092, -.012, K_), 14, "iron", IRON); g.poly([(-.022, -.05), (.022, -.05), (.014, .03), (0, .10), (-.014, .03)], .012, (s * .092, -.046, K_), "iron", "#4a4440", None, .003); 0
    g = part(k + "_shin"); Z0 = KNEE + .09; spindle(g, (s * .092, -.012, Z0 - .02), (s * .100, .0, .10), .031, .024, BLK, "leather"); g.poly([(-.10, 0), (.22, 0), (.235, .03), (.17, .062), (.06, .095), (-.03, .11), (-.10, .10), (-.115, .05)], .080, (s * .100, 0, 0), "leather", BLK, Rz(-pi / 2), .014); g.box((.074, .31, .014), (s * .100, -.055, .007), "iron", IRON, .003); g.lathe([(.050, 0), (.056, .008), (.050, .02)], 18, (s * .095, -.010, KNEE - .02), "paint", GOLD, S(.72, .72, 1))
    g = part(k + "_arm"); g.ball(.042, (s * .235, 0, SHO), 14, "iron", IRON); spindle(g, (s * .237, 0, SHO - .03), (s * .262, .015, ELB + .03), .036, .023, COAT); g.ball(.031, (s * .262, .015, ELB), 12, "iron", IRON)
    g = part(k + "_fore"); spindle(g, (s * .262, .012, ELB - .02), (s * .275, -.040, WRI + .04), .025, .019, COAT); g.lathe([(.030, 0), (.044, .01), (.044, .045), (.032, .055)], 16, (s * .272, -.032, WRI + .06), "paint", GOLD); g.box((.026, .062, .075), (s * .276, -.048, WRI), "paint", "#b8ae9a", .010); w = np.array([s * .276, -.048, WRI - .034])
    for i, (y, L) in enumerate(((-.029, .225), (-.010, .265), (.010, .245), (.028, .195))):                          # fingers for reaching into things
        p = w + [0, y, 0]; a = p + [s * .004, y * .35, -L * .42]; b = a + [-s * .010, -.006 + y * .15, -L * .36]; c = b + [-s * .030, -.016, -L * .28]; g.tube([p, a, b, c], [.0090, .0076, .0062, .0010], 8, "paint", "#b8ae9a", cols=["#ffffff", "#e0d0c0", "#a05a4c", "#5a1410"]); [g.ball(.0095, tuple(q), 8, "iron", IRON) for q in (a, b)]
    p = w + [0, -.034, .020]; g.tube([p, p + [-s * .012, -.050, -.052], p + [-s * .026, -.066, -.140]], [.009, .0075, .001], 8, "paint", "#b8ae9a", cols=["#ffffff", "#c09080", "#5a1410"])
    if s < 0:
        with g.at(T(-.276, -.075, WRI - .03), Rx(.62)): g.poly([(-.016, .06), (.016, .06), (.016, -.42), (.004, -.50), (-.004, -.47), (-.016, -.40)], .007, (0, 0, 0), "steel", "#7a7672", None, .002); g.box((.11, .026, .018), (0, 0, .06), "brass", "#6a5024", .005); g.cyl(.013, .11, (0, 0, .12), 10, "leather", "#140e0b"); [g.poly([(-.013, -.10 - q), (.012, -.12 - q), (.008, -.22 - q), (-.010, -.19 - q)], .0085, (0, 0, 0), "wet", "#2a0504", None, .0006) for q in (0, .14, .24)]
# and then pulled: legs most, the back a little, and everything narrower for it. The head stays as it was
def stretch(D, PIV, KX, KY, w, keep, top):
    wz = lambda z: np.interp(z, KX, KY); sl = np.diff(KY) / np.diff(KX)
    for n, g in D.items():
        p = np.array(PIV[n], float); k = n in keep; q = p.copy(); q[2] = wz(p[2])
        if not k: q[0] *= w[0]; q[1] *= w[1]
        for V, N in zip(g.V, g.N):
            if k: continue
            z = V[:, 2] + p[2]; N /= np.stack([0 * z + w[0], 0 * z + w[1], sl[np.clip(np.searchsorted(KX, z) - 1, 0, len(sl) - 1)]], 1); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; V[:, 0] = (V[:, 0] + p[0]) * w[0] - q[0]; V[:, 1] = (V[:, 1] + p[1]) * w[1] - q[1]; V[:, 2] = wz(z) - q[2]
        PIV[n] = tuple(float(v) for v in q)
LEG = ('_shin',); LIFT = {k: 0 if k.endswith(LEG) else UP + (LONG if k in ('head', 'jaw', 'eyeL', 'eyeR') else 0) for k in PIV}; PIV = {k: (v[0], v[1], v[2] + LIFT[k]) for k, v in PIV.items()}
stretch(D, PIV, [-1, .12, .53, 1.01, 1.77, 5], [-1, .12, .62, 1.21, 2.08, 5.31], (.82, .84), {'head', 'jaw', 'eyeL', 'eyeR', 'key'}, 0)
json.dump({k: [round(float(x), 4) for x in v] for k, v in PIV.items()}, open(os.path.join(ASSETS, "nutcracker.json"), "w")); glb = GLB(); [glb.mesh(n, g, (0, 0, 0), extras=None) for n, g in D.items()]; glb.save(os.path.join(ASSETS, "nutcracker.glb")); print(sum(g.tris() for g in D.values()))
if len(sys.argv) > 1 and sys.argv[1] == "preview":
    clear()
    for n, g in D.items(): o = to_object(g, n); o.location = PIV[n]
    LI = [((-.9, -3.0, 2.0), 130, "#ffedd0", .15), ((1.8, 1.2, 2.2), 30, "#7fa8ff", .4)]; W_ = (.003, .004, .006)
    render(sys.argv[2] + "a.png", (1.3, -4.6, 1.45), (0, 0, 1.45), 41, (460, 760), LI, W_, exposure=.3); render(sys.argv[2] + "c.png", (.16, -1.75, 2.34), (0, 0, 2.42), 50, (620, 760), [((-.4, -1.9, 2.3), 24, "#ffedd0", .1), ((.9, .3, 2.8), 14, "#7fa8ff", .3)], W_, exposure=.3)
