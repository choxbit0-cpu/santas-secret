"""The sack, and who is in it. usage: sack.py [preview.png]. Origin on the floor; the mouth leans towards -y (the viewer)."""
import sys, os, math, numpy as np
from geo import *
from santa_util import ss, lerp, surf
pi = math.pi; g = Geo(); r = np.random.default_rng(8)
f = Field((-.62, -.56, -.02), (.62, .56, 1.34), .0120, 3); X, Y, Z = f.X, f.Y, f.Z; n1, n2 = f.noise(.22, 3), f.noise(.06, 2); th = np.arctan2(X, -Y)
h = smin(f.ell((0, .02, .40), (.50, .43, .44)), f.cap((0, .0, .60), (0, -.05, 1.02), .33, .235), .22)
for x, y, z, q in ((.30, -.26, .46, .15), (-.33, -.18, .34, .17), (-.08, -.33, .62, .13), (.22, -.20, .78, .11), (.05, -.36, .24, .14)): h = smin(h, f.ell((x, y, z), (q, q, q * 1.05)), .13)            # knees, elbows, a head
fold = np.sin(th * 9 + n1 * 2.4 + Z * 2) * ss(.35, 1.05, Z) * .022 + np.sin(th * 17 + n1 * 3) * ss(.70, 1.05, Z) * .010; h = h + fold + n1 * .012 + n2 * .004
h = np.maximum(h, .008 - Z); mouth = f.cap((0, -.03, .86), (0, -.075, 1.40), .175, .235); h = smax(h, -mouth, .018); h = np.maximum(h, Z - 1.06 - .03 * np.sin(th * 5 + 1) - .02 * n1)
V, N, F = f.mesh(h, 9000); s1, s2 = f.sample(n1, V), f.sample(n2, V); C = lerp(col("#5c3f2a"), col("#a07a55"), ss(-.6, .8, s1 + .3 * s2)); C = lerp(C, col("#1a0d08"), ss(.0, .05, -f.sample(mouth, V) + .012) * ss(1.06, .90, V[:, 2])); C = lerp(C, col("#2a1a12"), ss(.22, .0, V[:, 2]) * .75)
for x, y, z, q in ((.30, -.40, .40, .12), (-.12, -.42, .56, .10), (-.36, -.30, .22, .13)): C = lerp(C, col("#4a0c09"), np.clip(1.25 - np.linalg.norm((V - [x, y, z]) * [1, 1, .55], axis=1) / q + .35 * s2, 0, 1) * .9)                                     # it has soaked through in places
g.add(V, N, cubeuv(V, N, .30), C * f.cavity(h, V, N, .03)[:, None], F, "felt")
a = np.linspace(0, 2 * pi, 40, endpoint=False); g.tube([(math.cos(q) * .262, -.052 + math.sin(q) * .255, .955 + .012 * math.sin(q * 3)) for q in a], .0115, 6, "pine", "#8a7040", True); g.tube([(.02, -.31, .955), (.05, -.345, .86), (.03, -.36, .74)], .009, 6, "pine", "#8a7040"); g.tube([(-.02, -.31, .955), (-.07, -.35, .88), (-.08, -.375, .80)], .009, 6, "pine", "#8a7040")
SK, GR, RD = "#c9a184", "#23482c", "#7a1a16"
def limb(P, R, mat, c, n=9): g.tube(P, R, n, mat, c)
def hand(p, d, c=SK, s=1.):                                                                             # a small mitten of a hand with separate fingers, open
    p, d = np.array(p, float), norm(np.array(d, float)); u = norm(np.cross(d, [0, 1, .2])); w = np.cross(d, u); g.ball(.026 * s, tuple(p + d * .018), 10, "skin", c, None, (1, .75, 1.1))
    for k in range(4): b = p + d * .036 * s + u * (k - 1.5) * .013 * s; q = norm(d + u * (k - 1.5) * .22 + w * r.uniform(-.5, .1)); limb([b, b + q * .022 * s, b + q * .040 * s + w * -.012], [.0068 * s, .0060 * s, .0048 * s], "skin", c, 6)
    b = p + d * .012 + u * .024 * s; limb([b, b + (u + d) * .015 * s, b + (u * .6 + d * 1.5) * .020 * s], [.0072 * s, .0062 * s, .0052 * s], "skin", c, 6)
# two pairs of legs, boots up; the striped kind
def leg(x, y, lean, turn, c):
    P = [(x, y, .92), (x + lean * .10, y - .03, 1.12), (x + lean * .22, y - .10, 1.30)]; m = 7; T_ = np.linspace(0, 1, m + 1); Q = [np.array(P[0]) * (1 - t) ** 2 + 2 * np.array(P[1]) * t * (1 - t) + np.array(P[2]) * t * t for t in T_]
    for k in range(m): limb([Q[k], Q[k + 1]], [.041 - .001 * k, .040 - .001 * k], "felt", "#d8d0c0" if k % 2 else c, 10)
    e = Q[-1]; fw = np.array([math.sin(turn), -math.cos(turn), .35]); fw /= np.linalg.norm(fw); limb([e - [0, 0, .03], e + [0, 0, .035], e + fw * .06 + [0, 0, .055], e + fw * .13 + [0, 0, .060], e + fw * .175 + [0, 0, .095]], [.047, .052, .046, .032, .008], "leather", "#3a2415", 10); g.ball(.014, tuple(e + fw * .180 + np.array([0, 0, .102])), 8, "brass", "#b08a3a")
leg(-.11, .06, -.55, .5, RD); leg(-.02, .08, -.10, -.2, RD); leg(.13, .05, .75, -.9, GR)
# an arm hanging over the edge, and one still reaching
limb([(.15, -.16, .93), (.225, -.27, 1.05), (.275, -.345, .97), (.285, -.365, .80)], [.036, .036, .033, .029], "felt", GR); limb([(.285, -.365, .815), (.285, -.367, .775)], [.036, .036], "felt", "#d8d0c0"); hand((.285, -.367, .770), (.02, -.05, -1))
limb([(-.13, -.12, .92), (-.19, -.17, 1.12), (-.16, -.25, 1.30)], [.036, .033, .028], "felt", RD); limb([(-.163, -.243, 1.285), (-.158, -.256, 1.325)], [.035, .035], "felt", "#d8d0c0"); hand((-.157, -.258, 1.33), (.05, -.30, 1), s=1.1)
# and one looking out, chin on the hem, hat over one eye
hc = np.array([.015, -.215, 1.075]); f = Field((-.12, -.13, -.12), (.12, .12, .13), .0040, 9); AX = np.abs(f.X); k = smin(f.ell((0, 0, .015), (.080, .078, .088)), f.ell((0, -.030, -.045), (.052, .050, .040)), .04); k = smin(k, f.ell((0, -.082, -.012), (.013, .018, .012)), .012); k = smin(k, f.cap((.070, .0, .0), (.150, .030, .030), .017, .004, AX), .015); k = smax(k, -f.ell((.030, -.082, .012), (.017, .022, .019), None, AX), .008); k = smax(k, -f.ell((0, -.085, -.052), (.022, .030, .016)), .004); nn = f.noise(.03, 2); k = k + nn * .0014
V, N, F = f.mesh(k, 3400); s1 = f.sample(nn, V); C = lerp(col("#a88a76"), col("#d8bda6"), ss(-.6, .7, s1)); ey = np.exp(-(((np.abs(V[:, 0]) - .030) / .021) ** 2 + ((V[:, 2] - .010) / .023) ** 2) ** 1.4) * (V[:, 1] < -.03); C = lerp(C, col("#2a1614"), ey * .9); mo = np.exp(-(((V[:, 0]) / .024) ** 2 + ((V[:, 2] + .052) / .017) ** 2) ** 2) * (V[:, 1] < -.03); C = lerp(C, col("#120505"), mo)
M = T(*hc) @ Rx(.10) @ Ry(.16)
with g.at(M):
    g.add(V, N, cubeuv(V, N, .2), C, F, "skin"); [g.ball(.0150, (s * .030, -.060, .012), 12, "wet", "#e8e2d6", None, (1, 1, 1), 0) for s in (-1, 1)]; [g.ball(.0062, (s * .030 - .002, -.0715, .014), 8, "black", "#050505", None, (1, .6, 1), 0) for s in (-1, 1)]
    for x in (-.012, 0, .012): g.tube([(x, -.086, -.037), (x + .002, -.090, -.052), (x - .001, -.086, -.067)], .0013, 5, "black", "#0a0505")                          # somebody has been economical with the thread
    g.lathe([(.086, 0), (.080, .040), (.055, .100), (.026, .160), (.005, .200)], 18, (0, .010, .050), "felt", GR, Rx(-.35) @ Ry(.20)); g.lathe([(.082, -.012), (.094, .0), (.094, .020), (.082, .032)], 18, (0, .008, .046), "felt", "#d8d0c0", Rx(-.35) @ Ry(.20)); g.ball(.018, (.045, .085, .235), 8, "brass", "#b08a3a")
print("tris", g.tris()); glb = GLB(); glb.mesh("sack", g); glb.save(os.path.join(ASSETS, "sack.glb"))
if len(sys.argv) > 1: clear(); to_object(g); render(sys.argv[1], (.7, -2.5, 1.35), (0, 0, .74), 50, (800, 900), [((-1.2, -1.8, 2.4), 60, "#ffd9b0", .5), ((1.8, -.4, 1.6), 24, "#7fa8ff", .5)], exposure=.4)
