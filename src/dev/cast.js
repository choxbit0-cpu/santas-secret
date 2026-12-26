import { Takes, key } from '../audio/takes.js';
/** Dev-only: renders recorded lines the way the game would play them, and measures them. */
export async function cast(g, rows) {
  const T = await g.assets.takes, out = []; for (const [who, text] of rows) {
    const t = T.list[key(who, text)]; if (!t) { out.push(who + ': no recording of "' + text + '"'); continue; } const c = new OfflineAudioContext(1, 44100 * Math.ceil(t[2] / .7 + 1.4), 44100), q = T.play(c, t, who, c.destination, Takes.rate(who) / 1); for (let i = 0; i < 100 && !q.M.env.length; i++) await new Promise(r => setTimeout(r, 20)); const b = await c.startRendering(), d = b.getChannelData(0), N = 1536, F = []; let r = 0, n = 0, m = 0, last = 0; for (let i = 0; i < d.length; i++) { const a = Math.abs(d[i]); m = Math.max(m, a); if (a > .01) { r += d[i] ** 2; n++; last = i; } }
    for (let i = 0; i + N * 2 < d.length; i += 1100) { let e = 0; for (let k = 0; k < N; k++) e += d[i + k] ** 2; if (e / N < 6e-4) continue; let bb = 0, bl = 0; for (let l = 116; l < 882; l++) { let s = 0, w = 0; for (let k = 0; k < N; k += 4) { s += d[i + k] * d[i + k + l]; w += d[i + k + l] ** 2; } const v = s / Math.sqrt(e / 4 * w + 1e-9); if (v > bb + .02) { bb = v; bl = l; } } if (bb > .6) F.push(44100 / bl); } F.sort((a, b) => a - b); const E = q.M.env[0]?.[1] || []; let up = 0; for (const v of E) if (v > .3) up++;
    out.push(`${who.padEnd(8)} ${(last / 44100).toFixed(1)}s (list ${t[2]}) loud ${(20 * Math.log10(Math.sqrt(r / (n || 1)))).toFixed(1)}dB peak ${m.toFixed(2)} pitch ${F.length > 3 ? Math.round(F[F.length >> 1]) : '-'} voiced ${F.length} mouth open ${Math.round(100 * up / (E.length || 1))}%  ${text.slice(0, 44)}`);
  } return out;
}
