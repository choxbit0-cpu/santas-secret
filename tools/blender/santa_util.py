"""Small helpers shared by Santa's body and his other face."""
import numpy as np
from geo import norm
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def lerp(a, b, t): t = np.asarray(t)[..., None]; return np.asarray(a) * (1 - t) + np.asarray(b) * t
def surf(V, N, F, n, dens, seed=1):
    """Random points on the mesh, weighted by triangle area times dens(points)."""
    r = np.random.default_rng(seed); a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; ar = np.linalg.norm(np.cross(b - a, c - a), axis=1) * np.maximum(dens((a + b + c) / 3), 0)
    k = r.choice(len(F), n, p=ar / ar.sum()); u, v = r.random(n), r.random(n); q = u + v > 1; u[q], v[q] = 1 - u[q], 1 - v[q]; w = 1 - u - v
    mixv = lambda A: A[F[k, 0]] * w[:, None] + A[F[k, 1]] * u[:, None] + A[F[k, 2]] * v[:, None]; return mixv(V), norm(mixv(N))
