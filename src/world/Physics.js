/** Flat-floor collision, line of sight and grid navigation over oriented boxes (Blender x,y space). */
const LOW = .86;
/* the nearest one first, without looking through all of them */
const push = (h, v) => { let i = h.push(v) - 1; while (i) { const p = (i - 1) >> 1; if (h[p][0] <= v[0]) break; h[i] = h[p]; i = p; } h[i] = v; };
const pull = h => { const top = h[0], v = h.pop(), n = h.length; if (n) { let i = 0; for (;;) { let c = 2 * i + 1; if (c >= n) break; if (c + 1 < n && h[c + 1][0] < h[c][0]) c++; if (h[c][0] >= v[0]) break; h[i] = h[c]; i = c; } h[i] = v; } return top; };
export class Physics {
  /** crawl: boxes that start above LOW let a crouching elf through and nobody else. */
  constructor(boxes, crawl = false, grid = { x: -12.8, y: -8.8, w: 25.6, h: 17.6, c: .32 }) {
    /* what hangs over the furniture: nobody walks into it, but you could climb into it */ this.over = boxes.map(b => this.#box(b)).filter(b => b.z0 >= 1.1 && b.z0 < 1.8); this.crawl = crawl; this.fixed = boxes.map(b => this.#box(b)).filter(b => b.z1 > .2 && b.z0 < 1.1); this.dyn = []; this.b = this.fixed; const G = this.G = { x: grid.x, y: grid.y, c: grid.c }; G.w = Math.ceil(grid.w / G.c); G.h = Math.ceil(grid.h / G.c); this.rebuild();
  }
  #box([cx, cy, cz, sx, sy, sz, rz]) { return { cx, cy, z0: cz - sz / 2, z1: cz + sz / 2, hx: sx / 2, hy: sy / 2, c: Math.cos(rz), s: Math.sin(rz) }; }
  add(b) { b = this.#box(b); this.dyn.push(b); this.b = [...this.fixed, ...this.dyn]; return b; }
  remove(b) { this.dyn = this.dyn.filter(q => q !== b); this.b = [...this.fixed, ...this.dyn]; }
  clear() { this.dyn = []; this.b = this.fixed; }
  /** Boxes marked passing (a press at the bottom of its stroke) block bodies but not routes. Navigation grids: grid for Santa, small for a crouching elf. */
  rebuild() { this.solid = this.b.filter(q => !q.passing); this.g1 = this.g2 = null; }
  /* worked out when somebody first asks: most rooms are rebuilt several times before anybody walks in them */
  get grid() { return this.g1 ??= this.#cells(this.solid, .30); }
  get small() { return this.crawl ? this.g2 ??= this.#cells(this.solid.filter(q => q.z0 < LOW), .24) : this.grid; }
  #cells(set, r) {
    /* box by box, and only the cells around each one: doors open in the middle of chases */ const G = this.G, grid = new Uint8Array(G.w * G.h);
    for (const b of set) { const ax = Math.abs(b.c) * b.hx + Math.abs(b.s) * b.hy + r, ay = Math.abs(b.s) * b.hx + Math.abs(b.c) * b.hy + r, i1 = Math.min(G.w - 1, Math.ceil((b.cx + ax - G.x) / G.c)), j1 = Math.min(G.h - 1, Math.ceil((b.cy + ay - G.y) / G.c)), one = [b]; for (let j = Math.max(0, Math.floor((b.cy - ay - G.y) / G.c) - 1); j <= j1; j++) for (let i = Math.max(0, Math.floor((b.cx - ax - G.x) / G.c) - 1); i <= i1; i++) { const n = j * G.w + i; if (!grid[n] && this.near(G.x + (i + .5) * G.c, G.y + (j + .5) * G.c, r, one)) grid[n] = 1; } } return grid;
  }
  local(b, x, y) { const dx = x - b.cx, dy = y - b.cy; return [dx * b.c + dy * b.s, -dx * b.s + dy * b.c]; }
  near(x, y, r, set = this.b) { return set.some(b => { const [u, v] = this.local(b, x, y); return Math.hypot(Math.max(Math.abs(u) - b.hx, 0), Math.max(Math.abs(v) - b.hy, 0)) < r; }); }
  /** Pushes a circle out of every box. Returns the corrected point. */
  resolve(x, y, r, crouched = false) {
    for (let k = 0; k < 3; k++) for (const b of this.b) {
      if (crouched && this.crawl && b.z0 >= LOW) continue;
      const [u, v] = this.local(b, x, y), qx = Math.max(-b.hx, Math.min(b.hx, u)), qy = Math.max(-b.hy, Math.min(b.hy, v)); let dx = u - qx, dy = v - qy, d = Math.hypot(dx, dy); if (d >= r) continue;
      let px, py; if (d > 1e-5) { px = dx / d * (r - d); py = dy / d * (r - d); } else { const ex = b.hx - Math.abs(u), ey = b.hy - Math.abs(v); if (ex < ey) { px = Math.sign(u || 1) * (ex + r); py = 0; } else { px = 0; py = Math.sign(v || 1) * (ey + r); } }
      x += px * b.c - py * b.s; y += px * b.s + py * b.c;
    } return [x, y];
  }
  /** Straight over whatever low thing is in front of you, and where that puts you. Null if it is too tall, too wide, has something above it, or leads somewhere you could not have got to on foot. */
  hop(x, y, dx, dy, { r = .20, reach = .62, deep = 2.3, max = 1.02, room = r } = {}) {
    let t = 0, a = -1, top = 0; for (; t < reach + deep; t += .04) { const q = this.b.filter(b => this.near(x + dx * t, y + dy * t, a < 0 ? r + .03 : room + .04, [b])); if (q.some(b => b.z1 > max || (b.z0 > .5 && b.z0 >= LOW))) return null; if (q.length) { if (a < 0) { if (t > reach) return null; a = t; } top = Math.max(top, ...q.map(b => b.z1)); } else if (a >= 0) break; else if (t > reach) return null; }
    if (a < 0 || t >= reach + deep || top < .25) return null; const X = x + dx * t, Y = y + dy * t; for (let q = 0; q <= t; q += .12) if (this.near(x + dx * q, y + dy * q, r, this.over)) return null;
    const P = this.path(x, y, X, Y, this.small), e = P.at(-1); return e && Math.hypot(e[0] - X, e[1] - Y) < .5 ? { x: X, y: Y, top } : null;
  }
  /** True while something overhead would stop a crouching elf from standing up. */
  low(x, y, r) { return this.crawl && this.b.some(b => b.z0 >= LOW && this.near(x, y, r * .9, [b])); }
  /** True if nothing taller than h blocks the segment. */
  sees(x0, y0, x1, y1, h = 1.1) {
    for (const b of this.b) { if (b.z1 < h) continue; const [a, c] = this.local(b, x0, y0), [d, e] = this.local(b, x1, y1); let t0 = 0, t1 = 1, ok = true; for (const [p, q, H] of [[a, d, b.hx], [c, e, b.hy]]) { const w = q - p; if (Math.abs(w) < 1e-9) { if (Math.abs(p) > H) { ok = false; break; } continue; } let m = (-H - p) / w, n = (H - p) / w; if (m > n) [m, n] = [n, m]; t0 = Math.max(t0, m); t1 = Math.min(t1, n); if (t0 > t1) { ok = false; break; } } if (ok) return false; } return true;
  }
  /** The way for somebody small, for showing to them: upright if it can be, crouching if it must, and up to the shut door when one is in the way. */
  way(x0, y0, x1, y1, low = false) {
    const end = (P, m = .9) => P.length && Math.hypot(P.at(-1)[0] - x1, P.at(-1)[1] - y1) < m, G = this.grid, k = [this.cell(x1, y1), this.cell(x0, y0)].join(); if (this.stuck?.G !== G || this.stuck.k !== k) { const P = this.path(x0, y0, x1, y1, G); if (end(P, 1.6)) { const S = low && this.small !== G ? this.path(x0, y0, x1, y1, this.small) : []; return end(S) && S.length < P.length - 2 ? S : P; } this.stuck = { G, k }; }
    /* through a hole, or through a door that is still shut? Whichever is shorter, or the star gives away every secret way round */ const S = this.small === G ? [] : this.path(x0, y0, x1, y1, this.small), P = this.path(x0, y0, x1, y1, this.g3 ??= this.#cells(this.fixed.filter(q => !this.crawl || q.z0 < LOW), .24)), D = this.dyn.filter(q => !q.passing), n = P.findIndex(([x, y]) => this.near(x, y, .22, D)); if (end(S, 1.6) && (!P.length || S.length <= P.length + 2)) return S; return n < 0 ? P : P.slice(0, Math.max(1, n + 1));
  }
  cell(x, y) { const G = this.G; return [Math.max(0, Math.min(G.w - 1, Math.floor((x - G.x) / G.c))), Math.max(0, Math.min(G.h - 1, Math.floor((y - G.y) / G.c)))]; }
  free(x, y) { const [i, j] = this.cell(x, y); return !this.grid[j * this.G.w + i]; }
  #open(i, j, grid) { const G = this.G; if (!grid[j * G.w + i]) return [i, j]; for (let r = 1; r < 6; r++) for (let a = -r; a <= r; a++) for (let b = -r; b <= r; b++) { const x = i + a, y = j + b; if (x >= 0 && y >= 0 && x < G.w && y < G.h && !grid[y * G.w + x]) return [x, y]; } return null; }
  path(x0, y0, x1, y1, grid = this.grid) {
    const G = this.G, s = this.#open(...this.cell(x0, y0), grid), g = this.#open(...this.cell(x1, y1), grid); if (!s || !g) return []; const N = G.w * G.h, S = s[1] * G.w + s[0], E = g[1] * G.w + g[0], cost = new Float32Array(N).fill(1e9), from = new Int32Array(N).fill(-1), open = [], done = new Uint8Array(N); cost[S] = 0; push(open, [0, S]);
    while (open.length) { const n = pull(open)[1]; if (n === E) break; if (done[n]) continue; done[n] = 1; const x = n % G.w, y = (n / G.w) | 0; for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) { if (!a && !b) continue; const X = x + a, Y = y + b; if (X < 0 || Y < 0 || X >= G.w || Y >= G.h) continue; const m = Y * G.w + X; if (grid[m] || (a && b && (grid[y * G.w + X] || grid[Y * G.w + x]))) continue; const c = cost[n] + (a && b ? 1.414 : 1); if (c < cost[m] - 1e-4) { cost[m] = c; from[m] = n; push(open, [c + Math.hypot(X - g[0], Y - g[1]), m]); } } }
    if (from[E] < 0 && E !== S) return []; const out = []; for (let n = E; n >= 0; n = from[n]) out.push([G.x + (n % G.w + .5) * G.c, G.y + (((n / G.w) | 0) + .5) * G.c]); return out.reverse();
  }
}
