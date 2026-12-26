"""The Nutcracker once it has stepped down from its niche. What stands there by day is paint; this is what was under it.
Every part's origin is its pivot, so the runtime can move it like clockwork. usage: nutcracker.py [preview <prefix>]"""
import sys
from dread import *
from toys import pi
D = {}; r = np.random.default_rng(22); COAT, COATD, GOLD, BLK, IV, IRON = "#2a0908", "#0e0404", "#4a371a", "#0a0808", "#554d3e", "#6a6560"
HIP, KNEE, SHO, ELB, WRI, NECK = .84, .44, 1.47, 1.02, .60, 1.60
PIV = dict(torso=(0, 0, HIP), head=(0, 0, NECK), jaw=(0, -.02, NECK + .14), spring=(0, 0, NECK - .07), key=(0, .15, 1.30), eyeL=(.0589, -.150, NECK + .275), eyeR=(-.0589, -.150, NECK + .275), **{k + n: (s * x, y, z) for k, s in (("L", 1), ("R", -1)) for n, x, y, z in (("_thigh", .095, 0, HIP), ("_shin", .100, -.012, KNEE), ("_arm", .235, 0, SHO), ("_fore", .262, .015, ELB))})
def part(n): D[n] = Geo(); p = PIV[n]; D[n].at(T(-p[0], -p[1], -p[2])); return D[n]
def spindle(g, a, b, r0, r1, c, mat="paint"):
    """Thin turned limb with the paint worn off along it."""
    a, b = np.array(a, float), np.array(b, float); t = np.linspace(0, 1, 26); w = r0 + (r1 - r0) * t + .007 * np.sin(t * pi) + .010 * np.exp(-((t - .06) / .03) ** 2) + .010 * np.exp(-((t - .94) / .03) ** 2) - .006 * np.exp(-((t - .14) / .03) ** 2)
    g.tube(a + (b - a) * t[:, None], w, 14, mat, c, cols=["#ffffff" if r.random() < .72 else "#8a7a6a" for _ in t], var=.1)
def splinter(g, p, n_, L=.05): [g.box((.006, .004, L * r.uniform(.5, 1.2)), (p[0] + r.uniform(-.02, .02), p[1], p[2] + r.uniform(-.02, .02)), "pine", "#8a6a48", .0008, Rz(math.atan2(n_[0], -n_[1])) @ Rx(r.uniform(-.5, .1)) @ Ry(r.uniform(-.4, .4))) for _ in range(5)]
def weep(g, p, L, w=.006): g.tube([(p[0], p[1], p[2]), (p[0] + .002, p[1] - .002, p[2] - L * .5), (p[0] - .001, p[1], p[2] - L)], [w * .5, w * .6, w], 6, "wet", "#260504")

# torso: a narrow barrel, the coat split down the front with the works showing ---------------------------------------------------------------
g = part("torso"); f = Field((-.27, -.20, .74), (.27, .20, 1.62), .006, 4); X, Y, Z = f.X, f.Y, f.Z; n1, n2 = f.noise(.10, 3), f.noise(.025, 2); th = np.arctan2(X, -Y); rad = np.sqrt(X ** 2 + (Y / .74) ** 2); prof = np.interp(Z, [.76, .86, 1.02, 1.12, 1.30, 1.46, 1.55, 1.60], [.165, .160, .112, .108, .165, .195, .150, .060]); d = (rad - prof) * .8; shell = np.maximum(d, -(d + .012)); shell = np.maximum(shell, np.abs(Z - 1.18) - .42)
split = np.maximum(np.abs(X + .012 * np.sin(Z * 23) + .02 * n1) - .046 * ss(.98, 1.16, Z) * ss(1.54, 1.40, Z) - .004, Y); shell = np.maximum(shell, -split); [shell := np.maximum(shell, -(f.ell(c, q) + .012 * n1)) for c, q in (((.12, -.12, 1.10), (.035, .06, .05)), ((-.15, -.08, 1.36), (.03, .06, .06)), ((.10, .10, 1.42), (.05, .05, .05)))]
shell = shell + n1 * .003 + n2 * .001; V, N, F = f.mesh(shell, 11000); s1, s2 = f.sample(n1, V), f.sample(n2, V); C = lerp(col(COAT), col(COATD), ss(-.3, .9, s1 + .3 * s2)); C = lerp(C, col("#7a5c40"), ss(.62, .80, s2 + .4 * s1) * .8); C = lerp(C, col("#050303"), ss(.012, .0, f.sample(split, V)) * .8); g.add(V, N, cubeuv(V, N, TILE["paint"]), C * f.cavity(shell, V, N, .012)[:, None], F, "paint")
g.lathe([(0, .80), (.085, .80), (.075, 1.0), (.08, 1.2), (.13, 1.4), (.09, 1.52), (0, 1.54)], 20, (0, .01, 0), "black", "#040202", S(1, .7, 1)); g.tube([(math.sin(k * .9) * .032, -.066 + .012 * math.cos(k * 1.7), 1.06 + k * .017) for k in range(24)], .015, 9, "wet", "#3a0b09"); g.tube([(.02 * math.sin(k * 1.3), -.082, 1.10 + k * .03) for k in range(11)], .0055, 6, "steel", "#8a8a90"); [weep(g, (x, -.118, z), L) for x, z, L in ((.03, 1.14, .13), (-.028, 1.10, .17), (.0, 1.05, .10))]
for i in range(5):                                                                                    # frogging, most of it hanging
    z = 1.13 + i * .068; w = float(np.interp(z, [1.12, 1.30, 1.46], [.108, .165, .195])) * .72
    for s in (-1, 1):
        if (i, s) in ((1, 1), (3, -1)): g.tube([(s * w, -.105, z), (s * w * .8, -.150, z - .05), (s * w * .75, -.150, z - .12)], .006, 6, "paint", GOLD); continue
        g.tube([(s * .055, -.137 - i * .002, z - .008), (s * w * .7, -.128, z), (s * w, -.100, z + .004)], .0065, 6, "paint", GOLD); g.ball(.011, (s * .062, -.140, z - .006), 9, "brass", "#6a5024")
g.lathe([(.113, 0), (.121, .01), (.121, .05), (.113, .06)], 28, (0, 0, 1.03), "leather", "#2a211a", S(1, .76, 1)); g.box((.07, .016, .066), (0, -.094, 1.06), "brass", "#6a5024", .006)
for s in (-1, 1): g.lathe([(0, 0), (.055, .0), (.088, .012), (.080, .036), (0, .058)], 18, (s * .215, 0, 1.495), "paint", GOLD, Ry(s * .22)); [g.cyl(.0055, r.uniform(.04, .11), (s * .220 + math.cos(a) * .078, math.sin(a) * .078, 1.455), 5, "paint", GOLD) for a in np.linspace(0, 2 * pi, 15, endpoint=False) if r.random() < .75]; g.cyl(.030, .10, (s * .205, 0, SHO), 12, "iron", IRON, Ry(pi / 2)); g.cyl(.045, .05, (s * .095, 0, HIP - .01), 14, "iron", IRON)
g.cyl(.034, .05, (0, .125, 1.30), 14, "brass", "#6a5024", Rx(pi / 2)); splinter(g, (.12, -.115, 1.13), (.5, -1)); splinter(g, (-.15, -.085, 1.32), (-.7, -1))
g = part("spring"); t = np.linspace(0, 1, 110); g.tube([(math.cos(x * 40) * .040, math.sin(x * 40) * .040, NECK - .07 + x * .13) for x in t], .0055, 6, "steel", "#8a8a90"); g.tube([(math.sin(x * 7) * .012, .0, NECK - .07 + x * .15) for x in t[::10]], .016, 9, "wet", "#3a0b09")

# head: porcelain over something that was alive. the mouth never closes; the block in it does ------------------------------------------------------
HS, HC = 1.9, np.array([0, -.035, NECK + .26]); HT = T(*HC) @ S(HS); g = part("head"); K = dict(gape=.082, wide=.0335, thin=.98, nose=.35, eye=(.031, .008), er=(.0225, .0235), long=.0)
f = Field((-.115, -.150, -.235), (.115, .130, .145), .0024, 22); h, m, sk, n = skull(f, **K); V, N, F = f.mesh(h, 20000); C = paint(f, h, V, N, m, sk, n, ("#a89f8c", "#e2dac8"), .95, "#1c1210", "#8a7a68", 1.)
q = V; rouge = np.exp(-((np.c_[np.abs(q[:, 0]), q[:, 1:]] - [.050, -.066, -.036]) ** 2).sum(1) / .00022); C = lerp(C, col("#5a1410"), rouge * .75); must = np.exp(-((q[:, 2] + .052 - .10 * np.abs(q[:, 0]) - 5 * q[:, 0] ** 2) / .0045) ** 2) * (np.abs(q[:, 0]) < .056) * (q[:, 1] < -.03); C = lerp(C, col("#0a0706"), must * .9)
for s in (-1, 1): run = np.exp(-((q[:, 0] - s * (.031 + .003 * np.sin(q[:, 2] * 90))) / .0042) ** 2) * ss(.0, -.012, q[:, 2]) * ss(-.10, -.05, q[:, 2]) * (q[:, 1] < -.03); C = lerp(C, col("#1a0504"), run * .9)
with g.at(HT):
    g.add(V, N, cubeuv(V, N, .34), C, F, "paint"); teeth(g, .029, -.0555, 0, r, 0, 8, 1.35, down=False, gap=.0); teeth(g, .024, -.0600, 0, r, 0, 7, 1.0, y0=-.062, down=False, gap=.15); g.ball(.030, (0, -.012, -.110), 14, "black", "#010000", None, (1, .5, 1.7), 0)
    [g.tube([(s * .021, -.074, -.062), (s * .024, -.074, -.105), (s * .017, -.068, -.150)], [.0016, .0011, .0020], 5, "wet", "#4a1210") for s in (-1, 1)]
hz = .055                                                                                               # the shako, knocked crooked
with g.at(HT, T(.004, .012, hz), Ry(.13), Rx(-.10)):
    g.lathe([(.0, .0), (.079, 0), (.082, .006), (.078, .016)], 26, (0, 0, 0), "paint", GOLD, S(1, 1.16, 1)); f2 = Field((-.115, -.125, .005), (.115, .125, .20), .0045, 9); X, Y, Z = f2.X, f2.Y, f2.Z; a1 = f2.noise(.06, 2); rr = np.sqrt(X ** 2 + (Y / 1.14) ** 2); hat = np.maximum(rr - (.077 + .06 * Z) - .010 * a1 * ss(.05, .15, Z), np.abs(Z - .088) - .080 - .012 * a1); hat = np.maximum(hat, -(f2.ell((.07, -.06, .175), (.05, .05, .045)) + .01 * a1)); V, N, F = f2.mesh(hat, 3600); g.add(V, N, cubeuv(V, N, .5), lerp(col("#100d0d"), col("#2c2420"), ss(.2, .9, f2.sample(a1, V))) * f2.cavity(hat, V, N, .01)[:, None], F, "felt")
    g.lathe([(0, .012), (.055, .006), (.064, -.004), (0, -.008)], 18, (0, -.070, .004), "leather", "#0e0b0a", Rx(.30)); g.tube([(-.073, -.050, .0), (-.074, -.062, -.07), (-.05, -.080, -.155), (.0, -.092, -.200)], .0022, 5, "leather", "#120d0a")
n_ = 520; a = r.uniform(-.22 * pi, 1.22 * pi, n_); P = np.stack([np.cos(a) * .070, .018 + np.sin(a) * .086, r.uniform(-.015, .062, n_)], 1); Q = norm((P - [0, .018, .02]) * [1, 1, .2]); t = np.linspace(0, 1, 7); Ln = r.uniform(.14, .34, n_); cl = np.round(a * 6) * 1.9; path = P[:, None] + Q[:, None] * (np.sin(np.minimum(t * 2.6, 1.57)) * .012)[None, :, None] + np.stack([.010 * t * np.sin(t * 5 + cl[:, None]), .010 * t + .008 * t * np.sin(t * 4 + cl[:, None] * 2), -Ln[:, None] * t ** 1.1], -1)
with g.at(HT): strands(g, P, None, Q, Ln, r.uniform(.007, .014, n_), 6, 0, 0, "#100d0b", "#4a443a", .3, soft=.5, path=path, long=True)                                    # long and wet
for nme, s in (("eyeL", 1), ("eyeR", -1)): g = part(nme); g.at(HT); stare(g, (s * .031, .008), ("#6a7a78", "#b8c4bc"), "#c8bca8", .86, .13, .004)
g = part("jaw"); g.at(HT); g.box((.050, .046, .060), (0, -.046, -.150), "pine", "#3a2a1e", .006); teeth(g, .024, 0, -.119, r, 0, 8, 1.25, y0=-.082, up=False, gap=.05); g.tube([(0, -.030, -.118), (0, -.062, -.110), (.003, -.092, -.116), (.004, -.102, -.142)], [.012, .013, .011, .006], 10, "wet", "#4a1412")
n_ = 170; P = np.stack([r.uniform(-.026, .026, n_), r.uniform(-.074, -.066, n_), r.uniform(-.178, -.150, n_)], 1); N_ = np.tile([0, -1., 0], (n_, 1)); strands(g, P, norm(N_ * .25 + [0, 0, -1]), N_, r.uniform(.05, .15, n_), r.uniform(.006, .011, n_), 4, .2, .10, "#0e0a09", "#3a1614", .2, long=True)
g = part("key"); g.cyl(.012, .15, (0, .215, 1.30), 12, "brass", "#7a5c28", Rx(pi / 2)); [g.tube([(s * .075 + math.cos(a) * .066, .285, 1.30 + math.sin(a) * .048) for a in np.linspace(0, 2 * pi, 22, endpoint=False)], .010, 8, "brass", "#7a5c28", True) for s in (-1, 1)]

# limbs -------------------------------------------------------------------------------------------------------------------------------------
for k, s in (("L", 1), ("R", -1)):
    g = part(k + "_thigh"); spindle(g, (s * .095, 0, HIP - .02), (s * .100, -.012, KNEE + .03), .056, .040, IV); g.ball(.040, (s * .100, -.012, KNEE), 14, "iron", IRON); splinter(g, (s * .10, -.055, .62), (0, -1), .07); weep(g, (s * .10, -.050, .60), .12, .005)
    g = part(k + "_shin"); spindle(g, (s * .100, -.012, KNEE - .02), (s * .100, .0, .10), .046, .036, BLK, "leather"); g.poly([(-.10, 0), (.22, 0), (.235, .03), (.17, .062), (.06, .095), (-.03, .11), (-.10, .10), (-.115, .05)], .098, (s * .100, 0, 0), "leather", BLK, Rz(-pi / 2), .014); g.box((.090, .31, .014), (s * .100, -.055, .007), "iron", IRON, .003); g.lathe([(.050, 0), (.056, .008), (.050, .02)], 18, (s * .100, -.010, KNEE - .07), "paint", GOLD)
    g = part(k + "_arm"); g.ball(.042, (s * .235, 0, SHO), 14, "iron", IRON); spindle(g, (s * .237, 0, SHO - .03), (s * .262, .015, ELB + .03), .044, .032, COAT); g.ball(.033, (s * .262, .015, ELB), 12, "iron", IRON)
    g = part(k + "_fore"); spindle(g, (s * .262, .012, ELB - .02), (s * .275, -.040, WRI + .04), .034, .025, COAT); g.lathe([(.030, 0), (.044, .01), (.044, .045), (.032, .055)], 16, (s * .272, -.032, WRI + .06), "paint", GOLD); g.box((.026, .062, .075), (s * .276, -.048, WRI), "paint", "#b8ae9a", .010); w = np.array([s * .276, -.048, WRI - .034])
    for i, (y, L) in enumerate(((-.026, .115), (-.009, .135), (.009, .125), (.025, .100))):                          # fingers for reaching into things
        p = w + [0, y, 0]; a = p + [s * .004, y * .35, -L * .42]; b = a + [-s * .010, -.006 + y * .15, -L * .36]; c = b + [-s * .022, -.010, -L * .28]; g.tube([p, a, b, c], [.0085, .0075, .0065, .0028], 8, "paint", "#b8ae9a", cols=["#ffffff", "#e0d0c0", "#a05a4c", "#5a1410"]); [g.ball(.0095, tuple(q), 8, "iron", IRON) for q in (a, b)]
    p = w + [0, -.034, .020]; g.tube([p, p + [-s * .012, -.034, -.032], p + [-s * .022, -.046, -.080]], [.009, .0075, .003], 8, "paint", "#b8ae9a", cols=["#ffffff", "#c09080", "#5a1410"])
    if s < 0:
        with g.at(T(-.276, -.075, WRI - .03), Rx(.62)): g.poly([(-.016, .06), (.016, .06), (.016, -.42), (.004, -.50), (-.004, -.47), (-.016, -.40)], .007, (0, 0, 0), "steel", "#7a7672", None, .002); g.box((.11, .026, .018), (0, 0, .06), "brass", "#6a5024", .005); g.cyl(.013, .11, (0, 0, .12), 10, "leather", "#140e0b"); [g.poly([(-.013, -.10 - q), (.012, -.12 - q), (.008, -.22 - q), (-.010, -.19 - q)], .0085, (0, 0, 0), "wet", "#2a0504", None, .0006) for q in (0, .14, .24)]
json.dump({k: [round(float(x), 4) for x in v] for k, v in PIV.items()}, open(os.path.join(ASSETS, "nutcracker.json"), "w")); glb = GLB(); [glb.mesh(n, g, (0, 0, 0), extras=None) for n, g in D.items()]; glb.save(os.path.join(ASSETS, "nutcracker.glb")); print(sum(g.tris() for g in D.values()))
if len(sys.argv) > 1 and sys.argv[1] == "preview":
    clear()
    for n, g in D.items(): o = to_object(g, n); o.location = PIV[n]
    LI = [((-.4, -3.0, 1.5), 60, "#ffedd0", .15), ((1.8, 1.2, 2.2), 30, "#7fa8ff", .4)]; W_ = (.003, .004, .006)
    render(sys.argv[2] + "a.png", (.7, -3.9, 1.25), (0, 0, 1.14), 45, (460, 760), LI, W_, exposure=.3); render(sys.argv[2] + "c.png", (.16, -1.25, 1.72), (0, 0, 1.78), 50, (620, 760), [((-.4, -1.6, 1.5), 13, "#ffedd0", .1), ((.9, .3, 2.1), 10, "#7fa8ff", .3)], W_, exposure=.3)
