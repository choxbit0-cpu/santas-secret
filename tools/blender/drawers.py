"""A small chest of drawers, one of its drawers, and the keys that turn up in them. usage: drawers.py [preview.png]
Front faces -y, the origin is on the floor under its middle. Drawers slide out along -y."""
import sys, math, numpy as np
from geo import *
pi = math.pi; W, D, H = .62, .42, .86; ZS = (.195, .425, .655); DH = .205; WD, DK = "#6b4630", "#4a2f20"
def part(n): g = Geo(); PARTS.append((n, g)); return g
PARTS = []; g = part("chest")
g.box((W + .05, D + .04, .034), (0, 0, H - .017), "timber", WD, .008); g.box((W, D - .02, .05), (0, .005, .065), "timber", DK, .006)
for s in (-1, 1):
    g.box((.028, D, H - .07), (s * (W / 2 - .014), 0, .05 + (H - .07) / 2), "timber", WD, .005)
    for y in (-1, 1): g.cyl(.024, .06, (s * (W / 2 - .05), y * (D / 2 - .05), .030), 10, "timber", DK, r2=.018)
g.box((W - .04, .014, H - .09), (0, D / 2 - .012, .05 + (H - .09) / 2), "timber", DK, .002)
for z in (*[z - DH / 2 - .012 for z in ZS], ZS[-1] + DH / 2 + .012): g.box((W - .05, D - .03, .016), (0, .004, z), "timber", DK, .003)
g = part("drawer"); w, d, t = W - .066, D - .05, .012; z0 = -DH / 2                    # origin: middle of its front face
g.box((w, .022, DH - .008), (0, .011, 0), "timber", "#7a5238", .006); g.box((w - .05, .006, DH - .062), (0, -.001, 0), "timber", "#5f3f2b", .003)
g.box((w - .03, d, .010), (0, d / 2 + .02, z0 + .018), "timber", "#8a6a4a", .002); g.box((w - .03, t, DH - .05), (0, d + .014, -.008), "timber", "#8a6a4a", .002)
for s in (-1, 1): g.box((t, d, DH - .05), (s * (w / 2 - .022), d / 2 + .02, -.008), "timber", "#8a6a4a", .002)
g.box((.075, .004, .040), (0, -.005, .004), "brass", "#7d6234", .002); g.tube([(math.cos(a) * .026, -.012 - .010 * math.sin(-a), .000 + math.sin(a) * .020) for a in np.linspace(pi, 2 * pi, 12)], .0034, 7, "brass", "#a07c3e")
g = part("doorkey"); g.cyl(.0052, .088, (0, 0, .046), 10, "brass", "#c89a40"); g.tube([(math.cos(a) * .019, 0, .106 + math.sin(a) * .017) for a in np.linspace(0, 2 * pi, 18, endpoint=False)], .0042, 7, "brass", "#c89a40", True); g.box((.022, .006, .012), (.013, 0, .010), "brass", "#c89a40", .001); g.box((.016, .006, .009), (.010, 0, .028), "brass", "#c89a40", .001)
g.tube([(0, 0, .122), (.012, -.004, .128), (.026, -.006, .112), (.032, -.006, .092)], .0011, 5, "felt", "#8a1c18"); g.box((.030, .003, .046), (.034, -.007, .068), "paint", "#f2e6c4", .002, Ry(.2))
glb = GLB(); [glb.mesh(n, q) for n, q in PARTS]; print("tris", [q.tris() for _, q in PARTS]); glb.save(os.path.join(ASSETS, "drawers.glb"))
if len(sys.argv) > 1:
    clear(); X = Geo(); add = lambda q, M: [X.at(M)] and [X.add(a[0], a[1], a[2], a[3], a[4][a[5] == i], m) for a in [q.arrays()] for i, m in enumerate(q.mats)] and X.stack.pop(); P = dict(PARTS)
    add(P["chest"], np.eye(4)); [add(P["drawer"], T(0, -D / 2 - o, z)) for z, o in zip(ZS, (0, .25, .02))]; add(P["doorkey"], T(0, -.35, .36) @ Rx(-pi / 2) @ S(1.6)); to_object(X)
    render(sys.argv[1], (.9, -1.5, 1.35), (0, -.1, .45), 50, (800, 800), [((-1, -1.6, 2.2), 30, "#ffd9b0", .5), ((1.6, -.4, 1.4), 12, "#7fa8ff", .5)], exposure=.4)
