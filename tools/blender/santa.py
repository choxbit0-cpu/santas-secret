"""Santa: 'human' and 'monster' forms on one skeleton. usage: santa.py <human|monster> [preview.png] [face.png]"""
import sys, math, numpy as np
from geo import *
from dread import teeth
FORM = sys.argv[1]; MON = FORM == "monster"; HC = np.array([0, -.055 if not MON else -.085, 1.905]); HS = 1.30 if not MON else 1.66
EYE = (.032, -.078, .010) if not MON else (.041, -.080, .040)
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def lerp(a, b, t): t = np.asarray(t)[..., None]; return np.asarray(a) * (1 - t) + np.asarray(b) * t

# skeleton ---------------------------------------------------------------------
SH, EL, WR = np.array([.25, .01, 1.585]), np.array([.43, .03, 1.29]), np.array([.565, -.02, 1.01])
if MON: EL, WR = np.array([.365, .040, 1.190]), np.array([.480, -.02, .725])   # long thin arms
HMAT = T(*WR) @ Ry(-.44 if not MON else -.25) @ Rx(-.12) @ S(1.2)
fl = 1.0 if not MON else 1.55
FING = {}  # finger: list of joints in hand space (fingers -Z, palm -X, thumb -Y)
for i, (y, ln) in enumerate([(-.037, .88), (-.012, 1.0), (.013, .95), (.036, .76)]):
    a = np.array([0, y * (1.1 if MON else 1), -.098 * (1.15 if MON else 1)]); sp = y * (1.6 if MON else .5); l = ln * fl * .042
    b = a + np.array([-.004, sp * .28, -l]); c = b + np.array([-.012 * fl, sp * .2, -l * .9]); d = c + np.array([-.018 * fl, sp * .1, -l * .72]); FING[i + 1] = [a, b, c, d]
a = np.array([-.012, -.036, -.03]); FING[0] = [a, a + np.array([-.012, -.032, -.034]) * (1.15 if MON else 1), a + np.array([-.026, -.05, -.072]) * (1.25 if MON else 1), a + np.array([-.04, -.054, -.10]) * (1.3 if MON else 1)]
B = [("hips", None, (0, 0, 1.02)), ("spine", "hips", (0, .01, 1.18)), ("chest", "spine", (0, .02, 1.38)), ("neck", "chest", (0, .01, 1.66)), ("head", "neck", (0, -.02, 1.78)),
     ("jaw", "head", tuple(HC + np.array([0, -.005, -.03] if not MON else [0, -.075, -.050]) * HS)), ("beard1", "head", (0, -.17, 1.74)), ("beard2", "beard1", (0, -.21, 1.60)), ("hat1", "head", tuple(HC + np.array([-.02, .03, .13]) * HS)), ("hat2", "hat1", tuple(HC + np.array([-.10, .085, .13]) * HS))]
for s, n in ((1, "L"), (-1, "R")):
    m = lambda p: (s * p[0], p[1], p[2])
    B += [("eye" + n, "head", m(HC + np.array(EYE) * HS)), ("clav" + n, "chest", m((.05, .01, 1.58))), ("arm" + n, "clav" + n, m(SH)), ("fore" + n, "arm" + n, m(EL)), ("hand" + n, "fore" + n, m(WR)),
          ("thigh" + n, "hips", m((.12, 0, 1.0))), ("shin" + n, "thigh" + n, m((.15, -.01, .55))), ("foot" + n, "shin" + n, m((.165, .03, .11)))]
    for i, js in FING.items():
        w = [(HMAT @ np.append(q, 1))[:3] for q in js]; B += [(f"f{i}a{n}", "hand" + n, m(w[0])), (f"f{i}b{n}", f"f{i}a{n}", m(w[1]))]
        if i: B += [(f"f{i}c{n}", f"f{i}b{n}", m(w[2]))]
BI = {b[0]: i for i, b in enumerate(B)}; BP = {b[0]: np.array(b[2]) for b in B}
def seg(P, a, b):
    ba = b - a; t = np.clip((P - a) @ ba / (ba @ ba + 1e-9), 0, 1); return np.linalg.norm(P - a - t[:, None] * ba, axis=1)
CHILD = dict(hips="spine", spine="chest", chest="neck", neck="head"); 
for n in "LR": CHILD.update({"clav" + n: "arm" + n, "arm" + n: "fore" + n, "fore" + n: "hand" + n, "thigh" + n: "shin" + n, "shin" + n: "foot" + n})
def weights(P, bones, p=4, rad=None, mod=None):
    w = np.zeros((len(P), len(bones)))
    for k, b in enumerate(bones):
        e = BP[CHILD[b]] if b in CHILD else BP[b] + (np.array([0, -.12, -.04]) if b.startswith("foot") else np.array([0, 0, .12]))
        d = np.maximum(seg(P, BP[b], e) - (rad or {}).get(b.rstrip("LR"), .05), 0) + .012; w[:, k] = d ** -p
        if b[-1] in "LR": w[:, k] *= ss(-.03, .03, P[:, 0] * (1 if b[-1] == "L" else -1))
        if mod and b.rstrip("LR") in mod: w[:, k] *= mod[b.rstrip("LR")](P)
    i = np.argsort(-w, 1)[:, :4]; W = np.take_along_axis(w, i, 1); J = np.array([BI[b] for b in bones])[i]
    if J.shape[1] < 4: q = 4 - J.shape[1]; J = np.pad(J, ((0, 0), (0, q))); W = np.pad(W, ((0, 0), (0, q)))
    return J, W / W.sum(1, keepdims=True)
def rigid(n, b): J = np.zeros((n, 4), int); J[:, 0] = BI[b]; return J, np.tile([1., 0, 0, 0], (n, 1))
def surf(V, N, F, n, dens, seed=1):
    """Random points on the mesh, weighted by triangle area times dens(points)."""
    r = np.random.default_rng(seed); a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; ar = np.linalg.norm(np.cross(b - a, c - a), axis=1) * np.maximum(dens((a + b + c) / 3), 0)
    k = r.choice(len(F), n, p=ar / ar.sum()); u, v = r.random(n), r.random(n); q = u + v > 1; u[q], v[q] = 1 - u[q], 1 - v[q]; w = 1 - u - v
    mixv = lambda A: A[F[k, 0]] * w[:, None] + A[F[k, 1]] * u[:, None] + A[F[k, 2]] * v[:, None]; return mixv(V), norm(mixv(N))
G = Geo()
RED = col("#480b0b") if not MON else col("#2c0708"); CREAM = col("#c4b8a0") if not MON else col("#6e6252"); CREAMD = CREAM * (.42 if MON else .62)
ARM = ["chest", "spine", "hips"] + [b + n for b in ("clav", "arm", "fore", "thigh") for n in "LR"]
def coatskin(P):
    return weights(P, ARM, 3.5, dict(chest=.16, spine=.17, hips=.19, arm=.07, fore=.06, thigh=.10, clav=.04), dict(thigh=lambda P: ss(1.02, .80, P[:, 2]) * 1.6, hips=lambda P: ss(1.35, 1.1, P[:, 2]), clav=lambda P: ss(1.35, 1.5, P[:, 2]), arm=lambda P: ss(.17, .27, np.abs(P[:, 0]) + (1.58 - P[:, 2]) * -.1 + .02)))

# coat ---------------------------------------------------------------------------
f = Field((-.72, -.44, .36), (.72, .50, 1.74), .0085, 5); X, Y, Z = f.X, f.Y, f.Z; AX = np.abs(X); th = np.arctan2(X, -Y)
big, small = f.noise(.26, 2), f.noise(.075, 2)
torso = smin(f.ell((0, .015, 1.45), (.235, .160, .21)), f.ell((0, -.02 if not MON else .0, 1.19), (.232 if not MON else .20, .195 if not MON else .15, .22)), .12)
torso = smin(torso, f.cap((-.19, .015, 1.575), (.19, .015, 1.575), .088), .09)
if MON: torso = smin(smin(f.ell((0, .022, 1.44), (.205, .138, .21)), f.ell((0, .020, 1.19), (.160, .120, .22)), .10), f.cap((-.18, .018, 1.580), (.18, .018, 1.580), .062), .08)
HEM = .74 if not MON else .50; Rz_ = .205 + .115 * ss(1.18, .72, Z) + (.10 * ss(.95, .45, Z) if MON else 0) - .03 * ss(1.0, 1.25, Z)
rad = np.sqrt(X ** 2 + ((Y - (.05 * ss(1., .5, Z) if MON else 0)) / .84) ** 2); fold = np.sin(th * 7 + big * 2.2) * .017 * ss(1.05, .72, Z) + np.sin(th * 13 + big * 4) * .006 * ss(1.05, .75, Z)
skirt = (rad - Rz_ - fold) * .9; hemz = HEM + (0 if not MON else .17 * f.noise(.11, 3) + .06 * np.sin(th * 5) + .05 * np.sin(th * 17 + big * 3))
sk = np.maximum(smax(skirt, Z - 1.16, .05), hemz - Z); coat = smin(torso, sk, .05); coat = np.maximum(coat, -np.maximum(skirt + (.022 if not MON else .016), Z - 1.0))
if MON: lap = .070 + .085 * ss(1.62, 1.40, Z) - .055 * ss(1.24, 1.10, Z) + .50 * np.maximum(1.05 - Z, 0) + small * .022 + big * .02; coat = np.maximum(coat, -np.maximum(torso + .013, 1.02 - Z)); coat = smax(coat, -np.maximum(AX - lap, Y - .02), .006); coat = np.maximum(coat, -(np.sqrt((X / (.030 + .02 * small)) ** 2 + ((Z - 1.38) / .27) ** 2 + ((Y - .20) / .12) ** 2) - 1) * .03)   # hangs open on what is inside, and has split down the back
up, tu = f.cap(SH, EL, .098, .080, AX, True); lo, tl = f.cap(EL, WR + (WR - EL) * -.10, .080, .070, AX, True)
if MON:  # sleeves torn off below the elbow
    up, tu = f.cap(SH, EL, .064, .046, AX, True); lo, tl = f.cap(EL, EL + (WR - EL) * .30, .046, .054, AX, True); lo = np.maximum(lo, EL[2] - .085 + small * .030 + .022 * np.sin(th * 3 + AX * 90 + Y * 70) - Z)
arm = smin(up, lo, .03); crease = np.exp(-((tu - 1) / .30) ** 2) * (up < lo) + np.exp(-(tl / .35) ** 2) * (lo <= up)
along = np.where(up < lo, tu, 1 + tl); arm = arm + .0085 * crease * np.sin(along * 34 + big * 3 + th) + .004 * np.sin(along * 19 + big * 4)
coat = smin(coat, arm, .055)
# trims: grow the surface where fur sits
front = ss(.052, .036, np.abs(X - .012)) * (Y < 0) * ss(1.60, 1.54, Z) * (arm > .02)
if MON: front = ss(.045, .022, np.abs(AX - lap - .030)) * (Y < .02) * ss(1.60, 1.54, Z) * (arm > .01)
hem = ss(.085, .065, Z - hemz) * (arm > .03) * (Z < 1.0); cuff = ss(.72, .78, tl) * (lo < .03) * (AX > .4) * (0 if MON else 1)
collar = ss(1.545, 1.585, Z - Y * .25 + np.abs(X) * .20) * ss(.21, .17, AX); trim = np.clip(np.maximum.reduce([front, hem, cuff * 1.0, collar]), 0, 1)
coat = coat - trim * np.where(cuff > .3, .024, .014) + big * .005 + small * .0025 * (1 + trim)
belt = np.maximum(np.maximum(smin(torso, skirt, .03) - .022, np.abs(Z - 1.115 - big * .004) - .036), arm * -1 + .01)
V, N, F = f.mesh(coat, 17000 if not MON else 11000); tr = f.sample(trim, V); ca = f.cavity(coat, V, N, .03); nz = f.sample(big, V); grime = ss(1.0, .55, V[:, 2]) * (.55 if MON else .22) + ss(.1, 1.2, nz) * .18
C = lerp(RED, CREAMD, tr) * (ca * (1 - grime))[:, None]; C = C * (1 + .12 * f.sample(small, V))[:, None]; J, W = coatskin(V)
if MON:  # dried stains at the hem, cuffs and front
    st = ss(.35, 1.0, f.sample(f.noise(.11, 3), V)) * np.clip(ss(.95, .5, V[:, 2]) + ss(.40, .52, np.abs(V[:, 0])) + ss(.15, .0, np.abs(V[:, 0])) * .6, 0, 1); C = lerp(C, col("#1c0606"), st * .8)
G.add(V, N, cubeuv(V, N, TILE["felt"]), C, F, "felt", J, W)
P, Q = surf(V, N, F, 5200 if not MON else 2300, lambda p: ss(.45, .8, f.sample(trim, p)), 2); r = np.random.default_rng(3); D = norm(Q + r.normal(0, .42, P.shape) + [0, 0, -.25])
dirt = (ss(.2, 1.1, f.sample(big, P)) * .5 * (1 if MON else .5) + ss(.9, .5, P[:, 2]) * (.35 if MON else .1))[:, None]; tip = CREAM * (1 - dirt * .75)
if MON: tip = lerp(tip, col("#4a1512"), ss(.5, 1.1, f.sample(f.noise(.09, 2), P)) * .7)
strands(G, P - Q * .004, D, Q, r.uniform(.030, .052, len(P)) * (1.1 if MON else 1), r.uniform(.022, .036, len(P)), 2, .5, .3, CREAMD, tip, .2, skin=coatskin)
V, N, F = f.mesh(belt, 2600); J, W = weights(V, ["hips", "spine", "thighL", "thighR"], 3, dict(hips=.2, spine=.2, thigh=.02)); G.add(V, N, cubeuv(V, N, TILE["leather"]), col("#1b1614") * f.cavity(belt, V, N)[:, None], F, "leather", J, W)
fy = V[(np.abs(V[:, 0]) < .03) & (V[:, 1] < 0), 1].min(); g2 = Geo()
with g2.at(T(.0, fy - .012, 1.115)):
    for sx in (-1, 1): g2.box((.013, .014, .105), (sx * .049, 0, 0), "brass", "#8a6a3c", .004); g2.box((.11, .014, .013), (0, 0, sx * .046), "brass", "#8a6a3c", .004)
    g2.cyl(.005, .055, (.022, -.006, 0), 8, "brass", "#8a6a3c", Ry(math.pi / 2)); g2.box((.30, .006, .06), (0, .012, 0), "leather", "#1b1614", .002)
    for k in range(4): g2.cyl(.0045, .003, (-.075 - k * .022, .008, 0), 8, "black", "#050505", Rx(math.pi / 2))
a = g2.arrays(); J, W = rigid(len(a[0]), "hips"); [G.add(a[0], a[1], a[2], a[3], a[4][a[5] == i], m, J, W) for i, m in enumerate(g2.mats)]

# trousers and boots ---------------------------------------------------------------
f = Field((-.36, -.32, -.01), (.36, .24, 1.12), .008, 9); X, Y, Z = f.X, f.Y, f.Z; AX = np.abs(X); big, small = f.noise(.2, 2), f.noise(.06, 2)
a1, t1 = f.cap((.115, .005, .97), (.15, -.015, .56), *((.125, .098) if not MON else (.086, .062)), AX, True); a2, t2 = f.cap((.15, -.015, .56), (.165, .03, .30), *((.098, .098) if not MON else (.062, .072)), AX, True)
leg = smin(a1, a2, .03) + .010 * np.sin(Z * 62 + big * 3 + X * 16) * ss(.62, .36, Z) + .007 * np.sin(Z * 40 + X * 30 + big * 4) * np.exp(-((Z - .60) / .1) ** 2) + big * .006 + small * .002
leg = smin(leg, f.ell((0, .02, 1.0), (.19, .14, .13) if not MON else (.150, .112, .13)), .04); leg = np.maximum(leg, .29 - Z); btrim = ss(.385, .37, Z); leg -= btrim * .018
V, N, F = f.mesh(leg, 6500); LEG = ["hips"] + [b + n for b in ("thigh", "shin", "foot") for n in "LR"]
legskin = lambda P: weights(P, LEG, 4, dict(hips=.13, thigh=.09, shin=.08, foot=.05), dict(hips=lambda P: ss(.82, 1.0, P[:, 2]), foot=lambda P: ss(.2, .1, P[:, 2])))
bt = f.sample(btrim, V); C = lerp(RED * .9, CREAMD, bt) * (f.cavity(leg, V, N, .03) * (1 - ss(.8, .4, V[:, 2]) * (.5 if MON else .25)))[:, None]; G.add(V, N, cubeuv(V, N, TILE["felt"]), C, F, "felt", *legskin(V))
P, Q = surf(V, N, F, 1500, lambda p: ss(.40, .375, p[:, 2]), 4); strands(G, P - Q * .004, norm(Q + r.normal(0, .42, P.shape) + [0, 0, -.35]), Q, r.uniform(.030, .052, len(P)) * (1.25 if MON else 1), r.uniform(.022, .036, len(P)), 2, .5, .35, CREAMD, CREAM * (.6 if MON else .85), .2, skin=legskin)
sh = f.cap((.165, .035, .36), (.165, .035, .12), .078, .066, AX); ft = f.cap((.166, .045, .062), (.185, -.155, .052), .058, .060, AX); toe = f.ell((.186, -.165, .055), (.066, .075, .058), None, AX)
bo = smin(smin(sh, ft, .06), toe, .03) + .004 * np.sin(Z * 95 + big * 5 + X * 20) * ss(.09, .16, Z) * ss(.34, .28, Z) + .0025 * np.sin(Y * 130 + big * 4) * np.exp(-((Y + .07) / .04) ** 2) + small * .0015
bo = np.maximum(bo, .022 - Z); sole = np.maximum(smin(ft, toe, .03) - .007, np.maximum(Z - .026, -Z)); heel = np.maximum(f.cap((.166, .07, .03), (.166, .02, .03), .066, None, AX), np.maximum(Z - .04, -Z)); so = np.minimum(sole, heel)
for d, n, c in ((bo, 7000, "#2a2320"), (so, 2000, "#120f0e")):
    V, N, F = f.mesh(d, n); mud = ss(.14, .02, V[:, 2] + f.sample(big, V) * .04)[:, None]; C = (col(c) * (1 - mud * .5) + col("#4a3a2c") * mud * .5) * f.cavity(d, V, N)[:, None]
    G.add(V, N, cubeuv(V, N, TILE["leather"]), C, F, "leather", *weights(V, ["shinL", "shinR", "footL", "footR"], 5, dict(shin=.06, foot=.05), dict(foot=lambda P: ss(.17, .10, P[:, 2]), shin=lambda P: ss(.06, .14, P[:, 2]))))

if MON:  # bare forearms: two bones and not much else
    f = Field((.31, -.11, .67), (.56, .13, 1.26), .0045, 13); n1, n2 = f.noise(.05, 2), f.noise(.014, 2); a_, ta = f.cap(EL + [0, 0, .02], WR, .029, .0225, ret_t=True); a_ = a_ - .010 * np.exp(-((ta - .30) / .16) ** 2)
    for o_ in (-.013, .013): a_ = smin(a_, f.cap(EL + [o_ * .4, o_, -.02], WR + [o_ * .3, o_ * 1.25, .01], .0145, .0125), .008)
    a_ = smin(a_, f.ell(tuple(WR + [.012, .010, .012]), (.014, .014, .016)), .010); a_ = smin(a_, f.cap(EL + [.004, .012, -.10], WR + [0, -.016, .02], .006, .004), .006) + n1 * .0016 + n2 * .0008
    V, N, F = f.mesh(a_, 2600); C = lerp(col('#8d7a69'), col('#b9a48f'), ss(-.6, .8, f.sample(n1, V))) * (f.cavity(a_, V, N, .010) ** 1.6)[:, None]
    for sx in (1, -1):
        with G.at(S(sx, 1, 1)): G.add(V, N, cubeuv(V, N, TILE['skin']), C, F, 'skin', *(lambda q: (np.tile([BI['fore' + q], BI['hand' + q], 0, 0], (len(V), 1)), np.stack([1 - ss(WR[2] + .05, WR[2] - .02, V[:, 2]) * .8, ss(WR[2] + .05, WR[2] - .02, V[:, 2]) * .8, 0 * V[:, 2], 0 * V[:, 2]], 1)))('L' if sx > 0 else 'R'))

    # and the rest of him: a rib cage, a belly gone back to the spine, one long seam that has started to give
    f = Field((-.235, -.20, .92), (.235, .22, 1.70), .0052, 17); X, Y, Z = f.X, f.Y, f.Z; AX = np.abs(X); n1, n2 = f.noise(.06, 2), f.noise(.018, 2)
    b_ = smin(f.ell((0, .026, 1.44), (.170, .112, .205)), f.cap((-.155, .02, 1.575), (.155, .02, 1.575), .040), .05); rib = np.sin((Z + .42 * AX - .25 * (Y - .02)) * 2 * np.pi / .046); b_ = b_ - .0085 * np.clip(rib, -.6, 1) * ss(1.24, 1.29, Z) * ss(1.60, 1.54, Z) * ss(.012, .035, AX); arch = Z - 1.275 - .10 * np.exp(-(X / .055) ** 2) * (Y < .05); bel = f.cap((0, .062, 1.32), (0, .040, 1.00), .066, .092); b_ = smin(smax(b_, -arch, .022), bel, .035)
    b_ = smin(b_, f.cap((.012, -.062, 1.565), (.150, -.010, 1.600), .0105, .0115, AX), .012); b_ = smin(b_, f.cap((0, -.080, 1.54), (0, -.088, 1.36), .010, .012), .014); b_ = smin(b_, f.cap((.075, -.052, 1.055), (.125, .01, 1.075), .016, .018, AX), .03); b_ = smin(b_, f.cap((0, .02, 1.56), (0, -.02, 1.69), .048, .042), .03)
    wob = X + .006 * np.sin(Z * 40) + .006 * n1; slit = np.maximum(np.abs(wob) - .0125 * np.sqrt(np.clip(1 - ((Z - 1.27) / .205) ** 2, 0, 1)) - .0015, np.maximum(np.abs(Z - 1.27) - .205, Y - .02)); b_ = smax(b_, -slit, .006); b_ = b_ - .0030 * np.exp(-((np.abs(wob) - .019) / .007) ** 2) * (np.abs(Z - 1.27) < .21) * (Y < 0) + n1 * .003 + n2 * .0012
    V, N, F = f.mesh(b_, 13000); cv = f.cavity(b_, V, N, .012); s1, s2 = f.sample(n1, V), f.sample(n2, V); C = lerp(col("#8d7c6a"), col("#bba892"), ss(-.6, .8, s1)); C = lerp(C, col("#4a3646"), ss(.35, 1.1, s1 + .5 * s2) * .6); C = lerp(C, col("#3c0b09"), ss(.030, .004, f.sample(slit, V)) * .85); C = lerp(C, col("#020101"), ss(.0015, -.0015, f.sample(slit, V)))
    run = ss(.2, .8, .5 + .5 * np.sin(V[:, 0] * 95 + s1 * 2.5) + .3 * s2) * ss(.12, .03, np.abs(V[:, 0])) * ss(1.10, 1.45, V[:, 2]) * (V[:, 1] < .02); C = lerp(C, col("#2e0606"), run * .8); bskin = lambda P: weights(P, ["chest", "spine", "hips", "neck"], 3.5, dict(chest=.14, spine=.09, hips=.12, neck=.04), dict(neck=lambda P: ss(1.60, 1.67, P[:, 2])))
    G.add(V, N, cubeuv(V, N, TILE["skin"]), C * (cv ** 1.7)[:, None], F, "skin", *bskin(V)); rr = np.random.default_rng(8)
    for z in np.linspace(1.085, 1.455, 12):                                         # pulled so tight it is cutting him
        q = np.array([[.020, -.20 + t_ * .22, z] for t_ in np.linspace(0, 1, 90)]); y = q[np.argmax(f.sample(b_, q) < 0)][1]; k = rr.uniform(-.007, .007); g2 = Geo(); g2.tube([(-.026, y + .004, z + k), (-.018, y - .005, z + k * .6), (.018, y - .005, z - k * .6), (.026, y + .004, z - k)], .0021, 6, "leather", "#0c0706"); a = g2.arrays(); G.add(a[0], a[1], a[2], a[3], a[4], "leather", *bskin(a[0]))
    for i, z in enumerate(np.linspace(1.10, 1.66, 12)):                                # his back came through his coat
        y = .115 + .055 * math.sin((z - 1.0) * 3.6); L = .050 + .032 * math.sin((z - 1.05) * 4.6); g2 = Geo(); g2.tube([(0, y - .02, z), (.003, y + L * .55, z - .006), (rr.uniform(-.006, .006), y + L, z - .030)], [.020, .0125, .0025], 9, "teeth", "#a89a80", cols=["#4a1410", "#c0a890", "#ffffff"]); g2.ball(.024, (0, y - .012, z), 12, "wet", "#3a0c0a", None, (1.2, .8, .8)); a = g2.arrays(); [G.add(a[0], a[1], a[2], a[3], a[4][a[5] == i_], m_, *bskin(a[0])) for i_, m_ in enumerate(g2.mats)]

# hands ----------------------------------------------------------------------------
k = 1.15 if MON else 1; ext = min(j[3][2] for j in FING.values()) - (.10 if MON else .03)
f = Field((-.17 if MON else -.09, -.13, ext), (.06, .10, .10), .0021, 11); fine = f.noise(.012, 2); wr = f.noise(.006, 1)
palm = smin(f.ell((.002, 0, -.055 * k), (.021, .047 * k, .058 * k)), f.cap((.003, 0, .09), (.0, 0, -.01), .031 if not MON else .023, .029 if not MON else .021), .03)
for i in range(1, 5): palm = smin(palm, f.cap((.004, FING[i][0][1] * .45, -.02), FING[i][0], .010, .0125 if not MON else .0105), .012)          # metacarpals
fr = .0128 if not MON else .0098; d = palm; claw = None
for i, js in FING.items():
    rr = fr * (1.16 if i == 0 else (1, 1.03, 1, .88)[i - 1])
    for q in range(3):
        d2, t = f.cap(js[q], js[q + 1], rr * (1 - .07 * q), rr * (.93 - .07 * q), ret_t=True); d2 = d2 - (.0026 if MON else .0014) * (np.exp(-(t / .18) ** 2) + np.exp(-((1 - t) / .18) ** 2)); d = smin(d, d2, .006 if q else .012)
    dr = norm(js[3] - js[2]); tip = js[3]
    if MON:  # hooked claws
        L = .078 if i else .055; b1 = tip + dr * L * .5 + np.array([-.006, 0, 0]); b2 = tip + dr * L * .82 + np.array([-.030, 0, .004]); c = np.minimum(f.cap(tip - dr * .010, b1, .0078, .0052), f.cap(b1, b2, .0052, .0008))
    else: c = f.ell(tip + np.array([.0062, 0, -.001]), (.0055, .0075, .0125))
    claw = c if claw is None else np.minimum(claw, c)
d = d + fine * .0011 + np.abs(wr) * -.0005 + .0008 * np.sin(f.Z * 900 + fine * 3) * ss(.03, .0, f.X * -1 + .01) * .6
nm = [f"f{i}{s}" for i in range(5) for s in ("abc" if i else "ab")]
def handskin(P, n):
    w = [1 / (np.maximum(seg(P, np.array([0, 0, .1]), np.array([0, 0, -.05 * k])) - .03, 0) + .004) ** 3 * ss(-.115 * k, -.085 * k, P[:, 2])]; ids = ["hand"]
    for i, js in FING.items():
        ends = [js[0], js[1], js[2] if i else js[3] + (js[3] - js[2]) * 3, js[3] + (js[3] - js[2]) * 3]
        for q, s in enumerate("abc" if i else "ab"): w.append(1 / (np.maximum(seg(P, ends[q], ends[q + 1]) - .008, 0) + .0025) ** 3); ids.append(f"f{i}{s}")
    w = np.stack(w, 1); o = np.argsort(-w, 1)[:, :4]; W = np.take_along_axis(w, o, 1); W = np.where(W < W[:, :1] * .02, 0, W); return np.array([BI[x + n] for x in ids])[o], W / W.sum(1, keepdims=True)
for d_, tn, m in ((d, 7000 if MON else 5000, "skin"), (claw, 1500 if MON else 600, "wet")):
    V, N, F = f.mesh(d_, tn); cv = f.cavity(d_, V, N, .006); up = ss(-.02, .10, V[:, 2])
    if m == "skin": C = lerp(col("#2c2020"), col("#6b4a40") if not MON else col("#a08c79"), up) * (cv * (1 + .25 * f.sample(fine, V)))[:, None]; C = lerp(C, col("#4e2622"), ss(.4, 1, f.sample(f.noise(.03, 2), V)) * .35)
    else: C = lerp(col("#0d0a0a"), col("#4c4038"), ss(.0, .05, V[:, 2] - (ext + .03)) * .55) if MON else np.tile(col("#1a1210"), (len(V), 1))
    for sx, n in ((1, "L"), (-1, "R")):
        with G.at(S(sx, 1, 1) @ HMAT): G.add(V, N, cubeuv(V, N, TILE["skin"]), C, F, m, *handskin(V, n))

# head -------------------------------------------------------------------------------
f = Field((-.150, -.185, -.235), (.150, .150, .150), .0022, 21) if not MON else Field((-.150, -.190, -.345), (.150, .150, .150), .0026, 21); X, Y, Z = f.X, f.Y, f.Z; AX = np.abs(X); n1, n2, n3 = f.noise(.05, 2), f.noise(.016, 2), f.noise(.007, 1)
h = f.ell((0, .015, .035), (.080, .100, .090)); E = EYE
if not MON:
    h = smin(h, f.ell((0, -.018, -.042), (.063, .075, .085)), .045); h = smin(h, f.cap((-.022, -.070, -.108), (.022, -.070, -.108), .021), .035)
    h = smin(h, f.ell((.049, -.064, -.014), (.024, .023, .017), None, AX), .028); h = smin(h, f.cap((.010, -.093, .029), (.058, -.069, .040), .0125, .010, AX), .018)
    h = smax(h, -f.ell((.033, -.102, .009), (.021, .019, .0135), None, AX), .016)
    ball = f.ell(E, (.0162,) * 3, None, AX); ap = np.maximum(np.abs((AX - .032) / .0150) ** 2.2 + ((Z - .0092 - (AX - .032) * .05) / np.where(Z > .0092, .0118, .0098)) ** 2 - 1, 0) * .006 - .0008; lid = smax(ball, -np.maximum(ap, Y + .074), .0015); h = smin(h, lid, .009)
    h = smin(h, f.cap((.022, -.0885, -.0075), (.043, -.083, -.0060), .0042, .003, AX), .010)                                                               # eye bags
    h = smin(h, f.cap((0, -.090, .024), (0, -.121, -.020), .0095, .0145), .016); h = smin(h, f.ell((.0135, -.104, -.0245), (.0085, .012, .008), None, AX), .007); h = smax(h, -f.ell((.0068, -.112, -.0345), (.0042, .006, .005), None, AX), .004)
    h = smax(h, -f.cap((.021, -.103, -.022), (.040, -.080, -.062), .0035, .003, AX), .012); h = smin(h, f.cap((.0, -.095, -.060), (.022, -.084, -.062), .008, .004, AX), .01); h = smax(h, -f.cap((0, -.105, -.056), (.026, -.088, -.059), .0022, .0015, AX), .004)
    for q, z in enumerate((.052, .062, .072)): h = h + .0017 * np.exp(-((Z - z - .004 * np.cos(X * 55) - n1 * .002) / .0022) ** 2) * ss(.055, .03, AX) * (Y < 0)
    h = smax(h, -f.cap((.006, -.101, .024), (.0085, -.098, .042), .0018, .001, AX), .006)                                                                    # frown lines
    zg = Z - 11 * X ** 2; gr = np.maximum(np.sqrt((AX / .050) ** 2 + ((zg + .0690) / .0105) ** 2 + 1e-9) - 1, -1) * .0095; h = smax(h, -np.maximum(gr, Y + .066), .003); h = h - .0022 * np.exp(-((gr - .002) / .003) ** 2) * (Y < -.05); h = smax(h, -f.cap((.049, -.075, -.0405), (.079, -.022, -.004), .0016, .0012, AX), .003); h = smax(h, -f.ell((.066, -.052, -.046), (.014, .028, .026), None, AX), .02)      # a smile, and the seam it was cut along
    for a_ in (-.35, .0, .32): h = smax(h, -f.cap((.052, -.076, .009), (.066, -.056, .009 + a_ * .03), .001, .0005, AX), .004)
else:  # a broad flat skull, two holes, and a mouth that has run down as far as his chest
    h = smin(f.cap((-.042, .012, .058), (.042, .012, .058), .070), f.cap((-.054, -.040, .048), (.054, -.040, .048), .040), .03); h = smax(h, Z - .108 - .010 * np.cos(X * 26), .024)
    h = smin(h, f.ell((0, -.030, -.012), (.056, .062, .062)), .035); h = smin(h, f.cap((.020, -.066, -.046), (.030, -.058, -.075), .020, .016, AX), .020)                       # cheeks, pinched over the lip
    h = smax(h, -f.ell((.094, -.045, -.012), (.030, .050, .040), None, AX), .022); h = smax(h, -f.ell((.108, -.010, .040), (.018, .040, .030), None, AX), .02)            # temples and hollow cheeks
    drop = f.ell((0, -.078, -.178), (.050 , .036, .150)); drop = smin(drop, f.cap((0, -.060, -.060), (0, -.070, -.150), .036, .034), .03); drop = drop + .0030 * np.sin(np.arctan2(X, -(Y + .05)) * 15 + n1 * 2.5) * ss(-.05, -.12, Z) + .003 * n1; h = smin(h, drop, .022); h = h + (.0026 * np.sin(np.arctan2(X, -(Y + .02)) * 24 + n1 * 5 + Z * 14) + .0014 * np.sin(np.arctan2(X, -(Y + .02)) * 51 + n1 * 9)) * ss(.0, -.07, Z) * (Y < .02) + .0015 * np.exp(-((np.sin((Z - .02 * np.cos(X * 40)) * 330 + n1 * 5) - 1) / .5) ** 2) * ss(.060, .078, Z)
    mouth = (np.sqrt((X / (.034 - .06 * np.maximum(-.20 - Z, 0))) ** 2 + ((Y + .112) / .052) ** 2 + ((Z + .182) / .122) ** 2) - 1) * .034 + .0022 * n2; h0 = h; h = smax(h, -mouth, .005)
    h = smin(h, np.maximum(np.maximum(np.abs(mouth - .002) - .0032, h0 - .0045), Y + .075), .005)                                                                              # the lip, stretched to a cord
    for x_, q in ((-.013, .004), (.009, -.005), (.021, .002)): h = smin(h, f.cap((x_, -.104, -.070), (x_ * .5 + q, -.098, -.292), .0024, .0016), .006)                                # skin that has not let go yet
    r_ = np.sqrt((AX - E[0]) ** 2 + (Z - E[2]) ** 2); h = smin(h, np.maximum(np.abs(r_ - .0265) - .0045, np.abs(Y + .078) - .012), .012); h = smax(h, -f.ell((E[0], -.092, E[2]), (.0225, .034, .0225), None, AX), .004)      # round sockets with a swollen rim
    for q in (1, 2, 3): h = h + .0011 * np.exp(-((r_ - .027 - q * .0065 - n1 * .002) / .0018) ** 2) * (Y < -.03)
    h = smin(h, f.cap((0, -.082, .030), (0, -.106, -.018), .0095, .0100), .014); h = smax(h, -f.ell((.0065, -.112, -.026), (.0042, .011, .0085), None, AX), .003)                 # what is left of the nose
h = smin(h, f.cap((0, .02, -.05), (0, .035, -.23), .052 if not MON else .034, .058 if not MON else .036), .03)
if MON:
    for x_ in (.014, .034): h = smin(h, f.cap((x_, -.018, -.11), (x_ * .6, .0, -.23), .0055, .005, AX), .010)                                                     # neck tendons
h = smin(h, f.ell((.081, .012, .0), (.008, .022, .032), Rz(.3), AX), .008) if not MON else h; h = h + n1 * .0016 + n2 * (.0009 if not MON else .0016) + np.abs(n3) * .0004
V, N, F = f.mesh(h, 24000 if not MON else 13000); cv = f.cavity(h, V, N, .008); ax_ = np.abs(V[:, 0]); s1, s2 = f.sample(n1, V), f.sample(n2, V)
if not MON:
    C = lerp(col("#a08c7c"), col("#c8b4a2"), ss(-.5, .8, s1)); rud = np.exp(-((V - [0, -.122, -.022]) ** 2).sum(1) / .0005) + np.exp(-((np.c_[ax_, V[:, 1:]] - [.05, -.08, -.02]) ** 2).sum(1) / .0009) * .8
    C = lerp(C, col("#9c4338"), np.clip(rud, 0, 1) * .6); soc = np.exp(-((np.c_[ax_, V[:, 1:]] - [.032, -.09, .006]) ** 2).sum(1) / .00055); C = lerp(C, col("#2a1416"), soc * .80); C = lerp(C, col("#6b3a34"), ss(.7, 1.3, s2) * .4); C = lerp(C, col("#5a1c18"), np.exp(-(f.sample(gr, V) / .004) ** 2) * (V[:, 1] < -.05) * .8); C = lerp(C, col("#030101"), ss(.0005, -.002, f.sample(gr, V)) * (V[:, 1] < -.03)); C = lerp(C, col("#0c0706"), ss(.040, .012, np.abs(f.sample(f.noise(.060, 2), V))) * ss(.02, .05, V[:, 2]) * .7)
else:
    C = lerp(col("#7f7466"), col("#b9ab98"), ss(-.6, .8, s1)); er = np.sqrt((ax_ - E[0]) ** 2 + (V[:, 2] - E[2]) ** 2); C = lerp(C, col("#4a322a"), ss(.046, .026, er) * (V[:, 1] < -.02) * .75); C = lerp(C, col("#030202"), ss(.0225, .0195, er) * (V[:, 1] < -.03))
    m = f.sample(mouth, V); C = lerp(C, col("#3a1512"), ss(.016, .002, m) * .8 * (V[:, 1] < -.05)); C = lerp(C, col("#020101"), ss(.0100, .0060, m) * (V[:, 1] < -.02)); C = lerp(C, col("#6a5146"), ss(.4, 1.2, s1 + s2 * .6) * .5 * ss(.008, .014, m)); C = lerp(C, col("#5b4036"), ss(-.10, -.32, V[:, 2]) * .45 * ss(.006, .014, m))
    vein = ss(.86, .97, 1 - np.abs(f.sample(f.noise(.030, 2), V))) * ss(.0, .06, V[:, 2]); C = lerp(C, col("#6b5560"), vein * .5); C = lerp(C, col("#3a0705"), np.clip(ss(.034, .004, m + .010 * s2) * ss(-.08, -.20, V[:, 2] + .03 * s1) + ss(.012, .003, m) * .7, 0, 1) * (V[:, 1] < -.03) * (m > .004) * .88)
    for sx in (-1, 1): C = lerp(C, col("#0a0304"), np.exp(-((V[:, 0] - sx * (E[0] + .004 + .003 * np.sin(V[:, 2] * 70))) / (.0045 + .0022 * np.sin(V[:, 2] * 110 + sx))) ** 2) * ss(.020, .010, V[:, 2]) * ss(-.24, -.08, V[:, 2] + .03 * s1) * (V[:, 1] < -.02) * (m > .004) * .9)
C = C * (cv ** 1.3)[:, None]; HT = T(*HC) @ S(HS)
def headskin(P, dj=True):
    w = (ss(-.050, -.085, P[:, 2] - .45 * P[:, 1] - .035) * ss(.02, -.03, P[:, 1]) if not MON else ss(-.055, -.13, P[:, 2]) * ss(-.02, -.045, P[:, 1])) if dj else np.zeros(len(P)); nk = ss(-.12, -.19, P[:, 2] - np.minimum(P[:, 1], 0) * .6) * (1 if not MON else ss(-.045, -.015, P[:, 1])); J = np.zeros((len(P), 4), int); J[:, 0] = BI["head"]; J[:, 1] = BI["jaw"]; J[:, 2] = BI["neck"]; w = w * (1 - nk)
    return J, np.stack([(1 - w) * (1 - nk), w, nk, 0 * w], 1)
with G.at(HT): G.add(V, N, cubeuv(V, N, TILE["skin"]), C, F, "skin", *headskin(V))
HV, HN, HF = V, N, F
for sx, n in ((1, "L"), (-1, "R")):
    g2 = Geo(); e = np.array([sx * E[0], E[1], E[2]])
    if not MON:
        a = np.array([0, .10, .13, .30, .34, .42, 1.1, 1.5, 3.1]); c = ["#020202", "#020202", "#5a7c8c", "#a4c0cc", "#1a2226", "#d6ccc0", "#cdb8a8", "#9a5a4c", "#6a2a22"]
        g2.lathe([(math.sin(t) * .0148, -math.cos(t) * .0148) for t in a], 20, tuple(e), "eye", "#ffffff", Rx(-math.pi / 2), 9, 0, c)
    else:
        g2.ball(.0195, tuple(e + [0, .0085, 0]), 18, "wet", "#040303"); g2.ball(.0019, tuple(e + [0, -.0112, 0]), 10, "glow", "#ffffff")
    a = g2.arrays()
    with G.at(HT):
        for i, m in enumerate(g2.mats): G.add(a[0], a[1], a[2], a[3], a[4][a[5] == i], m, *rigid(len(a[0]), "eye" + n))
if not MON:  # a full set, all the same size
    rr = np.random.default_rng(4)
    for u_, bn in ((True, "head"), (False, "jaw")):
        g2 = Geo(); teeth(g2, .043, -.0600, -.0785, rr, 11 / 13, 14, .80, y0=-.094, curve=9.5, up=u_, down=not u_, gap=0, tone=("#d8d0b8", "#cfc6ac", "#e0d8c2")); a2 = g2.arrays()
        with G.at(HT): [G.add(a2[0], a2[1], a2[2], a2[3], a2[4][a2[5] == i_], m_, *rigid(len(a2[0]), bn)) for i_, m_ in enumerate(g2.mats)]
    for sx in (-1, 1):
        for t_ in np.linspace(.08, .92, 6):
            p = np.array([.049, 0, -.0405]) * (1 - t_) + np.array([.079, 0, -.004]) * t_; q = np.array([[p[0] * sx, -.13 + v_ * .13, p[2]] for v_ in np.linspace(0, 1, 90)]); y = q[np.argmax(f.sample(h, q) < 0)][1]; g2 = Geo(); g2.tube([(sx * (p[0] - .0050), y + .0005, p[2] + .0062), (sx * p[0], y - .0032, p[2]), (sx * (p[0] + .0050), y + .0035, p[2] - .0062)], .0010, 5, "leather", "#0e0706"); a2 = g2.arrays()
            with G.at(HT): G.add(a2[0], a2[1], a2[2], a2[3], a2[4], "leather", *rigid(len(a2[0]), "head"))
if MON:  # small teeth, far too many of them, all the way down
    rr = np.random.default_rng(4)
    for i in range(46):
        a = (i + rr.uniform(-.45, .45)) / 46 * 2 * math.pi; cx, cz = math.sin(a) * .0315, -.182 + math.cos(a) * .114; cx *= 1 - .5 * max(0, -(cz + .20)) / .1; L = rr.uniform(.007, .021) * (1.25 if i % 7 == 0 else 1); inn = np.array([-math.sin(a), 0, -math.cos(a) * .9]); t = np.linspace(0, 1, 4); y = -.099 + rr.normal(0, .002)
        P = np.array([cx, y, cz]) + np.outer(t, inn * L) + np.outer(t, rr.normal(0, .002, 3)); g2 = Geo(); g2.tube(P, rr.uniform(.0020, .0036) * np.array([1, 1.0, .7, .08]), 5, "teeth", "#ffffff", cols=["#2a100c", "#5a4630", "#7d6a48", "#8f7c58"], var=.3); a2 = g2.arrays()
        with G.at(HT): G.add(a2[0], a2[1], a2[2], a2[3], a2[4], "teeth", *headskin(a2[0]))

# hat -----------------------------------------------------------------------------------
def hat_():
    f = Field((-.215, -.150, -.075), (.13, .185, .215), .0036, 31); X, Y, Z = f.X, f.Y, f.Z; n1, n2 = f.noise(.07, 2), f.noise(.025, 2); tilt = Z - .082 - Y * .16 - X * .06
    pts = [(-.005, .025, .105), (-.045, .055, .150), (-.105, .085, .135), (-.150, .095, .060), (-.160, .090, .0)]; rs = [.078, .060, .041, .026, .017]; hat = f.ell((0, .010, .068), (.099, .118, .092))
    for a_, b_, ra, rb in zip(pts, pts[1:], rs, rs[1:]): hat = smin(hat, f.cap(a_, b_, ra, rb), .035)
    hat = hat + .0045 * np.sin((X * -.7 + Z * .8) * 105 + n1 * 3.5) * ss(.07, .13, Z - X * .3) + n1 * .004 + n2 * .0012; hat = np.maximum(hat, -tilt - .020); hat = np.maximum(hat, -f.ell((0, .010, .030), (.086, .104, .092))); br = ss(.030, .022, np.abs(tilt)) * (X > -.128); hat = hat - br * .013
    hatskin = lambda P: (lambda a, b: (np.tile([BI["head"], BI["hat1"], BI["hat2"], 0], (len(P), 1)), np.stack([1 - a, a * (1 - b), a * b, 0 * a], 1)))(ss(.0, .05, tilt_(P) - .035), ss(-.06, -.12, P[:, 0])); tilt_ = lambda P: P[:, 2] - .082 - P[:, 1] * .16 - P[:, 0] * .06 + (P[:, 0] < -.12) * .2
    V, N, F = f.mesh(hat, 6000); b = f.sample(br, V); C = lerp(RED, CREAMD, b) * (f.cavity(hat, V, N, .02) * (1 + .15 * f.sample(n1, V)))[:, None]
    with G.at(HT): G.add(V, N, cubeuv(V, N, TILE["felt"] / HS), C, F, "felt", *hatskin(V))
    P, Q = surf(V, N, F, 1900, lambda p: ss(.4, .8, f.sample(br, p)) * (f.sample(f.ell((0, .010, .030), (.086, .104, .092)), p) > .006), 6)
    s = R.normal(0, 1, (520, 3)); s = norm(s); pc = np.array([-.162, .090, -.018])
    with G.at(HT):
        strands(G, P - Q * .003, norm(Q + r.normal(0, .42, P.shape) + [0, 0, .25]), Q, r.uniform(.018, .030, len(P)) * (1.2 if MON else 1), r.uniform(.015, .024, len(P)), 2, .15, .3, CREAMD, CREAM * (.75 if MON else 1), .18, skin=hatskin)
        strands(G, pc + s * .012, norm(s + r.normal(0, .3, s.shape)), s, r.uniform(.022, .034, len(s)), r.uniform(.018, .026, len(s)), 2, .3, .3, CREAMD, CREAM * (.75 if MON else 1), .18, skin=lambda P: rigid(len(P), "hat2"))
if not MON: hat_()

# hair, beard, brows ----------------------------------------------------------------------
W0, W1 = (col("#c9c2b4"), col("#fffaf0")) if not MON else (col("#39332f"), col("#a59d90"))
def grow(n, dens, seed, L, out, fwd, width, segs, wav, taper, bone, pinch=.35, lift=0):
    rr = np.random.default_rng(seed); P, Q = surf(HV, HN, HF, n, dens, seed); t = np.linspace(0, 1, segs + 1); Ln = L(P) * rr.uniform(.65, 1.1, n); path = np.zeros((n, segs + 1, 3)); ph = rr.uniform(0, 6.28, (n, 2)); cl = np.round(P[:, 0] * 45 + rr.normal(0, .6, n)) * 1.7
    path[..., 0] = P[:, None, 0] * (1 - pinch * t ** 1.5) + Q[:, None, 0] * out * np.sin(np.minimum(t * 3, 1.57)) + wav * t * (np.sin(t * 7 + cl[:, None]) + .5 * np.sin(t * 11 + ph[:, :1]))
    path[..., 1] = P[:, None, 1] + Q[:, None, 1] * out * np.sin(np.minimum(t * 3, 1.57)) + fwd * t + wav * .6 * t * np.sin(t * 6 + cl[:, None] * 1.3 + ph[:, 1:] * .3)
    path[..., 2] = P[:, None, 2] + lift * np.sin(t * 3.14) - Ln[:, None] * t ** 1.15
    def byvert(V):
        d = ss(-.10, -.20, V[:, 2]); e = ss(-.19, -.34, V[:, 2]); J = np.zeros((len(V), 4), int); J[:, 0] = BI["jaw" if bone == "beard" else "head"]; J[:, 1] = BI["beard1"]; J[:, 2] = BI["beard2"]; J[:, 3] = BI["head"]
        if bone != "beard": J[:, 1] = BI["neck"]; J[:, 2] = BI["chest"]; d = d * .7; e = e * .6
        k = .45 if bone == "beard" else 0; return J, np.stack([(1 - d) * (1 - k), d * (1 - e), d * e, (1 - d) * k], 1)
    dk = rr.uniform(0, 1, n)[:, None] ** 2; c0 = W0 * (1 - .5 * dk); c1 = W1 * (1 - .45 * dk); 
    if MON: c1 = lerp(c1, col("#3b1210"), (rr.random(n) < .16) * .8)
    with G.at(HT): strands(G, P, None, Q, Ln, width * rr.uniform(.6, 1.2, n), segs, 0, 0, c0, c1, .12, soft=.62, path=path, skin=byvert, seed=seed, long=True)
line = lambda p: -.090 + ss(.040, .082, np.abs(p[:, 0])) * .088        # beard line climbs to the ears
if not MON:
    grow(1150, lambda p: ss(.004, -.004, p[:, 2] - line(p)) * (p[:, 1] < .012) * (p[:, 2] > -.165) * (1 + 2 * (p[:, 1] < -.05)), 41, lambda p: .10 + .15 * ss(.075, .01, np.abs(p[:, 0])) * ss(.0, -.07, p[:, 1]), .034, -.026, .024, 6, .010, 1, "beard", .16)
    grow(520, lambda p: ss(-.028, -.012, p[:, 1]) * (p[:, 2] < .045) * (p[:, 2] > -.06), 42, lambda p: np.full(len(p), .15), .018, .012, .026, 5, .008, 1, "hair", -.15)
else:
    grow(70, lambda p: ss(.0, .05, p[:, 1]) * (p[:, 2] < .075) * (p[:, 2] > -.03), 42, lambda p: np.full(len(p), .24), .010, .010, .022, 7, .010, 1, "hair", -.10)
def whiskers():
    global n
    rr = np.random.default_rng(50); n = 230 if not MON else 44; sd = np.where(rr.random(n) < .5, -1, 1); u = rr.random(n); t = np.linspace(0, 1, 7)      # moustache
    mz = (-.036, -.034); P = np.stack([sd * ((.002 if not MON else .020) + .026 * u), -.1185 + .016 * u + rr.normal(0, .002, n), -.0385 + rr.normal(0, .003, n) - .004 * u], 1); L = rr.uniform(.045, .075, n) * (1 if not MON else 1.3); path = P[:, None] + np.stack([sd[:, None] * L[:, None] * t * .80, -.010 * np.sin(t * 3.14)[None] + (.034 * t ** 1.6)[None] + 0 * L[:, None], -L[:, None] * ((.02 * t + .06 * t ** 2) if not MON else (.10 * t + .62 * t ** 2)) + rr.normal(0, .004, (n, 1)) * t], -1)
    Q = norm(np.stack([sd * .35, -np.ones(n), rr.normal(0, .3, n)], 1))
    with G.at(HT): strands(G, P, None, Q, L, rr.uniform(.018, .026, n), 6, 0, 0, W0, W1, .14, soft=.6, path=path, skin=lambda P: rigid(len(P), "head"), seed=5, long=True)
    n = 110 if not MON else 40; sd = np.where(rr.random(n) < .5, -1, 1); u = rr.random(n); P = np.stack([sd * (.010 + .046 * u), -.1045 + .024 * u ** 1.6, .0325 + .009 * u + rr.normal(0, .0022, n)], 1); D = norm(np.stack([sd * (.75 + 0 * u), -.55 + 0 * u, .25 - .5 * u], 1) + rr.normal(0, .18, (n, 3)))
    with G.at(HT): strands(G, P, D, norm(np.stack([sd * .2, -np.ones(n), .4 + 0 * u], 1)), rr.uniform(.016, .027, n), rr.uniform(.011, .017, n), 3, .35, .2, W0 * .85, W1, .15, skin=lambda P: rigid(len(P), "head"))
if not MON: whiskers()

print(FORM, "tris", G.tris(), "verts", G.n)
glb = GLB(); sk = glb.skeleton(B); glb.mesh("santa_" + FORM, G, skin=sk); glb.save(os.path.join(ASSETS, f"santa_{FORM}.glb"))
if len(sys.argv) > 2:
    clear(); to_object(G); L = [((-1.6, -2.2, 3.0), 90, "#ffd9b0", 1.0), ((2.2, .8, 2.4), 110, "#7fa8ff", .8), ((1.5, -2.6, 1.4), 18, "#ffffff", 1.2)]
    render(sys.argv[2], (1.1, -5.1, 1.15), (0, 0, 1.12), 62, (760, 1100), L, exposure=.4); render(sys.argv[3], (.22, -1.3, 1.90), (0, -.05, 1.88), 62, (900, 1000), [((-.8, -1.2, 2.6), 16, "#ffd9b0", .5), ((1.0, .3, 2.2), 22, "#7fa8ff", .4), ((.6, -1.4, 1.7), 3, "#ffffff", .6)], exposure=.4)
