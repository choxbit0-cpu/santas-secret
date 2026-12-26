"""Shift 3 area: the Works, behind the conveyor flaps. Reclaim hall (west), engine room (east), press line (south).
usage: works.py build | preview <prefix> <views> | bake <res> <spp>     then: pack.py 96 works
The Nutcracker needs 1.0 m of width and cannot pass anything low; an elf can crouch under .86 m."""
import sys
from kit import *
import bakery
W = Area("works", lockers=[], panels={}, presses=[], belts={}); A, P, solid, dyn, LAY = W.A, W.P, W.solid, W.dyn, W.LAY; r = np.random.default_rng(1893)
H = 3.6; IR = "#b8b0a8"; GRN = "#2f4a3a"; RD = "#7a1f1a"; CR = "#d8ccb0"
BR = [(1.15, "brick", "#7a6a62"), (9, "brick", "#a8948a")]; PIT = (9.4, 11.6, -1.1, 1.1); NW = [(-10.4, 1.5, 2.55, 3.25), (-2.6, 1.5, 2.55, 3.25), (5.2, 1.5, 2.55, 3.25)]
# rooms -----------------------------------------------------------------------------------------------
W.walls(-13, .7, -5.5, 9, H, BR, dict(W=[(0, 1.4, .5, 1.45)], E=[(4.0, 1.5, 0, 2.5), (-3.9, 1.5, 0, 2.5)], S=[(-11.9, 1.5, 0, 2.5)], N=NW[:2])); W.floor(-13, .7, -5.5, 9)
W.walls(1.1, 13, -5.5, 9, H, BR, dict(W=[(4.0, 1.5, 0, 2.5), (-3.9, 1.5, 0, 2.5)], S=[(11.9, 1.5, 0, 2.5)], N=NW[2:])); W.floor(1.1, 13, -5.5, 9, hole=PIT)
W.walls(-13, 13, -9, -5.9, H, [(1.15, "concrete", "#8a8078"), (9, "brick", "#84746c")], dict(N=[(-11.9, 1.5, 0, 2.5), (11.9, 1.5, 0, 2.5)])); W.floor(-13, 13, -9, -5.9, "concrete", "#c8c0b8")
for n, x, y, ax, lb in (("n", .9, 4.0, 1, None), ("s", .9, -3.9, 1, None), ("pe", 11.9, -5.7, 0, "PRESS LINE"), ("pw", -11.9, -5.7, 0, None)): W.frame(x, y, 1.5, 2.5, ax, .5); W.shutter(n, x, y, 1.5, 2.45, ax, lb)
for c, w, z0, z1 in NW:
    LAY["windows"].append([c, 9, (z0 + z1) / 2, w, z1 - z0, 1]); dyn("windows").box((w, .01, z1 - z0), (c, 9.14, (z0 + z1) / 2), "window", "#ffffff", .001); [A.box((.05, .10, z1 - z0), (c + k * w / 4, 9.05, (z0 + z1) / 2), "iron", bevel=.005) for k in (-1, 0, 1)]; [A.box((w + .1, .16, .06), (c, 9.0, z), "iron", bevel=.008) for z in (z0 - .02, z1 + .02)]
for x in np.arange(-12, 13, 2.4): A.box((.16, 14.5, .24), (x, 1.75, H - .12), "iron", IR, .012); A.box((.14, 3.1, .20), (x, -7.45, H - .10), "iron", IR, .012)
for x, y in ((-6.4, 2.4), (-6.4, -3.0), (8.0, 3.0), (8.0, -3.0)): A.box((.20, .06, H), (x, y - .10, H / 2), "iron", IR, .008); A.box((.20, .06, H), (x, y + .10, H / 2), "iron", IR, .008); A.box((.05, .18, H), (x, y, H / 2), "iron", IR, .006); A.box((.38, .38, .04), (x, y, .02), "iron", IR, .008); solid(x, y, 1.5, .24, .28, 3)
for k in range(26):                                                                    # oil on the floor
    x, y = r.uniform(-12.5, 12.5), r.uniform(-8.8, 8.8)
    if PIT[0] - .4 < x < PIT[1] + .4 and PIT[2] - .4 < y < PIT[3] + .4: continue
    q = r.uniform(.10, .45); P.lathe([(q, 0), (0, 0)], 18, (x, y, .004), "wet", "#0c0a08", S(1, r.uniform(.5, 1), 1))

# the belt comes in from the factory floor ------------------------------------------------------------------
for s in (-1, 1): A.box((3.9, .06, .16), (-11.05, s * .42, .55), "paint", "#a8261f", .008); A.box((3.9, .025, .05), (-11.05, s * .42, .655), "brass", "#a8803c", .006); [A.box((.07, .07, .5), (x, s * .40, .25), "iron", bevel=.008) for x in (-12.6, -11.2, -9.8)]
[P.cyl(.035, .80, (x, 0, .545), 8, "steel", rot=Rx(pi / 2)) for x in np.arange(-12.9, -9.1, .30)]; solid(-11.1, 0, .4, 3.9, .92, .8)
b = dyn("belt", (0, 0, .612)); n = 14; xs = np.linspace(-13, -9.1, n); b.add(np.stack([np.repeat(xs, 2), np.tile([-.385, .385], n), np.zeros(2 * n)], 1), np.tile([0, 0, 1.], (2 * n, 1)), np.stack([np.repeat(xs, 2) / .35, np.tile([0, 2.2], n)], 1), col("#4a3a30"), [q for i in range(n - 1) for q in ((2 * i, 2 * i + 2, 2 * i + 1), (2 * i + 1, 2 * i + 2, 2 * i + 3))], "leather")
P.box((.05, 1.5, 1.0), (-13.12, 0, .95), "black", "#020202", .001); [A.box((.12, .10, 1.10), (-12.97, s * .74, .98), "iron", bevel=.01) for s in (-1, 1)]; A.box((.12, 1.6, .10), (-12.97, 0, 1.50), "iron", bevel=.01)
for k in range(9): g = dyn(f"flap{k}", (-12.93, -.56 + k * .14, 1.45)); g.box((.012, .132, .82), (0, 0, -.41), "leather", "#4a4038", .003)
W.sign(T(-12.93, 0, 1.78) @ FE, 1.3, .24, [("RETURNS", .15, 0)], "#24402c"); A.box((.5, .4, .28), (-12.2, -.72, .14), "timber", bevel=.012); solid(-12.2, -.72, .14, .5, .4, .28)

# the Reclaimer: takes toys apart ---------------------------------------------------------------------------------
A.box((2.1, 1.10, .56), (-8.15, 0, .28), "iron", IR, .02); A.box((2.2, 1.20, .05), (-8.15, 0, .59), "steel", "#c8c8c8", .01); [A.box((.10, .10, 2.7), (x, s * .72, 1.35), "iron", bevel=.012) for x in (-9.25, -7.25) for s in (-1, 1)]; [A.box((2.2, .12, .14), (-8.25, s * .72, 2.68), "iron", bevel=.012) for s in (-1, 1)]; A.box((.16, 1.5, .10), (-8.9, 0, 2.62), "steel", "#a0a0a0", .01); A.box((.16, 1.5, .10), (-7.95, 0, 2.62), "steel", "#a0a0a0", .01)
A.box((4.3, 2.2, 2.45), (-5.0, 0, 1.225), "paint", GRN, .035); A.box((4.4, 2.3, .12), (-5.0, 0, 2.47), "brass", "#a8803c", .02); A.box((4.4, 2.3, .16), (-5.0, 0, .08), "iron", bevel=.02); [A.box((.07, 2.26, 2.3), (-5.0 + q, 0, 1.25), "iron", bevel=.012) for q in (-2.1, -.72, .72, 2.1)]; [A.ball(.018, (-5.0 + q, sg * 1.135, z), 8, "brass", "#c89a40") for q in (-2.1, -.72, .72, 2.1) for sg in (-1, 1) for z in np.arange(.25, 2.4, .24)]
A.box((.05, .95, .80), (-7.16, 0, 1.10), "black", "#020202", .004); [A.box((.06, .04, .85), (-7.19, y, 1.10), "iron", bevel=.006) for y in np.linspace(-.42, .42, 7)]; solid(-6.1, 0, 1.3, 6.5, 2.3, 2.6)
P.text("RECLAIMER", .26, .03, (-5.0, -1.12, 2.08), "brass", "#e0b050", font=FB); P.text("No. 1    nothing is wasted", .085, .01, (-5.0, -1.115, 1.84), "paint", CR, font=FI); P.text("RECLAIMER", .26, .03, (-5.0, 1.12, 2.08), "brass", "#e0b050", Rz(pi), font=FB)
A.lathe([(.26, 2.5), (.30, 2.6), (.20, 2.75), (.15, 3.1), (.15, 3.6)], 20, (-4.2, .3, 0), "iron"); A.lathe([(0, 2.5), (.38, 2.52), (.42, 2.74), (.26, 2.98), (0, 3.06)], 24, (-5.7, -.2, 0), "brass", "#a8703c"); W.pipe([(-3.4, -.6, 2.5), (-3.4, -.6, 3.2), (-3.4, -5.3, 3.2)]); W.gauge(T(-3.4, -1.13, 1.55), .12, -.9); W.gauge(T(-3.75, -1.13, 1.55), .09, .5)
LAY["panels"]["reclaim"] = [-5.0, -1.115, 1.0]
for k, (x, lab) in enumerate(((-9.0, "HEADS"), (-8.3, "ARMS"), (-7.6, "BODIES"))):                            # where the pieces go: back to the benches
    y = -1.12; [A.box(sz, (x + dx, y + dy, .30), "pine", "#a88a60", .008) for sz, dx, dy in (((.60, .03, .46), 0, -.27), ((.60, .03, .46), 0, .27), ((.03, .54, .46), -.285, 0), ((.03, .54, .46), .285, 0), ((.57, .54, .03), 0, 0 if 0 else 0))]; A.box((.57, .54, .03), (x, y, .10), "pine", "#a88a60", .004); P.box((.46, .008, .15), (x, y - .290, .36), "paint", CR, .003); P.text(lab, .075, .004, (x, y - .296, .385), "paint", "#17110e", font=FB); P.text("BENCH 4", .045, .004, (x, y - .296, .315), "paint", "#7a1612", font=FB)
    for q in range((16, 20, 9)[k]):
        a, bb = r.uniform(-.19, .19), r.uniform(-.17, .17); z = .20 + (q % (16, 20, 9)[k]) / (16, 20, 9)[k] * .30
        with P.at(T(x + a, y + bb, z), Rz(r.uniform(0, 6)), Rx(r.uniform(-1.4, 1.4)), Ry(r.uniform(-1, 1)), S(1.32)): (lambda: jf_head(P, ("smile", "stern", "asleep")[q % 3]))() if k == 0 else jf_arm(P, 1 if q % 2 else -1, q % 3 != 0) if k == 1 else jf_body(P)
    A.poly([(-.16, 0), (.16, 0), (.22, .62), (-.22, .62)], .02, (x, -.70, .60), "steel", "#b0b0b0", Rx(.85)) if 0 else None
solid(-8.3, -1.12, .3, 2.1, .62, .6)
g = dyn("claw", (0, 0, 0)); g.cyl(.028, 1.2, (0, 0, .62), 12, "steel"); g.cyl(.055, .14, (0, 0, .04), 14, "iron"); g.box((.16, .09, .05), (0, 0, -.03), "brass", "#a8803c", .008)
g = dyn("finger", (0, 0, 0)); g.tube([(0, 0, 0), (.05, 0, -.07), (.055, 0, -.16), (.018, 0, -.235)], [.014, .016, .013, .006], 8, "steel", "#ffffff"); g.ball(.020, (0, 0, 0), 10, "iron")

# racks of toys that came back -----------------------------------------------------------------------------------------
def rack(cx, cy, L_, rz=0, tall=2.1):
    with A.at(T(cx, cy, 0), Rz(rz)):
        [A.box((.05, .05, tall), (a * (L_ / 2 - .03), c * .24, tall / 2), "iron", IR, .006) for a in (-1, 1) for c in (-1, 1)]; [A.box((L_, .54, .035), (0, 0, z), "steel", "#8a8a88", .006) for z in (.14, .72, 1.30, 1.88)]; A.box((L_ - .1, .012, tall - .2), (0, 0, tall / 2), "iron", "#606060", .003)
    for z in (.158, .738, 1.318, 1.898):
        for sd in (-1, 1):
            x = -L_ / 2 + .2
            while x < L_ / 2 - .15:
                if r.random() < .78: P.at(T(cx, cy, 0), Rz(rz), T(x, sd * r.uniform(.10, .16), z), Rz(r.uniform(-1.2, 1.2) + (0 if sd < 0 else pi)), S(1.3), *( [Rx(1.5), T(0, 0, .03)] if r.random() < .22 else [])); TOYS[[0, 1, 3, 4, 6, 7, 1][r.integers(7)]](P, r); P.stack.pop()
                x += r.uniform(.24, .42)
    c, s = abs(math.cos(rz)), abs(math.sin(rz)); solid(cx, cy, 1.05, L_ * c + .56 * s, L_ * s + .56 * c, tall)
rack(-9.0, 4.7, 3.0); rack(-3.4, 4.7, 3.0)
for x in (-9.0, -3.4): P.box((.40, .02, .16), (x, 4.42, 2.02), "paint", CR, .003); P.text("RETURNED", .06, .004, (x, 4.405, 2.02), "paint", "#17110e", font=FB)
# gearbox on the north wall, driving the overhead shaft
A.box((1.5, .30, 1.7), (-8.5, 8.86, 1.05), "paint", GRN, .025); A.box((1.6, .36, .10), (-8.5, 8.84, 1.93), "brass", "#a8803c", .012); solid(-8.5, 8.86, 1, 1.6, .36, 2); LAY["panels"]["shaft"] = [-8.5, 8.71, 1.0]; W.sign(T(-8.5, 8.70, 1.62), .9, .16, [("LINE SHAFT", .10, 0)], "#24324a"); [A.tube([(-8.5 + s * .5, 8.86, 1.9), (-8.5 + s * .5, 8.86, 3.1)], .04, 8, "iron") for s in (-1, 1)]
g = dyn("shaft", (0, 7.6, 3.02)); g.cyl(.045, 25.8, (0, 0, 0), 14, "steel", rot=Ry(pi / 2), bevel=.002); [(g.cyl(.24, .14, (x, 0, 0), 26, "iron", IR, Ry(pi / 2)), [g.box((.15, .06, .05), (x, math.cos(a) * .25, math.sin(a) * .25), "brass", "#a8803c", .004, Rx(a)) for a in (0, 2.1, 4.2)]) for x in (-8.5, -4.8, 5.2, 9.4)]
[A.box((.10, .34, .10), (x, 7.6, 3.02 + .30), "iron", bevel=.01) for x in (-11, -6.6, -1.5, 3, 7.5, 12)]; [A.box((.10, .10, .30), (x, 7.6, 3.02 + .14), "iron", bevel=.01) for x in (-11, -6.6, -1.5, 3, 7.5, 12)]
def band(a, b, w=.11): a, b = np.array(a, float), np.array(b, float); [A.tube([a + d, b + d], .010, 4, "leather", "#3a2c22") for d in ((-w / 2, 0, 0), (w / 2, 0, 0))]; W.quad(a - [w / 2, 0, 0], (w, 0, 0), b - a, (0, -1, .3), "leather", "#3a2c22", P); W.quad(a - [w / 2, 0, 0], (w, 0, 0), b - a, (0, 1, -.3), "leather", "#3a2c22", P)
band((-8.5, 7.84, 3.02), (-8.5, 8.72, 1.75)); band((-4.8, 7.36, 3.02), (-4.8, 1.14, 1.9)); band((5.2, 7.36, 3.02), (5.2, 5.75, 1.9))
# benches, crates, sacks and other places to lose sight of someone
def bench(x0, x1, y, d=.62):
    c = (x0 + x1) / 2; A.box((x1 - x0, d, .06), (c, y, .74), "timber", "#e0c8a8", .01); [A.box((.09, d - .1, .72), (x, y, .36), "timber", bevel=.01) for x in (x0 + .15, c, x1 - .15)]; solid(c, y, .4, x1 - x0, d, .8)
    for k in range(int((x1 - x0) * 3)):
        x = r.uniform(x0 + .15, x1 - .15); q = r.integers(5); yy = y + r.uniform(-.15, .15)
        if q == 0: P.box((r.uniform(.1, .24), .03, .02), (x, yy, .78), "steel", rot=Rz(r.uniform(0, 3)))
        elif q == 1: gear(P.at(T(x, yy, .785), Rx(pi / 2)), r.uniform(.05, .09), 14, "#a87034", w=.02); P.stack.pop()
        elif q == 2: P.cyl(.04, .10, (x, yy, .82), 12, "paint", "#5a2018")
        elif q == 3: P.at(T(x, yy, .80), Rz(r.uniform(0, 6)), Rx(1.3), S(1.3)); jf_arm(P, 1, r.random() < .5); P.stack.pop()
        else: P.box((.12, .16, .01), (x, yy, .775), "paint", CR, .001, Rz(r.uniform(0, 3)))
bench(-8.3, -4.9, -5.12); A.box((3.4, .03, .8), (-6.6, -5.47, 1.5), "pine", "#8a6a4c", .008); [P.box((.03, .02, r.uniform(.18, .34)), (-8.0 + k * .28, -5.44, 1.55), "steel", rot=Ry(r.uniform(-.06, .06))) for k in range(11)]; bench(2.0, 4.6, 8.62)
def crate(x, y, s, h, rz=0, lab=None):
    with A.at(T(x, y, 0), Rz(rz)): A.box((s, s, h), (0, 0, h / 2), "pine", "#a88a60", .008); [A.box((s + .03, .03, .09), (0, k * s / 2, z), "timber", "#c8a880", .006) for k in (-1, 1) for z in (.08, h - .07)]; [A.box((.03, s + .03, .09), (k * s / 2, 0, z), "timber", "#c8a880", .006) for k in (-1, 1) for z in (.08, h - .07)]
    if lab: P.at(T(x, y, 0), Rz(rz)); [P.text(t, .075, .004, (0, -s / 2 - .018, h * .55 - i * .10), "paint", "#17110e", font=FB) for i, t in enumerate(lab)]; P.stack.pop()
    solid(x, y, h / 2, s, s, h, rz)
crate(-1.4, 1.1, .85, .85, .1, ["BUTTONS"]); crate(-1.25, 1.15, .55, 1.35, .1) if 0 else None; crate(-1.6, -1.0, .7, .7, -.2, ["BOOTS", "small"]); crate(9.7, -4.3, 1.1, 1.1, .06, ["GLOVES", "large"]); crate(8.75, -4.6, .7, .6, -.2); crate(2.3, 1.9, .8, .9, .15, ["EYES", "handle gently"]); crate(12.2, 4.9, .9, 1.2, 0)
for x, y in ((-12.3, 3.2), (-11.9, 2.75), (-12.45, 2.5), (.2, 1.0), (.25, .45)): P.lathe([(0, 0), (.16, 0), (.20, .10), (.19, .28), (.11, .40), (.04, .44), (.06, .50), (.035, .51)], 14, (x, y, 0), "felt", "#a8906a", None, 9)
solid(-12.2, 2.8, .3, .8, 1.1, .6); solid(.25, .7, .3, .6, 1.0, .6)

# lockers: five of these open ------------------------------------------------------------------------------------------------
LW, LD, LH = .60, .54, 1.74
def lockers(x, y, F, n=1, use=0, names=()):
    """Bank of n lockers centred on (x, y); number `use` is empty and gets a real door."""
    for i in range(n):
        q = (i - (n - 1) / 2) * LW; M = T(x, y, 0) @ F @ T(q, 0, 0); c = ("#4a5a50", "#445448", "#50605a")[i % 3]
        with A.at(M), P.at(M):
            for k in (-1, 1): A.box((.024, LD, LH), (k * (LW / 2 - .012), 0, LH / 2), "paint", c, .004)
            A.box((LW, .024, LH), (0, LD / 2 - .012, LH / 2), "paint", c, .004); A.box((LW, LD, .03), (0, 0, LH), "paint", c, .006); A.box((LW, LD, .06), (0, 0, .03), "paint", c, .006)
            if i != use: A.box((LW - .04, .024, LH - .10), (0, -LD / 2 + .012, LH / 2 + .02), "paint", c, .005); [A.box((.34, .014, .018), (0, -LD / 2 - .004, 1.42 + z), "black", "#050505", .003) for z in (0, .05, .10)]; P.box((.03, .03, .10), (.21, -LD / 2 - .012, .90), "steel", bevel=.004)
            else: P.box((LW - .1, .02, .02), (0, .05, 1.60), "iron", bevel=.004)
            if i < len(names) and names[i]: P.box((.24, .006, .07), (0, -LD / 2 - .005, 1.62), "paint", CR, .002); P.text(names[i], .042, .003, (0, -LD / 2 - .010, 1.62), "paint", "#17110e", font=FB)
            if i == use:
                p = (M @ [0, 0, 0, 1])[:3]; h = (M @ [-LW / 2 + .02, -LD / 2 + .012, 0, 1])[:3]; f = M[:3, :3] @ [0, -1, 0]; LAY["lockers"].append([round(float(v), 3) for v in (p[0], p[1], math.atan2(-f[0], f[1]), h[0], h[1], math.atan2(M[1, 0], M[0, 0]))])
    c, s = abs(F[0, 0]), abs(F[1, 0]); w = n * LW; solid(x, y, LH / 2, w * c + LD * s, w * s + LD * c, LH)
lockers(-12.70, 6.4, FE, 4, 1, ("OSWIN", "", "HALE", "BRAM")); lockers(-1.0, -5.20, FN, 3, 1, ("ISOLDE", "", "CORIN")); lockers(.40, 7.3, FW, 3, 1); lockers(1.40, 7.2, FE, 3, 1, ("", "", "")); lockers(12.70, -3.3, FW, 3, 1); lockers(4.8, -5.20, FN, 2, 0)
g = dyn("locker_door", (0, 0, 0)); w = LW - .04                                        # hinge at the origin, leaf along +x, front -Y, real gaps at eye height
for z0, z1 in ((.07, .96), (1.30, LH - .02)): g.box((w, .02, z1 - z0), (w / 2, 0, (z0 + z1) / 2), "paint", "#5a6a5a", .004)
for k in (0, 1): g.box((.05, .02, .36), (.025 + k * (w - .05), 0, 1.13), "paint", "#5a6a5a", .003)
for i in range(6): g.box((w - .08, .034, .010), (w / 2, 0, .988 + i * .057), "paint", "#4a584c", .002, Rx(.62))
g.box((.03, .04, .12), (w - .06, -.025, .86), "steel", bevel=.004)

# engine room: flywheel, boiler, governor -------------------------------------------------------------------------------------------
A.box((4.9, 2.3, .34), (5.2, -.1, .17), "concrete", bevel=.03); A.lathe([(0, 0), (.52, 0), (.56, .05), (.56, 1.65), (.52, 1.70), (0, 1.70)], 28, (5.7, .25, 1.08), "paint", RD, Ry(pi / 2)); [A.lathe([(.56, z), (.60, z + .01), (.60, z + .08), (.56, z + .09)], 28, (5.7, .25, 1.08), "brass", "#a8803c", Ry(pi / 2)) for z in (.05, .8, 1.55)]; [A.box((.22, .9, .5), (x, .25, .55), "iron", IR, .015) for x in (6.0, 7.0)]; A.box((.55, .5, .55), (6.5, .25, 1.82), "paint", RD, .03); W.gauge(T(6.5, -.02, 1.86), .13, -1.8)
[A.box((.26, .22, 1.0), (3.9, y, .84), "iron", IR, .02) for y in (-1.02, .62)]; A.box((.95, .16, .12), (4.9, .25, .98), "steel", "#a0a0a0", .01) if 0 else None; solid(5.2, -.15, .95, 5.0, 2.6, 1.9)
g = dyn("flywheel", (3.9, -.72, 1.36)); g.lathe([(1.02, -.10), (1.20, -.10), (1.22, -.07), (1.22, .07), (1.20, .10), (1.02, .10), (1.02, -.10)], 56, (0, 0, 0), "iron", IR, Rx(pi / 2)); [g.box((2.1, .07, .13), (0, 0, 0), "iron", IR, .015, Ry(a)) for a in (0, pi / 3, 2 * pi / 3)]; g.cyl(.17, .30, (0, 0, 0), 20, "brass", "#a8803c", Rx(pi / 2)); g.cyl(.075, 1.75, (0, .55, 0), 14, "steel", rot=Rx(pi / 2)); g.box((.12, .09, .42), (0, .97, .13), "steel", rot=None, bevel=.01); [g.box((.10, .02, .04), (math.cos(a) * 1.11, -.105, math.sin(a) * 1.11), "paint", "#c8902c", .003, Ry(-a)) for a in (0, .12, .24)]
g = dyn("conrod", (0, 0, 0)); g.box((1.55, .07, .10), (.775, 0, 0), "steel", bevel=.012); g.cyl(.08, .10, (0, 0, 0), 14, "brass", "#a8803c", Rx(pi / 2)); g.cyl(.06, .10, (1.55, 0, 0), 14, "brass", "#a8803c", Rx(pi / 2))
bx, by = 10.9, 7.3; A.lathe([(0, .25), (1.05, .25), (1.12, .32), (1.12, 2.2), (.98, 2.55), (.5, 2.80), (.26, 2.9), (.26, 3.6)], 34, (bx, by, 0), "iron"); [A.lathe([(1.125, z), (1.17, z + .02), (1.17, z + .09), (1.125, z + .11)], 34, (bx, by, 0), "iron") for z in (.55, 1.25, 1.95)]; A.cyl(1.2, .26, (bx, by, .13), 30, "brick", "#7a6a62"); solid(bx, by, 1.2, 2.3, 2.3, 2.4)
A.box((.86, .16, .66), (bx, by - 1.12, .78), "iron", bevel=.02); g = dyn("firebox", (bx, by - 1.21, .78)); g.box((.62, .01, .42), (0, 0, 0), "ember", "#ffffff", .001); [A.box((.03, .04, .48), (bx + q, by - 1.22, .78), "iron", bevel=.005) for q in np.linspace(-.30, .30, 9)]; W.gauge(T(bx - .2, by - 1.13, 1.55), .13, 1.2); W.gauge(T(bx + .2, by - 1.13, 1.55), .13, -.4)
W.pipe([(bx - 1.1, by, 2.0), (7.6, by, 2.0), (7.6, 5.4, 2.0), (6.4, 5.4, 2.0)], .08); W.pipe([(5.2, 5.0 + .6, 2.0), (5.2, 5.6, 3.3), (6.5, 5.6, 3.3), (6.5, .4, 3.3), (6.5, .4, 2.1)], .07, "brass", "#a8703c")
for _ in range(80): a, d = r.uniform(0, 6.3), r.random() ** .6 * .8; P.ball(r.uniform(.05, .11), (8.2 + math.cos(a) * d, 8.35 + math.sin(a) * d * .7, .30 * (1 - d / .85) + .03), 7, "black", "#0c0b0b")
solid(8.2, 8.4, .3, 1.5, 1.2, .5); A.tube([(9.1, 8.0, .05), (9.3, 8.85, 1.25)], .016, 6, "pine"); A.box((.22, .03, .28), (9.08, 7.95, .14), "iron", rot=Rx(-.4), bevel=.004)
A.box((2.0, .85, 2.0), (5.2, 5.3, 1.0), "paint", RD, .03); A.box((2.1, .95, .10), (5.2, 5.3, 2.03), "brass", "#a8803c", .015); solid(5.2, 5.3, 1, 2.1, .95, 2); LAY["panels"]["steam"] = [5.2, 4.865, 1.0]; W.sign(T(5.2, 4.86, 1.66), 1.0, .17, [("GOVERNOR", .11, 0)], "#24324a"); [(A.tube([(5.2 + s * .75, 5.3, 2.05), (5.2 + s * .75, 5.3, 2.55)], .03, 8, "brass", "#a8803c"), A.ball(.10, (5.2 + s * .75, 5.3, 2.6), 14, "brass", "#c89a40")) for s in (-1, 1)]
# main switch on the east wall
A.box((.12, .9, 1.3), (12.95, 2.5, 1.25), "iron", bevel=.015); P.box((.02, .72, 1.05), (12.885, 2.5, 1.25), "black", "#0c0c0e", .004); [P.box((.05, .06, .12), (12.86, 2.5 + s * .22, z), "brass", "#b88038", .004) for s in (-1, 0, 1) for z in (.95, 1.55)]; W.sign(T(12.90, 2.5, 2.10) @ FW, 1.0, .30, [("LINE", .13, .06), ("shutters close while it runs", .05, -.08)]); g = dyn("switch", (12.86, 2.5, .95)); [g.box((.02, .035, .58), (-.03, s * .22, .29), "brass", "#c89a40", .004) for s in (-1, 0, 1)]; g.box((.045, .56, .05), (-.035, 0, .56), "leather", "#2a1c14", .008); g.cyl(.022, .20, (-.12, 0, .56), 12, "paint", "#a8261f", Ry(pi / 2))
# the grating, and what is under it ------------------------------------------------------------------------------------------------------
x0, x1, y0, y1 = PIT; ZB = -4.2; [A.box(s_, c_, "iron", bevel=.01) for s_, c_ in (((x1 - x0 + .2, .10, .06), ((x0 + x1) / 2, y0, .0)), ((x1 - x0 + .2, .10, .06), ((x0 + x1) / 2, y1, .0)), ((.10, y1 - y0, .06), (x0, 0, .0)), ((.10, y1 - y0, .06), (x1, 0, .0)))]
[P.box((.014, y1 - y0, .05), (x, 0, -.025), "iron", "#808080", .003) for x in np.linspace(x0 + .10, x1 - .10, 21)]; [P.box((x1 - x0, .012, .03), ((x0 + x1) / 2, y, -.03), "iron", "#808080", .003) for y in np.linspace(y0 + .27, y1 - .27, 7)]
for o, u, n_ in (((x0, y0), (x1 - x0, 0), (0, 1, 0)), ((x0, y1), (x1 - x0, 0), (0, -1, 0)), ((x0, y0), (0, y1 - y0), (1, 0, 0)), ((x1, y0), (0, y1 - y0), (-1, 0, 0))): W.quad((*o, -2.4), (*u, 0), (0, 0, 2.4), n_, "brick", "#6a5a54")
W.quad((x0 - 1.2, y0 - 1.2, ZB), (x1 - x0 + 2.4, 0, 0), (0, y1 - y0 + 2.4, 0), (0, 0, 1), "floor", "#8a7a70"); cx = 10.5
with P.at(T(cx, .1, ZB + 1.75)):                                                                        # Bench 4 again, seven and a half times the size
    P.box((2.6, 1.9, .16), (0, 0, -.08), "pine", "#c8a880", .02); P.box((.9, .70, .05), (-.05, .12, .02), "felt", "#4a5a3a", .01); [P.box((.10, 1.9, .30), (s * 1.3, 0, .10), "pine", "#a87c50", .01) for s in (-1, 1)]
    with P.at(T(-.55, .12, .20), Rz(.3), Rx(-1.45), S(6.6)): jf_head(P, "stern")
    with P.at(T(.42, .55, .16), Rz(1.2), Rx(1.45), S(7.5)): jf_arm(P, 1, True)
    with P.at(T(.65, -.30, .16), Rz(2.0), Rx(1.45), S(7.5)): jf_arm(P, -1, True)
    P.cyl(.05, .75, (.05, -.62, .05), 12, "timber", rot=Ry(pi / 2)); P.box((.16, .30, .16), (.45, -.62, .07), "steel", bevel=.02)
W.sign(T(cx, y1 + .32, .012) @ Rx(-pi / 2) @ T(0, 0, 0), .9, .18, [("DO NOT STAND", .10, 0)], "#7a1a16")
g = dyn("bulbsM", (cx + .75, .85, ZB + 3.0)); g.ball(.07, (0, 0, 0), 12, "bulbM", "#ffffff")

# press line ------------------------------------------------------------------------------------------------------------------------------------
LY = -7.45; LW2 = 1.7                                                                                   # lane centre and width
def housing(xa, xb):
    for s in (-1, 1): yy = LY + s * (LW2 / 2 + .325); A.box((xb - xa, .65, 1.05), ((xa + xb) / 2, yy, .525), "paint", GRN, .02); A.box((xb - xa + .04, .69, .07), ((xa + xb) / 2, yy, 1.07), "iron", bevel=.012); solid((xa + xb) / 2, yy, .6, xb - xa, .67, 1.2); [A.ball(.016, (x, yy - s * .33, .95), 8, "brass", "#c89a40") for x in np.arange(xa + .2, xb, .5)]
def fbelt(n, xa, xb, v):
    g = dyn(n, (0, 0, .012)); m = int((xb - xa) / .3) + 1; xs = np.linspace(xa, xb, m); g.add(np.stack([np.repeat(xs, 2), np.tile([LY - LW2 / 2 + .03, LY + LW2 / 2 - .03], m), np.zeros(2 * m)], 1), np.tile([0, 0, 1.], (2 * m, 1)), np.stack([np.repeat(xs, 2) / .45, np.tile([0, 3.6], m)], 1), col("#5a5450"), [q for i in range(m - 1) for q in ((2 * i, 2 * i + 2, 2 * i + 1), (2 * i + 1, 2 * i + 2, 2 * i + 3))], "steel"); LAY["belts"][n] = [xa, xb, LY - LW2 / 2, LY + LW2 / 2, v]; [A.box((.12, LW2, .024), (x, LY, .012), "iron", bevel=.004) for x in (xa - .05, xb + .05)]
def press(x):
    for s in (-1, 1): A.box((1.0, .40, 2.75), (x, LY + s * (LW2 / 2 + .28), 1.375), "paint", RD, .025); A.box((.10, .05, 2.4), (x, LY + s * (LW2 / 2 + .06), 1.4), "steel", bevel=.006); A.box((1.02, .02, .22), (x, LY + s * (LW2 / 2 + .07), .55), "paint", "#c8902c", .004) if 0 else None; solid(x, LY + s * (LW2 / 2 + .32), 1.3, 1.02, .50, 2.6)
    A.box((1.1, 2.6, .62), (x, LY, 3.05), "paint", RD, .03); A.box((1.16, 2.66, .08), (x, LY, 2.72), "brass", "#a8803c", .012); LAY["presses"].append([x, LY]); [P.box((.10, .012, .20), (x - .42 + k * .21, LY + s * (LW2 / 2 + .075), 2.0), "paint", "#c8902c" if k % 2 else "#17110e", .002, Ry(.5)) for k in range(5) for s in (-1, 1)]; A.box((1.0, LW2, .03), (x, LY, .014), "steel", "#909090", .004)
housing(4.75, 10.6); fbelt("fbelt0", 4.9, 10.5, -1.0); press(8.6); press(6.4); housing(-2.9, 3.4); fbelt("fbelt1", -2.8, 3.3, 1.0); press(1.5); press(-.9)
g = dyn("ram"); g.box((.96, LW2 - .14, .34), (0, 0, .17), "steel", "#b8b8b8", .02); g.box((.98, LW2 - .12, .06), (0, 0, .03), "iron", bevel=.008); g.cyl(.14, 1.9, (0, 0, 1.25), 16, "steel"); [g.box((.99, .10, .10), (0, y, .20), "paint", "#c8902c", .004) for y in (-.6, .6)]
# roller gate: an elf ducks under it, the soldier goes through it
gx = 4.1; [A.box((.34, .72, 2.5), (gx, LY + s * (LW2 / 2 + .36), 1.25), "iron", IR, .02) for s in (-1, 1)]; [solid(gx, LY + s * (LW2 / 2 + .36), 1.25, .36, .74, 2.5) for s in (-1, 1)]; A.box((.36, 2.6, .5), (gx, LY, 2.72), "iron", IR, .02); W.sign(T(gx + .20, LY, 2.70) @ FE, 1.2, .26, [("MIND YOUR HEAD", .12, 0)])
LAY["gate"] = [gx, LY]
g = dyn("gate_roll", (gx, LY, 1.04)); g.cyl(.15, LW2 - .02, (0, 0, 0), 24, "steel", "#a8a8a8", Rx(pi / 2)); [g.box((.31, .06, .05), (0, y, 0), "brass", "#a8803c", .004, Ry(y * 3)) for y in np.linspace(-.7, .7, 7)]
for k in range(4): g = dyn(f"gate{k}", (gx, LY + (k - 1.5) * .42, 1.84)); g.box((.045, .41, 1.26), (0, 0, 0), "timber", "#8a6a4c", .008); [g.box((.055, .41, .05), (0, 0, z), "iron", bevel=.005) for z in (-.45, .45)]
# slalom of moulds, steam pipes, then the big hammer
for x, y, sy in ((-4.3, -8.35, 1.25), (-6.1, -6.55, 1.25)): A.box((.80, sy, .95), (x, y, .475), "iron", IR, .03); A.box((.70, sy - .1, .30), (x, y, 1.10), "steel", "#8a8a8a", .02); [A.lathe([(.10, 0), (.13, 0), (.13, .02), (.10, .02)], 18, (x, y + q, 1.25), "brass", "#a8803c") for q in (-.35, 0, .35)]; solid(x, y, .65, .82, sy + .02, 1.3)
W.pipe([(-3.2, -8.9, 2.4), (-7.6, -8.9, 2.4)], .08); [W.pipe([(x, -8.9, 2.4), (x, -8.9, 1.1), (x, -8.75, 1.1)], .05, "brass", "#a8703c") for x in (-5.2, -7.2)]; LAY["jets"] = [[-5.2, -8.7, 1.1], [-7.2, -8.7, 1.1]]
hx = -9.7; [A.box((.42, .42, H), (hx + a * .98, LY + c * 1.30, H / 2), "paint", RD, .03) for a in (-1, 1) for c in (-1, 1)]; [solid(hx + a * .98, LY + c * 1.34, 1.5, .46, .50, 3) for a in (-1, 1) for c in (-1, 1)]; [A.box((2.4, .20, .30), (hx, LY + c * 1.30, 3.35), "iron", bevel=.02) for c in (-1, 1)]; A.box((1.75, 1.9, .04), (hx, LY, .02), "steel", "#888888", .006); LAY["hammer"] = [hx, LY]
g = dyn("bighammer", (hx, LY, 0)); g.box((1.45, 1.85, .72), (0, 0, .36), "iron", IR, .04); g.box((1.49, 1.89, .10), (0, 0, .05), "steel", "#a8a8a8", .012); [g.box((.24, .06, 1.6), (0, s * .80, 1.3), "iron", bevel=.01) for s in (-1, 1)]; g.text("No. 1", .30, .02, (0, -.93, .42), "brass", "#e0b050", font=FB); g.text("No. 1", .30, .02, (.735, 0, .42), "brass", "#e0b050", Rz(pi / 2), font=FB); g.text("No. 1", .30, .02, (-.735, 0, .42), "brass", "#e0b050", Rz(-pi / 2), font=FB)
A.box((.26, .26, .95), (-12.0, -8.55, .475), "iron", bevel=.02); solid(-12.0, -8.55, .5, .28, .28, 1); g = dyn("hlever", (-12.0, -8.55, .95)); g.cyl(.02, .46, (0, 0, .23), 12, "steel"); g.ball(.045, (0, 0, .48), 16, "paint", "#a8261f"); W.sign(T(-12.0, -8.93, 1.95) @ FN, .8, .30, [("HAMMER", .13, .05), ("look first", .06, -.08)]); LAY["hlever"] = [-12.0, -8.55]
W.sign(T(12.3, -8.95, 1.7) @ FN, 1.2, .34, [("PRESS LINE", .13, .06), ("keep moving", .07, -.09)]); crate(12.4, -8.5, .7, .7, .1); W.sign(T(8.5, -5.44, 2.2) @ FN, 1.5, .34, [("IF YOU HEAR IT STOP", .10, .06), ("STOP", .11, -.08)], "#24324a"); W.sign(T(-2.6, 8.96, 1.95), 1.2, .36, [("HE WALKS THE LINE", .095, .07), ("AT NIGHT", .095, -.07)], "#7a1a16")

# lamps, beacons, wiring -----------------------------------------------------------------------------------------------------------------------------
for x, y, k in ((-10.4, -2.9, "A"), (-4.6, -2.9, "A"), (-10.4, 2.6, "A"), (-3.0, 2.6, "A"), (-6.4, 6.7, "A"), (3.0, -3.3, "B"), (8.0, -2.0, "B"), (3.4, 3.4, "B"), (9.6, 3.6, "B"), (6.6, 7.3, "B")): W.lamp(x, y, 2.75, k, H - .1)
for x in (11.7, 5.3, 2.7, -3.5, -7.6, -11.4): W.lamp(x, LY, 2.85, "C", H - .1, "#3a3a38")
for p in ((-12.8, 5.0 - .2, 2.6), (-6.4, -5.3, 2.7), (.55, 5.6, 2.7), (12.8, .6, 2.7), (1.3, -2.2, 2.7), (7.5, -5.98, 2.6), (-3.5, -5.98, 2.6), (-12.8, -7.45, 2.7)): W.beacon(*p)
for y in (8.9, -5.4): W.pipe([(-12.9, y, 3.35), (.6, y, 3.35)], .06); W.pipe([(1.2, y, 3.35), (12.9, y, 3.35)], .06)
W.pipe([(-12.9, -8.9, 3.3), (12.9, -8.9, 3.3)], .07); W.pipe([(-12.88, -4.6, 0), (-12.88, -4.6, 3.4)], .05); [A.tube([(x, y, 3.4), (x + .02, y, 3.4 - l)], .010, 5, "iron", "#606060") for x, y, l in ((-2.0, 3.0, 1.1), (-2.2, 3.1, .8), (7.6, -4.2, 1.0), (3.3, -8.0, .9))]; [A.lathe([(.03, 0), (.045, -.02), (.02, -.09), (0, -.10)], 10, (x + .02, y, 3.4 - l), "iron") for x, y, l in ((-2.0, 3.0, 1.1), (7.6, -4.2, 1.0))]

# repair kit: one panel, loose gears and fittings, shared by every machine -----------------------------------------------------------------------------------
g = dyn("it_panel")                                                                       # origin on the machine's skin, front -Y, 1.0 x .66
g.box((1.02, .012, .68), (0, -.006, 0), "black", "#12100e", .002); [g.box(s_, c_, "iron", IR, .010) for s_, c_ in (((1.06, .12, .045), (0, -.06, .34)), ((1.06, .12, .045), (0, -.06, -.34)), ((.045, .12, .70), (-.51, -.06, 0)), ((.045, .12, .70), (.51, -.06, 0)))]; g.box((.98, .10, .02), (0, -.12, -.345), "pine", "#a87c50", .004); g.box((1.04, .015, .05), (0, -.168, -.325), "pine", "#a87c50", .004)
[g.ball(.012, (x, -.122, z), 8, "brass", "#c89a40") for x in (-.51, -.25, 0, .25, .51) for z in (.34,)]; g.tube([(-.42, -.02, .24), (-.30, -.02, .28), (.34, -.02, .28), (.44, -.02, .20)], .008, 6, "brass", "#a8703c"); [g.box((.002, .001, .60), (x, -.0125, 0), "paint", "#2a2622", .0003) for x in np.linspace(-.4, .4, 5)]
with g.at(T(-.53, -.10, 0), Rz(-1.95)): g.box((1.0, .02, .66), (-.5 if 0 else .5, 0, 0), "paint", GRN, .008); g.text("KEEP CLOSED", .07, .004, (.5, .013, .16), "paint", CR, Rz(pi), font=FB)
for n, R_, t in (("s", .05, 10), ("m", .07, 14), ("l", .09, 18), ("x", .11, 22)): gear(dyn("it_gear_" + n), R_, t, {"s": "#c89a48", "m": "#b88a40", "l": "#a87034", "x": "#b07c3c"}[n])
g = dyn("it_gear_bad"); gear(g, .09, 18, "#7a6a50"); [g.box((.05, .036, .05), (math.cos(a) * .092, 0, math.sin(a) * .092), "black", "#12100e", .01, Ry(-a)) for a in (.6, .95)]
g = dyn("it_peg"); g.cyl(.013, .075, (0, -.0375, 0), 12, "steel", rot=Rx(pi / 2)); g.cyl(.026, .012, (0, -.006, 0), 14, "iron", rot=Rx(pi / 2))
g = dyn("it_nut"); g.cyl(.024, .020, (0, 0, 0), 6, "brass", "#d8a848", Rx(pi / 2), .002); g.cyl(.010, .024, (0, 0, 0), 10, "steel", rot=Rx(pi / 2))
g = dyn("it_pin"); g.cyl(.013, .11, (0, -.055, 0), 12, "steel", rot=Rx(pi / 2)); g.cyl(.022, .016, (0, -.115, 0), 14, "brass", "#c89a40", Rx(pi / 2), .004)
g = dyn("it_socket"); g.cyl(.032, .020, (0, -.010, 0), 16, "iron", rot=Rx(pi / 2)); g.cyl(.016, .022, (0, -.011, 0), 12, "black", "#050403", Rx(pi / 2), .001)
g = dyn("it_valve"); g.tube([(math.cos(a) * .062, -.05, math.sin(a) * .062) for a in np.linspace(0, 2 * pi, 24, endpoint=False)], .010, 8, "paint", "#a8261f", True); [g.box((.118, .010, .014), (0, -.05, 0), "paint", "#a8261f", .003, Ry(a)) for a in (0, pi / 3, 2 * pi / 3)]; g.cyl(.014, .06, (0, -.03, 0), 10, "brass", "#c89a40", Rx(pi / 2)); g.ball(.012, (.062, -.062, 0), 8, "paint", "#f0e4c8")
g = dyn("it_dial"); g.cyl(.060, .030, (0, -.015, 0), 24, "brass", "#a8803c", Rx(pi / 2)); g.cyl(.052, .006, (0, -.031, 0), 24, "paint", "#efe6d0", Rx(pi / 2)); [g.box((.011, .002, .012), (math.sin(q) * .044, -.035, math.cos(q) * .044), "paint", "#3f8a3a", .0005, Ry(q)) for q in np.linspace(.62, 1.18, 5)]; [g.box((.011, .002, .012), (math.sin(q) * .044, -.035, math.cos(q) * .044), "paint", "#b02a20", .0005, Ry(q)) for q in np.linspace(1.42, 2.2, 6)]; [g.box((.0022, .002, .009), (math.sin(q) * .040, -.035, math.cos(q) * .040), "paint", "#17110e", .0004, Ry(q)) for q in np.linspace(-2.2, 2.2, 12)]
g = dyn("it_needle"); g.box((.0045, .002, .046), (0, -.038, .017), "black", "#0a0808", .0006); g.cyl(.006, .006, (0, -.038, 0), 10, "brass", "#c89a40", Rx(pi / 2))
g = dyn("it_lever"); g.cyl(.010, .17, (0, -.04, .085), 10, "steel"); g.ball(.024, (0, -.04, .175), 14, "paint", "#a8261f"); g.cyl(.020, .05, (0, -.03, 0), 12, "iron", rot=Rx(pi / 2))
# the present with a name on it
c = "#7a1a24"; q = "#d8ccb0"; g = dyn("it_present"); [g.box(s_, c_, "paint", c, .005) for s_, c_ in (((.46, .02, .34), (0, -.19, .17)), ((.46, .02, .34), (0, .19, .17)), ((.02, .38, .34), (-.22, 0, .17)), ((.02, .38, .34), (.22, 0, .17)), ((.44, .38, .02), (0, 0, .012)))]; [g.box((.06, .004, .34), (0, s * .202, .17), "felt", q, .001) for s in (-1, 1)]; [g.box((.004, .06, .34), (s * .232, 0, .17), "felt", q, .001) for s in (-1, 1)]; g.box((.42, .36, .02), (0, 0, .05), "felt", "#c8b890", .004)
g = dyn("it_present_lid"); g.box((.49, .43, .055), (0, 0, .028), "paint", c, .006); g.box((.06, .436, .058), (0, 0, .0285), "felt", q, .001); g.box((.496, .06, .058), (0, 0, .0285), "felt", q, .001)
for a in (.5, 2.6, 3.7, 5.8): t = np.linspace(0, 1, 9); g.tube([(math.cos(a) * .11 * math.sin(x * pi), math.sin(a) * .11 * math.sin(x * pi), .060 + .09 * math.sin(x * 2 * pi) * (x < .5) + .015 * (x > .5)) for x in t], .013, 6, "felt", q)
g = dyn("it_nametag"); g.poly([(-.085, -.045), (.065, -.045), (.095, 0), (.065, .045), (-.085, .045)], .004, (0, 0, 0), "paint", "#efe2c0", None, .0008); g.text("Wren", .062, .002, (-.012, -.0032, .004), "paint", "#20243c", font="segoesc.ttf"); g.cyl(.007, .006, (.072, 0, 0), 10, "brass", "#a8803c", Rx(pi / 2))
g = dyn("it_bigkey"); g.cyl(.010, .20, (0, 0, .10), 12, "brass", "#c89a40"); g.cyl(.017, .035, (0, 0, .018), 8, "brass", "#c89a40"); [g.tube([(s * .045 + math.cos(a) * .042, 0, .215 + math.sin(a) * .032) for a in np.linspace(0, 2 * pi, 20, endpoint=False)], .008, 8, "brass", "#c89a40", True) for s in (-1, 1)]
g = dyn("it_splinter"); g.box((.30, .05, .03), (0, 0, 0), "timber", "#8a6a4c", .006)
W.save()

def lights(k):
    add = lambda *a, **q: bakery.lamp(k, *a, **q)
    for x, y, z, b in LAY["lamps"]:
        if b == k: add("SPOT", (x, y, z - .07), 78 if k != "C" else 62, .06, (0, 0, -1), spot_size=2.8, spot_blend=.6)
    if k == "D": add("AREA", (bx, by - 1.27, .78), 34, (.60, .40), (0, -1, -.1)); add("POINT", (-8.1, -.9, 2.3), 9, .05)
    if k == "M": [add("AREA", (c, 9.03, (z0 + z1) / 2), 26, (w * .9, (z1 - z0) * .9), (0, -1, -.45)) for c, w, z0, z1 in NW]; add("SUN", (0, 20, 12), 3.0, .012, (-.22, -1, -.62)); add("POINT", (cx + .75, .85, ZB + 2.9), 90, .10); add("AREA", (cx, 0, -.5), 16, (2, 2), (0, 0, 1)); add("AREA", (-5, 2, 3.3), 3.4, (14, 13), (0, 0, -1)); add("AREA", (6.5, 2, 3.3), 3.4, (12, 13), (0, 0, -1)); add("AREA", (0, LY, 3.3), 2.2, (25, 2.4), (0, 0, -1))
    if k == "E": [add("POINT", (x + (.2 if x < 0 and abs(x) > 12 else -.2 if x > 12 else 0), y + (.2 if y in (-5.3,) else -.2 if y in (-5.98,) else 0), z + .05), 22, .05) for x, y, z in LAY["beacons"]]
MODE = sys.argv[1] if len(sys.argv) > 1 else "build"
if MODE == "preview":
    bakery.scene(A, P, W.D, False); [lights(g_) for g_ in "ABCDM"]
    for o in bpy.data.objects:
        if o.name.startswith("L_"): o.data.color = col({"D": "#ff9a50", "M": "#7a9af0"}.get(o.name[2], "#ffc27a"))
    V_ = [((-12.3, -1.6, 1.2), (-6, -.5, 1.2), 18), ((-5, -4.6, 1.3), (-7.5, 0, .9), 20), ((.2, 5.9, 1.3), (-9, 7.2, 1.2), 18), ((1.8, -4.6, 1.4), (8, 3, 1.2), 18), ((8.2, 2.4, 1.3), (10.9, 7, 1.2), 18), ((10.5, -1.5, 1.35), (10.5, .5, -1.6), 18), ((12.2, -7.4, 1.2), (4, -7.45, 1.2), 18), ((-3.2, -7.5, 1.3), (-12, -7.5, 1.4), 18), ((4.0, 2.2, 1.2), (5.2, 5, 1.1), 20)]
    for i in [int(c_) for c_ in sys.argv[3]]: render(sys.argv[2] + f"{i}.png", *V_[i], size=(800, 450), world=(.003, .004, .008), exposure=.6)
if MODE == "bake": bakery.bake("works", A, P, W.D, lights, int(sys.argv[2]), int(sys.argv[3]), ("door_n", "door_s", "door_pe", "door_pw", "claw", "finger", "locker_door", "ram", "bighammer", "gate_roll", "gate0", "gate1", "gate2", "gate3", "bulbsM", "windows", "conrod"))
