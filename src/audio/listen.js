/** Picks a few phrases out of what the player says, by comparing it with the player saying them once before. The way telephones did it in
 *  the eighties: no dictionary, no network, any language or accent. Not sure means no answer. */
const SR = 22050, N = 512, HOP = 220, NM = 24, NC = 12;
/** What can be understood. The words are only a suggestion: whatever was said when asked is what it will know. */
export const PHRASES = [['santa', 'Santa'], ['hello', 'Hello'], ['help', 'Help me'], ['please', 'Please'], ['away', 'Go away'], ['where', 'Where is Santa'], ['brag', 'You didn’t get me'], ['brave', 'I’m not scared']];
/** Worst fit that still counts. Measured on five voices: about three in four recognised, one ordinary sentence in fourteen mistaken. */
const NEAR = 2.85;
const cos = Float64Array.from({ length: N }, (_, i) => Math.cos(2 * Math.PI * i / N)), sin = Float64Array.from({ length: N }, (_, i) => Math.sin(2 * Math.PI * i / N));
function fft(re, im) {
  for (let i = 1, j = 0; i < N; i++) { let b = N >> 1; for (; j & b; b >>= 1) j ^= b; j ^= b; if (i < j) { [re[i], re[j]] = [re[j], re[i]]; [im[i], im[j]] = [im[j], im[i]]; } }
  for (let L = 2; L <= N; L <<= 1) for (let i = 0; i < N; i += L) for (let k = 0; k < L / 2; k++) { const w = k * N / L, c = cos[w], s = -sin[w], a = i + k, b = a + L / 2, x = re[b] * c - im[b] * s, y = re[b] * s + im[b] * c; re[b] = re[a] - x; im[b] = im[a] - y; re[a] += x; im[a] += y; }
}
const mel = f => 1127 * Math.log(1 + f / 700), inv = m => 700 * (Math.exp(m / 1127) - 1), edge = Array.from({ length: NM + 2 }, (_, i) => inv(mel(180) + (mel(6200) - mel(180)) * i / (NM + 1)) * N / SR);
const BANKS = Array.from({ length: NM }, (_, m) => { const o = []; for (let k = Math.ceil(edge[m]); k < edge[m + 2]; k++) o.push([k, k < edge[m + 1] ? (k - edge[m]) / (edge[m + 1] - edge[m]) : (edge[m + 2] - k) / (edge[m + 2] - edge[m + 1])]); return o; });
const DCT = Array.from({ length: NC }, (_, j) => Float64Array.from({ length: NM }, (_, m) => Math.cos(Math.PI * (j + 1) * (m + .5) / NM) * (1 + 5 * Math.sin(Math.PI * (j + 1) / 22))));
/** The shape of the mouth, a hundred times a second, with silence cut off both ends. */
export function shape(d) {
  let mx = 0; for (const v of d) mx = Math.max(mx, Math.abs(v)); if (!mx) return []; let a = 0, b = d.length; while (a < b && Math.abs(d[a]) < mx * .05) a++; while (b > a && Math.abs(d[b - 1]) < mx * .05) b--;
  const out = [], re = new Float64Array(N), im = new Float64Array(N), E = new Float64Array(NM); for (let i = a; i + N / 2 < b; i += HOP) { im.fill(0); for (let k = 0; k < N; k++) re[k] = ((d[i + k] || 0) - .95 * (d[i + k - 1] || 0)) / mx * (.5 - .5 * cos[k]); fft(re, im); let e = 0; for (let m = 0; m < NM; m++) { let s = 0; for (const [k, w] of BANKS[m]) s += w * (re[k] ** 2 + im[k] ** 2); e += s; E[m] = Math.log(s + 6e-4); } const c = new Float32Array(NC * 2 + 1); c[NC * 2] = e; for (let j = 0; j < NC; j++) { let s = 0; for (let m = 0; m < NM; m++) s += E[m] * DCT[j][m]; c[j] = s; } out.push(c); }
  return out;
}
/** The average of one voice through one microphone. It has to come from many words: taken from a single one, the word itself drops out. */
export class Ear {
  constructor(prior = null, w = 150) { this.m = new Float64Array(NC); this.v = new Float64Array(NC); this.n = 0; if (prior) { this.n = w; for (let j = 0; j < NC; j++) { this.m[j] = prior.m[j] * w; this.v[j] = prior.v[j] * w; } } }
  hear(L) { let top = 0; for (const c of L) top = Math.max(top, c[NC * 2]); for (const c of L) if (c[NC * 2] > top * .003) { this.n++; for (let j = 0; j < NC; j++) { this.m[j] += c[j]; this.v[j] += c[j] * c[j]; } } if (this.n > 6000) { const k = 3000 / this.n; this.n *= k; for (let j = 0; j < NC; j++) { this.m[j] *= k; this.v[j] *= k; } } return this; }
  get mean() { return { m: this.m.map(x => x / this.n), v: this.v.map(x => x / this.n) }; }
  even(L) { const { m, v } = this.mean, sd = v.map((x, j) => Math.sqrt(Math.max(1e-6, x - m[j] ** 2))), o = L.map(c => { const q = new Float32Array(NC * 2); for (let j = 0; j < NC; j++) q[j] = (c[j] - m[j]) / sd[j]; return q; }); for (let i = 0; i < o.length; i++) for (let j = 0; j < NC; j++) o[i][NC + j] = (o[Math.min(o.length - 1, i + 2)][j] - o[Math.max(0, i - 2)][j]) * .9; return o; }
}
/** How badly a phrase fits the best stretch of a recording. It may start and end anywhere in it. */
export function fit(T, U) {
  const n = T.length, m = U.length; if (m < n * .5) return 9; let p = new Float64Array(m + 1), q = new Float64Array(m + 1), a = new Int32Array(m + 1), b = new Int32Array(m + 1); for (let j = 0; j <= m; j++) a[j] = j;
  for (let i = 1; i <= n; i++) { q[0] = 1e9; b[0] = 0; const x = T[i - 1]; for (let j = 1; j <= m; j++) { const y = U[j - 1]; let s = 0; for (let k = 0; k < NC * 2; k++) { const e = x[k] - y[k]; s += e * e; } s = Math.sqrt(s); const d = p[j - 1] + s * 2, u = p[j] + s * 1.25, l = q[j - 1] + s * 1.25; if (d <= u && d <= l) { q[j] = d; b[j] = a[j - 1]; } else if (u < l) { q[j] = u; b[j] = a[j]; } else { q[j] = l; b[j] = b[j - 1]; } } [p, q] = [q, p]; [a, b] = [b, a]; }
  let best = 9; for (let j = 1; j <= m; j++) { const len = j - a[j]; if (len < n * .5 || len > n * 2.1) continue; best = Math.min(best, p[j] / (n + len)); } return best;
}
/** One player's way of saying things. Keeps outlines of the sounds, never the sound. */
export class Pupil {
  constructor(saved) { this.known = {}; for (const [k, L] of Object.entries(saved || {})) this.known[k] = L.map(r => Float32Array.from(r)); this.#start(); }
  #start() { this.ear = new Ear(); for (const L of Object.values(this.known)) this.ear.hear(L); }
  get count() { return Object.keys(this.known).length; }
  teach(id, d) { const L = shape(d); if (L.length < 12 || L.length > 230) return false; this.known[id] = L; this.#start(); return true; }
  forget() { this.known = {}; this.#start(); }
  /** Small enough to keep in the settings. */
  get saved() { return Object.fromEntries(Object.entries(this.known).map(([k, L]) => [k, L.map(c => [...c].map(v => +v.toPrecision(3)))])); }
  /** Which phrase was in it, or null. */
  hear(d) { if (this.count < 2) return null; const raw = shape(d); if (raw.length < 12) return null; this.ear.hear(raw); const U = this.ear.even(raw); let best = NEAR, id = null; for (const [k, L] of Object.entries(this.known)) { const v = fit(this.ear.even(L), U); if (v < best) { best = v; id = k; } } this.last = [id, best]; return id; }
}
