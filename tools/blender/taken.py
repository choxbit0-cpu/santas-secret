"""What came back of Pip, and of the others. Starved, stretched, and finished off: the hands were wanted, so the arms end in what was
underneath. The smile is held up with hooks. usage: taken.py [preview prefix]   writes elf_taken.glb (skinned) and choir.glb (three still poses)"""
import sys
from dread import *
SK, SKD = ("#7f7c6e", "#bdb8a6"), "#3a2f2c"
BASE = dict(hips=(0, .01, .60), chest=(0, .015, .865), neck=(0, .012, .985), hc=(0, -.050, 1.185), SHL=(.108, .012, .950), ELL=(.150, .040, .665), WRL=(.158, -.010, .375), SHR=(-.108, .012, .950), ELR=(-.150, .040, .665), WRR=(-.158, -.010, .375), HPL=(.052, .010, .585), KNL=(.070, -.030, .315), ANL=(.062, .022, .060), HPR=(-.052, .010, .585), KNR=(-.058, -.034, .315), ANR=(-.074, .022, .060), roll=0., nod=0., yaw=0.)
def P3(j, k): return np.array(j[k], float)
def build(j, seed, tris, skin=None, lite=False):
    G = Geo(); r = np.random.default_rng(seed); J = lambda k: P3(j, k); kw = lambda *b: dict() if skin is None else dict(zip("JW", skin(*b)))
    def put(g2, bone, M=np.eye(4)):
        a = g2.arrays()
        with G.at(M): [G.add(a[0], a[1], a[2], a[3], a[4][a[5] == i], m, *(rigid(len(a[0]), bone) if skin else ())) for i, m in enumerate(g2.mats)]
    pts = np.stack([J(k) for k in j if isinstance(j[k], tuple)]); lo, hi = pts.min(0) - .13, pts.max(0) + .13; lo[2] = min(lo[2], -.01); hi[2] = J("neck")[2] + .12
    f = Field(tuple(lo), tuple(hi), .0062 if lite else .0050, seed); X, Y, Z = f.X, f.Y, f.Z; n1, n2 = f.noise(.07, 2), f.noise(.018, 2); hp, ch, nk = J("hips"), J("chest"), J("neck"); up = norm(ch - hp); L = lambda a, b, t: a + (b - a) * t
    # ribs like a boat somebody left out; no belly at all
    fwd = norm(np.cross(np.array([1., 0, 0]), up)); R_ = np.stack([[1, 0, 0], -fwd * -1, up], 1); q = (np.stack([X, Y, Z], -1) - ch) @ np.stack([[1, 0, 0], fwd, up], 1); qx, qy, qz = q[..., 0], q[..., 1], q[..., 2]
    cage = (np.sqrt((qx / .084) ** 2 + (qy / .064) ** 2 + ((qz + .005) / .118) ** 2 + 1e-9) - 1) * .060; cage = np.maximum(cage, -(qz + .098) * .7); rib = np.sin((qz + np.abs(qx) * .55 - qy * .25) * 2 * math.pi / .0300); cage = cage - .0050 * rib * ss(.075, .035, qz) * ss(-.110, -.075, qz)
    d = smin(cage, f.cap(ch - up * .06 + [0, .022, 0], hp, .024, .030), .030); d = smin(d, f.ell(tuple(hp), (.066, .042, .038)), .025)
    for k in range(9): c = L(hp, nk, k / 8.5) + [0, .045 + .028 * math.sin(k / 8.5 * 3), 0]; d = smin(d, f.ell(tuple(c), (.010, .012, .0095)), .010)                      # every knob of the spine
    for s in (1, -1): n = "L" if s > 0 else "R"; d = smin(d, f.cap(nk + [s * .012, -.030, -.012], J("SH" + n) + [0, -.012, .010], .0090, .0085), .012); d = smin(d, f.ell(tuple(hp + [s * .056, -.020, .022]), (.016, .018, .022)), .015)
    slit = f.ell(tuple(L(hp, ch, .40) + [0, -.034, 0]), (.021, .046, .092)); d = smax(d, -slit, .008); cav = f.ell(tuple(ch + [0, -.010, -.050]), (.050, .042, .070)); d = np.maximum(d, -np.maximum(cav, qy + .0))
    for n in "LR":
        a, b, c = J("SH" + n), J("EL" + n), J("WR" + n); d = smin(d, f.cap(a, b, .0190, .0125), .020); d = smin(d, f.ell(tuple(b), (.0175, .0190, .0190)), .010); w = f.cap(b, c, .0140, .0125) + .004 * n2; d = smin(d, w, .008)
        a, b, c = J("HP" + n), J("KN" + n), J("AN" + n); d = smin(d, f.cap(a, b, .0290, .0175), .022); d = smin(d, f.ell(tuple(b), (.0245, .0255, .0260)), .012); d = smin(d, f.cap(b, c, .0185, .0130), .010); s = 1 if n == "L" else -1
        d = smin(d, f.cap(c + [0, .012, -.020], c + [s * .008, -.060, -.045], .0165, .0135), .012)
        for t in range(4): d = smin(d, f.cap(c + [s * .008 + (t - 1.5) * .0105, -.062, -.046], c + [s * .010 + (t - 1.5) * .0135, -.094 + abs(t - 1) * .005, -.052], .0068, .0052), .005)
    head = T(*J("hc")) @ Rz(j["yaw"]) @ Ry(j["roll"]) @ Rx(j["nod"]) @ S(1.30); nb = (head @ np.array([0, .028, -.075, 1]))[:3]; d = smin(d, f.cap(nk + [0, 0, -.02], nb, .0175, .0165), .016); [d := smin(d, f.cap(nk + [s * .022, -.020, -.010], nb + [s * .016, -.020, 0], .0048, .0050), .008) for s in (1, -1)]
    d = d + n1 * .0022 + n2 * .0010; V, N, F = f.mesh(d, tris); s1, s2 = f.sample(n1, V), f.sample(n2, V); C = lerp(col(SK[0]), col(SK[1]), ss(-.7, .7, s1 + .3 * s2)); ve = ss(.90, .985, 1 - np.abs(f.sample(f.noise(.040, 2), V))); C = lerp(C, col("#4c4658"), ve * .45)
    C = lerp(C, col("#160505"), ss(.012, -.004, np.minimum(f.sample(slit, V), f.sample(cav, V) + .006))); C = lerp(C, col("#3a0d0a"), ss(.040, .010, f.sample(slit, V)) * ss(-.4, .5, s2) * .85); dn = np.min([np.linalg.norm(V - J("WR" + n), axis=1) for n in "LR"], 0); C = lerp(C, col("#300806"), ss(.150, .030, dn + .03 * s1) * .92); kn = np.min([np.linalg.norm(V - J(k), axis=1) for k in ("KNL", "KNR", "ELL", "ELR")], 0); C = lerp(C, col("#54302a"), ss(.040, .018, kn) * .6); C = lerp(C, col("#14100d"), ss(.12, .0, V[:, 2]) * .75)
    C = C * (f.cavity(d, V, N, .010) ** 1.6)[:, None]; G.add(V, N, cubeuv(V, N, TILE["skin"]), C, F, "skin", *(skin(V) if skin else ()))
    # what is left of the uniform
    rad = np.sqrt((X - hp[0]) ** 2 + ((Y - hp[1]) / .82) ** 2); th = np.arctan2(X - hp[0], -(Y - hp[1])); zz = Z - hp[2]; tear = f.noise(.09, 3); sh = np.abs(rad - (.064 + .055 * ss(.03, -.20, zz)) - .008 * np.sin(th * 7 + n1 * 3) * ss(.0, -.1, zz)) - .0042; hem = -.155 + .085 * tear + .040 * np.sin(th * 5); sh = np.maximum(np.maximum(sh * .9, zz - .045), hem - zz); sh = np.maximum(sh, (tear - .75) * .04); sh = np.minimum(sh, np.maximum(np.maximum(np.abs(d - .0065) - .0040, np.minimum.reduce([f.cap(J('HP' + n), L(J('HP' + n), J('KN' + n), .55), .046) for n in 'LR']) + .030 * tear), Z - hp[2] - .060))        # breeches first, then what hangs off them
    sq = (np.stack([X, Y, Z], -1) - ch); band = np.abs(sq[..., 0] * .75 + (qz + .01) * .66) - .024 - .010 * tear; st = np.maximum(np.abs(cage - .0065) - .0038, band); st = np.maximum(st, qz - .105); sh = np.minimum(sh, st)
    V, N, F = f.mesh(sh, int(tris * .32)); C = lerp(col("#141d18"), col("#2c3a2c"), ss(-.5, .8, f.sample(n1, V))); C = lerp(C, col("#1a0706"), ss(.0, .7, f.sample(tear, V)) * .8) * f.cavity(sh, V, N, .010)[:, None]; G.add(V, N, cubeuv(V, N, TILE["felt"] * .7), C, F, "felt", *(skin(V, True) if skin else ()))
    for k in range(6):                                                                                      # closed again, by somebody in a hurry
        c = L(hp, ch, .06 + k * .135) + [0, -.040 - .012 * math.sin(k / 5 * 3), 0]; g2 = Geo(); g2.tube([c + [-.026, .012, r.uniform(-.006, .006)], c + [-.010, -.004, 0], c + [.010, -.004, .003], c + [.026, .012, r.uniform(-.006, .008)]], .0020, 5, "leather", "#0c0908"); put(g2, "spine" if k < 4 else "chest")
    for n in "LR":                                                                                          # two bones, whittled to points, and the wire that keeps them there
        b, c = J("EL" + n), J("WR" + n); ax = norm(c - b); u = norm(np.cross(ax, [0, 1, .2])); v = np.cross(ax, u); g2 = Geo()
        for s, ln in ((1, .175), (-1, .135)): a0 = c - ax * .035 + u * s * .0062; t = np.linspace(0, 1, 9); g2.tube([a0 + ax * ln * x + u * s * .010 * x + v * .010 * math.sin(x * 2.4) for x in t], .0078 * (1 - t ** 2.2) + .0007, 9, "teeth", "#a89a7c", cols=["#6a1a12", "#5a1410", "#8a4a38", "#d8ccb0", "#e8e0c8", "#d8ccb0", "#b0906c", "#6a2018", "#3a0a08"])
        g2.tube([c - ax * (.030 - .0011 * k) + (u * math.cos(k * .9) + v * math.sin(k * .9)) * .0150 for k in range(30)], .0013, 5, "steel", "#6a6660"); [g2.tube([c + u * x, c + u * x * 1.2 + np.array([0, 0, -.03 - k * .012]), c + u * x * 1.1 + np.array([0, 0, -.07 - k * .02])], [.0030, .0016, .0026], 5, "wet", "#2a0505") for k, x in enumerate((-.012, .004, .013))]; put(g2, "fore" + n)
    # the head: too heavy for the neck, and delighted
    f = Field((-.185, -.150, -.225), (.185, .130, .145), .0034 if lite else .0026, seed + 7); AX = np.abs(f.X); K = dict(gape=.058, wide=.047, thin=.96, nose=.30, eye=(.034, .008), er=(.0245, .0250), grin=1.15, long=.010); h, m, sk, n = skull(f, **K)
    ear = smin(f.cap((.066, .012, -.004), (.112, .026, .026), .0165, .0120, AX), f.cap((.112, .026, .026), (.166, .044, .066), .0120, .0022, AX), .006); ear = np.maximum(ear, np.abs(f.Y - .010 - (AX - .066) * .34) - .0060); ear = np.maximum(ear, -(f.cap((.082, .008, .006), (.134, .024, .042), .0085, .0040, AX))); ear = np.maximum(ear, -(np.hypot(f.X - .134, f.Z - .054) - .0110)); h = smin(h, ear, .009); cut = np.abs(f.Z - .064 - .10 * f.Y + .002 * np.sin(f.X * 160)) - .0011; h = smax(h, -np.maximum(cut, -(h + .004)), .0015)
    V, N, F = f.mesh(h, int(tris * 1.1)); C = paint(f, h, V, N, m, sk, n, SK, 1., "#1a0c10", "#4a4658", .35); q = np.abs(V[:, 2] - .064 - .10 * V[:, 1]); C = lerp(C, col("#2a0706"), ss(.010, .001, q) * .85); [C := lerp(C, col("#1c0404"), np.exp(-((V[:, 0] - sx * (.034 + .005 * np.sin(V[:, 2] * 80))) / (.0060 + .002 * np.sin(V[:, 2] * 130))) ** 2) * ss(-.010, -.024, V[:, 2]) * ss(-.190, -.11, V[:, 2]) * (V[:, 1] < -.02) * .92) for sx in (-1, 1)]
    with G.at(head): G.add(V, N, cubeuv(V, N, TILE["skin"]), C, F, "skin", *(rigid(len(V), "head") if skin else ()))
    g2 = Geo(); g2.ball(.034, (0, -.018, -.080), 12, "black", "#010000", None, (1.1, .5, 1.3), 0); teeth(g2, .040, -.0560, -.1235, r, 1.15, 11 if lite else 14, 1.25, gap=.12, tone=("#94835e", "#6a5838", "#b0a27c"))
    for s in (1, -1):                                                                                        # a hook in each corner, a line back over the ear
        c = np.array([s * .050, -.0700, -.052]); g2.tube([c + [s * .014, .010, .014], c + [s * .006, -.004, .006], c + [-s * .002, -.010, -.004], c + [-s * .008, -.004, -.006], c + [-s * .007, .004, .001]], [.0015, .0015, .0015, .0014, .0005], 6, "steel", "#a0a0a4"); g2.tube([c + [s * .014, .010, .014], [s * .083, -.020, .002], [s * .078, .030, .040], [s * .030, .092, .030], [0, .100, .022]], .0009, 4, "leather", "#c8c0a8")
    for k in range(13): a = k / 13 * 2 * math.pi + r.uniform(-.1, .1); w = np.array([math.sin(a) * .0645, .018 - math.cos(a) * .0860, 0]); w[2] = .064 + .10 * w[1]; o = norm(w - [0, .018, w[2]]); g2.tube([w + o * .001 + [0, 0, -.009], w + o * .0050, w + o * .001 + [0, 0, .009]], .0013, 5, "leather", "#0c0908")
    g2.ball(.0170, (.034, -.062, .008), 14, "wet", "#040303", None, (1, 1, 1), 0)
    with g2.at(T(-.034, -.0790, .008), Rx(math.pi / 2), Rz(.4)): g2.lathe([(0, .0012), (.0165, .0012), (.0185, .0030), (.0205, .0020), (.0205, -.002), (0, -.002)], 18, (0, 0, 0), "paint", "#0a0908"); [g2.tube([(a, b, .0022), (0, 0, .0052), (-a, -b, .0022)], .0011, 5, "leather", "#7a2018") for a, b in ((.006, .006), (.006, -.006))]
    put(g2, "head", head)
    if skin: g3 = Geo(); g3.ball(.0026, (.034, -.0782, .010), 8, "glow", "#d8e0f0"); put(g3, "head", head)
    n_ = 60 if lite else 170; a = r.uniform(-.30, math.pi + .30, n_); z = r.uniform(-.005, .080, n_); w_ = np.sqrt(np.maximum(1 - ((z - .03) / .090) ** 2, .08)); P = np.stack([np.cos(a) * .064 * w_, .018 + np.sin(a) * .088 * w_, z], 1); Q = norm((P - [0, .018, .02]) * [1, 1, .6]); t = np.linspace(0, 1, 6); Ln = r.uniform(.10, .30, n_); cl = np.round(a * 5) * 2.1
    path = P[:, None] + Q[:, None] * (np.sin(np.minimum(t * 2.6, 1.57)) * .011)[None, :, None] + np.stack([.010 * t * np.sin(t * 5 + cl[:, None]), .008 * t * np.sin(t * 4 + cl[:, None] * 2), -Ln[:, None] * t ** 1.1], -1)
    with G.at(head): strands(G, P, None, Q, Ln, r.uniform(.006, .012, n_) * (1.8 if lite else 1), 5, 0, 0, "#0c0a09", "#38332a", .3, soft=.5, path=path, long=True, **(dict(skin=lambda P: rigid(len(P), "head")) if skin else {}))
    return G
# bones: the same names as every other elf, so the same code can stand him up ------------------------------------------------
j = BASE; B = [("hips", None, j["hips"]), ("spine", "hips", (0, .02, .70)), ("chest", "spine", (0, .02, .80)), ("neck", "chest", (0, .012, .985)), ("head", "neck", (0, -.010, 1.085))]
for n in "LR": s = 1 if n == "L" else -1; B += [("clav" + n, "chest", (s * .02, .005, .955)), ("arm" + n, "clav" + n, j["SH" + n]), ("fore" + n, "arm" + n, j["EL" + n]), ("hand" + n, "fore" + n, j["WR" + n]), ("thigh" + n, "hips", j["HP" + n]), ("shin" + n, "thigh" + n, j["KN" + n]), ("foot" + n, "shin" + n, j["AN" + n])]
BI = {b[0]: i for i, b in enumerate(B)}; BP = {b[0]: np.array(b[2], float) for b in B}; END = dict(hips=(0, .02, .66), spine=(0, .02, .78), chest=(0, .015, .95), neck=(0, -.01, 1.09), head=(0, -.05, 1.25))
for n in "LR": s = 1 if n == "L" else -1; END.update({"clav" + n: j["SH" + n], "arm" + n: j["EL" + n], "fore" + n: j["WR" + n], "hand" + n: tuple(np.array(j["WR" + n]) + [0, -.01, -.12]), "thigh" + n: j["KN" + n], "shin" + n: j["AN" + n], "foot" + n: tuple(np.array(j["AN" + n]) + [0, -.09, -.05])})
RAD = dict(hips=.045, spine=.030, chest=.070, neck=.018, clav=.012, arm=.016, fore=.014, hand=.004, thigh=.024, shin=.018, foot=.014)
def rigid(n, b): Q = np.zeros((n, 4), int); Q[:, 0] = BI[b]; return Q, np.tile([1., 0, 0, 0], (n, 1))
def seg(P, a, b): ba = b - a; t = np.clip((P - a) @ ba / (ba @ ba + 1e-9), 0, 1); return np.linalg.norm(P - a - t[:, None] * ba, axis=1)
def wts(P, cloth=False):
    names = [b for b in BP if b != "head" and not (cloth and b[:3] in ("arm", "for", "han", "foo", "shi"))]; w = np.stack([(np.maximum(seg(P, BP[b], np.array(END[b], float)) - RAD[b.rstrip("LR") if b[-1] in "LR" and b not in RAD else b], 0) + .004) ** -4. * (1 if b[-1] not in "LR" or b in RAD else ss(-.012, .012, P[:, 0] * (1 if b[-1] == "L" else -1))) for b in names], 1)
    i = np.argsort(-w, 1)[:, :4]; W = np.take_along_axis(w, i, 1); return np.array([BI[b] for b in names])[i], W / W.sum(1, keepdims=True)
WHAT = sys.argv[1] if len(sys.argv) > 1 else "all"; OUT = []
if WHAT in ("all", "taken"): G1 = build(BASE, 2, 9000, wts); print("taken tris", G1.tris()); glb = GLB(); sk = glb.skeleton(B); glb.mesh("elf_taken", G1, skin=sk); glb.save(os.path.join(ASSETS, "elf_taken.glb")); OUT.append(G1)
if WHAT in ("all", "choir"):
    P1 = {**BASE, "roll": .75, "nod": .10, "hc": (.045, -.060, 1.165), "ELL": (.160, .030, .660), "WRL": (.180, -.030, .375)}                                              # listening
    P2 = {**BASE, "roll": -.22, "nod": -.18, "hc": (0, -.080, 1.185), "ELL": (.150, -.170, .800), "WRL": (.085, -.420, .860), "ELR": (-.165, -.150, .760), "WRR": (-.095, -.400, .770), "KNR": (-.062, -.070, .330), "chest": (0, -.010, .860), "neck": (0, -.022, .978), "SHL": (.108, -.020, .945), "SHR": (-.108, -.020, .945)}   # reaching
    P3_ = {**BASE, "hips": (0, .09, .255), "chest": (0, .000, .475), "neck": (0, -.050, .585), "hc": (-.01, -.140, .760), "roll": .30, "nod": -.38, "SHL": (.108, -.030, .555), "SHR": (-.108, -.030, .555), "ELL": (.200, -.010, .310), "WRL": (.150, -.215, .150), "ELR": (-.200, -.010, .310), "WRR": (-.150, -.200, .150), "HPL": (.052, .080, .245), "KNL": (.150, -.090, .420), "ANL": (.085, .010, .060), "HPR": (-.052, .080, .245), "KNR": (-.150, -.090, .420), "ANR": (-.085, .010, .060)}   # folded up small, looking up
    glb = GLB()
    for k, p in enumerate((P1, P2, P3_)): g = build(p, 3 + k, 2100, None, True); print("choir", k, g.tris()); glb.mesh(f"choir{k}", g); OUT.append(g)
    glb.save(os.path.join(ASSETS, "choir.glb"))
if len(sys.argv) > 2:
    clear(); W_ = (.004, .005, .008); LI = [((-.6, -2.0, 1.5), 28, "#ffedd0", .15), ((1.4, .9, 1.5), 16, "#7fa8ff", .4)]
    for i, g in enumerate(OUT): o = to_object(g, "o%d" % i); o.location = ((i - (len(OUT) - 1) / 2) * .62, 0, 0)
    w = len(OUT); render(sys.argv[2] + "a.png", (.25, -3.2, 1.0), (0, 0, .66), 50 if w == 1 else 40, (620, 900) if w == 1 else (1100, 800), LI, W_, exposure=.5)
    if w == 1: render(sys.argv[2] + "b.png", (.18, -1.0, 1.18), (0, 0, 1.15), 55, (700, 760), [((-.4, -1.3, 1.5), 9, "#ffedd0", .1), ((.8, .3, 1.5), 6, "#7fa8ff", .3)], W_, exposure=.5)
