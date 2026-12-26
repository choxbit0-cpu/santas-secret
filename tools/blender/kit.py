"""Building kit shared by new areas: walls with openings, frames, signs, shutters and collision, all written into one Area.
Blender axes: x east, y north, z up. Signs, panels and lockers are modelled facing south (-Y) and turned with FS, FN, FE, FW."""
import json, math, numpy as np
from geo import *
from toys import *
FB, FI, CREAM = "georgiab.ttf", "georgiai.ttf", "#e8dcc0"
FS, FN, FW, FE = np.eye(4), Rz(pi), Rz(-pi / 2), Rz(pi / 2)          # facing south, north, west, east

class Area:
    def __init__(s, name, **lay): s.name = name; s.A, s.P, s.D, s.COL = Geo(), Geo(), {}, []; s.LAY = dict(lamps=[], bulbs=[], beacons=[], windows=[], **lay)
    def solid(s, cx, cy, cz, sx, sy, sz, rz=0): s.COL.append([float(v) for v in (cx, cy, cz, sx, sy, sz, rz)])
    def dyn(s, n, pos=(0, 0, 0)):
        if n not in s.D: s.D[n] = (Geo(), pos)
        return s.D[n][0]
    def quad(s, o, u, v, n, mat, color="#ffffff", g=None):
        """Flat panel from corner o along u and v, textured in world scale."""
        g = g or s.A; o, u, v = (np.array(q, float) for q in (o, u, v)); lu, lv = np.linalg.norm(u), np.linalg.norm(v); t = TILE.get(mat, 1); a, b = o @ (u / lu) / t, o @ (v / lv) / t
        F = [(0, 1, 2), (0, 2, 3)] if np.cross(u, v) @ np.array(n, float) > 0 else [(0, 2, 1), (0, 3, 2)]
        g.add(np.array([o, o + u, o + u + v, o + v]), np.tile(np.array(n, float), (4, 1)), np.array([(a, b), (a + lu / t, b), (a + lu / t, b + lv / t), (a, b + lv / t)]), col(color), F, mat)
    def floor(s, x0, x1, y0, y1, mat="concrete", c="#ffffff", z=0, hole=None):
        """Horizontal floor, optionally with one rectangular hole (x0, x1, y0, y1)."""
        if not hole: s.quad((x0, y0, z), (x1 - x0, 0, 0), (0, y1 - y0, 0), (0, 0, 1), mat, c); return
        a, b, d, e = hole; [s.floor(*q, mat, c, z) for q in ((x0, x1, y0, d), (x0, x1, e, y1), (x0, a, d, e), (b, x1, d, e))]
    def walls(s, x0, x1, y0, y1, h, bands, holes={}, ceil=("concrete", "#6a625a")):
        """bands: [(z, material, colour), ...] from the floor up. holes: side -> [(centre, width, z0, z1)]. Openings that start at the floor are doorways."""
        s.quad((x0, y0, h), (x1 - x0, 0, 0), (0, y1 - y0, 0), (0, 0, -1), *ceil)
        for sd, (org, ax, n, a0, a1) in dict(S=((0, y0), 0, (0, 1, 0), x0, x1), N=((0, y1), 0, (0, -1, 0), x0, x1), W=((x0, 0), 1, (1, 0, 0), y0, y1), E=((x1, 0), 1, (-1, 0, 0), y0, y1)).items():
            hs = sorted(holes.get(sd, [])); xs = sorted({a0, a1, *[c + k * w / 2 for c, w, *_ in hs for k in (-1, 1)]}); z0 = 0
            for zt, m, c in bands:
                zt = min(zt, h); zs = sorted({z0, zt, *[z for q in hs for z in q[2:4] if z0 < z < zt]})
                for a, b in zip(xs, xs[1:]):
                    for za, zb in zip(zs, zs[1:]):
                        if any(abs((a + b) / 2 - q[0]) < q[1] / 2 and q[2] < (za + zb) / 2 < q[3] for q in hs): continue
                        p = [org[0], org[1], za]; p[ax] = a; u = [0, 0, 0]; u[ax] = b - a; s.quad(p, u, (0, 0, zb - za), n, m, c)
                z0 = zt
            th = .15; doors = [q for q in hs if q[2] < .3]; e = sorted([a0 - .2, a1 + .2] + [c + k * w / 2 for c, w, *_ in doors for k in (-1, 1)]); m_ = org[1 - ax] - n[1 - ax] * (th + .005)
            for a, b in zip(e[::2], e[1::2]): s.solid(*(((a + b) / 2, m_) if ax == 0 else (m_, (a + b) / 2)), 1.8, *((b - a, th * 2) if ax == 0 else (th * 2, b - a)), 3.6)
    def frame(s, cx, cy, w, h, ax, depth=.36, c="#ffffff", mat="iron", floor="concrete"):
        """Lining for a doorway through a thick wall, with the bit of floor inside it."""
        with s.A.at(T(cx, cy, 0) @ (Rz(pi / 2) if ax else np.eye(4))):
            [s.A.box((.12, depth, h + .06), (k * (w / 2 + .05), 0, h / 2), mat, c, .012) for k in (-1, 1)]; s.A.box((w + .30, depth + .03, .16), (0, 0, h + .08), mat, c, .015)
        d = depth / 2; s.floor(*((cx - d, cx + d, cy - w / 2, cy + w / 2) if ax else (cx - w / 2, cx + w / 2, cy - d, cy + d)), floor, "#c0b8b0", .001)
    def shutter(s, name, cx, cy, w, h, ax, label=None):
        """Slatted roller door that lifts straight up into the wall."""
        g = s.dyn("door_" + name, (cx, cy, 0)); n = int(h / .16)
        with g.at(Rz(pi / 2) if ax else np.eye(4)):
            [g.box((w, .035, h / n - .012), (0, 0, (i + .5) * h / n), "iron", "#b8b0a8", .012) for i in range(n)]; [g.box((.05, .05, h), (k * (w / 2 - .03), 0, h / 2), "iron", bevel=.008) for k in (-1, 1)]; g.box((w, .07, .10), (0, 0, .05), "paint", "#c8902c", .01)
            if label: [g.text(label, .13, .006, (0, k * .024, h * .60), "paint", CREAM, Rz(0 if k < 0 else pi), font=FB) for k in (-1, 1)]
        s.LAY.setdefault("doors", {})[name] = [cx, cy, w, ax]
    def sign(s, M, w, h, lines, bg="#7a1a16", fg="#f0e4c8", g=None):
        g = g or s.P
        with g.at(M): g.box((w, .025, h), (0, 0, 0), "paint", bg, .006); [g.text(t, z_, .006, (0, -.017, z), "paint", fg, font=FB) for t, z_, z in lines]
    def lamp(s, x, y, z, k, top, shade="#2f5a3a"):
        """Hanging enamel lamp on light bank k."""
        s.LAY["lamps"].append([x, y, z, k]); s.A.tube([(x, y, z + .18), (x, y, top)], .012, 6, "iron", "#606060"); s.A.lathe([(.03, .18), (.05, .14), (.07, .09), (.24, -.03), (.25, -.05), (.235, -.045), (.06, .06), (0, .07)], 24, (x, y, z), "paint", shade); s.dyn("bulbs" + k).ball(.055, (x, y, z - .01), 12, "bulb" + k, "#ffffff")
    def beacon(s, x, y, z):
        s.LAY["beacons"].append([x, y, z]); s.A.cyl(.075, .05, (x, y, z + .11), 14, "iron"); [s.A.tube([(x + math.cos(a) * .07, y + math.sin(a) * .07, z + .09), (x + math.cos(a) * .07, y + math.sin(a) * .07, z - .04), (x, y, z - .10)], .006, 5, "iron") for a in (0, 1.57, 3.14, 4.71)]; s.dyn("beacons").ball(.050, (x, y, z), 12, "beacon", "#ffffff", None, (1, 1, 1.3))
    def pipe(s, pts, R_=.055, m="iron", c="#ffffff"): s.A.tube(pts, R_, 10, m, c); [s.A.ball(R_ * 1.35, p, 10, m, c) for p in pts[1:-1]]
    def gauge(s, M, R_=.10, a=.6):
        """Brass dial, face south."""
        with s.P.at(M): s.P.cyl(R_, .05, (0, 0, 0), 22, "brass", "#a8803c", Rx(pi / 2)); s.P.cyl(R_ * .86, .008, (0, -.027, 0), 22, "paint", "#efe6d0", Rx(pi / 2)); [s.P.box((.004, .003, R_ * .16), (math.sin(q) * R_ * .7, -.033, math.cos(q) * R_ * .7), "paint", "#17110e", .001, Ry(q)) for q in np.linspace(-2.2, 2.2, 11)]; s.P.box((.006, .004, R_ * .75), (math.sin(a) * R_ * .28, -.036, math.cos(a) * R_ * .28), "paint", "#a8261f", .001, Ry(a))
    def save(s, extra=()):
        s.LAY["colliders"] = s.COL; json.dump(s.LAY, open(os.path.join(ASSETS, s.name + ".json"), "w"), separators=(",", ":")); print("arch tris", s.A.tris(), "props", s.P.tris(), "dyn", sum(g.tris() for g, _ in s.D.values()), "colliders", len(s.COL))
        glb = GLB(); [glb.mesh(n, g, pos) for n, (g, pos) in s.D.items()]; glb.save(os.path.join(ASSETS, s.name + "_dyn.glb"))

def gear(g, R_, n, c="#b88a40", mat="brass", w=.030, hub=True):
    """Toothed wheel in the XZ plane, axis along Y. R_ is the pitch radius."""
    ring = []; d = .0062 * (R_ * 2 / n / .01)
    for i in range(n):
        for q, r_ in ((-.30, R_ - d), (-.17, R_ + d), (.17, R_ + d), (.30, R_ - d)): a = 2 * pi * (i + q) / n; ring.append((math.cos(a) * r_, math.sin(a) * r_))
    rings = [ring]; hr = R_ * .26 + .006
    if R_ > .06:                                                                   # spoke windows
        for k in range(5): a0, a1 = 2 * pi * (k + .14) / 5, 2 * pi * (k + .86) / 5; o, i_ = R_ * .80, hr + .008; rings.append([(math.cos(a) * o, math.sin(a) * o) for a in np.linspace(a0, a1, 7)] + [(math.cos(a) * i_, math.sin(a) * i_) for a in np.linspace(a1 - .12, a0 + .12, 5)])
    g.poly(rings, w, (0, 0, 0), mat, c, None, .0025)
    if hub: g.cyl(hr, w * 1.7, (0, 0, 0), 18, mat, c, Rx(pi / 2), .003); g.cyl(.0145, w * 1.9, (0, 0, 0), 12, "black", "#0a0908", Rx(pi / 2), .001)
