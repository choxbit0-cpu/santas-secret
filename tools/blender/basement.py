"""Shift 4 area: what is under the red door. Guard room, gallery, dynamo, records, fitting room, bench room, stock, ward, post room.
usage: basement.py build | preview <prefix> <views> | bake <res> <spp>     then: pack.py 96 basement
Doorways are 1.2 m or wider and 2.5 m high, for something seven foot one. Low holes (under .86 m) are for elves only."""
import sys
from kit import *
import bakery
W = Area("basement", lockers=[], panels={}, rails=[], beds={}); A, P, solid, dyn, LAY = W.A, W.P, W.solid, W.dyn, W.LAY; r = np.random.default_rng(1892)
H, DH = 3.3, 2.5; IR, CR, RD, BRS = "#b8b0a8", "#d8ccb0", "#7a1f1a", "#a8803c"
GY, GS = 2.75, -1.35                                                                       # middles of the walls north and south of the gallery

# rooms ------------------------------------------------------------------------------------------------------
PAPERED = [(1.10, "timber", "#8a6248"), (9, "plaster", "#7a3f36")]; GREEN = [(1.15, "paint", "#33463c"), (9, "plaster", "#8c9484")]; BRICK = [(9, "brick", "#94847a")]; BLUE = [(1.1, "paint", "#3c5468"), (9, "plaster", "#93a4a8")]; WARM = [(1.0, "timber", "#a87c58"), (9, "plaster", "#b89a72")]
CE = ("timber", "#5a4a40"); LOWH = .84
W.walls(-12.4, 12.4, -1.2, 2.6, H, PAPERED, dict(N=[(10.4, 1.4, 0, DH), (5.8, 1.3, 0, DH), (-1, 1.4, 0, DH), (-8.5, 1.3, 0, DH)], S=[(9.4, 1.3, 0, DH), (3.0, 1.3, 0, DH), (-4.5, 1.6, 0, DH), (-11.0, 1.1, 0, 2.45)]), CE); W.floor(-12.4, 12.4, -1.2, 2.6, "floor", "#b8a898")
W.walls(8.6, 12.4, 2.9, 8, H, WARM, dict(S=[(10.4, 1.4, 0, DH)], N=[(11.2, 1.4, 0, 2.7)]), CE); W.floor(8.6, 12.4, 2.9, 8, "floor")
W.walls(3.2, 8.3, 2.9, 8, H, BRICK, dict(S=[(5.8, 1.3, 0, DH)], W=[(5.2, .95, 0, LOWH)])); W.floor(3.2, 8.3, 2.9, 8)
W.walls(-4.6, 2.9, 2.9, 8, H, GREEN, dict(S=[(-1, 1.4, 0, DH)], E=[(5.2, .95, 0, LOWH)], W=[(6.4, 1.2, 0, DH)])); W.floor(-4.6, 2.9, 2.9, 8, "concrete", "#a8b0a0")
W.walls(-12.4, -4.9, 2.9, 8, H, PAPERED, dict(S=[(-8.5, 1.3, 0, DH)], E=[(6.4, 1.2, 0, DH)]), CE); W.floor(-12.4, -4.9, 2.9, 8, "floor", "#a89888")
W.walls(-12.4, -9.5, -8, -1.5, H, BRICK, dict(N=[(-11.0, 1.1, 0, 2.45)], E=[(-6.3, .95, 0, LOWH)])); W.floor(-12.4, -9.5, -8, -1.5)
W.walls(-9.2, -.3, -8, -1.5, H, BRICK, dict(N=[(-4.5, 1.6, 0, DH)], W=[(-6.3, .95, 0, LOWH)])); W.floor(-9.2, -.3, -8, -1.5, "floor", "#a08c7c")
W.walls(0, 6.1, -8, -1.5, H, GREEN, dict(N=[(3.0, 1.3, 0, DH)])); W.floor(0, 6.1, -8, -1.5)
W.walls(6.4, 12.4, -8, -1.5, H, BLUE, dict(N=[(9.4, 1.3, 0, DH)]), CE); W.floor(6.4, 12.4, -8, -1.5, "floor", "#a8a090")
for x, y, w, ax in ((10.4, GY, 1.4, 0), (5.8, GY, 1.3, 0), (-1, GY, 1.4, 0), (-8.5, GY, 1.3, 0), (9.4, GS, 1.3, 0), (3.0, GS, 1.3, 0), (-4.5, GS, 1.6, 0), (-4.75, 6.4, 1.2, 1)): W.frame(x, y, w, DH, ax, .40, "#8a6248" if ax == 0 else "#ffffff", "timber" if ax == 0 else "iron", "floor")
W.shutter("rec", -1, GY, 1.4, DH - .05, 0, "RECORDS"); W.shutter("bench", -4.5, GS, 1.6, DH - .05, 0, "BENCH 4"); W.shutter("fit", -4.75, 6.4, 1.2, DH - .05, 1)
def lowhole(x, y, lab):
    """A knocked-through hole an elf can crawl along. The wall above it is solid to everybody else."""
    A.box((.42, .10, LOWH), (x, y - .50, LOWH / 2), "brick", "#6a5a54", .02); A.box((.42, .10, LOWH), (x, y + .50, LOWH / 2), "brick", "#6a5a54", .02); A.box((.42, 1.12, .12), (x, y, LOWH + .05), "timber", "#a08468", .012); W.floor(x - .16, x + .16, y - .48, y + .48, "concrete", "#8a8078", .002); solid(x, y, 2.1, .30, .95, 2.45)
lowhole(3.05, 5.2, 0); lowhole(-9.35, -6.3, 0)
def sg(x, y, F, t, w=.9, bg="#24324a", z=2.86): W.sign(T(x, y, z) @ F, w, .17, [(t, .10, 0)], bg)
sg(5.8, 2.585, FS, "DYNAMO"); sg(-1, 2.585, FS, "RECORDS"); sg(-8.5, 2.585, FS, "FITTING"); sg(10.4, 2.585, FS, "GUARD", bg="#7a1a16"); sg(9.4, -1.185, FN, "NURSERY"); sg(3.0, -1.185, FN, "PARTS"); sg(-4.5, -1.185, FN, "BENCH 4")
# joists, skirting and the hoist rail the old man hangs from
for x in np.arange(-11.6, 12.4, 1.6): A.box((.14, 3.8, .18), (x, .7, H - .09), "timber", "#6a5040", .012)
for x0, x1, y0, y1 in ((-12.3, 12.3, .9, .9), (-8.5, -8.5, .9, 7.6), (-8.5, 2.3, 6.4 - .95, 5.45), (-3.9, -3.9, 3.4, 7.5), (2.2, 2.2, 3.4, 7.5), (-3.9, 2.2, 3.45, 3.45), (-3.9, 2.2, 7.45, 7.45), (-4.5, -4.5, .9, -7.6), (9.4, 9.4, .9, -7.6), (3.0, 3.0, .9, -7.6), (5.8, 5.8, .9, 5.4)):
    cx, cy, lx, ly = (x0 + x1) / 2, (y0 + y1) / 2, abs(x1 - x0), abs(y1 - y0); v = lx > ly
    for z, w, h in ((3.075, .10, .018), (3.115, .02, .07), (3.155, .10, .018)): A.box((lx + .1, w, h) if v else (w, ly + .1, h), (cx, cy, z), "iron", IR, .003)
    n = int(max(lx, ly) / 2) + 1; [A.box((.03, .03, H - 3.15), (x0 + (x1 - x0) * (k + .5) / n, y0 + (y1 - y0) * (k + .5) / n, (H + 3.15) / 2), "iron", bevel=.004) for k in range(n)]
for y, s in ((2.6, -1), (-1.2, 1)):                                                        # dado rail
    gaps = [(-9.25, -7.75), (-1.8, -.2), (5.05, 6.55), (9.6, 11.2)] if y > 0 else [(-11.65, -10.35), (-5.4, -3.6), (2.25, 3.75), (8.65, 10.15)]; e = [-12.4, *[q for g_ in gaps for q in g_], 12.4]
    for a, b in zip(e[::2], e[1::2]): A.box((b - a, .05, .08), ((a + b) / 2, y + s * .02, 1.12), "timber", "#a07a5c", .01); A.box((b - a, .03, .16), ((a + b) / 2, y + s * .012, .08), "timber", "#7a5a44", .008)

# the gallery: every one of them has the same face and the same black gloves, except the first --------------------------------------
def portrait(g, M, year, face, black, w=1.0, h=2.14):
    with g.at(M):
        g.box((w, .04, h), (0, 0, 0), "paint", "#15100d", .004); g.box((w - .2, .012, .62), (0, -.022, -.70), "paint", "#2a1a14", .002)
        for s in (-1, 1): g.box((.09, .09, h + .09), (s * w / 2, -.02, 0), "brass", "#8a6428", .02); g.box((w + .09, .09, .09), (0, -.02, s * h / 2), "brass", "#8a6428", .02)
        with g.at(T(0, -.045, -.92), S(6.0, .72, 6.0)):
            jf_body(g); [(g.at(T(s * .049, 0, .118)), jf_arm(g, s, black), g.stack.pop()) for s in (-1, 1)]
            with g.at(T(0, 0, .150)): jf_head(g, face)
            if black: g.at(T(0, 0, .205)); jf_hat(g, "#a81d18"); g.stack.pop()
        g.box((.34, .02, .11), (0, -.075, -h / 2 + .01), "brass", "#c89a40", .004); g.text(year, .075, .004, (0, -.088, -h / 2 + .01), "paint", "#17110e", font=FB)
Z0 = 1.40; LAY["portraits"] = []
for x, side, yr, fc in ((-11.0, "N", "1893", "stern"), (-6.3, "N", "1902", "smile"), (-3.1, "N", "1919", "stern"), (1.6, "N", "1931", "smile"), (3.8, "N", "1940", "smile"), (8.1, "N", "1988", "stern"), (-8.0, "S", "1894", "smile"), (-6.2, "S", "1911", "stern"), (-2.4, "S", "1926", "smile"), (.8, "S", "1954", "smile"), (5.4, "S", "1967", "asleep"), (7.4, "S", "2003", "stern")):
    portrait(P, T(x, 2.565 if side == "N" else -1.165, Z0) @ (FS if side == "N" else FN), yr, fc, True); LAY["portraits"].append([x, 2.6 if side == "N" else -1.2, yr])
portrait(P, T(12.365, .7, Z0) @ FW, "24 DEC", "stern", True)
g = dyn("door_post", (-10.45, -1.2, 0)); g.box((1.10, .05, 2.42), (-.55, .0, 1.21), "timber", "#6a4a38", .006); portrait(g, T(-.55, .035, 1.36) @ FN, "1892", "smile", False)      # hinge on its west side seen from the gallery
LAY["post"] = [-11.0, GS, 1.1, 0]
for x, y in ((-12.0, 2.2), (12.05, -.85), (.6 - .9, 2.3), (7.0, 2.35)): A.box((.34, .30, .74), (x, y, .37), "timber", "#c09a78", .014); solid(x, y, .4, .36, .32, .8); P.lathe([(0, 0), (.06, .0), (.09, .06), (.07, .16), (.03, .22), (.045, .27)], 16, (x, y, .74), "paint", "#3a5a58"); [P.tube([(x, y, .98), (x + r.uniform(-.1, .1), y + r.uniform(-.1, .1), 1.12), (x + r.uniform(-.2, .2), y + r.uniform(-.12, .12), 1.16)], .004, 4, "felt", "#4a3a28") for _ in range(6)]
W.quad((-12.2, .2, .006), (24.2, 0, 0), (0, 1.2, 0), (0, 0, 1), "felt", "#5a1c1a", P); [W.quad((-12.2, y, .008), (24.2, 0, 0), (0, .06, 0), (0, 0, 1), "felt", "#8a6a30", P) for y in (.26, 1.28)]      # carpet runner

# guard room: the soldier's post, and the only warm place ------------------------------------------------------------------------
P.box((1.40, .10, .006), (10.4, GY - .02, .008), "paint", "#c0201a", .001); P.box((3.0, .07, .004), (10.4, 2.36, .008), "paint", "#a81c18", .001); W.sign(T(9.2, 2.915, 1.62) @ FN, .84, .36, [("IT WILL NOT", .085, .10), ("CROSS THE LINE", .085, -.01), ("keep it that way", .045, -.12)], "#7a1a16")
[P.lathe([(R1, 0), (R1 + .05, .001), (R1 + .10, 0)], 40, (10.4, 3.72, .004), "wet", "#2a1c14") for R1 in (.24, .34, .42)]; [P.box((.13, .32, .004), (10.4 + s * .12, 3.72, .007), "wet", "#15100c", .001) for s in (-1, 1)]
sx, sy = 9.15, 7.2; A.box((1.0, 1.1, .05), (sx, sy, .025), "concrete", bevel=.01); A.lathe([(0, .16), (.24, .16), (.30, .24), (.32, .5), (.28, .74), (.30, .78), (.24, .86), (.10, .92), (.085, 1.0), (.085, H)], 26, (sx, sy, 0), "iron"); solid(sx, sy, .5, .66, .66, 1.0); g = dyn("stove_glow", (sx, sy - .312, .44)); g.box((.24, .02, .17), (0, 0, 0), "ember", "#ffffff", .002); [A.box((.02, .03, .20), (sx + q, sy - .325, .44), "iron", bevel=.004) for q in (-.12, -.06, 0, .06, .12)]
A.box((1.1, .56, .05), (9.2, 5.1, .70), "timber", "#e0c8a8", .01); [A.box((.06, .06, .68), (9.2 + a * .48, 5.1 + b * .22, .34), "timber", bevel=.01) for a in (-1, 1) for b in (-1, 1)]; solid(9.2, 5.1, .4, 1.12, .58, .8); A.lathe([(.05, 0), (.06, .02), (.03, .04), (.05, .06), (.052, .15), (.03, .17), (.02, .20)], 14, (8.95, 5.1, .725), "brass", BRS); dyn("bulbsD").ball(.034, (8.95, 5.1, .845), 10, "bulbD", "#ffffff"); LAY["table"] = [9.35, 5.1, .73]
A.box((.42, .42, .05), (9.95, 5.9, .42), "timber", "#e0c8a8", .01); [A.box((.05, .05, .42), (9.95 + a * .16, 5.9 + b * .16, .21), "timber", bevel=.008) for a in (-1, 1) for b in (-1, 1)]; solid(9.95, 5.9, .25, .44, .44, .5)
for k in range(5): P.box((.05, .05, .30), (12.33, 3.6 + k * .16, 1.55), "paint", ["#a8261f", "#2f6b3c", "#c8902c", "#2c4f7a", "#d8ccb0"][k], .006); P.box((.06, .30, .02), (12.34, 3.92, 1.36), "timber", bevel=.003) if k == 0 else None     # a row of oil tins
W.sign(T(12.375, 5.1, 1.75) @ FW, .9, .5, [("GUARD", .10, .15), ("wind nightly", .06, .03), ("face the door", .06, -.06), ("say nothing", .06, -.15)], "#24402c")
# the stair up
for k in range(12): z = (k + 1) * .2; y = 8.30 + k * .25; A.box((1.40, .27, z), (11.2, y + .135, z / 2), "timber", "#a88468", .008)
A.box((1.4, 1.5, 2.4), (11.2, 12.05, 1.2), "timber", "#a88468", .008); [W.quad((11.2 + s * .70, 8, 0), (0, 4.8, 0), (0, 0, 5.2), (-s, 0, 0), "brick", "#8a7a70") for s in (-1, 1)]; W.quad((10.5, 8, 2.7), (1.4, 0, 0), (0, 3.4, 2.5), (0, -.6, -.8), "plaster", "#6a5a4c"); W.quad((10.5, 11.4, 5.2), (1.4, 0, 0), (0, 1.4, 0), (0, 0, -1), "plaster", "#6a5a4c"); W.quad((10.5, 12.8, 2.4), (1.4, 0, 0), (0, 0, 2.8), (0, -1, 0), "paint", "#5a1a16"); W.quad((10.5, 8.0, 0), (1.4, 0, 0), (0, .31, 0), (0, 0, 1), "floor"); [A.tube([(11.2 + s * .62, 8.2, 1.0), (11.2 + s * .62, 11.3, 3.4)], .025, 8, "timber", "#c8a080") for s in (-1, 1)]; solid(11.2, 8.75, 1.5, 1.6, .5, 3)
A.box((1.62, .10, .12), (11.2, 7.97, 2.74), "timber", bevel=.012); [A.box((.12, .10, 2.7), (11.2 + s * .75, 7.97, 1.35), "timber", bevel=.012) for s in (-1, 1)]; LAY["stair"] = [11.2, 8.0]

# dynamo room ------------------------------------------------------------------------------------------------------------------------------
dx, dy = 6.45, 6.75; A.box((3.3, 1.7, .22), (dx, dy, .11), "concrete", bevel=.03); solid(dx, dy, .8, 3.3, 1.7, 1.7); A.box((1.6, .22, 1.24), (dx + .05, dy - .74, .84), "paint", "#2f4a3a", .025); LAY["panels"]["dynamo"] = [dx + .05, dy - .86, 1.0]; W.sign(T(dx + .05, dy - .865, 1.60) @ FS, .8, .17, [("DYNAMO", .11, 0)], "#24324a"); A.box((1.7, .28, .08), (dx + .05, dy - .74, 1.48), "brass", BRS, .012)
A.lathe([(.44, -.42), (.62, -.40), (.64, -.36), (.64, .36), (.62, .40), (.44, .42), (.44, -.42)], 34, (dx, dy + .1, 1.02), "paint", RD, Ry(pi / 2)); [A.box((.12, .30, .70), (dx + s * .95, dy + .1, .55), "iron", IR, .02) for s in (-1, 1)]; [A.box((.30, .34, .20), (dx + s * .30, dy + .1, 1.76), "paint", RD, .02) for s in (-1, 1)]
g = dyn("rotor", (dx, dy + .1, 1.02)); g.cyl(.40, .80, (0, 0, 0), 22, "iron", "#7a706a", Ry(pi / 2)); [g.box((.82, .05, .05), (0, math.cos(a) * .40, math.sin(a) * .40), "brass", "#a8703c", .004, Rx(a)) for a in np.linspace(0, 2 * pi, 14, endpoint=False)]; g.cyl(.05, 2.7, (0, 0, 0), 12, "steel", rot=Ry(pi / 2)); g.lathe([(.50, -.07), (.58, -.07), (.58, .07), (.50, .07), (.50, -.07)], 36, (1.25, 0, 0), "iron", IR, Ry(pi / 2)); [g.box((.07, .07, 1.05), (1.25, 0, 0), "iron", IR, .01, Rx(a)) for a in (0, pi / 3, 2 * pi / 3)]; g.cyl(.17, .16, (-1.15, 0, 0), 20, "brass", "#a8703c", Ry(pi / 2))
W.pipe([(dx - .3, dy + .1, 1.86), (dx - .3, dy + .1, 2.9), (4.4, 7.86, 2.9), (4.4, 7.86, 2.05)], .04, "leather", "#1a1614"); W.pipe([(dx + .3, dy + .1, 1.86), (dx + .3, dy + .1, 3.05), (8.2, 3.2, 3.05)], .04, "leather", "#1a1614")
bx, bz = 4.35, 1.42; A.box((1.30, .08, .98), (bx, 7.95, bz), "timber", "#7a5a44", .015); P.box((1.14, .02, .82), (bx, 7.90, bz), "plaster", "#c8c4bc", .006); solid(bx, 7.95, 1.4, 1.3, .16, 1.2); LAY["board"] = [bx, 7.888, bz]; W.sign(T(bx, 7.90, bz + .60) @ FS, .9, .15, [("ONE CORD, ONE ROOM", .065, 0)], "#7a1a16")
for x, z, t in ((-.38, .17, "LAMPS"), (-.12, .17, "RECORDS"), (.28, .17, "BENCH 4"), (-.38, -.07, "STAIR"), (-.12, -.07, "POST"), (.28, -.07, "BELL")): P.text(t, .048, .002, (bx + x, 7.888, bz + z + .115), "paint", "#17110e", font=FB)
P.box((.19, .002, .010), (bx - .12, 7.8875, bz - .07 + .128), "paint", "#17110e", .0004); P.box((.34, .003, .003), (bx + .28, 7.887, bz + .10), "paint", "#17110e", .0004)
A.box((.5, .5, .9), (7.95, 3.3, .45), "pine", "#a88a60", .01); solid(7.95, 3.3, .45, .5, .5, .9); [P.tube([(3.4 + .5 * abs(math.sin(k)), 3.4 + .15 * k, .03 + .03 * (k % 2)) for k in np.linspace(0, 8, 40)], .015, 5, "leather", "#1a1614")]
W.gauge(T(7.55, 7.96, 1.7), .15, -1.6); W.gauge(T(7.95, 7.96, 1.7), .10, .4); W.beacon(5.8, 3.0, 2.75)

# records: every drawer is somebody ---------------------------------------------------------------------------------------------------------
def cabinet(g, w, h, c0="#5a4a34"):
    g.box((w, .66, h), (0, 0, h / 2), "timber", c0, .012); g.box((w + .05, .72, .05), (0, 0, h), "timber", "#8a7050", .01); n, m = max(1, round(w / .48)), 7
    for s in (-1, 1):
        for i in range(n):
            for j in range(m):
                x, z = -w / 2 + (i + .5) * w / n, .16 + (j + .5) * (h - .22) / m; o = r.uniform(.10, .26) if r.random() < .06 else 0; g.box((w / n - .035, .02 + o, (h - .22) / m - .03), (x, s * (.335 + o / 2), z), "pine", "#8a6c4c", .004); g.box((.13, .004, .055), (x, s * (.348 + o), z + .03), "paint", CR, .0008); g.box((.05, .016, .012), (x, s * (.352 + o), z - .045), "brass", BRS, .002)
for y in (4.45, 6.45):
    with P.at(T(-.8, y, 0)): cabinet(P, 4.8, 2.12)
    solid(-.8, y, 1.05, 4.84, .72, 2.1); W.solid(-.8, y, 1.05, 4.8, .7, 2.1)
for t, y, x in (("A to F", 4.45, -3.22), ("G to N", 6.45, -3.22), ("O to W", 4.45, 1.62), ("X Y Z", 6.45, 1.62)): W.sign(T(x, y, 1.75) @ (FW if x < 0 else FE), .5, .16, [(t, .075, 0)], "#24402c")
g = dyn("cab_fall"); g.at(T(0, 0, .40), Rx(pi / 2 - .12), T(0, 0, -.62)); cabinet(g, 1.15, 1.35); g.stack.pop(); [g.box((.13, .19, .003), (r.uniform(-.9, .9), r.uniform(-.7, .7), .006 + k * .0006), "paint", CR, .0005, Rz(r.uniform(0, 3))) for k in range(26)]
lx, ly = 2.3, 7.35; A.box((.56, .46, .06), (lx, ly, .05), "timber", bevel=.012); A.box((.12, .12, 1.0), (lx, ly, .55), "timber", bevel=.012); A.box((.86, .56, .04), (lx, ly - .02, 1.04), "timber", "#c8a078", .01, Rx(-.42)); solid(lx, ly, .6, .62, .5, 1.2)
with P.at(T(lx, ly - .03, 1.075), Rx(-.42)):
    P.box((.76, .50, .02), (0, 0, .005), "leather", "#5a1614", .004)
    for s in (-1, 1): P.box((.34, .46, .045), (s * .18, 0, .035), "paint", "#e4d8b8", .008); [P.box((.26 * r.uniform(.6, 1), .006, .0008), (s * .18, .16 - k * .035, .0582), "paint", "#2a2018", .0002) for k in range(10)]
LAY["list"] = [lx, ly - .05, 1.12]; A.box((.9, .04, .5), (lx - .1, 7.97, 1.95), "timber", "#5a4034", .01); P.text("THE LIST", .13, .008, (lx - .1, 7.94, 1.99), "brass", "#e0b050", font=FB); P.text("checked twice", .055, .005, (lx - .1, 7.94, 1.84), "paint", CR, font=FI)
A.box((.7, .5, .04), (-4.15, 3.35, .78), "timber", bevel=.01); [A.box((.05, .05, .76), (-4.15 + a * .3, 3.35 + b * .2, .38), "timber", bevel=.008) for a in (-1, 1) for b in (-1, 1)]; solid(-4.15, 3.35, .4, .72, .52, .8); [P.box((.22, .30, .03), (-4.2 + r.uniform(-.05, .05), 3.35, .815 + k * .03), "paint", "#c8b890", .003, Rz(r.uniform(-.2, .2))) for k in range(6)]; W.beacon(-1, 3.02, 2.75)

# fitting room -------------------------------------------------------------------------------------------------------------------------------------
def suit(x, y, rz, state=2):
    """Tailor's dummy at his size: 0 bare, 1 half made, 2 finished."""
    with P.at(T(x, y, 0), Rz(rz)):
        [P.tube([(0, 0, .30), (math.cos(a) * .28, math.sin(a) * .28, .03)], .022, 6, "iron") for a in (.5, 2.6, 4.7)]; P.cyl(.022, .8, (0, 0, .66), 10, "iron"); c = ("#c8b090", "#8a2420", "#8e1c18")[state]; P.lathe([(0, .95), (.34, .95), (.40, 1.10), (.41, 1.28), (.35, 1.52), (.30, 1.70), (.13, 1.84), (.09, 1.90), (0, 1.91)], 30, (0, 0, 0), "felt", c, S(1.08, .86, 1), 9)
        if state: P.lathe([(.36, .93), (.44, .97), (.44, 1.04), (.40, 1.07)], 30, (0, 0, 0), "felt", "#d8cfc0", S(1.08, .86, 1), 9)
        if state == 2: P.lathe([(.405, 1.20), (.430, 1.22), (.430, 1.30), (.405, 1.32)], 30, (0, 0, 0), "leather", "#17110e", S(1.08, .86, 1), 9); P.box((.13, .03, .11), (0, -.37, 1.26), "brass", "#c89a40", .008); P.box((.09, .02, .62), (0, -.31, 1.52), "felt", "#d8cfc0", .02, Rx(-.16))
        for s in (-1, 1):
            if state > (0 if s < 0 else 1): P.tube([(s * .34, 0, 1.70), (s * .50, -.02, 1.46), (s * .53, -.06, 1.12)], [.11, .10, .085], 12, "felt", c); P.lathe([(.07, 0), (.11, .02), (.11, .08), (.07, .10)], 14, (s * .53, -.06, 1.04), "felt", "#d8cfc0")
        P.cyl(.10, .02, (0, 0, 1.91), 16, "timber")
    solid(x, y, .9, .74, .66, 1.8)
suit(-11.4, 4.6, .5); suit(-10.3, 7.2, .15); suit(-6.0, 4.0, -.9, 1); suit(-7.3, 7.35, -.2, 0)
for x, y, F in ((-12.22, 3.4, FE), (-9.0, 7.86, FS), (-5.05, 5.0, FW)):                          # mirrors, all turned to the wall
    with A.at(T(x, y, 1.05) @ F): A.box((.80, .05, 1.96), (0, 0, 0), "pine", "#8a6a4c", .008); [A.box((.80, .03, .08), (0, -.035, z), "timber", bevel=.006) for z in (-.8, 0, .8)]; [A.box((.08, .03, 1.96), (s * .36, -.035, 0), "timber", bevel=.006) for s in (-1, 1)]; A.tube([(-.3, -.06, .75), (0, -.08, .68), (.3, -.06, .75)], .006, 4, "steel")
A.box((1.9, .85, .06), (-8.7, 5.35, .80), "timber", "#e0c8a8", .012); [A.box((.09, .09, .78), (-8.7 + a * .85, 5.35 + b * .34, .39), "timber", bevel=.012) for a in (-1, 1) for b in (-1, 1)]; solid(-8.7, 5.35, .4, 1.92, .87, .82); P.cloth(lambda u, v: (-9.4 + u * 1.0, 5.05 + v * .6, .845 + .012 * np.sin(u * 14 + v * 6)), 22, 12, "felt", "#8e1c18", .01); P.tube([(-8.3 + .10 * math.cos(k) * k / 6, 5.35 + .10 * math.sin(k) * k / 6, .84 + .002 * k) for k in np.linspace(1, 12, 60)], .006, 4, "paint", "#d8b860"); [P.box((.16, .012, .008), (-7.95, 5.2 + k * .1, .838), "steel", rot=Rz(.3 * k)) for k in range(3)]; LAY["tailor"] = [-8.35, 5.35, .84]
cxr, cyr = -11.75, 7.2                                                                         # where the first one was kept
with A.at(T(cxr, cyr, 0), Rz(.6)):
    A.box((1.1, .9, .10), (0, 0, .05), "iron", IR, .015); [A.box((.09, .09, 2.5), (s * .48, .32, 1.25), "iron", IR, .01) for s in (-1, 1)]; [A.box((1.05, .07, .09), (0, .32, z), "iron", IR, .01) for z in (1.0, 1.7, 2.46)]; A.box((.34, .05, 1.5), (0, .28, 1.2), "timber", "#5a4030", .01)
    [P_ for P_ in ()]
with P.at(T(cxr, cyr, 0), Rz(.6)): [P.tube([(s * .44, .27, z), (s * .34, .02, z - .22), (s * .20, -.04, z - .46)], .022, 6, "leather", "#3a2418") for s in (-1, 1) for z in (1.72, 1.02)]; P.tube([(0, .24, 2.44), (.02, .10, 2.25), (0, .05, 2.05)], .012, 6, "iron"); P.box((.34, .012, .15), (0, .235, 2.18), "brass", BRS, .004); P.text("No. 1", .11, .004, (0, .227, 2.18), "paint", "#17110e", font=FB)
solid(cxr, cyr, 1.2, 1.1, .9, 2.4, .6)
for k in range(58):                                                                            # tallies, scratched by something counting
    x = -12.385; a = k % 10; b = k // 10; P.box((.006, .006, .13), (x, 4.35 + a * .055 + (a > 4) * .05 + r.uniform(-.005, .005) + (b % 2) * .7, 1.95 - (b // 2) * .20), "paint", "#d8cfb8", .001, Rx(r.uniform(-.15, .15)))
W.beacon(-8.5, 3.02, 2.75)

# the bench, at his size --------------------------------------------------------------------------------------------------------------------------------
gx, gy, gz = -4.9, -5.55, 1.72; LAY["bigbench"] = [gx, gy, gz]
P.box((3.9, 2.3, .18), (gx, gy, gz - .09), "pine", "#c8a880", .02); [A.box((.26, .26, gz - .18), (gx + a * 1.75, gy + b * .98, (gz - .18) / 2), "timber", "#c8a080", .02) for a in (-1, 1) for b in (-1, 1)]; [solid(gx + a * 1.75, gy + b * .98, .8, .28, .28, 1.6) for a in (-1, 1) for b in (-1, 1)]; A.box((3.4, .12, .30), (gx, gy + 1.0, gz - .34), "timber", "#b08a68", .015); A.box((3.4, .12, .30), (gx, gy - 1.0, gz - .34), "timber", "#b08a68", .015); [P.box((.12, 2.3, .34), (gx + s * 1.93, gy, gz + .12), "pine", "#a87c50", .012) for s in (-1, 1)]; P.box((3.9, .12, .52), (gx, gy - 1.12, gz + .22), "pine", "#a87c50", .012)
with P.at(T(gx, gy, gz)):
    P.box((1.2, .95, .05), (-.05, .12, .02), "felt", "#4a5a3a", .01)
    with P.at(T(-.65, .22, .20), Rz(.3 + pi), Rx(-1.25), S(6.6)): jf_head(P, "stern")
    with P.at(T(.42, .60, .16), Rz(1.2), Rx(1.45), S(7.5)): jf_arm(P, 1, True)
    with P.at(T(.80, -.20, .16), Rz(2.0), Rx(1.45), S(7.5)): jf_arm(P, -1, True)
    P.cyl(.055, 1.1, (.10, .86, .06), 12, "timber", rot=Ry(pi / 2)); P.box((.18, .36, .18), (.68, .86, .09), "steel", bevel=.02)
    [P.box((.60, .42, .30), (x, -.80, .15), "paint", c_, .02) for x, c_ in ((-1.35, "#7a2f2a"), (-.45, "#2f4a5a"), (.45, "#4a5a3a"), (1.35, "#7a5a2a"))]
P.box((.52, .02, .70), (gx + .9, gy + 1.165, gz - .56), "paint", "#e6dcc0", .003); [P.text(t, s_, .003, (gx + .9, gy + 1.179, gz - .56 + z), "paint", "#17110e" if c_ else "#8e1c18", FN, font=FB) for t, s_, z, c_ in (("ORDER No. 1", .075, .25, 1), ("Face    STERN", .055, .12, 1), ("Hat    RED", .055, .03, 1), ("Hands    BLACK", .055, -.06, 1), ("24th December", .055, -.19, 0))]; LAY["bigcard"] = [gx + .9, gy + 1.18, gz - .56]
[A.box((.7, .5, h), (gx - 1.4 + 0, gy + 1.65 + k * .30 - .2, h / 2), "pine", "#a88460", .01) for k, h in ()]
A.box((.62, .62, .08), (gx + .2, gy - 1.75, .95), "timber", "#c8a080", .015); [A.box((.10, .10, .95), (gx + .2 + a * .25, gy - 1.75 + b * .25, .47), "timber", bevel=.012) for a in (-1, 1) for b in (-1, 1)]; solid(gx + .2, gy - 1.75, .5, .64, .64, 1)   # his stool
with P.at(T(-1.25, -7.3, 0), Ry(-.13), S(6.2)): P.cyl(.013, .27, (0, 0, .135), 14, "timber", "#c8a078"); P.box((.10, .036, .036), (0, 0, .285), "steel", bevel=.004)
solid(-1.35, -7.3, .9, .7, .5, 1.9)
for x, y, s in ((-8.3, -2.2, 1.0), (-7.6, -2.1, .8), (-.95, -2.3, 1.1), (-.95, -3.5, .85)):          # crates of what is left over
    A.box((s * .9, s * .9, s * .9), (x, y, s * .45), "pine", "#a88a60", .01); [A.box((s * .93, .03, .10), (x, y + k * s * .455, z), "timber", "#c8a880", .006) for k in (-1, 1) for z in (.1, s * .8)]; solid(x, y, s * .45, s * .92, s * .92, s * .9)
P.box((2.6, .03, 1.5), (gx, -7.96, 2.1), "pine", "#8a6a4c", .008)
for k in range(5):                                                                              # paper patterns of hands, smaller to larger
    with P.at(T(gx - 1.0 + k * .5, -7.93, 1.85), S(.55 + k * .16)): P.box((.20, .006, .22), (0, 0, 0), "paint", CR, .003); [P.box((.036, .006, .19 - abs(q - 1.4) * .03), (-.072 + q * .048, 0, .18), "paint", CR, .003) for q in range(4)]; P.box((.045, .006, .15), (.125, 0, .03), "paint", CR, .003, Ry(.55))
    P.text(("Bram", "Isolde", "Corin", "Pip", "Wren")[k], .07, .003, (gx - 1.0 + k * .5, -7.93, 1.48), "paint", "#17110e" if k < 4 else "#8e1c18", font="segoesc.ttf")
A.box((.06, .92, .10), (-9.17, -6.3, .92), "brass", BRS, .01); W.sign(T(-9.17, -6.3, 1.18) @ FE, .72, .20, [("POST", .13, 0)], "#7a1a16"); g = dyn("hatch", (-9.30, -6.3, .82)); g.box((.03, .92, .78), (0, 0, -.39), "iron", IR, .006); g.box((.02, .60, .06), (.02, 0, -.16), "brass", BRS, .004); LAY["hatch"] = [-9.35, -6.3]
[A.box((2.2, .05, .05), (gx, gy + q, H - .03), "iron", bevel=.004) for q in np.linspace(-1.1, 1.1, 9)]; [A.box((.05, 2.2, .05), (gx + q, gy, H - .03), "iron", bevel=.004) for q in (-1.1, 0, 1.1)]; W.beacon(-6.6, -1.62, 2.7)

# parts store ------------------------------------------------------------------------------------------------------------------------------------------------
def shelf(x0, x1, y, F=1, d=.46):
    c = (x0 + x1) / 2; [A.box((.07, d, 2.3), (x, y, 1.15), "timber", bevel=.01) for x in (x0, c, x1)]; [A.box((x1 - x0, d, .035), (c, y, z), "pine", "#a07c58", .006) for z in (.25, .85, 1.45, 2.05)]; solid(c, y, 1.1, x1 - x0 + .08, d, 2.3)
    return [(x0 + .2 + k * .30, z) for z in (.27, .87, 1.47, 2.07) for k in range(int((x1 - x0 - .3) / .30) + 1)]
for i, (x, z) in enumerate(shelf(.35, 2.85, -7.72) + shelf(3.2, 5.8, -7.72)):
    y = -7.70; q = i % 7 if z < 2 else 5
    if z in (.87, 1.47) and x < 2.9:
        with P.at(T(x, y, z), Rz(pi + r.uniform(-.15, .15) + (1.2 if i == 13 else 0)), S(3.4)): jf_head(P, "asleep" if i != 13 else "stern")
    elif q in (0, 3): P.cyl(.09, .24, (x, y, z + .12), 16, "paint", "#7a8a88"); P.cyl(.092, .03, (x, y, z + .25), 16, "brass", BRS); [P.ball(.018, (x + r.uniform(-.06, .06), y + .085, z + r.uniform(.04, .19)), 8, "eye" if k % 2 else "paint", "#0c0706" if k % 2 else "#efe6d2") for k in range(5)]
    elif q in (1, 5): P.box((.24, .32, .20), (x, y, z + .10), "pine", "#b89a74", .006); P.box((.10, .004, .07), (x, y + .163, z + .11), "paint", CR, .001)
    else: [P.at(T(x + (k - 1) * .07, y + .05, z + .10), Rz(r.uniform(0, 6)), Rx(1.4), S(2.4)) and None or (jf_arm(P, 1, r.random() < .4), P.stack.pop()) for k in range(3)]
A.tube([(.05, -4.6, 2.35), (6.05, -4.6, 2.35)], .03, 8, "iron")
for x in np.arange(.5, 5.9, .42):                                                                # arms on hooks, his length
    if abs(x - 3.0) < .7: continue
    P.tube([(x, -4.6, 2.35), (x, -4.6, 2.2)], .007, 5, "steel"); P.at(T(x, -4.6, 2.18), Rz(r.uniform(0, 6)), S(7.2)); jf_arm(P, 1, r.random() < .7); P.stack.pop()
A.box((1.5, .7, .06), (1.2, -2.35, .80), "timber", "#e0c8a8", .01); [A.box((.08, .08, .78), (1.2 + a * .65, -2.35 + b * .26, .39), "timber", bevel=.01) for a in (-1, 1) for b in (-1, 1)]; solid(1.2, -2.35, .4, 1.52, .72, .82); LAY["partstable"] = [1.2, -2.35, .84]; W.sign(T(.03, -2.4, 1.8) @ FE, 1.0, .34, [("RETURNED STAFF", .09, .05), ("strip and sort", .06, -.09)], "#7a1a16")
[P.lathe([(0, 0), (.16, 0), (.20, .10), (.19, .28), (.11, .40), (.04, .44), (.06, .50), (.035, .51)], 14, (x, y, 0), "felt", "#a8906a", None, 9) for x, y in ((5.7, -3.4), (5.75, -2.9), (5.35, -3.15))]; solid(5.6, -3.1, .3, .8, 1.0, .6)

# nursery ------------------------------------------------------------------------------------------------------------------------------------------------------------
def bed(cx, cy, rz, name, made=False):
    M = T(cx, cy, 0) @ Rz(rz)
    with A.at(M): [A.box((.06, .06, h), (sx_ * .36, y, h / 2), "iron", "#d8d4cc", .012) for sx_ in (-1, 1) for y, h in ((.70, .92), (-.70, .56))]; [A.box((.70, .03, .04), (0, .70, z), "iron", "#d8d4cc", .008) for z in (.5, .9)]; [A.box((.02, .02, .4), (q, .70, .70), "iron", "#d8d4cc", .004) for q in (-.24, -.12, 0, .12, .24)]; A.box((.70, .03, .04), (0, -.70, .52), "iron", "#d8d4cc", .008); [A.box((.04, 1.4, .08), (sx_ * .35, 0, .26), "iron", "#d8d4cc", .008) for sx_ in (-1, 1)]
    with P.at(M):
        P.box((.64, 1.34, .13), (0, 0, .35), "felt", "#a89c84" if not made else "#e0d8c4", .045)
        if made: P.box((.46, .24, .10), (0, .50, .455), "felt", "#f0e8d8", .045); P.cloth(lambda u, v: ((u - .5) * .80, .34 - v * 1.02, .435 + .012 * np.sin(u * 9 + v * 4) - .20 * np.maximum(np.abs(u - .5) * 2 - .82, 0) / .18), 30, 26, "felt", "#8c2420", .02, 0, lambda u, v: np.where(((np.floor(u * 6) + np.floor(v * 7)) % 2)[..., None] > 0, col("#8c2420"), col("#e0d0ac") * .85))
        P.box((.34, .012, .10), (0, .675, .70), "brass", BRS, .003); P.text(name, .060, .004, (0, .666, .70), "paint", "#17110e", font=FB)
    c, s = abs(math.cos(rz)), abs(math.sin(rz)); solid(cx, cy, .3, .82 * c + 1.5 * s, .82 * s + 1.5 * c, .6); LAY["beds"][name] = [cx, cy, rz]
for n_, x, y, rz in (("OSWIN", 7.2, -4.0, pi / 2), ("HALE", 7.2, -5.6, pi / 2), ("BRAM", 7.2, -7.2, pi / 2), ("ISOLDE", 11.6, -4.0, -pi / 2), ("CORIN", 11.6, -5.6, -pi / 2), ("PIP", 11.6, -7.2, -pi / 2), ("WREN", 9.4, -7.15, pi)): bed(x, y, rz, n_, n_ == "WREN")
[P.lathe([(0, 0), (.055, 0), (.0, .003)], 5, (x, y, 0), "paint", "#d8c070") for x, y in ()]
for k in range(26):                                                                              # paper stars on the wall over her bed
    x, z = 9.4 + r.uniform(-2.4, 2.4), r.uniform(1.5, 2.9); a = r.uniform(0, 1); s = r.uniform(.03, .06); P.poly([(math.cos(a + i * pi / 5) * (s if i % 2 == 0 else s * .42), math.sin(a + i * pi / 5) * (s if i % 2 == 0 else s * .42)) for i in range(10)], .004, (x, -7.985, z), "paint", "#c8b060", None, .0005)
A.box((.36, .34, .44), (10.3, -7.72, .22), "timber", "#e0b890", .012); solid(10.3, -7.72, .22, .38, .36, .44); A.lathe([(.05, 0), (.06, .02), (.03, .04), (.05, .06), (.052, .15), (.03, .17), (.02, .20)], 14, (10.3, -7.72, .44), "brass", BRS); dyn("bulbsD").ball(.034, (10.3, -7.72, .56), 10, "bulbD", "#ffffff"); LAY["night"] = [10.3, -7.72, .45]
with P.at(T(7.9, -2.3, 0), Rz(.8), S(3.2)): horse(P, np.random.default_rng(4))
solid(7.9, -2.3, .4, .9, .7, .8)
for k, (x, y) in enumerate(((7.35, -4.0), (11.5, -5.7), (11.45, -7.1))):
    with P.at(T(x, y, .42), Rz(k * 2.1), S(1.6)): bear(P, np.random.default_rng(k + 2))
W.beacon(9.4, -1.62, 2.75)

# post room: letters home ----------------------------------------------------------------------------------------------------------------------------------------------------
for k in range(420):
    a, d = r.uniform(0, 2 * pi), r.random() ** .5 * 1.25; h = .62 * (1 - d / 1.3) ** 1.2; P.box((.15, .10, .004), (-11.35 + math.cos(a) * d * .85, -6.9 + math.sin(a) * d * .8, h + .01 + r.uniform(0, .02)), "paint", ("#d8ccb0", "#c8b890", "#e4dcc4")[k % 3], .0008, Rz(r.uniform(0, 6)) @ Rx(r.uniform(-.4, .4)) @ Ry(r.uniform(-.4, .4)))
P.lathe([(0, .60), (.35, .46), (.8, .16), (1.15, 0)], 20, (-11.35, -6.9, 0), "felt", "#8a7a5c", S(.85, .8, 1), 9); solid(-11.35, -6.9, .3, 1.7, 1.6, .55)
for x, y in ((-12.0, -5.2), (-11.6, -4.9), (-12.05, -4.55), (-12.0, -3.9), (-11.55, -4.2)): P.lathe([(0, 0), (.18, 0), (.23, .12), (.21, .34), (.12, .48), (.05, .52), (.07, .58), (.04, .59)], 14, (x, y, 0), "felt", "#a8906a", None, 9)
solid(-11.85, -4.5, .3, 1.0, 1.7, .7); A.box((.06, 1.7, 1.5), (-12.36, -2.9, 1.5), "timber", bevel=.01); [A.box((.24, 1.7, .025), (-12.24, -2.9, .8 + k * .24), "pine", "#a07c58", .004) for k in range(7)]; [A.box((.24, .025, 1.44), (-12.24, -3.74 + k * .28, 1.52), "pine", "#a07c58", .004) for k in range(7)]; solid(-12.24, -2.9, 1.4, .26, 1.72, 1.7)
[P.box((.16, .12, .05), (-12.22, -3.6 + (k % 6) * .28, .84 + (k // 6) * .24), "paint", CR, .003, Rz(r.uniform(-.2, .2))) for k in range(36) if r.random() < .7]
A.box((.9, .55, .05), (-10.05, -3.2, .72), "timber", "#e0c8a8", .01); [A.box((.05, .05, .70), (-10.05 + a * .38, -3.2 + b * .2, .35), "timber", bevel=.008) for a in (-1, 1) for b in (-1, 1)]; solid(-10.05, -3.2, .4, .92, .57, .8); A.lathe([(.05, 0), (.06, .02), (.03, .04), (.05, .06), (.052, .15), (.03, .17), (.02, .20)], 14, (-9.8, -3.1, .745), "brass", BRS); dyn("bulbsD").ball(.034, (-9.8, -3.1, .865), 10, "bulbD", "#ffffff"); LAY["desk"] = [-10.12, -3.2, .75]; W.sign(T(-11.0, -7.985, 2.2) @ FN, 1.3, .20, [("LETTERS HOME", .12, 0)], "#24402c"); W.sign(T(-11.0, -7.985, 1.98) @ FN, .8, .12, [("Fridays", .07, 0)], "#24402c")

# wardrobes: the same doors as the lockers upstairs, and nothing that lives here can open one -----------------------------------------------------------
LW, LD, LH = .60, .54, 1.74
def wardrobe(x, y, F, n=1, use=0):
    for i in range(n):
        M = T(x, y, 0) @ F @ T((i - (n - 1) / 2) * LW, 0, 0); c = ("#6a4c38", "#604432")[i % 2]
        with A.at(M):
            [A.box((.024, LD, LH), (k * (LW / 2 - .012), 0, LH / 2), "timber", c, .004) for k in (-1, 1)]; A.box((LW, .024, LH), (0, LD / 2 - .012, LH / 2), "timber", c, .004); A.box((LW + .03, LD + .03, .05), (0, 0, LH), "timber", c, .012); A.box((LW, LD, .06), (0, 0, .03), "timber", c, .006)
            if i != use: A.box((LW - .04, .024, LH - .10), (0, -LD / 2 + .012, LH / 2 + .02), "timber", c, .005); A.box((LW - .20, .014, .5), (0, -LD / 2 - .004, 1.2), "timber", "#8a6248", .006); P.ball(.018, (.21, -LD / 2 - .02, .92), 10, "brass", "#c89a40")
            else: p = (M @ [0, 0, 0, 1])[:3]; h = (M @ [-LW / 2 + .02, -LD / 2 + .012, 0, 1])[:3]; f = M[:3, :3] @ [0, -1, 0]; LAY["lockers"].append([round(float(v), 3) for v in (p[0], p[1], math.atan2(-f[0], f[1]), h[0], h[1], math.atan2(M[1, 0], M[0, 0]))])
    c, s = abs(F[0, 0]), abs(F[1, 0]); w = n * LW; solid(x, y, LH / 2, w * c + LD * s, w * s + LD * c, LH)
wardrobe(-5.2, 7.68, FS, 1); wardrobe(-12.1, 5.65, FE, 2); wardrobe(.5, 2.30, FS, 1); wardrobe(-12.1, -.75, FE, 1); wardrobe(7.6, 7.70, FS, 1) if 0 else None; wardrobe(3.5, 3.45, FE, 1); wardrobe(5.8, -5.6, FW, 2); wardrobe(12.1, -2.3, FW, 2); wardrobe(7.3, -.90, FN, 1) if 0 else None; wardrobe(-.6, -5.6, FW, 1); wardrobe(-4.3, 4.9, FE, 1)
g = dyn("locker_door", (0, 0, 0)); w = LW - .04
for z0, z1 in ((.07, .96), (1.30, LH - .02)): g.box((w, .02, z1 - z0), (w / 2, 0, (z0 + z1) / 2), "timber", "#7a5a44", .004)
for k in (0, 1): g.box((.05, .02, .36), (.025 + k * (w - .05), 0, 1.13), "timber", "#7a5a44", .003)
for i in range(6): g.box((w - .08, .034, .010), (w / 2, 0, .988 + i * .057), "timber", "#5a4030", .002, Rx(.62))
g.ball(.018, (w - .06, -.025, .86), 10, "brass", "#c89a40")

# lamps: A gallery and dynamo, B records, C bench, D guard room and candles --------------------------------------------------------------------------------
for x in (-10.2, -5.6, -1.0, 3.6, 8.2): W.lamp(x, .25, 2.55, "A", H - .02, "#6a2a22")
W.lamp(4.6, 4.6, 2.55, "A", H); W.lamp(7.2, 4.3, 2.55, "A", H); W.lamp(-3.9, 4.6, 2.5, "B", H); W.lamp(-.8, 5.75, 2.5, "B", H); W.lamp(2.25, 6.2, 2.45, "B", H); W.lamp(-6.6, -4.0, 2.7, "C", H); W.lamp(-3.0, -4.0, 2.7, "C", H); W.lamp(gx + .9, gy, 2.95, "C", H, "#2a2a28"); W.lamp(10.7, 5.2, 2.5, "D", H, "#7a2a22")
W.beacon(-12.2, 1.6, 2.7); W.beacon(12.2, 1.9, 2.7); W.beacon(3.0, 2.45, 2.75)

# blood: old and brown where somebody works, a little fresher where the Prototype has been --------------------------------------------------------
OLD, FRESH = "#2a0705", "#560906"; bz = [.0095]
def splat(M, R_, c=OLD, drops=7, sq=1.0):
    """An irregular pool and its spatter, flat on the local XY plane."""
    bz[0] += .00012; ph = r.uniform(0, 6.3, 4); n = 40; a = np.linspace(0, 2 * pi, n, endpoint=False); q = R_ * (1 + .16 * np.sin(2 * a + ph[0]) + .12 * np.sin(3 * a + ph[1]) + .09 * np.sin(7 * a + ph[2]) + .07 * np.sin(11 * a + ph[3])); pts = [(q, np.cos(a) * q, np.sin(a) * q * sq)]
    with P.at(M @ T(0, 0, bz[0] - .009)):
        def fan(x, y, cc): V = np.stack([np.r_[x.mean(), x], np.r_[y.mean(), y], np.zeros(len(x) + 1)], 1); m = len(x); P.add(V, np.tile([0, 0, 1.], (m + 1, 1)), V[:, :2], np.concatenate([[col(cc)], np.tile(col(cc) * .72, (m, 1))]), [(0, i + 1, (i + 1) % m + 1) for i in range(m)], "wet")
        fan(pts[0][1], pts[0][2], c)
        for _ in range(drops): b, d, s = r.uniform(0, 6.3), R_ * r.uniform(1.15, 2.1), R_ * r.uniform(.03, .13); t = np.linspace(0, 2 * pi, 9, endpoint=False); fan(math.cos(b) * d + np.cos(t) * s * 1.5 * math.cos(b) - np.sin(t) * s * math.sin(b), (math.sin(b) * d + np.cos(t) * s * 1.5 * math.sin(b) + np.sin(t) * s * math.cos(b)) * sq, c)
def drag(pts, w=.30, c=OLD):
    """Somebody was pulled along here: broken streaks between the points."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0); a = math.atan2(y1 - y0, x1 - x0)
        for k in range(int(L * 9)):
            t = r.random(); ln = r.uniform(.25, .75); o = r.normal(0, w * .30); bz[0] += .00004
            with P.at(T(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, bz[0]), Rz(a + r.normal(0, .05)), T(0, o, 0)): ww = r.uniform(.006, .034); P.add(np.array([(-ln / 2, 0, 0), (-ln * .2, -ww, 0), (ln * .25, -ww * .7, 0), (ln / 2, 0, 0), (ln * .25, ww * .8, 0), (-ln * .2, ww, 0)]), np.tile([0, 0, 1.], (6, 1)), np.zeros((6, 2)), np.tile(col(c) * r.uniform(.7, 1.1), (6, 1)), [(0, 1, 5), (1, 2, 5), (2, 4, 5), (2, 3, 4)], "wet")
def hand(M, s=1.0, c=OLD, smear=0):
    """A handprint an elf could have left. Local XZ plane, facing -Y."""
    with P.at(M @ S(s)):
        P.ball(.030, (0, 0, 0), 12, "wet", c, None, (1, .03, 1.15)); [P.ball(.0085, (-.026 + k * .0175, 0, .050 + (.012, .020, .016, .004)[k]), 8, "wet", c, Ry((k - 1.5) * .14), (1, .1, 2.3)) for k in range(4)]; P.ball(.009, (.038, 0, .010), 8, "wet", c, Ry(.8), (1, .1, 2.0))
        if smear: [P.box((.010, .0012, smear * r.uniform(.6, 1)), (-.026 + k * .0175, 0, -smear * .45), "wet", c, .0004) for k in range(4)]
def drip(x, y, z, L, F, c=OLD): [P.tube([(x + q, y, z), (x + q + r.uniform(-.004, .004), y, z - L * r.uniform(.4, 1))], [.0045, .002], 5, "wet", c) for q in (r.uniform(-.05, .05) for _ in range(4))]
# parts store: under the hooks, and the table where returns are sorted
[splat(T(x + r.uniform(-.05, .05), -4.6 + r.uniform(-.08, .08), 0), r.uniform(.05, .17), OLD, 8) for x in np.arange(.5, 5.9, .42) if abs(x - 3.0) > .7]; splat(T(1.35, -2.35, .826), .21, OLD, 9, .7); splat(T(.75, -2.45, .826), .09, FRESH, 6); splat(T(1.3, -3.0, 0), .30, OLD, 10); [P.tube([(1.0 + k * .13, -2.706, .80), (1.0 + k * .13 + r.uniform(-.01, .01), -2.708, .80 - r.uniform(.05, .22))], [.005, .002], 5, "wet", OLD) for k in range(6)]
P.box((.34, .16, .03), (1.75, -2.25, .845), "steel", "#8a8a8a", .004, Rz(.5)); P.cyl(.016, .15, (1.60, -2.40, .855), 10, "timber", "#6a4a38", Rz(.5) @ Ry(pi / 2)); splat(T(1.75, -2.25, .852), .06, FRESH, 0, .5)
drag([(9.4, -4.6), (9.35, -1.4), (8.4, .1), (4.2, .3), (3.1, -1.3), (2.4, -2.6)], .34); [splat(T(x, y, 0), s, OLD, 7) for x, y, s in ((9.4, -4.7, .24), (6.3, .15, .13), (3.0, -.9, .16))]      # from the beds to the parts store
[hand(T(x, -1.188, z) @ FN @ Ry(q), 1.0, OLD, m) for x, z, q, m in ((8.60, .86, .25, .16), (8.52, .74, .5, 0), (2.20, .92, -.3, .22))]; hand(T(-1.92, 2.588, .95) @ Ry(.3), 1.0, OLD, .18)
splat(T(11.55, -7.15, .418), .20, OLD, 4); splat(T(11.55, -5.6, .418), .13, OLD, 3); [P.tube([(11.45 + k * .05, -6.815, .40), (11.45 + k * .05, -6.813, .28 - .03 * k)], [.005, .002], 5, "wet", OLD) for k in range(3)]
# the bench: under the clamp, off the front edge, and round his stool
splat(T(gx + .55, gy + .25, gz + .048), .30, OLD, 9, .8); splat(T(gx - .75, gy - .1, gz + .048), .16, FRESH, 6); splat(T(gx + .1, gy + 1.45, 0), .34, OLD, 12); splat(T(gx - .9, gy + 1.6, 0), .15, OLD, 9); splat(T(gx + .2, gy - 1.2, 0), .26, OLD, 8); drag([(gx + .3, gy + 1.5), (-4.4, -2.6), (-4.5, -1.2)], .30)
[P.tube([(gx - .55 + k * .11 + r.uniform(-.03, .03), gy + 1.156, gz - .02), (gx - .55 + k * .11, gy + 1.158, gz - .19 - r.uniform(0, .0))], [r.uniform(.008, .015), .004], 6, "wet", OLD) for k in range(9)]
[hand(T(-9.178, y, z) @ FE @ Ry(q), 1.0, FRESH, m) for y, z, q, m in ((-5.70, .78, .2, .10), (-5.62, .60, -.2, 0), (-6.92, .70, .3, .24))]                                               # somebody tried the letter hatch
# fitting room: the cradle, the tallies, and what was dragged to it
splat(T(cxr + .25, cyr - .55, 0), .26, OLD, 9); splat(T(cxr + .05, cyr - .1, .102), .20, OLD, 5); drag([(cxr + .3, cyr - .6), (-9.6, 5.0), (-8.5, 2.8), (-8.3, .9)], .26, OLD); splat(T(-8.55, 5.25, .834), .12, OLD, 6)
for k in range(3): hand(T(-12.383, 4.2 + k * .34, 1.12 + .1 * (k % 2)) @ FE @ Ry(.3 * k - .3), 1.0, OLD, .14)
# records: a trail that stops at a drawer
drag([(-1.0, 2.9), (-1.1, 3.9)], .18, OLD); splat(T(-1.15, 4.0, 0), .14, OLD, 8); [P.tube([(-1.1 + k * .04, 4.085, .92), (-1.1 + k * .04, 4.083, .78 - .05 * (k % 3))], [.005, .002], 5, "wet", FRESH) for k in range(5)]
# inside of a wardrobe, low down, at eye height for somebody hiding
hand(T(-12.375 + .02, 5.95, .95) @ FE, .9, FRESH, .12)

# the hoist: hauls whatever hangs on the rail back to the far end
g = dyn("hoist", (12.36, 4.35, 1.15)); g.box((.06, .42, .62), (0, 0, 0), "iron", IR, .012); g.box((.03, .06, .40), (-.04, 0, 0), "black", "#0a0908", .003); [g.ball(.014, (-.035, a * .17, b * .26), 8, "brass", BRS) for a in (-1, 1) for b in (-1, 1)]; W.sign(T(-.005, 0, .46) @ FW, .52, .20, [("HOIST", .085, .035), ("hands clear", .045, -.055)], "#7a1a16", g=g)
g = dyn("hoist_arm", (12.31, 4.35, 1.05)); g.box((.36, .035, .035), (-.19, 0, 0), "steel", bevel=.006); g.cyl(.024, .16, (-.36, 0, 0), 14, "paint", "#a8261f", Rx(pi / 2)); LAY["hoist"] = [12.0, 4.35, 1.1]

# loose things for the shared library --------------------------------------------------------------------------------------------------------------------------------------
g = dyn("it_plug"); g.cyl(.018, .055, (0, -.030, 0), 14, "leather", "#2a1c14", Rx(pi / 2)); g.cyl(.0085, .045, (0, .012, 0), 12, "brass", "#e0b050", Rx(pi / 2)); g.cyl(.022, .010, (0, -.006, 0), 14, "brass", BRS, Rx(pi / 2))
g = dyn("it_jack"); g.cyl(.024, .012, (0, -.004, 0), 18, "brass", BRS, Rx(pi / 2)); g.cyl(.011, .014, (0, -.005, 0), 12, "black", "#050403", Rx(pi / 2), .001)
g = dyn("it_cord"); g.tube([(math.cos(a) * (.085 + .012 * math.sin(a * 3)), math.sin(a) * .085, .012 + .006 * math.sin(a * 2.3)) for a in np.linspace(0, 6 * pi, 70)], .008, 6, "leather", "#3a2018"); g.cyl(.016, .06, (.11, .02, .018), 12, "leather", "#2a1c14", Ry(pi / 2)); g.cyl(.008, .05, (.16, .02, .018), 10, "brass", "#e0b050", Ry(pi / 2))
W.save()

def lights(k):
    add = lambda *a, **q: bakery.lamp(k, *a, **q)
    for x, y, z, b in LAY["lamps"]:
        if b == k: add("SPOT", (x, y, z - .07), 62 if k != "D" else 46, .06, (0, 0, -1), spot_size=2.8, spot_blend=.6)
    if k == "D": add("AREA", (sx, sy - .36, .46), 16, (.26, .2), (0, -1, 0)); [add("POINT", p, 5, .035) for p in ((8.95, 5.1, .90), (10.3, -7.72, .62), (-9.8, -3.1, .92))]
    if k == "M":
        add("AREA", (gx, gy, H - .06), 46, (2.1, 2.1), (0, 0, -1)); [add("AREA", (x, .7, 3.2), 7, (3.4, 2.6), (0, 0, -1)) for x in (-10, -3, 4, 10.5)]
        [add("AREA", ((a + b) / 2, (c + d) / 2, 3.2), e, (b - a - .4, d - c - .4), (0, 0, -1)) for a, b, c, d, e in ((8.6, 12.4, 2.9, 8, 5), (3.2, 8.3, 2.9, 8, 8), (-4.6, 2.9, 2.9, 8, 10), (-12.4, -4.9, 2.9, 8, 11), (-12.4, -9.5, -8, -1.5, 6), (0, 6.1, -8, -1.5, 10), (6.4, 12.4, -8, -1.5, 11), (-9.2, -.3, -8, -1.5, 5))]
        add("AREA", (11.2, 11.6, 5.0), 10, (1.2, .8), (0, -.4, -1))
    if k == "E": [add("POINT", (x, y + (.15 if y in (3.0, 3.02) else -.15 if y in (-1.62, 2.45) else 0), z), 20, .05) for x, y, z in LAY["beacons"]]
MODE = sys.argv[1] if len(sys.argv) > 1 else "build"
if MODE == "preview":
    bakery.scene(A, P, W.D, False); [lights(g_) for g_ in "ABCDM"]
    for o in bpy.data.objects:
        if o.name.startswith("L_"): o.data.color = col({"D": "#ff9a50", "M": "#7a9af0"}.get(o.name[2], "#ffc27a"))
    [o.__setattr__("hide_render", True) for n in ("cab_fall", "locker_door", "door_rec", "door_bench") for o in bpy.data.objects if o.name == n]
    V_ = [((11.8, .7, 1.25), (-6, .8, 1.3), 18), ((11.6, 3.4, 1.2), (9.6, 7.6, 1.3), 16), ((7.6, 3.3, 1.3), (5.2, 7.6, 1.2), 17), ((-4.3, 3.2, 1.3), (1, 7, 1.2), 16), ((-5.6, 3.3, 1.3), (-11.5, 6.6, 1.2), 17), ((-4.5, -1.9, 1.25), (-4.9, -6, 1.7), 17), ((3.0, -1.8, 1.3), (3.0, -8, 1.2), 16), ((9.4, -1.8, 1.3), (9.4, -8, 1.0), 16), ((-11.0, -1.8, 1.3), (-10.9, -8, .8), 16), ((-6.5, 1.8, 1.3), (-12.4, -1.2, 1.3), 18), ((-3.8, 7.4, 1.3), (2.6, 6.8, 1.2), 17), ((10.2, 5.0, 1.2), (11.2, 11, 3.2), 18), ((2.6, -3.4, 1.4), (.9, -2.4, .7), 22), ((9.0, 1.6, 1.4), (3.4, -.4, 0), 20), ((-6.6, -4.4, 1.2), (-9.2, -6.3, .7), 24), ((-4.5, -2.6, 1.9), (-4.8, -5.6, 1.6), 20)]
    for i in [int(c_, 16) for c_ in sys.argv[3]]: render(sys.argv[2] + f"{i}.png", *V_[i], size=(800, 450), world=(.05, .05, .055), exposure=1.1)
if MODE == "bake": bakery.bake("basement", A, P, W.D, lights, int(sys.argv[2]), int(sys.argv[3]), ("door_rec", "door_bench", "door_fit", "door_post", "hatch", "cab_fall", "locker_door", "rotor", "stove_glow", "hoist", "hoist_arm"))
