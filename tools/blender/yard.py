"""Shift 5 area: the yard in a blizzard, the gate, and the road that does not go anywhere.
usage: yard.py build | preview <prefix> <views> | bake <res> <spp>     then: pack.py 96 yard
Its own navigation grid, larger than the indoor areas (LAY.grid). Walkable ground is z = 0; anything that stops you is a drift, a fence or a building."""
import sys
from kit import *
import bakery
W = Area("yard", lanterns=[], ropes=[], snowmen=[], lockers=[]); A, P, solid, dyn, LAY = W.A, W.P, W.solid, W.dyn, W.LAY; r = np.random.default_rng(2412)
X0, X1, Y0, Y1 = -22., 20., -16., 16.; GX, GY = X0, -2.; SH = (0., 11.4); GR = (4.2, -10.6); RX = -39.; LAY["grid"] = dict(x=RX - .4, y=Y0 - .8, w=X1 - RX + 1.6, h=Y1 - Y0 + 1.6, c=.36)
SN, WD, WD2, RED = "#ffffff", "#6a5444", "#4c3a30", "#7a1f1a"
ROPE1 = [(18.2, 1.9), (15.4, 2.3), (12.4, 3.4), (9.3, 5.4), (6.2, 7.0), (3.0, 8.2), (.9, 9.0)]; ROPE2 = [(-1.4, 8.6), (-4.4, 6.9), (-7.0, 4.5), (-9.6, 2.2), (-12.6, .4), (-15.7, -.8), (-18.8, -1.6)]

# ground: one sheet, with everything that blocks the way pushed up out of it ---------------------------------------------------------------
M_ = []                                                                                        # x, y, half length, half width, height, turn
def drift(x, y, a, b, h, rz=0, hard=True):
    M_.append((x, y, a, b, h, rz))
    if hard: solid(x, y, .6, a * 1.62, b * 1.62, 1.2, rz)
for q in [(13.4, 7.6, 3.2, 1.3, 1.5, -.5), (16.8, 5.6, 1.7, 1.2, 1.1, .3), (12.0, -1.6, 3.0, 1.1, 1.3, -.4), (7.6, 1.8, 3.4, 1.2, 1.7, -.55), (2.4, 4.2, 2.6, 1.2, 1.25, -.2), (8.4, 11.0, 2.2, 1.7, 1.7, .2), (-3.2, 3.0, 2.2, 1.3, 1.4, .7), (-6.6, 9.4, 2.4, 1.4, 1.6, .6), (-11.2, 6.0, 2.8, 1.2, 1.5, .7), (-8.6, -1.8, 2.8, 1.2, 1.3, .55), (-14.8, 3.2, 2.2, 1.0, 1.2, .35), (-15.4, -4.8, 2.6, 1.2, 1.4, .2), (-19.0, 3.0, 1.9, 1.4, 1.5, -.3),
          (15.4, -6.2, 2.4, 1.4, 1.5, .4), (9.6, -6.8, 2.2, 1.0, 1.1, -.6), (-1.0, -7.2, 2.6, 1.3, 1.5, .3), (-6.8, -9.2, 2.6, 1.3, 1.6, -.4), (-13.2, -10.0, 2.4, 1.6, 1.7, .5), (10.8, -12.6, 2.2, 1.4, 1.4, .1), (-1.4, -13.4, 2.4, 1.2, 1.4, 0), (3.2, -2.6, 2.4, 1.0, 1.2, .25), (-17.6, 9.6, 3.0, 2.2, 1.8, .7), (17.2, 13.0, 2.6, 2.0, 1.9, 0)]: drift(*q)
for x in np.arange(X0 + 1, X1, 2.6): [drift(x + r.uniform(-.4, .4), s * (Y1 - .4), 1.9, 1.15 + r.uniform(0, .4), r.uniform(.8, 1.5), 0, False) for s in (-1, 1)]
for y in [*np.arange(Y0 + 1, -7, 2.4), *np.arange(1.6, Y1, 2.4)]: drift(X0 + .5, y, 1.1, 1.7, r.uniform(.8, 1.4), 0, False)
for x in np.arange(RX, X0 - 1, 2.2): [drift(x, GY + s * 4.3 + r.uniform(-.2, .2), 1.8, 1.2, r.uniform(.9, 1.5), 0, False) for s in (-1, 1)]
for y in (-14, -11.4, -8.8, -4.6, 4.6, 13.2): drift(X1 - .3, y, .9, 1.5, r.uniform(.5, 1.0), 0, False)
PH = r.uniform(0, 6.3, 12)
def dist(x, y, pts): return np.min([np.hypot(x - (a[0] + (b[0] - a[0]) * t), y - (a[1] + (b[1] - a[1]) * t)) for a, b in zip(pts, pts[1:]) for t in [np.clip(((x - a[0]) * (b[0] - a[0]) + (y - a[1]) * (b[1] - a[1])) / ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2), 0, 1)]], axis=0)
WAY = [[(20, 0), *ROPE1, (0, 9.0)], [(0, 9.0), *ROPE2, (GX, GY), (RX, GY)]]
def height(x, y):
    z = .030 * np.sin(x * .9 + PH[0]) * np.sin(y * .7 + PH[1]) + .018 * np.sin(x * 2.3 + y * 1.7 + PH[2]) + .012 * np.sin(x * 4.1 - y * 3.3 + PH[3]); d = np.minimum(dist(x, y, WAY[0]), dist(x, y, WAY[1])); k = np.clip(1 - d / 1.1, 0, 1); z = z * (1 - k) - .02 * k + .05 * np.exp(-((d - 1.15) / .28) ** 2)
    for cx, cy, a, b, h, t in M_: u, v = (x - cx) * math.cos(t) + (y - cy) * math.sin(t), -(x - cx) * math.sin(t) + (y - cy) * math.cos(t); q = np.hypot(u / a, v / b) * (1 + .10 * np.sin(3 * np.arctan2(v, u) + cx)); z = np.maximum(z, h * np.exp(-1.15 * q ** 2.6) - .05 + .03 * np.sin(5 * u + cy)) if h > 0 else z
    return np.where((np.abs(x - SH[0]) < 2.2) & (np.abs(y - SH[1]) < 1.8), -.12, z)
def gcol(u, v, x0, x1, y0, y1):
    x, y = x0 + u * (x1 - x0), y0 + v * (y1 - y0); d = np.minimum(dist(x, y, WAY[0]), dist(x, y, WAY[1])); k = np.clip(1 - d / .9, 0, 1)[..., None] * .22; c = np.full(u.shape + (3,), .97) * (1 + .03 * np.sin(x * 1.3 + PH[5]) * np.sin(y * 1.1 + PH[6]))[..., None]; return c * (1 - k) + np.array(col("#a8a49c")) * k
def sheet(x0, x1, y0, y1, st=.34): A.cloth(lambda u, v: (x0 + u * (x1 - x0), y0 + v * (y1 - y0), height(x0 + u * (x1 - x0), y0 + v * (y1 - y0))), int((x1 - x0) / st) + 1, int((y1 - y0) / st) + 1, "snowfield", "#ffffff", cfn=lambda u, v: gcol(u, v, x0, x1, y0, y1))
sheet(X0, X1 + .2, Y0 - 1, Y1 + 1); sheet(RX - 3, X0, GY - 6, GY + 6)

def cap(x, y, z, sx, sy, h=.07, rot=None, g=None):
    """Snow lying on something."""
    (g or P).box((sx + .03, sy + .03, h), (x, y, z + h / 2 - .01), "snow", SN, h * .42, rot, .02)
def mound(x, y, R_, h, sq=1.0, g=None): (g or P).ball(R_, (x, y, 0), 14, "snow", SN, None, (1, sq, h / R_), .02)

# the factory, from outside ---------------------------------------------------------------------------------------------------------------------
FH = 9.5; DW, DHT, SDY, SDW = 3.0, 2.9, 9.4, 1.5; WINS = [(y, z) for y in (-13, -9.6, -6.2, 5.2, 13.2) for z in (3.7,)] + [(y, 7.1) for y in (-13, -9.6, -6.2, -2.4, 2.4, 6.2, 9.8, 13.2)]
ys = sorted({Y0 - 1, Y1 + 1, -DW / 2, DW / 2, SDY - SDW / 2, SDY + SDW / 2, *[y + s * .75 for y, _ in WINS for s in (-1, 1)]}); zs = sorted({0, FH, DHT, 2.5, *[z + s * .95 for _, z in WINS for s in (-1, 1)]})
for a, b in zip(ys, ys[1:]):
    for c, d in zip(zs, zs[1:]):
        m, n = (a + b) / 2, (c + d) / 2
        if (abs(m) < DW / 2 and n < DHT) or (abs(m - SDY) < SDW / 2 and n < 2.5) or any(abs(m - y) < .75 and abs(n - z) < .95 for y, z in WINS): continue
        W.quad((X1, a, c), (0, b - a, 0), (0, 0, d - c), (-1, 0, 0), "brick", "#8a7268")
for y, z in WINS:
    lit = (y, z) in ((5.2, 3.7), (-6.2, 3.7), (2.4, 7.1), (-9.6, 7.1), (9.8, 7.1)); g = dyn("lit") if lit else P
    if lit: g.box((.02, 1.46, 1.86), (X1 + .16, y, z), "bulbD", "#5c3a16", .002)
    else: P.box((.02, 1.46, 1.86), (X1 + .16, y, z), "eye", "#0c1018", .002)
    A.box((.30, 1.74, .14), (X1 - .02, y, z - 1.0), "concrete", "#a89e94", .015); cap(X1 - .08, y, z - .93, .22, 1.70, .09); A.box((.22, 1.74, .16), (X1 + .02, y, z + 1.02), "concrete", "#a89e94", .015); [A.box((.07, .05, 1.9), (X1 + .12, y + q, z), "timber", "#5a4438", .006) for q in (-.72, -.24, .24, .72)]; [A.box((.07, 1.5, .05), (X1 + .12, y, z + q), "timber", "#5a4438", .006) for q in (-.92, -.3, .3, .92)]
solid(X1 + .3, -9.2, 3, .7, 15.4, 6); solid(X1 + .3, 5.1, 3, .7, 7.1, 6); solid(X1 + .3, 13.6, 3, .7, 6.8, 6); solid(X1 + .62, 0, 1.4, .3, 3.4, 2.8); solid(X1 + .30, SDY, 1.4, .3, 1.7, 2.8)
A.box((.26, Y1 - Y0 + 2, .35), (X1 - .02, 0, FH), "concrete", "#8a8078", .03); cap(X1 - .1, 0, FH + .17, .4, Y1 - Y0 + 2, .22); [W.quad((X1, -DW / 2, 0) if s < 0 else (X1, DW / 2, 0), (.5, 0, 0), (0, 0, DHT), (0, -s, 0), "brick", "#6a5a52") for s in (-1, 1)]
W.quad((X1, -DW / 2, DHT), (.5, 0, 0), (0, DW, 0), (0, 0, -1), "concrete", "#6a625a"); W.quad((X1, -DW / 2, .002), (.5, 0, 0), (0, DW, 0), (0, 0, 1), "concrete", "#8a8078")
A.box((.22, DW + .5, .30), (X1 - .02, 0, DHT + .15), "iron", "#9a9088", .02); P.text("DISPATCH", .34, .03, (X1 - .15, 0, DHT + .62), "paint", "#e8dcc0", Rz(-pi / 2), font=FB); P.text("NOTHING LEAVES BEFORE THE BELL", .10, .02, (X1 - .15, 0, DHT + .40), "paint", "#c8b890", Rz(-pi / 2), font=FB) if 0 else None
g = dyn("dock_door", (X1 + .28, 0, 0)); [g.box((.035, DW, DHT / 18 - .012), (0, 0, (i + .5) * DHT / 18), "iron", "#a8a098", .012) for i in range(18)]; g.box((.07, DW, .10), (0, 0, .05), "paint", "#c8902c", .01); P.box((.02, DW, DHT), (X1 + .50, 0, DHT / 2), "black", "#020202", .001)
A.box((1.1, DW + 1.3, .06), (X1 - .55, 0, DHT + .98), "iron", "#8a8078", .01, Ry(.16)); cap(X1 - .55, 0, DHT + 1.02, 1.1, DW + 1.3, .13, Ry(.16)); [A.tube([(X1, s * (DW / 2 + .4), DHT + .45), (X1 - .95, s * (DW / 2 + .4), DHT + .84)], .022, 6, "iron") for s in (-1, 1)]
# staff door: the way back in
g = dyn("staff_door", (X1 + .10, SDY - SDW / 2 + .02, 0)); g.box((.06, SDW - .04, 2.46), (0, SDW / 2 - .02, 1.23), "timber", "#8e2420", .01); [g.box((.03, SDW - .4, .9), (-.04, SDW / 2 - .02, z), "timber", "#a83028", .01) for z in (.65, 1.80)]; g.ball(.035, (-.07, SDW - .16, 1.10), 12, "brass", "#c89a40"); P.box((.02, SDW, 2.5), (X1 + .30, SDY, 1.25), "black", "#020202", .001)
[A.box((.20, .14, 2.6), (X1 - .02, SDY + s * (SDW / 2 + .06), 1.3), "timber", "#c8b8a0", .012) for s in (-1, 1)]; A.box((.24, SDW + .5, .18), (X1 - .04, SDY, 2.62), "timber", "#c8b8a0", .015); cap(X1 - .08, SDY, 2.70, .26, SDW + .5, .10); W.sign(T(X1 - .10, SDY, 2.98) @ FW, 1.0, .24, [("STAFF", .16, 0)], "#7a1a16")
A.box((.9, SDW + .5, .10), (X1 - .45, SDY, .0), "concrete", "#a89e94", .02); a = r.uniform(0, 2 * pi, 380); d = norm(r.normal(0, 1, (380, 3)))
with P.at(T(X1 - .02, SDY + .02, 1.86), Rz(-pi / 2)): strands(P, np.stack([np.cos(a) * .27, 0 * a, np.sin(a) * .27], 1) + d * .02, norm(d + [0, -.4, 0]), d, r.uniform(.07, .11, 380), r.uniform(.05, .07, 380), 1, 0, .1, "#0e2412", "#3f6e36", .3, "needle", .6); [P.ball(.024, (math.cos(t) * .27, -.07, math.sin(t) * .27), 10, "wet", "#8e1c18") for t in np.linspace(0, 2 * pi, 8)[:-1]]
W.pipe([(X1 - .16, 3.6, 0), (X1 - .16, 3.6, FH)], .07); W.beacon(X1 - .25, -2.3, 3.0); W.beacon(X1 - .25, 7.7, 3.0)

# lanterns on posts, and the rope between them ----------------------------------------------------------------------------------------------------
def post(x, y, k=None, h=1.15):
    P.cyl(.045, h + .3, (x, y, h / 2 - .1), 10, "timber", WD); P.ball(.07, (x, y, h + .05), 10, "snow", SN, None, (1, 1, .7), .02); mound(x, y, .22, .09)
    if k: lantern(x, y, k)
def lantern(x, y, k, h=2.35):
    s = 1 if x < 14 else -1; y += .42; A.cyl(.045, h + .5, (x, y, h / 2), 10, "iron", "#8a8078"); A.tube([(x, y, h + .3), (x + .10, y, h + .48), (x + .32, y, h + .44)], .018, 7, "iron"); q = (x + .32, y, h + .14); LAY["lanterns"].append([q[0], q[1], q[2], k]); solid(x, y, 1, .12, .12, 2)
    [A.box((.018, .018, .30), (q[0] + a * .085, q[1] + b * .085, q[2]), "iron", bevel=.003) for a in (-1, 1) for b in (-1, 1)]; A.lathe([(0, .30), (.03, .28), (.05, .20), (.15, .15), (.15, .13)], 12, q, "iron"); A.box((.20, .20, .025), (q[0], q[1], q[2] - .155), "iron", bevel=.004); cap(q[0], q[1], q[2] + .17, .17, .17, .06); dyn("bulbs" + k).ball(.055, q, 10, "bulb" + k, "#ffffff", None, (1, 1, 1.5)); mound(x, y, .26, .12)
def rope(pts, ks):
    for i, (x, y) in enumerate(pts): post(x, y, ks.get(i))
    for a, b in zip(pts, pts[1:]): t = np.linspace(0, 1, 13); sag = .16; P.tube([(a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s, 1.06 - sag * 4 * s * (1 - s)) for s in t], .016, 6, "leather", "#b89468"); P.tube([(a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s, 1.082 - sag * 4 * s * (1 - s)) for s in t[1:-1]], .012, 5, "snow", SN)
    LAY["ropes"].append([list(map(float, p)) for p in pts])
rope(ROPE1, {0: "A", 2: "A", 4: "A"}); rope(ROPE2, {0: "B", 2: "C", 4: "C", 6: "C"})
def slack(p):
    """A rope nobody is holding: rounded off, and snowed on where it lies."""
    p = np.array(p, float)
    for _ in range(3): q = p[:-1] * .75 + p[1:] * .25; w = p[:-1] * .25 + p[1:] * .75; p = np.concatenate([p[:1], np.stack([q, w], 1).reshape(-1, 3), p[-1:]])
    P.tube(p, .020, 7, "leather", "#b89468")
    for i in range(0, len(p) - 5, 7): P.tube(p[i:i + 5] + [0, 0, .017], .013, 5, "snow", SN)
slack([(12.4, 3.4, 1.0), (12.34, 3.0, .55), (12.2, 2.6, .16), (12.32, 2.1, .05), (11.92, 1.6, .05), (12.16, 1.0, .05), (11.8, .5, .05), (11.95, .1, .04)]); post(9.4, -4.0, None, .8); post(6.8, -7.0, None, .9); slack([(9.4, -4.0, .75), (9.1, -4.6, .22), (8.8, -5.2, .05), (8.1, -5.5, .05), (7.6, -6.3, .10), (7.0, -6.8, .35), (6.8, -7.0, .8)])      # an older rope, let go

# the wood shed -----------------------------------------------------------------------------------------------------------------------------------------
sx, sy = SH; HW, HD, HH = 2.3, 1.9, 2.75
def boards(x0, y0, x1, y1, z0, z1, c=WD, t=.05):
    L_ = math.hypot(x1 - x0, y1 - y0); n = max(1, round(L_ / .19)); a = math.atan2(y1 - y0, x1 - x0)
    for i in range(n): s = (i + .5) / n; A.box((L_ / n - .008, t, z1 - z0 + r.uniform(-.02, .02)), (x0 + (x1 - x0) * s, y0 + (y1 - y0) * s, (z0 + z1) / 2), "timber", ("#7a604c", "#6a5444", "#5c483a")[r.integers(3)], .006, Rz(a))
boards(sx - HW, sy - HD, sx - .7, sy - HD, 0, HH); boards(sx + .7, sy - HD, sx + HW, sy - HD, 0, HH); boards(sx - .7, sy - HD, sx + .7, sy - HD, 2.4, HH); boards(sx - HW, sy + HD, sx + HW, sy + HD, 0, HH); boards(sx + HW, sy - HD, sx + HW, sy + HD, 0, HH); ly = sy + .7; boards(sx - HW, sy - HD, sx - HW, ly - .48, 0, HH); boards(sx - HW, ly + .48, sx - HW, sy + HD, 0, HH); boards(sx - HW, ly - .48, sx - HW, ly + .48, .86, HH)
for cx, cy, lx, ly_ in ((sx - (HW + .7) / 2, sy - HD, HW - .7, .16), (sx + (HW + .7) / 2, sy - HD, HW - .7, .16), (sx, sy + HD, 2 * HW, .16), (sx + HW, sy, .16, 2 * HD)): solid(cx, cy, 1.4, lx, ly_, 2.8)
solid(sx - HW, (sy - HD + ly - .48) / 2, 1.4, .16, ly - .48 - sy + HD, 2.8); solid(sx - HW, (sy + HD + ly + .48) / 2, 1.4, .16, sy + HD - ly - .48, 2.8); solid(sx - HW, ly, 1.9, .16, .96, 2.0); LAY["hole"] = [sx - HW, ly]; LAY["shed"] = [sx, sy, HW, HD]
[A.box((.12, .12, HH + .05), (sx + a * HW, sy + b * HD, HH / 2), "timber", WD2, .012) for a in (-1, 1) for b in (-1, 1)]; [A.box((.12, .14, 2.45), (sx + a * .72, sy - HD, 1.22), "timber", WD2, .012) for a in (-1, 1)]
for s in (-1, 1): A.box((2 * HW + .7, HD + .75, .06), (sx, sy + s * (HD + .3) / 2, HH + .42), "timber", "#5a463a", .01, Rx(-s * .40)); P.box((2 * HW + .74, HD + .78, .20), (sx, sy + s * (HD + .3) / 2, HH + .54), "snow", SN, .08, Rx(-s * .40), .02)
[A.poly([(-HD, HH), (HD, HH), (0, HH + .88)], .05, (sx + s * HW, sy, 0), "timber", WD, Rz(pi / 2), .004) for s in (-1, 1)]; [A.box((.07, .07, .30), (sx + r.uniform(-2, 2), sy - HD - .28, HH - .02), "snow", SN, .03) for _ in range(0)]
[P.lathe([(0, 0), (.018, .0), (.004, -r.uniform(.12, .34))], 7, (sx + x, sy - HD - .42, HH + .06), "eye", "#a8bcd0") for x in np.linspace(-2.4, 2.4, 19)]
A.box((2 * HW, .5, .05), (sx, sy + HD - .32, .95), "timber", "#9a7a60", .01); [A.box((.07, .07, .95), (sx + a * (HW - .2), sy + HD - .5, .47), "timber", WD, .01) for a in (-1, 1)]; solid(sx, sy + HD - .32, .5, 2 * HW, .5, 1.0)
for i in range(3):                                                                              # split logs
    for j in range(9 - i): P.cyl(.095, .62, (sx + 1.92, sy - HD + .42 + j * .20 + i * .10, .10 + i * .17), 9, "timber", ("#8a6a50", "#7a5c44")[j % 2], Ry(pi / 2)); P.cyl(.088, .625, (sx + 1.92, sy - HD + .42 + j * .20 + i * .10, .10 + i * .17), 9, "pine", "#e0c8a0", Ry(pi / 2))
solid(sx + 1.92, sy - .55, .3, .66, 2.1, .62); P.cyl(.20, .42, (sx - 1.2, sy - .5, .21), 14, "timber", "#7a5c44"); P.cyl(.185, .425, (sx - 1.2, sy - .5, .21), 14, "pine", "#c8a880"); solid(sx - 1.2, sy - .5, .2, .4, .4, .42)
with P.at(T(sx - 1.16, sy - .5, .40), Ry(.5)): P.tube([(0, 0, 0), (.02, 0, .30), (0, 0, .62)], .016, 8, "timber", "#c8a078"); P.box((.20, .035, .11), (-.05, 0, .02), "steel", bevel=.01)
[P.box((.03, .02, .03), (sx - 1.6 + k * .5, sy + HD - .05, 1.75), "iron", bevel=.004) for k in range(7)]; [P.tube([(sx - 1.6 + k * .5, sy + HD - .10, 1.74), (sx - 1.6 + k * .5 + .02, sy + HD - .12, 1.3)], .035, 8, "felt", ("#7a2f2a", "#2f4a5a", "#4a5a3a", "#7a5a2a", "#5a3a52")[k % 5]) for k in (0, 1, 3, 4, 6)]; LAY["hook"] = [sx - .6, sy + HD - .12, 1.55]; LAY["coats"] = [sx + .9, sy + HD - .1, 1.5]
lx_, ly2 = sx + .55, sy + .1; LAY["lanterns"].append([lx_, ly2, 2.15, "B"]); A.tube([(lx_, ly2, 2.3), (lx_, ly2, HH + .8)], .008, 5, "iron"); A.lathe([(.03, .16), (.05, .12), (.13, .06), (.13, .04)], 14, (lx_, ly2, 2.15), "iron"); dyn("bulbsB").ball(.05, (lx_, ly2, 2.12), 10, "bulbB", "#ffffff"); W.floor(sx - HW, sx + HW, sy - HD, sy + HD, "timber", "#6a5446", .012)

# the gate, its winch, and what the sign says --------------------------------------------------------------------------------------------------------------------
GWD, GH = 3.2, 3.3
for s in (-1, 1):
    y = GY + s * (GWD / 2 + .34); A.box((.62, .62, 3.7), (GX, y, 1.85), "brick", "#8a7268", .02); A.box((.76, .76, .16), (GX, y, 3.74), "concrete", "#a89e94", .02); cap(GX, y, 3.82, .74, .74, .16); solid(GX, y, 1.8, .64, .64, 3.6); mound(GX, y, .62, .22)
    g = dyn("gate_" + ("s" if s < 0 else "n"), (GX, GY + s * GWD / 2, 0)); w = GWD / 2 - .03
    for z in (.18, 1.5, GH - .5): g.box((.05, w, .07), (0, -s * w / 2, z), "iron", bevel=.008)
    for k in range(9): y_ = -s * (.05 + k * (w - .10) / 8); g.box((.028, .028, GH - .1 - .25 * abs(k - 4) / 4), (0, y_, (GH - .1 - .25 * abs(k - 4) / 4) / 2 + .06), "iron", bevel=.005); g.lathe([(0, .16), (.030, .03), (.016, 0)], 7, (0, y_, GH - .06 - .25 * abs(k - 4) / 4), "iron")
A.tube([(GX, GY + math.cos(a) * (GWD / 2 + .3), 3.75 + math.sin(a) * 1.0) for a in np.linspace(0, pi, 21)], .035, 8, "iron"); A.tube([(GX, GY + math.cos(a) * (GWD / 2 + .3), 4.15 + math.sin(a) * 1.0) for a in np.linspace(0, pi, 21)], .035, 8, "iron")
for i, ch in enumerate("NORTH POLE WORKS"):                                                      # meant to be read from the road, so from in here it is backwards
    a = pi - .22 - (pi - .44) * i / 15; ch == " " or P.text(ch, .34, .03, (GX, GY + math.cos(a) * (GWD / 2 + .3) * -1, 3.95 + math.sin(a) * 1.0), "brass", "#c89a40", Rz(-pi / 2) @ Ry(pi / 2 - a), font=FB)
wx, wy = GX + 1.25, GY - 2.75; LAY["winch"] = [wx, wy + .30, 1.05]; A.box((.70, .50, .90), (wx, wy, .45), "iron", "#8a8078", .03); solid(wx, wy, .6, .72, .52, 1.2); A.cyl(.17, .46, (wx, wy, 1.06), 18, "timber", "#8a6a50", Ry(pi / 2)); [P.tube([(wx - .14 + k * .055, wy + math.cos(a) * .185, 1.06 + math.sin(a) * .185) for a in np.linspace(0, 2 * pi, 12)], .016, 5, "leather", "#4a3a2c") for k in range(6)]; [A.box((.06, .30, .50), (wx + s * .28, wy, 1.05), "iron", bevel=.012) for s in (-1, 1)]; W.pipe([(wx - .1, wy, 1.2), (GX + .2, wy + .1, 2.6), (GX, GY - GWD / 2 - .34, 3.3)], .012, "leather", "#4a3a2c")
g = dyn("winch_wheel", (wx, wy + .26, 1.06)); gear(g, .20, 20, "#8a8078", "iron", .04); g.box((.055, .12, .055), (0, .06, 0), "steel", bevel=.004); W.sign(T(wx, wy + .262, .55) @ FN, .52, .22, [("GATE", .09, .04), ("handle in shed", .045, -.05)], "#24324a"); mound(wx, wy - .1, .6, .16)
for y0, y1 in ((Y0 - .6, GY - GWD / 2 - .66), (GY + GWD / 2 + .66, Y1 + .6)):                      # railings
    n = int((y1 - y0) / .17); [P.box((.024, .024, 2.5), (GX, y0 + (y1 - y0) * (k + .5) / n, 1.25), "iron", bevel=.004) for k in range(n)]; [P.box((.04, y1 - y0, .06), (GX, (y0 + y1) / 2, z), "iron", bevel=.006) for z in (.4, 2.2)]; solid(GX, (y0 + y1) / 2, 1.3, .3, y1 - y0, 2.6)
for s in (-1, 1): n = int((X1 - X0) / .17); [P.box((.024, .024, 2.5), (X0 + (X1 - X0) * (k + .5) / n, s * (Y1 + .1), 1.25), "iron", bevel=.004) for k in range(n)]; [P.box((X1 - X0, .04, .06), ((X0 + X1) / 2, s * (Y1 + .1), z), "iron", bevel=.006) for z in (.4, 2.2)]; solid((X0 + X1) / 2, s * (Y1 - .35), 1.3, X1 - X0 + 1, .9, 2.6)
[solid((RX + X0) / 2 - .3, GY + s * 3.6, 1, X0 - RX, .8, 2) for s in (-1, 1)]; solid(RX - .1, GY, 1, .3, 8, 2)
px, py = -30.5, GY + 1.7; A.cyl(.06, 2.9, (px, py, 1.4), 10, "timber", WD); cap(px, py, 2.84, .12, .12, .08); LAY["signpost"] = [px, py, 2.2]                    # every arm says the same thing
for k, (z, a) in enumerate(((2.55, .25), (2.22, 1.9), (1.92, 3.4), (1.62, 4.9))):
    with P.at(T(px, py, z), Rz(a)): P.poly([(-.12, -.11), (.92, -.11), (1.06, 0), (.92, .11), (-.12, .11)], .035, (0, 0, 0), "timber", "#b89a78", None, .006); [P.text("NORTH POLE", .125, .004, (.42, q * .021, 0), "paint", "#17110e", Rz(0 if q < 0 else pi), font=FB) for q in (-1, 1)]; cap(.42, 0, .11, 1.0, .04, .05)
mound(px, py, .5, .2)

# the only grave ---------------------------------------------------------------------------------------------------------------------------------------------------
gx, gy = GR; LAY["grave"] = [gx, gy - .55, .1]; LAY["stone"] = [gx, gy + .55, .85]
A.box((.95, .34, .22), (gx, gy + .66, .11), "concrete", "#8a8078", .02); A.poly([(-.42, .2), (.42, .2), (.42, 1.15), *[(math.cos(a) * .42, 1.15 + math.sin(a) * .30) for a in np.linspace(.2, pi - .2, 9)], (-.42, 1.15)], .16, (gx, gy + .66, 0), "concrete", "#e8e0d4", None, .02); cap(gx, gy + .66, 1.42, .52, .16, .08); solid(gx, gy + .66, .7, 1.0, .36, 1.4)
[P.text(t, s_, .006, (gx, gy + .577, z), "paint", "#1c1814", font=f) for t, s_, z, f in (("S. CLAUS", .145, 1.16, FB), ("toymaker", .085, 1.02, FI), ("1893", .13, .84, FB), ("only the hands", .060, .66, FI), ("are in here", .060, .585, FI))]
mound(gx, gy - .55, .55, .20, 1.7); g = dyn("dug", (gx, gy - .55, 0)); [g.ball(r.uniform(.08, .20), (r.uniform(-.55, .55), r.uniform(-.75, .75), .03), 9, "snow", ("#d8d0c4", "#a89880", "#ffffff")[k % 3], None, (1, 1, .55)) for k in range(26)]; g.box((.62, .92, .012), (0, 0, .06), "black", "#0c0806", .004); g.box((.44, .30, .16), (0, .05, .09), "steel", "#7a6a58", .012); g.box((.46, .32, .03), (.30, .22, .13), "steel", "#7a6a58", .008, Rz(.5) @ Rx(.3))
for x0, y0, x1, y1 in ((gx - 1.2, gy + 1.1, gx + 1.2, gy + 1.1), (gx - 1.2, gy - 1.6, gx - 1.2, gy + 1.1), (gx + 1.2, gy - .3, gx + 1.2, gy + 1.1)):
    L_ = math.hypot(x1 - x0, y1 - y0); n = int(L_ / .15); [P.box((.018, .018, .72), (x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n, .36), "iron", bevel=.003) for k in range(n + 1)]; P.box((abs(x1 - x0) + .03, abs(y1 - y0) + .03, .03), ((x0 + x1) / 2, (y0 + y1) / 2, .62), "iron", bevel=.004); cap((x0 + x1) / 2, (y0 + y1) / 2, .63, abs(x1 - x0), abs(y1 - y0), .035); solid((x0 + x1) / 2, (y0 + y1) / 2, .5, abs(x1 - x0) + .1, abs(y1 - y0) + .1, 1.0)
spx, spy = gx - 1.0, gy + .7; P.tube([(gx + 1.05, gy - .9, .05), (gx + 1.25, gy - .75, 1.15)], .017, 8, "timber", "#a08060"); P.box((.20, .03, .28), (gx + 1.03, gy - .92, .08), "steel", bevel=.01, rot=Ry(.18)); LAY["lanterns"].append([gx - 1.0, gy - 1.5, .30, "D"]); P.lathe([(0, 0), (.07, 0), (.07, .02), (.02, .03)], 14, (gx - 1.0, gy - 1.5, .10), "iron"); dyn("bulbsD").ball(.030, (gx - 1.0, gy - 1.5, .24), 10, "bulbD", "#ffffff", None, (1, 1, 1.5)); [P.box((.010, .010, .24), (gx - 1.0 + a * .06, gy - 1.5 + b * .06, .22), "iron", bevel=.002) for a in (-1, 1) for b in (-1, 1)]; P.lathe([(0, .10), (.09, .02), (.09, 0)], 12, (gx - 1.0, gy - 1.5, .34), "iron")

# things left out -------------------------------------------------------------------------------------------------------------------------------------------------------
def logs(x, y, rz, n=5, rows=3):
    with P.at(T(x, y, 0), Rz(rz)):
        for i in range(rows): [P.cyl(.17, 3.2, (0, (j - (n - i - 1) / 2) * .35, .17 + i * .30), 12, "timber", ("#6a5444", "#5a4638")[(i + j) % 2], Ry(pi / 2)) for j in range(n - i)]
        P.box((3.1, (n - rows + 1) * .35, .13), (0, 0, .17 + rows * .30 - .10), "snow", SN, .05)
    solid(x, y, .6, 3.2, n * .35, 1.2, rz)
logs(11.4, 8.9, -.35); logs(-10.8, -5.6, .25); logs(5.6, 13.4, .1, 4)
with P.at(T(-1.6, -2.2, 0), Rz(.28)):                                                             # a wagon from the toy train, at full size, for nobody
    P.box((3.4, 1.5, .16), (0, 0, .62), "timber", "#5a463a", .02); [P.box((3.4, .08, .62), (0, s * .72, 1.0), "paint", RED, .02) for s in (-1, 1)]; [P.box((.08, 1.5, .62), (s * 1.68, 0, 1.0), "paint", RED, .02) for s in (-1, 1)]; [P.cyl(.34, .10, (a * 1.1, s * .66, .34), 20, "iron", rot=Rx(pi / 2)) for a in (-1, 1) for s in (-1, 1)]; P.box((3.2, 1.36, .24), (0, 0, 1.24), "snow", SN, .10); [P.text("TO ALL GOOD CHILDREN", .17, .01, (0, s * .765, 1.02), "paint", "#e8dcc0", Rz(0 if s < 0 else pi), font=FB) for s in (-1, 1)]; [P.box((.28, .28, .2), (x, y_, 1.42), "paint", c, .01) for x, y_, c in ((-.9, .2, "#2f6b3c"), (.3, -.3, "#c8902c"))]
solid(-1.6, -2.2, .8, 3.5, 1.6, 1.6, .28)

def pine(x, y, h, seed, n=620):
    q = np.random.default_rng(seed); P.cyl(.10 + h * .012, h * .5, (x, y, h * .22), 9, "timber", "#4a3a30"); t = q.random(n) ** 1.2; ti = (t * 7) % 1; a = q.uniform(0, 2 * pi, n); R_ = h * .27 * ((1 - t) ** .9 + .03) * (.60 + .40 * (1 - ti)) * q.uniform(.45, 1, n) ** .4
    Q = np.stack([x + np.cos(a) * R_, y + np.sin(a) * R_, h * (.16 + t * .84) - R_ * .22], 1); d = np.stack([np.cos(a), np.sin(a), 0 * a - .35], 1); sn = q.random(n) < .30; ln = q.uniform(.34, .62, n) * h / 5
    for m, c0, c1 in ((~sn, "#0a1a10", "#26442c"), (sn, "#6a7c80", "#f4f8ff")): strands(P, (Q - d * .15)[m], norm(d + q.normal(0, .3, (n, 3)))[m], norm(d + [0, 0, 1.0])[m], ln[m], ln[m] * .62, 1, .12, .1, c0, c1, .25, "needle", .75, seed=seed)
    for k in range(6): s_ = 1 - k / 6; P.lathe([(0, .16), (h * .235 * s_ * .55, .05), (h * .235 * s_, -.10), (h * .225 * s_, -.15), (0, -.02)], 11, (x, y, h * (.24 + k * .125)), "snow", "#e4ecf4", Rz(q.uniform(0, 6)) @ Rx(q.uniform(-.06, .06)), 2)
    mound(x, y, .55, .20)
TREES = [(6.4, -12.8, 5.6), (2.0, -12.0, 6.4), (7.6, -9.8, 4.6), (-4.4, -11.6, 5.8), (-10.0, -12.8, 6.6), (-16.4, -12.4, 5.4), (-18.8, -8.6, 6.2), (13.8, -10.0, 5.2), (14.2, 11.6, 5.8), (10.6, 13.6, 6.4), (-9.4, 12.2, 6.0), (-13.6, 10.4, 5.2), (-4.6, 13.4, 5.4), (-18.6, 6.2, 5.6), (-12.8, -7.6, 4.8), (4.8, .4, 4.4), (-6.4, 1.6, 4.8)]
for i, (x, y, h) in enumerate(TREES): pine(x, y, h, 40 + i); solid(x, y, 1, .7, .7, 2)
for i, x in enumerate(np.arange(RX + 1, X0 - 2, 2.7)): [pine(x + r.uniform(-.5, .5), GY + s * (5.6 + r.uniform(0, .7)), r.uniform(4.6, 6.6), 80 + i * 2 + (s > 0), 420) for s in (-1, 1)]
for i, x in enumerate(np.arange(X0 + 1, X1 - 1, 3.6)): [pine(x + r.uniform(-.6, .6), s * (Y1 + 1.5), r.uniform(5, 7), 120 + i * 2 + (s > 0), 300) for s in (-1, 1)]

# snowmen. each one has something on that belonged to somebody ----------------------------------------------------------------------------------------------------------------
def snowman(name, x, y, H_=1.45, **k):
    g = dyn("sm_" + name, (x, y, 0)); s = H_ / 1.45; LAY["snowmen"].append([x, y, name]); solid(x, y, .6, .5, .5, 1.2)
    with g.at(S(s)):
        g.ball(.40, (0, 0, .30), 20, "snow", SN, None, (1, .96, .86), .02); g.ball(.29, (.01, 0, .80), 18, "snow", SN, None, (1, .95, .92), .02); g.ball(.205, (0, -.01, 1.20), 18, "snow", SN, None, (1, .96, 1.02), .02); [g.ball(r.uniform(.05, .09), (math.cos(a) * .36, math.sin(a) * .34, r.uniform(.08, .5)), 8, "snow", SN, None, (1, 1, .7)) for a in r.uniform(0, 6.3, 9)]
        for q in (-1, 1): g.lathe([(0, 0), (.030, .004), (.034, .02), (0, .02)], 10, (q * .072, -.182, 1.245), "black", "#050403", Rx(pi / 2)); g.ball(.021, (q * .072, -.196, 1.245), 10, "eye", "#0a0706")
        g.lathe([(0, .17), (.012, .12), (.024, 0), (0, 0)], 9, (0, -.195, 1.185), "paint", "#a8501c", Rx(pi / 2 + .12)); n = 9
        for i in range(n): a = (i / (n - 1) - .5) * 1.7; z = 1.095 + (.028 if k.get("grin") else -.012) * (abs(i - (n - 1) / 2) / 4) ** 2; g.box((.017, .012, .026 if k.get("teeth") else .014), (math.sin(a) * .155, -.012 - math.cos(a) * .170, z), "teeth" if k.get("teeth") else "black", "#d8ccb0" if k.get("teeth") else "#080605", .003, Rz(a))
        for q in (-1, 1): g.tube([(q * .24, 0, .92), (q * .44, -.04, .86 + .06 * q), (q * .60, -.12, 1.0 + .05 * q)], [.016, .013, .009], 7, "timber", "#4a382c"); [g.tube([(q * .60, -.12, 1.0 + .05 * q), (q * (.66 + .02 * j), -.17 + .05 * j, 1.06 + .05 * q - .03 * j)], .006, 5, "timber", "#4a382c") for j in (0, 1, 2)] if not k.get("gloves") else g.ball(.055, (q * .62, -.13, 1.02 + .05 * q), 12, "felt", k["gloves"], None, (.8, .7, 1.2))
        if k.get("scarf"): c = k["scarf"]; g.tube([(math.cos(a) * .175, math.sin(a) * .165 - .005, 1.035) for a in np.linspace(0, 2 * pi, 18, endpoint=False)], .040, 9, "felt", c, True); g.box((.11, .035, .42), (.10, -.24, .82), "felt", c, .012, Rx(-.12))
        if k.get("specs"): [g.tube([(q * .074 + math.cos(a) * .052, -.215, 1.245 + math.sin(a) * .046) for a in np.linspace(0, 2 * pi, 14, endpoint=False)], .005, 5, "brass", "#c89a40", True) for q in (-1, 1)]; g.tube([(-.022, -.216, 1.25), (.022, -.216, 1.25)], .005, 5, "brass", "#c89a40"); g.lathe([(0, 0), (.044, 0), (.044, .003), (0, .003)], 12, (.074, -.213, 1.245), "teeth", "#c8d4d8", Rx(pi / 2))
        if k.get("hat"): g.lathe([(0, .44), (.03, .40), (.07, .28), (.135, .10), (.175, .02), (.175, 0)], 18, (0, 0, 1.33), "felt", k["hat"], Rx(.10), 9); g.tube([(math.cos(a) * .172, math.sin(a) * .165, 1.345) for a in np.linspace(0, 2 * pi, 18, endpoint=False)], .030, 8, "felt", "#d8cfc0", True); g.ball(.045, (0, .045, 1.77), 10, "felt", "#d8cfc0")
        if k.get("apron"): g.cloth(lambda u, v: ((u - .5) * .44, -.30 - .13 * np.cos((u - .5) * 2.4) * (.55 + .45 * (1 - v)) + .05, .92 - v * .62), 14, 10, "leather", k["apron"], .008); g.tube([(-.20, -.24, .92), (-.16, .02, 1.04), (.16, .02, 1.04), (.20, -.24, .92)], .010, 5, "leather", k["apron"])
        if k.get("boots"): [(g.tube([(q * .17, -.36, .26), (q * .17, -.36, .07)], [.065, .058], 10, "leather", k["boots"]), g.ball(.062, (q * .17, -.42, .05), 10, "leather", k["boots"], None, (.85, 1.5, .8))) for q in (-1, 1)]
snowman("oswin", 10.4, 6.9 - 2.9, specs=1, scarf="#3a4a6a"); snowman("hale", 4.4, 9.6, scarf="#8a2f28", teeth=1); snowman("isolde", -3.4, 9.6, 1.35, apron="#5a3a28", grin=1); snowman("bram", -8.9, 4.9, 1.3, hat="#2f5a3a", gloves="#e0d4bc"); snowman("corin", -14.2, -2.6, 1.4, boots="#3a2a20", scarf="#c8902c"); snowman("nobody", -18.4, .9, 1.55, teeth=1, grin=1); snowman("small", 7.8, -11.4, .95, scarf="#6a7a4a"); snowman("stern", -19.2, -5.9, 1.6, hat="#8e1c18", teeth=1)
for x, y, R_ in ((-14.2, -3.1, .34), (-8.9, 4.45, .22)): P.lathe([(0, .004), (R_ * .6, .003), (R_, 0)], 22, (x, y, .012), "wet", "#7a1a14", S(1, .7, 1) @ Rz(1)); [P.ball(r.uniform(.012, .04), (x + r.uniform(-.5, .5), y + r.uniform(-.4, .3), .012), 8, "wet", "#7a1a14", None, (1, 1, .12)) for _ in range(16)]

# loose things for the shared library --------------------------------------------------------------------------------------------------------------------------------------------
g = dyn("it_handle"); g.tube([(0, 0, 0), (.30, 0, 0)], .016, 10, "iron", "#a89e94"); g.cyl(.017, .15, (.30, .075, 0), 12, "timber", "#c89a70", Rx(pi / 2)); g.box((.075, .055, .075), (0, -.02, 0), "iron", "#a89e94", .008); g.cyl(.020, .10, (0, -.05, 0), 10, "steel", rot=Rx(pi / 2))
g = dyn("it_bundle"); g.ball(.085, (0, 0, .055), 18, "felt", "#7a2620", None, (1.35, .85, .62), .02); [g.tube([(math.cos(a) * .118 * q, .073 * math.sin(a), .055 + (.054 if q else 0) * 0) if 0 else (q * .035 + .004 * math.sin(3 * a), math.cos(a) * .076, .055 + math.sin(a) * .056) for a in np.linspace(0, 2 * pi, 18, endpoint=False)], .005, 6, "leather", "#c8b080", True) for q in (-1, 1)]; [g.ball(.013, (x, -.050 + y, .075 + z), 9, "skin", "#c8a890", None, (.8, 1.7, .8), .03) for x, y, z in ((.105, 0, 0), (.112, .022, -.006), (.108, .044, -.012), (.100, .066, -.020))]
LAY["beacons"].append([X1 - .25, 0, 6.0]); W.save()

def lights(k):
    add = lambda *a, **q: bakery.lamp(k, *a, **q)
    for x, y, z, b in LAY["lanterns"]:
        if b == k: add("POINT", (x, y, z - .02), 26 if k != "D" else 2.2, .06)
    if k == "D": [add("AREA", (X1 - .05, y, z), 34, (1.3, 1.7), (-1, 0, -.35)) for y, z in ((5.2, 3.7), (-6.2, 3.7), (2.4, 7.1), (-9.6, 7.1), (9.8, 7.1))]
    if k == "M": add("AREA", (-9, 0, 24), 5200, (62, 40), (0, 0, -1)); add("SUN", (0, 0, 20), .22, .3, (.5, -.3, -.8))
    if k == "E": [add("POINT", (x - .15, y, z), 60, .05) for x, y, z in LAY["beacons"]]
MODE = sys.argv[1] if len(sys.argv) > 1 else "build"
if MODE == "preview":
    bakery.scene(A, P, W.D, False); [lights(g_) for g_ in "ABCDM"]
    for o in bpy.data.objects:
        if o.name.startswith("L_"): o.data.color = col({"D": "#ff9a50", "M": "#7a9af0"}.get(o.name[2], "#ffb060"))
    V_ = [((18.6, .4, 1.2), (6, 6, 1.0), 20), ((6.2, 5.4, 1.2), (0, 10.6, 1.2), 22), ((-.1, 10.2, 1.2), (.0, 13.4, 1.2), 17), ((-12.8, 1.6, 1.2), (-22, -2, 1.7), 24), ((4.4, -13.2, 1.2), (4.2, -9.6, .7), 26), ((8, -2, 1.5), (20, 3, 3.0), 18), ((10.4, 2.2, 1.1), (10.4, 4.0, .9), 34), ((-9.6, 3.2, 1.1), (-8.9, 5, .8), 34), ((-26.6, -2, 1.3), (-31, -1, 1.6), 26), ((-1, -10, 26), (-1, 0, 0), 18), ((14, 9.4, 1.2), (20, 9.4, 1.5), 24), ((-19.2, -1.4, 1.3), (-20.8, -4.6, .8), 26)]
    for i in [int(c_, 16) for c_ in sys.argv[3]]: render(sys.argv[2] + f"{i}.png", *V_[i], size=(800, 450), world=(.05, .06, .08), exposure=.6)
if MODE == "bake": bakery.bake("yard", A, P, W.D, lights, int(sys.argv[2]), int(sys.argv[3]), tuple(["dock_door", "staff_door", "gate_s", "gate_n", "dug", "winch_wheel"] + ["sm_" + q[2] for q in LAY["snowmen"]]))
