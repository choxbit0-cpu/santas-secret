"""The Prototype, Drawing no. 1. Seven foot of carved ash, painted once, and never sanded. Half a plaster face, a beard of nails.
Rigid parts with their origins on their pivots, like the Nutcracker. usage: prototype.py [preview <prefix>]"""
import sys
from geo import *
from santa_util import ss, lerp
pi = math.pi; D = {}; r = np.random.default_rng(1892); ASH, ASHD, RAW, IRON, RED, CREAM = "#7d7a72", "#24211f", "#b8ad9c", "#5a5550", "#5e1a18", "#aeb0a4"
HC = np.array([0, -.045, 1.975])
PIV = dict(pelvis=(0, 0, 1.02), torso=(0, 0, 1.10), neck=(0, .01, 1.70), head=(0, -.01, 1.80), jaw=(0, .030, 1.905), key=(0, .16, 1.40), **{k + n: (s * x, y, z) for k, s in (("L", 1), ("R", -1)) for n, x, y, z in (("_arm", .270, 0, 1.600), ("_fore", .300, .01, 1.150), ("_hand", .310, -.01, .680), ("_thigh", .125, 0, .980), ("_shin", .135, -.01, .530), ("_foot", .135, .015, .095))})
def part(n): D[n] = Geo(); p = PIV[n]; D[n].at(T(-p[0], -p[1], -p[2])); return D[n]
def carve(g, lo, hi, fn, n, seed, vox=.0046, cracks=3, paint=None, dark=0., chis=1., mat="pine", cut=None, c0=ASH):
    """Wood somebody took a chisel to: shallow scoops, grain, splits that run with the length of it, paint where there is any left."""
    f = Field(lo, hi, vox, seed); q = np.random.default_rng(seed); X, Y, Z = f.X, f.Y, f.Z; n1, n2 = f.noise(.09, 3), f.noise(.034, 2); h = fn(f) if fn.__code__.co_argcount == 1 else fn(f, n1); lines = np.sin(X * 330 + Y * 210 + n1 * 6 + Z * 9)
    h = h + chis * (.0042 * np.abs(n2) + .0020 * n1) + .0005 * lines; mid = (np.array(lo) + hi) / 2; CR = np.full_like(h, 1.)
    for _ in range(cracks):
        a = q.uniform(0, 2 * pi); u, v = (X - mid[0]) * math.cos(a) + (Y - mid[1]) * math.sin(a), -(X - mid[0]) * math.sin(a) + (Y - mid[1]) * math.cos(a); zc = q.uniform(lo[2] + .2 * (hi[2] - lo[2]), hi[2] - .2 * (hi[2] - lo[2])); L = q.uniform(.25, .5) * (hi[2] - lo[2])
        w = .0034 * (1 - ((Z - zc) / L) ** 2); CR = np.minimum(CR, np.maximum(np.maximum(np.abs(u + .007 * np.sin(Z * 31 + a * 9) + .006 * n1) - w, -v), -(h + .018)))
    h = smax(h, -CR, .0016)
    if cut is not None: h = np.maximum(h, cut(f, n1))
    V, N, F = f.mesh(h, n); s1, s2, sl = f.sample(n1, V), f.sample(n2, V), f.sample(lines, V); C = lerp(col(c0), col(ASHD), np.clip(ss(-.4, 1., s1 + .25 * s2) * .55 + dark, 0, 1)) * (1 + .10 * sl)[:, None]; C = lerp(C, col(RAW), ss(.45, .75, s2 - .3 * s1) * .35)
    if paint is not None: C = paint(f, V, N, C, s1, s2)
    C = lerp(C, col("#080403"), ss(.0030, .0, f.sample(CR, V)) * .95); g.add(V, N, cubeuv(V, N, .42), C * (f.cavity(h, V, N, .013) ** 1.15)[:, None], F, mat); return f, h
def flake(C, c, s1, s2, left=.0, where=1.):
    """Old paint: whole in the middle, curling at the edge, gone in places."""
    k = s1 + .75 * s2 - left; on = ss(-.02, .03, k) * where; C = lerp(C, col(c) * (.86 + .22 * np.clip(s1, -1, 1))[:, None], on); return lerp(C, col("#1a0f0a"), np.exp(-(k / .035) ** 2) * .55 * where)
def rust(g, p, s=.007): g.ball(s, p, 8, "iron", IRON, None, (1, .7, 1))
def pin(g, c, L, rad=.016): g.cyl(rad, L, c, 12, "iron", IRON, Ry(pi / 2)); [g.ball(rad * 1.25, (c[0] + s * L / 2, c[1], c[2]), 9, "iron", IRON, None, (.5, 1, 1)) for s in (-1, 1)]
def joint(g, c, rad): f = lambda f: f.ell(c, (rad, rad, rad)); carve(g, [v - rad * 1.2 for v in c], [v + rad * 1.2 for v in c], f, 700, int(c[2] * 997), .0055, 1, None, .35)
# pelvis: a saddle of wood between two balls ---------------------------------------------------------
g = part("pelvis")
def F_(f): A = np.abs(f.X); h = smin(f.ell((0, .0, 1.045), (.128, .080, .070)), f.ell((.085, 0, 1.035), (.062, .066, .078), None, A), .03); h = smin(h, f.cap((0, -.005, 1.02), (0, -.012, .935), .052, .030), .03); return smax(h, -f.ell((.125, 0, .975), (.064, .08, .062), None, A), .008)
carve(g, (-.17, -.11, .89), (.17, .11, 1.14), F_, 3400, 3, .0046, 3); g.lathe([(.078, 0), (.088, .008), (.088, .030), (.078, .038)], 26, (0, 0, 1.082), "leather", "#2a1d14", S(1.42, .98, 1))
# what it has been trying on, tied to its belt --------------------------------------------------------
for i, (a, L, c) in enumerate(((-2.35, .16, "#c79e80"), (-1.95, .24, "#7a1a16"), (-1.1, .13, "#d2ac8e"), (-.62, .21, "#2c5236"), (.35, .17, "#c79e80"))):
    p = np.array([math.cos(a) * .128, math.sin(a) * .092, 1.095]); e = p + np.array([math.cos(a) * .022, math.sin(a) * .030, -L]); g.tube([p, (p + e) / 2 + [math.cos(a) * .012, math.sin(a) * .012, 0], e], .0028, 5, "felt", "#8a7a5c"); hand = i % 2 == 0
    g.lathe([(.013, 0), (.017, -.004), (.017, -.020), (.013, -.024)], 12, tuple(e), "felt", "#d8d0c0" if not hand else "#5a1410"); g.ball(.020, tuple(e + [0, 0, -.040]), 10, "skin" if hand else "felt", c, Rz(a), (.62, 1, 1.15))
    if hand: [g.tube([e + [-math.sin(a) * y, math.cos(a) * y, -.052], e + [-math.sin(a) * y * 1.3 + math.cos(a) * .006, math.cos(a) * y * 1.3 + math.sin(a) * .006, -.075], e + [-math.sin(a) * y * 1.2 + math.cos(a) * .002, math.cos(a) * y * 1.2, -.092]], [.0058, .0052, .0040], 6, "skin", c, cols=["#ffffff", "#ffffff", "#8a4a40"]) for y in (-.014, -.005, .005, .014)]
    else: g.ball(.017, tuple(e + [0, 0, -.060]), 9, "felt", c, Rz(a), (.6, 1.1, 1.1))
# legs ------------------------------------------------------------------------------------------------------
for k, s in (("L", 1), ("R", -1)):
    g = part(k + "_thigh"); x0, x1 = s * .125, s * .135
    def F_(f): h = smin(f.cap((x0, 0, .965), (x1, -.012, .600), .045, .030), f.ell((x0 + s * .006, -.016, .83), (.044, .047, .13)), .03); return smin(h, f.cap((x0, 0, .98), (x0, 0, .97), .056), .012)
    carve(g, (x0 - .075, -.085, .565), (x0 + .085, .075, 1.045), F_, 2600, 11 + s, cracks=4); g.ball(.030, (x1, -.010, .56), 12, "iron", IRON, None, (.8, 1, 1.2)); pin(g, (x1, -.01, .53), .094)
    g = part(k + "_shin")
    def F_(f): h = smin(f.cap((x1, -.010, .500), (x1, .012, .125), .032, .020), f.ell((x1, .016, .385), (.036, .042, .105)), .025); h = smin(h, f.ell((x1, -.026, .520), (.043, .036, .050)), .014); return smin(h, f.cap((x1, -.030, .46), (x1, -.006, .16), .013, .010), .012)
    carve(g, (x1 - .07, -.085, .095), (x1 + .07, .080, .590), F_, 2800, 15 + s, cracks=4, dark=.10 if s < 0 else 0); g.ball(.029, (x1, .015, .100), 12, "iron", IRON)
    if s < 0: g.tube([(x1 + math.cos(a) * .036, .006 + math.sin(a) * .036, .20 + a * .0042) for a in np.linspace(0, 44, 130)], .0034, 5, "felt", "#8a7a5c"); [g.box((.020, .010, .15), (x1 + math.cos(a) * .034, .006 + math.sin(a) * .034, .285), "pine", RAW, .002, Rz(a)) for a in (-2.2, -.7, .8)]          # a splint, tied on by something without fingers
    g = part(k + "_foot")
    def F_(f):
        h = smin(f.ell((x1, .035, .042), (.034, .050, .044)), f.cap((x1, .010, .062), (x1, -.120, .026), .034, .022), .03)
        for j in range(4): u = (j - 1.5) * .0185; h = smin(h, f.cap((x1 + u * .8, -.100, .026), (x1 + u * 1.35, -.205 + abs(u) * .9, .012), .0125, .0075), .006)
        return np.maximum(h, .001 - f.Z)
    carve(g, (x1 - .065, -.235, -.006), (x1 + .065, .100, .110), F_, 2400, 19 + s, .0040, 1, dark=.12, chis=.5)
# torso: a barrel of a chest carved into ribs, the works showing through a hole in the front ------------------------------------
g = part("torso"); HOLE = np.array([0, -.10, 1.375])
def F_(f, n1):
    A = np.abs(f.X); h = smin(f.ell((0, .012, 1.455), (.196, .128, .190)), f.cap((0, 0, 1.592), (.235, 0, 1.600), .046, .044, A), .05); h = smin(h, f.cap((0, .020, 1.10), (0, .020, 1.33), .056, .092), .06); h = smin(h, f.cap((.02, -.095, 1.585), (.19, -.045, 1.628), .014, .012, A), .014); h = smin(h, f.cap((0, .10, 1.62), (0, .055, 1.14), .030, .022), .03)
    k = ss(1.20, 1.27, f.Z) * ss(1.60, 1.52, f.Z) * ss(.06, -.02, f.Y); h = h + k * .0085 * np.sin((f.Z + .34 * A - .25 * f.Y) * 2 * pi / .054); a = np.arctan2(f.Z - HOLE[2], f.X); R_ = np.sqrt(f.X ** 2 + (f.Z - HOLE[2]) ** 2) - (.093 + .007 * np.sin(a * 5 + 1) + .010 * n1 + .012 * np.maximum(0, np.sin(a * 3 + .6)) ** 8); return smax(h, -np.maximum(R_, f.Y - .045), .004)
def P_(f, V, N, C, s1, s2):
    w = ss(1.13, 1.17, V[:, 2] + .02 * s1); C = flake(C, RED, s1, s2, .10, w); tr = np.exp(-(V[:, 0] / .020) ** 4) * (V[:, 1] < 0); C = flake(C, CREAM, s1, s2, .08, tr * w); inn = ss(.10, .075, np.hypot(V[:, 0], V[:, 2] - HOLE[2])) * (V[:, 1] > -.10); return lerp(C, col("#060302"), inn * .95)
carve(g, (-.30, -.155, 1.03), (.30, .165, 1.67), F_, 8500, 7, .0056, 7, P_)
for z in (1.545, 1.225): g.ball(.019, (.002, -np.interp(z, (1.22, 1.55), (.098, .118)), z), 12, "brass", "#9a7434", None, (1, .5, 1))
[pin(g, (s * .262, 0, 1.600), .05, .034) for s in (-1, 1)]; g.lathe([(.090, -.010), (.104, -.012), (.106, .004), (.092, .008)], 34, (0, -.088, 1.375), "brass", "#a07a38", Rx(pi / 2)); g.cyl(.100, .004, (0, .030, 1.375), 24, "black", "#020101", Rx(pi / 2))
sp = np.linspace(0, 1, 170); g.tube([(math.cos(x * 46) * (.010 + .078 * x), -.050 - .012 * x + .004 * math.sin(x * 9), 1.375 + math.sin(x * 46) * (.010 + .078 * x)) for x in sp], .0045, 5, "steel", "#c8ccd4"); g.cyl(.011, .16, (0, .0, 1.375), 10, "iron", IRON, Rx(pi / 2)); g.cyl(.045, .03, (0, .125, 1.40), 16, "brass", "#a07a38", Rx(pi / 2))
for x, z, L in ((-.050, 1.300, .21), (.018, 1.290, .30), (.052, 1.312, .15)): g.tube([(x, -.066, z), (x * 1.05, -.112, z - .012), (x + .006, -.108, z - L * .55), (x - .004, -.098, z - L)], [.0048, .0050, .0040, .0060], 6, "wet", "#360806")         # it is not all springs in there
for s, z0 in ((1, 1.55), (-1, 1.50)):                                                                          # two more arms, folded up behind the shoulders until it needs them
    a = np.array([s * .11, .105, z0]); b = a + np.array([s * .235, .150, .355 if s > 0 else .300]); c = b + np.array([s * .130, -.215, -.300]); d = norm(c - b)
    carve(g, np.minimum(a, b) - .045, np.maximum(a, b) + .045, lambda f: smin(f.cap(a, b, .021, .015), f.ell(b, (.024, .024, .024)), .008), 900, 40 + s, .0056, 2, None, .25); carve(g, np.minimum(b, c) - .04, np.maximum(b, c) + .04, lambda f: f.cap(b, c, .017, .009), 700, 44 + s, .0056, 2, None, .15); u = norm(np.cross(d, [0, 1, 0]))
    for q in (-.5, -.17, .17, .5): e = c + (d + u * q * .8) * .060; g.tube([c, e, e + (d + u * q * .15 + np.array([0, -.5, -.1])) * .070], [.0068, .0050, .0012], 6, "pine", RAW, cols=["#ffffff", "#c09a78", "#4a1410"])
# neck ------------------------------------------------------------------------------------------------------
g = part("neck"); carve(g, (-.06, -.06, 1.60), (.06, .08, 1.875), lambda f: smin(f.cap((0, .01, 1.63), (0, .0, 1.86), .030, .026), f.ell((0, .010, 1.70), (.040, .040, .034)), .012), 1100, 23, .0046, 3, None, .3); q = np.linspace(0, 1, 70); g.tube([(math.cos(x * 32) * .043, .008 + math.sin(x * 32) * .043, 1.725 + x * .10) for x in q], .0048, 6, "steel", "#9a9aa0")
# head: grin from hinge to hinge ---------------------------------------------------------------------------------
smile = lambda x: -.083 + 4.6 * x ** 2 + 40 * x ** 4
f = Field((-.135, -.185, -.235), (.135, .150, .225), .0030, 31); X, Y, Z = f.X, f.Y, f.Z; A = np.abs(X); n1, n2 = f.noise(.09, 3), f.noise(.030, 2); rg = np.sin(X * 330 + Y * 210 + n1 * 6 + Z * 9)
h = smin(f.ell((0, .012, .060), (.096, .122, .142)), f.ell((0, -.014, -.080), (.074, .094, .118)), .07); h = smin(h, f.ell((.056, -.066, -.028), (.034, .036, .026), None, A), .022); h = smin(h, f.cap((.074, -.074, .066), (.010, -.113, .040), .015, .017, A), .016)
h = smin(h, f.cap((0, -.105, .034), (0, -.139, -.036), .010, .021), .014); h = np.maximum(h, -Y - .1445 + .18 * (Z + .03) * (Z < .0)); h = smin(h, f.ell((0, -.082, -.162), (.036, .036, .030)), .03)                                 # the end of the nose has been knocked off
eyeR, eyeL = f.ell((.043, -.110, .012), (.0285, .070, .0300)), f.ell((-.043, -.110, .012), (.0250, .060, .0220)); h = smax(h, -np.minimum(eyeR, eyeL), .005); sm_ = Z - smile(X); mouth = np.maximum(np.abs(sm_) - .0130, Y - .030 + .2 * n1 * .01); h0 = h.copy(); inside = f.ell((0, -.020, -.080), (.062, .080, .070)); gap = np.minimum(mouth, np.maximum(inside, h + .012))
CR = np.full_like(h, 1.)                                                                                          # splits: up from the big eye, down from the crown, across the cheek
for P, w in ((((.050, -.10, .036), (.058, -.09, .085), (.046, -.07, .150), (.052, -.02, .200)), .0026), (((.060, -.09, -.010), (.072, -.07, -.040), (.066, -.07, -.062)), .0020), (((-.02, -.09, .185), (-.012, -.11, .130), (-.020, -.12, .085)), .0022), (((.02, -.12, .070), (.012, -.13, .045)), .0016)):
    for a, b in zip(P, P[1:]): CR = np.minimum(CR, f.cap(np.array(a), np.array(b), w, w * .7))
sweep = np.maximum(CR * 0 + 1, 1); chis = .0042 * np.abs(n2) + .0014 * n1 + .0004 * rg; hw = h + chis; CR2 = np.maximum(np.abs(X - (.050 + .010 * np.sin(Z * 38) + .006 * n1)) - .0032 * ss(.20, .05, Z) - .0006, np.maximum(.034 - Z, np.maximum(-(hw + .016), Y - .05))); CR3 = np.maximum(np.abs(X - (.066 + .008 * np.sin(Z * 60) + .005 * n1)) - .0022, np.maximum(np.abs(Z + .036) - .022, np.maximum(-(hw + .012), Y - .02))); CR4 = np.maximum(np.abs(X - (.012 + .010 * np.sin(Z * 47 + 2))) - .0022, np.maximum(.060 - Z, np.maximum(-(hw + .012), Y - .02))); CR = np.minimum(np.minimum(CR2, CR3), CR4); hw = smax(hw, -CR, .0014)
def skin_(V, s1, s2, sl, keep=0.): C = lerp(col(ASH), col(ASHD), ss(-.4, 1., s1 + .25 * s2) * .50) * (1 + .12 * sl)[:, None]; C = flake(C, "#a99a80", s1, s2, .34 - keep, 1.); so = np.minimum(f.sample(eyeR, V), f.sample(eyeL, V)); C = lerp(C, col("#030101"), ss(.004, -.006, so)); C = lerp(C, col("#1a0906"), ss(.022, .0, so) * .6); C = lerp(C, col("#050202"), ss(.0025, -.001, f.sample(gap, V)) * .96); return lerp(C, col("#080403"), ss(.0026, 0, f.sample(CR, V)) * .95)
def hw_add(g, d, n): V, N, F = f.mesh(d, n); s1, s2, sl = f.sample(n1, V), f.sample(n2, V), f.sample(rg, V); C = skin_(V, s1, s2, sl); return V, N, F, C, s1, s2
def tooth(g, x, up, L, w):                                                                                          # whittled pegs, one at a time, by somebody patient
    y = -(.094 * math.sqrt(max(.02, 1 - (x / .084) ** 2))) - .004; z = smile(x) + (.0135 if up else -.0135); d = -1 if up else 1; tl = r.uniform(-.0022, .0022); g.tube([(x, y + .010, z - d * .006), (x + tl * .4, y + .002, z + d * L * .35), (x + tl, y - .001, z + d * L * .8), (x + tl * 1.2, y, z + d * L)], [w * 1.05, w, w * .66, w * .12], 6, "teeth", ("#cbb488", "#a88a58", "#dccba0")[r.integers(3)], cols=["#6a4a30", "#ffffff", "#fff8e8", "#e8d8c0"])
HT = T(*HC); back = np.maximum(sm_ - .013, 0) * 0; isjaw = np.maximum(sm_ + .0130, Y - .036); g = part("head"); up = np.maximum(hw, -np.maximum(sm_ - .0130, Y - .036 - .0)); up = np.maximum(up, -np.maximum(inside, sm_ - .03)); V, N, F, C, s1, s2 = hw_add(g, up, 11000)
hat = ss(.118, .124, V[:, 2] + .10 * V[:, 1] + .010 * s1); C = flake(C, RED, s1, s2, -.02, hat); trim = np.exp(-((V[:, 2] + .10 * V[:, 1] - .110) / .0135) ** 6); C = flake(C, CREAM, s1, s2, .02, trim); C = lerp(C, col("#080403"), ss(.0026, 0, f.sample(CR, V)) * .95); C = lerp(C, col(RAW), ss(-.1425, -.1440, V[:, 1]) * .9)
with g.at(HT):
    g.add(V, N, cubeuv(V, N, .30), C * (f.cavity(up, V, N, .010) ** 1.1)[:, None], F, "pine"); xs = np.linspace(-.076, .076, 15); [tooth(g, x + r.uniform(-.001, .001), 1, r.uniform(.022, .031), .0052) for i, x in enumerate(xs) if i not in (4,)]; g.ball(.060, (0, -.008, -.070), 14, "black", "#010000", None, (.95, 1.05, .8), 0)
    g.ball(.0034, (.043, -.076, .012), 8, "glow", "#fff0d0"); g.ball(.0022, (-.043, -.082, .012), 8, "glow", "#fff0d0"); [g.cyl(.013, .012, (s * .083, .030, -.070), 12, "iron", IRON, Ry(pi / 2)) for s in (-1, 1)]
    for i in range(16): x = r.uniform(-.040, .040); y = -.118 * math.sqrt(1 - (x / .10) ** 2); p = np.array([x, y, smile(x) + .020 + r.uniform(0, .010)]); d = norm(np.array([x * 9, -.8, -.45 + r.uniform(-.15, .15)])); L = r.uniform(.010, .020); g.tube([p + d * -.01, p + d * L], .0016, 4, "iron", "#6a5548"); g.ball(.0040, tuple(p + d * L), 5, "iron", "#7a6658", None, (1, .6, 1))
# the good side: plaster, jolly, one eye shut with laughing
edge = X - (.004 + .016 * n1 + .010 * np.sin(Z * 62 + 1) + .05 * np.maximum(Z - .05, 0)); shell = np.maximum(h0 - .0065 + .0010 * n1, -(h0 + .004)); shell = np.maximum(np.maximum(np.maximum(shell, edge), Y - .022 - .030 * n1), np.maximum(Z - .092 - .020 * n1, -(sm_ - .021 - .010 * n1))); wink = np.maximum(np.abs(Z - (.026 - 17 * (X + .043) ** 2)) - .0068 * np.sqrt(np.maximum(1 - ((X + .043) / .031) ** 2, 0)), Y + .02)
hfill = np.maximum(f.ell((-.043, -.080, .010), (.034, .026, .032)), edge); shell = np.maximum(smin(shell, np.maximum(hfill, np.maximum(-(hfill + .009), Y + .072)), .008), -wink)
for P, w in ((((-.043, -.13, -.002), (-.052, -.12, -.040), (-.040, -.12, -.066)), .0013), (((-.060, -.10, .030), (-.080, -.07, .070)), .0012)):
    for a, b in zip(P, P[1:]): shell = np.maximum(shell, -np.maximum(f.cap(np.array(a), np.array(b), w * 1.2, w, None) - .0, -1) if False else -np.maximum(np.abs((X - a[0]) * (b[2] - a[2]) - (Z - a[2]) * (b[0] - a[0])) / math.hypot(b[0] - a[0], b[2] - a[2]) - w + .0006 * n2, np.maximum(np.maximum(min(a[2], b[2]) - Z, Z - max(a[2], b[2])), Y)))
V, N, F = f.mesh(shell, 6000); s1, s2 = f.sample(n1, V), f.sample(n2, V); C = lerp(col("#ddd2bd"), col("#93816a"), ss(-.1, .9, s1 + .6 * s2) * .6); C = lerp(C, col("#a8322a"), np.exp(-((V[:, 0] + .058) ** 2 + (V[:, 2] + .030) ** 2) / .00042) * .75); C = lerp(C, col("#2e2620"), np.clip(1.4 * np.exp(-((V[:, 2] - .062 + 11 * (V[:, 0] + .044) ** 2) / .0052) ** 2) * (np.abs(V[:, 0] + .044) < .032), 0, 1) * .85); C = lerp(C, col("#3a0504"), np.exp(-((V[:, 0] + .040 + .002 * np.sin(V[:, 2] * 130)) / .0034) ** 2) * ss(.014, .002, V[:, 2]) * .9); C = np.where((f.sample(h0, V) < .001)[:, None], C * .35, C)
with g.at(HT): g.add(V, N, cubeuv(V, N, .3), C * (f.cavity(shell, V, N, .008) ** 1.1)[:, None], F, "paint"); [rust(g, p, .0050) for p in ((-.092, -.030, .060), (-.090, -.020, -.010), (-.022, -.120, .083))]
g = part("jaw"); jw = np.maximum(hw, isjaw); jw = np.maximum(jw, -np.maximum(inside, -(sm_ + .040))); V, N, F, C, s1, s2 = hw_add(g, jw, 5500)
with g.at(HT):
    g.add(V, N, cubeuv(V, N, .30), C * (f.cavity(jw, V, N, .010) ** 1.1)[:, None], F, "pine"); xs = np.linspace(-.071, .071, 14); [tooth(g, x + r.uniform(-.001, .001), 0, r.uniform(.020, .029), .0050) for i, x in enumerate(xs) if i not in (9,)]
    ok = (V[:, 2] < smile(V[:, 0]) - .024) & (N[:, 1] < .15) & (V[:, 1] < .01); I = np.flatnonzero(ok); out = []; r.shuffle(I)                       # a beard. it did it itself, with a hammer
    for i in I:
        if len(out) >= 96: break
        if all(np.linalg.norm(V[i] - V[j]) > .0098 for j in out): out.append(i)
    for i in out: d = norm(N[i] * .75 + [0, -.10, -.75] + r.normal(0, .10, 3)); L = r.uniform(.022, .050) * (1 + .7 * ss(-.11, -.19, V[i][2])); p = V[i]; g.tube([p - d * .006, p + d * L], .0019, 4, "iron", ("#6a5548", "#57504a", "#7a4a34")[r.integers(3)]); g.ball(.0046, tuple(p + d * L), 5, "iron", "#8a7666", None, (1, 1, .8))
# key ---------------------------------------------------------------------------------------------------------
g = part("key"); g.cyl(.015, .16, (0, .22, 1.40), 12, "brass", "#b88c40", Rx(pi / 2)); [g.tube([(s * .070 + math.cos(a) * .060, .295, 1.40 + math.sin(a) * .045) for a in np.linspace(0, 2 * pi, 22, endpoint=False)], .012, 8, "brass", "#b88c40", True) for s in (-1, 1)]
# arms, and hands it made itself: too many joints, too long ------------------------------------------------------------
for k, s in (("L", 1), ("R", -1)):
    g = part(k + "_arm")
    def F_(f): h = smin(f.cap((s * .272, 0, 1.585), (s * .299, .008, 1.215), .034, .023), f.ell((s * .280, -.004, 1.46), (.036, .040, .095)), .02); return smin(h, f.ell((s * .270, 0, 1.600), (.052, .050, .050)), .012)
    carve(g, (min(s * .20, s * .36), -.07, 1.18), (max(s * .20, s * .36), .07, 1.665), F_, 2300, 27 + s, cracks=4, paint=lambda f, V, N, C, s1, s2: flake(C, RED, s1, s2, .16, ss(1.30, 1.36, V[:, 2] + .04 * s1))); g.ball(.025, (s * .300, .01, 1.185), 12, "iron", IRON); pin(g, (s * .300, .01, 1.15), .080, .014)
    g = part(k + "_fore")
    def F_(f): h = smin(f.cap((s * .300, .01, 1.135), (s * .310, -.008, .720), .025, .016), f.ell((s * .303, .004, 1.03), (.030, .033, .095)), .02); return smin(h, f.ell((s * .300, .012, 1.150), (.032, .034, .036)), .010)
    carve(g, (min(s * .24, s * .37), -.065, .690), (max(s * .24, s * .37), .070, 1.205), F_, 2200, 31 + s, cracks=4, dark=.08); g.ball(.023, (s * .310, -.01, .690), 12, "iron", IRON)
    g = part(k + "_hand"); x = s * .310
    def F_(f):
        h = smin(f.ell((x, -.012, .610), (.020, .044, .055)), f.cap((x, -.010, .675), (x, -.010, .640), .018, .022), .015)
        for j in range(4):
            u = (j - 1.5) / 1.5; b = np.array([x, -.012 + u * .034, .575]); L = (.27, .31, .30, .24)[j]; m = b + np.array([-s * .010, u * .030, -L * .40]); m2 = m + np.array([-s * .016, u * .006, -L * .32]); e = m2 + np.array([-s * .030, -u * .004, -L * .28])
            for a, c, ra, rb in ((b, m, .0098, .0078), (m, m2, .0088, .0064), (m2, e, .0070, .0016)): h = smin(h, f.cap(a, c, ra, rb), .0035)
            for c, q in ((m, .0118), (m2, .0100)): h = smin(h, f.ell(c, (q, q, q)), .003)
        b = np.array([x, -.048, .625]); m = b + [-s * .014, -.040, -.075]; e = m + [-s * .024, -.010, -.085]; h = smin(h, f.cap(b, m, .0105, .0080), .008); h = smin(h, f.cap(m, e, .0085, .0018), .003); return smin(h, f.ell(m, (.0108, .0108, .0108)), .003)
    carve(g, (min(x - s * .085, x + s * .035), -.115, .255), (max(x - s * .085, x + s * .035), .055, .705), F_, 5200, 35 + s, .0034, 1, None, .10, .45)
# what it has been doing with those hands -----------------------------------------------------------
def stain(n, reach, amount, seed):
    """Darkens and reddens the vertices for which reach(V) is high, broken up so it looks soaked in rather than painted."""
    g = D[n]
    for i, (V, C) in enumerate(zip(g.V, g.C)):
        V = np.asarray(V, float); q = np.sin(V[:, 0] * 71 + seed) * np.sin(V[:, 1] * 63 + seed * 2) + .6 * np.sin(V[:, 2] * 97 + V[:, 0] * 40 + seed * 3); w = np.clip(reach(V) + .30 * q, 0, 1) * amount; C = np.array(C, float); C[:, :3] = lerp(C[:, :3], col("#4a0705") * (.7 + .3 * (q[:, None] > 0)), w); g.C[i] = C
stain("R_hand", lambda V: ss(-.12, -.30, V[:, 2]) * 1.1, .92, 1); stain("L_hand", lambda V: ss(-.18, -.38, V[:, 2]), .85, 4); stain("jaw", lambda V: ss(-.02, -.12, V[:, 1]) * ss(.03, -.02, np.abs(V[:, 0]) - .02) * .75, .7, 2)
json.dump({k: [round(float(x), 4) for x in v] for k, v in PIV.items()}, open(os.path.join(ASSETS, "prototype.json"), "w")); glb = GLB(); [glb.mesh(n, g) for n, g in D.items()]; glb.save(os.path.join(ASSETS, "prototype.glb")); print({n: g.tris() for n, g in D.items()}, sum(g.tris() for g in D.values()))
if len(sys.argv) > 1 and sys.argv[1] == "preview":
    clear()
    for n, g in D.items():
        o = to_object(g, n); o.location = PIV[n]
        if n == "jaw": o.rotation_euler = (.12, 0, 0)
    LI = [((-1.6, -2.4, 2.8), 60, "#ffd9b0", .6), ((1.8, .8, 2.2), 60, "#7fa8ff", .6), ((1.5, -2.5, .8), 10, "#ffffff", 1)]
    render(sys.argv[2] + "a.png", (1.2, -3.8, 1.35), (0, 0, 1.12), 40, (600, 900), LI, exposure=.3); render(sys.argv[2] + "c.png", (-.16, -1.10, 1.90), (0, -.03, 1.93), 62, (700, 900), [((-.7, -1.1, 2.4), 9, "#ffd9b0", .3), ((.9, -.1, 2.1), 9, "#7fa8ff", .3)], exposure=.3)
