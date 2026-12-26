"""Shift 5 area: the top of the management stair. Santa's office, the room behind the clock where he is kept, and the loading dock.
usage: office.py build | preview <prefix> <views> | bake <res> <spp>     then: pack.py 96 office"""
import sys
from kit import *
import bakery
W = Area("office", lockers=[]); A, P, solid, dyn, LAY = W.A, W.P, W.solid, W.dyn, W.LAY; r = np.random.default_rng(1893)
H, HB, HD = 3.7, 2.9, 5.2; IR, CR, RD, BRS, GRN = "#b8b0a8", "#d8ccb0", "#7a1f1a", "#a8803c", "#24402c"
PANEL = [(1.25, "timber", "#8a6248"), (9, "plaster", "#5a2620")]; PLAIN = [(9, "pine", "#8a6a4c")]; BRICK = [(9, "brick", "#94847a")]; CE = ("timber", "#5a4a40")
# office x -.6..12.2, y -4.2..4.4   landing x 7.6..12.2, y -8.4..-4.5   box room x -.6..8.4, y 4.7..8.4   dock x -12.4..-.9
CK = (3.6, 4.4)                                                                                  # the clock, and the opening behind it
W.walls(-.6, 12.2, -4.2, 4.4, H, PANEL, dict(S=[(10.2, 1.3, 0, 2.5)], N=[(CK[0], .95, 0, 2.35)], W=[(1.4, 2.6, 1.0, 2.35)]), CE); W.floor(-.6, 12.2, -4.2, 4.4, "floor", "#b89878")
W.walls(7.6, 12.2, -8.4, -4.5, H, PANEL, dict(N=[(10.2, 1.3, 0, 2.5)]), CE); W.floor(7.6, 12.2, -8.4, -4.5, "floor", "#a89888")
W.walls(-.6, 8.4, 4.7, 8.4, HB, PLAIN, dict(S=[(CK[0], .95, 0, 2.35)], W=[(7.2, .95, 0, .84)]), ("pine", "#5a4634")); W.floor(-.6, 8.4, 4.7, 8.4, "pine", "#8a6c50")
W.walls(-12.4, -.9, -8.4, 8.4, HD, BRICK, dict(E=[(7.2, .95, 0, .84), (1.4, 2.6, 1.0, 2.35)], W=[(0, 3.2, 0, 2.95)]), ("timber", "#4a3c34")); W.floor(-12.4, -.9, -8.4, 8.4, "concrete", "#a8a098")
W.frame(10.2, -4.35, 1.3, 2.5, 0, .40, "#8a6248", "timber", "floor"); W.frame(CK[0], 4.55, .95, 2.35, 0, .32, "#6a4c38", "timber", "floor"); solid(-.75, 1.4, .5, .3, 2.7, 1.0); solid(-.75, 1.4, 2.9, .3, 2.7, 1.1)
A.box((.42, .10, .84), (-.75, 7.2 - .50, .42), "timber", "#6a5a54", .02); A.box((.42, .10, .84), (-.75, 7.2 + .50, .42), "timber", "#6a5a54", .02); A.box((.42, 1.12, .12), (-.75, 7.2, .89), "timber", "#a08468", .012); W.floor(-.92, -.58, 6.72, 7.68, "concrete", "#8a8078", .002); solid(-.75, 7.2, 2.1, .30, .95, 2.45)
# a wide pane between the office and the dock: he likes to look at the work
g = dyn("pane", (-.75, 1.4, 1.675)); g.box((.02, 2.5, 1.28), (0, 0, 0), "eye", "#0c1218", .002); [A.box((.24, 2.72, .10), (-.75, 1.4, z), "timber", "#a07a5c", .012) for z in (1.0, 2.35)]; [A.box((.24, .08, 1.35), (-.75, 1.4 + q, 1.675), "timber", "#a07a5c", .01) for q in (-1.32, -.44, .44, 1.32)]

# the office ------------------------------------------------------------------------------------------------------------------------------------------------------------
for y, s, gaps in ((4.4, -1, [(CK[0] - .62, CK[0] + .62)]), (-4.2, 1, [(9.4, 11.0)])):
    e = [-.6, *[q for g_ in gaps for q in g_], 12.2]
    for a, b in zip(e[::2], e[1::2]): A.box((b - a, .05, .08), ((a + b) / 2, y + s * .02, 1.27), "timber", "#a07a5c", .01); A.box((b - a, .03, .18), ((a + b) / 2, y + s * .012, .09), "timber", "#7a5a44", .008); A.box((b - a, .08, .12), ((a + b) / 2, y + s * .04, H - .06), "timber", "#7a5a44", .015)
A.box((.05, 8.6, .08), (12.18, .1, 1.27), "timber", "#a07a5c", .01); A.box((.03, 8.6, .18), (12.188, .1, .09), "timber", "#7a5a44", .008)
W.quad((2.2, -2.6, .006), (7.6, 0, 0), (0, 5.2, 0), (0, 0, 1), "felt", "#4a1614", P); [W.quad(o, u, v, (0, 0, 1), "felt", "#8a6a30", P) for o, u, v in (((2.4, -2.4, .008), (7.2, 0, 0), (0, .07, 0)), ((2.4, 2.33, .008), (7.2, 0, 0), (0, .07, 0)), ((2.4, -2.4, .008), (.07, 0, 0), (0, 4.8, 0)), ((9.53, -2.4, .008), (.07, 0, 0), (0, 4.8, 0)))]
# the desk, at his size. there is room under it for somebody small, and only from the front
dx, dy, dh = 6.4, .5, 1.12; LAY["desk"] = [dx, dy, dh]
A.box((3.0, 1.45, .10), (dx, dy, dh - .05), "timber", "#b08468", .02); W.quad((dx - 1.2, dy - .5, dh + .003), (2.4, 0, 0), (0, 1.0, 0), (0, 0, 1), "leather", "#3a2018")
for s in (-1, 1):
    A.box((.86, 1.30, dh - .12), (dx + s * 1.02, dy, (dh - .12) / 2), "timber", "#8a6248", .015); solid(dx + s * 1.02, dy, .55, .88, 1.32, 1.1)
    for k in range(3): A.box((.70, .03, .26), (dx + s * 1.02, dy + .655, .20 + k * .31), "timber", "#a87c5c", .01); P.ball(.026, (dx + s * 1.02, dy + .69, .20 + k * .31), 10, "brass", BRS)
A.box((1.20, .05, .16), (dx, dy - .62, dh - .18), "timber", "#a07a5c", .01); solid(dx, dy, 1.06, 3.0, 1.45, .30); LAY["under"] = [dx, dy + .05]
P.lathe([(0, 0), (.15, 0), (.16, .03), (.05, .06), (.035, .10), (.035, .30), (.05, .32)], 20, (dx - 1.1, dy + .25, dh), "brass", BRS); P.lathe([(.035, .50), (.06, .47), (.13, .38), (.20, .32), (.195, .325), (.10, .40), (0, .48)], 22, (dx - 1.1, dy + .25, dh), "paint", GRN); dyn("bulbsD").ball(.04, (dx - 1.1, dy + .25, dh + .38), 10, "bulbD", "#ffffff"); W.LAY["lamps"].append([dx - 1.1, dy + .25, dh + .40, "D"])
P.box((.44, .62, .05), (dx + .15, dy, dh + .03), "leather", "#5a1614", .006); P.box((.40, .56, .03), (dx + .15, dy, dh + .065), "paint", "#e4d8b8", .006); LAY["book"] = [dx + .15, dy, dh + .1]
P.cyl(.05, .07, (dx + .72, dy + .30, dh + .035), 16, "eye", "#101418"); P.tube([(dx + .72, dy + .30, dh + .06), (dx + .80, dy + .36, dh + .34)], [.004, .010], 6, "teeth", "#e8e0d0"); [P.box((.24, .32, .02), (dx - .55 + r.uniform(-.03, .03), dy - .30, dh + .012 + k * .02), "paint", "#d8ccb0", .002, Rz(r.uniform(-.2, .2))) for k in range(7)]
with P.at(T(dx + 1.05, dy - .25, dh)):                                                          # one of the dolls, on its own little stand
    P.box((.30, .20, .03), (0, 0, .015), "timber", bevel=.005)
    with P.at(T(0, 0, .03), S(1.7)):
        jf_body(P); [(P.at(T(s * .049, 0, .118)), jf_arm(P, s, False), P.stack.pop()) for s in (-1, 1)]
        with P.at(T(0, 0, .150)): jf_head(P, "asleep")
        with P.at(T(0, 0, .205)): jf_hat(P, "#2f6b3c")
# his chair
cx, cy = dx, dy + 1.75; LAY["chair"] = [cx, cy]
A.box((1.05, .95, .16), (cx, cy, .62), "leather", "#5a1c18", .05); A.box((1.05, .18, 1.55), (cx, cy + .46, 1.35), "leather", "#5a1c18", .06, Rx(-.10)); [A.box((.15, .90, .12), (cx + s * .56, cy, .98), "timber", "#6a4a38", .03) for s in (-1, 1)]; [A.box((.10, .10, .60), (cx + a * .46, cy + b * .40, .30), "timber", "#6a4a38", .012) for a in (-1, 1) for b in (-1, 1)]; [A.box((.10, .10, .40), (cx + a * .56, cy - .36, .80), "timber", "#6a4a38", .012) for a in (-1, 1)]; [P.ball(.017, (cx + (k - 4.5) * .10, cy + .36, 2.06), 8, "brass", BRS) for k in range(10)]; solid(cx, cy + .1, .8, 1.2, 1.05, 1.6)
# fireplace on the east wall, stockings with nothing in the toes
fx, fy = 12.2, .3; A.box((.50, .46, 1.35), (fx - .25, fy - .95, .675), "brick", "#8a7268", .02); A.box((.50, .46, 1.35), (fx - .25, fy + .95, .675), "brick", "#8a7268", .02); A.box((.50, 2.36, .40), (fx - .25, fy, 1.55), "brick", "#8a7268", .02); A.box((.72, 2.6, .10), (fx - .34, fy, 1.80), "timber", "#8a6248", .02); A.box((.40, 1.9, H - 1.85), (fx - .20, fy, (H + 1.85) / 2), "brick", "#7a6258", .02); W.quad((fx - .02, fy - .72, 0), (0, 1.44, 0), (0, 0, 1.35), (-1, 0, 0), "black", "#0c0806"); solid(fx - .25, fy, 1, .55, 2.4, 2.0)
g = dyn("fire", (fx - .24, fy, .14)); [g.ball(r.uniform(.05, .10), (r.uniform(-.10, .10), r.uniform(-.42, .42), r.uniform(-.02, .07)), 8, "ember", "#ffffff", None, (1, 1.3, .7)) for _ in range(22)]; [P.cyl(.055, .9, (fx - .24 + q, fy, .20 + abs(q) * .3), 9, "timber", "#2a1c14", Rx(pi / 2) @ Rz(.1)) for q in (-.09, .09)]; [A.box((.04, 1.2, .03), (fx - .45, fy, z), "iron", bevel=.004) for z in (.14, .28)]
for k, c in enumerate(("#8e1c18", "#2f6b3c", "#c8902c", "#8e1c18")): y = fy - .84 + k * .56; P.tube([(fx - .62, y, 1.72), (fx - .62, y, 1.46), (fx - .66, y - .01, 1.36), (fx - .72, y - .06, 1.32)], [.055, .052, .055, .040], 10, "felt", c); P.lathe([(.055, 0), (.068, .01), (.068, .07), (.055, .08)], 12, (fx - .62, y, 1.69), "felt", CR); P.text(("Oswin", "Hale", "Isolde", "Wren")[k], .055, .004, (fx - .70, y, 1.73), "paint", "#17110e", Rz(-pi / 2), font=FI)
# gloves: a hundred and thirty years of them, on pegs, west wall south part and south wall
LAY["gloves"] = [2.6, -4.05, 1.9]
def glove(x, y, z, F, k):
    c = ("#17110e", "#1c1512", "#120d0b")[k % 3]
    with P.at(T(x, y, z) @ F, S(.78)): P.box((.10, .05, .12), (0, -.045, .0), "leather", c, .02); [P.box((.021, .032, .10 - .012 * abs(j - 1.2)), (-.037 + j * .025, -.045, -.105), "leather", c, .009) for j in range(4)]; P.box((.024, .032, .08), (.062, -.045, -.02), "leather", c, .01, Ry(-.5)); P.box((.11, .055, .04), (0, -.045, .07), "felt", "#d8cfc0", .012); P.cyl(.006, .07, (0, -.03, .085), 6, "brass", BRS, Rx(pi / 2))
A.box((5.4, .05, 1.30), (2.5, -4.17, 2.02), "timber", "#5a4034", .012)
n = 0
for j in range(4):
    for i in range(18): x = .0 + i * .29; (glove(x, -4.13, 2.50 - j * .31, FN, n) if (i, j) != (17, 3) else None); n += 1; P.box((.09, .004, .028), (x, -4.142, 2.335 - j * .31), "brass", BRS, .001)
W.sign(T(2.5, -4.14, 2.80) @ FN, 1.7, .20, [("MY OWN HANDS", .12, 0)], GRN); LAY["peg"] = [.0 + 17 * .29, -4.05, 2.50 - 3 * .31]
# shelves of ledgers and unopened letters, south east
for x in (6.6, 8.1):
    A.box((1.35, .40, 2.5), (x, -4.0, 1.25), "timber", "#4a3428", .012); solid(x, -4.0, 1.2, 1.36, .42, 2.5)
    for j in range(5):
        A.box((1.30, .36, .03), (x, -3.92, .28 + j * .48), "timber", "#8a6248", .005); q = x - .60
        while q < x + .56: w = r.uniform(.035, .085); h = r.uniform(.26, .40); P.box((w, .24, h), (q + w / 2, -3.88, .30 + j * .48 + h / 2), "leather", ("#5a1c18", "#24402c", "#24324a", "#4a3a24")[r.integers(4)], .006, Ry(r.uniform(-.04, .04))); P.box((w * .7, .004, .03), (q + w / 2, -3.757, .30 + j * .48 + h * .7), "brass", BRS, .001); q += w + .006
for k in range(3):                                                                             # mail sacks: letters from children, never opened
    x, y = 11.2 - k * .1, -3.0 + k * .85 if k < 2 else 3.4; P.lathe([(0, 0), (.32, .02), (.38, .20), (.34, .48), (.25, .62), (.29, .72)], 18, (x, y, 0), "felt", "#8a7456", S(1, .9, 1), 9); [P.box((.15, .10, .008), (x + r.uniform(-.2, .2), y + r.uniform(-.2, .2), .62 + r.uniform(0, .10)), "paint", CR, .001, Rz(r.uniform(0, 3)) @ Rx(r.uniform(-.7, .7))) for _ in range(26)]; [P.box((.15, .10, .004), (x + r.uniform(-.6, .4), y + r.uniform(-.6, .6), .012 + _ * .0008), "paint", CR, .001, Rz(r.uniform(0, 3))) for _ in range(9)]; solid(x, y, .4, .62, .6, .8)
LAY["mail"] = [11.2, -3.0, .7]
# wardrobe, his coats, one with room in it
def cupboard(x, y, F, use=0):
    LW, LD, LH = .95, .62, 2.35; M = T(x, y, 0) @ F; c = "#6a4c38"
    with A.at(M): [A.box((.03, LD, LH), (k * (LW / 2 - .015), 0, LH / 2), "timber", c, .005) for k in (-1, 1)]; A.box((LW, .03, LH), (0, LD / 2 - .015, LH / 2), "timber", c, .004); A.box((LW + .07, LD + .06, .08), (0, 0, LH), "timber", c, .015); A.box((LW, LD, .07), (0, 0, .035), "timber", c, .006); A.tube([(-LW / 2, 0, 2.1), (LW / 2, 0, 2.1)], .014, 8, "brass", BRS)
    with P.at(M): P.tube([(-.30, .08, 2.06), (-.32, .10, 1.7), (-.30, .10, 1.0)], [.05, .10, .13], 10, "felt", "#8e1c18"); P.tube([(.32, .10, 2.06), (.33, .12, 1.7), (.31, .12, 1.0)], [.05, .09, .12], 10, "felt", "#8a2420")
    p = (M @ [0, 0, 0, 1])[:3]; h = (M @ [-LW / 2 + .02, -LD / 2 + .012, 0, 1])[:3]; f = M[:3, :3] @ [0, -1, 0]; LAY["lockers"].append([round(float(v), 3) for v in (p[0], p[1], math.atan2(-f[0], f[1]), h[0], h[1], math.atan2(M[1, 0], M[0, 0]))]); a, b = abs(F[0, 0]), abs(F[1, 0]); solid(x, y, LH / 2, LW * a + LD * b, LW * b + LD * a, LH)
cupboard(9.0, 4.06, FS)
g = dyn("locker_door", (0, 0, 0)); w = .95 - .05
for z0, z1 in ((.09, .94), (1.30, 2.32)): g.box((w, .024, z1 - z0), (w / 2, 0, (z0 + z1) / 2), "timber", "#7a5a44", .005); g.box((w - .20, .012, z1 - z0 - .16), (w / 2, -.016, (z0 + z1) / 2), "timber", "#8a6248", .006)
[g.box((.06, .024, .38), (.03 + k * (w - .06), 0, 1.12), "timber", "#7a5a44", .003) for k in (0, 1)]; [g.box((w - .09, .038, .011), (w / 2, 0, .968 + i * .058), "timber", "#5a4030", .002, Rx(.62)) for i in range(6)]; g.ball(.022, (w - .07, -.03, .86), 10, "brass", BRS)
# portrait of nobody over the shelves, a globe with one place on it, a coat stand
with P.at(T(0.35, 4.36, 2.05) @ FS):
    P.box((1.1, .04, 1.4), (0, 0, 0), "paint", "#15100d", .004); [P.box((.09, .09, 1.49), (s * .55, -.02, 0), "brass", "#8a6428", .02) for s in (-1, 1)]; [P.box((1.19, .09, .09), (0, -.02, s * .70), "brass", "#8a6428", .02) for s in (-1, 1)]; P.text("STAFF PHOTOGRAPH", .06, .004, (0, -.03, -.58), "paint", CR, font=FB)
    for k in range(11): x = -.42 + (k % 6) * .17 + (k > 5) * .08; z = -.25 + (k > 5) * .34; P.ball(.045, (x, -.028, z), 10, "paint", "#c8a890" if k != 8 else "#15100d", None, (.85, .2, 1.1)); P.box((.13, .012, .20), (x, -.026, z - .16), "paint", ("#4a5a3a", "#5a3a2a", "#2f4a5a")[k % 3], .02); k in (1, 4, 6, 8) or P.box((.10, .006, .030), (x, -.040, z + .01), "paint", "#0c0806", .001)
LAY["photo"] = [.35, 4.3, 2.0]; gx, gy = 1.2, -2.7; P.lathe([(0, 0), (.22, 0), (.20, .05), (.04, .09), (.035, .62), (.06, .66)], 18, (gx, gy, 0), "timber", "#8a6248"); P.ball(.30, (gx, gy, 1.02), 26, "paint", "#3a5464", Rx(.4)); P.tube([(gx + math.cos(a) * .34, gy, 1.02 + math.sin(a) * .34) for a in np.linspace(-1.5, 1.5, 15)], .012, 6, "brass", BRS); P.ball(.02, (gx, gy - .12, 1.297), 8, "paint", "#c0201a"); solid(gx, gy, .6, .5, .5, 1.2); LAY["globe"] = [gx, gy, 1.05]
tx, ty = 11.3, 2.6; P.lathe([(0, 0), (.24, 0), (.22, .05), (.04, .09), (.035, 2.0), (0, 2.04)], 16, (tx, ty, 0), "timber", "#6a4a38"); [P.tube([(tx, ty, 1.85), (tx + math.cos(a) * .14, ty + math.sin(a) * .14, 1.82), (tx + math.cos(a) * .19, ty + math.sin(a) * .19, 1.92)], .012, 6, "timber", "#6a4a38") for a in (0, 1.57, 3.14, 4.71)]; P.lathe([(0, .40), (.03, .36), (.09, .22), (.15, .06), (.17, 0)], 18, (tx - .16, ty, 1.86), "felt", "#8e1c18", Rx(.3), 9); solid(tx, ty, .9, .4, .4, 1.8)
# the long clock that is a door
g = dyn("clock_door", (CK[0] - .46, 4.36, 0)); g.box((.92, .10, 2.30), (.46, .02, 1.15), "timber", "#5a3c2c", .015); g.box((.60, .16, .30), (.46, -.05, .15), "timber", "#6a4a38", .015); g.box((.52, .14, 1.12), (.46, -.05, .90), "timber", "#6a4a38", .015); g.box((.36, .012, .86), (.46, -.127, .92), "eye", "#0c0a08", .004); g.box((.70, .18, .66), (.46, -.05, 1.86), "timber", "#6a4a38", .02); g.box((.84, .20, .10), (.46, -.05, 2.23), "timber", "#7a5a44", .02); g.cyl(.25, .02, (.46, -.145, 1.86), 34, "paint", "#efe6d0", Rx(pi / 2), .004)
for k in range(12): a = k * pi / 6; g.text(["XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI"][k], .058, .004, (.46 + math.sin(a) * .195, -.158, 1.86 + math.cos(a) * .195), "paint", "#17110e", Ry(a), font=FB)
g = dyn("clock_hour", (CK[0], 4.196, 1.86)); g.poly([(-.012, -.03), (.012, -.03), (.016, .08), (0, .125), (-.016, .08)], .006, (0, 0, 0), "black", "#0c0a08", None, .001); g = dyn("clock_min", (CK[0], 4.188, 1.86)); g.poly([(-.008, -.04), (.008, -.04), (.010, .14), (0, .185), (-.010, .14)], .006, (0, 0, 0), "black", "#0c0a08", None, .001); g.cyl(.014, .012, (0, -.004, 0), 12, "brass", BRS, Rx(pi / 2)); g = dyn("pendulum", (CK[0], 4.225, 1.32)); g.box((.012, .004, .62), (0, 0, -.31), "brass", BRS, .001); g.cyl(.075, .010, (0, 0, -.66), 22, "brass", BRS, Rx(pi / 2)); LAY["clock"] = [CK[0], 4.2, 1.86]
# the landing: the top of the stair
A.box((1.4, .10, 1.0), (11.3, -8.3, .5), "timber", "#a07a5c", .012); W.sign(T(10.2, -4.52, 2.78) @ FS, 1.5, .28, [("KNOCK. THEN WAIT.", .12, 0)], RD); A.box((.05, 2.6, .08), (8.9, -7.1, .92), "timber", "#a07a5c", .01); [A.box((.05, .05, .92), (8.9, -8.3 + k * .24, .46), "timber", ("#c84a3a", "#e8dcc4")[k % 2], .006) for k in range(11)]; solid(8.25, -7.1, .5, 1.35, 2.6, 1.0); W.quad((7.62, -8.38, .01), (1.26, 0, 0), (0, 2.58, 0), (0, 0, 1), "black", "#030202")
g = dyn("office_door", (10.2 - .63, -4.32, 0)); g.box((1.26, .06, 2.46), (.63, 0, 1.23), "timber", "#6a4836", .01); [g.box((.44, .02, .88), (x, s * .036, z), "timber", "#7a5a44", .012) for x in (.34, .92) for z in (.62, 1.80) for s in (-1, 1)]; [g.ball(.04, (1.16, s * .08, 1.12), 12, "brass", BRS) for s in (-1, 1)]; LAY["door"] = [10.2, -4.35]

# behind the clock: where he is put away ----------------------------------------------------------------------------------------------------------------------------------
bx, by = 6.9, 7.55; LAY["crate"] = [bx, by - .5, 1.3]
with A.at(T(bx, by, 0)):                                                                         # a packing case stood on end, lid off, straw the shape of a man
    A.box((1.60, .06, 2.60), (0, .72, 1.30), "pine", "#a8845c", .008); [A.box((.06, 1.40, 2.60), (s * .80, .02, 1.30), "pine", "#a8845c", .008) for s in (-1, 1)]; A.box((1.66, 1.46, .06), (0, .02, 2.62), "pine", "#a8845c", .008); A.box((1.60, 1.40, .08), (0, .02, .04), "pine", "#8a6c4c", .008); [A.box((.10, .08, 2.6), (s * .84, -.66, 1.30), "pine", "#8a6c4c", .008) for s in (-1, 1)]
with P.at(T(bx, by, 0)):
    n = 1500; t = r.random(n); s_ = np.where(r.random(n) < .5, -1, 1); wz = np.interp(t, [0, .10, .45, .68, .76, .80, .90, 1], [.25, .28, .42, .40, .16, .16, .15, .02]); Q = np.stack([s_ * np.clip(wz + np.abs(r.normal(0, .13, n)), 0, .76), r.uniform(.30, .66, n), .08 + t * 2.44], 1); strands(P, Q, norm(r.normal(0, 1, (n, 3)) * [1, .5, .8] + [0, -.4, .1]), np.tile([0, -1., 0], (n, 1)), r.uniform(.10, .26, n), r.uniform(.012, .022, n), 2, .3, .5, "#6a5428", "#c8a860", .25, "needle", .4); P.box((.7, .02, 2.1), (0, .66, 1.2), "felt", "#1c1410", .02); m = 260; Q = np.stack([r.uniform(-1.1, 1.0, m), r.uniform(-1.5, .5, m), r.uniform(.01, .05, m)], 1); strands(P, Q, norm(np.stack([r.normal(0, 1, m), r.normal(0, 1, m), 0 * Q[:, 0] + .05], 1)), np.tile([0, 0, 1.], (m, 1)), r.uniform(.1, .25, m), r.uniform(.012, .02, m), 2, .1, .3, "#6a5428", "#c8a860", .25, "needle", .6)
    [P.tube([(s * .74, -.35, z), (s * .55, -.55, z - .08), (s * .30, -.60, z - .25)], .022, 6, "leather", "#3a2418") for s in (-1, 1) for z in (1.75, 1.0)]
with P.at(T(bx - 1.62, by + .40, 1.34), Rz(.0), Ry(.05)): P.box((1.36, .05, 2.5), (0, 0, 0), "pine", "#a8845c", .008); [P.text(t, z_, .006, (0, -.03, z), "paint", "#17110e", font=FB) for t, z_, z in (("ONE SANTA", .17, .88), ("THIS WAY UP", .12, .60), ("wind yearly", .10, -.30), ("KEEP FROM FIRE", .10, -.50), ("do not let it ask", .075, -.90))]; [P.box((1.36, .03, .10), (0, -.03, z), "pine", "#8a6c4c", .006) for z in (-1.1, 1.12)]
solid(bx - .8, by + .2, 1.3, 3.2, 1.5, 2.6)
kx, ky = 8.36, 5.9; A.box((.06, 1.3, 1.5), (kx, ky, 1.45), "timber", "#5a4034", .012); W.sign(T(kx - .03, ky, 2.34) @ FW, .9, .18, [("KEYS", .11, 0)], RD); LAY["keys"] = [kx - .08, ky, 1.5]                  # one hook a year, and one very large empty one
for k in range(24): P.tube([(kx - .03, ky - .50 + (k % 8) * .143, 2.02 - (k // 8) * .20), (kx - .075, ky - .50 + (k % 8) * .143, 2.0 - (k // 8) * .20), (kx - .075, ky - .50 + (k % 8) * .143, 2.02 - (k // 8) * .20)], .005, 5, "brass", BRS); k % 5 or P.tube([(kx - .07, ky - .50 + (k % 8) * .143, 1.99 - (k // 8) * .20), (kx - .07, ky - .50 + (k % 8) * .143, 1.90 - (k // 8) * .20)], .006, 5, "steel")
P.box((.02, .95, .42), (kx - .035, ky, 1.12), "paint", "#c8b890", .004); [P.tube([(kx - .03, ky + s * .3, 1.20), (kx - .12, ky + s * .3, 1.18), (kx - .12, ky + s * .3, 1.23)], .011, 6, "brass", BRS) for s in (-1, 1)]; P.text("his", .10, .004, (kx - .05, ky, 1.02), "paint", "#17110e", Rz(-pi / 2), font=FI)
fxs = [(1.0, 8.1, "smile", 1), (1.75, 8.15, "stern", 1), (2.5, 8.1, "smile", 0), (3.2, 8.15, "asleep", 1)]; A.box((3.1, .55, .05), (2.1, 8.1, 1.05), "timber", "#8a6248", .01); [A.box((.06, .5, 1.03), (x, 8.1, .52), "timber", "#6a4a38", .01) for x in (.62, 2.1, 3.58)]; solid(2.1, 8.1, .6, 3.1, .56, 1.2); LAY["heads"] = [2.1, 7.9, 1.35]
for x, y, f, b in fxs:                                                                            # earlier heads
    with P.at(T(x, y, 1.075), Rz(r.uniform(-.25, .25)), S(6.0)): jf_head(P, f)
W.sign(T(2.1, 8.37, 1.85) @ FS, 1.4, .18, [("last year's", .10, 0)], GRN); P.lathe([(0, 0), (.09, 0), (.11, .06), (.10, .10), (.03, .11)], 16, (4.4, 5.1, .92), "brass", BRS); A.box((.7, .5, .06), (4.55, 5.05, .88), "timber", bevel=.01); [A.box((.05, .05, .86), (4.55 + a * .28, 5.05 + b * .18, .43), "timber", bevel=.008) for a in (-1, 1) for b in (-1, 1)]; solid(4.62, 5.05, .45, .6, .5, .9); LAY["side"] = [4.62, 5.08, .92]
A.box((.62, .04, 1.9), (.15, 4.78, 1.0), "timber", "#6a4a38", .01); P.box((.52, .012, 1.76), (.15, 4.808, 1.0), "felt", "#2a2018", .006)                    # a mirror with a cloth nailed over it

# the dock ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------
for x in np.arange(-11.6, -1, 2.1): A.box((.18, 16.8, .26), (x, 0, HD - .14), "timber", "#5a4638", .015)
g = dyn("roller", (-12.50, 0, 0)); n = 18; hh = 2.95; [g.box((.04, 3.14, hh / n - .012), (0, 0, (i + .5) * hh / n), "iron", "#a8a098", .012) for i in range(n)]; g.box((.07, 3.14, .10), (0, 0, .05), "paint", "#c8902c", .01); [A.box((.24, .14, 3.1), (-12.40, s * 1.68, 1.55), "iron", "#8a8078", .015) for s in (-1, 1)]; A.box((.44, 3.8, .44), (-12.28, 0, 3.22), "iron", "#7a706a", .04); W.floor(-13.2, -12.4, -1.6, 1.6, "concrete", "#a8a098", .001); P.box((.02, 3.4, 3.2), (-13.2, 0, 1.6), "black", "#04060a", .001); LAY["roller"] = [-12.5, 0, 3.2]
wx, wy = -12.18, 2.55; A.box((.34, .46, .60), (wx, wy, 1.15), "iron", "#8a8078", .03); solid(wx, wy, 1.0, .4, .5, 2); g = dyn("chainwheel", (wx + .22, wy, 1.15)); gear(g.at(Rz(pi / 2)), .24, 22, "#a86a2c", "iron", .035); g.stack.pop(); g.cyl(.018, .16, (.07, 0, .17), 10, "timber", "#c89a70", Ry(pi / 2)); LAY["crank"] = [wx + .25, wy, 1.15]; W.pipe([(wx, wy, 1.4), (wx, wy, 3.2), (wx, 1.9, 3.2)], .03); W.sign(T(-12.37, 3.5, 1.7) @ FE, .9, .42, [("DISPATCH", .11, .10), ("sent today", .055, -.03), ("0", .10, -.13)], "#24324a")
# the sleigh: painted, polished, never moved. hung on wires, like a thing in a theatre
SX, SYy = -6.3, .6; LAY["sleigh"] = [SX, SYy, 1.0]
with P.at(T(SX, SYy, .30), Rz(.06)):
    for s in (-1, 1):
        P.tube([(2.1, s * .72, .05), (-1.7, s * .72, .05), (-2.25, s * .72, .22), (-2.55, s * .72, .62), (-2.42, s * .72, .98), (-2.12, s * .72, .98), (-2.10, s * .72, .74)], .034, 9, "brass", "#c89a40"); [P.tube([(x, s * .72, .05), (x * .92, s * .58, .50)], .022, 7, "brass", BRS) for x in (-1.4, -.3, .8, 1.7)]
        P.poly([(-1.85, .50), (1.75, .50), (1.98, 1.05), (1.80, 1.75), (1.35, 1.82), (1.05, 1.30), (-.4, 1.12), (-1.45, 1.22), (-1.95, 1.62), (-2.18, 1.40), (-2.0, .85)], .07, (0, s * .62, 0), "paint", "#8e1c18", None, .012); P.tube([(-2.18, s * .665, 1.42), (-1.95, s * .665, 1.62), (-1.45, s * .665, 1.22), (-.4, s * .665, 1.12), (1.05, s * .665, 1.30), (1.35, s * .665, 1.82), (1.80, s * .665, 1.75)], .022, 7, "brass", "#c89a40")
    P.box((3.6, 1.2, .08), (-.05, 0, .52), "timber", "#6a4a38", .01); P.box((.9, 1.16, .30), (1.0, 0, .80), "leather", "#4a1c18", .05); P.box((.16, 1.16, .95), (1.48, 0, 1.30), "leather", "#4a1c18", .06, Ry(.12)); P.box((1.6, 1.1, .5), (-.8, 0, .80), "felt", "#8a7456", .14); [P.tube([(x, s * .62, 1.2), (x, s * .62, HD - .4)], .006, 4, "steel") for x in (-1.7, 1.5) for s in (-1, 1)]; P.box((.02, .30, .16), (2.03, 0, .86), "paint", CR, .002); [P.text(t, .045, .003, (2.045, 0, z), "paint", "#17110e", Rz(pi / 2), font=FB) for t, z in (("PROPERTY OF", .895), ("THE THEATRE ROYAL", .835))]
solid(SX, SYy, .9, 4.4, 1.5, 1.8, .06); LAY["label"] = [SX + 2.05, SYy + .1, 1.16]
# sacks of toys that came back, crates, and three presents big enough for a person
def crate(x, y, s, h, rz=0, lab=None, z=0):
    with A.at(T(x, y, z), Rz(rz)): A.box((s, s, h), (0, 0, h / 2), "pine", "#a8845c", .01); [A.box((s + .04, .09, .05), (0, 0, q), "pine", "#8a6c4c", .006) for q in ()]; [A.box((s + .03, s + .03, .08), (0, 0, q), "pine", "#8a6c4c", .008) for q in (.05, h - .05)]; [A.box((.08, s + .035, h - .1), (k * (s / 2 - .06), 0, h / 2), "pine", "#8a6c4c", .006) for k in (-1, 1)]
    if lab: P.text(lab, .11, .004, tuple((T(x, y, z) @ Rz(rz) @ [0, -s / 2 - .025, h / 2, 1])[:3]), "paint", "#17110e", Rz(rz), font=FB)
    z or solid(x, y, h / 2, s + .04, s + .04, h, rz)
for q in [(-2.2, -6.9, 1.2, 1.1, .1, "RETURNS"), (-3.6, -7.3, 1.0, 1.0, -.15, "RETURNS"), (-10.9, -6.9, 1.3, 1.2, .2, "RETURNS"), (-9.4, -7.5, 1.0, .9, -.1, None), (-2.0, 5.2, 1.1, 1.0, -.1, "RETURNS"), (-11.2, 6.7, 1.2, 1.1, .1, "RETURNS"), (-9.8, 7.4, 1.0, 1.0, -.2, None), (-10.6, -3.6, 1.0, .95, .3, None), (-2.3, -3.2, 1.0, 1.0, .2, None)]: crate(*q)
crate(-2.3, -6.95, .9, .8, .4, None, 1.1); crate(-11.0, 6.7, .8, .7, -.3, None, 1.1)
[P.lathe([(0, 0), (.40, .02), (.48, .25), (.42, .62), (.28, .82), (.34, .95)], 18, (x, y, 0), "felt", "#7a2620", S(1, .92, 1), 9) or solid(x, y, .5, .8, .75, 1.0) for x, y in ((-5.6, 6.9), (-4.6, 7.4), (-6.6, 7.5), (-6.0, -6.9))]; [gift(P.at(T(-5.6 + r.uniform(-1.6, 1.2), 6.0 + r.uniform(-.3, .3), 0), Rz(r.uniform(0, 3))), r, tuple(r.uniform(.14, .26, 3))) or P.stack.pop() for _ in range(9)]
bigs = [(-8.6, 5.2, "MARNIE", "#2f6b3c", "#c8902c"), (-7.3, 5.5, "TOBIAS", "#24324a", "#d8ccb0"), (-9.4, 4.0, "PIP", "#8e1c18", "#d8ccb0")]; LAY["tags"] = [[x, y - .55, 1.0, n] for x, y, n, *_ in bigs]
for x, y, n, c, q in bigs:
    with P.at(T(x, y, 0), Rz(r.uniform(-.2, .2))): P.box((.86, .80, 1.30), (0, 0, .65), "paint", c, .012); P.box((.875, .10, 1.312), (0, 0, .656), "felt", q, .004); P.box((.10, .815, 1.312), (0, 0, .656), "felt", q, .004); P.box((.90, .84, .16), (0, 0, 1.28), "paint", c, .012); [P.tube([(math.cos(a) * .22 * math.sin(t * pi), math.sin(a) * .22 * math.sin(t * pi), 1.38 + .16 * math.sin(t * 2 * pi) * (t < .5) + .02 * (t > .5)) for t in np.linspace(0, 1, 11)], .018, 6, "felt", q) for a in (.5, 2.6, 3.7, 5.8)]; P.box((.26, .008, .15), (.18, -.425, .98), "paint", CR, .002, Ry(.12)); P.text(n, .065, .003, (.18, -.431, .98), "paint", "#17110e", Ry(.12), font=FB); [P.cyl(.012, .02, (-.25 + k * .1, -.405, .35), 8, "black", "#050403", Rx(pi / 2)) for k in range(3)]
    solid(x, y, .7, .9, .84, 1.4)
P.lathe([(0, .003), (.18, .002), (.30, 0)], 20, (-9.4, 3.35, .008), "wet", "#2a0705", S(1, .6, 1)); W.beacon(-12.1, -2.3, 3.0); W.beacon(-1.1, -5.2, 3.0); W.beacon(-6.4, 8.2, 3.4)
[P.box((.30, .10, .008), (-12.0 + k * .02, y, .01), "snow", "#ffffff", .003) for k, y in ()]; [P.lathe([(0, .05), (R_ * .6, .03), (R_, 0)], 14, (-12.1 + r.uniform(-.1, .5), r.uniform(-1.3, 1.3), 0), "snow", "#ffffff", S(.7, 1.3, 1)) for R_ in r.uniform(.12, .42, 9)]      # snow that has blown in under the door
for x, y in ((4.0, -.2), (8.4, -.2)): W.lamp(x, y, 2.75, "A", H, "#6a2a22")
W.lamp(10.4, -6.4, 2.6, "A", H, "#6a2a22"); W.lamp(3.4, 6.3, 2.25, "B", HB, "#2a2a28"); W.lamp(-9.2, -3.2, 3.6, "C", HD); W.lamp(-4.0, -3.2, 3.6, "C", HD); W.lamp(-9.2, 3.0, 3.6, "C", HD); W.lamp(-3.6, 3.6, 3.6, "C", HD); W.beacon(-.2, -3.3, 3.1); W.beacon(12.0, -6.4, 2.9)
W.save()

def lights(k):
    add = lambda *a, **q: bakery.lamp(k, *a, **q)
    for x, y, z, b in LAY["lamps"]:
        if b == k: add("SPOT", (x, y, z - .07), {"A": 90, "B": 46, "C": 150, "D": 18}[k], .06, (0, 0, -1), spot_size=2.8, spot_blend=.6)
    if k == "D": add("AREA", (fx - .52, fy, .42), 42, (.9, .4), (-1, 0, .15)); add("POINT", (dx - 1.1, dy + .25, dh + .30), 5, .04)
    if k == "M": add("AREA", (-12.2, 0, 1.5), 60, (3, 2.6), (1, 0, .1)); [add("AREA", (x, y, z), e, (a, b), (0, 0, -1)) for x, y, z, a, b, e in ((5.8, .1, 3.5, 11, 7, 24), (9.9, -6.4, 3.5, 3.6, 3, 7), (3.9, 6.5, 2.8, 7, 3, 8), (-6.6, 0, 4.9, 10, 15, 60))]
    if k == "E": [add("POINT", (x + (.2 if x < -11 or -1 < x < 0 else -.2 if x > 11 else -.2 if x > -2 else 0), y - (.2 if y > 8 else 0), z), 26, .05) for x, y, z in LAY["beacons"]]
MODE = sys.argv[1] if len(sys.argv) > 1 else "build"
if MODE == "preview":
    bakery.scene(A, P, W.D, False); [lights(g_) for g_ in "ABCDM"]
    for o in bpy.data.objects:
        if o.name.startswith("L_"): o.data.color = col({"D": "#ff9a50", "M": "#7a9af0"}.get(o.name[2], "#ffc27a"))
    [o.__setattr__("hide_render", True) for n in ("locker_door", "bulbsA", "bulbsB", "bulbsC", "bulbsD") for o in bpy.data.objects if o.name == n]
    V_ = [((10.2, -3.8, 1.2), (4.5, 2.5, 1.3), 17), ((3.6, 2.2, 1.2), (3.6, 4.4, 1.3), 24), ((6.4, -2.6, 1.15), (6.4, 3, 1.0), 20), ((3.0, -1.2, 1.3), (2.8, -4.2, 1.9), 22), ((8.4, 1.6, 1.3), (12, .2, 1.0), 20), ((3.6, 5.0, 1.2), (7.2, 7.6, 1.3), 17), ((5.6, 5.4, 1.2), (1.5, 8.2, 1.2), 19), ((-1.4, 6.4, 1.0), (-8, -1, 1.2), 17), ((-2.0, -1.6, 1.3), (-8, 1.8, 1.1), 18), ((-7.6, 2.6, 1.2), (-9, 5.4, .8), 22), ((-9.0, .2, 1.3), (-12.4, .8, 1.5), 18), ((10.2, -7.9, 1.2), (10.2, -4.4, 1.5), 20)]
    for i in [int(c_, 16) for c_ in sys.argv[3]]: render(sys.argv[2] + f"{i}.png", *V_[i], size=(800, 450), world=(.05, .05, .055), exposure=1.0)
if MODE == "bake": bakery.bake("office", A, P, W.D, lights, int(sys.argv[2]), int(sys.argv[3]), ("roller", "clock_door", "clock_hour", "clock_min", "pendulum", "office_door", "locker_door", "chainwheel", "pane"))
