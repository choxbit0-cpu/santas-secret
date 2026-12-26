"""Santa: 'human' and 'monster' forms on one skeleton. usage: santa.py <human|monster> [preview.png] [face.png]"""
import sys, math, numpy as np
from geo import *
from dread import teeth, skull, paint
FORM = sys.argv[1]; MON = FORM == "monster"; HC = np.array([0, -.055, 1.905]) if not MON else np.array([0, -.078, 1.985]); HS = 1.30 if not MON else 1.48
EYE = (.032, -.078, .010) if not MON else (.0305, -.0575, .0075)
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
B = [("hips", None, (0, 0, 1.02)), ("spine", "hips", (0, .01, 1.18)), ("chest", "spine", (0, .02, 1.38)), ("neck", "chest", (0, .01, 1.66)), ("head", "neck", (0, -.02, 1.78 if not MON else 1.85)),
     ("jaw", "head", tuple(HC + np.array([0, -.005, -.03] if not MON else [0, -.030, -.048]) * HS)), ("beard1", "head" if not MON else "jaw", (0, -.17, 1.74) if not MON else tuple(HC + np.array([0, -.060, -.215]) * HS)), ("beard2", "beard1", (0, -.21, 1.60) if not MON else tuple(HC + np.array([0, -.066, -.320]) * HS)), ("hat1", "head", tuple(HC + np.array([-.02, .03, .13]) * HS)), ("hat2", "hat1", tuple(HC + np.array([-.10, .085, .13]) * HS))]
for s, n in ((1, "L"), (-1, "R")):
    m = lambda p: (s * p[0], p[1], p[2])
    B += [("eye" + n, "head", m(HC + np.array(EYE) * HS)), ("clav" + n, "chest", m((.05, .01, 1.58))), ("arm" + n, "clav" + n, m(SH)), ("fore" + n, "arm" + n, m(EL)), ("hand" + n, "fore" + n, m(WR)),
          ("thigh" + n, "hips", m((.12, 0, 1.0))), ("shin" + n, "thigh" + n, m((.15, -.01, .55))), ("foot" + n, "shin" + n, m((.165, .03, .11)))]
    for i, js in FING.items():
        w = [(HMAT @ np.append(q, 1))[:3] for q in js]; B += [(f"f{i}a{n}", "hand" + n, m(w[0])), (f"f{i}b{n}", f"f{i}a{n}", m(w[1]))]
        if i: B += [(f"f{i}c{n}", f"f{i}b{n}", m(w[2]))]
if not MON: B += [("lid" + n, "head", (s * (HC[0] + EYE[0] * HS), *(HC + np.array(EYE) * HS)[1:])) for s, n in ((1, "L"), (-1, "R"))]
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
RED = col("#7c0f10") if not MON else col("#450a0d"); CREAM = col("#ece4d4") if not MON else col("#978c7a"); CREAMD = CREAM * (.46 if MON else .74)
ARM = ["chest", "spine", "hips"] + [b + n for b in ("clav", "arm", "fore", "thigh") for n in "LR"]
low = lambda P: np.maximum(ss(1.03, 1.11, P[:, 2]), ss(.29, .34, np.abs(P[:, 0]))) + 1e-6 if MON else np.ones(len(P))       # his hands hang beside his skirts and are no part of them
def coatskin(P):
    return weights(P, ARM, 3.5, dict(chest=.16, spine=.17, hips=.19, arm=.07, fore=.06, thigh=.10, clav=.04), dict(thigh=lambda P: ss(1.02, .80, P[:, 2]) * 1.6, hips=lambda P: ss(1.35, 1.1, P[:, 2]), clav=lambda P: ss(1.35, 1.5, P[:, 2]), arm=lambda P: ss(.17, .27, np.abs(P[:, 0]) + (1.58 - P[:, 2]) * -.1 + .02) * low(P), fore=lambda P: low(P)))

# coat ---------------------------------------------------------------------------
f = Field((-.72, -.44, .36), (.72, .50, 1.74), .0085, 5); X, Y, Z = f.X, f.Y, f.Z; AX = np.abs(X); th = np.arctan2(X, -Y)
big, small = f.noise(.26, 2), f.noise(.075, 2)
torso = smin(f.ell((0, .015, 1.45), (.235, .160, .21)), f.ell((0, -.040 if not MON else .0, 1.20), (.262 if not MON else .20, .235 if not MON else .15, .235)), .12)
torso = smin(torso, f.cap((-.19, .015, 1.575), (.19, .015, 1.575), .088), .09)
if MON: torso = smin(smin(f.ell((0, .022, 1.44), (.205, .138, .21)), f.ell((0, .020, 1.19), (.160, .120, .22)), .10), f.cap((-.18, .018, 1.580), (.18, .018, 1.580), .062), .08)
HEM = .74 if not MON else .66; Rz_ = .205 + .115 * ss(1.18, .72, Z) - .03 * ss(1.0, 1.25, Z) if not MON else .158 + .078 * ss(1.16, .62, Z) - .02 * ss(1.0, 1.25, Z)
rad = np.sqrt(X ** 2 + ((Y - (.05 * ss(1., .5, Z) if MON else 0)) / .84) ** 2); fold = np.sin(th * 7 + big * 2.2) * .017 * ss(1.05, .72, Z) + np.sin(th * 13 + big * 4) * .006 * ss(1.05, .75, Z)
skirt = (rad - Rz_ - fold) * .9; hemz = HEM + (0 if not MON else .055 * f.noise(.11, 3) + .030 * np.sin(th * 5) + .018 * np.sin(th * 17 + big * 3))
sk = np.maximum(smax(skirt, Z - 1.16, .05), hemz - Z); coat = smin(torso, sk, .05); coat = np.maximum(coat, -np.maximum(skirt + (.022 if not MON else .016), Z - 1.0))
up, tu = f.cap(SH, EL, .098, .080, AX, True); lo, tl = f.cap(EL, WR + (WR - EL) * -.10, .080, .070, AX, True)
if MON:  # the same coat with nobody much inside it
    up, tu = f.cap(SH, EL, .070, .053, AX, True); lo, tl = f.cap(EL, WR + (WR - EL) * -.06, .053, .056, AX, True)
arm = smin(up, lo, .03); crease = np.exp(-((tu - 1) / .30) ** 2) * (up < lo) + np.exp(-(tl / .35) ** 2) * (lo <= up)
along = np.where(up < lo, tu, 1 + tl); arm = arm + .0085 * crease * np.sin(along * 34 + big * 3 + th) + .004 * np.sin(along * 19 + big * 4)
coat = smin(coat, arm, .055)
# trims: grow the surface where fur sits
front = ss(.052, .036, np.abs(X - .012)) * (Y < 0) * ss(1.60, 1.54, Z) * (arm > .02)
hem = ss(.085, .065, Z - hemz) * (arm > .03) * (Z < 1.0); cuff = ss(.72, .78, tl) * (lo < .03) * (AX > (.4 if not MON else .36)) 
collar = ss(1.545, 1.585, Z - Y * .25 + np.abs(X) * .20) * ss(.21, .17, AX); trim = np.clip(np.maximum.reduce([front, hem, cuff * 1.0, collar]), 0, 1)
coat = coat - trim * np.where(cuff > .3, .024 if not MON else .017, .014) + big * .005 + small * .0025 * (1 + trim)
belt = np.maximum(np.maximum(smin(torso, skirt, .03) - .022, np.abs(Z - 1.115 - big * .004) - .036), arm * -1 + .01)
V, N, F = f.mesh(coat, 17000 if not MON else 11000); tr = f.sample(trim, V); ca = f.cavity(coat, V, N, .03); nz = f.sample(big, V); grime = ss(1.0, .55, V[:, 2]) * (.45 if MON else .05) + ss(.1, 1.2, nz) * (.22 if MON else .05)
C = lerp(RED, CREAMD, tr) * (ca * (1 - grime))[:, None]; C = C * (1 + .12 * f.sample(small, V))[:, None]; J, W = coatskin(V)
if MON:  # dried stains at the hem, cuffs and front
    st = ss(.35, 1.0, f.sample(f.noise(.11, 3), V)) * np.clip(ss(.95, .5, V[:, 2]) + ss(.40, .52, np.abs(V[:, 0])) + ss(.15, .0, np.abs(V[:, 0])) * .6, 0, 1); C = lerp(C, col("#160405"), st * .75); mud = ss(.25, .9, f.sample(f.noise(.07, 3), V) + .5 * ss(1.0, .62, V[:, 2])) * (.25 + .75 * ss(1.35, .65, V[:, 2])); C = lerp(C, col("#2c2118") * ca[:, None], mud * .75)
G.add(V, N, cubeuv(V, N, TILE["felt"]), C, F, "felt", J, W)
P, Q = surf(V, N, F, 5200 if not MON else 4200, lambda p: ss(.45, .8, f.sample(trim, p)), 2); r = np.random.default_rng(3); D = norm(Q + r.normal(0, .42, P.shape) + [0, 0, -.25])
dirt = (ss(.2, 1.1, f.sample(big, P)) * .5 * (1 if MON else .1) + ss(.9, .5, P[:, 2]) * (.35 if MON else .03))[:, None]; tip = CREAM * (1 - dirt * .75)
if MON: tip = lerp(tip, col("#4a1512"), ss(.5, 1.1, f.sample(f.noise(.09, 2), P)) * .7)
strands(G, P - Q * .004, D, Q, r.uniform(.030, .052, len(P)) * (.80 if MON else 1), r.uniform(.022, .036, len(P)), 2, .5, .3, CREAMD, tip, .2, skin=coatskin)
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
bt = f.sample(btrim, V); C = lerp(RED * .9, CREAMD, bt) * (f.cavity(leg, V, N, .03) * (1 - ss(.8, .4, V[:, 2]) * (.5 if MON else .06)))[:, None]; G.add(V, N, cubeuv(V, N, TILE["felt"]), C, F, "felt", *legskin(V))
P, Q = surf(V, N, F, 1500, lambda p: ss(.40, .375, p[:, 2]), 4); strands(G, P - Q * .004, norm(Q + r.normal(0, .42, P.shape) + [0, 0, -.35]), Q, r.uniform(.030, .052, len(P)) * (.80 if MON else 1), r.uniform(.022, .036, len(P)), 2, .5, .35, CREAMD, CREAM * (.6 if MON else .96), .2, skin=legskin)
sh = f.cap((.165, .035, .36), (.165, .035, .12), .078, .066, AX); ft = f.cap((.166, .045, .062), (.185, -.155, .052), .058, .060, AX); toe = f.ell((.186, -.165, .055), (.066, .075, .058), None, AX)
bo = smin(smin(sh, ft, .06), toe, .03) + .004 * np.sin(Z * 95 + big * 5 + X * 20) * ss(.09, .16, Z) * ss(.34, .28, Z) + .0025 * np.sin(Y * 130 + big * 4) * np.exp(-((Y + .07) / .04) ** 2) + small * .0015
bo = np.maximum(bo, .022 - Z); sole = np.maximum(smin(ft, toe, .03) - .007, np.maximum(Z - .026, -Z)); heel = np.maximum(f.cap((.166, .07, .03), (.166, .02, .03), .066, None, AX), np.maximum(Z - .04, -Z)); so = np.minimum(sole, heel)
for d, n, c in ((bo, 7000, "#2a2320"), (so, 2000, "#120f0e")):
    V, N, F = f.mesh(d, n); mud = ss(.14, .02, V[:, 2] + f.sample(big, V) * .04)[:, None]; C = (col(c) * (1 - mud * .5) + col("#4a3a2c") * mud * .5) * f.cavity(d, V, N)[:, None]
    G.add(V, N, cubeuv(V, N, TILE["leather"]), C, F, "leather", *weights(V, ["shinL", "shinR", "footL", "footR"], 5, dict(shin=.06, foot=.05), dict(foot=lambda P: ss(.17, .10, P[:, 2]), shin=lambda P: ss(.06, .14, P[:, 2]))))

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
    if not MON: C = lerp(col("#c9c2b4"), col("#efe9dc"), ss(-.6, .6, f.sample(fine, V))) * cv[:, None]; m = "felt"                  # white gloves, spotless
    elif m == "skin": C = lerp(col("#3a3434"), col("#b9b4ae"), up) * (cv * (1 + .25 * f.sample(fine, V)))[:, None]; C = lerp(C, col("#4e2622"), ss(.4, 1, f.sample(f.noise(.03, 2), V)) * .35)
    else: C = lerp(col("#0d0a0a"), col("#4c4038"), ss(.0, .05, V[:, 2] - (ext + .03)) * .55) if MON else np.tile(col("#1a1210"), (len(V), 1))
    for sx, n in ((1, "L"), (-1, "R")):
        with G.at(S(sx, 1, 1) @ HMAT): G.add(V, N, cubeuv(V, N, TILE[m if m in TILE else "skin"]), C, F, m, *handskin(V, n))

# head -------------------------------------------------------------------------------
HT = T(*HC) @ S(HS)
def headskin(P, dj=True):
    w = (ss(-.050, -.085, P[:, 2] - .45 * P[:, 1] - .035) * ss(.02, -.03, P[:, 1]) if not MON else ss(-.058, -.120, P[:, 2]) * ss(.030, -.004, P[:, 1])) if dj else np.zeros(len(P)); nk = ss(-.12, -.19, P[:, 2] - np.minimum(P[:, 1], 0) * .6) * (1 if not MON else ss(.004, .026, P[:, 1])); J = np.zeros((len(P), 4), int); J[:, 0] = BI["head"]; J[:, 1] = BI["jaw"]; J[:, 2] = BI["neck"]; w = w * (1 - nk)
    return J, np.stack([(1 - w) * (1 - nk), w, nk, 0 * w], 1)
if MON: import visage; HV, HN, HF, f, mouth = visage.build(G, HT, headskin, rigid, BI)
else:
    f = Field((-.150, -.185, -.235), (.150, .150, .150), .0022, 21) if not MON else Field((-.150, -.190, -.350), (.150, .150, .150), .0025, 21); X, Y, Z = f.X, f.Y, f.Z; AX = np.abs(X); n1, n2, n3 = f.noise(.05, 2), f.noise(.016, 2), f.noise(.007, 1)
    h = f.ell((0, .015, .035), (.080, .100, .090)); E = EYE
    if not MON:
        h = smin(h, f.ell((0, -.018, -.042), (.063, .075, .085)), .045); h = smin(h, f.cap((-.022, -.070, -.108), (.022, -.070, -.108), .021), .035)
        h = smin(h, f.ell((.049, -.064, -.014), (.024, .023, .017), None, AX), .028); h = smin(h, f.cap((.010, -.093, .029), (.058, -.069, .040), .0125, .010, AX), .018)
        h = smax(h, -f.ell((.033, -.102, .009), (.021, .019, .0135), None, AX), .016)
        ball = f.ell(E, (.0162,) * 3, None, AX); ap = np.maximum(np.abs((AX - .032) / .0150) ** 2.2 + ((Z - .0092 + (AX - .032) * .10 + 14 * (AX - .032) ** 2) / np.where(Z > .0092, .0092, .0062)) ** 2 - 1, 0) * .006 - .0008; lid = smax(ball, -np.maximum(ap, Y + .074), .0015); h = smin(h, lid, .009)
        h = smin(h, f.cap((.022, -.0885, -.0075), (.043, -.083, -.0060), .0042, .003, AX), .010)                                                               # eye bags
        h = smin(h, f.cap((0, -.090, .024), (0, -.121, -.020), .0095, .0145), .016); h = smin(h, f.ell((.0135, -.104, -.0245), (.0085, .012, .008), None, AX), .007); h = smax(h, -f.ell((.0068, -.112, -.0345), (.0042, .006, .005), None, AX), .004)
        h = smax(h, -f.cap((.021, -.103, -.022), (.040, -.080, -.062), .0035, .003, AX), .012); h = smin(h, f.cap((.0, -.095, -.060), (.022, -.084, -.062), .008, .004, AX), .01); h = smax(h, -f.cap((0, -.105, -.056), (.026, -.088, -.059), .0022, .0015, AX), .004)
        for q, z in enumerate((.052, .062, .072)): h = h + .0017 * np.exp(-((Z - z - .004 * np.cos(X * 55) - n1 * .002) / .0022) ** 2) * ss(.055, .03, AX) * (Y < 0)
        zg = Z - 11 * X ** 2; gr = np.maximum(np.sqrt((AX / .040) ** 2 + ((zg + .0690) / .0020) ** 2 + 1e-9) - 1, -1) * .0024; h = smax(h, -np.maximum(gr, Y + .066), .003); h = h - .0022 * np.exp(-((gr - .002) / .003) ** 2) * (Y < -.05); h = smin(h, f.ell((.050, -.070, -.018), (.022, .020, .017), None, AX), .020)      # a closed smile, and the cheeks it lifts
        for a_ in (-.35, .0, .32): h = smax(h, -f.cap((.052, -.076, .009), (.066, -.056, .009 + a_ * .03), .001, .0005, AX), .004)
    else:  # what the beard was hiding. It is the same face the Forgotten has: he has worn it a good deal longer than they have
        h, mouth, sk_, nn = skull(f, gape=.132, wide=.0315, thin=.90, nose=.45, eye=(.031, .008), er=(.0205, .0165), long=.006, torn=1.)
        for q0, q1, r0, r1, k_ in (((.012, -.078, .0215), (.034, -.083, .0285), .0052, .0062, .007), ((.034, -.083, .0285), (.0505, -.056, .0130), .0062, .0036, .009), ((.013, -.076, -.0105), (.033, -.079, -.0150), .0034, .0044, .006), ((.033, -.079, -.0150), (.0495, -.058, -.0050), .0044, .0026, .008)): h = smin(h, f.cap(q0, q1, r0, r1, AX), k_)       # lids that have been held open for years, and gone thin
        for q0, q1, r0 in (((.013, -.086, -.0215), (.050, -.068, -.0165), .0016), ((.016, -.086, -.0290), (.047, -.070, -.0270), .0013)): h = smax(h, -f.cap(q0, q1, r0, .0006, AX), .004)                                                   # and the bags under them
        pit_ = f.ell((.032, -.088, .0055), (.0185, .034, .0118), None, AX); h = smax(h, -pit_, .0030)
    h = smin(h, f.cap((0, .02, -.05), (0, .035, -.23), .052, .058), .03) if not MON else np.minimum(h, f.cap((0, .030, -.05), (0, .046, -.33), .027, .034))
    if MON:
        for x_ in (.012, .029): h = smin(h, f.cap((x_, .006, -.10), (x_ * .6, .020, -.32), .0050, .0050, AX), .010)                                                     # neck tendons
    h = smin(h, f.ell((.081, .012, .0), (.008, .022, .032), Rz(.3), AX), .008) + n1 * .0016 + n2 * .0009 + np.abs(n3) * .0004 if not MON else h
    V, N, F = f.mesh(h, 24000 if not MON else 19000); cv = f.cavity(h, V, N, .008); ax_ = np.abs(V[:, 0]); s1, s2 = f.sample(n1, V), f.sample(n2, V)
    if not MON:
        C = lerp(col("#c79a80"), col("#e2b89c"), ss(-.5, .8, s1)); rud = np.exp(-((V - [0, -.122, -.022]) ** 2).sum(1) / .0005) + np.exp(-((np.c_[ax_, V[:, 1:]] - [.05, -.08, -.02]) ** 2).sum(1) / .0011) * 1.1
        C = lerp(C, col("#c4483c"), np.clip(rud, 0, 1) * .62); soc = np.exp(-((np.c_[ax_, V[:, 1:]] - [.032, -.09, .006]) ** 2).sum(1) / .00055); C = lerp(C, col("#8a5a4c"), soc * .30); C = lerp(C, col("#6b3a34"), ss(.7, 1.3, s2) * .12); C = lerp(C, col("#8a3a32"), np.exp(-(f.sample(gr, V) / .004) ** 2) * (V[:, 1] < -.05) * .8); C = lerp(C, col("#030101"), ss(.0005, -.002, f.sample(gr, V)) * (V[:, 1] < -.03))
    else:
        m = f.sample(mouth, V); C = paint(f, h, V, N, mouth, sk_, nn, ("#8f8b86", "#d9d6cf"), 1., "#1a1218", "#4a3c4e"); raw = ss(.004, -.016, V[:, 2] + .055 - .9 * np.maximum(ax_ - .030, 0) + .014 * s1) * ss(.03, -.01, V[:, 1]) * (V[:, 2] > -.27) * (m > 0); C = lerp(C, col("#3c0f0c") * (.7 + .5 * s2)[:, None], np.clip(raw, 0, 1) * .62)
        pv = f.sample(pit_, V); fr_ = ss(-.03, -.05, V[:, 1]); C = lerp(C, col("#2a1c22"), np.exp(-((np.c_[ax_, V[:, 1:]] - [.032, -.076, .004]) ** 2).sum(1) / .00075) * .80); C = lerp(C, col("#5e100d") * (.8 + .4 * s2)[:, None], np.exp(-((pv - .0012) / .0019) ** 2) * fr_ * .95); C = lerp(C, col("#030101"), ss(-.0006, -.0030, pv))
        for sx in (-1, 1): C = lerp(C, col("#0a0304"), np.exp(-((V[:, 0] - sx * (E[0] + .002 + .003 * np.sin(V[:, 2] * 70))) / (.0050 + .0022 * np.sin(V[:, 2] * 110 + sx))) ** 2) * ss(.004, -.010, V[:, 2]) * ss(-.20, -.06, V[:, 2] + .03 * s1) * (V[:, 1] < -.02) * (m > .003) * .9)
    C = C * (cv ** 1.3)[:, None] if not MON else C; HT = T(*HC) @ S(HS)
    def headskin(P, dj=True):
        w = (ss(-.050, -.085, P[:, 2] - .45 * P[:, 1] - .035) * ss(.02, -.03, P[:, 1]) if not MON else ss(-.055, -.13, P[:, 2]) * ss(-.02, -.045, P[:, 1])) if dj else np.zeros(len(P)); nk = ss(-.12, -.19, P[:, 2] - np.minimum(P[:, 1], 0) * .6) * (1 if not MON else ss(-.045, -.015, P[:, 1])); J = np.zeros((len(P), 4), int); J[:, 0] = BI["head"]; J[:, 1] = BI["jaw"]; J[:, 2] = BI["neck"]; w = w * (1 - nk)
        return J, np.stack([(1 - w) * (1 - nk), w, nk, 0 * w], 1)
    with G.at(HT): G.add(V, N, cubeuv(V, N, TILE["skin"]), C, F, "skin", *headskin(V))
    HV, HN, HF = V, N, F
    for sx, n in ((1, "L"), (-1, "R")):
        g2 = Geo(); e = np.array([sx * E[0], E[1], E[2]])
        if not MON:
            a = np.array([0, .24, .27, .52, .57, .66, 1.1, 1.5, 3.1]); c = ["#020202", "#020202", "#3f6f92", "#7fb0cc", "#1a2226", "#efe8de", "#e6d4c8", "#9a5a4c", "#6a2a22"]
            g2.lathe([(math.sin(t) * .0148, -math.cos(t) * .0148) for t in a], 20, tuple(e), "eye", "#ffffff", Rx(-math.pi / 2), 9, 0, c)
        else:
            g2.ball(.0145, tuple(e + np.array([0, .0085, -.002])), 20, "wet", "#010101", None, (1, 1, 1), 0)                                # nothing in them at all
        a = g2.arrays()
        with G.at(HT):
            for i, m in enumerate(g2.mats): G.add(a[0], a[1], a[2], a[3], a[4][a[5] == i], m, *rigid(len(a[0]), "eye" + n))
    if not MON:  # lids, so that he can blink, and mean it
        for sx, n in ((1, "L"), (-1, "R")):
            g2 = Geo(); t = np.linspace(0, np.pi / 2, 7); g2.lathe([(math.cos(q) * .0157, math.sin(q) * .0157) for q in t], 20, (sx * EYE[0], EYE[1], EYE[2]), "skin", "#c99478", Rx(-.62), 9, 0); a2 = g2.arrays()
            with G.at(HT): G.add(a2[0], a2[1], a2[2], a2[3], a2[4], "skin", *rigid(len(a2[0]), "lid" + n))
    if MON:
        rr = np.random.default_rng(4)
        for up_, z_, y_, n_t, k_, b_ in ((1, -.055, -.080, 11, 1.55, "head"), (0, -.2045, -.084, 10, 1.5, "jaw")):
            g2 = Geo(); teeth(g2, .0275 if up_ else .0255, z_, z_, rr, 0, n_t, k_, y0=y_, up=bool(up_), down=not up_, gap=.10, tone=("#8a7a58", "#5c4a32", "#a8986e")); a2 = g2.arrays()
            with G.at(HT):
                for i, mm in enumerate(g2.mats): G.add(a2[0], a2[1], a2[2], a2[3], a2[4][a2[5] == i], mm, *rigid(len(a2[0]), b_))
        for x, y, L in ((-.018, -.088, .10), (.006, -.092, .16), (.021, -.086, .07)):
            g2 = Geo(); g2.tube([(x, y, -.236), (x + .001, y - .002, -.236 - L * .5), (x, y, -.236 - L)], [.0022, .0011, .0020], 5, "wet", "#2a0605"); a2 = g2.arrays()
            with G.at(HT): G.add(a2[0], a2[1], a2[2], a2[3], a2[4], "wet", *rigid(len(a2[0]), "jaw"))


# hat -----------------------------------------------------------------------------------
HATM = T(0, .004, .017) @ S(.84, .92, .97) if MON else np.eye(4)
def hat_():
    f = Field((-.215, -.150, -.075), (.13, .185, .215), .0036, 31); X, Y, Z = f.X, f.Y, f.Z; n1, n2 = f.noise(.07, 2), f.noise(.025, 2); tilt = Z - .082 - Y * .16 - X * .06
    pts = [(-.005, .025, .105), (-.045, .055, .150), (-.105, .085, .135), (-.150, .095, .060), (-.160, .090, .0)]; rs = [.078, .060, .041, .026, .017]; hat = f.ell((0, .010, .068), (.099, .118, .092))
    for a_, b_, ra, rb in zip(pts, pts[1:], rs, rs[1:]): hat = smin(hat, f.cap(a_, b_, ra, rb), .035)
    hat = hat + .0045 * np.sin((X * -.7 + Z * .8) * 105 + n1 * 3.5) * ss(.07, .13, Z - X * .3) + n1 * .004 + n2 * .0012; hat = np.maximum(hat, -tilt - .020); hat = np.maximum(hat, -f.ell((0, .010, .030), (.086, .104, .092))); br = ss(.030, .022, np.abs(tilt)) * (X > -.128); hat = hat - br * .013
    hatskin = lambda P: (lambda a, b: (np.tile([BI["head"], BI["hat1"], BI["hat2"], 0], (len(P), 1)), np.stack([1 - a, a * (1 - b), a * b, 0 * a], 1)))(ss(.0, .05, tilt_(P) - .035), ss(-.06, -.12, P[:, 0])); tilt_ = lambda P: P[:, 2] - .082 - P[:, 1] * .16 - P[:, 0] * .06 + (P[:, 0] < -.12) * .2
    V, N, F = f.mesh(hat, 6000); b = f.sample(br, V); C = lerp(RED, CREAMD, b) * (f.cavity(hat, V, N, .02) * (1 + .15 * f.sample(n1, V)))[:, None]
    with G.at(HT, HATM): G.add(V, N, cubeuv(V, N, TILE["felt"] / HS), C, F, "felt", *hatskin(V))
    P, Q = surf(V, N, F, 1900, lambda p: ss(.4, .8, f.sample(br, p)) * (f.sample(f.ell((0, .010, .030), (.086, .104, .092)), p) > .006), 6)
    s = R.normal(0, 1, (520, 3)); s = norm(s); pc = np.array([-.162, .090, -.018])
    with G.at(HT, HATM):
        strands(G, P - Q * .003, norm(Q + r.normal(0, .42, P.shape) + [0, 0, .25]), Q, r.uniform(.018, .030, len(P)) * (1.2 if MON else 1), r.uniform(.015, .024, len(P)), 2, .15, .3, CREAMD, CREAM * (.75 if MON else 1), .18, skin=hatskin)
        strands(G, pc + s * .012, norm(s + r.normal(0, .3, s.shape)), s, r.uniform(.022, .034, len(s)), r.uniform(.018, .026, len(s)), 2, .3, .3, CREAMD, CREAM * (.75 if MON else 1), .18, skin=lambda P: rigid(len(P), "hat2"))
hat_()

# hair, beard, brows ----------------------------------------------------------------------
if not MON:
    W0, W1 = (col("#ddd8cc"), col("#ffffff")) if not MON else (col("#45403b"), col("#c2bcb0"))
    def grow(n, dens, seed, L, out, fwd, width, segs, wav, taper, bone, pinch=.35, lift=0):
        rr = np.random.default_rng(seed); P, Q = surf(HV, HN, HF, n, dens, seed); t = np.linspace(0, 1, segs + 1); Ln = L(P) * rr.uniform(.65, 1.1, n); path = np.zeros((n, segs + 1, 3)); ph = rr.uniform(0, 6.28, (n, 2)); cl = np.round(P[:, 0] * 45 + rr.normal(0, .6, n)) * 1.7
        path[..., 0] = P[:, None, 0] * (1 - pinch * t ** 1.5) + Q[:, None, 0] * out * np.sin(np.minimum(t * 3, 1.57)) + wav * t * (np.sin(t * 7 + cl[:, None]) + .5 * np.sin(t * 11 + ph[:, :1]))
        path[..., 1] = P[:, None, 1] + Q[:, None, 1] * out * np.sin(np.minimum(t * 3, 1.57)) + fwd * t + wav * .6 * t * np.sin(t * 6 + cl[:, None] * 1.3 + ph[:, 1:] * .3)
        path[..., 2] = P[:, None, 2] + lift * np.sin(t * 3.14) - Ln[:, None] * t ** 1.15
        def byvert(V):
            d = ss(-.10, -.20, V[:, 2]); e = ss(-.19, -.34, V[:, 2]); J = np.zeros((len(V), 4), int); J[:, 0] = BI["jaw" if bone == "beard" else "head"]; J[:, 1] = BI["beard1"]; J[:, 2] = BI["beard2"]; J[:, 3] = BI["head"]
            if bone != "beard": J[:, 1] = BI["neck"]; J[:, 2] = BI["chest"]; d = d * .7; e = e * .6
            k = .45 if bone == "beard" else 0; return J, np.stack([(1 - d) * (1 - k), d * (1 - e), d * e, (1 - d) * k], 1)
        if MON:                                                                                              # nothing that grows on him may hang in front of the mouth
            sd_ = np.where(P[:, :1] < 0, -1, 1); w_ = (.047 + .010 * rr.random((n, 1))) * ss(-.262, -.235, path[..., 2]); path[..., 0] = sd_ * np.maximum(sd_ * path[..., 0], w_)
            if bone == "beard":
                def byvert(V): d = ss(-.27, -.36, V[:, 2]); e = ss(-.36, -.50, V[:, 2]); J = np.zeros((len(V), 4), int); J[:, 0] = BI["jaw"]; J[:, 1] = BI["beard1"]; J[:, 2] = BI["beard2"]; return J, np.stack([1 - d, d * (1 - e), d * e, 0 * d], 1)
        dk = rr.uniform(0, 1, n)[:, None] ** 2; c0 = W0 * (1 - .5 * dk); c1 = W1 * (1 - .45 * dk); 
        if MON: q_ = np.clip((rr.random(n) < .14) * .8 + ss(.030, .008, f.sample(mouth, P)) * rr.uniform(.2, 1, n), 0, .92); c1 = lerp(c1, col("#380b09"), q_); c0 = lerp(c0, col("#2a0706"), q_ * .8)
        with G.at(HT): strands(G, P, None, Q, Ln, width * rr.uniform(.6, 1.2, n), segs, 0, 0, c0, c1, .12, soft=.62, path=path, skin=byvert, seed=seed, long=True)
    line = lambda p: -.090 + ss(.040, .082, np.abs(p[:, 0])) * .088        # beard line climbs to the ears
    if not MON:
        grow(1150, lambda p: ss(.004, -.004, p[:, 2] - line(p)) * (p[:, 1] < .012) * (p[:, 2] > -.165) * (1 + 2 * (p[:, 1] < -.05)), 41, lambda p: .10 + .15 * ss(.075, .01, np.abs(p[:, 0])) * ss(.0, -.07, p[:, 1]), .034, -.026, .024, 6, .010, 1, "beard", .16)
        grow(520, lambda p: ss(-.028, -.012, p[:, 1]) * (p[:, 2] < .045) * (p[:, 2] > -.06), 42, lambda p: np.full(len(p), .15), .018, .012, .026, 5, .008, 1, "hair", -.15)
    else:
        grow(820, lambda p: (f.sample(mouth, p) > .0085) * (p[:, 1] < .012) * np.maximum(ss(-.224, -.234, p[:, 2]), .40 * ss(.033, .041, np.abs(p[:, 0])) * ss(-.130, -.165, p[:, 2])) * (p[:, 2] > -.285), 41, lambda p: .12 + .20 * ss(-.14, -.24, p[:, 2]), .016, -.012, .016, 7, .010, 1, "beard", .04)
        grow(300, lambda p: ss(-.024, -.006, p[:, 1]) * (p[:, 2] < .045) * (p[:, 2] > -.05), 42, lambda p: np.full(len(p), .34), .012, .012, .012, 7, .010, 1, "hair", -.10)
    def whiskers():
        global n
        rr = np.random.default_rng(50); n = 230 if not MON else 190; sd = np.where(rr.random(n) < .5, -1, 1); u = rr.random(n); t = np.linspace(0, 1, 7)      # moustache
        mz = (-.036, -.034); P = np.stack([sd * ((.002 if not MON else .004) + .026 * u), (-.1185 if not MON else -.1130) + .016 * u + rr.normal(0, .002, n), (-.0385 if not MON else -.0400) + rr.normal(0, .003, n) - .004 * u], 1); L = rr.uniform(.045, .075, n) * (1 if not MON else 1.45); path = P[:, None] + np.stack([sd[:, None] * L[:, None] * t * (.80 if not MON else .62), -.010 * np.sin(t * 3.14)[None] + (.034 * t ** 1.6)[None] + 0 * L[:, None], -L[:, None] * ((.02 * t + .06 * t ** 2) if not MON else (.10 * t + .62 * t ** 2)) + rr.normal(0, .004, (n, 1)) * t], -1)
        Q = norm(np.stack([sd * .35, -np.ones(n), rr.normal(0, .3, n)], 1))
        with G.at(HT): strands(G, P, None, Q, L, rr.uniform(.018, .026, n), 6, 0, 0, W0, W1, .14, soft=.6, path=path, skin=lambda P: rigid(len(P), "head"), seed=5, long=True)
        n = 110; sd = np.where(rr.random(n) < .5, -1, 1); u = rr.random(n); P = np.stack([sd * (.010 + .046 * u), -.1045 + .024 * u ** 1.6, .0325 + .009 * u + rr.normal(0, .0022, n)], 1); D = norm(np.stack([sd * (.75 + 0 * u), -.55 + 0 * u, .25 - .5 * u], 1) + rr.normal(0, .18, (n, 3)))
        with G.at(HT): strands(G, P, D, norm(np.stack([sd * .2, -np.ones(n), .4 + 0 * u], 1)), rr.uniform(.016, .027, n), rr.uniform(.011, .017, n), 3, .35, .2, W0 * .85, W1, .15, skin=lambda P: rigid(len(P), "head"))
if not MON: whiskers()

if MON:  # and all of it pulled, like dough: most of it in the legs, some in the back and the neck, none in the head. What went up came out of the sides
    KX, KY = [-1, .10, .40, 1.02, 1.62, 1.84, 5], [-1, .10, .50, 1.46, 2.17, 2.46, 5.62]; wz = lambda z: np.interp(z, KX, KY); sl = np.diff(KY) / np.diff(KX); sx = lambda z: .70 + .30 * ss(1.66, 1.82, z); sy = lambda z: 1 - .24 * ss(.10, .30, z) * ss(1.82, 1.66, z)
    for V, N in zip(G.V, G.N): z = V[:, 2]; N[:, 0] /= sx(z); N[:, 1] /= sy(z); N[:, 2] /= sl[np.clip(np.searchsorted(KX, z) - 1, 0, len(sl) - 1)]; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; V[:, 0] *= sx(z); V[:, 1] *= sy(z); V[:, 2] = wz(z)
    hd = {'head', 'jaw', 'eyeL', 'eyeR', 'hat1', 'hat2'}; B = [(n, q, (*((c[0], c[1]) if n in hd else (float(c[0] * sx(c[2])), float(c[1] * sy(c[2])))), float(wz(c[2])))) for n, q, c in B]

print(FORM, "tris", G.tris(), "verts", G.n)
glb = GLB(); sk = glb.skeleton(B); glb.mesh("santa_" + FORM, G, skin=sk); glb.save(os.path.join(ASSETS, f"santa_{FORM}.glb"))
if len(sys.argv) > 2:
    clear(); to_object(G); L = [((-1.6, -2.2, 3.0), 90, "#ffd9b0", 1.0), ((2.2, .8, 2.4), 110, "#7fa8ff", .8), ((1.5, -2.6, 1.4), 18, "#ffffff", 1.2)]
    render(sys.argv[2], (1.1, -5.1, 1.45 if MON else 1.25), (0, 0, 1.45 if MON else 1.12), 54 if MON else 62, (760, 1100), L, exposure=.4); render(sys.argv[3], (.25, -1.35, 2.56 if MON else 1.90), (0, -.05, 2.52 if MON else 1.88), 62, (900, 1000), [((-.8, -1.2, 2.6), 16, "#ffd9b0", .5), ((1.0, .3, 2.2), 22, "#7fa8ff", .4), ((.6, -1.4, 1.7), 3, "#ffffff", .6)], exposure=.4)
