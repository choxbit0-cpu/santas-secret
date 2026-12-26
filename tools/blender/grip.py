"""The hand that holds the torch, modelled already closed round the barrel so nothing has to bend. usage: grip.py [preview.png]
x right, y the way the torch points, z up. The origin is the middle of the barrel, .045 from its tail (at scale .92)."""
import sys, math, numpy as np
from geo import *
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def lerp(a, b, t): t = np.asarray(t)[..., None]; return np.asarray(a) * (1 - t) + np.asarray(b) * t
# a right hand, the way anybody holds a torch: back of it outwards, thumb along the top, fingers underneath. Modelled upside down and turned over on the way out.
G = Geo(); G.at(S(1, 1, -1)); A = np.array
W = A([.046, -.046, .004]); D = A([.30, -.78, .55]); D = D / np.linalg.norm(D); BR = .0176
pol = lambda r, a, y: A([r * math.cos(math.radians(a)), y, r * math.sin(math.radians(a))])
# four fingers under it and up the far side, each a little different: index loose, little finger tight
FN = [[pol(.0365, 40 + o, y), pol(.0345, 102 + o, y + .002), pol(.0282, 160 + o * 1.3, y + .003 + t), pol(.0262, 214 + o * 1.8, y + .003 + t * 2)] for y, o, t in ((.0300, -7, .001), (.0100, 0, 0), (-.0098, 3, -.0005), (-.0275, 9, .0005))]
RF = (.0095, .0098, .0094, .0084)
TH = [A([.026, -.012, -.034]), A([.010, .030, -.034]), A([-.0150, .0500, -.0235]), A([-.0285, .0590, -.0045])]
f = Field((-.055, -.085, -.085), (.075, .085, .060), .00135, 11); fine = f.noise(.010, 2); big = f.noise(.03, 2)
h = f.cap(W - D * .012, W + D * .075, .0205, .0225)                                                       # wrist
for i, js in enumerate(FN):                                                                              # back of the hand
    b = W + A([0, .013 - i * .0085, .006 - i * .001]); h = smin(h, f.cap(js[0], b, .0112 - .0006 * i, .0135), .012)
h = smin(h, f.ell((.030, -.004, -.012), (.013, .034, .024)), .012); h = smin(h, f.cap(W + A([-.006, .010, .002]), TH[1], .0150, .0125), .014)      # palm, ball of the thumb
nails = None
def nail(js, r, out):
    global nails
    ax = norm(js[3] - js[2]); o = norm(out - ax * (out @ ax)); s = np.cross(ax, o); c = js[3] + o * r * .70 - ax * .0005; R_ = np.stack([s, ax, o], 1)
    q = f.ell(c, (r * .66, r * .86, r * .30), R_) if False else None; X = (np.stack([f.X, f.Y, f.Z], -1) - c) @ R_; q = (np.sqrt((X[..., 0] / (r * .68)) ** 2 + (X[..., 1] / (r * .92)) ** 2 + (X[..., 2] / (r * .34)) ** 2) - 1) * r * .34
    nails = q if nails is None else np.minimum(nails, q)
for i, js in enumerate(FN):
    r = RF[i]; m = None
    for q in range(3):
        d2, t = f.cap(js[q], js[q + 1], r * (1.03, .98, .93)[q], r * (.98, .93, .82)[q], ret_t=True); m = d2 if m is None else smin(m, d2, .0035)
    for q in (1, 2): o = norm(js[q] * A([1, 0, 1])); m = smin(m, f.ell(js[q] + o * .0006, (r * .965,) * 3), .004)                   # the joints, just enough of them
    h = smin(h, m, .0032); nail(js, r * .82, norm(js[3] * A([1, 0, 1])))
m = None
for q in range(3): d2 = f.cap(TH[q], TH[q + 1], (.0135, .0112, .0100)[q], (.0112, .0100, .0092)[q]); m = d2 if m is None else smin(m, d2, .005)
m = smin(m, f.ell(TH[3] + norm(TH[3] - TH[2]) * .001, (.0096, .0096, .0096)), .003); h = smin(h, m, .008); nail(TH, .0100, A([-.8, .2, .55]))
h = smin(h, f.cap(FN[0][0] + A([.002, .002, -.006]), TH[1] + A([.012, -.004, .004]), .0085, .010), .012)  # the web between them
for i in range(4): h = h - .0006 * np.exp(-((f.X - FN[i][0][0] - .004) ** 2 + (f.Y - FN[i][0][1]) ** 2 + (f.Z - FN[i][0][2] - .004) ** 2) / .0065 ** 2)                              # knuckles
h = h + fine * .00035 + big * .0005; h = np.maximum(h, (BR - .0012) - np.sqrt(f.X ** 2 + f.Z ** 2))
S0, S1 = col("#d39a7e"), col("#e2ae92"); J = np.concatenate([np.stack(js[:3] + [js[3]]) for js in FN] + [np.stack(TH[1:])])
for d_, tn, isn in ((h, 8000, 0), (nails, 700, 1)):
    V, N, F = f.mesh(d_, tn); s1 = f.sample(fine, V); C = lerp(S0, S1, ss(-.6, .8, s1)); near = np.min(np.linalg.norm(V[:, None] - J[None], axis=2), 1); C = lerp(C, col("#b8604c"), ss(.013, .008, near) * .34); C = C * np.clip(f.cavity(h, V, N, .0045), .35, 1.1)[:, None]
    if isn: C = lerp(C, col("#e8c0a8"), .5)
    else: C = lerp(C, col("#6a3a30"), np.clip(ss(.9, .55, f.cavity(h, V, N, .0025)), 0, 1) * .35)
    G.add(V, N, cubeuv(V, N, TILE["skin"]), C, F, "skin")
# sleeve and its cuff: heavy felt, a rolled fleece edge, folds that run round
f = Field((-.03, -.37, -.08), (.23, .02, .25), .0030, 5); big, small = f.noise(.05, 2), f.noise(.012, 2); a, b = W + D * .040, W + D * .30; d, t = f.cap(a, b, .0335, .052, ret_t=True); P = np.stack([f.X, f.Y, f.Z], -1) - a; al = P @ D
d = np.maximum(d, -al) - .0022 * np.sin(al * 210 + big * 4) * ss(.03, .07, al) + big * .0022; hol = f.cap(W, W + D * .062, .0265, .0275); u = norm(np.cross(D, A([0, 0, 1.]))); v = np.cross(D, u); rr = np.sqrt((P @ u) ** 2 + (P @ v) ** 2)
cf = np.sqrt((rr - .0320) ** 2 + ((al - .010) * .62) ** 2) - .0118 + small * .0022 + big * .001; d = np.maximum(smin(d, cf, .003), -hol); V, N, F = f.mesh(d, 3600); tr = ss(.0035, .0005, f.sample(cf, V)); C = lerp(col("#34583a"), col("#eadfc8"), tr) * (f.cavity(d, V, N, .009) * (1 + .16 * f.sample(small, V)))[:, None]; C = lerp(C, col("#050403"), ss(.004, -.001, f.sample(hol, V)) * .8)
G.add(V, N, cubeuv(V, N, TILE["felt"] * .7), C, F, "felt")
print("grip tris", G.tris()); glb = GLB(); glb.mesh("player_grip", G); glb.save(os.path.join(ASSETS, "player_grip.glb"))
if len(sys.argv) > 1:
    G.lathe([(0, 0), (.017, 0), (.019, .01), (.019, .115), (.024, .130), (.034, .150), (.036, .172), (.032, .174), (.028, .160), (0, .155)], 32, (0, -.045, 0), "brass", "#8a6a3c", Rx(-math.pi / 2) @ S(.92)); clear(); to_object(G)
    L = [((-.35, -.35, .45), 1.6, "#ffd9b0", .15), ((.4, .1, .3), .8, "#7fa8ff", .15), ((-.3, .4, .1), .4, "#ffffff", .1)]
    render(sys.argv[1], (-.20, -.36, .20), (.02, 0, -.02), 60, (900, 900), L, exposure=.4); render(sys.argv[2], (-.32, .12, .05), (0, .0, -.01), 70, (900, 900), L, exposure=.4)
