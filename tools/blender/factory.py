"""The factory floor. usage: factory.py build  -> writes geometry cache, dynamic GLB, layout JSON
                              factory.py bake   -> relightable light bake and static GLB
Blender axes: x along the hall, z up. Player scale is elven (eye height 1.08 m)."""
import sys, json, pickle, math, numpy as np
from geo import *
from toys import *
r = np.random.default_rng(24); A, P, D = Geo(), Geo(), {}          # A: lightmapped, P: vertex lit, D: moving parts
roof = Geo(); COL = []; LAY = dict(lamps=[], bulbs=[], beacons=[], spots={}, windows=[])
X0, X1, Y0, Y1, WH, RH = -13., 13., -9., 9., 4.6, 7.0
def solid(cx, cy, cz, sx, sy, sz, rz=0): COL.append([cx, cy, cz, sx, sy, sz, rz])
def dyn(name, pos=(0, 0, 0)): D[name] = (Geo(), pos); return D[name][0]
def arch(cx, z0, w, h, n=14): R_ = w / 2; return [(cx - R_, z0), (cx + R_, z0)] + [(cx + math.cos(a) * R_, z0 + h - R_ + math.sin(a) * R_) for a in np.linspace(0, pi, n)]

# shell -------------------------------------------------------------------------------
for i in range(6):
    for j in range(4): A.add(np.array([(X0 + i * 26 / 6, Y0 + j * 4.5, 0), (X0 + (i + 1) * 26 / 6, Y0 + j * 4.5, 0), (X0 + (i + 1) * 26 / 6, Y0 + (j + 1) * 4.5, 0), (X0 + i * 26 / 6, Y0 + (j + 1) * 4.5, 0)]), np.tile([0, 0, 1.], (4, 1)), np.array([(X0 + i * 26 / 6, Y0 + j * 4.5), (X0 + (i + 1) * 26 / 6, Y0 + j * 4.5), (X0 + (i + 1) * 26 / 6, Y0 + (j + 1) * 4.5), (X0 + i * 26 / 6, Y0 + (j + 1) * 4.5)]) / 2.4, np.full(3, .92), [(0, 1, 2), (0, 2, 3)], "floor")
solid(0, 0, -.25, 27, 19, .5); solid(0, Y0 - .25, 2.5, 27, .5, 5); solid(0, Y1 + .25, 2.5, 27, .5, 5); solid(X0 - .25, 0, 2.5, .5, 19, 5); solid(X1 + .25, 0, 2.5, .5, 19, 5)
WB, WT = [-10.2, -5.8, -1.6, 2.6], [-9.4, -5.2, -1.0]                # window centres: tall (back wall), high (front wall)
for sg, wins, z0, w, h in ((1, WB, 1.25, 1.75, 2.75), (-1, WT, 2.75, 1.5, 1.45)):
    y = sg * (Y1 + .16); base = z0 - .05
    A.poly([(X0, 0), (X1, 0), (X1, 1.15), (X0, 1.15)], .34, (0, y, 0), "brick", bevel=.001); A.box((26, .42, .12), (0, y - sg * .02, 1.19), "timber", "#ffffff", .015)
    A.poly([[(X0, 1.25), (X1, 1.25), (X1, WH), (X0, WH)]] + [arch(c, z0 + .001 if z0 > 1.3 else 1.27, w, h) for c in wins], .30, (0, y, 0), "plaster", bevel=.001)
    for c in wins:
        zz = max(z0, 1.27); LAY["windows"].append([c, y, zz + h / 2, w, h, sg]); R_ = w / 2; yf = sg * (Y1 + .04); a = np.linspace(0, pi, 16)
        path = [(c - R_, yf, zz), (c - R_, yf, zz + h - R_)] + [(c - math.cos(t) * R_, yf, zz + h - R_ + math.sin(t) * R_) for t in a[1:-1]] + [(c + R_, yf, zz + h - R_), (c + R_, yf, zz)]; A.tube(path, .055, 6, "timber", "#d8c8b0"); A.box((w + .3, .34, .07), (c, sg * (Y1 - .02), zz - .02), "timber", "#ffffff", .012)
        for k in (-1, 0, 1): A.box((.045, .05, h - (.05 if k == 0 else R_ * .32)), (c + k * w / 4, yf + sg * .04, zz + (h - (.05 if k == 0 else R_ * .32)) / 2), "timber", "#d8c8b0", .006)
        for k in range(1, 4 if sg > 0 else 3): A.box((w - .04, .05, .04), (c, yf + sg * .04, zz + k * .58), "timber", "#d8c8b0", .006)
        P.add(*(lambda n: (np.stack([np.linspace(c - R_, c + R_, n).repeat(3), np.tile([sg * (Y1 - .16), sg * (Y1 - .02), sg * (Y1 + .05)], n), (zz + .02 + .055 * np.abs(r.normal(.5, .3, n)).repeat(3) * np.tile([.15, 1, 1.5], n))], 1), np.tile([0, -sg * .4, .9], (n * 3, 1)), np.zeros((n * 3, 2)), np.full(3, .85), [q for i in range(n - 1) for q in ((i * 3, i * 3 + 3, i * 3 + 1), (i * 3 + 1, i * 3 + 3, i * 3 + 4), (i * 3 + 1, i * 3 + 4, i * 3 + 2), (i * 3 + 2, i * 3 + 4, i * 3 + 5))], "snow"))(24))
for sg in (-1, 1):                                                 # gable ends
    x = sg * (X1 + .16); A.poly([(Y0, 0), (Y1, 0), (Y1, 1.15), (Y0, 1.15)], .34, (x, 0, 0), "brick", rot=Rz(pi / 2), bevel=.001); A.box((.42, 18, .12), (x - sg * .02, 0, 1.19), "timber", "#ffffff", .015); A.poly([(Y0, 1.25), (Y1, 1.25), (Y1, WH), (0, RH + .3), (Y0, WH)], .30, (x, 0, 0), "plaster", rot=Rz(pi / 2), bevel=.001)
for x in (-10.4, -5.2, 0, 5.2, 10.4):                              # posts and trusses
    for sg in (-1, 1):
        if x != 10.4: A.box((.28, .24, WH), (x if not (sg > 0 and x == -10.4) else -12.0, sg * (Y1 - .10), WH / 2), "timber", bevel=.02)
        roof.box((.18, 1.7, .16), (x, sg * (Y1 - .85), WH - .75), "timber", bevel=.015, rot=Rx(sg * .85)); an = math.atan2(RH - WH, 9); roof.box((.20, 9.5, .24), (x, sg * 4.5, (WH + RH) / 2 - .10), "timber", bevel=.015, rot=Rx(-sg * an)); roof.box((.14, 3.0, .14), (x, sg * 1.9, WH + .75), "timber", bevel=.012, rot=Rx(-sg * .62))
    roof.box((.24, 18, .28), (x, 0, WH - .02), "timber", bevel=.02); roof.box((.20, .22, RH - WH), (x, 0, (WH + RH) / 2), "timber", bevel=.015); [roof.box((.26, .03, .34), (x, q, WH), "iron", bevel=.006) for q in (-4.5, 0, 4.5)]
an = math.atan2(RH - WH, 9); L = math.hypot(9, RH - WH)
for sg in (-1, 1):
    for k in range(30):
        t = (k + .5) / 30; roof.box((26, L / 30 - .012, .04), (0, sg * 9 * (1 - t), WH + (RH - WH) * t + .08), "timber", bevel=.006, rot=Rx(-sg * an), var=.25)
    for k in (.25, .5, .75): roof.box((26, .12, .16), (0, sg * 9 * (1 - k), WH + (RH - WH) * k - .02), "timber", bevel=.01, rot=Rx(-sg * an))

# mezzanine and Santa's office ----------------------------------------------------------
MX = 8.7; MZ = 2.95
A.box((4.5, 11.0, .18), (MX + 2.2, -1.5, MZ - .09), "timber", bevel=.01); [A.box((4.5, .20, .22), (MX + 2.2, y, MZ - .28), "timber", bevel=.015) for y in (-6.6, -3.2, 0, 3.6)]
for y in (-6.7, -3.2, 3.7): A.box((.24, .24, MZ - .2), (MX + .15, y, (MZ - .2) / 2), "timber", bevel=.02); solid(MX + .15, y, 1.4, .26, .26, 2.8)
oy0, oy1 = -3.6, 3.9; OX = MX + .75; w0, w1, zb, zt = -1.9, 2.3, MZ + .75, MZ + 1.95
A.poly([[(oy0, MZ), (oy1, MZ), (oy1, 5.6), (oy0, 5.6)], [(w0, zb), (w1, zb), (w1, zt), (w0, zt)]], .16, (OX, 0, 0), "pine", "#9a6a48", Rz(pi / 2), .004); A.box((3.6, .16, 2.65), (OX + 1.8, oy0, MZ + 1.32), "pine", "#9a6a48"); A.box((3.6, .16, 2.65), (OX + 1.8, oy1, MZ + 1.32), "pine", "#9a6a48")
for z in (zb, zt): A.box((.24, w1 - w0 + .2, .09), (OX, (w0 + w1) / 2, z), "timber", "#e0c8a8", .01)
for k in range(6): A.box((.10, .05, zt - zb), (OX, w0 + (w1 - w0) * k / 5, (zb + zt) / 2), "timber", "#e0c8a8", .006)
A.box((.08, w1 - w0, .04), (OX, (w0 + w1) / 2, (zb + zt) / 2 + .15), "timber", "#e0c8a8", .006)
[A.box((.05, .16, 2.5), (OX - .09, y, MZ + 1.3), "timber", "#e0c8a8", .008) for y in (oy0 + .08, w0 - .25, w1 + .25, oy1 - .08)]
P.text("THE BIG MAN SEES YOU", .24, .03, (OX - .12, .2, zt + .30), "brass", "#d8a848", Rz(-pi / 2), font="georgiab.ttf")
for y in np.arange(-6.8, 3.9, .28): A.box((.045, .045, .80), (MX + .08, y, MZ + .40), "timber", "#c84a3a" if int(round(y / .28)) % 2 else "#e8dcc4", .006)
A.box((.09, 10.9, .07), (MX + .08, -1.5, MZ + .83), "timber", bevel=.012)
for k in range(13): A.box((.34, 1.15, .05), (MX - .15 - (12 - k) * .30, -8.35, .22 + k * .227), "pine", "#c8a078", .008); 
for y in (-7.75, -8.92): A.box((4.55, .06, .24), (MX - 1.95, y, 1.45), "timber", bevel=.01, rot=Ry(-.648)); A.box((4.55, .05, .06), (MX - 1.95, y, 2.35), "timber", bevel=.01, rot=Ry(-.648))
solid(MX - 1.9, -8.35, 1.4, 4.4, 1.3, 2.8); A.box((.08, .10, 1.1), (4.72, -7.75, .55), "timber", bevel=.01)
A.box((.06, 1.2, .9), (4.70, -8.35, .62), "iron", "#ffffff", .01); P.box((.03, .86, .34), (4.655, -8.35, .80), "paint", "#7a1a16", .006); P.text("MANAGEMENT ONLY", .085, .008, (4.636, -8.35, .84), "paint", "#f0e4c8", Rz(-pi / 2), font="georgiab.ttf"); P.text("KNOCK. THEN WAIT.", .055, .008, (4.636, -8.35, .73), "paint", "#f0e4c8", Rz(-pi / 2), font="georgia.ttf")

# conveyor --------------------------------------------------------------------------------
CZ = .60; cx0, cx1 = -7.6, 12.98
for sg in (-1, 1): A.box((cx1 - cx0, .06, .16), ((cx0 + cx1) / 2, sg * .42, CZ - .05), "paint", "#a8261f", .008); A.box((cx1 - cx0, .025, .05), ((cx0 + cx1) / 2, sg * .42, CZ + .055), "brass", "#a8803c", .006)
for x in np.arange(cx0 + .25, cx1, 1.35):
    for sg in (-1, 1): A.box((.07, .07, CZ - .1), (x, sg * .40, (CZ - .1) / 2), "iron", bevel=.008); A.box((.14, .14, .02), (x, sg * .40, .01), "iron", bevel=.004)
    A.box((.05, .78, .05), (x, 0, .22), "iron", bevel=.006)
for x in np.arange(cx0, cx1, .30): P.cyl(.035, .80, (x, 0, CZ - .055), 8, "steel", rot=Rx(pi / 2))
P.cyl(.055, .82, (cx0, 0, CZ - .05), 14, "steel", rot=Rx(pi / 2)); solid((cx0 + cx1) / 2, 0, .4, cx1 - cx0 + .1, .92, .8)
b = dyn("belt", (0, 0, CZ + .012)); n = 60; xs = np.linspace(cx0, cx1, n); b.add(np.stack([np.repeat(xs, 2), np.tile([-.385, .385], n), np.zeros(2 * n)], 1), np.tile([0, 0, 1.], (2 * n, 1)), np.stack([np.repeat(xs, 2) / .35, np.tile([0, 2.2], n)], 1), col("#4a3a30"), [q for i in range(n - 1) for q in ((2 * i, 2 * i + 2, 2 * i + 1), (2 * i + 1, 2 * i + 2, 2 * i + 3))], "leather")
A.box((.10, 1.5, .10), (12.93, 0, 1.36), "iron", bevel=.01); [A.box((.10, .10, .80), (12.93, s * .7, .96), "iron", bevel=.01) for s in (-1, 1)]; P.box((.05, 1.30, .66), (12.99, 0, .98), "black", "#020202", .001)
for k in range(9): g = dyn(f"flap{k}", (12.90, -.56 + k * .14, 1.30)); g.box((.012, .132, .66), (0, 0, -.33), "leather", "#4a4038", .003)

# wrapping press ------------------------------------------------------------------------------
px = 5.6
for sg in (-1, 1): A.box((2.1, .42, 1.75), (px, sg * .72, .875), "paint", "#8e1f1a", .03); [A.ball(.02, (px + a * .95, sg * .935, z), 8, "brass", "#c89a40") for a in (-1, 1) for z in np.arange(.15, 1.7, .22)]; A.box((1.7, .02, .9), (px, sg * .935, .72), "paint", "#e0d2b0", .008)
A.box((2.1, 1.86, .95), (px, 0, 2.05), "paint", "#8e1f1a", .04); A.box((2.2, 1.96, .10), (px, 0, 1.60), "brass", "#a8803c", .02); A.box((2.2, 1.96, .10), (px, 0, 2.53), "brass", "#a8803c", .02)
P.text("WRAP-O-MATIC", .235, .03, (px, -.945, 2.06), "brass", "#e0b050", font="georgiab.ttf"); P.text("WRAP-O-MATIC", .235, .03, (px, .945, 2.06), "brass", "#e0b050", Rz(pi), font="georgiab.ttf"); P.text("KEEP HANDS CLEAR", .085, .01, (px, -.95, 1.42), "paint", "#17110e", font="georgiab.ttf")
A.lathe([(.26, 2.5), (.30, 2.6), (.20, 2.75), (.16, 3.2), (.16, 6.5)], 20, (px - .5, 0, 0), "iron"); A.lathe([(.0, 2.5), (.34, 2.55), (.36, 2.75), (.22, 2.95), (0, 3.02)], 22, (px + .5, 0, 0), "brass", "#a8703c"); solid(px, 0, 1.3, 2.2, 1.95, 2.6)
g = dyn("ram", (px, 0, 1.62)); g.box((.70, .70, .10), (0, 0, -.12), "steel", "#ffffff", .01); g.cyl(.07, .5, (0, 0, .15), 12, "steel")
def gear(g, R_, n, c): [g.box((R_ * .28, .055, R_ * 2 * pi / n * .5), (0, 0, 0), "brass", c, .006, Ry(-2 * pi * i / n) @ T(R_, 0, 0)) for i in range(n)]; g.lathe([(R_ * .72, -.03), (R_, -.03), (R_, .03), (R_ * .72, .03), (R_ * .72, -.03)], 28, (0, 0, 0), "brass", c, Rx(pi / 2)); [g.box((R_ * 1.5, .04, R_ * .16), (0, 0, 0), "brass", c, .006, Ry(a)) for a in (0, pi / 3, 2 * pi / 3)]; g.cyl(R_ * .22, .09, (0, 0, 0), 14, "steel", rot=Rx(pi / 2))
gear(dyn("gear0", (px - .52, -.985, .78)), .30, 18, "#b88a40"); gear(dyn("gear1", (px + .12, -.985, 1.00)), .335, 20, "#a87034"); gear(dyn("gear2", (px + .62, -.985, .66)), .24, 14, "#c89a48")
A.lathe([(0, 0), (.10, 0), (.115, .015), (.115, .05), (.10, .055), (.10, .045), (0, .045)], 22, (px + .72, -.935, 1.34), "brass", "#a8803c", Rx(pi / 2))

# benches -----------------------------------------------------------------------------------------
BENCH = [(-5, -1), (-2, 1), (1, 1), (1, -1), (-5, 1), (-2, -1)]; BZ = .665
for k, (bx, sg) in enumerate(BENCH):
    y = sg * 1.17; A.box((1.95, .80, .055), (bx, y, BZ - .027), "pine", "#d8b890", .008); [A.box((.09, .09, BZ - .05), (bx + a * .88, y + c * .31, (BZ - .05) / 2), "timber", bevel=.01) for a in (-1, 1) for c in (-1, 1)]; A.box((1.75, .05, .13), (bx, y + sg * .31, BZ - .12), "timber", bevel=.008); A.box((1.75, .50, .03), (bx, y, .20), "pine", "#b89468", .006); A.box((1.95, .025, .10), (bx, y - sg * .39, BZ + .045), "pine", "#c8a47c", .006)
    solid(bx, y, .4, 1.98, .84, .8); [A.box((.05, .05, .92), (bx + a * .93, y - sg * .37, BZ + .46), "timber", bevel=.006) for a in (-1, 1)]; A.box((1.95, .05, .05), (bx, y - sg * .37, BZ + .90), "timber", bevel=.006)
    P.box((.24, .012, .11), (bx - sg * .78 * -1 if 0 else bx + .78, y + sg * .345, BZ - .115), "brass", "#a8803c", .004); num = {0: "1", 1: "2", 2: "3", 3: "4", 4: "5", 5: "6"}[k]; P.text("BENCH " + num, .045, .004, (bx + .78, y + sg * .353, BZ - .115), "paint", "#17110e", Rz(pi) if sg > 0 else None, font="georgiab.ttf")
    if k != 3:                                                          # working clutter
        with P.at(T(bx, y, BZ), Rz(pi if sg > 0 else 0)):
            for q in range(3): TOYS[(k * 3 + q) % 8](P.at(T(-.72 + q * .28, .20 + r.uniform(-.05, .05), 0), Rz(r.uniform(-.6, .6))), r); P.stack.pop()
            for q in range(4): c = PAL[(q + k) % 7]; P.cyl(.030, .05, (.35 + q * .085, .24, .025), 12, "steel"); P.cyl(.026, .008, (.35 + q * .085, .24, .050), 12, "wet", c)
            for q in range(3): P.tube([(.72 + q * .012, .20, .03), (.75 + q * .03, .22 + q * .02, .17)], [.004, .005], 6, "pine", "#ffffff"); 
            P.cyl(.032, .09, (.74, .21, .045), 12, "paint", "#2c4f7a"); [P.box((r.uniform(.04, .12), .018, .012), (r.uniform(-.3, .3), r.uniform(-.25, .0), .006), "pine", rot=Rz(r.uniform(0, 3))) for q in range(7)]
            P.box((.30, .22, .012), (-.05, -.10, .006), "felt", "#4a5a3a", .003)
    A.box((.42, .32, .04), (bx - .1, sg * 2.02, .30), "pine", "#b08860", .01) if k in (4, 5) else None; [A.box((.04, .04, .29), (bx - .1 + a * .17, sg * 2.02 + c * .12, .145), "pine", "#b08860", .005) for a in (-1, 1) for c in (-1, 1)] if k in (4, 5) else None
# player's bench 4: trays, cradle, card stand. Bench-local frame, +y towards the belt
bx, by = 1.0, -1.17; tr = lambda cx, cy, w, d, n: ([P.box((w, .012, .045), (cx, cy + s * d / 2, .0225), "pine", "#a87c50", .003) for s in (-1, 1)], [P.box((.012, d, .045), (cx - w / 2 + w * i / n, cy, .0225), "pine", "#a87c50", .003) for i in range(n + 1)], P.box((w, d, .008), (cx, cy, .004), "felt", "#3a2a24", .001))
with P.at(T(bx, by, BZ)):
    tr(-.63, .16, .48, .17, 3); tr(-.63, -.08, .48, .17, 3); tr(.60, .16, .44, .17, 2); tr(.60, -.08, .44, .17, 2); P.box((.20, .20, .03), (0, 0, .015), "timber", "#ffffff", .008); P.cyl(.075, .012, (0, 0, .036), 24, "brass", "#a8803c"); P.box((.02, .02, .16), (-.23, .30, .08), "iron", bevel=.003); P.box((.19, .010, .02), (-.23, .295, .035), "brass", "#a8803c", .003)
    P.cyl(.036, .09, (.88, .28, .045), 12, "paint", "#2c4f7a"); P.box((.09, .05, .02), (.27, .30, .01), "iron", bevel=.004); P.text("HEADS", .026, .003, (-.63, -.17, .022), "paint", "#17110e", font="georgiab.ttf"); P.text("HATS", .026, .003, (-.63, .068, .022), "paint", "#17110e", font="georgiab.ttf"); P.text("ARMS", .026, .003, (.60, -.17, .022), "paint", "#17110e", font="georgiab.ttf"); P.text("BODIES / KEYS", .026, .003, (.60, .068, .022), "paint", "#17110e", font="georgiab.ttf")
g = dyn("ship_lever", (bx + .27, by + .30, BZ + .02)); g.cyl(.009, .20, (0, 0, .10), 10, "steel"); g.ball(.024, (0, 0, .21), 14, "paint", "#a8261f")
g = dyn("card", (bx - .23, by + .285, BZ + .135)); g.box((.185, .006, .20), (0, 0, 0), "paint", "#f0e4c4", .001)
g = dyn("task_lamp", (bx, by + .33, BZ + .86)); g.lathe([(.018, .02), (.03, 0), (.085, -.075), (.085, -.080), (.0, -.02)], 18, (0, 0, 0), "paint", "#2f5a3a"); g.ball(.022, (0, 0, -.055), 12, "bulbB", "#ffffff")

# lamps, string lights, garlands ------------------------------------------------------------------
LZ = 3.15; bank = {-10.: "A", -6.: "A", -2.: "B", 2.: "B", 6.: "C"}
for x, k in bank.items():
    for y in (-3.4, 3.4): LAY["lamps"].append([x, y, LZ, k])
for y in (-4.6, 2.2): LAY["lamps"].append([11., y, 2.05, "C"])
for x, y, z, k in LAY["lamps"]:
    top = WH - .1 if z > 2.5 else MZ - .2; A.tube([(x, y, z + .18), (x, y, top)], .012, 6, "iron", "#606060"); A.lathe([(.03, .18), (.05, .14), (.07, .09), (.24, -.03), (.25, -.05), (.235, -.045), (.06, .06), (0, .07)], 24, (x, y, z), "paint", "#2f5a3a"); D.setdefault("bulbs" + k, (Geo(), (0, 0, 0)))[0].ball(.055, (x, y, z - .01), 12, "bulb" + k, "#ffffff")
XC = ["#ff5040", "#ffb030", "#50e060", "#50a0ff", "#ff70c0"]; xg = dyn("xmas")
def string(a, b, sag, step=.42):
    a, b = np.array(a, float), np.array(b, float); n = max(int(np.linalg.norm(b - a) / step), 2); t = np.linspace(0, 1, n * 3 + 1); Q = a + (b - a) * t[:, None]; Q[:, 2] -= sag * 4 * t * (1 - t); P.tube(Q, .006, 4, "leather", "#1c2a1c")
    for i, q in enumerate(Q[1::3]): xg.ball(.026, tuple(q + [0, 0, -.045]), 7, "xmas", XC[i % 5], None, (1, 1, 1.4), 0); P.cyl(.012, .025, tuple(q + [0, 0, -.012]), 6, "leather", "#1c2a1c"); LAY["bulbs"].append(q.tolist()) if i % 4 == 0 else None
T_ = [-12.8, -10.4, -5.2, 0, 5.2, 8.6]
for i in range(5): s = 1 if i % 2 else -1; string((T_[i], s * 7.6, 4.3), (T_[i + 1], -s * 7.6 if i < 4 else s * 2, 4.3), .55)
string((-5.2, -7.5, 4.35), (-5.2, 7.5, 4.35), .4); string((5.2, -7.5, 4.35), (5.2, 7.5, 4.35), .4)
def garland(pts, R_=.075, dens=170):
    pts = np.array(pts, float); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; n = int(L_[-1] * dens); s = r.uniform(0, L_[-1], n); c = np.stack([np.interp(s, L_, pts[:, i]) for i in range(3)], 1); d = norm(r.normal(0, 1, (n, 3))); strands(P, c + d * .012, norm(d + r.normal(0, .3, (n, 3))), d, r.uniform(.06, .11, n) * R_ / .075, r.uniform(.04, .06, n), 1, 0, .1, "#0e2412", "#3f6e36", .3, "needle", .6); m = int(L_[-1] / .55)
    for q in np.linspace(.2, L_[-1] - .2, max(m, 1)): c = [np.interp(q, L_, pts[:, i]) for i in range(3)]; P.ball(.028, (c[0], c[1], c[2] - .05), 10, "wet", XC[r.integers(3)] if 0 else ["#8e1c18", "#b88a30", "#d8ccb0"][r.integers(3)])
def swag(a, b, n, sag, R_=.075):
    a, b = np.array(a, float), np.array(b, float)
    for i in range(n): p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; t = np.linspace(0, 1, 9)[:, None]; garland(p + (q - p) * t - np.array([0, 0, sag]) * 4 * t * (1 - t), R_)
swag((MX + .02, -6.7, MZ + .84), (MX + .02, 3.9, MZ + .84), 6, .28); swag((X0 + .1, -7.6, 3.6), (X0 + .1, 7.6, 3.6), 6, .3)
for x in (-5.2, 0, 5.2): swag((x, -7.4, WH - .18), (x, 7.4, WH - .18), 7, .22, .085)
def wreath(M, R_=.36):
    a = r.uniform(0, 2 * pi, 420); d = norm(r.normal(0, 1, (420, 3)))
    with P.at(M): strands(P, np.stack([np.cos(a) * R_, 0 * a, np.sin(a) * R_], 1) + d * .02, norm(d + [0, -.4, 0]), d, r.uniform(.08, .13, 420), r.uniform(.05, .07, 420), 1, 0, .1, "#0e2412", "#3f6e36", .3, "needle", .6); [P.ball(.03, (math.cos(t) * R_, -.07, math.sin(t) * R_), 10, "wet", "#8e1c18") for t in np.linspace(0, 2 * pi, 8)[:-1]]; [P.tube([(0, -.09, -R_), (s * .08, -.12, -R_ + .07), (s * .16, -.10, -R_ + .01), (s * .06, -.10, -R_ - .02), (0, -.09, -R_)], .014, 6, "felt", "#8e1c18") for s in (-1, 1)]
wreath(T(X0 + .06, -4.4, 2.75) @ Rz(pi / 2) @ Rz(pi) if 0 else T(X0 + .08, -4.4, 2.72) @ Rz(pi / 2))

# tree --------------------------------------------------------------------------------------------
tx, ty = -9.3, 5.4; P.cyl(.11, 1.0, (tx, ty, .5), 12, "timber"); P.lathe([(0, .02), (.34, .02), (.38, .34), (.36, .36), (0, .34)], 20, (tx, ty, 0), "paint", "#8e1f1a"); solid(tx, ty, 1, 1.5, 1.5, 2)
n = 7600; h = r.random(n) ** 1.35; ly = (h * 9) % 1; a = r.uniform(0, 2 * pi, n); rad = (1.65 * (1 - h) ** .85 + .05) * (.62 + .38 * (1 - ly)) * r.uniform(.35, 1, n) ** .35; Q = np.stack([tx + np.cos(a) * rad, ty + np.sin(a) * rad, .62 + h * 3.45 - rad * .16], 1); d = np.stack([np.cos(a), np.sin(a), 0 * a - .25], 1); strands(P, Q - d * .1, norm(d + r.normal(0, .35, (n, 3))), norm(d + [0, 0, .7]), r.uniform(.18, .32, n), r.uniform(.11, .17, n), 2, .15, .12, "#0a1c0d", "#35602f", .3, "needle", .6)
for i in range(95): hh = r.random() ** 1.3; a = r.uniform(0, 2 * pi); R_ = (1.65 * (1 - hh) ** .85 + .06) * .93; p = (tx + math.cos(a) * R_, ty + math.sin(a) * R_, .60 + hh * 3.4 - R_ * .1); (P.ball(r.uniform(.035, .06), p, 12, "wet", ["#8e1c18", "#c8982c", "#d8ccb0", "#2c4f7a"][i % 4]) if i % 5 < 3 else xg.ball(.022, p, 7, "xmas", XC[i % 5], var=0))
P.poly([(math.sin(k * pi / 5) * (.20 if k % 2 == 0 else .085), math.cos(k * pi / 5) * (.20 if k % 2 == 0 else .085)) for k in range(10)], .05, (tx, ty, 4.22), "brass", "#f0c050", Rz(pi / 2 + .6), .012)
for i in range(26): a = r.uniform(0, 2 * pi); d = r.uniform(.55, 1.35); gift(P.at(T(tx + math.cos(a) * d, ty + math.sin(a) * d, 0), Rz(r.uniform(0, 3))), r, tuple(r.uniform(.16, .36, 3))); P.stack.pop()

# furnace, pipes ---------------------------------------------------------------------------------------
fx, fy = 7.1, 7.75; A.lathe([(0, .30), (.80, .30), (.86, .36), (.86, 1.75), (.80, 1.95), (.45, 2.25), (.24, 2.35), (.24, 6.4)], 30, (fx, fy, 0), "iron"); [A.lathe([(.865, z), (.905, z + .02), (.905, z + .08), (.865, z + .10)], 30, (fx, fy, 0), "iron") for z in (.42, 1.02, 1.62)]; [A.box((.12, .12, .32), (fx + a * .55, fy + c * .5, .16), "iron", bevel=.01) for a in (-1, 1) for c in (-1, 1)]; solid(fx, fy, 1.2, 1.85, 1.8, 2.4); A.box((2.4, 2.2, .06), (fx, fy, .03), "concrete", bevel=.01)
A.box((.72, .12, .56), (fx, fy - .84, .80), "iron", bevel=.02); g = dyn("furnace_glow", (fx, fy - .905, .80)); g.box((.54, .01, .38), (0, 0, 0), "ember", "#ffffff", .001); [A.box((.03, .04, .44), (fx + q, fy - .915, .80), "iron", bevel=.005) for q in np.linspace(-.26, .26, 8)]
def pipe(pts, R_=.055): A.tube(pts, R_, 10, "iron"); [A.ball(R_ * 1.35, p, 10, "iron", "#c0c0c0") for p in pts[1:-1]]
pipe([(fx - .8, 8.3, 1.5), (3.9, 8.75, 1.5), (3.9, 8.75, 3.95), (-8, 8.75, 3.95)]); pipe([(fx + .8, 8.2, 1.2), (12.8, 8.75, 1.2), (12.8, 8.75, 2.6), (12.8, 5.9, 2.6)], .07); pipe([(12.82, 5.9, .6), (12.82, 7.9, .6), (12.82, 7.9, 4.4)], .045)
A.box((.9, .55, .5), (fx - 1.55, 8.3, .25), "timber", bevel=.02); [P.ball(r.uniform(.04, .07), (fx - 1.55 + r.uniform(-.35, .35), 8.3 + r.uniform(-.18, .18), .52), 7, "black", "#0c0b0b") for _ in range(26)]; solid(fx - 1.55, 8.3, .3, .95, .6, .7)

# basement door, breaker, nutcracker niche -----------------------------------------------------------------
dx, dy = 12.90, 6.55; [A.box((.24, .22, 2.62), (dx, dy + s * .84, 1.31), "concrete", bevel=.02) for s in (-1, 1)]; A.box((.24, 1.95, .26), (dx, dy, 2.62), "concrete", bevel=.02)
g = dyn("basement_door", (12.90, dy + .72, 0)); g.box((.09, 1.44, 2.46), (0, -.72, 1.24), "paint", "#5e1512", .01); [g.box((.03, 1.40, .11), (-.055, -.72, z), "iron", bevel=.008) for z in (.35, 1.25, 2.15)]; [g.ball(.018, (-.072, -.10 - k * .155, z), 8, "iron") for z in (.35, 1.25, 2.15) for k in range(9)]; g.lathe([(0, 0), (.05, 0), (.05, .03), (.02, .04), (.02, .09), (.045, .11), (.03, .14), (0, .145)], 16, (-.05, -1.28, 1.02), "brass", "#a8803c", Ry(-pi / 2)); g.box((.02, .10, .16), (-.055, -1.28, .86), "brass", "#a8803c", .004)
for k in range(7): a = r.uniform(-.25, .25); g.box((.004, .012, .34 + .1 * k % .2), (-.047, -.42 - k * .035, .80 + a * .3), "pine", "#8a7060", .001, Rx(a))              # scratches, low, on the wrong side
g.box((.03, .62, .30), (-.075, -.72, 1.70), "paint", "#e8dcc0", .005); g.text("NO ELF\nBELOW THIS DOOR", .085, .008, (-.093, -.72, 1.735), "paint", "#17110e", Rz(-pi / 2), font="georgiab.ttf", spacing=.9); g.text("- S.C.", .06, .008, (-.093, -.90, 1.600), "paint", "#7a1612", Rz(-pi / 2), font="georgiai.ttf")
solid(12.95, dy, 1.3, .3, 2.0, 2.7); bz = (12.86, -5.2, 1.18); A.box((.16, .62, .84), bz, "iron", bevel=.012); P.text("MAIN POWER", .075, .008, (12.76, -5.2, 1.70), "paint", "#f0e4c8", Rz(-pi / 2), font="georgiab.ttf"); P.box((.03, .62, .13), (12.80, -5.2, 1.70), "paint", "#7a1a16", .004); [A.tube([(12.88, -5.2 + s * .15, 1.6), (12.88, -5.2 + s * .15, 2.75)], .022, 8, "iron") for s in (-1, 1)]
[P.box((.02, .10, .16), (12.775, -5.38, 1.02 + k * .19), "paint", "#c8b890", .004) for k in range(3)]; P.box((.02, .20, .56), (12.775, -5.08, 1.18), "black", "#0a0a0a", .004)
g = dyn("breaker_lever", (12.755, -5.08, 1.18)); g.box((.05, .10, .05), (0, 0, 0), "steel", "#ffffff", .006); g.box((.032, .028, .24), (-.03, 0, .13), "steel", "#ffffff", .005); g.cyl(.026, .14, (-.03, 0, .26), 14, "paint", "#a8261f", Rx(pi / 2))
g = dyn("fuse"); g.cyl(.016, .085, (0, 0, 0), 14, "paint", "#e8dcc0"); [g.cyl(.018, .02, (0, 0, s * .045), 14, "brass", "#c89a40") for s in (-1, 1)]
nx, ny = 12.15, 4.75; nut_body(dyn("nut_body", (0, 0, 0))); nut_head(dyn("nut_head", (0, 0, 1.575))); nut_jaw(dyn("nut_jaw", (0, 0, 1.655))); solid(nx, ny, 1, .85, 1.05, 2)

# shelving and stock ------------------------------------------------------------------------------------------
def rack(cx, cy, L_, rz, fill=1., H=2.15, dp=.52):
    with A.at(T(cx, cy, 0), Rz(rz)), P.at(T(cx, cy, 0), Rz(rz)):
        [A.box((.07, .07, H), (a * (L_ / 2 - .035), c * (dp / 2 - .035), H / 2), "timber", bevel=.008) for a in (-1, 1) for c in (-1, 1)]
        for z in (.12, .68, 1.24, 1.80): A.box((L_, dp, .035), (0, 0, z), "pine", "#b08c64", .006)
        for z in (.14, .70, 1.26, 1.82):
            x = -L_ / 2 + .18
            while x < L_ / 2 - .16:
                if r.random() < fill: P.at(T(x, r.uniform(-.06, .02), z), Rz(r.uniform(-.35, .35)), S(1.25)); (gift if r.random() < .3 else TOYS[r.integers(8)])(P, r); P.stack.pop()
                x += r.uniform(.25, .36)
    solid(cx, cy, H / 2, L_ + .04, dp + .04, H, rz)
for x in (-10.6, -8.1, -3.9, -1.4, 1.1): rack(x, -8.62, 2.3, pi)
rack(8.0, 4.2, 2.3, pi / 2, .7); rack(-12.6, 1.8, 2.3, -pi / 2, .8)
def crate(cx, cy, z, s, rz=0, lab=None):
    with A.at(T(cx, cy, z), Rz(rz)):
        h = s * .8; A.box((s - .04, s - .04, h - .04), (0, 0, h / 2), "pine", "#8a6a4a", .004)
        for a in (-1, 1):
            for q in (.08, .5, .92): A.box((s, .022, h * .16), (0, a * (s / 2 - .012), h * q), "pine", "#c0986c", .005); A.box((.022, s, h * .16), (a * (s / 2 - .012), 0, h * q), "pine", "#c0986c", .005)
            for c in (-1, 1): A.box((.06, .03, h), (a * (s / 2 - .03), c * (s / 2 + .004), h / 2), "pine", "#b08860", .005)
        [A.box((s * .98, s / 5 - .012, .022), (0, -s / 2 + s / 10 + q * s / 5, h), "pine", "#c0986c", .005) for q in range(5)]
        if lab:
            with P.at(T(cx, cy, z), Rz(rz)): P.text(lab, s * .13, .004, (0, -s / 2 - .012, h * .5), "paint", "#17110e", font="georgiab.ttf")
    solid(cx, cy, z + s * .4, s + .02, s + .02, s * .8, rz)
for c in [(3.6, 4.4, 0, 1.0, .1, "NORTH POLE"), (4.6, 4.7, 0, .9, -.15, "FRAGILE"), (3.9, 4.5, .8, .8, .3, "1893"), (3.8, 5.5, 0, .85, .2, None), (5.0, -4.6, 0, 1.0, -.1, "NORTH POLE"), (6.1, -4.9, 0, .95, .2, None), (5.4, -4.7, .8, .8, .15, "FRAGILE"), (5.2, -5.7, 0, .9, 0, None), (-4.6, 5.6, 0, .95, .15, "FRAGILE"), (-3.6, 5.9, 0, .9, -.2, "NORTH POLE"), (-4.2, 5.7, .76, .7, .5, None), (9.7, -7.9, 0, 1.0, .1, "GLOVES: LARGE"), (10.8, -8.2, 0, .95, -.1, None), (9.8, -8.0, .8, .75, .4, None), (-11.9, 7.9, 0, 1.0, .1, "NORTH POLE"), (-10.9, 8.2, 0, .8, -.1, None), (-12.1, -7.9, 0, .9, 0, None)]: crate(*c)
for i in range(22): p = [(3.4, 3.5), (-3.2, 5.1), (5.9, -3.9), (-11.3, 7.0)][i % 4]; gift(P.at(T(p[0] + r.uniform(-.5, .5), p[1] + r.uniform(-.3, .3), 0), Rz(r.uniform(0, 3))), r); P.stack.pop()

# entry wall -------------------------------------------------------------------------------------------------------
g = dyn("entry_door", (X0 + .05, -5.05, 0)); g.box((.08, 1.30, 2.3), (0, .65, 1.17), "paint", "#2f5a3a", .01); [g.box((.02, .5, .9), (.045, .65 + s * .30, z), "paint", "#3c7049", .01) for s in (-1, 1) for z in (.6, 1.65)]; g.ball(.04, (.09, 1.17, 1.0), 14, "brass", "#c89a40")
[A.box((.20, .16, 2.45), (X0 + .06, -4.40 + s * .74, 1.22), "timber", bevel=.015) for s in (-1, 1)]; A.box((.20, 1.80, .18), (X0 + .06, -4.40, 2.44), "timber", bevel=.015); P.text("WELCOME, NEW HANDS", .15, .02, (X0 + .05, -1.35, 2.62), "brass", "#d8a848", Rz(pi / 2), font="georgiab.ttf")
A.box((.24, .46, .70), (X0 + .13, -2.35, 1.12), "timber", "#e0a878", .02); A.lathe([(0, 0), (.15, 0), (.165, .02), (.165, .04), (.15, .045), (0, .04)], 24, (X0 + .25, -2.35, 1.30), "brass", "#c8a868", Ry(pi / 2)); P.box((.02, .20, .03), (X0 + .255, -2.35, .98), "black", "#050505", .003); P.text("CLOCK IN", .06, .006, (X0 + .256, -2.35, .88), "brass", "#d8a848", Rz(pi / 2), font="georgiab.ttf"); g = dyn("punch_face", (X0 + .296, -2.35, 1.30)); g.lathe([(.148, 0), (0, 0)], 30, (0, 0, 0), "paint", "#efe4c8", Ry(pi / 2)); [g.box((.004, .008 if k % 3 else .014, .022 if k % 3 else .036), (0, 0, 0), "black", "#17110e", .001, T(.002, 0, 0) @ Rx(k * pi / 6) @ T(0, 0, .122)) for k in range(12)]; [g.box((.004, w, L_), (0, 0, 0), "black", "#17110e", .001, T(.005, 0, 0) @ Rx(a) @ T(0, 0, L_ / 2 - .012)) for a, L_, w in ((pi, .080, .012), (.02, .115, .008))]; g.ball(.010, (.006, 0, 0), 8, "brass", "#a8803c"); g = dyn("punch_lever", (X0 + .16, -2.09, 1.08)); g.cyl(.012, .16, (0, .02, -.06), 8, "steel"); g.ball(.024, (0, .02, -.15), 12, "paint", "#a8261f")
for k in range(3): A.box((.42, .50, 1.65), (X0 + .24, -7.35 + k * .52 if 0 else -.2 + k * .52, .85), "paint", "#3f6f66", .01); [P.box((.01, .30, .012), (X0 + .455, -.2 + k * .52, 1.42 - q * .04), "black", "#0a0a0a", .001) for q in range(4)]; P.ball(.014, (X0 + .465, -.38 + k * .52, .95), 8, "brass", "#c89a40"); P.text(["TOBIAS", "MARNIE", "PIP"][k], .055, .004, (X0 + .456, -.2 + k * .52, 1.56), "paint", "#17110e", Rz(pi / 2), font="georgiab.ttf")
solid(X0 + .24, .32, .85, .46, 1.6, 1.7)
def sign(M, w, h, lines, bg="#7a1a16", fg="#f0e4c8", big=.12):
    with P.at(M): P.box((w, .03, h), (0, 0, 0), "paint", bg, .008); P.box((w - .06, .032, h - .06), (0, -.001, 0), "paint", bg, .004, var=0); [P.text(t, s, .008, (0, -.022, z), "paint", fg, font="georgiab.ttf") for t, s, z in lines]
sign(T(-3.7, Y1 - .05, 2.25), 1.5, 1.0, [("A SMILE", .17, .25), ("IS PART OF", .11, .04), ("THE UNIFORM", .17, -.20)]); sign(T(.5, Y1 - .05, 2.15), 1.5, 1.05, [("GOOD ELVES", .15, .26), ("DON'T COUNT", .15, .05), ("THE OTHERS", .15, -.16)], "#24402c"); sign(T(6.2, -8.95, 3.6) @ Rz(pi), 1.6, .8, [("IDLE HANDS", .15, .14), ("ARE COLLECTED", .15, -.12)], "#24324a"); sign(T(X0 + .05, 5.2, 2.1) @ Rz(pi / 2), 1.3, .9, [("HE KNOWS", .15, .18), ("WHEN YOU'RE", .11, -.02), ("WORKING", .15, -.22)])
A.lathe([(0, 0), (.48, 0), (.54, .03), (.54, .10), (.49, .11), (.48, .06), (0, .06)], 36, (4.75, Y1 - .02, 3.1), "timber", "#e0b888", Rx(pi / 2)); A.lathe([(0, 0), (.475, 0)], 36, (4.75, Y1 - .085, 3.1), "paint", "#efe4c8", Rx(pi / 2) @ Rx(0)); [P.box((.02 if k % 3 else .035, .01, .07 if k % 3 else .11), (0, 0, 0), "paint", "#17110e", .001, T(4.75, Y1 - .09, 3.1) @ Ry(k * pi / 6) @ T(0, 0, .40)) for k in range(12)]
for nme, L_, w in (("clock_h", .24, .035), ("clock_m", .37, .022)): g = dyn(nme, (4.75, Y1 - .11 - (.01 if L_ > .3 else 0), 3.1)); g.box((w, .008, L_), (0, 0, L_ / 2 - .04), "black", "#0a0808", .002)
g = dyn("clock_face", (4.75, Y1 - .086, 3.1)); g.lathe([(.475, 0), (0, 0)], 36, (0, 0, 0), "paint", "#efe4c8", Rx(pi / 2))
for x, y, z in ((-12.80, -6.2, 2.7), (8.62, -3.2, 2.55), (12.75, 3.3, 2.35), (.0, 8.72, 4.15), (0, -8.72, 4.15)): LAY["beacons"].append([x, y, z]); A.cyl(.07, .05, (x, y, z), 14, "iron"); D.setdefault("beacons", (Geo(), (0, 0, 0)))[0].lathe([(.055, .02), (.058, .07), (.04, .12), (0, .135)], 14, (x, y, z), "beacon", "#ffffff")
wn = dyn("windows")
for c, y, z, w, h, sg in LAY["windows"]: wn.poly(arch(c, z - h / 2, w - .02, h - .01), .01, (0, sg * (Y1 + .14), 0), "window", "#ffffff", None if sg > 0 else None, .001)
g = dyn("office_glass", (OX + .05, 0, 0)); g.poly([(w0, zb), (w1, zb), (w1, zt), (w0, zt)], .01, (0, 0, 0), "officeglass", "#ffffff", Rz(pi / 2), .001)
g = dyn("office_curtain", (OX + .30, 0, 0)); [g.cloth(lambda u, v, a=a, b=b: (.03 * np.sin(u * 38) * (.6 + .4 * v), a + (b - a) * u, zb - .1 + (zt - zb + .2) * (1 - v)), 60, 6, "felt", "#6a1512", .01) for a, b in ((w0 - .05, w0 + .75), (w1 - .75, w1 + .05))]
# loose toys for the belt and the doll parts
rr = np.random.default_rng(8)
for f_ in TOYS: f_(dyn("toy_" + f_.__name__), rr)
gift(dyn("toy_gift"), rr, (.24, .22, .18)); g = dyn("toy_box"); g.box((.24, .20, .012), (0, 0, .006), "pine", "#c8a070", .002); [g.box((.24, .012, .10), (0, s * .10, .05), "pine", "#c8a070", .002) for s in (-1, 1)]; [g.box((.012, .20, .10), (s * .12, 0, .05), "pine", "#c8a070", .002) for s in (-1, 1)]
jf_body(dyn("jf_body")); [jf_head(dyn("jf_head_" + f_), f_) for f_ in ("smile", "stern", "asleep")]; [jf_hat(dyn("jf_hat_" + n_), c) for n_, c in (("red", "#a81d18"), ("green", "#2a6a38"), ("blue", "#2a4f86"))]; [jf_arm(dyn(f"jf_arm_{c}_{'L' if s > 0 else 'R'}"), s, c == "black") for s in (-1, 1) for c in ("white", "black")]; jf_key(dyn("jf_key"))
g = dyn("hammer"); g.cyl(.010, .20, (0, 0, 0), 10, "pine", rot=Ry(pi / 2)); g.cyl(.020, .075, (.10, 0, 0), 14, "steel", rot=Rx(0))
g = dyn("torch"); g.lathe([(0, 0), (.017, 0), (.019, .01), (.019, .115), (.024, .130), (.034, .150), (.036, .172), (.032, .174), (.028, .160), (0, .155)], 20, (0, 0, 0), "brass", "#8a6a3c"); g.lathe([(.031, 0), (0, .004)], 18, (0, 0, .168), "glow", "#fff0d0"); g.box((.010, .006, .022), (0, -.020, .095), "paint", "#a8261f", .002)

LAY["colliders"] = COL; LAY["bench"] = dict(x=bx, y=by, z=BZ); LAY["nut"] = [nx, ny]; LAY["press"] = px; LAY["furnace"] = [fx, fy]; LAY["tree"] = [tx, ty]; LAY["office"] = [OX, (w0 + w1) / 2, zb, zt, MZ]; LAY["belt"] = [cx0, cx1, CZ + .012]
json.dump(LAY, open(os.path.join(ASSETS, "factory.json"), "w"), separators=(",", ":"))
print("arch tris", A.tris(), "roof", roof.tris(), "props", P.tris(), "dyn", sum(g.tris() for g, _ in D.values()), "colliders", len(COL))
glb = GLB(); [glb.mesh(n_, g, pos) for n_, (g, pos) in D.items()]; glb.save(os.path.join(ASSETS, "factory_dyn.glb"))

# --- lighting, preview and bake ------------------------------------------------------------------------------------------
MODE = sys.argv[1] if len(sys.argv) > 1 else "build"
MEAN = dict(floor="#6b472e", brick="#6b473b", plaster="#ad997a", iron="#38353a", steel="#9c9c9e", paint="#d1cfcf", felt="#bdbdbd", leather="#b8b8b8", skin="#d4d4d4", concrete="#615e59", timber="#472e1c", pine="#ab7a4c")
def lights(group):
    """One light rig per bake channel. A,B,C lamp banks; D decorations and furnace; M moonlight; E emergency red."""
    from mathutils import Vector
    def add(kind, pos, e, rad=.05, look=None, **k):
        l = bpy.data.lights.new("L_" + group, kind); l.energy = e
        if kind == "AREA": l.shape = "RECTANGLE"; l.size, l.size_y = rad
        elif kind == "SUN": l.angle = rad
        else: l.shadow_soft_size = rad
        for a, b in k.items(): setattr(l, a, b)
        o = bpy.data.objects.new("L_" + group, l); o.location = pos
        if look is not None: o.rotation_euler = Vector(look).to_track_quat("-Z", "Y").to_euler()
        bpy.context.scene.collection.objects.link(o)
    if group in "ABC": [add("SPOT", (x, y, z - .07), 150 if z > 2.5 else 70, .06, (0, 0, -1), spot_size=2.75, spot_blend=.6) for x, y, z, k in LAY["lamps"] if k == group]
    if group == "D":
        [add("POINT", (tx + a, ty + b, z), 14, .12) for a, b, z in ((1.7, -.8, 1.0), (.4, -1.75, 1.3), (1.2, -1.1, 2.3), (.5, -.6, 3.6), (-1.2, -1.3, 1.6))]; add("AREA", (fx, fy - 1.0, .80), 60, (.5, .36), (0, -1, -.15)); add("AREA", (OX - .10, (w0 + w1) / 2, (zb + zt) / 2), 60, (4.0, 1.1), (-1, 0, -.2)); [add("POINT", (p[0], p[1], p[2] - .12), 1.6, .04) for p in LAY["bulbs"]]
    if group == "M":
        [add("AREA", (c, sg * (Y1 + .02), z), 26 if sg > 0 else 9, (w * .8, h * .85), (0, -sg, -.25)) for c, y, z, w, h, sg in LAY["windows"]]; add("SUN", (0, 20, 12), 3.2, .012, (-.28, -1, -.72))
    if group == "E": [add("POINT", (x + (-.22 if x > 0 else .22) * (abs(x) > 1), y - (.2 * np.sign(y) if abs(x) < 1 else 0), z + (.0 if z < 3 else .08)), 34, .05) for x, y, z in LAY["beacons"]]
def scene(simple):
    clear(); arrs = [A.arrays(), roof.arrays()]; mats = list(A.mats); rm = np.array([mats.index(m) if m in mats else (mats.append(m) or len(mats) - 1) for m in roof.mats]); a, b = arrs; nA = len(a[0]); arch_ = [np.concatenate([a[i], b[i]]) for i in range(8)]; arch_[4] = np.concatenate([a[4], b[4] + nA]); arch_[5] = np.concatenate([a[5], rm[b[5]]])
    oa = to_object(arch_, "arch", mats); op = to_object(P, "props"); skip = ("bulb", "xmas", "window", "office_glass", "beacons", "toy_", "jf_", "card", "hammer", "torch", "fuse", "furnace_glow"); PLACE = dict(nut_body=(nx, ny), nut_head=(nx, ny), nut_jaw=(nx, ny))
    for n_, (g, pos) in D.items():
        if n_.startswith(skip) and (simple or n_.startswith(("toy_", "jf_", "card", "hammer", "torch", "fuse"))): continue
        o = to_object(g, n_); o.location = pos
        if n_ in PLACE: o.location = (*PLACE[n_], pos[2]); o.rotation_euler[2] = -pi / 2
    if simple:
        for m in bpy.data.materials:
            nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); d = nt.nodes.new("ShaderNodeBsdfDiffuse"); at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "tint"; mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; mx.inputs[6].default_value = (*col(MEAN.get(m.name.split(".")[0], "#ffffff")), 1); nt.links.new(at.outputs[0], mx.inputs[7]); bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(mx.outputs[2], bw.inputs[0]); nt.links.new(bw.outputs[0], d.inputs[0]); nt.links.new(d.outputs[0], o.inputs[0])
    return arch_, mats, nA, oa, op
if MODE == "preview":
    scene(False); [lights(g) for g in "ABCD"]; pal = dict(A="#ffc27a", B="#ffc27a", C="#ffc27a", D="#ff9a50", M="#86aaff")
    for o in bpy.data.objects:
        if o.name.startswith("L_"): o.data.color = col(pal[o.name[2]])
    sc = bpy.context.scene; sc.render.resolution_percentage = 100; V_ = [((-12.2, -2.6, 1.15), (0, .3, 1.5), 20), ((1, -2.3, 1.15), (1.3, 1.5, 1.05), 20), ((1.0, -3.2, 1.6), (12, 1.8, 2.0), 22), ((2, 3, 1.4), (-10, 1, 1.9), 20)]
    for i in [int(c) for c in sys.argv[3]]: render(sys.argv[2] + f"{i}.png", *V_[i], size=(960, 540), world=(.003, .004, .008), exposure=.3)
if MODE == "bake":
    import time; RES, SPP = int(sys.argv[2]), int(sys.argv[3]); arch_, mats, nA, oa, op = scene(True); sc = bpy.context.scene; import addon_utils; addon_utils.enable("cycles"); sc.render.engine = "CYCLES"; pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices()
    for d in pr.devices: d.use = d.type == "OPTIX"
    c = sc.cycles; c.device = "GPU"; c.samples = SPP; c.max_bounces = 5; c.diffuse_bounces = 5; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; c.use_adaptive_sampling = False; sc.render.use_persistent_data = True; t0 = time.time()
    me = oa.data; co = arch_[0].copy(); sq = co.copy(); sq[nA:] = sq[nA:] * .42 + [0, 60, 0]; me.vertices.foreach_set("co", sq.astype(np.float32).ravel()); lm = me.uv_layers.new(name="LM"); me.uv_layers.active = lm; bpy.context.view_layer.objects.active = oa; [o.select_set(False) for o in bpy.data.objects]; oa.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=1.13, island_margin=0, area_weight=0, correct_aspect=False, scale_to_bounds=False); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, margin_method="ADD", margin=.0009, shape_method="AABB"); bpy.ops.object.mode_set(mode="OBJECT")
    me = oa.data; lm = me.uv_layers["LM"]; me.vertices.foreach_set("co", co.astype(np.float32).ravel()); me.update(); uv = np.empty(len(me.loops) * 2, np.float32); lm.uv.foreach_get("vector", uv); uv = uv.reshape(-1, 2); t = uv.reshape(-1, 3, 2); e1, e2 = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]; print("unwrap %.0fs, atlas used %.0f%%" % (time.time() - t0, 50 * np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]).sum()))
    me.uv_layers.active = lm; lm.active_render = True; im = bpy.data.images.new("lm", RES, RES, float_buffer=True); im.colorspace_settings.name = "Non-Color"
    for m in oa.data.materials: n_ = m.node_tree.nodes.new("ShaderNodeTexImage"); n_.image = im; m.node_tree.nodes.active = n_
    va = op.data.color_attributes.new("bk", "FLOAT_COLOR", "POINT"); op.data.color_attributes.active_color = va; sc.render.bake.use_pass_color = False; sc.render.bake.use_pass_direct = sc.render.bake.use_pass_indirect = True; sc.render.bake.margin = 6; raw = {}; vr = {}
    # grey surfaces, so three light groups can share one bake as pure red, green and blue
    for tri in ("ABC", "DME"):
        t1 = time.time(); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith("L_")]; [lights(g_) for g_ in tri]
        for o in bpy.data.objects:
            if o.name.startswith("L_"): o.data.color = [1. if tri[q] == o.name[2] else 0. for q in range(3)]
        [o.select_set(False) for o in bpy.data.objects]; oa.select_set(True); bpy.context.view_layer.objects.active = oa; sc.render.bake.target = "IMAGE_TEXTURES"; bpy.ops.object.bake(type="DIFFUSE"); q = np.empty(RES * RES * 4, np.float32); im.pixels.foreach_get(q); q = q.reshape(RES, RES, 4); t2 = time.time()
        oa.select_set(False); op.select_set(True); bpy.context.view_layer.objects.active = op; sc.render.bake.target = "VERTEX_COLORS"; c.samples = 10; bpy.ops.object.bake(type="DIFFUSE"); c.samples = SPP; va = op.data.color_attributes["bk"]; p_ = np.empty(len(va.data) * 4, np.float32); va.data.foreach_get("color", p_); p_ = p_.reshape(-1, 4)
        for k, g_ in enumerate(tri): raw[g_] = q[..., k].copy(); vr[g_] = p_[:, k].copy()
        print(tri, "texture %.0fs vertex %.0fs" % (t2 - t1, time.time() - t2), "p99", [np.percentile(raw[g_], 99).round(2) for g_ in tri], "vertex mean", [vr[g_].mean().round(3) for g_ in tri])
    np.savez(os.path.join(os.environ["TEMP"], "ss_bake.npz"), uv=uv, **{"i" + k: v for k, v in raw.items()}, **{"v" + k: v for k, v in vr.items()}); pickle.dump((arch_, mats, P.arrays(), P.mats), open(os.path.join(os.environ["TEMP"], "ss_geo.pkl"), "wb"))
