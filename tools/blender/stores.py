"""Shift 2 area: dormitory, corridor, watch room, stores and records cage.
usage: stores.py build | preview <prefix> <views> | bake <res> <spp>     then: pack.py 96 stores
Blender axes as in factory.py: x east, y north, z up. Santa cannot pass anything lower than 1.1 m; elves can crouch under .86 m."""
import sys, json, math, numpy as np
from geo import *
from toys import *
import bakery
r = np.random.default_rng(2112); A, P, D = Geo(), Geo(), {}; COL = []; LAY = dict(lamps=[], bulbs=[], beacons=[], windows=[], bays={}, gaps=[], signs={})
FB, FI = "georgiab.ttf", "georgiai.ttf"
def solid(cx, cy, cz, sx, sy, sz, rz=0): COL.append([cx, cy, cz, sx, sy, sz, rz])
def dyn(n, pos=(0, 0, 0)): D[n] = (Geo(), pos); return D[n][0]
def quad(o, u, v, n, mat, color="#ffffff", g=A):
    """Flat panel from corner o along u and v, textured in world scale."""
    o, u, v = (np.array(q, float) for q in (o, u, v)); lu, lv = np.linalg.norm(u), np.linalg.norm(v); t = TILE.get(mat, 1); a, b = o @ (u / lu) / t, o @ (v / lv) / t; F = [(0, 1, 2), (0, 2, 3)] if np.cross(u, v) @ np.array(n, float) > 0 else [(0, 2, 1), (0, 3, 2)]
    g.add(np.array([o, o + u, o + u + v, o + v]), np.tile(np.array(n, float), (4, 1)), np.array([(a, b), (a + lu / t, b), (a + lu / t, b + lv / t), (a, b + lv / t)]), col(color), F, mat)
def room(x0, x1, y0, y1, h, bands, holes={}, floor=("floor", "#ffffff"), ceil=("floor", "#7a5c48")):
    """bands: [(z, material, colour), ...] from the floor up. holes: side -> [(centre, width, z0, z1)]."""
    quad((x0, y0, 0), (x1 - x0, 0, 0), (0, y1 - y0, 0), (0, 0, 1), *floor); quad((x0, y0, h), (x1 - x0, 0, 0), (0, y1 - y0, 0), (0, 0, -1), *ceil)
    for sd, (org, ax, n, a0, a1) in dict(S=((0, y0), 0, (0, 1, 0), x0, x1), N=((0, y1), 0, (0, -1, 0), x0, x1), W=((x0, 0), 1, (1, 0, 0), y0, y1), E=((x1, 0), 1, (-1, 0, 0), y0, y1)).items():
        hs = sorted(holes.get(sd, [])); xs = sorted({a0, a1, *[c + s * w / 2 for c, w, *_ in hs for s in (-1, 1)]}); z0 = 0
        for zt, m, c in bands:
            zt = min(zt, h); zs = sorted({z0, zt, *[z for q in hs for z in q[2:4] if z0 < z < zt]})
            for a, b in zip(xs, xs[1:]):
                for za, zb in zip(zs, zs[1:]):
                    if any(abs((a + b) / 2 - q[0]) < q[1] / 2 and q[2] < (za + zb) / 2 < q[3] for q in hs): continue
                    p = [org[0], org[1], za]; p[ax] = a; u = [0, 0, 0]; u[ax] = b - a; quad(p, u, (0, 0, zb - za), n, m, c)
            z0 = zt
        # collision: solid between door openings
        th = .15; doors = [q for q in hs if q[2] < .3]; e = sorted([a0 - .3, a1 + .3] + [c + s * w / 2 for c, w, *_ in doors for s in (-1, 1)]); m_ = org[1 - ax] - n[1 - ax] * (th + .005)
        for a, b in zip(e[::2], e[1::2]): solid(*(((a + b) / 2, m_) if ax == 0 else (m_, (a + b) / 2)), 1.6, *((b - a, th * 2) if ax == 0 else (th * 2, b - a)), 3.2)
def frame(cx, cy, w, h, ax, depth=.36, z0=0, c="#ffffff", sill=False):
    M = T(cx, cy, 0) @ (Rz(pi / 2) if ax else np.eye(4))
    with A.at(M):
        [A.box((.12, depth, h - z0 + .06), (s * (w / 2 + .05), 0, (h + z0) / 2), "timber", c, .012) for s in (-1, 1)]; A.box((w + .30, depth + .03, .14), (0, 0, h + .07), "timber", c, .015)
        if sill: A.box((w + .26, depth + .06, .08), (0, 0, z0 - .02), "timber", c, .012)
def sign(M, w, h, lines, bg="#7a1a16", fg="#f0e4c8", g=P):
    with g.at(M): g.box((w, .025, h), (0, 0, 0), "paint", bg, .006); [g.text(t, s, .006, (0, -.017, z), "paint", fg, font=FB) for t, s, z in lines]
FN, FS, FE, FW = np.eye(4), Rz(pi), Rz(-pi / 2), Rz(pi / 2)          # sign facing south, north, west, east

# rooms ------------------------------------------------------------------------------------------
H = 3.4; DZ = 2.15; TY, TW, TH = 7.6, .86, .92
WIN = [(-11.4, 1.0, 1.25, 2.25), (-8.0, 1.0, 1.25, 2.25)]; SW = [(-.4, 1.3, 2.25, 3.05), (4.9, 1.3, 2.25, 3.05), (10.2, 1.3, 2.25, 3.05)]
GRN, CREAM = "#4a6a4c", "#e8dcc0"
room(-13, -5, 1.2, 9, 2.7, [(1.08, "pine", "#6f8a68"), (9, "plaster", "#f0dcc0")], dict(S=[(-8, .95, 0, DZ)], E=[(TY, TW, 0, TH)], N=WIN))
room(-13, -3.3, -.9, .9, 2.45, [(1.08, "pine", "#7a3a30"), (9, "plaster", "#e8d4b4")], dict(N=[(-8, .95, 0, DZ)], S=[(-9.6, .95, 0, DZ)], E=[(0, 1.5, 0, 2.2)]))
room(-13, -8.5, -5.2, -1.2, 2.5, [(9, "plaster", "#9a9a88")], dict(N=[(-9.6, .95, 0, DZ)]))
room(-3, 13, -9, 9, H, [(9, "brick", "#c8b4a8")], dict(W=[(0, 1.5, 0, 2.2), (TY, TW, 0, TH)], N=SW), ("concrete", "#ffffff"), ("floor", "#5c4636"))
for y0, y1 in ((TY - TW / 2, TY - TW / 2), (TY + TW / 2, TY + TW / 2)): quad((-5, y0, 0), (2, 0, 0), (0, 0, TH), (0, 1 if y0 < TY else -1, 0), "brick", "#a89888"); solid(-4, y0 + (-.1 if y0 < TY else .1), .6, 2, .2, 1.2)
quad((-5, TY - TW / 2, 0), (2, 0, 0), (0, TW, 0), (0, 0, 1), "concrete", "#a09080"); quad((-5, TY - TW / 2, TH), (2, 0, 0), (0, TW, 0), (0, 0, -1), "timber"); solid(-4, TY, 1.6, 2.6, TW + .1, 1.3 + .1); LAY["tunnel"] = [-5, -3, TY]
[A.box((.10, TW, .08), (x, TY, TH - .03), "timber", bevel=.008) for x in (-4.9, -4.3, -3.7, -3.1)]
frame(-8, 1.05, .95, DZ, 0); frame(-9.6, -1.05, .95, DZ, 0); frame(-3.15, 0, 1.5, 2.2, 1); [frame(c, 9.02, w, z1, 0, .3, z0, "#d8c8b0", True) for c, w, z0, z1 in WIN + SW]
for c, w, z0, z1 in WIN + SW:
    LAY["windows"].append([c, 9, (z0 + z1) / 2, w, z1 - z0, 1]); [A.box((.04, .05, z1 - z0), (c + k * w / 3, 9.06, (z0 + z1) / 2), "timber", "#d8c8b0", .005) for k in (-.5, .5)]; A.box((w, .05, .04), (c, 9.06, (z0 + z1) / 2), "timber", "#d8c8b0", .005)
    n = 20; xs = np.linspace(c - w / 2, c + w / 2, n); P.add(np.stack([xs.repeat(3), np.tile([8.90, 9.02, 9.08], n), (z0 + .02 + .05 * np.abs(r.normal(.5, .3, n)).repeat(3) * np.tile([.1, 1, 1.5], n))], 1), np.tile([0, -.4, .9], (n * 3, 1)), np.zeros((n * 3, 2)), np.full(3, .85), [q for i in range(n - 1) for q in ((i * 3, i * 3 + 3, i * 3 + 1), (i * 3 + 1, i * 3 + 3, i * 3 + 4), (i * 3 + 1, i * 3 + 4, i * 3 + 2), (i * 3 + 2, i * 3 + 4, i * 3 + 5))], "snow")
wn = dyn("windows"); [wn.box((w, .01, z1 - z0), (c, 9.14, (z0 + z1) / 2), "window", "#ffffff", .001) for c, w, z0, z1 in WIN + SW]
for x in np.arange(-12.4, -5, 1.45): A.box((.12, 7.8, .16), (x, 5.1, 2.62), "timber", bevel=.012)
for x in np.arange(-12.2, -3.4, 1.6): A.box((.10, 1.8, .12), (x, 0, 2.39), "timber", bevel=.01)
for x in np.arange(-2.2, 13, 1.9): A.box((.16, 18, .22), (x, 0, H - .10), "timber", bevel=.012)
for y in (-6.0, 0, 6.0): A.box((16, .20, .26), (5, y, H - .32), "timber", bevel=.015)
for x in (5.05,):
    for y in (-6.9, -.0, 7.6): A.box((.22, .22, H - .4), (x, y, (H - .4) / 2), "timber", bevel=.02); solid(x, y, 1.5, .24, .24, 3)
A.box((8, .10, .10), (-9, 8.95, 1.10), "timber", bevel=.01); A.box((.10, 7.8, .10), (-12.95, 5.1, 1.10), "timber", bevel=.01); [A.box((L_, .06, .08), (x, y, 1.10), "timber", bevel=.01) for L_, x, y in ((4.4, -10.72, 1.23), (2.4, -6.2, 1.23), (4.4, -10.72, .87), (4.1, -5.4, .87), (2.8, -11.5, -.87), (5.7, -6.2, -.87))]
A.tube([(-13, .78, 2.2), (-3.4, .78, 2.2)], .035, 8, "iron"); A.tube([(-13, .70, 2.28), (-3.4, .70, 2.28)], .022, 8, "brass", "#a8803c")

# doors --------------------------------------------------------------------------------------------
def door(n, hx, hy, w, h, c, yaw=0, knob=1, lab=None):
    """Hinge at the origin, leaf along local +x."""
    g = dyn(n, (hx, hy, 0)); g.at(Rz(yaw)); g.box((w, .06, h - .03), (w / 2, 0, h / 2), "paint", c, .008)
    for s in (-1, 1): [g.box((w * .70, .012, h * .34), (w / 2, s * .034, z), "paint", c, .008, var=.2) for z in (h * .27, h * .72)]; g.ball(.030, (w - .09, s * .07, .92), 12, "brass", "#c89a40")
    [g.box((.10, .07, .04), (.05, 0, z), "iron", bevel=.005) for z in (.3, h - .35)]
    if lab: [g.text(t, z, .006, (w / 2, s * .044, h * .72 + dz), "paint", CREAM, Rz(0 if s < 0 else pi), font=FB) for s in (-1, 1) for t, z, dz in lab]
    g.stack.pop()
door("door_dorm", -8.475, 1.05, .95, DZ, "#4a6a4c"); door("door_booth", -10.075, -1.05, .95, DZ, "#3a4658", 0, 1, [("WATCH", .10, .07), ("ROOM", .10, -.07)]); door("door_stores_a", -3.15, -.75, .75, 2.2, "#7a3a24", pi / 2); door("door_stores_b", -3.15, .75, .75, 2.2, "#7a3a24", -pi / 2)
LAY["doors"] = dict(dorm=[-8, 1.05, .95, 0], booth=[-9.6, -1.05, .95, 0], stores=[-3.15, 0, 1.5, 1])
A.box((.08, 1.30, 2.2), (-12.98, 0, 1.1), "paint", "#2f5a3a", .01); [A.box((.10, .48, .85), (-12.96, s * .3, z), "paint", "#3c7049", .01) for s in (-1, 1) for z in (.58, 1.58)]; frame(-12.95, 0, 1.30, 2.2, 1, .2); P.ball(.035, (-12.88, .5, 1.0), 12, "brass", "#c89a40"); sign(T(-12.90, 0, 2.36) @ FW, 1.0, .13, [("FACTORY FLOOR", .085, 0)], "#24402c")
A.box((.92, .08, 2.1), (-5.3, -.92, 1.05), "paint", "#4a4440", .01); frame(-5.3, -.95, .95, DZ, 0, .2); P.ball(.03, (-5.68, -.84, .95), 12, "brass", "#c89a40"); A.box((1.1, .05, .10), (-5.3, -.845, 1.25), "iron", bevel=.01); P.box((.09, .06, .12), (-4.92, -.82, 1.16), "brass", "#a8803c", .01); sign(T(-5.3, -.855, 1.72) @ FS, .62, .20, [("MAKE READY", .085, .035), ("fittings by appointment", .038, -.055)], "#7a1a16")
sign(T(-3.45, 0, 2.36) @ FE, .9, .13, [("STORES", .09, 0)], "#24324a"); sign(T(-7.0, .86, 1.62), .55, .20, [("DORMITORY", .075, .03), ("quiet after eight", .042, -.05)], "#24402c")
[(A.cyl(.012, .12, (x, .84, 1.55), 8, "brass", "#a8803c", Rx(pi / 2)), P.ball(.016, (x, .77, 1.55), 8, "brass", "#c89a40")) for x in np.arange(-11.8, -9.2, .5)]; [P.text(t, .045, .004, (x, .872, 1.68), "paint", "#17110e", font=FB) for t, x in (("TOBIAS", -11.8), ("MARNIE", -11.3), ("PIP", -10.8), ("NEW", -9.8))]; P.box((.30, .004, .08), (-10.3, .870, 1.68), "pine", "#c8a884", .001)
for x, c in ((-11.8, "#7a5524"), (-11.3, "#2f5a34"), (-10.8, "#2b4560")):       # coats on the hooks; Pip's still hangs there
    P.cloth(lambda u, v, x=x: (x + (u - .5) * (.10 + .24 * v ** .6) + .010 * np.sin(u * 22) * v, .80 - .05 * np.sin(np.pi * u) * (.5 + v) - .012 * np.cos(u * 25) * v, 1.55 - .72 * v), 22, 10, "felt", c, .02)

# dormitory --------------------------------------------------------------------------------------------
def bed(cx, cy, rz, quilt, name, made=True, sanded=False):
    M = T(cx, cy, 0) @ Rz(rz)                                                      # head towards local +y
    with A.at(M):
        [A.box((.07, .07, h), (sx * .36, y, h / 2), "timber", "#e0b890", .012) for sx in (-1, 1) for y, h in ((.70, .92), (-.70, .56))]; A.box((.70, .04, .42), (0, .70, .62), "pine", "#b07c50", .01); A.box((.70, .04, .20), (0, -.70, .40), "pine", "#b07c50", .01); [A.box((.04, 1.4, .13), (sx * .35, 0, .26), "pine", "#b07c50", .008) for sx in (-1, 1)]
    with P.at(M):
        P.box((.64, 1.34, .13), (0, 0, .35), "felt", "#d8ccb0", .045); [P.ball(.018, (sx * .36, y, h + .012), 10, "timber") for sx in (-1, 1) for y, h in ((.70, .92), (-.70, .56))]
        if made is not None:
            P.box((.46, .24, .10), (r.uniform(-.03, .03), .50, .455), "felt", "#eee4cc", .045); rum = .0 if made else .05
            P.cloth(lambda u, v: ((u - .5) * .80, .34 - v * 1.02, .435 + .018 * np.sin(u * 9 + v * 4) * np.sin(v * 7) - .20 * np.maximum(np.abs(u - .5) * 2 - .82, 0) / .18 + rum * np.sin(u * 7 + 1) * np.cos(v * 9)), 30, 26, "felt", quilt, .02, 0, lambda u, v: np.where(((np.floor(u * 6) + np.floor(v * 7)) % 2)[..., None] > 0, col(quilt), col("#e0d0ac") * .85))
        P.box((.30, .012, .09), (0, .67 - .0 + .008 - .02, .70), "brass", "#a8803c", .003); P.text(name, .055, .004, (0, .648, .70), "paint", "#17110e", font=FB) if not sanded else P.box((.28, .004, .07), (0, .650, .70), "pine", "#d8c0a0", .001)
    c, s = abs(math.cos(rz)), abs(math.sin(rz)); solid(cx, cy, .3, .82 * c + 1.5 * s, .82 * s + 1.5 * c, .6)
BEDS = dict(tobias=(-12.1, 8.05, 0, "#5a6a3a"), marnie=(-9.7, 8.05, 0, "#8c2420"), none=(-6.6, 8.05, 0, "#6a5a4a"), pip=(-5.85, 5.2, -pi / 2, "#2b4560"), player=(-12.05, 3.6, pi / 2, "#7a3a5a"))
bed(*BEDS["tobias"], "TOBIAS"); bed(*BEDS["marnie"], "MARNIE"); bed(*BEDS["none"], "", None, True); bed(*BEDS["pip"], "PIP"); bed(*BEDS["player"], "BENCH 4", False); LAY["beds"] = {k: list(v[:3]) for k, v in BEDS.items()}
for x, y in ((-10.9, 8.55), (-7.3, 8.55), (-12.6, 2.55), (-5.4, 4.0)): A.box((.36, .34, .44), (x, y, .22), "timber", "#e0b890", .012); solid(x, y, .22, .38, .36, .44); A.lathe([(.05, 0), (.06, .02), (.03, .04), (.05, .06), (.052, .15), (.03, .17), (.02, .20)], 14, (x, y, .44), "brass", "#a8803c"); D.setdefault("bulbsD", (Geo(), (0, 0, 0)))[0].ball(.034, (x, y, .56), 10, "bulbD", "#ffffff"); LAY["lamps"].append([x, y, .56, "D"])
sx, sy = -9.0, 4.7; A.box((1.1, 1.1, .05), (sx, sy, .025), "concrete", bevel=.01); A.lathe([(0, .16), (.24, .16), (.30, .24), (.32, .5), (.28, .74), (.30, .78), (.24, .86), (.10, .92), (.085, 1.0), (.085, 2.7)], 26, (sx, sy, 0), "iron"); [A.box((.05, .05, .16), (sx + a * .18, sy + b * .18, .09), "iron", bevel=.008) for a in (-1, 1) for b in (-1, 1)]; solid(sx, sy, .5, .66, .66, 1.0); g = dyn("stove_glow", (sx, sy - .312, .44)); g.box((.24, .02, .17), (0, 0, 0), "ember", "#ffffff", .002); [A.box((.02, .03, .20), (sx + q, sy - .325, .44), "iron", bevel=.004) for q in (-.12, -.06, 0, .06, .12)]
tx, ty = -9.0, 2.75; A.lathe([(0, .54), (.44, .54), (.46, .56), (.44, .585), (0, .585)], 28, (tx, ty, 0), "pine", "#c09068"); A.cyl(.05, .54, (tx, ty, .27), 12, "timber"); A.cyl(.24, .04, (tx, ty, .02), 18, "timber"); solid(tx, ty, .3, .78, .78, .6)
for a in (.6, 2.4, 4.4): x, y = tx + math.cos(a) * .72, ty + math.sin(a) * .62; A.cyl(.15, .035, (x, y, .33), 16, "pine", "#b08860"); [A.tube([(x + math.cos(q) * .06, y + math.sin(q) * .06, .32), (x + math.cos(q) * .12, y + math.sin(q) * .12, 0)], .014, 6, "pine", "#b08860") for q in (0, 2.1, 4.2)]
for k, c in enumerate(("#8e1c18", "#2c4f7a", "#c8902c", "#e8dcc0", "#4a6a4c")): a = k * 1.25 + .3; P.lathe([(0, .0), (.030, 0), (.034, .005), (.034, .07), (.030, .07), (.029, .01), (0, .01)], 14, (tx + math.cos(a) * .28, ty + math.sin(a) * .26, .585), "paint", c); P.cyl(.028, .004, (tx + math.cos(a) * .28, ty + math.sin(a) * .26, .640), 12, "wet", "#2a1408")
P.box((.34, .24, .012), (tx, ty, .592), "pine", "#b08860", .004); [P.ball(.028, (tx + r.uniform(-.12, .12), ty + r.uniform(-.08, .08), .61), 8, "felt", "#8a5a30", None, (1.2, 1, .5)) for _ in range(6)]
P.tube([(-12.9, 6.4, 1.85), (-9.0, 6.55, 1.70), (-5.1, 6.3, 1.85)], .005, 5, "leather", "#c8b890")
for k, x in enumerate(np.linspace(-12.0, -6.0, 9)):                                 # washing line: one stocking short
    if k == 5: continue
    y = 6.4 + .12 * math.sin((x + 13) / 8 * pi); z = 1.85 - .15 * math.sin((x + 13) / 8 * pi); c = ("#b4332c", "#d9a438", "#6b6a5c", "#4a6a4c")[k // 2 % 4]; q = np.linspace(0, 1, 9); P.tube([(x, y, z - .02 - .30 * v) for v in q[:7]] + [(x + .03, y, z - .27), (x + .09, y, z - .28)], [.030] * 5 + [.028, .028, .026, .016], 10, "felt", "#ffffff", cols=[c if i % 2 else "#e9dfca" for i in range(9)]); P.box((.012, .02, .05), (x, y, z), "pine", "#c8a070", .002)
A.box((1.0, .04, 1.25), (-10.8, 1.235, 1.75), "timber", "#c89868", .015); P.box((.86, .03, 1.11), (-10.8, 1.262, 1.75), "leather", "#4a2c1c", .003); g = P                          # the portrait: eyes, beard, black hands
[g.ball(a, p, 14, m, c, None, s, 0) for a, p, m, c, s in ((.16, (-10.8, 1.27, 1.93), "paint", "#c89878", (1, .12, 1.15)), (.21, (-10.8, 1.275, 1.76), "felt", "#c8c0b0", (1, .12, 1.0)), (.36, (-10.8, 1.265, 1.40), "felt", "#6a1512", (1, .08, .72)), (.17, (-10.8, 1.28, 2.10), "felt", "#7a1a16", (1.05, .12, .6)), (.018, (-10.86, 1.292, 1.95), "black", "#050505", (1, .3, 1)), (.018, (-10.74, 1.292, 1.95), "black", "#050505", (1, .3, 1)), (.055, (-10.92, 1.295, 1.42), "black", "#0a0808", (1, .2, .8)), (.055, (-10.68, 1.295, 1.42), "black", "#0a0808", (1, .2, .8)))]; P.box((.30, .01, .05), (-10.8, 1.29, 1.17), "brass", "#a8803c", .002); P.text("S. C.  1893", .032, .003, (-10.8, 1.297, 1.17), "paint", "#17110e", Rz(pi), font=FB)
P.box((.62, .02, .46), (-6.4, 1.215, 1.62), "pine", "#c0986c", .005); P.text("BEDS", .07, .005, (-6.4, 1.228, 1.77), "paint", "#17110e", Rz(pi), font=FB); [P.text(t, .042, .004, (-6.4, 1.228, 1.68 - k * .055), "paint", "#5a2018" if k == 3 else "#17110e", Rz(pi), font=FI) for k, t in enumerate(("1 Tobias", "2 Marnie", "3 Pip", "3 spare", "4 new hands"))]
for k in range(47): x = -12.985; y = 4.35 + (k // 5) * .13 + (k % 5) * .02; P.box((.004, .006, .07) if k % 5 != 4 else (.004, .006, .12), (x, y if k % 5 != 4 else y - .05, .82), "pine", "#e8d4b0", .001, Rx(r.uniform(-.08, .08) if k % 5 != 4 else 1.05))
ch = dyn("chest", (-5.42, 6.75, 0)); ch.box((.50, .74, .34), (0, 0, .18), "timber", "#d0a078", .012); ch.box((.54, .78, .09), (0, 0, .385), "timber", "#e0b088", .025); [ch.box((.55, .05, .44), (0, y, .215), "iron", bevel=.006) for y in (-.24, .24)]; ch.box((.02, .10, .10), (-.275, 0, .33), "brass", "#a8803c", .004)
qt = dyn("hole_curtain", (-5.03, TY, 0)); qt.cloth(lambda u, v: (-.03 - .025 * np.sin(u * 20) * v, (u - .5) * 1.06, 1.06 - 1.02 * v), 30, 8, "felt", "#4a3a56", .012, 0, lambda u, v: np.where(((np.floor(u * 5) + np.floor(v * 5)) % 2)[..., None] > 0, col("#4a3a56"), col("#8a6a40"))); A.tube([(-5.06, TY - .62, 1.07), (-5.06, TY + .62, 1.07)], .012, 8, "brass", "#a8803c")
bx, by = -12.4, 6.0; P.poly([(0, 0), (.0, .0), (.5, 0)], .01, (0, -20, 0)) if 0 else None

# watch room ----------------------------------------------------------------------------------------------
dx, dy = -12.55, -3.2; A.box((.80, 2.3, .05), (dx, dy, .66), "pine", "#8a6a4c", .008); [A.box((.74, .06, .64), (dx, dy + s * 1.08, .32), "pine", "#7a5c42", .008) for s in (-1, 1)]; solid(dx, dy, .5, .86, 2.34, 1.0); A.box((.34, 2.3, .04), (-12.80, dy, 1.36), "pine", "#8a6a4c", .008); [A.box((.05, .05, .70), (-12.70, dy + s * 1.05, 1.02), "timber", bevel=.006) for s in (-1, 1)]
LAY["screens"] = []
def crt(x, y, z, w, tilt=0):
    h = w * .76
    with P.at(T(x, y, z), Rz(pi / 2), Rx(tilt)):
        P.box((w, .07, h), (0, 0, 0), "paint", "#2c3630", .02); P.box((w * .86, .30, h * .86), (0, .17, 0), "paint", "#222a26", .05); P.box((w * .80, .012, h * .80), (0, -.036, 0), "black", "#050505", .004); [P.cyl(.014, .02, (w * .34 - k * .05, -.044, -h * .435), 10, "steel", rot=Rx(pi / 2)) for k in range(3)]
    LAY["screens"].append([x + .047, y, z + .005, w * .74, h * .70, tilt])
crt(-12.50, dy, .98, .66); [crt(-12.70, dy + (k - 1) * .60, 1.60, .46, .12) for k in range(3)]
P.box((.20, .54, .06), (-12.26, dy, .70), "paint", "#3a443e", .012); [P.cyl(.018, .025, (-12.24, dy - .18 + k * .12, .74), 12, "paint", ("#a8261f", "#c8902c", "#4a6a4c", "#2c4f7a")[k]) for k in range(4)]; A.cyl(.17, .04, (-11.75, dy, .44), 18, "leather", "#6a3a28"); A.cyl(.03, .42, (-11.75, dy, .22), 10, "iron"); A.cyl(.18, .03, (-11.75, dy, .02), 16, "iron")
P.lathe([(0, 0), (.032, 0), (.036, .07), (.031, .07), (.029, .01), (0, .01)], 14, (-12.35, dy - .72, .685), "paint", CREAM); P.box((.22, .30, .015), (-12.32, dy + .75, .693), "leather", "#3a2018", .004, Rz(.2))
A.box((.04, .9, .6), (-12.97, dy - 1.35, 1.6), "pine", "#b08860", .008); [P.box((.01, .10, .13), (-12.94, dy - 1.7 + (k % 5) * .17, 1.75 - (k // 5) * .22), "paint", CREAM, .001, Rx(r.uniform(-.1, .1))) for k in range(9)]; sign(T(-10.8, -5.17, 1.75) @ FS, 1.1, .55, [("HE WATCHES", .11, .13), ("SO YOU CAN", .08, -.01), ("SLEEP", .11, -.15)], "#24324a")
A.box((.5, .45, 1.5), (-8.78, -4.7, .75), "paint", "#3f6f66", .01); solid(-8.78, -4.7, .8, .5, .5, 1.6); P.cyl(.05, .12, (-8.62, -5.08, 2.30), 12, "iron", rot=Ry(pi / 2) @ Rx(.5)); P.box((.16, .09, .09), (-8.72, -5.02, 2.25), "paint", "#2c3630", .01, Rz(2.55) @ Ry(.35)); LAY["cams"] = [[-12.4, 7.6, 3.5, -4.0, -1.0, .6], [-2.6, -1.6, 2.9, 6, .4, .6], [-5.3, 1.6, 2.45, -10.5, 7.2, .4], [-8.72, -4.98, 2.22, -12.2, -2.7, .75]]; LAY["chair"] = [-11.75, dy]
for x, y, z in ((-2.8, 1.6, 2.95), (-5.2, 1.4, 2.5)): P.box((.10, .16, .10), (x, y, z), "paint", "#2c3630", .01, Rz(.7))

# stores: shelving --------------------------------------------------------------------------------------------
ROWS = dict(A=6.3, B=4.2, C=2.1, D=-2.1, E=-4.2, F=-6.3); BW, LV, SD = 1.8, (.12, .72, 1.34, 1.96), .56; bayx = lambda k: (-.3 + (k - 1) * BW) if k < 4 else (6.8 + (k - 4) * BW)
GAPS = {("A", 1), ("B", 3), ("C", 1), ("D", 4), ("E", 6)}; LOTS = {"A2": -1, "C2": -1, "D5": 1, "B5": -1, "F1": 1}
def stock(cx, cy, z, w):
    """Fills one shelf bay with a believable mixture, neatly at the front and careless at the back."""
    k = r.random(); x = cx - w / 2 + .12
    if k < .22:                                                                    # labelled cartons
        while x < cx + w / 2 - .12: s = r.uniform(.24, .36); h = r.uniform(.18, .34); P.box((s, r.uniform(.30, .42), h), (x + s / 2, cy + r.uniform(-.04, .04), z + h / 2), "pine", ["#b89a74", "#a88a68", "#c8b08a"][r.integers(3)], .008, Rz(r.uniform(-.06, .06))); [P.box((.09, .004, .06), (x + s / 2, cy + q * .235, z + h / 2), "paint", CREAM, .001) for q in (-1, 1) if r.random() < .6]; x += s + r.uniform(.02, .07)
    elif k < .34:                                                                  # sacks
        while x < cx + w / 2 - .16: P.lathe([(0, 0), (.13, .0), (.16, .08), (.15, .22), (.09, .31), (.035, .34), (.05, .39), (.03, .40)], 14, (x + .13, cy + r.uniform(-.05, .05), z), "felt", "#a8906a", None, 9); x += r.uniform(.33, .42)
    elif k < .62:
        while x < cx + w / 2 - .14: P.at(T(x + .1, cy + r.uniform(-.10, .10), z), Rz(r.uniform(-.4, .4))); gift(P, r, tuple(r.uniform(.17, .32, 3))); P.stack.pop(); x += r.uniform(.30, .40)
    elif k < .94:                                                                  # one kind of toy per bay
        f_ = TOYS[r.integers(8)]
        while x < cx + w / 2 - .12: P.at(T(x + .1, cy + r.uniform(-.09, .06), z), Rz(r.uniform(-.25, .25) + (pi if r.random() < .5 else 0)), S(1.35)); f_(P, r); P.stack.pop(); x += r.uniform(.29, .40)
def shelf(row, ks):
    y = ROWS[row]; x0, x1 = bayx(ks[0]) - BW / 2, bayx(ks[-1]) + BW / 2; TOP = 2.5
    for k in range(len(ks) + 1): [A.box((.08, .08, TOP), (x0 + k * BW, y + s * (SD / 2 - .04), TOP / 2), "timber", bevel=.01) for s in (-1, 1)]; A.box((.05, SD - .1, .07), (x0 + k * BW, y, TOP - .12), "timber", bevel=.006); solid(x0 + k * BW, y, 1.25, .08, SD, 2.5)
    for k in ks:
        c = bayx(k); id = f"{row}{k}"; gap = (row, k) in GAPS
        for i, z in enumerate(LV):
            if gap and i < 2: continue
            A.box((BW - .02, SD, .035), (c, y, z - .018), "pine", "#a07c58", .006); [A.box((BW - .06, .02, .05), (c, y + s * (SD / 2 - .005), z - .03), "pine", "#8a6848", .004) for s in (-1, 1)]
            if id in LOTS and i == 1: LAY["bays"][id] = [c, y, z, LOTS[id]]; continue
            stock(c, y, z, BW - .14) if r.random() < (.93 if i < 3 else .8) else None
        if gap: A.box((BW - .02, SD, .035), (c, y, 1.0), "pine", "#a07c58", .006); [A.box((BW - .06, .03, .12), (c, y + s * (SD / 2 - .02), .95), "timber", bevel=.006) for s in (-1, 1)]; LAY["gaps"].append([c, y]); P.box((BW - .3, .36, .20), (c, y, 1.12), "pine", "#a88a68", .01); solid(c, y, 1.75, BW - .08, SD, 1.72)
        else: solid(c, y, 1.25, BW, SD, 2.5)
        for s in (-1, 1): P.box((.13, .010, .085), (c, y + s * (SD / 2 + .008), 1.30), "paint", CREAM, .002); P.text(id, .062, .003, (c, y + s * (SD / 2 + .015), 1.30), "paint", "#17110e", Rz(pi) if s > 0 else None, font=FB)
    for x, M in ((x0 - .05, FE), (x1 + .05, FW)): sign(T(x, y, 1.75) @ M, .34, .40, [(row, .30, 0)], "#24324a")
    solid((x0 + x1) / 2, y, 1.9, x1 - x0, SD, 1.2) if 0 else None
for q in "ABCDE": shelf(q, (1, 2, 3)); shelf(q, (4, 5, 6))
shelf("F", (1, 2, 3))
def hand(M, n=1, c="#e8e4d8"):
    """Pip's chalk mark: a small open hand."""
    with P.at(M):
        P.ball(.042, (0, 0, 0), 10, "paint", c, None, (1, .03, 1.15), 0); [P.ball(1, (math.sin(a) * (.03 + L_) / 2, 0, math.cos(a) * (.03 + L_) / 2), 10, "paint", c, Ry(a), (.0115, .0014, (L_ - .03) / 2), 0) for a, L_ in ((-.42, .105), (-.14, .122), (.14, .118), (.42, .100), (1.25, .085))]
for x, y in LAY["gaps"]: s = -1; hand(T(x - .45, y + s * (SD / 2 + .012), .955) @ Ry(r.uniform(-.3, .3))); hand(T(x + .30, y - s * (SD / 2 + .012), .955) @ Rz(pi) @ Ry(r.uniform(-.3, .3)))
hand(T(-2.985, TY - .62, .70) @ FW); hand(T(-2.985, TY + .55, .85) @ FW @ Ry(.3)); hand(T(-5.015, TY + .62, .80) @ FE)

# stores: counter, returns trolley, crates, cage -----------------------------------------------------------------
cx, cy = -.9, .0; A.box((.62, 1.9, .06), (cx + 1.6, cy, .74), "pine", "#b08860", .01); A.box((.54, 1.8, .70), (cx + 1.6, cy, .36), "pine", "#7a5438", .01); [A.box((.02, .54, .52), (cx + 1.6 - .28, cy + k * .6, .38), "pine", "#8e6444", .008) for k in (-1, 0, 1)]; solid(cx + 1.6, cy, .4, .64, 1.92, .8); LAY["counter"] = [cx + 1.6, cy, .77]
P.box((.10, .20, .10), (cx + 1.6, .72, .82), "brass", "#a8803c", .01); P.lathe([(0, .0), (.05, 0), (.045, .03), (.012, .045), (.008, .06), (0, .06)], 16, (cx + 1.5, -.70, .77), "brass", "#c89a40"); P.cyl(.03, .11, (cx + 1.72, -.55, .825), 12, "paint", "#2c4f7a"); [P.tube([(cx + 1.72 + q * .01, -.55, .84), (cx + 1.74 + q * .03, -.53 + q * .02, .96)], .004, 6, "pine") for q in range(3)]; sign(T(cx + 1.6, 0, 2.05) @ FE, 1.5, .34, [("COUNT TWICE", .15, .05), ("he will count again", .065, -.10)], "#7a1a16"); [A.tube([(cx + 1.6, s * .6, 2.2), (cx + 1.6, s * .6, 3.2)], .008, 6, "iron") for s in (-1, 1)]
ux, uy = 3.0, -.9; [A.box((.90, .50, .03), (ux, uy, z), "pine", "#a07c58", .006) for z in (.20, .56)]; [A.box((.04, .04, .80), (ux + a * .43, uy + b * .23, .46), "iron", bevel=.005) for a in (-1, 1) for b in (-1, 1)]; [A.lathe([(.0, -.02), (.07, -.02), (.08, 0), (.07, .02), (0, .02)], 14, (ux + a * .36, uy + b * .25, .08), "iron", rot=Rx(pi / 2)) for a in (-1, 1) for b in (-1, 1)]; sign(T(ux, uy - .255, .72), .42, .10, [("RETURNS", .065, 0)]); solid(ux, uy, .4, .94, .56, .8); LAY["trolley"] = [ux, uy, .575]
def crate(x, y, z, s, rz=0, lab=None):
    with A.at(T(x, y, z), Rz(rz)):
        h = s * .8; A.box((s - .04, s - .04, h - .04), (0, 0, h / 2), "pine", "#8a6a4a", .004)
        for a in (-1, 1):
            for q in (.08, .5, .92): A.box((s, .022, h * .16), (0, a * (s / 2 - .012), h * q), "pine", "#c0986c", .005); A.box((.022, s, h * .16), (a * (s / 2 - .012), 0, h * q), "pine", "#c0986c", .005)
        [A.box((s * .98, s / 5 - .012, .022), (0, -s / 2 + s / 10 + q * s / 5, h), "pine", "#c0986c", .005) for q in range(5)]
        if lab:
            with P.at(T(x, y, z), Rz(rz)): P.text(lab, s * .12, .004, (0, -s / 2 - .012, h * .5), "paint", "#17110e", font=FB)
    solid(x, y, z + s * .4, s + .02, s + .02, s * .8, rz)
for c in [(8.6, 8.35, 0, .95, .1, "RIBBON"), (7.6, 8.45, 0, .85, -.1, None), (8.2, 8.4, .76, .7, .3, "1893"), (12.3, 8.2, 0, 1.0, .05, None), (12.35, 8.3, .8, .75, .3, "EYES, GLASS"), (1.8, 8.4, 0, .9, -.08, "STUFFING"), (2.8, 8.45, 0, .8, .1, None), (-2.45, -8.4, 0, .95, .1, "BUTTONS"), (-2.4, -7.4, 0, .8, -.1, None), (-2.45, -8.3, .76, .7, .3, None), (7.2, -8.3, 0, .95, .08, "WOOL, WHITE"), (6.2, -8.45, 0, .85, -.12, "BOOTS, BLACK"), (6.7, -8.4, .74, .72, .2, None), (7.0, -6.5, 0, .85, .15, None)]: crate(*c)
GX0, GY1 = 8.4, -6.0; TEAR = 12.2
def mesh(o, L_, ax, h=2.7, skip=None):
    """Iron lattice along x (ax 0) or y (ax 1)."""
    with A.at(T(*o, 0), Rz(ax * pi / 2)):
        [A.box((.06, .06, h), (x, 0, h / 2), "iron", bevel=.006) for x in np.linspace(0, L_, max(2, round(L_ / 1.15) + 1))]; [A.box((L_, .05, .05), (L_ / 2, 0, z), "iron", bevel=.005) for z in (h - .03,)]
        for x in np.arange(.13, L_, .13):
            z0 = .02 if not skip or not skip[0] < x < skip[1] else .90 + .06 * math.sin(x * 40); A.cyl(.008, h - z0, (x, 0, (h + z0) / 2), 5, "iron", bevel=.001)
        for z in np.arange(.15, h, .30):
            for a, b in ([(0, L_)] if not skip or z > .88 else [(0, skip[0]), (skip[1], L_)]): A.box((b - a, .012, .016), ((a + b) / 2, 0, z), "iron", bevel=.002)
mesh((GX0, GY1), 4.6, 0, skip=(3.35, 4.25)); mesh((GX0, -9), 1.1, 1); mesh((GX0, -6.85), .85, 1); A.box((.07, 1.05, .07), (GX0, -7.37, 2.2), "iron", bevel=.006); mesh((GX0, -7.9), 1.05, 1) if 0 else None
[A.tube([(TEAR - .42 + k * .13, GY1, .92), (TEAR - .42 + k * .13, GY1 + .05 + .03 * k, .86), (TEAR - .44 + k * .14, GY1 + .16 + .02 * k, .80)], .008, 5, "iron") for k in range(7)]; hand(T(TEAR - .62, GY1 - .02, 1.02) @ Ry(.4)); hand(T(TEAR + .1, GY1 + .02, 1.02) @ Rz(pi))
solid((GX0 + TEAR - .45) / 2, GY1, 1.35, TEAR - .45 - GX0, .10, 2.7); solid(12.83, GY1, 1.35, .36, .10, 2.7); solid(TEAR, GY1, 1.85, .95, .10, 1.92); solid(GX0, -8.45, 1.35, .10, 1.12, 2.7); solid(GX0, -6.42, 1.35, .10, .86, 2.7)
g = dyn("door_cage", (GX0, -7.89, 0)); g.box((.05, .05, 2.14), (0, .03, 1.08), "iron", bevel=.005); g.box((.05, .05, 2.14), (0, 1.00, 1.08), "iron", bevel=.005); [g.box((.05, 1.0, .05), (0, .52, z), "iron", bevel=.005) for z in (.04, 1.05, 2.12)]; [g.cyl(.008, 2.1, (0, y, 1.08), 5, "iron", bevel=.001) for y in np.arange(.13, 1, .12)]; g.box((.07, .13, .18), (0, .93, 1.0), "brass", "#a8803c", .008); LAY["doors"]["cage"] = [GX0, -7.37, 1.0, 1]; sign(T(GX0 - .04, -6.42, 1.62) @ FE, .60, .34, [("RECORDS", .10, .07), ("S. C. only", .06, -.07)])
A.box((1.3, .62, .05), (10.6, -8.55, .70), "pine", "#8a6a4c", .008); [A.box((.06, .56, .68), (10.6 + s * .60, -8.55, .34), "pine", "#7a5c42", .008) for s in (-1, 1)]; solid(10.6, -8.55, .4, 1.34, .66, .8); LAY["ledger"] = [10.6, -8.50, .73]
for k in range(3): x = 11.75 + k * .46; A.box((.44, .55, 1.32), (x, -8.68, .66), "paint", "#5a5f58", .01); solid(x, -8.68, .66, .46, .58, 1.32); [(P.box((.38, .012, .28), (x, -8.40, .22 + q * .31), "paint", "#676d65", .008), P.box((.12, .02, .02), (x, -8.385, .22 + q * .31), "steel", bevel=.004), P.box((.13, .004, .06), (x, -8.392, .29 + q * .31), "paint", CREAM, .001)) for q in range(4)]
A.box((.30, 1.9, .03), (12.80, -7.0, 1.25), "pine", "#8a6a4c", .006); A.box((.30, 1.9, .03), (12.80, -7.0, 1.65), "pine", "#8a6a4c", .006); y = -7.85
for z in (1.27, 1.67):
    y = -7.88
    while y < -6.2: w = r.uniform(.035, .07); h = r.uniform(.22, .30); P.box((.20, w, h), (12.80, y, z + h / 2), "leather", ["#5a1a14", "#2a3a2c", "#3a2a1c", "#1c2838"][r.integers(4)], .004, Rx(r.uniform(-.05, .05))); y += w + .006
[P.box((.21, .15, .004), (r.uniform(9, 12.3), r.uniform(-8.1, -6.4), .004), "paint", CREAM, .001, Rz(r.uniform(0, 3))) for _ in range(16)]
tr = dyn("tip_rack")                                                                    # origin: hinge edge at floor, tips towards local +x
[tr.box((.07, .07, 2.3), (-.25 + a * .22, b * .95, 1.15), "timber", bevel=.008) for a in (-1, 1) for b in (-1, 1)]; [tr.box((.52, 1.95, .03), (-.25, 0, z), "pine", "#a07c58", .006) for z in (.12, .70, 1.28, 1.86)]
for z in (.14, .72, 1.30, 1.88): [tr.box((r.uniform(.28, .40), .30, h), (-.25, -.72 + k * .36, z + h / 2), "pine", ["#b89a74", "#a88a68", "#c8b08a"][k % 3], .008, Rz(r.uniform(-.1, .1))) for k in range(5) for h in [r.uniform(.2, .36)]]
LAY["tips"] = [[-2.98 + .50, 5.25, 0], [12.98 - .50, -3.15, 1]]                          # west aisle, east aisle

# lamps, strings, beacons ------------------------------------------------------------------------------------------
for x, k in ((-2.0, "A"), (1.5, "A"), (5.1, "B"), (8.6, "C"), (12.1, "C")):
    for y in (-5.2, 0, 5.2): LAY["lamps"].append([x, y, 2.72, k])
LAY["lamps"] += [[10.7, -7.5, 2.55, "C"], [-10.7, -3.2, 2.15, "A"], [-11.2, 0, 2.05, "D"], [-6.4, 0, 2.05, "D"], [-9.0, 2.75, 2.10, "D"]]
for x, y, z, k in LAY["lamps"]:
    if z < 1: continue
    top = (H if x > -3 else 2.62) - .02; A.tube([(x, y, z + .18), (x, y, top)], .010, 6, "iron", "#606060"); A.lathe([(.03, .18), (.05, .14), (.07, .09), (.21, -.03), (.22, -.05), (.205, -.045), (.06, .06), (0, .07)], 20, (x, y, z), "paint", "#7a4a2a" if k == "D" else "#3a4a44"); D.setdefault("bulbs" + k, (Geo(), (0, 0, 0)))[0].ball(.05, (x, y, z - .01), 12, "bulb" + k, "#ffffff")
XC = ["#ff5040", "#ffb030", "#50e060", "#50a0ff", "#ff70c0"]; xg = dyn("xmas")
def string(a, b, sag, step=.42):
    a, b = np.array(a, float), np.array(b, float); n = max(int(np.linalg.norm(b - a) / step), 2); t = np.linspace(0, 1, n * 3 + 1); Q = a + (b - a) * t[:, None]; Q[:, 2] -= sag * 4 * t * (1 - t); P.tube(Q, .006, 4, "leather", "#1c2a1c")
    for i, q in enumerate(Q[1::3]): xg.ball(.024, tuple(q + [0, 0, -.04]), 7, "xmas", XC[i % 5], None, (1, 1, 1.4), 0); LAY["bulbs"].append(q.tolist()) if i % 5 == 0 else None
for k in range(4): string((-12.9 + k * 1.95, 1.3 if k % 2 else 8.9, 2.45), (-10.95 + k * 1.95, 8.9 if k % 2 else 1.3, 2.45), .30)
string((-12.9, .6, 2.3), (-3.5, .6, 2.3), .18); string((-2.8, -1.4, 2.95), (4.9, 1.2, 2.95), .3); string((5.2, 1.2, 2.95), (12.8, -1.2, 2.95), .3)
def garland(pts, R_=.06, dens=140):
    pts = np.array(pts, float); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; n = int(L_[-1] * dens); s = r.uniform(0, L_[-1], n); c = np.stack([np.interp(s, L_, pts[:, i]) for i in range(3)], 1); d = norm(r.normal(0, 1, (n, 3))); strands(P, c + d * .012, norm(d + r.normal(0, .3, (n, 3))), d, r.uniform(.05, .09, n), r.uniform(.04, .06, n), 1, 0, .1, "#0e2412", "#3f6e36", .3, "needle", .6)
    for q in np.arange(.3, L_[-1], .6): P.ball(.024, tuple(np.interp(q, L_, pts[:, i]) - (.05 if i == 2 else 0) for i in range(3)), 9, "wet", ["#8e1c18", "#b88a30", "#d8ccb0"][r.integers(3)])
def swag(a, b, n, sag):
    a, b = np.array(a, float), np.array(b, float)
    for i in range(n): p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; t = np.linspace(0, 1, 8)[:, None]; garland(p + (q - p) * t - np.array([0, 0, sag]) * 4 * t * (1 - t))
swag((-12.94, 1.6, 2.35), (-12.94, 8.8, 2.35), 4, .22); swag((-12.8, 8.93, 2.42), (-5.2, 8.93, 2.42), 4, .12); swag((-12.6, -.84, 2.15), (-3.6, -.84, 2.15), 5, .16)
q0 = (-6.0, 2.3); P.cyl(.05, .35, (*q0, .18), 10, "timber"); P.lathe([(0, .0), (.15, 0), (.18, .20), (.17, .22), (0, .20)], 16, (*q0, 0), "paint", "#8e1f1a"); solid(*q0, .5, .6, .6, 1); n = 1900; h = r.random(n) ** 1.35; ly = (h * 6) % 1; a = r.uniform(0, 2 * pi, n); rad = (.62 * (1 - h) ** .85 + .03) * (.62 + .38 * (1 - ly)) * r.uniform(.35, 1, n) ** .35; Q = np.stack([q0[0] + np.cos(a) * rad, q0[1] + np.sin(a) * rad, .30 + h * 1.35 - rad * .16], 1); d = np.stack([np.cos(a), np.sin(a), 0 * a - .25], 1); strands(P, Q - d * .06, norm(d + r.normal(0, .35, (n, 3))), norm(d + [0, 0, .7]), r.uniform(.10, .18, n), r.uniform(.07, .11, n), 2, .15, .12, "#0a1c0d", "#35602f", .3, "needle", .6)
for i in range(40): hh = r.random() ** 1.3; a = r.uniform(0, 2 * pi); R_ = (.62 * (1 - hh) ** .85 + .04) * .93; p = (q0[0] + math.cos(a) * R_, q0[1] + math.sin(a) * R_, .29 + hh * 1.33 - R_ * .1); (P.ball(r.uniform(.022, .034), p, 10, "wet", ["#8e1c18", "#c8982c", "#d8ccb0"][i % 3]) if i % 5 < 3 else xg.ball(.017, p, 7, "xmas", XC[i % 5], var=0))
[(gift(P.at(T(q0[0] + math.cos(a) * .5, q0[1] + math.sin(a) * .45, 0), Rz(a)), r, tuple(r.uniform(.12, .22, 3))), P.stack.pop()) for a in (.4, 1.7, 2.9, 4.3)]
for x, y, z in ((-2.86, -1.35, 2.75), (12.86, 3.2, 2.75), (4.9, 8.86, 2.9), (4.9, -8.86, 2.9), (-12.86, -.6, 2.25), (-5.16, 3.0, 2.4)): LAY["beacons"].append([x, y, z]); A.cyl(.06, .05, (x, y, z), 14, "iron"); D.setdefault("beacons", (Geo(), (0, 0, 0)))[0].lathe([(.05, .02), (.052, .06), (.036, .11), (0, .12)], 14, (x, y, z), "beacon", "#ffffff")
A.box((.24, .20, .30), (-2.90, 1.45, 2.35), "timber", bevel=.015); P.lathe([(.02, 0), (.035, .05), (.10, .16), (.11, .165), (.09, .155), (0, .04)], 18, (-2.78, 1.45, 2.35), "brass", "#a8803c", Ry(pi / 2)); LAY["horn"] = [-2.7, 1.45, 2.35]                       # speaking horn

# things you can hold ---------------------------------------------------------------------------------------------------
g = dyn("it_key"); g.cyl(.0055, .085, (0, 0, .045), 10, "brass", "#c89a40"); g.tube([(math.cos(a) * .020, 0, .105 + math.sin(a) * .020) for a in np.linspace(0, 2 * pi, 18, endpoint=False)], .0050, 8, "brass", "#c89a40", True); [g.box((.020, .006, .008), (.012, 0, z), "brass", "#c89a40", .001) for z in (.008, .024)]
g = dyn("it_mint"); q = np.linspace(0, 1, 28); path = [(0, 0, .005 + .115 * v) for v in q[:18]] + [(.022 - .022 * math.cos(a), 0, .120 + .022 * math.sin(a)) for a in np.linspace(.3, pi, 10)]; g.tube(path, .0075, 10, "wet", "#ffffff", cols=["#b8201c" if (i // 2) % 2 else "#f4ece0" for i in range(28)])
g = dyn("it_gloves")
for s in (-1, 1):
    with g.at(T(s * .062, s * .015, .018), Rz(s * .35)): g.ball(.042, (0, 0, 0), 14, "felt", "#d8c48e", None, (1, 1.15, .42)); g.tube([(0, -.04, 0), (0, -.10, .004)], [.032, .034], 12, "felt", "#2b4560"); [g.tube([((i - 1.5) * .021, .035, 0), ((i - 1.5) * .026, .085 - abs(i - 1.5) * .008, -.004)], [.012, .009], 8, "felt", "#d8c48e") for i in range(4)]; g.tube([(s * -.035, -.005, 0), (s * -.066, .030, -.003)], [.013, .010], 8, "felt", "#d8c48e")
def boots(g, c): [(g.tube([(s * .055, .03, .155), (s * .055, .03, .05)], [.040, .036], 12, "leather", c), g.ball(.040, (s * .055, .0, .034), 12, "leather", c, None, (.95, 1.5, .85)), g.tube([(s * .055, -.05, .030), (s * .057, -.105, .038), (s * .058, -.118, .070)], [.026, .014, .007], 8, "leather", c), g.ball(.011, (s * .058, -.116, .080), 8, "brass", "#c8963c"), g.lathe([(.042, .0), (.047, .012), (.042, .024)], 14, (s * .055, .03, .140), "felt", CREAM)) for s in (-1, 1)]
for n, c in (("tobias", "#2e2620"), ("marnie", "#5a2a1e"), ("pip", "#3a2a20"), ("old", "#77706a")): boots(dyn("it_boots_" + n), c)
g = dyn("it_tag"); g.box((.14, .008, .06), (0, 0, .03), "paint", CREAM, .001)
g = dyn("it_book"); g.box((.30, .40, .045), (0, 0, .024), "leather", "#5a1a14", .006); g.box((.285, .385, .034), (.006, 0, .024), "paint", "#d8ccb0", .003); g.text("STAFF", .05, .003, (0, 0, .048), "brass", "#c89a40", Rx(-pi / 2), font=FB)
g = dyn("it_paper"); g.box((.15, .21, .002), (0, 0, .001), "paint", "#e4d8b8", .0005); [g.box((.11, .004, .0006), (0, .07 - k * .018, .0022), "paint", "#4a3e34", .0002) for k in range(8)]
g = dyn("it_box"); g.box((.24, .18, .14), (0, 0, .07), "pine", "#b89a74", .006)

LAY["colliders"] = COL; json.dump(LAY, open(os.path.join(ASSETS, "stores.json"), "w"), separators=(",", ":")); print("arch tris", A.tris(), "props", P.tris(), "dyn", sum(g.tris() for g, _ in D.values()), "colliders", len(COL), "bays", LAY["bays"])
glb = GLB(); [glb.mesh(n, g, pos) for n, (g, pos) in D.items()]; glb.save(os.path.join(ASSETS, "stores_dyn.glb"))

def lights(k):
    add = lambda *a, **q: bakery.lamp(k, *a, **q)
    for x, y, z, b in LAY["lamps"]:
        if b == k: add("POINT", (x, y, z), 5, .05) if z < 1 else add("SPOT", (x, y, z - .07), (34 if k == "D" or x < -3 else 74), .06, (0, 0, -1), spot_size=2.8, spot_blend=.6)
    if k == "D": add("AREA", (sx, sy - .36, .44), 16, (.24, .17), (0, -1, -.1)); [add("POINT", (p[0], p[1], p[2] - .1), 1.0, .04) for p in LAY["bulbs"]]
    if k == "M": [add("AREA", (c, 9.03, (z0 + z1) / 2), 16, (w * .9, (z1 - z0) * .9), (0, -1, -.35)) for c, w, z0, z1 in WIN + SW]; add("SUN", (0, 20, 12), 3.0, .012, (-.22, -1, -.62)); add("AREA", (5, 0, 3.0), 3, (14, 16), (0, 0, -1)); add("AREA", (-8, 0, 2.3), .5, (8, 1.4), (0, 0, -1)); add("AREA", (-10.7, -3.2, 2.35), .4, (3, 3), (0, 0, -1))
    if k == "E": [add("POINT", (x + (.2 if x < 0 else -.2 if x > 12 else 0), y - (.2 * np.sign(y) if abs(y) > 8 else 0), z + .05), 26 if x > -3 else 9, .05) for x, y, z in LAY["beacons"]]
MODE = sys.argv[1] if len(sys.argv) > 1 else "build"
if MODE == "preview":
    bakery.scene(A, P, D, False); [lights(g_) for g_ in "ABCD"]
    for o in bpy.data.objects:
        if o.name.startswith("L_"): o.data.color = col("#ffc27a" if o.name[2] != "D" else "#ff9a50")
    V_ = [((-5.6, 2.0, 1.2), (-11, 7, .9), 18), ((-12.6, 0, 1.15), (-3, 0, 1.1), 18), ((-9.2, -1.8, 1.15), (-12.6, -3.4, 1.1), 18), ((-2.6, .3, 1.15), (8, -.2, 1.3), 18), ((4.9, 3.15, 1.15), (-1, 3.2, 1.0), 20), ((7.4, -5.2, 1.2), (12, -8, .9), 18), ((-2.3, 6.4, .9), (-3.2, 7.7, .5), 20), ((.2, 5.3, .7), (-.4, 6.4, .6), 18)]
    for i in [int(c) for c in sys.argv[3]]: render(sys.argv[2] + f"{i}.png", *V_[i], size=(800, 450), world=(.003, .004, .008), exposure=.6)
if MODE == "bake": bakery.bake("stores", A, P, D, lights, int(sys.argv[2]), int(sys.argv[3]), ("hole_curtain", "chest", "door_stores_a", "door_stores_b", "door_dorm", "door_booth", "door_cage", "tip_rack"))
