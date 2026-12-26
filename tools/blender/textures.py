"""Seamless PBR texture sets, generated with periodic spectral noise.
Each set: <name>_c (colour), <name>_n (OpenGL normal), <name>_r (roughness)."""
import bpy, os, sys
import numpy as np
OUT = os.path.join(os.environ["SS_ROOT"], "public", "assets", "tex"); os.makedirs(OUT, exist_ok=True)
N = 1024
V, U = np.meshgrid(np.arange(N) / N, np.arange(N) / N, indexing="ij")

def rng(s): return np.random.default_rng(s)
def noise(seed, beta=2.0, su=1.0, sv=1.0, lo=1.0, hi=512.0):
    """Periodic noise, spectrum ~ f^-beta/2. su/sv > 1 stretch features along u/v."""
    f = np.fft.fftfreq(N, 1 / N)
    fv, fu = np.meshgrid(f * sv, f * su, indexing="ij")
    r = np.hypot(fu, fv)
    amp = np.where((r >= lo) & (r <= hi), np.maximum(r, 1e-6) ** (-beta / 2), 0)
    x = np.fft.ifft2(np.fft.fft2(rng(seed).standard_normal((N, N))) * amp).real
    return (x - x.mean()) / (x.std() + 1e-9)
def n01(x, k=2.2): return np.clip(x / (2 * k) + .5, 0, 1)
def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t):
    t = np.asarray(t)[..., None] if np.ndim(t) == 2 else t
    return np.asarray(a) * (1 - t) + np.asarray(b) * t
def warp(img, du, dv):
    iu = ((U + du) * N).astype(int) % N; iv = ((V + dv) * N).astype(int) % N
    return img[iv, iu]
def srgb(*c): return np.array(c, float) / 255
def save(name, rgb, size=N, q=88):
    a = np.clip(rgb, 0, 1)
    if a.ndim == 2: a = np.repeat(a[..., None], 3, 2)
    if size != N:
        k = N // size; a = a.reshape(size, k, size, k, 3).mean((1, 3))
    im = bpy.data.images.new(name, size, size, alpha=False)
    buf = np.ones((size, size, 4), np.float32); buf[..., :3] = a
    im.pixels.foreach_set(buf.ravel()); im.file_format = "WEBP"
    im.save(filepath=os.path.join(OUT, name + ".webp"), quality=q)
    bpy.data.images.remove(im)
def out(name, col, h, rough, depth):
    """h is height in metres-ish units scaled by depth (slope strength)."""
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * depth; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * depth
    n = np.stack([-dx, -dy, np.ones_like(dx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    save(name + "_c", col); save(name + "_n", n * .5 + .5, q=90); save(name + "_r", rough, 512, 80)
    print(name, "colour mean", col.mean((0, 1)).round(2), "rough", float(np.mean(rough)).__round__(2))

def grain(seed, rings=26):
    """Long-grain timber along u. Returns 0..1 darkness and a fine fibre height."""
    w = noise(seed, 3, 6, 1, 1, 24) * .018
    base = noise(seed + 1, 2.4, 9, 1, 1, 60)
    band = np.sin((V + w) * 2 * np.pi * rings + base * 1.7)
    fibre = noise(seed + 2, 1.0, 40, 1, 20, 512)
    return np.clip(.5 + .28 * band + .16 * fibre, 0, 1), fibre

def floor():
    rows, k = 8, 2
    row = np.floor(V * rows).astype(int); r = rng(4)
    off = r.random(rows)[row]; uu = (U + off) * k; brd = np.floor(uu).astype(int) % k
    bid = row * k + brd; fu = uu % 1; fv = V * rows % 1
    g, f = grain(10, 40); g2 = warp(g, r.random(64)[bid], (r.integers(0, 40, 64) / 40)[bid]); f2 = warp(f, r.random(64)[bid], 0 * V)
    tone = r.uniform(-.11, .11, 64)[bid]
    ev = np.minimum(fv, 1 - fv) / rows; eu = np.minimum(fu, 1 - fu) / k
    gap = 1 - ss(.0012, .0042, np.minimum(ev, eu)); edge = 1 - ss(.003, .016, np.minimum(ev, eu))
    c = mix(srgb(142, 98, 60), srgb(74, 45, 26), g2 * .85) * (1 + tone[..., None] * 1.6)
    wear = ss(.45, .85, n01(noise(20, 2.6, 2, 1, 1, 40))) ; dirt = ss(.5, .9, n01(noise(21, 2.2)))
    c = mix(c, srgb(168, 132, 92), wear * .32); c = mix(c, srgb(38, 27, 20), dirt * .42 + edge * .35)
    scr = ss(2.6, 3.4, np.abs(noise(23, .6, 14, 1, 30, 400))) ; c = mix(c, srgb(186, 152, 112), scr * .5)
    nail = np.zeros((N, N))
    for s in (.018, .982):
        for t in (.25, .75): nail = np.maximum(nail, 1 - ss(.0022, .0034, np.hypot((fu - s) / k, (fv - t) / rows)))
    c = mix(c, srgb(40, 36, 34), nail * .9); c = mix(c, srgb(16, 11, 8), gap)
    h = f2 * .10 + g2 * .25 - gap * 2.6 - edge * .5 - nail * .8 - scr * .3
    out("floor", c, h, .52 + .16 * n01(noise(22, 2)) - wear * .14 + dirt * .18 + gap * .2, .9)

def timber(name, a, b, seed, rings, dep, dirtk, rough):
    g, f = grain(seed, rings); c = mix(a, b, g * .9)
    d = ss(.5, .9, n01(noise(seed + 5, 2.4))); c = mix(c, b * .45, d * dirtk)
    crack = ss(2.5, 3.6, noise(seed + 6, 1.2, 26, 1, 6, 200)); c = mix(c, b * .25, crack * .8)
    out(name, c, f * .16 + g * .35 - crack * 1.6, rough + .12 * d + .06 * g, dep)

def brick():
    rows, cols = 16, 5
    row = np.floor(V * rows).astype(int); uu = U * cols + (row % 2) * .5; col = np.floor(uu).astype(int) % cols
    bid = row * cols + col; r = rng(7)
    fu = np.abs(uu % 1 - .5); fv = np.abs(V * rows % 1 - .5)
    j = noise(30, 1.8, 1, 1, 6, 200) * .012
    d = np.maximum((fu - .5) / cols * 3.2, (fv - .5) / rows * 3.2) + j * .35
    m = ss(-.024, -.012, d); lum = r.uniform(.72, 1.12, 256)[bid]; hue = r.random(256)[bid]
    c = mix(srgb(136, 66, 48), srgb(98, 58, 48), hue) * lum[..., None]
    p = noise(31, 1.4, 1, 1, 8, 400); c = c * (1 + p[..., None] * .07)
    soot = ss(.45, .95, n01(noise(32, 2.6))); c = mix(c, srgb(44, 34, 32), soot * .5)
    c = mix(c, srgb(128, 116, 104) * (1 + p[..., None] * .06), m)
    eff = ss(.72, .95, n01(noise(33, 2.2))); c = mix(c, srgb(176, 164, 152), eff * .35)
    out("brick", c, (1 - m) * 1.6 + p * .13 + r.uniform(-.25, .25, 256)[bid] * (1 - m), .86 + .06 * p * .5, 1.4)

def plaster():
    a = noise(40, 2.6); b = noise(41, 1.5, 1, 1, 10, 400); c = mix(srgb(196, 178, 146), srgb(160, 138, 106), n01(a))
    cr = 1 - ss(.0, .05, np.abs(noise(42, 2.4, 1, 1, 2, 60))); cr *= ss(.6, .9, n01(noise(43, 2.6)))
    st = ss(.6, .95, n01(noise(44, 2.4, 1, 3))); c = mix(c, srgb(116, 92, 66), st * .45); c = mix(c, srgb(70, 56, 44), cr * .7)
    out("plaster", c, a * .3 + b * .22 - cr * 1.2, .88 + b * .02, .9)

def iron():
    b = noise(50, 1.1, 1, 1, 20, 512); a = noise(51, 2.2); r = ss(.62, .92, n01(noise(52, 2.0)))
    c = mix(srgb(62, 62, 66), srgb(40, 40, 44), n01(a)); c = mix(c, srgb(112, 62, 34) * (1 + b[..., None] * .15), r * .75)
    out("iron", c, b * .2 + a * .15 + r * b * .3, .46 + r * .4 + n01(a) * .1, .8)

def steel():
    s = noise(60, .8, 60, 1, 20, 512); a = noise(61, 2.2); sm = ss(.55, .9, n01(noise(62, 2)))
    c = mix(srgb(176, 176, 178), srgb(128, 128, 132), n01(a) * .6 + n01(s) * .3)
    out("steel", c, s * .07, .3 + n01(s) * .1 + sm * .22, .5)

def paint():
    """Neutral enamel. Vertex colour supplies the hue."""
    a = noise(70, 2.2); o = noise(71, 1.6, 1, 1, 30, 300); chip = ss(2.0, 2.25, noise(72, 1.9, 1, 1, 3, 200))
    grime = ss(.5, .95, n01(noise(73, 2.2)))
    c = np.ones((N, N, 3)) * .86 * (1 + a[..., None] * .025); c = mix(c, srgb(96, 84, 72), grime * .4); c = mix(c, srgb(70, 60, 54), chip * .85)
    out("paint", c, o * .05 - chip * .9, .33 + grime * .28 + chip * .35, .7)

def felt():
    a = noise(80, .3, 1, 1, 60, 512); b = noise(81, 1.5, 1, 1, 10, 150); c0 = noise(82, 2.4)
    weave = np.sin(U * 2 * np.pi * 128) * np.sin(V * 2 * np.pi * 128)
    c = np.ones((N, N, 3)) * (.74 + .06 * a + .05 * b + .05 * c0 + .05 * weave)[..., None]
    out("felt", np.clip(c, 0, 1), a * .3 + b * .35 + weave * .25, .92 + a * .02, 1.0)

def leather():
    a = np.abs(noise(90, 1.8, 1, 1, 16, 160)); b = noise(91, 2.3)
    c = np.ones((N, N, 3)) * (.66 + .1 * ss(0, 1, a) + .06 * b)[..., None]
    out("leather", np.clip(c, 0, 1), ss(0, .8, a) * .8 + b * .1, .5 + .1 * n01(b) - .1 * ss(0, 1, a), 1.0)

def skin():
    a = np.abs(noise(100, 1.2, 1, 1, 40, 300)); b = noise(101, 2.0, 1, 1, 3, 80); v = 1 - ss(0, .07, np.abs(noise(102, 2.6, 1, 1, 2, 40)))
    c = np.ones((N, N, 3)) * (.80 + .05 * ss(0, 1, a) + .05 * b)[..., None]; c = mix(c, srgb(150, 110, 128), v * .3)
    out("skin", np.clip(c, 0, 1), ss(0, .7, a) * .55 + b * .12 + v * .25, .56 + .1 * n01(b), .8)

def snowfield():
    # wind ripples over soft lumps, with a crust that has broken here and there
    big = noise(701, 3.0, lo=1, hi=6); rip = noise(702, 2.2, 1.0, 3.2, 5, 60); fine = noise(703, .9, lo=60, hi=420); q = warp(rip, big * .012, big * .02); crust = ss(.9, 1.5, noise(704, 2.0, lo=4, hi=40)); sp = ss(3.2, 4.0, noise(705, 0., lo=180, hi=500))
    c = mix(srgb(206, 214, 226), srgb(246, 248, 252), n01(q * .7 + big * .5)); c = mix(c, srgb(196, 206, 222), crust * .45); out("snowfield", c + sp[..., None] * .06, big * .55 + q * .34 + fine * .07 - crust * .35, .80 - sp * .55 + fine * .03, .9)
def concrete():
    a = noise(110, 2.3); b = noise(111, 1.2, 1, 1, 20, 512); pit = ss(2.3, 2.8, noise(112, 1.2, 1, 1, 20, 200)); d = ss(.5, .9, n01(noise(113, 2.4)))
    c = mix(srgb(120, 116, 110), srgb(88, 84, 80), n01(a)) * (1 + b[..., None] * .05); c = mix(c, srgb(44, 38, 34), d * .5 + pit * .4)
    out("concrete", c, a * .25 + b * .18 - pit * 1.2, .78 + d * .08, .9)

def hair():
    """Alpha cards: 8 columns. 0-3 tufted fur, 4-7 long hair. v=0 root (image bottom), v=1 tip."""
    r = rng(150); W = N // 8; A = np.zeros((N, N)); L = np.zeros((N, N)); y = np.arange(N) / N; xs = np.arange(W) / W
    for c in range(8):
        a = np.zeros((N, W)); l = np.zeros((N, W)); long = c >= 4
        for k in range(26 if long else 30):
            x0 = r.uniform(.14, .86); tip = r.uniform(.70, 1.0) if long else r.uniform(.45, 1.0); sp = r.normal(0, .05) if long else (x0 - .5) * r.uniform(-.2, .75) + r.normal(0, .07); f = r.uniform(4, 9); ph = r.uniform(0, 6); am = .035 if long else .02
            x1 = x0 + sp if long else x0 * .75 + .125 + sp; p = np.clip((x0 if long else x0 * .7 + .15) + (x1 - x0) * y ** 1.4 + am * np.sin(y * f + ph) * y, .03, .97); w = np.clip(r.uniform(.020, .036) * (1 - (y / tip) ** 2.2), 0, 1); s = r.uniform(.55, 1.0)
            d = 1 - np.abs(xs[None] - p[:, None]) / np.maximum(w[:, None], 1e-4); m = np.clip(d * w[:, None] * W * .8, 0, 1) * (y[:, None] < tip); top = m > a * .6; l = np.where(top & (m > .1), s * (.75 + .25 * np.clip(d, 0, 1)), l); a = np.maximum(a, m)
        for _ in range(24):   # bleed colour outward so mipmaps have no dark fringe
            q = l == 0; n = np.maximum.reduce([np.roll(l, 1, 1), np.roll(l, -1, 1), np.roll(l, 1, 0), np.roll(l, -1, 0)]); l = np.where(q, n * .995, l)
        A[:, c * W:(c + 1) * W] = a; L[:, c * W:(c + 1) * W] = l
    im = bpy.data.images.new("h", N, N, alpha=True); im.alpha_mode = "CHANNEL_PACKED"; b = np.stack([L, L, L, A], -1).astype(np.float32); im.pixels.foreach_set(b.ravel()); im.file_format = "WEBP"; im.save(filepath=os.path.join(OUT, "hair.webp"), quality=90); print("hair coverage", A.mean().round(2))
jobs = dict(hair=hair, floor=floor, brick=brick, plaster=plaster, iron=iron, steel=steel, paint=paint, felt=felt, leather=leather, skin=skin, concrete=concrete, snowfield=snowfield,
  timber=lambda: timber("timber", srgb(104, 68, 42), srgb(48, 29, 18), 120, 22, .9, .5, .66),
  pine=lambda: timber("pine", srgb(202, 154, 98), srgb(146, 96, 54), 140, 18, .6, .22, .5))
for k in (sys.argv[1].split(",") if len(sys.argv) > 1 else jobs): jobs[k]()
