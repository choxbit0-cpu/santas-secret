"""The house Wren and Pip grew up in: one hall with a corner in it, between two identical lobbies, so that walking out of the end walks in
at the beginning. Part of the sleep between Shifts 3 and 4.   usage: home.py build | preview <prefix> <views> | bake <res> <spp>     then: pack.py 96 home"""
import sys
from kit import *
import bakery
W = Area("home", pics=[]); A, P, solid, dyn, LAY = W.A, W.P, W.solid, W.dyn, W.LAY; r = np.random.default_rng(24)
H, DW, DH, BRS, INK = 2.2, .90, 1.88, "#a8803c", "Inkfree.ttf"; CE = ("plaster", "#8a7e6a"); WOOD = "#7a5844"
WALL = [(.78, "timber", "#8a6248"), (9, "plaster", "#6f7c58")]; NURS = [(.78, "timber", "#a88a68"), (9, "plaster", "#7c8c98")]
# hall x -.85...85, y -3..5, then east x .85..9, y 3.3..5.   bedroom x 3.6..7.2, y 5.3..8.3.   a dark gap behind the kitchen door
KY, FX, BX = -.4, 3.4, 5.4                                                       # kitchen door, front door, bedroom door
W.walls(-.85, .85, -3, 5, H, WALL, dict(S=[(0, DW, 0, DH)], E=[(4.15, 1.7, 0, 9)], W=[(KY, DW, 0, DH), (2.4, .8, .92, 1.76)]), CE); W.floor(-.85, .85, -3, 5, "floor", "#c0a088")
W.walls(.85, 9, 3.3, 5, H, WALL, dict(W=[(4.15, 1.7, 0, 9)], E=[(4.15, DW, 0, DH)], S=[(FX, 1.0, 0, 1.96)], N=[(BX, DW, 0, DH)]), CE); W.floor(.85, 9, 3.3, 5, "floor", "#c0a088")
W.walls(3.6, 7.2, 5.3, 8.3, H, NURS, dict(S=[(BX, DW, 0, DH)], N=[(5.4, 1.0, .92, 1.76)]), CE); W.floor(3.6, 7.2, 5.3, 8.3, "pine", "#a88a6c")
W.walls(-2.3, -1.15, -1.1, .3, H, [(9, "plaster", "#2a241e")], dict(E=[(KY, DW, 0, DH)]), ("plaster", "#1a1612")); W.floor(-2.3, -1.15, -1.1, .3, "floor", "#5a4a40")
W.frame(-1, KY, DW, DH, 1, .34, WOOD, "timber", "floor"); W.frame(BX, 5.15, DW, DH, 0, .34, WOOD, "timber", "floor"); W.frame(9.15, 4.15, DW, DH, 1, .34, WOOD, "timber", "floor"); W.frame(0, -3.15, DW, DH, 0, .34, WOOD, "timber", "floor")

def leaf(g, c="#6a4836", knob=1):
    """A door, hinged at x 0, reaching to +x, both faces alike."""
    g.box((DW - .02, .05, DH - .01), (DW / 2, 0, DH / 2), "timber", c, .008); [g.box((.30, .014, h), (x, s * .029, z), "timber", "#8a6248", .010) for x in (.25, DW - .25) for z, h in ((.48, .62), (1.32, .78)) for s in (-1, 1)]; [g.ball(.032, (DW - .09, s * .065, .92), 12, "brass", BRS) for s in (-1, 1)]; [g.box((.05, .006, .16), (DW - .09, s * .028, .90), "brass", BRS, .002) for s in (-1, 1)]
def lobby(M):
    """Local frame: walk in at y 0, out at y 1.6. Built twice, exactly the same."""
    k = len(W.COL)
    with A.at(M), P.at(M):
        W.walls(-.85, .85, 0, 1.6, H, WALL, dict(N=[(0, DW, 0, DH)], S=[(0, DW, 0, DH)]), CE); W.floor(-.85, .85, 0, 1.6, "floor", "#a88c78"); W.quad((-.42, .1, .006), (.84, 0, 0), (0, 1.4, 0), (0, 0, 1), "felt", "#4a1614", P)
        with P.at(T(-.83, .8, 1.30) @ FE): P.box((.34, .02, .42), (0, 0, 0), "paint", "#c8b890", .003); [P.box((.045, .035, .50), (s * .19, 0, 0), "timber", "#5a4034", .006) for s in (-1, 1)]; [P.box((.42, .035, .045), (0, 0, s * .23), "timber", "#5a4034", .006) for s in (-1, 1)]; P.text("HOME", .075, .003, (0, -.014, .06), "paint", "#7a1a16", font=FB); P.text("sweet", .05, .003, (0, -.014, -.04), "paint", "#24402c", font=FI)
        P.box((.05, .10, .16), (.825, .8, 1.50), "brass", BRS, .006); P.lathe([(.035, 0), (.075, .02), (.10, .13)], 16, (.76, .8, 1.50), "paint", "#c8a878")
    del W.COL[k:]
    q = lambda *b: (lambda p, a, c: solid(p[0], p[1], b[2], b[3] * a + b[4] * c, b[3] * c + b[4] * a, b[5]))((M @ [b[0], b[1], 0, 1])[:3], abs(M[0, 0]), abs(M[1, 0]))
    [q(s * 1.0, .8, 1.8, .3, 2.0, 3.6) for s in (-1, 1)]; W.LAY.setdefault("lob", []).append([round(float(v), 3) for v in (M @ [.70, .8, 1.62, 1])[:3]])
MA, MB = T(0, -4.9, 0), T(9.3, 4.15, 0) @ Rz(-pi / 2); lobby(MA); lobby(MB); solid(0, -5.05, 1.8, 2, .3, 3.6); solid(11.05, 4.15, 1.8, .3, 2, 3.6)
for M in (T(-DW / 2, -5.02, 0), T(11.02, 4.15 + DW / 2, 0) @ Rz(-pi / 2)):
    with P.at(M): leaf(P)
for M in (T(0, -5.0, 0), T(11.0, 4.15, 0) @ Rz(-pi / 2)):
    with A.at(M): [A.box((.12, .24, DH + .06), (k * (DW / 2 + .05), 0, DH / 2), "timber", WOOD, .012) for k in (-1, 1)]; A.box((DW + .30, .26, .16), (0, 0, DH + .08), "timber", WOOD, .015)
leaf(dyn("door_a", (-DW / 2, -3.15, 0))); g = dyn("door_b", (9.15, 4.15 + DW / 2, 0)); leaf(g.at(Rz(-pi / 2))); g.stack.pop(); g = dyn("door_kitchen", (-1.0, KY - DW / 2, 0)); leaf(g.at(Rz(pi / 2)), "#5a4030"); g.stack.pop(); leaf(dyn("door_bed", (BX - DW / 2, 5.15, 0)), "#7c8c98")
LAY["doors"] = dict(a=[0, -3.15, 0], b=[9.15, 4.15, 1], kitchen=[-1.0, KY, 1], bed=[BX, 5.15, 0])

# the front door: boards round a small frosted pane, with room between the two for somebody's shadow
with P.at(T(FX, 3.3, 0) @ FN):
    w, h, z = 1.0, 1.96, 1.42; gw, gh = .44, .54
    [P.box(((w - gw) / 2, .05, h), (s * (w + gw) / 4, .10, h / 2), "timber", "#7a1f1a", .006) for s in (-1, 1)]; P.box((gw, .05, z - gh / 2), (0, .10, (z - gh / 2) / 2), "timber", "#7a1f1a", .006); P.box((gw, .05, h - z - gh / 2), (0, .10, (h + z + gh / 2) / 2), "timber", "#7a1f1a", .006); [P.box((gw + .06, .03, .035), (0, .068, z + s * gh / 2), "timber", "#5a1612", .006) for s in (-1, 1)]; [P.box((.035, .03, gh + .06), (s * gw / 2, .068, z), "timber", "#5a1612", .006) for s in (-1, 1)]; [P.box((.016, .02, gh), (0, .072, z), "timber", "#5a1612", .003)]
    P.box((.36, .016, .105), (0, .070, .80), "brass", BRS, .006); P.box((.27, .006, .050), (0, .060, .80), "black", "#020101", .001); P.ball(.035, (.40, .04, .95), 12, "brass", BRS); P.box((.10, .02, .03), (-.32, .066, 1.62), "steel", bevel=.004); P.box((.44, .02, .03), (.24, .066, 1.76), "steel", bevel=.004); P.box((1.1, .5, .014), (0, -.36, .008), "felt", "#5a4a34", .005); P.text("WELCOME", .13, .003, (0, -.36, .017), "paint", "#17110e", Rx(-pi / 2), font=FB)
W.frame(FX, 3.15, 1.0, 1.96, 0, .32, "#5a4034", "timber", "floor"); solid(FX, 3.15, 1, 1.1, .3, 2); LAY["front"] = [FX, 3.3]; LAY["slot"] = [FX, 3.24, .80]
dyn("glass", (FX, 3.09, 1.42)).box((1.0, .01, .60), (0, 0, 0), "bulbC", "#ffffff", .001)
g = dyn("shade", (FX, 3.135, 1.42)); g.poly([(-.44, -.34), (-.40, -.20), (-.24, -.12), (-.10, -.10), (-.115, -.02), (-.135, .04), (-.13, .10), (-.10, .16), (-.04, .24), (.04, .27), (.12, .23), (.17, .12), (.155, .10), (.12, .13), (.12, .04), (.105, -.03), (.09, -.10), (.24, -.12), (.40, -.20), (.44, -.34)], .008, (0, 0, 0), "black", "#020101", None, .001)
g = dyn("fingers", (FX, 3.20, .80)); [g.tube([(-.085 + k * .052, -.10, .008), (-.085 + k * .053, .05, .010), (-.085 + k * .054, .115, -.006), (-.085 + k * .055, .145, -.045 - .004 * (k in (1, 2)))], [.021, .021, .019, .013], 12, "leather", "#0e0b0a") for k in range(4)]
g = dyn("tape", (FX, 3.255, .80)); g.box((.022, 1.0, .0015), (0, .5, 0), "paint", "#e0c060", .0003); [g.box((.012 if k % 5 else .022, .003, .002), (0, k * .02, .0006), "paint", "#17110e", .0002) for k in range(1, 50)]

# paper on the walls: small faded flowers, and a rail
def sprigs(o, u, L, n, z0=.86, z1=2.1):
    o, u, n = np.array(o, float), np.array(u, float), np.array(n, float)
    for i in range(int(L / .17)):
        for j in range(int((z1 - z0) / .19)):
            c = o + u * ((i + .5) * .17) + [0, 0, z0 + (j + .5 * (i % 2)) * .19] + n * .002
            if any(abs(c[0] - a) < q and abs(c[1] - b) < q2 and c[2] < zt for a, b, q, q2, zt in ((-.85, KY, .2, .62, 2.05), (-.85, 2.4, .2, .5, 1.9), (FX, 3.3, .7, .2, 2.15), (BX, 5, .62, .2, 2.05))): continue
            V = np.array([c - u * .022, c - [0, 0, .034], c + u * .022, c + [0, 0, .034]]); P.add(V, np.tile(n, (4, 1)), np.zeros((4, 2)), col("#b8a070" if (i + j) % 3 else "#a8584a"), [(0, 1, 2), (0, 2, 3)] if np.cross(u, [0, 0, 1]) @ n > 0 else [(0, 2, 1), (0, 3, 2)], "paint")
sprigs((.85, -3, 0), (0, 1, 0), 6.3, (-1, 0, 0)); sprigs((-.85, -3, 0), (0, 1, 0), 8, (1, 0, 0)); sprigs((-.85, 5, 0), (1, 0, 0), 9.85, (0, -1, 0)); sprigs((.85, 3.3, 0), (1, 0, 0), 8.15, (0, 1, 0))
def rail(a, b, c, d, z=.79):
    L = max(b - a, d - c); A.box((max(b - a, .045), max(d - c, .045), .055), ((a + b) / 2, (c + d) / 2, z), "timber", "#a07a5c", .01)
[rail(*q) for q in ((.835, .835, -3, 3.3), (-.835, -.835, -3, KY - .57), (-.835, -.835, KY + .57, 5), (-.85, BX - .57, 4.985, 4.985), (BX + .57, 9, 4.985, 4.985), (.85, FX - .62, 3.315, 3.315), (FX + .62, 9, 3.315, 3.315))]
W.quad((-.42, -2.9, .006), (.84, 0, 0), (0, 6.55, 0), (0, 0, 1), "felt", "#5a1a18", P); W.quad((1.1, 3.74, .006), (7.8, 0, 0), (0, .82, 0), (0, 0, 1), "felt", "#5a1a18", P)

# coats, boots, the wireless
A.box((.05, 1.05, .12), (.825, -1.75, 1.30), "timber", "#a07a5c", .01); [P.tube([(.80, y, 1.31), (.74, y, 1.30), (.73, y, 1.34)], .010, 6, "brass", BRS) for y in (-2.12, -1.75, -1.38)]; LAY["pegs"] = [.80, -1.75, 1.2]
def coat(g, c, q): g.tube([(0, 0, .02), (-.02, 0, -.06), (-.045, 0, -.20), (-.05, 0, -.42), (-.05, 0, -.56)], [.03, .085, .115, .135, .155], 16, "felt", c); [g.tube([(-.02, s * .07, -.06), (-.05, s * .14, -.22), (-.05, s * .15, -.40)], [.045, .042, .040], 10, "felt", c) for s in (-1, 1)]; [g.ball(.045, (-.05, s * .15, -.41), 10, "felt", q, None, (1, 1, .6)) for s in (-1, 1)]; g.lathe([(.158, 0), (.166, .02), (.158, .045)], 18, (-.05, 0, -.57), "felt", q); [g.ball(.012, (-.165, 0, -.24 - k * .10), 8, "brass", BRS) for k in range(3)]
def boots(g): [g.tube([(-.12, s * .055, -1.12), (-.12, s * .055, -1.26), (-.20, s * .055, -1.27)], [.036, .040, .034], 9, "leather", "#3a241c") for s in (-1, 1)]
g = dyn("coat_wren", (.76, -2.12, 1.32)); coat(g, "#8c2420", "#e8dcc0"); boots(g); g = dyn("coat_pip", (.76, -1.38, 1.32)); coat(g, "#2b4560", "#d8c48e"); boots(g); [P.text(t, .06, .003, (.797, y, 1.42), "paint", "#e8dcc0", Rz(-pi / 2), font=FI) for t, y in (("Wren", -2.12), ("Pip", -1.38))]
ty = 1.2; A.box((.34, .72, .04), (.66, ty, .66), "timber", "#a07a5c", .01); [A.box((.04, .04, .64), (.66 + a * .14, ty + b * .32, .32), "timber", "#8a6248", .008) for a in (-1, 1) for b in (-1, 1)]; solid(.68, ty, .5, .36, .74, 1.0); LAY["radio"] = [.66, ty, .84]
with P.at(T(.66, ty, .68), Rz(-pi / 2)): P.poly([(-.19, 0), (.19, 0), (.19, .20), (.14, .30), (.06, .355), (0, .365), (-.06, .355), (-.14, .30), (-.19, .20)], .20, (0, 0, 0), "timber", "#a87850", None, .012); P.box((.26, .006, .15), (0, -.103, .22), "felt", "#8a6a34", .002); [P.box((.012, .012, .15), (k * .05, -.106, .22), "timber", "#6a4836", .002) for k in (-2, -1, 0, 1, 2)]; [P.cyl(.018, .02, (s * .12, -.108, .065), 12, "brass", BRS, Rx(pi / 2)) for s in (-1, 1)]
dyn("bulbsD").box((.004, .13, .035), (.555, ty, .745), "bulbD", "#ffffff", .001)
# photographs: the four of them. later there are five
def child(g, x, z, k, c, hd="#d8ac8c"): g.box((.075 * k, .006, .13 * k), (x, -.017, z - .10 * k), "paint", c, .012); g.ball(.033 * k, (x, -.018, z), 10, "paint", hd, None, (.9, .25, 1.1), 0); [g.box((.006, .004, .009), (x + s * .012 * k, -.027, z + .004), "paint", "#0c0806", .001) for s in (-1, 1)]
PIX = [((.85, -.55, 1.42), FW), ((.85, 2.45, 1.38), FW), ((-.85, -2.0, 1.40), FE), ((-.85, 1.2, 1.40), FE), ((1.75, 5, 1.40), FS), ((3.3, 5, 1.42), FS), ((7.4, 5, 1.40), FS), ((1.9, 3.3, 1.38), FN), ((5.6, 3.3, 1.42), FN), ((7.3, 3.3, 1.38), FN)]
gb, gc = dyn("pics_b"), dyn("pics_c")
for i, (p, F_) in enumerate(PIX):
    M = T(*p) @ F_; LAY["pics"].append([float(v) for v in p])
    with P.at(M): P.box((.42, .012, .32), (0, -.006, 0), "paint", "#a89878", .002); [P.box((.035, .035, .39), (s * .22, -.012, 0), "timber", "#5a4034", .006) for s in (-1, 1)]; [P.box((.47, .035, .035), (0, -.012, s * .17), "timber", "#5a4034", .006) for s in (-1, 1)]; child(P, -.115, .055, 1.25, "#4a5a3a"); child(P, .115, .045, 1.2, "#7a4a3a"); child(P, -.035, -.025, .85, "#8c2420"); child(P, .042, -.015, .92, "#2b4560")
    with gb.at(M): k = .8 + .07 * i; gb.box((.10 * k, .006, .22), (0, -.0135, -.02), "paint", "#8e1c18", .015); gb.ball(.034 * k, (0, -.016, .108), 10, "paint", "#d8ccb8", None, (.9, .25, 1.2), 0); [gb.ball(.0085 * k, (s * .013 * k, -.0265, .113), 8, "paint", "#060404", None, (1, .4, 1.2), 0) for s in (-1, 1)]; gb.box((.10 * k, .006, .026), (0, -.0165, .148), "paint", "#e8dcc0", .008)
    with gc.at(M): [gc.box((.075, .003, .006), (.042 + r.uniform(-.01, .01), -.031 - q * .0008, -.015 + r.uniform(-.022, .022)), "paint", "#060404", .0008, Ry(r.uniform(-.9, .9))) for q in range(11)]; gc.poly([(.002, -.035), (.014, -.12), (.022, -.035)], .003, (.012, -.026, 0), "paint", "#3a0806", None, .0006)
# writing that was not there before
def scrawl(g, t, z_, M, c="#4a0a08", a=0): g.text(t, z_, 0, tuple(M[:3, 3]), "wet", c, np.block([[M[:3, :3], np.zeros((3, 1))], [np.zeros((1, 3)), np.ones((1, 1))]]) @ Ry(a), font=INK, res=1)
g = dyn("words_a"); scrawl(g, "don't turn round", .44, T(.842, .55, 1.52) @ FW, a=.03); scrawl(g, "DON'T TURN ROUND", .30, T(1.9, 4.992, 1.42) @ FS, a=-.04)
for k in range(24): x = r.uniform(2.9, 8.4); z = r.uniform(.95, 2.0); (abs(x - BX) < .75 and z < 2) or scrawl(g, "dont turn round", r.uniform(.07, .15), T(x, 4.991 - k * .00006, z) @ FS, a=r.uniform(-.15, .15))
for k in range(15): x = r.uniform(4.4, 8.4); scrawl(g, "dont", r.uniform(.12, .30), T(x, 3.309 + k * .00006, r.uniform(.95, 2.0)) @ FN, a=r.uniform(-.3, .3))
g = dyn("words_b"); scrawl(g, "you said my name", .34, T(2.2, 4.992, 1.45) @ FS, a=.03)
# the tree in the corner, and one present each
tx, ty = -.44, 4.58; P.cyl(.035, .3, (tx, ty, .15), 10, "timber"); P.lathe([(0, 0), (.13, 0), (.15, .15), (.14, .16), (0, .15)], 18, (tx, ty, 0), "paint", "#8e1f1a"); solid(tx, ty, .7, .56, .56, 1.4); LAY["tree"] = [tx, ty]
n = 2600; h = r.random(n) ** 1.3; a = r.uniform(0, 2 * pi, n); rad = (.42 * (1 - h) ** .85 + .02) * (.62 + .38 * (1 - (h * 7) % 1)) * r.uniform(.35, 1, n) ** .35; Q = np.stack([tx + np.cos(a) * rad, ty + np.sin(a) * rad, .24 + h * 1.18 - rad * .16], 1); d = np.stack([np.cos(a), np.sin(a), 0 * a - .25], 1); strands(P, Q - d * .03, norm(d + r.normal(0, .35, (n, 3))), norm(d + [0, 0, .7]), r.uniform(.06, .11, n), r.uniform(.045, .07, n), 2, .15, .12, "#0a1c0d", "#35602f", .3, "needle", .6); xg = dyn("xmas_l")
for i in range(46): hh = r.random() ** 1.2; a = r.uniform(0, 2 * pi); R_ = (.42 * (1 - hh) ** .85 + .02); p = (tx + math.cos(a) * R_, ty + math.sin(a) * R_, .25 + hh * 1.1 - R_ * .1); (P.ball(r.uniform(.016, .024), p, 10, "wet", ("#8e1c18", "#c8982c", "#d8ccb0")[i % 3]) if i % 2 else xg.ball(.011, p, 6, "xmas", ("#ff6a4a", "#ffd070", "#70c0ff", "#80e080")[i // 2 % 4], var=0))
P.poly([(math.sin(k * pi / 5) * (.07 if k % 2 == 0 else .03), math.cos(k * pi / 5) * (.07 if k % 2 == 0 else .03)) for k in range(10)], .02, (tx, ty, 1.50), "brass", "#f0c050", Rz(.8), .004)
for n_, x, y, a, s in (("gift_wren", -.02, 4.72, .3, (.20, .16, .12)), ("gift_pip", -.62, 4.12, -.5, (.16, .20, .16))): g = dyn(n_, (x, y, 0)); gift(g.at(Rz(a)), r, s); g.stack.pop()

# the bedroom
def bed(cx, cy, quilt, name):
    with A.at(T(cx, cy, 0)): [A.box((.07, .07, h), (sx * .36, y, h / 2), "timber", "#e0b890", .012) for sx in (-1, 1) for y, h in ((.62, .86), (-.62, .52))]; A.box((.70, .04, .38), (0, .62, .60), "pine", "#b07c50", .01); A.box((.70, .04, .20), (0, -.62, .38), "pine", "#b07c50", .01); [A.box((.04, 1.24, .13), (sx * .35, 0, .26), "pine", "#b07c50", .008) for sx in (-1, 1)]
    with P.at(T(cx, cy, 0)): P.box((.64, 1.18, .13), (0, 0, .35), "felt", "#d8ccb0", .045); P.box((.46, .22, .10), (0, .44, .455), "felt", "#eee4cc", .045); P.cloth(lambda u, v: ((u - .5) * .80, .30 - v * .92, .435 + .018 * np.sin(u * 9 + v * 4) * np.sin(v * 7) - .20 * np.maximum(np.abs(u - .5) * 2 - .82, 0) / .18), 30, 26, "felt", quilt, .02, 0, lambda u, v: np.where(((np.floor(u * 6) + np.floor(v * 7)) % 2)[..., None] > 0, col(quilt), col("#e0d0ac") * .85)); P.text(name, .07, .004, (0, .594, .68), "paint", "#17110e", font=FI)
    solid(cx, cy, .3, .82, 1.36, .6)
bed(4.15, 7.58, "#8c2420", "Wren"); bed(6.65, 7.58, "#2b4560", "Pip"); LAY["beds"] = dict(wren=[4.15, 7.58], pip=[6.65, 7.58])
A.box((.9, .42, .40), (6.7, 5.62, .20), "pine", "#a87850", .015); A.box((.94, .46, .05), (6.7, 5.62, .425), "pine", "#c09068", .012); solid(6.7, 5.62, .25, .95, .47, .5); P.text("TOYS", .11, .004, (6.7, 5.842, .20), "paint", "#7a1a16", Rz(pi), font=FB); [(fn(P.at(T(x, 5.62, .45), Rz(a), S(1.2)), r), P.stack.pop()) for fn, x, a in ((bear, 6.42, .4 + pi), (soldier, 6.72, pi), (drum, 7.0, 0))]
W.quad((4.75, 6.2, .006), (1.3, 0, 0), (0, 1.5, 0), (0, 0, 1), "felt", "#3a4a5a", P)
def drawing(x, y, z, F_, k):
    with P.at(T(x, y, z) @ F_, Ry(r.uniform(-.08, .08))):
        P.box((.26, .004, .34), (0, -.004, 0), "paint", "#e8e0cc", .001); L = lambda a, b, c, w=.006: P.tube([(a[0], -.008, a[1]), (b[0], -.008, b[1])], w, 4, "paint", c); hgt = .10 + .055 * k
        P.ball(.028, (.03, -.008, -.12 + hgt), 10, "paint", "#e0c0a0", None, (1, .15, 1), 0); L((.03, -.13), (.03, -.15 + hgt), "#b01c18", .022); [L((.03, -.16 + hgt), (.03 + s * .075, -.20 + hgt * .9), "#b01c18") for s in (-1, 1)]; [L((.03 + s * .075, -.20 + hgt * .9), (.03 + s * (.08 + q * .012), -.235 + hgt * .9 - q * .008), "#0c0806", .004) for s in (-1, 1) for q in range(4)]; [L((-.07 + q * .035 - .01, -.14), (-.07 + q * .035 - .01, -.10), c, .008) for q, c in enumerate(("#2b4560", "#8c2420"))]
[drawing(3.61, y, z, FE, k) for k, (y, z) in enumerate(((5.75, 1.25), (6.15, 1.40), (6.55, 1.22), (6.95, 1.42)))]; LAY["drawings"] = [3.63, 6.35, 1.32]
# how tall they were: on the wall beside the bedroom door. one of the two never changes
hx = BX + .72; A.box((.13, .02, 1.05), (hx, 4.985, 1.22), "pine", "#d8b890", .004); LAY["marks"] = [hx, 4.97, 1.15]
for k in range(7): z = .80 + k * .085; P.box((.05, .003, .005), (hx + .035, 4.973, z), "paint", "#17110e", .001); P.text(f"Pip {k + 4}", .038, .002, (hx + .030, 4.973, z + .024), "paint", "#17110e", font=INK)
for k in range(7): P.box((.055, .003, .004), (hx - .035, 4.973, 1.10 + r.normal(0, .0015)), "paint", "#5a0c08", .001); P.text("Wren", .034, .002, (hx - .034, 4.973 - k * .0002, 1.122 + k * .026), "paint", "#5a0c08", font=INK)
# windows
g = dyn("windows"); g.box((.01, .8, .84), (-1.0, 2.4, 1.34), "window", "#ffffff", .001); g.box((1.0, .01, .84), (5.4, 8.45, 1.34), "window", "#ffffff", .001)
for M, w in ((T(-.9, 2.4, 1.34) @ FE, .8), (T(5.4, 8.36, 1.34) @ FS, 1.0)):
    with A.at(M): [A.box((.05, .16, .92), (s * (w / 2 + .01), 0, 0), "timber", "#d8c8b0", .008) for s in (-1, 1)]; [A.box((w + .12, .18, .05), (0, 0, s * .435), "timber", "#d8c8b0", .008) for s in (-1, 1)]; A.box((.03, .04, .84), (0, .02, 0), "timber", "#d8c8b0", .004); A.box((w, .04, .03), (0, .02, 0), "timber", "#d8c8b0", .004)
HL = [(0, -1.2), (0, 2.0), (3.4, 4.15), (7.2, 4.15)]
for x, y in HL: W.lamp(x, y, 1.84, "A", H, "#7a2a22"); dyn("beacons").ball(.034, (x, y, 1.76), 10, "beacon", "#ffffff"); LAY["beacons"].append([x, y, 1.76])
W.lamp(5.4, 6.8, 1.80, "B", H, "#3a4a5a"); [dyn("bulbsB").ball(.03, tuple(p), 10, "bulbB", "#ffffff") for p in LAY["lob"]]
W.save()

def lights(k):
    add = lambda *a, **q: bakery.lamp(k, *a, **q)
    if k == "A": [add("SPOT", (x, y, 1.76), 15, .05, (0, 0, -1), spot_size=2.7, spot_blend=.7) for x, y in HL]; [add("POINT", (x, y, 1.70), 3, .05) for x, y in HL]
    if k == "B": add("SPOT", (5.4, 6.8, 1.72), 20, .05, (0, 0, -1), spot_size=2.8, spot_blend=.6); [add("POINT", (p[0], p[1], p[2] + .10), 2.2, .04) for p in LAY["lob"]]
    if k == "C": add("AREA", (FX, 3.34, 1.42), 14, (.44, .54), (0, 1, -.15))
    if k == "D": [add("POINT", (tx + a, ty - b, z), 1.3, .05) for a, b, z in ((.40, .1, .5), (.1, .42, .9), (.28, .28, 1.2))]; add("AREA", (.50, 1.2, .76), 1.2, (.14, .05), (-1, 0, .1)); add("AREA", (-.80, KY, .02), 2.0, (.8, .03), (1, 0, .05))
    if k == "M": add("AREA", (-.93, 2.4, 1.34), 12, (.8, .84), (1, 0, -.35)); add("AREA", (5.4, 8.38, 1.34), 16, (1.0, .84), (0, -1, -.35)); [add("AREA", (x, y, 2.15), e, (a, b), (0, 0, -1)) for x, y, a, b, e in ((0, 1, 1.5, 7.6, 5), (4.9, 4.15, 8, 1.5, 5))]
    if k == "E": [add("POINT", (x, y, 1.66), 6, .05) for x, y in HL]; [add("POINT", (p[0], p[1], p[2] + .1), .8, .04) for p in LAY["lob"]]
MODE = sys.argv[1] if len(sys.argv) > 1 else "build"; HIDE = ("door_a", "door_b", "door_kitchen", "door_bed", "words_a", "words_b", "pics_b", "pics_c", "fingers", "tape", "shade", "coat_wren", "coat_pip", "gift_wren", "gift_pip", "glass")
if MODE == "preview":
    bakery.scene(A, P, W.D, False); [lights(g_) for g_ in "ABCDM"]
    for o in bpy.data.objects:
        if o.name.startswith("L_"): o.data.color = col({"D": "#ff9a50", "M": "#7a9af0"}.get(o.name[2], "#ffc27a"))
    [o.__setattr__("hide_render", True) for n in ("bulbsA", "bulbsB", "bulbsD", "beacons", "door_bed", "pics_c", "words_b", "tape") for o in bpy.data.objects if o.name == n]
    V_ = [((0, -2.7, 1.1), (0, 3, 1.05), 18), ((-.1, 3.9, 1.1), (6, 4.2, 1.05), 18), ((3.6, 4.7, 1.1), (3.35, 3.2, 1.1), 20), ((5.4, 5.5, 1.1), (5.4, 8.3, .9), 16), ((-.3, 3.0, 1.1), (.4, .9, 1.0), 20), ((.3, 2.2, 1.1), (-.5, 5, .7), 18), ((.1, -4.7, 1.1), (0, -3.2, 1.1), 16), ((6.4, 3.8, 1.15), (6.0, 5, 1.2), 22)]
    for i in [int(c_, 16) for c_ in sys.argv[3]]: render(sys.argv[2] + f"{i}.png", *V_[i], size=(640, 360), world=(.03, .03, .035), exposure=1.2)
if MODE == "bake": bakery.bake("home", A, P, W.D, lights, int(sys.argv[2]), int(sys.argv[3]), HIDE)
