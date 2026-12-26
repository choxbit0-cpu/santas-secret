/** A talking machine. Vocal cords, breath, five throat resonances and a hiss, driven from phonemes: nothing is recorded.
 *  Rendered at 22 kHz, as a console of the time would have done. One line takes a few milliseconds. */
import { say } from './words.js';
export const SR = 22050; const TAU = Math.PI * 2, STEP = 110, clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v;
/** f1 f2 f3 ms, and where a diphthong ends up */
/** Dials for the whole mouth. */
export const G = { tr: 0.517, trMax: 71, oq: 0.668, bwK: 1.927, bar: 0.045, asp: 0.409, vot: 47, hiss: 0.536, burst: 0.571, sat: 1.1, gl: 0.423, gv: 0.41, nv: 0.549, clos: 1, tiltK: 0.383, f4: 3550, f5: 4550, bwHi: 0.85 };
export const V = { IY: [269, 2273, 2652, 195], IH: [466, 2069, 2727, 134], EH: [522, 1692, 2458, 103], AE: [653, 1589, 2352, 235], AA: [678, 1177, 2231, 198], AO: [653, 1089, 2507, 167], UH: [460, 1258, 2542, 121], UW: [338, 1069, 2571, 146], AH: [713, 1328, 2388, 118], ER: [463, 1356, 1739, 177], AX: [458, 1420, 2380, 86],
  EY: [465, 2030, 2701, 235, 395, 2194, 2520], AY: [766, 1295, 2293, 225, 487, 2065, 2466], OW: [536, 1185, 2573, 136, 386, 846, 2894], AW: [739, 1473, 2446, 174, 531, 1097, 2742], OY: [560, 850, 2400, 190, 380, 1980, 2580] };
/** f1, f2 locus, f3, ms, kind, voiced, hiss [centre, width, level], and how far f2 follows its neighbour */
export const C = { W: [312, 691, 2304, 81, 'g', 1], Y: [340, 2264, 2754, 59, 'g', 1], R: [327, 1166, 1464, 93, 'g', 1], L: [317, 1029, 2750, 108, 'l', 1],
  M: [318, 1131, 2096, 87, 'n', 1, , 0.141], N: [250, 1782, 2478, 93, 'n', 1, , 0.144], NG: [239, 2318, 2550, 115, 'n', 1, , 0.259],
  S: [391, 1650, 2650, 166, 'f', 0, [7521, 1936, 0.202], 0.25], Z: [258, 1650, 2525, 115, 'f', 1, [7521, 1583, 0.105], 0.101], SH: [362, 1925, 2461, 166, 'f', 0, [3248, 935, 0.642], 0.115], ZH: [290, 1998, 2478, 108, 'f', 1, [2900, 1300, 0.32], 0.14],
  F: [391, 1187, 2162, 115, 'f', 0, [3023, 4678, 0.052], 0.455], V: [234, 1187, 2162, 86, 'f', 1, [3023, 5720, 0.025], 0.35], TH: [355, 1583, 2392, 115, 'f', 0, [7777, 5000, 0.048], 0.273], DH: [339, 1583, 2478, 52, 'f', 1, [4462, 4400, 0.016], 0.225], HH: [0, 0, 0, 55, 'h', 0],
  P: [342, 906, 2016, 86, 's', 0, [900, 1600, 0.317], 0.375], B: [318, 995, 2116, 75, 's', 1, [1079, 1152, 0.141], 0.455], T: [366, 1890, 2601, 86, 's', 0, [4816, 1871, 0.302], 0.227], D: [270, 1890, 2573, 54, 's', 1, [2807, 1727, 0.181], 0.101], K: [354, 0, 0, 82, 's', 0, [0, 700, 0.773], 0.8], G: [318, 0, 0, 55, 's', 1, [0, 542, 0.222], 0.8],
  CH: [350, 1998, 2808, 60, 'a', 0, [2900, 1232, 1.183], 0.2], JH: [300, 2092, 2600, 57, 'a', 1, [2552, 1232, 0.242], 0.165] };
export const VOICES = {
  santa: { f: 77, k: .87, rate: .82, breath: .12, sub: .17, jit: .010, tilt: .26, lilt: .25, sag: .23, vol: .80, sat: 1.5 },
  monster: { f: 47, k: .79, rate: .66, breath: .40, sub: .48, jit: .035, tilt: .18, lilt: .08, sag: .25, vol: 1, under: .40, sat: 1.8 },
  /* no voice in it at all. For when he is nearer than he looks */
  whisper: { f: 80, k: .88, rate: .84, breath: .3, sub: 0, jit: .01, tilt: .2, lilt: .2, sag: .1, vol: .62, hush: true },
  marnie: { f: 208, k: 1.17, rate: 1.04, breath: .10, sub: 0, jit: .008, tilt: .34, lilt: .20, sag: 0, vol: .50 },
  tobias: { f: 116, k: 1.02, rate: .92, breath: .20, sub: .14, jit: .02, tilt: .34, lilt: .14, sag: .05, vol: .55 },
  pip: { f: 172, k: 1.12, rate: 1.02, breath: .16, sub: 0, jit: .010, tilt: .32, lilt: .14, sag: 0, vol: .5 },
  wren: { f: 192, k: 1.15, rate: 1.00, breath: .20, sub: 0, jit: .010, tilt: .30, lilt: .13, sag: 0, vol: .42 },
  pa: { f: 92, k: .92, rate: .90, breath: .08, sub: .10, jit: .012, tilt: .5, lilt: .12, sag: .08, vol: .50, horn: true },
};
/** Text to a list of sounds with lengths, stress and pitch. */
export function plan(text, who) {
  const T = [], parts = text.replace(/[’]/g, "'").match(/[^.,?!;:]+[.,?!;:]*/g) || [];
  for (const part of parts) {
    const words = part.toLowerCase().match(/[a-z']+/g)?.map(w => w.replace(/^'+|'+$/g, '')).filter(Boolean) || []; if (!words.length) continue; const end = /\?/.test(part) ? '?' : /!/.test(part) ? '!' : /[,;:]\s*$/.test(part) ? ',' : '.'; const s0 = T.length;
    words.forEach((w, wi) => { const ph = say(w); ph.forEach((p, i) => { const st = +(p.match(/\d/)?.[0] || 0), n = p.replace(/\d/, ''), prev = T[T.length - 1]; if (V[n] && prev && V[prev.n] && wi && !i) T.push({ n: prev.n === 'IY' || prev.n === 'EY' || prev.n === 'AY' ? 'Y' : 'W', ms: 35, w: wi, thin: 1 }); T.push({ n, st, w: wi, first: i === 0, last: i === ph.length - 1, ms: (V[n] || C[n])[3] * (V[n] ? (st ? 1.12 : .74) : 1) }); }); });
    const P = T.slice(s0), nuc = P.map((p, i) => [p, i]).filter(([p]) => V[p.n]).pop()?.[1] ?? 0; let acc = P.length; for (let i = 0; i < P.length; i++) if (P[i].st) acc = i;
    P.forEach((p, i) => {
      const nx = P[i + 1], pv = P[i - 1]; if (i >= nuc) p.ms *= V[p.n] ? (end === ',' ? 1.28 : 1.45) : 1.2; if (V[p.n] && nx && C[nx.n] && !C[nx.n][5] && /[sfa]/.test(C[nx.n][4])) p.ms *= .82; if (C[p.n] && ((pv && C[pv.n]) || (nx && C[nx.n]))) p.ms *= .84;
      const k = i / Math.max(1, P.length - 1); p.pitch = 1.07 - .15 * k + (p.st ? (i === acc ? 1 : .55) * (end === '!' ? 1.3 : 1) : 0) * who.lilt; if (i > acc || (i === acc && i === nuc)) p.fall = end === '?' ? 1.32 : end === ',' ? 1.08 : .80; p.sag = i >= nuc && end !== ',' && end !== '?' ? who.sag : 0; p.ms *= 1 + p.sag * 1.2;
    });
    T.push({ n: '_', ms: end === ',' ? 150 : 270 });
  }
  if (T.length) T[T.length - 1].ms = 90; return T;
}
/** Second-order resonator and a noise band, both Klatt's. */
const res = () => { let b = 0, c = 0, a = 1, y1 = 0, y2 = 0; return { set(f, bw) { c = -Math.exp(-TAU * bw / SR); b = 2 * Math.exp(-Math.PI * bw / SR) * Math.cos(TAU * Math.min(f, SR * .46) / SR); a = 1 - b - c; }, run(x) { const y = a * x + b * y1 + c * y2; y2 = y1; y1 = y; return y; } }; };
const band = () => { let b = 0, c = 0, g = 1, y1 = 0, y2 = 0, x1 = 0; return { set(f, bw) { const r = Math.exp(-Math.PI * bw / SR); c = -r * r; b = 2 * r * Math.cos(TAU * Math.min(f, SR * .46) / SR); g = (1 - r) * 1.4; }, run(x) { const y = g * (x - x1 * .9) + b * y1 + c * y2; x1 = x; y2 = y1; y1 = y; return y; } }; };
export function render(text, who = 'pip', over = {}) {
  const Q = { ...(VOICES[who] || VOICES.pip), ...over }, T = plan(text, Q), K = Q.k, near = (i, d) => { for (let j = i + d, n = 0; T[j] && n < 3; j += d, n++) if (V[T[j].n]) return T[j]; return null; };
  // 1. keyframes: [ms, value] for each track
  const F = [[], [], []], Av = [], Ah = [], Af = [], Fc = [], Bw = [], P = [], N = []; let t = 30; const key = (tr, at, v) => tr.push([at, v]);
  T.forEach((p, i) => {
    const ms = p.ms / Q.rate; p.t = t; const v = V[p.n], c = C[p.n], e = t + ms;
    if (p.n === '_') { key(Av, t + 25, 0); key(Av, e - 12, 0); key(Ah, t + 30, 0); key(Af, t, 0); t = e; return; }
    if (v) {
      const tr = Math.min(ms * G.tr, G.trMax / Q.rate ** .5), dip = v.length > 4, end = dip ? v.slice(4, 7) : v; for (let q = 0; q < 3; q++) { key(F[q], t + tr, v[q]); if (dip) { key(F[q], t + ms * .42, v[q]); key(F[q], e - tr * .5, end[q]); } else key(F[q], e - tr, v[q]); }
      const loud = p.st ? 1 : p.n === 'AX' ? .62 : .76; key(Av, t + 14, loud); key(Av, e - 16, loud * (i > T.length - 4 ? .75 : .95)); key(Ah, t + 22, 0); key(Ah, e - 5, 0); key(Af, t + 10, 0); key(Af, e - 6, 0); key(N, t + 25, 0); key(N, e - 30, C[T[i + 1]?.n]?.[4] === 'n' ? .5 : 0);
      key(P, t + ms * (p.st ? .35 : .5), p.pitch); if (p.fall) key(P, e, p.fall * (1 - p.sag));
    } else {
      const nx = near(i, 1), pv = near(i, -1), nb = nx && T[i + 1] === nx ? nx : pv || nx, kind = c[4], hiss = c[6], nv = nb ? V[nb.n] : V.AX, pe = pv ? (V[pv.n].length > 4 ? V[pv.n].slice(4, 7) : V[pv.n]) : nv, use = nb === pv ? pe : nv; let f1 = c[0], f2 = c[1], f3 = c[2]; const fol = c[7] || 0;
      if (kind === 'h') { [f1, f2, f3] = nv; } else if (p.n === 'K' || p.n === 'G') { f2 = clamp(use[1] * 1.08 + 120, 1150, 2350); f3 = Math.max(f2 + 250, 2150); } else f2 = f2 + (use[1] - f2) * fol; if (p.n === 'L' && !(nx && T[i + 1] === nx)) { f1 = 430; f2 = 820; f3 = 2650; } if (p.n === 'R' && !(nx && T[i + 1] === nx)) { f1 = 440; f2 = 1250; f3 = 1620; }
      const pad = kind === 'g' ? G.gl : kind === 'l' ? .3 : .08; [f1, f2, f3].forEach((f, q) => { key(F[q], t + ms * pad, f); key(F[q], e - ms * pad, f); }); const voiced = c[5]; if (p.pitch) key(P, t + ms / 2, p.pitch - (p.st ? 0 : .02));
      if (kind === 'g' || kind === 'l') { const L = p.thin ? .7 : G.gv; key(Av, t + 12, L); key(Av, e - 12, L); key(Ah, t, 0); key(Af, t, 0); key(N, t, 0); key(N, e, 0); }
      else if (kind === 'n') { key(Av, t + 8, G.nv); key(Av, e - 8, G.nv); key(N, t + 4, 1); key(N, e - 4, 1); key(Ah, t, 0); key(Af, t, 0); }
      else if (kind === 'h') { key(Av, t, 0); key(Av, e - 10, 0); key(Ah, t + 14, .55); key(Ah, e - 6, .55); }
      else if (kind === 'f') { key(Av, t + 14, voiced ? .30 : 0); key(Av, e - 12, voiced ? .30 : 0); key(Af, t + 18, hiss[2]); key(Af, e - 14, hiss[2]); key(Af, e + 6, 0); key(Fc, t, hiss[0]); key(Fc, e, hiss[0]); key(Bw, t, hiss[1]); key(Bw, e, hiss[1]); key(N, t, 0); key(N, e, 0); }
      else { // stops and affricates: silence, a crack, then breath until the voice catches up
        const aff = kind === 'a', soft = T[i - 1]?.n === 'S', open = T[i + 1] && (V[T[i + 1].n] || /[gl]/.test(C[T[i + 1].n]?.[4])), hc = hiss[0] || f2, bar = voiced ? (T[i - 1] && T[i - 1].n !== '_' ? G.bar * 1.6 : G.bar) : 0; key(Av, t + 10, bar); key(Av, e - 4, bar); key(Ah, t + 4, 0); key(Af, t + 6, 0); key(Af, e - 1, 0); key(Fc, t, hc); key(Bw, t, hiss[1]); key(N, t, 0);
        const L = hiss[2] * G.burst * (open ? 1 : .55), tail = aff ? (voiced ? 45 : 70) : 9; key(Af, e + 1, L); key(Af, e + tail, aff ? L * .8 : L * .5); key(Af, e + tail + 12, 0); key(Fc, e + tail + 12, hc); key(Bw, e + tail + 12, hiss[1]);
        let vot = aff ? tail : voiced ? 6 : soft ? 14 : open ? (T[i + 1].st === 0 ? G.vot * .6 : G.vot) : 24; if (!voiced && !aff) { key(Ah, e + 6, G.asp * 1.3); key(Ah, e + vot, G.asp); key(Ah, e + vot + 16, 0); } key(Av, e + vot - 4, voiced ? .1 : 0); [f1, f2, f3].forEach((f, q) => key(F[q], e + vot * .5, f)); t = e + vot * .8; return;
      }
    } t = e;
  });
  const n = Math.ceil((t + 60) / 1000 * SR), fr = Math.ceil(n / STEP) + 1, track = (K0, d) => { const o = new Float32Array(fr); K0.sort((a, b) => a[0] - b[0]); let j = 0; for (let i = 0; i < fr; i++) { const ms = i * STEP / SR * 1000; while (j < K0.length && K0[j][0] <= ms) j++; const a = K0[j - 1], b = K0[j]; o[i] = !a && !b ? d : !a ? b[1] : !b ? a[1] : a[1] + (b[1] - a[1]) * (ms - a[0]) / Math.max(1e-6, b[0] - a[0]); } return o; }, smooth = (o, k) => { for (let i = 1; i < fr; i++) o[i] = o[i - 1] + (o[i] - o[i - 1]) * k; for (let i = fr - 2; i >= 0; i--) o[i] = o[i + 1] + (o[i] - o[i + 1]) * k; return o; };
  const f = F.map(q => smooth(track(q, 500), .6)), av = track(Av, 0), ah = track(Ah, 0), af = track(Af, 0), fc = track(Fc, 3000), bw = track(Bw, 2000), pi = smooth(track(P, 1), .35), na = track(N, 0);
  // 2. the machine
  const out = new Float32Array(n), env = new Float32Array(fr), hush = !!Q.hush; const voice = (f0, k, gain) => {
    const R = [res(), res(), res(), res(), res()], H = band(), H2 = band(); let ph = 1, per = 1, amp = 1, odd = 0, lp = 0, pn = 0, wob = Math.random() * 9;
    for (let i = 0, fi = 0; i < n; i++) {
      if (i % STEP === 0) { fi = i / STEP; const nz = na[fi], h = ah[fi] > .1 && av[fi] < .3 ? 1.8 : 1; R[0].set(Math.max(180, f[0][fi] * k), (70 * G.bwK + 60 * nz + 30 * Q.breath) * h); R[1].set(f[1][fi] * k, (90 * G.bwK + 130 * nz) * h); R[2].set(f[2][fi] * k, 140 * G.bwK + 160 * nz); R[3].set(G.f4 * k, 230 * G.bwHi); R[4].set(G.f5 * k, 320 * G.bwHi); H.set(fc[fi], bw[fi]); H2.set(fc[fi] * 1.35, bw[fi]); }
      const u = (i % STEP) / STEP, mix = q => q[fi] + (q[fi + 1] - q[fi]) * u || 0, A = mix(av);
      ph += 1 / per; if (ph >= 1) { ph -= 1; odd ^= 1; wob += .06; per = SR / (f0 * mix(pi) * (1 + Q.jit * (Math.random() * 2 - 1) + .012 * Math.sin(wob)) * (1 + Q.sub * .10 * (odd ? 1 : -1))); amp = 1 - Q.sub * .55 * odd - Q.jit * 2 * Math.random(); }
      const oq = G.oq, w = Math.random() * 2 - 1; let g = 0; if (ph < oq) { const x = ph / oq; g = (2 * x - 3 * x * x) * amp; } lp += (g - lp) * (1 - Q.tilt * G.tiltK); const asp = (w - pn * .3) * .22; pn = w;
      let s = hush ? asp * (mix(ah) * .9 + A * 1.5) : lp * A + asp * (mix(ah) * .9 + A * Q.breath * (ph < oq ? 1.1 : .35)); s = R[4].run(R[3].run(R[2].run(R[1].run(R[0].run(s))))); const z = mix(af); out[i] += (s + (z > .001 ? (H.run(w) + H2.run(w) * .5) * z * 1.5 * G.hiss * (A > .1 && A < .4 ? .6 + .6 * (ph < oq) : 1) : (H.run(0), H2.run(0), 0))) * gain;
    }
  }; voice(Q.f, K, 1); if (Q.under) voice(Q.f * .749, K * .9, Q.under);
  if (Q.horn) { const H = band(), G = res(); H.set(1650, 1900); G.set(2300, 1400); let m = 0; for (const x of out) m = Math.max(m, Math.abs(x)); for (let i = 0; i < n; i++) out[i] = Math.tanh((H.run(out[i] / m) * 3 + G.run(out[i] / m) * .8) * 1.5); }
  let m = 0; for (const x of out) m = Math.max(m, Math.abs(x)); m = m || 1; const sat = Q.sat || G.sat; let e = 0; for (let i = 0; i < n; i++) { let x = out[i] / m; x = Math.tanh(x * sat) / Math.tanh(sat); out[i] = x * .9; e = Math.max(e * .9994, Math.abs(x)); if (i % STEP === 0) env[i / STEP] = e; } for (let i = 0; i < 200; i++) out[n - 1 - i] *= i / 200;
  return { d: out, env, len: n / SR, sounds: T };
}
