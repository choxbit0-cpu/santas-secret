"""The Prototype, Drawing no. 1. Seven foot one of oak, half a plaster face and whatever it could find for hands.
Rigid parts with their origins on their pivots, like the Nutcracker. usage: prototype.py [preview <prefix>]"""
import sys
from geo import *
from toys import *
from faces import *
from dread import *
from faces import ss, lerp, EYE, oldface
D = {}; r = np.random.default_rng(1892); OAK, OAKD, IRON, FELT = "#54402c", "#2a1c13", "#5a5550", "#260708"
PIV = dict(pelvis=(0, 0, 1.02), torso=(0, 0, 1.10), neck=(0, .01, 1.70), head=(0, -.01, 1.80), jaw=(0, .005, 1.862), key=(0, .16, 1.40), **{k + n: (s * x, y, z) for k, s in (("L", 1), ("R", -1)) for n, x, y, z in (("_arm", .270, 0, 1.600), ("_fore", .300, .01, 1.150), ("_hand", .310, -.01, .680), ("_thigh", .125, 0, .980), ("_shin", .135, -.01, .530), ("_foot", .135, .015, .095))})
def part(n): D[n] = Geo(); p = PIV[n]; D[n].at(T(-p[0], -p[1], -p[2])); return D[n]
def limb(g, a, b, r0, r1, c=OAK, knots=(.12, .88)):
    """A turned spindle between two joints: beads near the ends, a belly in the middle, hand-cut flats."""
    r0, r1 = r0 * .74, r1 * .70; a, b = np.array(a, float), np.array(b, float); t = np.linspace(0, 1, 22); w = r0 + (r1 - r0) * t + .005 * np.sin(t * pi) + sum(.010 * np.exp(-((t - k) / .025) ** 2) for k in knots) - sum(.008 * np.exp(-((t - k - .05) / .02) ** 2) for k in knots)
    g.tube(a + (b - a) * t[:, None], w, 12, "pine", c, cols=["#8a6a4a" if min(abs(x - k) for k in knots) < .05 else "#ffffff" for x in t], var=.1)
def strap(g, p, rot, L=.16): g.box((.030, .006, L), p, "iron", IRON, .002, rot); [g.ball(.008, (np.array([*p, 1]) + rot @ np.array([0, -.004, z, 0]))[:3], 8, "iron", IRON) for z in (-L * .36, 0, L * .36)]
def tacks(g, P, s=.006): [g.ball(s * r.uniform(.8, 1.2), p, 6, "brass" if r.random() < .3 else "iron", "#a8803c" if r.random() < .3 else IRON) for p in P]
# pelvis and legs --------------------------------------------------------------------
g = part("pelvis"); g.box((.30, .17, .13), (0, 0, 1.03), "timber", OAK, .02); g.cyl(.060, .33, (0, 0, .985), 16, "timber", OAKD, Ry(pi / 2)); [strap(g, (s * .09, -.088, 1.03), Rz(0), .11) for s in (-1, 1)]; g.cyl(.050, .10, (0, 0, 1.10), 14, "iron", IRON)
for k, s in (("L", 1), ("R", -1)):
    g = part(k + "_thigh"); limb(g, (s * .125, 0, .97), (s * .135, -.01, .56), .046, .038); g.ball(.056, (s * .125, 0, .98), 14, "iron", IRON); g.cyl(.044, .085, (s * .135, -.01, .53), 14, "iron", IRON, Ry(pi / 2)); strap(g, (s * .130, -.052, .64), Rx(-.02), .15)
    g = part(k + "_shin"); limb(g, (s * .135, -.01, .50), (s * .135, .015, .12), .038, .028, "#5e4630" if s > 0 else OAK); strap(g, (s * .135, -.050, .42), Rx(-.06), .14); g.ball(.034, (s * .135, .015, .095), 12, "iron", IRON)
    if s < 0: [g.box((.022, .11, .020), (s * .135, .0, z), "pine", "#c8a878", .002, Rz(r.uniform(-.3, .3))) for z in (.27, .31)]; g.tube([(s * .135 + math.cos(a) * .043, math.sin(a) * .043 + .002, .24 + a * .0075) for a in np.linspace(0, 30, 90)], .0035, 5, "felt", "#8a7a5c")   # a splint, tied on by something without fingers
    g = part(k + "_foot"); g.poly([(-.10, 0), (.21, 0), (.225, .025), (.17, .055), (.06, .085), (-.02, .095), (-.09, .085), (-.11, .04)], .085, (s * .135, 0, 0), "timber", OAK if s > 0 else "#4e3622", Rz(-pi / 2), .012); g.box((.075, .30, .012), (s * .135, -.05, .006), "iron", IRON, .003)
# torso: barrel ribs round a mainspring, half upholstered -------------------------------
g = part("torso"); t = np.linspace(0, 1, 30); g.tube(np.stack([0 * t, .050 + .02 * np.sin(t * 3), 1.10 + t * .60], 1), .034 + .008 * np.abs(np.sin(t * pi * 7)), 12, "timber", OAKD, var=.1)
RB = [(1.17, .165, .120), (1.26, .195, .140), (1.35, .222, .152), (1.44, .238, .156), (1.53, .235, .148), (1.61, .200, .125)]; hoops = []
for z, a, b in RB:
    q = np.linspace(-pi * .90, pi * .90, 34) - pi / 2; P = np.stack([np.cos(q) * a, np.sin(q) * b, z + .018 * np.sin(q) + r.normal(0, .001, 34)], 1); g.cloth(lambda u, v, a=a, b=b, z=z: (np.cos((u - .5) * pi * 1.8 - pi / 2) * (a + .004 * np.sin(v * pi)), np.sin((u - .5) * pi * 1.8 - pi / 2) * b, z + .018 * np.sin((u - .5) * pi * 1.8 - pi / 2) + (v - .5) * .034), 40, 4, "pine", OAK, .012, .15); tacks(g, [(x * a, -b * math.sqrt(1 - x * x) - .008, z - .018 * math.sqrt(1 - x * x)) for x in (-.05, .05)], .007)
g.box((.034, .016, .47), (0, -.163, 1.385), "timber", OAKD, .005, Rx(-.04)); limb(g, (-.27, .01, 1.63), (.27, .01, 1.63), .040, .040, OAK, (.1, .5, .9)); [g.cyl(.052, .05, (s * .245, 0, 1.60), 14, "iron", IRON, Ry(pi / 2)) for s in (-1, 1)]
sp = np.linspace(0, 1, 150); g.tube([(math.cos(x * 44) * (.018 + .088 * x), -.030 + .006 * math.sin(x * 9), 1.36 + math.sin(x * 44) * (.018 + .088 * x)) for x in sp], .0055, 5, "steel", "#c8ccd4"); g.cyl(.118, .05, (0, -.030, 1.36), 24, "brass", "#8a6a34", Rx(pi / 2)) if 0 else g.lathe([(.112, -.02), (.122, -.02), (.122, .02), (.112, .02)], 28, (0, -.030, 1.36), "brass", "#a07a38", Rx(pi / 2)); g.cyl(.013, .30, (0, .03, 1.36), 10, "iron", IRON, Rx(pi / 2)); g.cyl(.045, .03, (0, .125, 1.40), 16, "brass", "#a07a38", Rx(pi / 2))
f = Field((-.36, -.26, 1.06), (.36, .24, 1.74), .0065, 7); X, Y, Z = f.X, f.Y, f.Z; big, sm = f.noise(.13, 3), f.noise(.035, 2); aa = np.interp(Z, [x[0] for x in RB], [x[1] for x in RB]); bb = np.interp(Z, [x[0] for x in RB], [x[2] for x in RB]); el = (np.sqrt((X / (aa + .018)) ** 2 + (Y / (bb + .018)) ** 2) - 1) * bb
ragged = .015 - X + .060 * big + .02 * np.sin(Z * 40) * big; coat = np.maximum(np.maximum(np.abs(el + big * .006 + .004 * np.sin(Z * 60 + X * 30)) - .0045, ragged), np.maximum(Z - 1.655 - big * .01, 1.125 + .05 * big + .08 * ss(.10, .0, X) - Z)); V, N, F = f.mesh(coat, 9000); C = col(FELT) * (f.cavity(coat, V, N, .015) * (1 - .35 * ss(.1, 1, f.sample(big, V))) * (1 + .15 * f.sample(sm, V)))[:, None]; g.add(V, N, cubeuv(V, N, TILE["felt"]), C, F, "felt")   # red felt, left half only
tacks(g, [(.03 + .012 * math.sin(z * 50), -np.interp(z, [x[0] for x in RB], [x[2] for x in RB]) - .021, z) for z in np.linspace(1.18, 1.62, 13)]); [g.ball(.019, (.004, -np.interp(z, [x[0] for x in RB], [x[2] for x in RB]) - .030, z), 12, "brass", "#a8803c", None, (1, .5, 1)) for z in (1.27, 1.45)]
g.text("No. 1", .075, .004, (-.105, -.128, 1.61), "black", "#120a08", Rz(-.52), font="georgiab.ttf")                                                      # chalked on the collar rib
# arms it has taken off other toys, folded up behind it like something waiting to hatch
for s, z0, L1, L2, sw in ((1, 1.52, .34, .40, .55), (-1, 1.55, .38, .36, .42), (1, 1.33, .30, .34, .20), (-1, 1.30, .28, .38, .08)):
    a = np.array([s * .13, .13, z0]); b = a + np.array([s * (.62 + .2 * sw), .42, .55 * sw + .15]) * L1; c = b + np.array([s * .42, -.62, -.62 + .3 * sw]) * L2; limb(g, a, b, .022, .017, "#7a5a42"); limb(g, b, c, .016, .012, "#c0a890" if s > 0 else "#5a3e2a"); g.ball(.022, tuple(b), 10, "iron", IRON); g.ball(.024, tuple(a), 10, "iron", IRON); d0 = norm(c - b)
    for q in np.linspace(-.5, .5, 4): e = c + (d0 + np.array([q * .7, .0, -.25])) * .055; g.tube([c, e, e + (d0 + np.array([q * .3, -.5, -.6])) * .050], [.008, .0065, .0025], 6, "paint", "#c4b49c", cols=["#ffffff", "#c09a88", "#4a1410"])
for i, (x, z, L) in enumerate(((-.09, 1.24, .20), (-.05, 1.17, .26), (-.12, 1.33, .15), (.0, 1.16, .17))): g.tube([(x, -.10, z), (x + .01, -.125, z - L * .5), (x - .006, -.115, z - L)], [.0050, .0042, .0062], 6, "wet", "#3a0a08")   # and it is not all springs in there
g.ball(.062, (-.055, -.02, 1.47), 14, "wet", "#4a0e0c", None, (.9, .8, 1.25), .3); [g.tube([(-.055, -.05, 1.50), (-.055 + math.cos(q) * .09, -.06, 1.50 + math.sin(q) * .09), (-.055 + math.cos(q) * .16, -.03, 1.50 + math.sin(q) * .13)], [.011, .007, .004], 6, "wet", "#2e0807") for q in (.4, 2.2, 3.6, 5.2)]
# neck, head -------------------------------------------------------------------------------
g = part("neck"); q = np.linspace(0, 1, 60); g.tube([(math.cos(x * 26) * .044, .01 + math.sin(x * 26) * .044, 1.66 + x * .16) for x in q], .0065, 6, "steel", "#c8ccd4"); limb(g, (0, .01, 1.64), (0, .0, 1.82), .022, .022, OAKD, (.5,))
HC, HS = np.array([0, -.045, 1.965]), 1.62; HT = T(*HC) @ S(HS); g = part("head"); f = Field((-.118, -.155, -.255), (.118, .135, .150), .0024, 21); X, Y, Z = f.X, f.Y, f.Z
K = dict(gape=.105, wide=.036, thin=.94, nose=0., eye=(.031, .008), er=(.024, .025), grin=.25); h, m, sk, (n1, n2) = skull(f, **K); fib = np.sin((X * .55 + Z) * 420 + 30 * n1) * .0007 * (Y < .02); h = h + fib                             # what the plaster was put on to hide
V, N, F = f.mesh(h, 17000); C = paint(f, h, V, N, m, sk, (n1, n2), ("#4a1a14", "#8a4a38"), .9, "#120404", "#2a0806"); wetm = f.sample(fib, V) > .0002; C = np.where(wetm[:, None], C * 1.35, C * .8)
with g.at(HT):
    g.add(V, N, cubeuv(V, N, .3), C, F, "wet"); teeth(g, .034, -.0555, -.0715 - .105, r, .25, 12, 1.55, gap=.04, tone=("#c8b88e", "#9a845a", "#e0d4ae")); g.ball(.032, (0, -.010, -.125), 14, "black", "#010000", None, (1, .5, 1.9), 0)
    stare(g, (.031, .008), ("#5a4a20", "#c8a84a"), "#d8c8b0", 1.12, .10, -.004)                                                                    # its own eye
# the face the toymaker gave it: jolly, plaster, and only half still on
o, _ = oldface(f, .05, n1, None, 1.); o = smin(o, h - .006, .02); mask = np.maximum(o - .004, -(o + .0045)); mask = np.maximum(mask, np.maximum(X - .012 + .040 * n1 + .012 * np.sin(Z * 75) + .16 * np.maximum(-.02 - Z, 0), Y - .035 - .03 * n1)); mask = np.maximum(mask, -(Z + .088 + .020 * n1)); mask = np.maximum(mask, -(f.ell((-.031, -.10, .008), (.0165, .05, .0125)) + .002 * n1))
for p, q in (((-.050, -.09, .10), (-.034, -.11, .024)), ((-.045, -.10, -.004), (-.062, -.06, -.06)), ((-.02, -.12, -.03), (-.045, -.08, -.085)), ((-.034, -.11, .06), (-.09, -.02, .05))): mask = np.maximum(mask, -f.cap(np.array(p), np.array(q), .0024, .0012))
V, N, F = f.mesh(mask, 12000); cv = f.cavity(o, V, N, .008) ** 1.3; dirt = ss(-.2, .9, f.sample(n1, V) + .5 * f.sample(n2, V)); C = lerp(col("#e2d8c4"), col("#8c7a60"), dirt * .5) * cv[:, None]; blush = np.exp(-((V - [-.052, -.078, -.022]) ** 2).sum(1) / .0005); C = lerp(C, col("#b0342a"), blush * .75); smile = np.exp(-((V[:, 2] + .066 - 11 * V[:, 0] ** 2) / .0040) ** 2) * (V[:, 0] > -.050); C = lerp(C, col("#7a120e"), smile * .9); brow = np.exp(-((V[:, 2] - .036 + 3 * (V[:, 0] + .034) ** 2) / .0045) ** 2) * (V[:, 0] < -.012) * (V[:, 0] > -.062); C = lerp(C, col("#3a322a"), brow * .8)
tear = np.exp(-((V[:, 0] + .031 + .002 * np.sin(V[:, 2] * 120)) / .0040) ** 2) * ss(.004, -.006, V[:, 2]); C = lerp(C, col("#3a0605"), tear * .92); inner = f.sample(o, V) < 0; C = np.where(inner[:, None], C * .35, C)
with g.at(HT):
    g.add(V, N, cubeuv(V, N, .3), C, F, "paint"); pit(g, (-.031, .008), .9, deep=-.006); [g.tube([(-.012 + .004 * i, -.104 + .004 * i, .070 - .034 * i), (.004 + .004 * i, -.103 + .003 * i, .066 - .034 * i)], .0016, 5, "iron", IRON) for i in range(2)]                                                                                       # wired on
    tacks(g, [(-.085, -.02, .02), (-.082, -.01, -.03), (-.055, -.058, .075)], .0042)
rr = np.random.default_rng(9); n_ = 330; a = rr.uniform(-.35, pi + .35, n_); z = rr.uniform(-.03, .075, n_); P = np.stack([np.cos(a) * .070, .020 + np.sin(a) * .088, z], 1); Q = norm((P - [0, .018, .02]) * [1, 1, .3]); t = np.linspace(0, 1, 7); Ln = rr.uniform(.10, .30, n_); cl = np.round(a * 5) * 2.1; path = P[:, None] + Q[:, None] * (np.sin(np.minimum(t * 2.4, 1.57)) * .020)[None, :, None] + np.stack([.014 * t * np.sin(t * 5 + cl[:, None]), .012 * t + 0 * Ln[:, None], -Ln[:, None] * t ** 1.1], -1)
with g.at(HT): strands(g, P, None, Q, Ln, rr.uniform(.006, .013, n_), 6, 0, 0, "#6a6254", "#c8c0ac", .25, soft=.5, path=path, long=True)                       # what is left of a wig
g = part("jaw")
with g.at(HT): g.tube([(0, -.020, -.150), (0, -.060, -.140), (.004, -.098, -.150), (.007, -.112, -.190), (.004, -.108, -.235)], [.012, .013, .012, .009, .003], 10, "wet", "#5a1210"); [g.tube([(x, -.078, -.176), (x * 1.1, -.086, -.20 - q)], [.0022, .0008], 5, "wet", "#3a0605") for x, q in ((-.022, .05), (.013, .08), (.028, .03))]
# key ---------------------------------------------------------------------------------------
g = part("key"); g.cyl(.015, .16, (0, .22, 1.40), 12, "brass", "#b88c40", Rx(pi / 2)); [g.tube([(s * .070 + math.cos(a) * .060, .295, 1.40 + math.sin(a) * .045) for a in np.linspace(0, 2 * pi, 22, endpoint=False)], .012, 8, "brass", "#b88c40", True) for s in (-1, 1)]
# arms ----------------------------------------------------------------------------------------
for k, s in (("L", 1), ("R", -1)):
    g = part(k + "_arm"); g.ball(.056, (s * .270, 0, 1.600), 14, "iron", IRON); limb(g, (s * .272, 0, 1.57), (s * .300, .01, 1.18), .042, .034); g.cyl(.040, .075, (s * .300, .01, 1.15), 14, "iron", IRON, Ry(pi / 2)); strap(g, (s * .290, -.030, 1.26), Ry(s * .06) @ Rx(-.02), .15)
    if s > 0:
        f = Field((.20, -.10, 1.24), (.38, .10, 1.68), .006, 3); big = f.noise(.09, 2); sl = np.abs(f.cap((.268, 0, 1.63), (.296, .01, 1.30), .074, .060) + .005 * np.sin(f.Z * 70 + big * 4)) - .004; sl = np.maximum(sl, 1.30 + .05 * big - f.Z); V, N, F = f.mesh(sl, 3200); g.add(V, N, cubeuv(V, N, TILE["felt"]), col(FELT) * (f.cavity(sl, V, N, .012) * (1 - .3 * ss(0, 1, f.sample(big, V))))[:, None], F, "felt")
    g = part(k + "_fore"); limb(g, (s * .300, .01, 1.12), (s * .310, -.01, .71), .035, .026, "#5e4630" if s < 0 else OAK); g.ball(.031, (s * .310, -.01, .680), 12, "iron", IRON)
g = part("L_hand"); f = Field((.20, -.10, .36), (.42, .09, .70), .0045, 4); big = f.noise(.06, 2); m = f.ell((.310, -.012, .555), (.034, .062, .095)); m = smin(m, f.cap((.310, -.050, .600), (.300, -.082, .530), .022, .020), .02); m = smin(m, f.cap((.310, -.010, .68), (.310, -.010, .62), .030, .036), .02) + big * .003; V, N, F = f.mesh(m, 3000); ch = ss(.1, .7, f.sample(big, V)); g.add(V, N, cubeuv(V, N, TILE["pine"]), lerp(col("#7c1a16"), col("#b08a5c"), ch) * f.cavity(m, V, N, .012)[:, None], F, "pine"); g.lathe([(.036, 0), (.046, .008), (.046, .030), (.036, .038)], 18, (.310, -.010, .640), "paint", "#cfc4ae")   # the mitten off a shop sign
g = part("R_hand"); g.cyl(.036, .06, (-.310, -.010, .640), 14, "timber", OAKD)
for i, (a, L) in enumerate(((-.62, .17), (-.30, .235), (.0, .26), (.30, .22), (.70, .14))):                                                              # five dolls' hands for fingers
    b = np.array([-.310, -.010 + math.sin(a) * .032, .615]); d = np.array([.10 * (i % 2) - .03, math.sin(a) * .75, -math.cos(a)]); d /= np.linalg.norm(d); e = b + d * L; g.tube([b, b + d * L * .5, e], [.0075, .006, .006], 8, "iron", IRON); ry = Rz(r.uniform(-1, 1)); c = ["#d8a888", "#cfc4ae", "#d8a888", "#1a1412", "#c8b090"][i]
    M = T(*e) @ np.block([[np.stack([np.cross([1, 0, 0], d), [1, 0, 0], -d], 1), np.zeros((3, 1))], [np.zeros((1, 3)), 1]]); 
    with g.at(M): g.lathe([(.009, .012), (.013, .008), (.013, -.004), (.010, -.008)], 12, (0, 0, 0), "felt", "#8a2018" if i % 2 else "#34583a"); g.ball(.0135, (0, 0, -.020), 10, "paint", c, None, (.7, 1, 1.1)); [g.tube([(0, y, -.028), (.003, y * 1.35, -.046), (.007, y * 1.5, -.058)], [.0042, .0038, .0032], 6, "paint", c) for y in (-.0085, -.003, .003, .0085)]; g.tube([(0, .010, -.014), (.002, .019, -.026), (.004, .021, -.036)], [.0042, .0040, .0034], 6, "paint", c)
# what it has been doing with those hands -----------------------------------------------------------
def stain(n, reach, amount, seed):
    """Darkens and reddens the vertices for which reach(V) is high, broken up so it looks soaked in rather than painted."""
    g = D[n]
    for i, (V, C) in enumerate(zip(g.V, g.C)):
        V = np.asarray(V, float); q = np.sin(V[:, 0] * 71 + seed) * np.sin(V[:, 1] * 63 + seed * 2) + .6 * np.sin(V[:, 2] * 97 + V[:, 0] * 40 + seed * 3); w = np.clip(reach(V) + .30 * q, 0, 1) * amount; C = np.array(C, float); C[:, :3] = lerp(C[:, :3], col("#4a0705") * (.7 + .3 * (q[:, None] > 0)), w); g.C[i] = C
stain("R_hand", lambda V: ss(-.03, -.13, V[:, 2]) * 1.1, .92, 1); stain("L_hand", lambda V: ss(-.06, -.24, V[:, 2]), .85, 4); stain("R_fore", lambda V: ss(-.20, -.46, V[:, 2]) * .8, .8, 7); stain("jaw", lambda V: np.full(len(V), .62), .85, 2)
json.dump({k: [round(float(x), 4) for x in v] for k, v in PIV.items()}, open(os.path.join(ASSETS, "prototype.json"), "w")); glb = GLB(); [glb.mesh(n, g) for n, g in D.items()]; glb.save(os.path.join(ASSETS, "prototype.glb")); print({n: g.tris() for n, g in D.items()}, sum(g.tris() for g in D.values()))
if len(sys.argv) > 1 and sys.argv[1] == "preview":
    clear()
    for n, g in D.items(): o = to_object(g, n); o.location = PIV[n]
    LI = [((-1.6, -2.4, 2.8), 60, "#ffd9b0", .6), ((1.8, .8, 2.2), 60, "#7fa8ff", .6), ((1.5, -2.5, .8), 10, "#ffffff", 1)]; LB = [((1.6, 2.4, 2.8), 60, "#ffd9b0", .6), ((-1.8, 1.8, 1.2), 30, "#7fa8ff", .6)]
    render(sys.argv[2] + "a.png", (1.2, -3.8, 1.35), (0, 0, 1.08), 42, (600, 900), LI, exposure=.3); render(sys.argv[2] + "b.png", (-1.5, 3.6, 1.6), (0, 0, 1.1), 42, (600, 900), LB, exposure=.3); render(sys.argv[2] + "c.png", (-.16, -1.05, 1.86), (0, -.03, 1.90), 60, (700, 900), [((-.7, -1.1, 2.4), 9, "#ffd9b0", .3), ((.9, -.1, 2.1), 9, "#7fa8ff", .3)], exposure=.3)
