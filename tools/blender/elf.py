"""Workshop elves. usage: elf.py <marnie|pip|tobias|taken|you|player>
taken: what came back of Pip. you: the player as the cameras see them. player: first-person arm only.
 [preview.png] [face.png]"""
import sys, math, numpy as np
from geo import *
from dread import skull, paint, teeth
WHO = sys.argv[1]; CHOIR = WHO == "choir"; WHO = "taken" if CHOIR else WHO; LOOK = dict(taken="pip", you="marnie").get(WHO, WHO); TAKEN = WHO == "taken"       # LOOK borrows hat shape and hair layout
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def lerp(a, b, t): t = np.asarray(t)[..., None]; return np.asarray(a) * (1 - t) + np.asarray(b) * t
SPEC = dict(
  marnie=dict(seed=1, w=1.12, headw=1.08, jaw=1.10, nose=.8, noser=1.05, ear=1.0, eartilt=.35, tunic="#2f5a34", trim="#e8dcc0", hat="#8c2420", stock=("#b4332c", "#e9dfca"), apron="#5a3a26", skin=("#d99a7c", "#e8b093"), hair=("#6b2c12", "#c4622c"), age=0, shoe="#5a2a1e"),
  pip=dict(seed=2, w=.88, headw=.90, jaw=.86, nose=1.55, noser=.85, ear=1.25, eartilt=.10, tunic="#2b4560", trim="#d8c48e", hat="#2b4560", stock=("#d9a438", "#3a2c22"), apron="#6b4a30", skin=("#cf9478", "#deaa8c"), hair=("#2a1d14", "#5a4030"), age=.25, shoe="#3a2a20"),
  tobias=dict(seed=3, w=1.04, headw=1.02, jaw=.96, nose=1.35, noser=1.45, ear=1.35, eartilt=-.10, tunic="#7a5524", trim="#cfc0a0", hat="#4c5a34", stock=("#6b6a5c", "#3f3f38"), apron="#3d2a1e", skin=("#c08a72", "#cf9a80"), hair=("#a09a90", "#efeae0"), age=1, shoe="#2e2620"),
  taken=dict(seed=2, w=.72, headw=1.0, jaw=.78, nose=1.45, noser=.80, ear=1.35, eartilt=-.45, tunic="#10161c", trim="#4a4436", hat="#10161c", stock=("#4a3e26", "#14100d"), apron="#1e1612", skin=("#9c978a", "#c8c2b2"), hair=("#1a1612", "#3a342c"), age=.6, shoe="#241c16"),
  you=dict(seed=4, w=.98, headw=1, jaw=.98, nose=1, noser=1, ear=1.05, eartilt=.2, tunic="#34583a", trim="#eadfc8", hat="#8c2420", stock=("#b4332c", "#e9dfca"), apron="#5a3a26", skin=("#d39a7e", "#e2ae92"), hair=("#3a2417", "#6b4a34"), age=0, shoe="#5a2a1e"),
  player=dict(seed=4, w=1.0, headw=1, jaw=1, nose=1, noser=1, ear=1, eartilt=.2, tunic="#34583a", trim="#eadfc8", hat="#8c2420", stock=("#b4332c", "#e9dfca"), apron="#5a3a26", skin=("#d39a7e", "#e2ae92"), hair=("#3a2417", "#6b4a34"), age=0, shoe="#5a2a1e"))[WHO]
if CHOIR: _m = Field.mesh; Field.mesh = lambda s, d, n: _m(s, d, max(260, int(n * .15)))                    # the rest of them: the same thing, for standing about in numbers
K = SPEC; w_ = K["w"]; age = K["age"]; HC = np.array([0, -.022, 1.055]); HS = 1.10
SH, EL, WR = np.array([.128 * w_, .01, .835]), np.array([.225 * w_ ** .5, .025, .675]), np.array([.300 * w_ ** .5, -.015, .530]); HMAT = T(*WR) @ Ry(-.42) @ Rx(-.15) @ S(.70)
FING = {}
for i, (y, ln) in enumerate([(-.035, .9), (-.012, 1.0), (.012, .95), (.034, .78)]):
    a = np.array([0, y, -.088]); sp = y * .5; l = ln * .036; b = a + [-.004, sp * .28, -l]; c = b + [-.012, sp * .2, -l * .9]; FING[i + 1] = [a, b, c, c + [-.016, sp * .1, -l * .72]]
a = np.array([-.010, -.034, -.028]); FING[0] = [a, a + [-.012, -.032, -.030], a + [-.026, -.048, -.062], a + [-.036, -.052, -.086]]
B = [("hips", None, (0, 0, .52)), ("spine", "hips", (0, .005, .61)), ("chest", "spine", (0, .01, .73)), ("neck", "chest", (0, .005, .885)), ("head", "neck", (0, -.005, .94)), ("jaw", "head", tuple(HC + [0, 0, -.04])), ("hat1", "head", (0, .03, 1.22)), ("hat2", "hat1", (.03, .12, 1.34))]
EY = np.array([.041, -.082, .004])
for s, n in ((1, "L"), (-1, "R")):
    m = lambda p: (s * p[0], p[1], p[2]); e = m(HC + EY * HS * [K["headw"], 1, 1])
    B += [("eye" + n, "head", e), ("lid" + n, "head", e), ("brow" + n, "head", m(HC + np.array([.039 * K["headw"], -.020, .036]) * HS)), ("clav" + n, "chest", m((.03, .01, .83))), ("arm" + n, "clav" + n, m(SH)), ("fore" + n, "arm" + n, m(EL)), ("hand" + n, "fore" + n, m(WR)), ("thigh" + n, "hips", m((.062, 0, .50))), ("shin" + n, "thigh" + n, m((.070, -.008, .28))), ("foot" + n, "shin" + n, m((.076, .018, .065)))]
    for i, js in FING.items():
        q = [(HMAT @ np.append(x, 1))[:3] for x in js]; B += [(f"f{i}a{n}", "hand" + n, m(q[0])), (f"f{i}b{n}", f"f{i}a{n}", m(q[1]))]
        if i: B += [(f"f{i}c{n}", f"f{i}b{n}", m(q[2]))]
BI = {b[0]: i for i, b in enumerate(B)}; BP = {b[0]: np.array(b[2]) for b in B}
CHILD = dict(hips="spine", spine="chest", chest="neck", neck="head")
for n in "LR": CHILD.update({"clav" + n: "arm" + n, "arm" + n: "fore" + n, "fore" + n: "hand" + n, "thigh" + n: "shin" + n, "shin" + n: "foot" + n})
def seg(P, a, b): ba = b - a; t = np.clip((P - a) @ ba / (ba @ ba + 1e-9), 0, 1); return np.linalg.norm(P - a - t[:, None] * ba, axis=1)
def weights(P, bones, p, rad, mod={}):
    w = np.zeros((len(P), len(bones)))
    for k, b in enumerate(bones):
        q = b.rstrip("LR"); e = BP[CHILD[b]] if b in CHILD else BP[b] + np.array([0, -.08, -.02]); w[:, k] = (np.maximum(seg(P, BP[b], e) - rad.get(q, .03), 0) + .007) ** -p
        if b[-1] in "LR": w[:, k] *= ss(-.018, .018, P[:, 0] * (1 if b[-1] == "L" else -1))
        if q in mod: w[:, k] *= mod[q](P)
    i = np.argsort(-w, 1)[:, :4]; return np.array([BI[b] for b in bones])[i], (lambda W: W / W.sum(1, keepdims=True))(np.take_along_axis(w, i, 1))
def rigid(n, b): J = np.zeros((n, 4), int); J[:, 0] = BI[b]; return J, np.tile([1., 0, 0, 0], (n, 1))
def surf(V, N, F, n, dens, seed=1):
    r = np.random.default_rng(seed); a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; ar = np.linalg.norm(np.cross(b - a, c - a), axis=1) * np.maximum(dens((a + b + c) / 3), 0); k = r.choice(len(F), n, p=ar / ar.sum()); u, v = r.random(n), r.random(n); q = u + v > 1; u[q], v[q] = 1 - u[q], 1 - v[q]
    m = lambda A: A[F[k, 0]] * (1 - u - v)[:, None] + A[F[k, 1]] * u[:, None] + A[F[k, 2]] * v[:, None]; return m(V), norm(m(N))
def put(g2, bone, M=np.eye(4)):
    a = g2.arrays()
    with G.at(M):
        for i, m in enumerate(g2.mats): G.add(a[0], a[1], a[2], a[3], a[4][a[5] == i], m, *rigid(len(a[0]), bone))
G = Geo(); r = np.random.default_rng(K["seed"])

# tunic --------------------------------------------------------------------------
f = Field((-.42, -.26, .34), (.42, .27, .93), .0052, 5 + K["seed"]); X, Y, Z = f.X, f.Y, f.Z; AX = np.abs(X); th = np.arctan2(X, -Y); big, small = f.noise(.14, 2), f.noise(.04, 2)
tor = smin(f.ell((0, .01, .765), (.118 * w_, .088, .11)), f.ell((0, -.012, .635), (.120 * w_ ** 1.4, .102 * w_, .115)), .07); tor = smin(tor, f.cap((-.095 * w_, .012, .832), (.095 * w_, .012, .832), .045), .05)
tri = np.abs(((th / (2 * np.pi) * 10) % 1) - .5) * 2; hemz = .40 + .040 * tri; rad = np.sqrt(X ** 2 + (Y / .88) ** 2); sk = (rad - (.112 * w_ + .062 * ss(.63, .40, Z)) - np.sin(th * 5 + big * 2) * .008 * ss(.6, .42, Z)) * .92
d = smin(tor, np.maximum(smax(sk, Z - .63, .03), hemz - Z), .03); d = np.maximum(d, -np.maximum(sk + .012, Z - .55))
up, tu = f.cap(SH, EL, .052, .043, AX, True); lo, tl = f.cap(EL, WR + (WR - EL) * -.08, .043, .040, AX, True); arm = smin(up, lo, .015); al = np.where(up < lo, tu, 1 + tl)
arm += .0042 * np.sin(al * 30 + big * 3 + th) * np.exp(-((al - 1) / .35) ** 2) + .002 * np.sin(al * 17 + big * 4); d = smin(d, arm, .03)
cuff = ss(.76, .80, tl) * (lo < .02) * (AX > .2); hem = ss(.028, .020, Z - hemz) * (arm > .02) * (Z < .5); col_ = ss(.852, .866, Z - Y * .2) * ss(.115, .10, AX); trim = np.clip(np.maximum.reduce([cuff, hem, col_]), 0, 1)
if TAKEN: ax_e = (WR - EL) / np.linalg.norm(WR - EL); hol = f.cap(WR - ax_e * .055, WR + ax_e * .05, .024, .036, AX); d = np.maximum(d, -hol)
d = d - trim * .006 - cuff * .004 + big * .0028 + small * .0012; TK = ["chest", "spine", "hips"] + [b + n for b in ("clav", "arm", "fore", "thigh") for n in "LR"]
def tskin(P): return weights(P, TK, 3.5, dict(chest=.08 * w_, spine=.085 * w_, hips=.095 * w_, arm=.038, fore=.034, thigh=.05, clav=.02), dict(thigh=lambda P: ss(.53, .40, P[:, 2]) * 1.5, hips=lambda P: ss(.70, .57, P[:, 2]), clav=lambda P: ss(.70, .79, P[:, 2]), arm=lambda P: ss(.082 * w_, .135 * w_, np.abs(P[:, 0]))))
def armonly(V, F): return F[((V[F][:, :, 0] < -.155) & (f.sample(arm, V)[F] < .022)).all(1)]
V, N, F = f.mesh(d, 11000); t = f.sample(trim, V); C = lerp(col(K["tunic"]), col(K["trim"]), t) * (f.cavity(d, V, N, .015) * (1 + .14 * f.sample(small, V)) * (1 - .25 * ss(.2, 1.1, f.sample(big, V))))[:, None]
if TAKEN: q_ = f.sample(hol, V); C = C * ss(-.004, .012, q_)[:, None] + col("#050303") * (1 - ss(-.004, .012, q_))[:, None]; C = lerp(C, col("#2a0d0a"), ss(.05, .0, q_) * .75)
if WHO == "player": F = armonly(V, F)
G.add(V, N, cubeuv(V, N, TILE["felt"] * .7), C, F, "felt", *tskin(V))

# hands ---------------------------------------------------------------------------
f = Field((-.085, -.125, -.235), (.06, .09, .09), .0022, 11); fine = f.noise(.012, 2); h = smin(f.ell((.002, 0, -.050), (.021, .045, .054)), f.cap((.003, 0, .085), (0, 0, -.01), .029, .027), .03); nails = None
for i, js in FING.items():
    rr = .0135 * (1.1, 1, 1.03, 1, .9)[i]
    for q in range(3):
        d2, t = f.cap(js[q], js[q + 1], rr * (1 - .06 * q), rr * (.94 - .06 * q), ret_t=True); h = smin(h, d2 - .0012 * (np.exp(-(t / .2) ** 2) + np.exp(-((1 - t) / .2) ** 2)), .006 if q else .013)
    c = f.ell(js[3] + np.array([.0066, 0, 0]), (.005, .0075, .010)); nails = c if nails is None else np.minimum(nails, c)
h = h + fine * .0008; ids = ["hand"] + [f"f{i}{s}" for i in range(5) for s in ("abc" if i else "ab")]
def handskin(P, n):
    w = [1 / (np.maximum(seg(P, np.array([0, 0, .1]), np.array([0, 0, -.05])) - .03, 0) + .004) ** 3 * ss(-.105, -.075, P[:, 2])]
    for i, js in FING.items():
        e = [js[0], js[1], js[2] if i else js[3], js[3] + (js[3] - js[2])]
        for q in range(3 if i else 2): w.append(1 / (np.maximum(seg(P, e[q], e[q + 1]) - .009, 0) + .0025) ** 3)
    w = np.stack(w, 1); o = np.argsort(-w, 1)[:, :4]; W = np.take_along_axis(w, o, 1); W = np.where(W < W[:, :1] * .02, 0, W); return np.array([BI[x + n] for x in ids])[o], W / W.sum(1, keepdims=True)
for d_, tn in ((h, 9000 if WHO == "player" else 3600), (nails, 500)):
    V, N, F = f.mesh(d_, tn); s1 = f.sample(fine, V); C = lerp(col(K["skin"][0]), col(K["skin"][1]), ss(-.6, .8, s1)) * (f.cavity(d_, V, N, .006))[:, None]; C = lerp(C, col("#9a4a38"), ss(-.10, -.17, V[:, 2]) * .35) if tn != 500 else C * .9
    for sx, n in ((1, "L"), (-1, "R")):
        if TAKEN or WHO == "player" and n == "L": continue
        with G.at(S(sx, 1, 1) @ HMAT): G.add(V, N, cubeuv(V, N, TILE["skin"]), C, F, "skin", *handskin(V, n))
if WHO == "player":
    print("tris", G.tris()); glb = GLB(); sk = glb.skeleton(B); glb.mesh("player_arm", G, skin=sk); glb.save(os.path.join(ASSETS, "player_arm.glb")); sys.exit = None
else:
    # legs, shoes -----------------------------------------------------------------
    f = Field((-.17, -.24, -.005), (.17, .13, .58), .0045, 9); X, Y, Z = f.X, f.Y, f.Z; AX = np.abs(X); big = f.noise(.1, 2)
    d = smin(f.cap((.060, .002, .49), (.070, -.008, .28), .056, .040, AX), f.cap((.070, -.008, .28), (.076, .018, .07), .040, .030, AX), .02); d = smin(d, f.ell((0, .005, .50), (.10 * w_, .075, .07)), .03) + big * .0018 + .0016 * np.sin(Z * 120 + big * 5) * ss(.14, .09, Z)
    V, N, F = f.mesh(d, 9000); st = ss(-.25, .25, np.sin(V[:, 2] * 2 * np.pi / .052)); C = lerp(col(K["stock"][0]), col(K["stock"][1]), st) * f.cavity(d, V, N, .012)[:, None]; LG = ["hips"] + [b + n for b in ("thigh", "shin", "foot") for n in "LR"]
    lskin = lambda P: weights(P, LG, 4, dict(hips=.07, thigh=.045, shin=.035, foot=.03), dict(hips=lambda P: ss(.41, .5, P[:, 2]), foot=lambda P: ss(.11, .06, P[:, 2]))); G.add(V, N, cubeuv(V, N, TILE["felt"] * .5), C, F, "felt", *lskin(V))
    sh = smin(f.cap((.076, .028, .038), (.088, -.085, .034), .036, .036, AX), f.cap((.076, .018, .10), (.076, .018, .05), .040, .038, AX), .03); sh = smin(sh, f.cap((.088, -.085, .036), (.092, -.150, .034), .034, .018, AX), .02); sh = smin(sh, f.cap((.092, -.150, .034), (.094, -.176, .062), .017, .010, AX), .012); sh = smin(sh, f.cap((.094, -.176, .062), (.094, -.158, .084), .010, .007, AX), .008)
    sh = np.maximum(sh, .004 - Z) + big * .001; sh -= .005 * ss(.012, .008, np.abs(Z - .118)); V, N, F = f.mesh(sh, 5000); C = lerp(col(K["shoe"]) * .4, col(K["shoe"]), ss(.0, .03, V[:, 2])) * f.cavity(sh, V, N, .01)[:, None]; G.add(V, N, cubeuv(V, N, TILE["leather"]), C, F, "leather", *weights(V, ["shinL", "shinR", "footL", "footR"], 5, dict(shin=.035, foot=.03), dict(foot=lambda P: ss(.12, .07, P[:, 2]), shin=lambda P: ss(.05, .10, P[:, 2]))))
    for sx, n in ((1, "L"), (-1, "R")): g2 = Geo(); g2.ball(.011, (sx * .094, -.152, .096), 10, "brass", "#c8963c"); put(g2, "foot" + n)
    # belt and leather apron
    f = Field((-.2, -.2, .36), (.2, .2, .90), .005, 12); X, Y, Z = f.X, f.Y, f.Z; AX = np.abs(X); tor = smin(f.ell((0, .01, .765), (.118 * w_, .088, .11)), f.ell((0, -.012, .635), (.120 * w_ ** 1.4, .102 * w_, .115)), .07); rad = np.sqrt(X ** 2 + (Y / .88) ** 2); sk = (rad - (.112 * w_ + .062 * ss(.63, .40, Z))) * .92; bod = np.where(Z > .60, tor, smin(tor, sk, .03))
    belt = np.maximum(bod - .014, np.abs(Z - .605) - .016); ap = np.maximum(np.maximum(bod - .010, -(bod - .003)), np.maximum(np.maximum(AX - (.045 + .06 * ss(.80, .62, Z)) * w_, Y + .01), np.maximum(.425 - Z, Z - .81)))
    for d_, c, n in ((belt, "#1d1512", 1500), (ap, K["apron"], 3200)): V, N, F = f.mesh(d_, n); q = f.noise(.05, 2); C = col(c) * (.75 + .25 * f.cavity(d_, V, N, .01) - .22 * ss(.1, .9, f.sample(q, V)))[:, None]; G.add(V, N, cubeuv(V, N, TILE["leather"]), C, F, "leather", *weights(V, ["chest", "spine", "hips", "thighL", "thighR"], 3, dict(chest=.09, spine=.1, hips=.11, thigh=.05), dict(thigh=lambda P: ss(.52, .42, P[:, 2]))))
    g2 = Geo(); y0 = -.105 * w_ - .022
    for sx in (-1, 1): g2.box((.006, .007, .044), (sx * .020, y0, .605), "brass", "#a8803c", .002); g2.box((.046, .007, .006), (0, y0, .605 + sx * .019), "brass", "#a8803c", .002)
    put(g2, "spine")
    # head ------------------------------------------------------------------------
    f = Field((-.215, -.185, -.170), (.215, .135, .135), .0027, 20 + K["seed"]); hw = K["headw"]; X, Y, Z = f.X / hw, f.Y, f.Z; AX = np.abs(X); n1, n2 = f.noise(.05, 2), f.noise(.014, 2); el = lambda c, q, rot=None: f.ell(c, q, rot, AX); cp = lambda a, b, ra, rb=None: f.cap(a, b, ra, rb, AX)
    j = K["jaw"]; h = el((0, .015, .030), (.092, .100, .088)); h = smin(h, el((0, -.020, -.045), (.072 * j, .074, .066)), .045); h = smin(h, el((.050, -.064, -.034), (.027 + .004 * j, .024, .022)), .025); h = smin(h, el((0, -.078, -.094), (.022, .018, .015)), .025)
    h = smin(h, cp((.014, -.094, .032), (.064, -.070, .036), .009, .008), .018); h = smax(h, -el((.041, -.104, .004), (.025, .021, .021)), .014); h = smin(h, cp((.026, -.093, -.020 - .003 * age), (.056, -.080, -.017), .0045 + .002 * age, .003), .010)
    nl = K["nose"]; nr = K["noser"]; h = smin(h, cp((0, -.095, .008), (0, -.100 - .024 * nl, -.018 - .008 * age), .0075, .0125 * nr), .014); h = smin(h, el((.0115 * nr, -.103 - .008 * nl, -.021), (.0075 * nr, .010, .0075)), .007); h = smax(h, -el((.0055 * nr, -.108 - .012 * nl, -.030), (.0034, .005, .004)), .003)
    zz = Z - 9 * X ** 2; mo = np.maximum(np.abs(zz + .064) - .0008, np.maximum(AX - .036, Y + .05)); h = smin(h, np.maximum(f.cap((-.024, -.092, -.0600), (.024, -.092, -.0600), .0062, None, X) + 9 * 0, 0) + .0005, .008); h = smax(h, -(np.sqrt(np.maximum(np.abs(zz + .064) - .0004, 0) ** 2 + np.maximum(AX - .037, 0) ** 2) - .0017 + 1.0 * (Y > -.05)), .004)   # a fixed closed smile
    h = smax(h, -cp((.020, -.104, -.024), (.044, -.082, -.058), .002 + .0015 * age, .001), .008)
    cav = np.maximum(f.ell((0, -.060, -.068), (.031, .025, .014), None, X), -(Y + .0865)); h = smax(h, -cav, .002) if not TAKEN else h                # room behind the lips
    if age: 
        for z in (.050, .060, .070): h = h + .0016 * age * np.exp(-((Z - z - .004 * np.cos(X * 50) - n1 * .002) / .0022) ** 2) * ss(.06, .03, AX) * (Y < 0)
        for a_ in (-.5, 0, .5): h = smax(h, -cp((.066, -.070, .004 + a_ * .012), (.080, -.045, .004 + a_ * .03), .0011 * age, .0004), .004)
    if TAKEN: dk = dict(gape=.040, wide=.060, thin=1.16, nose=.55, eye=(.041, .006), er=(.0270, .0265), grin=.95); h, dm, dsk, dn = skull(f, **dk); n1, n2 = dn                                    # what is left when the good humour has been taken out
    ea = K["ear"]; et = K["eartilt"]; e0 = np.array([.088, .012, .002]); e1 = e0 + np.array([.088, .034, .050 + et * .06]) * ea; ed, et_ = f.cap(e0, e1, .025, .0035, AX, True); a_ = norm(np.cross(e1 - e0, [0, 0, 1.])); off = ((AX - e0[0]) * a_[0] + (Y - e0[1]) * a_[1] + (Z - e0[2]) * a_[2]); sg = -np.sign(a_[1]); ear = np.maximum(ed, np.abs(off) - .0062)
    ear = smax(ear, -np.maximum(f.cap(e0 + (e1 - e0) * .12, e0 + (e1 - e0) * .70, .0165, .003, AX), -(off * -sg * -1 + .0005) if a_[1] < 0 else -(-off + .0005)), .005); h = smin(h, ear, .010)
    h = smin(h, f.cap((0, .010, -.05), (0, .018, -.165), .036, .036), .025) + n1 * .0013 + n2 * (.0004 + .0007 * age)
    V, N, F = f.mesh(h, 15000); ax_ = np.abs(V[:, 0]) / hw; s1, s2 = f.sample(n1, V), f.sample(n2, V); Q = np.c_[ax_, V[:, 1:]]; C = lerp(col(K["skin"][0]), col(K["skin"][1]), ss(-.5, .7, s1)); bl = lambda c, k: np.exp(-((Q - c) ** 2).sum(1) / k)
    C = lerp(C, col("#c4473a"), np.clip(bl([.055, -.085, -.032], .0007) * .8 + bl([0, -.105 - .022 * nl, -.02], .0004) + ss(.12, .19, ax_) * .8, 0, 1) * .55); C = lerp(C, col("#7a3a34"), bl([.041, -.095, .002], .00045) * .45); C = lerp(C, col("#a8443c"), np.exp(-((V[:, 2] - 9 * ax_ ** 2 + .064) / .0058) ** 2) * (ax_ < .036) * (V[:, 1] < -.06) * .55)
    if WHO == "marnie": C = lerp(C, col("#9a5a38"), ss(.55, .9, s2) * np.clip(bl([.045, -.09, -.02], .0010) + bl([0, -.12, 0], .0009), 0, 1) * .6)
    if TAKEN: C = paint(f, h, V, N, dm, dsk, dn, K["skin"], 1., "#1a0c10", "#5a4a5a", .7); [C := lerp(C, col("#1c0404"), np.exp(-((V[:, 0] - sx * (.041 + .004 * np.sin(V[:, 2] * 80))) / (.0055 + .002 * np.sin(V[:, 2] * 130))) ** 2) * ss(-.010, -.024, V[:, 2]) * ss(-.150, -.09, V[:, 2]) * (V[:, 1] < -.02) * .92) for sx in (-1, 1)]
    else: C = C * (f.cavity(h, V, N, .008) ** 1.2)[:, None]
    if not TAKEN: C = lerp(C, col("#160404"), ss(.0035, .0005, f.sample(cav, V)))
    HT = T(*HC) @ S(HS if not TAKEN else HS * 1.06); nk = ss(-.10, -.15, V[:, 2]) * (1 if TAKEN else ss(-.072, -.046, V[:, 1])); J = np.zeros((len(V), 4), int); J[:, 0] = BI["head"]; J[:, 1] = BI["neck"]; J[:, 2] = BI["jaw"]; J[:, 3] = np.where(V[:, 0] > 0, BI["browL"], BI["browR"])
    wd = .0006 + .022 * ss(.033, .060, ax_); jw = 0 * nk if TAKEN else ss(1, -1, (V[:, 2] - 9 * ax_ ** 2 + .064) / wd) * ss(.080, .046, ax_) * ss(-.026, -.060, V[:, 1]); bw = 0 * nk if TAKEN else np.exp(-((ax_ - .039) / .030) ** 2 - ((V[:, 2] - .037) / .0125) ** 2) * ss(-.045, -.062, V[:, 1]) * ss(.003, .014, ax_)
    with G.at(HT): G.add(V, N, cubeuv(V, N, TILE["skin"]), C, F, "skin", J, np.stack([(1 - nk) * (1 - jw) * (1 - bw), nk * (1 - bw), (1 - nk) * jw * (1 - bw), bw], 1))
    if not TAKEN:
        for up in (1, 0): g2 = Geo(); [0, teeth(g2, .0275, -.0618, -.0672, np.random.default_rng(K["seed"] * 2 + up), .69, 10, .92, y0=-.0790, curve=9., gap=.03 + .22 * age, up=bool(up), down=not up)]; up or g2.ball(.017, (0, -.062, -.0755), 14, "wet", "#6a2422", None, (1.15, 1.2, .42), .1); put(g2, "head" if up else "jaw", HT)
    def button(g2, e, sx):                                                     # sewn-on coat buttons, crossed thread
        g2.ball(.024, (e[0], -.064, e[2]), 14, "black", "#020101", var=0); M = T(e[0] + sx * .001, -.0935 - .003 * (sx > 0), e[2] - .004 * (sx > 0)) @ Rz(sx * .20) @ Rx(pi_ := math.pi / 2) @ Ry(.16 * (sx > 0)) @ S(1.42)
        g2.lathe([(0, .0), (.0170, 0), (.0190, .0018), (.0190, .0042), (.0165, .0056), (.0145, .0040), (0, .0040)], 26, (0, 0, 0), "wet", "#0a0606", M, .5, 0); [g2.tube([(e[0] + math.cos(q) * .024, -.092, e[2] + math.sin(q) * .024), (e[0] + math.cos(q) * .031, -.090 + .010 * abs(math.cos(q)), e[2] + math.sin(q) * .031), (e[0] + math.cos(q) * .036, -.080 + .012 * abs(math.cos(q)), e[2] + math.sin(q) * .036)], [.0009, .0011, .0009], 5, "leather", "#0c0605") for q in np.linspace(0, 6.28, 9)[:-1] + .3]
        for a_ in (.785, -.785): g2.tube([(-.0125 * math.cos(a_), -.0125 * math.sin(a_), .0035), (0, 0, .0068), (.0125 * math.cos(a_), .0125 * math.sin(a_), .0035)], .0011, 5, "felt", "#c8b48a") if 0 else g2.box((.026, .0022, .0022), (0, 0, 0), "felt", "#c8b48a", .0005, M @ T(0, 0, .0056) @ Rz(a_))
    HV, HN, HF = V, N, F; iris = dict(marnie=("#3f6b3a", "#6d9a58"), pip=("#4a3018", "#8a5c30"), tobias=("#3a5a70", "#7c9cae"))[LOOK]
    for sx, n in ((1, "L"), (-1, "R")):
        e = np.array([sx * EY[0] * hw, EY[1], EY[2]]); g2 = Geo(); a = np.array([0, .19, .22, .46, .51, .56, 1.0, 2.0, 3.1]); c = ["#020202", "#020202", iris[0], iris[1], "#1a1a14", "#cabfae", "#b89c8c", "#a87868", "#a87868"]; g2.lathe([(math.sin(t) * .0205, -math.cos(t) * .0205) for t in a], 22, tuple(e), "eye", "#ffffff", Rx(-math.pi / 2), 9, 0, c) if not TAKEN else button(g2, e, sx); put(g2, "eye" + n, HT)
        g2 = Geo(); t = np.linspace(0, np.pi / 2, 7); g2.lathe([(math.cos(q) * .0217, math.sin(q) * .0217) for q in t][::-1][::-1], 22, tuple(e), "skin", K["skin"][0], Rx((-.45 if TAKEN else -.68) + .22 * (WHO == "pip") + .5 * (WHO == "tobias") * .6), 9, 0); a2 = g2.arrays(); C2 = a2[3] * .82
        with G.at(HT): G.add(a2[0], a2[1], a2[2], C2, a2[4], "skin", *rigid(len(a2[0]), "lid" + n))
    if TAKEN:                                                                  # the smile has been sewn shut
        g2 = Geo(); rt = np.random.default_rng(6); teeth(g2, .053, -.0615, -.0855 - .020, rt, .95, 16, 1.15, gap=.06, tone=("#a8966c", "#7c6844", "#c0ae84")); [g2.ball(.0230, (x, -.040, -.080 + 12 * x * x * .95), 12, "black", "#010000") for x in (-.036, -.018, 0, .018, .036)]
        for k in range(11):                                                   # sewn, and he has been pulling at it
            x = (k - 5) * .0112; z = -.085 + .95 * 13 * x * x; q = np.array([[x, -.150 + t_ * .13, z + .019] for t_ in np.linspace(0, 1, 50)]); hh = f.sample(h, q); y = -.0955 + 9.5 * x * x; w = rt.uniform(-.004, .004)
            if k in (3, 8): g2.tube([(x, y + .002, z + .021), (x + w, y - .008, z + .006), (x + w * 2, y - .010, z - .022)], .0011, 5, "leather", "#0c0605"); continue
            g2.tube([(x, y + .003, z + .023), (x + w * .5, y - .005, z + .012), (x + w, y - .005, z - .013), (x + w, y + .004, z - .025)], .0013, 5, "leather", "#0c0605")
        put(g2, "jaw", HT)
    if WHO == "tobias":
        g2 = Geo(); q = np.linspace(0, 2 * np.pi, 20, endpoint=False)
        for sx in (-1, 1): e = np.array([sx * .040 * hw, -.121, -.006]); g2.tube([(e[0] + math.cos(t) * .0235, e[1] + abs(math.cos(t)) * .002, e[2] + math.sin(t) * .021) for t in q], .0016, 6, "brass", "#b88c48", closed=True); g2.tube([(sx * .064 * hw, -.119, -.004), (sx * .096 * hw, -.05, .004), (sx * .099 * hw, .02, .006)], .0014, 6, "brass", "#b88c48")
        g2.tube([(-.017, -.121, .0), (0, -.128, .004), (.017, -.121, .0)], .0016, 6, "brass", "#b88c48"); put(g2, "head", HT)
    # hat -------------------------------------------------------------------------
    f = Field((-.14, -.15, -.02), (.19, .26, .40), .0045, 31 + K["seed"]); X, Y, Z = f.X / hw, f.Y, f.Z; n1 = f.noise(.08, 2); tl = Z - .074 - Y * .18; pts = dict(marnie=[(0, .02, .10), (.012, .06, .19), (.055, .13, .235), (.115, .18, .19), (.135, .19, .12)], pip=[(0, .02, .10), (.0, .05, .22), (.0, .10, .32), (.02, .16, .35), (.05, .20, .32)], tobias=[(0, .02, .10), (-.012, .08, .16), (-.03, .15, .165), (-.05, .19, .11), (-.055, .20, .05)])[LOOK]; rs = [.090, .066, .042, .023, .010]
    d = f.ell((0, .012, .06), (.106, .113, .085), None, X)
    for a_, b_, ra, rb in zip(pts, pts[1:], rs, rs[1:]): d = smin(d, f.cap(a_, b_, ra, rb, X), .03)
    d = d + .0032 * np.sin(Z * 120 + n1 * 4 + X * 20) * ss(.10, .16, Z) + n1 * .003; d = np.maximum(d, -tl - .018); d = np.maximum(d, -f.ell((0, .012, .03), (.095, .103, .09), None, X)); br = ss(.021, .015, np.abs(tl)); d -= br * .009
    V, N, F = f.mesh(d, 5000); b = f.sample(br, V); C = lerp(col(K["hat"]), col(K["trim"]), b) * (f.cavity(d, V, N, .014) * (1 + .15 * f.sample(n1, V)))[:, None]
    def hatskin(P): a = ss(.10, .16, P[:, 2]); q = ss(.11, .17, P[:, 1]); return np.tile([BI["head"], BI["hat1"], BI["hat2"], 0], (len(P), 1)), np.stack([1 - a, a * (1 - q), a * q, 0 * a], 1)
    with G.at(HT): G.add(V, N, cubeuv(V, N, TILE["felt"] * .7), C, F, "felt", *hatskin(V))
    g2 = Geo(); g2.ball(.015, tuple(np.array(pts[-1]) * [hw, 1, 1] + [0, 0, -.012]), 12, "brass", "#c8963c"); put(g2, "hat2", HT)
    # hair ------------------------------------------------------------------------
    c0, c1 = col(K["hair"][0]), col(K["hair"][1]); segs = 5; t = np.linspace(0, 1, segs + 1); L0, n, fr, up_ = dict(marnie=(.13, 420, -.030, .060), pip=(.055, 260, -.010, .060), tobias=(.075, 300, -.050, .050))[LOOK]
    P, Q = surf(HV, HN, HF, n, lambda p: ss(fr - .01, fr + .02, p[:, 1]) * (p[:, 2] < up_ + .02) * (p[:, 2] > -.045) * (np.abs(p[:, 0]) < .100 * hw), 40 + K["seed"]); Ln = L0 * r.uniform(.6, 1.1, n); cl = np.round(P[:, 1] * 40 + r.normal(0, .6, n)) * 1.7
    path = P[:, None] + Q[:, None] * (np.sin(np.minimum(t * 2.6, 1.57)) * (.020 if WHO != "tobias" else .034))[None, :, None] + np.stack([.007 * t * np.sin(t * 7 + cl[:, None]), .010 * t + .006 * t * np.sin(t * 6 + cl[:, None]), -Ln[:, None] * t ** 1.2], -1)
    with G.at(HT): strands(G, P, None, Q, Ln, r.uniform(.022, .034, n), segs, 0, 0, c0, c1, .2, soft=.6, path=path, skin=lambda P: rigid(len(P), "head"), long=True)
    n = 70; sd = np.where(r.random(n) < .5, -1, 1); u = r.random(n); P = np.stack([sd * (.018 + .046 * u) * hw, -.103 + .022 * u ** 1.6, .043 + .006 * np.sin(u * 3) + r.normal(0, .0015, n)], 1); D = norm(np.stack([sd * .9, -.25 + .3 * u, .25 - .4 * u], 1) + r.normal(0, .12, (n, 3)))
    with G.at(HT): strands(G, P, D, norm(np.stack([sd * .2, -np.ones(n), .4 + 0 * u], 1)), r.uniform(.013, .020, n) * (1.5 if WHO == "tobias" else 1), r.uniform(.009, .013, n), 3, .2, .15, c0, c1, .15, skin=lambda P: (np.stack([np.where(P[:, 0] > 0, BI["browL"], BI["browR"])] + [np.zeros(len(P), int)] * 3, 1), rigid(len(P), "head")[1]))
    if WHO == "tobias":   # mutton chops
        n = 220; P, Q = surf(HV, HN, HF, n, lambda p: ss(.055, .07, np.abs(p[:, 0])) * (p[:, 1] < .0) * (p[:, 1] > -.06) * (p[:, 2] < -.02) * (p[:, 2] > -.09), 77); path = P[:, None] + Q[:, None] * (np.sin(np.minimum(t * 2.6, 1.57)) * .022)[None, :, None] + np.stack([0 * t + 0 * P[:, :1], -.01 * t + 0 * P[:, :1], -.05 * t ** 1.2 + 0 * P[:, :1]], -1)
        with G.at(HT): strands(G, P, None, Q, .05, r.uniform(.018, .028, n), segs, 0, 0, c0, c1, .2, soft=.6, path=path, skin=lambda P: rigid(len(P), "head"), long=True)
    print(WHO, "tris", G.tris()); glb = GLB()
    if CHOIR: glb.mesh("choir", G); glb.save(os.path.join(ASSETS, "choir.glb"))
    if not CHOIR: sk = glb.skeleton(B); glb.mesh("elf_" + WHO, G, skin=sk); glb.save(os.path.join(ASSETS, f"elf_{WHO}.glb"))
if len(sys.argv) > 2:
    clear(); to_object(G)
    if WHO == "player": render(sys.argv[2], (-.9, -.7, .8), (-.27, 0, .60), 60, (900, 900), [((-.8, -1.2, 1.6), 14, "#ffd9b0", .5), ((-1, .8, 1.2), 14, "#7fa8ff", .4)], exposure=.4)
    else: render(sys.argv[2], (.9, -3.0, .95), (0, 0, .70), 62, (760, 1100), [((-1.2, -1.8, 2.2), 50, "#ffd9b0", .8), ((1.6, .8, 1.8), 50, "#7fa8ff", .6), ((1, -2, .9), 10, "#ffffff", 1)], exposure=.4); render(sys.argv[3], (.12, -.85, 1.10), (0, 0, 1.10), 55, (900, 1000), [((-.6, -1, 1.7), 9, "#ffd9b0", .4), ((.9, .3, 1.4), 12, "#7fa8ff", .3), ((.5, -1.2, 1.0), 2, "#ffffff", .5)], exposure=.4)
