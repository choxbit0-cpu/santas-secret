"""The Forgotten: the toymaker, or what the parts list left of him. No beard, no voice, no hands. He hangs by the back of
his nightshirt. Built with his toes just touching the ground. usage: forgotten.py [preview <prefix>]"""
import sys
from geo import *
from faces import *
from dread import *
HC, HS = np.array([0, -.085, 1.905]), 1.62; SH, EL, WR = np.array([.205, .01, 1.585]), np.array([.300, .03, 1.27]), np.array([.335, -.01, .97]); HK = np.array([0, .175, 2.02])
B = [("hips", None, (0, .03, 1.05)), ("spine", "hips", (0, .03, 1.20)), ("chest", "spine", (0, .02, 1.38)), ("neck", "chest", (0, .01, 1.66)), ("head", "neck", (0, -.02, 1.78)), ("jaw", "head", tuple(HC + np.array([0, .0, -.03]) * HS)), ("hook", "chest", tuple(HK)), ("gown1", "hips", (0, .02, .86)), ("gown2", "gown1", (0, .02, .56)), ("apron", "hips", (0, -.13, .98))]
for s, n in ((1, "L"), (-1, "R")):
    m = lambda p: (s * p[0], p[1], p[2]); B += [("eye" + n, "head", m(HC + np.array(EYE) * HS)), ("clav" + n, "chest", m((.05, .01, 1.58))), ("arm" + n, "clav" + n, m(SH)), ("fore" + n, "arm" + n, m(EL)), ("cuff" + n, "fore" + n, m(WR)), ("thigh" + n, "hips", m((.085, .02, 1.0))), ("shin" + n, "thigh" + n, m((.095, .02, .56))), ("foot" + n, "shin" + n, m((.10, .045, .16)))]
BI = {b[0]: i for i, b in enumerate(B)}; BP = {b[0]: np.array(b[2]) for b in B}; CH = dict(hips="spine", spine="chest", chest="neck", neck="head", gown1="gown2")
for n in "LR": CH.update({"clav" + n: "arm" + n, "arm" + n: "fore" + n, "fore" + n: "cuff" + n, "thigh" + n: "shin" + n, "shin" + n: "foot" + n})
def seg(P, a, b): ba = b - a; t = np.clip((P - a) @ ba / (ba @ ba + 1e-9), 0, 1); return np.linalg.norm(P - a - t[:, None] * ba, axis=1)
def weights(P, bones, p=4, rad={}, mod={}):
    w = np.zeros((len(P), len(bones)))
    for k, b in enumerate(bones):
        q = b.rstrip("LR"); e = BP[CH[b]] if b in CH else BP[b] + np.array([0, 0, -.25] if q in ("gown2", "cuff", "apron") else [0, -.02, -.13]); w[:, k] = (np.maximum(seg(P, BP[b], e) - rad.get(q, .05), 0) + .012) ** -p
        if b[-1] in "LR": w[:, k] *= ss(-.03, .03, P[:, 0] * (1 if b[-1] == "L" else -1))
        if q in mod: w[:, k] *= mod[q](P)
    i = np.argsort(-w, 1)[:, :4]; W = np.take_along_axis(w, i, 1); return np.array([BI[b] for b in bones])[i], W / W.sum(1, keepdims=True)
def rigid(n, b): J = np.zeros((n, 4), int); J[:, 0] = BI[b]; return J, np.tile([1., 0, 0, 0], (n, 1))
def put(g2, bone, M=np.eye(4)):
    a = g2.arrays()
    with G.at(M): [G.add(a[0], a[1], a[2], a[3], a[4][a[5] == i], m, *rigid(len(a[0]), bone)) for i, m in enumerate(g2.mats)]
G = Geo(); LIN, LIND, SKIN = "#6e6656", "#2c261e", ("#77705f", "#aaa28c")
# nightshirt ------------------------------------------------------------------------------
f = Field((-.50, -.34, .30), (.50, .34, 2.06), .0078, 11); X, Y, Z = f.X, f.Y, f.Z; AX = np.abs(X); th = np.arctan2(X, -Y); big, sm, tear = f.noise(.24, 2), f.noise(.06, 2), f.noise(.11, 3)
d = smin(f.ell((0, .02, 1.44), (.175, .115, .20)), f.ell((0, .02, 1.20), (.150, .115, .22)), .10); d = smin(d, f.cap((-.16, .012, 1.575), (.16, .012, 1.575), .066), .07)
rad = np.sqrt(X ** 2 + ((Y - .02) / .80) ** 2); sk = (rad - (.150 + .055 * ss(1.15, .45, Z)) - np.sin(th * 6 + big * 2.4) * .020 * ss(1.1, .6, Z) - np.sin(th * 11 + big * 4) * .007 * ss(1.1, .7, Z)) * .88; hemz = .44 + .20 * tear + .09 * np.sin(th * 4 + 1) + .05 * np.sin(th * 13)
sk = np.maximum(smax(sk, Z - 1.22, .06), hemz - Z); d = smin(d, sk, .06); d = np.maximum(d, -np.maximum(np.maximum(sk + .011, (rad - .155 - .05 * ss(1.1, .45, Z))), Z - 1.02))
up, tu = f.cap(SH, EL, .052, .044, AX, True); lo, tl = f.cap(EL, WR, .043, .058, AX, True); en, te = f.cap(WR, WR + [.012, .0, -.30], .066, .030, AX, True); en = np.maximum(en, np.abs(Y + .010 - .02 * np.sin(Z * 20)) - .020 - .030 * ss(.9, .0, te)); arm = smin(smin(up, lo, .02), en, .02); al = np.where(up < lo, tu, 1 + tl)
arm += .006 * np.sin(al * 26 + big * 3 + th) * np.exp(-((al - 1) / .5) ** 2) + .003 * np.sin(al * 14 + big * 5); arm = np.maximum(arm, -(Z - .70 - .03 * tear)); d = smin(d, arm, .045)
tent, tt = f.cap((0, .10, 1.52), tuple(HK), .105, .012, ret_t=True); d = smin(d, tent + .007 * np.sin(np.arctan2(X, Y - .13) * 9 + big * 3) * ss(1, .3, tt), .07)                       # the cloth is what holds him: drawn up to a point behind the neck
d = smax(d, -f.cap((0, -.045, 1.70), (0, -.02, 1.62), .085, .062), .02); d = d + big * .004 + sm * .0018
CL = ["chest", "spine", "hips", "gown1", "gown2", "hook"] + [b + n for b in ("clav", "arm", "fore", "cuff") for n in "LR"]
def cloth(P): return weights(P, CL, 3.5, dict(chest=.12, spine=.12, hips=.13, gown1=.16, gown2=.18, arm=.05, fore=.05, cuff=.05, clav=.03, hook=.02), dict(gown1=lambda P: ss(1.02, .85, P[:, 2]) * ss(.27, .24, np.abs(P[:, 0]) - .0 * P[:, 2]), gown2=lambda P: ss(.78, .60, P[:, 2]) * ss(.29, .25, np.abs(P[:, 0])), hips=lambda P: ss(.62, .8, P[:, 2]), hook=lambda P: ss(1.56, 1.80, P[:, 2]) * ss(.02, .08, P[:, 1]) * 3, arm=lambda P: ss(.12, .19, np.abs(P[:, 0])), cuff=lambda P: ss(1.02, .93, P[:, 2]) * ss(.22, .27, np.abs(P[:, 0]))))
V, N, F = f.mesh(d, 15000); big_ = f.sample(big, V); cv = f.cavity(d, V, N, .025); st = f.sample(tear, V) + .6 * f.sample(big, V); C = lerp(col(LIN), col(LIND), np.clip(ss(.1, 1.1, st) * .7 + ss(.85, .45, V[:, 2]) * .55, 0, 1)); C = lerp(C, col("#2e1512"), (ss(.80, .70, V[:, 2]) * ss(.24, .28, np.abs(V[:, 0]))) * .85); C = lerp(C, col("#24060a"), np.clip(ss(.13 + .05 * big_, .02, np.abs(V[:, 0] + .03 * np.sin(V[:, 2] * 9))) * ss(.62, 1.05, V[:, 2]) * ss(.02, -.03, V[:, 1]) * .92 * (.8 + .4 * f.sample(sm, V)), 0, 1)); C = C * (cv * (1 + .10 * f.sample(sm, V)))[:, None]   # old blood in the empty cuffs
G.add(V, N, cubeuv(V, N, TILE["felt"] * .8), C, F, "felt", *cloth(V))
for s, n in ((1, "L"), (-1, "R")): g2 = Geo(); z = .80; g2.tube([(s * (.343 + math.cos(a * 3) * .050), -.010 + math.sin(a * 3) * .034, z + a * .003) for a in np.linspace(0, 2 * math.pi, 50)], .0045, 5, "felt", "#7a6a4c"); put(g2, "cuff" + n)
# the apron of the trade --------------------------------------------------------------------
body = smin(f.ell((0, .02, 1.44), (.175, .115, .20)), f.ell((0, .02, 1.20), (.150, .115, .22)), .10); body = smin(body, sk, .06); ap = np.maximum(np.abs(body - .016) - .004, np.maximum(np.maximum(AX - .085 - .075 * ss(1.40, 1.20, Z), Y + .0), np.maximum(.66 + .012 * np.sin(X * 40) - Z, Z - 1.50))); V, N, F = f.mesh(ap, 4200); q = f.sample(sm, V)
C = lerp(col("#4a3222"), col("#22160f"), ss(-.2, 1, q + .5 * f.sample(big, V)))[:] * f.cavity(ap, V, N, .012)[:, None]; G.add(V, N, cubeuv(V, N, TILE["leather"]), C, F, "leather", *weights(V, ["chest", "spine", "hips", "apron"], 3, dict(chest=.12, spine=.12, hips=.13, apron=.12), dict(apron=lambda P: ss(1.02, .92, P[:, 2]), hips=lambda P: ss(.8, .95, P[:, 2]))))
g2 = Geo(); [g2.tube([(x, -.130, 1.02), (x + .004, -.142, 1.17)], .008, 8, "pine", "#a08050") for x in (-.060, -.030)]; g2.box((.022, .006, .10), (.030, -.140, 1.14), "steel", "#c0c4cc", .002); g2.box((.15, .012, .10), (-.01, -.130, 1.06), "leather", "#3a261a", .004); put(g2, "spine")
# legs and feet, toes pointed ------------------------------------------------------------------
f = Field((-.20, -.16, -.01), (.20, .16, .95), .0050, 3); X, Y, Z = f.X, f.Y, f.Z; AX = np.abs(X); n1, n2 = f.noise(.06, 2), f.noise(.018, 2); l = smin(f.cap((.085, .02, .95), (.095, .015, .56), .058, .036, AX), f.cap((.095, .015, .56), (.10, .045, .16), .033, .021, AX), .02); l = smin(l, f.ell((.096, .035, .42), (.032, .036, .11), None, AX), .03); l = smin(l, f.ell((.095, -.008, .56), (.026, .022, .036), None, AX), .02)
ft = smin(f.cap((.10, .050, .150), (.100, -.005, .055), .025, .028, AX), f.ell((.10, .070, .150), (.020, .022, .024), None, AX), .02); [ft := smin(ft, f.cap((.100 + x, -.006 + abs(x) * .3, .050), (.100 + x * 1.35, -.022 - L * .2, .050 - L), .0105, .0085, AX), .008) for x, L in ((-.024, .036), (-.010, .034), (.003, .031), (.015, .027), (.026, .022))]
l = smin(l, ft, .02) + n1 * .003 + n2 * .001; V, N, F = f.mesh(l, 9000); s1 = f.sample(n1, V); C = lerp(col(SKIN[0]), col(SKIN[1]), ss(-.6, .7, s1)); C = lerp(C, col("#4a3040"), np.clip(ss(.20, .02, V[:, 2]) * .85 + ss(.5, 1.1, f.sample(n2, V) + s1 * .4) * .3, 0, 1)) * f.cavity(l, V, N, .010)[:, None]          # the blood has gone to his feet
G.add(V, N, cubeuv(V, N, TILE["skin"]), C, F, "skin", *weights(V, [b + n for b in ("thigh", "shin", "foot") for n in "LR"], 5, dict(thigh=.04, shin=.03, foot=.025)))
# head ------------------------------------------------------------------------------------------
f = Field((-.118, -.150, -.300), (.118, .135, .150), .0024, 33); X, Y, Z = f.X, f.Y, f.Z; AX = np.abs(X); K = dict(gape=.128, wide=.0305, thin=.90, nose=.45, eye=(.031, .008), er=(.0235, .0255), long=.006, torn=1.)
h, m, sk, (n1, n2) = skull(f, **K); neck_ = f.cap((0, .030, -.05), (0, .050, -.285), .026, .030); neck_ = np.maximum(neck_, -(Z + .285)); [neck_ := smin(neck_, f.cap((x, .008, -.10), (x * .5, .026, -.28), .0045, .0045, AX), .010) for x in (.012, .028)]; h = np.minimum(h, neck_)      # the jaw came down past where a jaw stops, and stayed
V, N, F = f.mesh(h, 20000); C = paint(f, h, V, N, m, sk, (n1, n2), ("#8a8270", "#c2baa4"), 1., "#241820", "#4a3c4e"); s1 = f.sample(n1, V); raw = ss(.006, -.012, V[:, 2] + .035 - .9 * np.maximum(np.abs(V[:, 0]) - .030, 0) + .012 * s1) * ss(.03, -.01, V[:, 1]) * (V[:, 2] > -.27) * (f.sample(m, V) > 0); C = lerp(C, col("#4a1612") * (.7 + .5 * f.sample(n2, V))[:, None], np.clip(raw, 0, 1) * .80); HT = T(*HC) @ S(HS)     # where the beard was
wj = ss(-.085, -.150, V[:, 2]) * ss(.012, -.012, V[:, 1]); nk = ss(-.10, -.19, V[:, 2]) * ss(-.012, .012, V[:, 1]); J = np.zeros((len(V), 4), int); J[:, 0], J[:, 1], J[:, 2] = BI["head"], BI["jaw"], BI["neck"]; wj = wj * (1 - nk)
with G.at(HT): G.add(V, N, cubeuv(V, N, TILE["skin"]), C, F, "skin", J, np.stack([(1 - wj) * (1 - nk), wj, nk, 0 * wj], 1))
rr = np.random.default_rng(5)
for sx, n in ((1, "L"), (-1, "R")): g2 = Geo(); g2.ball(.0150, (sx * .031, -.056, .008), 16, "wet", "#030202", None, (1, 1, 1), 0); g2.ball(.0021, (sx * .031, -.0716, .009), 8, "glow", "#cfd8e8"); put(g2, "eye" + n, HT)       # nobody home, and one light left on in each
g2 = Geo(); teeth(g2, .027, -.055, 0, rr, 0, 9, 1.35, down=False, gap=.25, tone=("#8a7a58", "#5c4a32", "#a0906a")); put(g2, "head", HT); g2 = Geo(); teeth(g2, .025, 0, -.2005, rr, 0, 8, 1.25, y0=-.084, up=False, gap=.25, tone=("#8a7a58", "#5c4a32", "#a0906a")); put(g2, "jaw", HT)
g2 = Geo(); q = np.linspace(0, 2 * np.pi, 22, endpoint=False); g2.tube([(-.034 + math.cos(t) * .0265, -.106 + abs(math.cos(t)) * .002, .007 + math.sin(t) * .0245) for t in q], .0013, 6, "brass", "#6a5024", True); g2.tube([(-.0605, -.104, .009), (-.080, -.05, .012), (-.084, .012, .008)], .0011, 6, "brass", "#6a5024"); g2.tube([(-.008, -.106, .010), (.0, -.114, .013), (.011, -.110, .002), (.016, -.118, -.012)], .0012, 6, "brass", "#6a5024"); put(g2, "head", HT)       # half a pair of spectacles
for x, y, L in ((-.018, -.088, .10), (.006, -.092, .16), (.021, -.086, .07), (-.004, -.090, .05)): g2 = Geo(); g2.tube([(x, y, -.232), (x + .001, y - .002, -.232 - L * .5), (x, y, -.232 - L)], [.0022, .0011, .0020], 5, "wet", "#2a0605"); put(g2, "jaw", HT)
n = 300; a = rr.uniform(-.25, math.pi + .25, n); z = rr.uniform(-.02, .085, n); w_ = np.sqrt(np.maximum(1 - ((z - .03) / .085) ** 2, .08)); P = np.stack([np.cos(a) * .066 * w_, .020 + np.sin(a) * .090 * w_, z], 1); Q = norm((P - [0, .018, .025]) * [1, 1, .6]); t = np.linspace(0, 1, 8); Ln = rr.uniform(.16, .46, n); cl = np.round(a * 5) * 2.3
path = P[:, None] + Q[:, None] * (np.sin(np.minimum(t * 2.4, 1.57)) * .016)[None, :, None] + np.stack([.010 * t * np.sin(t * 5 + cl[:, None]), -.018 * t * (np.sin(a) < .25)[:, None] + 0 * Ln[:, None], -Ln[:, None] * t ** 1.1], -1)
with G.at(HT): strands(G, P, None, Q, Ln, rr.uniform(.005, .011, n), 7, 0, 0, "#3a372f", "#a09a88", .3, soft=.5, path=path, skin=lambda P: rigid(len(P), "head"), long=True)
# hook, chain and trolley: everything above stays upright ----------------------------------------
g2 = Geo(); a = np.linspace(-1.9, 1.6, 16); g2.tube([(0, HK[1] + math.cos(t) * .030, HK[2] + .012 + math.sin(t) * .034) for t in a] + [(0, HK[1], HK[2] + .11)], .008, 8, "iron", "#a09a90"); z = HK[2] + .12
while z < 2.86: k = int(round(z * 100)) % 2; g2.tube([(math.cos(t) * .012 * (1 - k) , HK[1] + math.cos(t) * .012 * k, z + math.sin(t) * .021) for t in np.linspace(0, 2 * math.pi, 10, endpoint=False)], .0038, 5, "iron", "#a09a90", True); z += .031
g2.box((.05, .16, .07), (0, HK[1], 2.89), "iron", "#8a8580", .008); [g2.cyl(.034, .018, (sx * .034, HK[1] + y, 2.955), 14, "steel", "#ffffff", Ry(math.pi / 2)) for sx in (-1, 1) for y in (-.05, .05)]; put(g2, "hook")
print("tris", G.tris()); glb = GLB(); sk_ = glb.skeleton(B); glb.mesh("forgotten", G, skin=sk_); glb.save(os.path.join(ASSETS, "forgotten.glb"))
if len(sys.argv) > 1 and sys.argv[1] == "preview":
    clear(); to_object(G); LI = [((-1.6, -2.4, 2.8), 60, "#ffd9b0", .6), ((1.8, .8, 2.2), 60, "#7fa8ff", .6), ((1.5, -2.5, .8), 10, "#ffffff", 1)]
    render(sys.argv[2] + "a.png", (1.2, -4.2, 1.45), (0, 0, 1.40), 42, (600, 900), LI, exposure=.3); render(sys.argv[2] + "b.png", (-2.6, 3.0, 1.6), (0, 0, 1.4), 42, (600, 900), [((1.6, 2.4, 2.8), 60, "#ffd9b0", .6), ((-1.8, 1.8, 1.2), 30, "#7fa8ff", .6)], exposure=.3); render(sys.argv[2] + "c.png", (.14, -1.00, 1.86), (0, -.03, 1.88), 60, (700, 900), [((-.7, -1.1, 2.4), 9, "#ffd9b0", .3), ((.9, -.1, 2.1), 9, "#7fa8ff", .3)], exposure=.3)
