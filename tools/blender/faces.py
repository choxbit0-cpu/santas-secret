"""The old master's face as a distance field, shared by everything that was copied from him. Units: head space, Y forward is negative."""
from geo import *
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def lerp(a, b, t): t = np.asarray(t)[..., None]; return np.asarray(a) * (1 - t) + np.asarray(b) * t
EYE = (.032, -.078, .010)
def oldface(f, gaunt=0., n1=None, mouth=None, lids=1.):
    """gaunt 0..1 sinks the cheeks and temples. mouth: (half width, half height) opens a slack mouth. lids<1 opens the eyes wider."""
    X, Y, Z = f.X, f.Y, f.Z; AX = np.abs(X); n1 = f.noise(.05, 2) if n1 is None else n1; drop = mouth[1] * 1.3 if mouth else 0
    h = f.ell((0, .015, .035), (.080, .100, .090)); h = smin(h, f.ell((0, -.018, -.042 - drop * .4), (.063 - .006 * gaunt, .075, .085 + drop * .5)), .045); h = smin(h, f.cap((-.020, -.070, -.108 - drop), (.020, -.070, -.108 - drop), .020), .035)
    h = smin(h, f.ell((.049, -.064, -.014), (.024, .023, .017), None, AX), .028); h = smin(h, f.cap((.010, -.093, .029), (.058, -.069, .040), .0125, .010, AX), .018)
    if gaunt: h = smax(h, -f.ell((.060, -.056, -.052), (.018, .030, .032), None, AX), .024 / max(gaunt, .3)); h = smax(h, -f.ell((.086, -.030, .035), (.012, .030, .025), None, AX), .02)
    h = smax(h, -f.ell((.033, -.102, .009), (.021, .019 + .004 * gaunt, .0135 + .002 * gaunt), None, AX), .016)
    ball = f.ell(EYE, (.0162,) * 3, None, AX); ap = np.maximum(np.abs((AX - .032) / .0145) ** 2.2 + ((Z - .0085 - (AX - .032) * .12) / (np.where(Z > .0085, .0058, .0052) / lids)) ** 2 - 1, 0) * .006 - .0008; lid = smax(ball, -np.maximum(ap, Y + .074), .0015); h = smin(h, lid, .009)
    h = smin(h, f.cap((.022, -.0885, -.0075), (.043, -.083, -.0060), .0042, .003, AX), .010); h = smin(h, f.cap((0, -.090, .024), (0, -.121, -.020), .0095, .0145), .016); h = smin(h, f.ell((.0135, -.104, -.0245), (.0085, .012, .008), None, AX), .007); h = smax(h, -f.ell((.0068, -.112, -.0345), (.0042, .006, .005), None, AX), .004)
    h = smax(h, -f.cap((.021, -.103, -.022), (.040, -.080, -.062 - drop * .5), .0035, .003, AX), .012); m = None
    if mouth: m = (np.sqrt((X / mouth[0]) ** 2 + ((Y + .090) / .045) ** 2 + ((Z + .066 + drop * .5) / mouth[1]) ** 2) - 1) * min(mouth); h = smax(h, -m, .007)
    else: h = smin(h, f.cap((.0, -.095, -.060), (.022, -.084, -.062), .008, .004, AX), .01); h = smax(h, -f.cap((0, -.105, -.056), (.026, -.088, -.059), .0022, .0015, AX), .004)
    for z in (.052, .062, .072): h = h + .0017 * np.exp(-((Z - z - .004 * np.cos(X * 55) - n1 * .002) / .0022) ** 2) * ss(.055, .03, AX) * (Y < 0)
    h = smax(h, -f.cap((.006, -.101, .024), (.0085, -.098, .042), .0018, .001, AX), .006); [h := smax(h, -f.cap((.052, -.076, .009), (.066, -.056, .009 + a_ * .03), .001, .0005, AX), .004) for a_ in (-.35, .0, .32)]
    return smin(h, f.ell((.081, .012, .0), (.008, .022, .032), Rz(.3), AX), .008), m
def eyeball(g, e, tilt=0., iris=("#3c5866", "#5b7c8a"), white="#b9a493", rim="#a88272"):
    a = np.array([0, .16, .19, .42, .46, 1.0, 2.2, 3.1]); g.lathe([(math.sin(t) * .0148, -math.cos(t) * .0148) for t in a], 20, tuple(e), "eye", "#ffffff", Rx(-math.pi / 2 + tilt), 9, 0, ["#020202", "#020202", iris[0], iris[1], "#1f2c33", white, rim, rim])
