/** The recorded lines: one file with all of them end to end, and a list of where each begins. Santa, the loudspeaker and the thing he turns
 *  into are the same recording, treated differently when it is played. A line nobody recorded is said by the machine in speech.js instead. */
const TAKE = { santa: 'santa', monster: 'santa', pa: 'santa', whisper: 'whisper', marnie: 'marnie', tobias: 'tobias', pip: 'pip', wren: 'wren' };
export const key = (who, text) => TAKE[who] + '|' + text.toLowerCase().replace(/[^a-z0-9]/g, '');
/** r: how fast it is played, under: a second throat below the first, grit: how much of a rattle there is in it. */
const HOW = { santa: { r: 1, vol: 1 }, monster: { r: .8, under: .74, uv: .6, grit: .34, drive: 3.2, top: 4600, vol: .66 }, pa: { r: 1.03, vol: .55, horn: true, drive: 4 }, whisper: { r: 1, vol: 1.65 }, marnie: { r: 1, vol: .82 }, tobias: { r: 1, vol: .85 }, pip: { r: 1, vol: .82 }, wren: { r: 1, vol: .7 } };
const curve = k => Float32Array.from({ length: 512 }, (_, i) => { const x = i / 255.5 - 1; return Math.tanh(x * k) / Math.tanh(k); });
export class Takes {
  constructor(list, data) { this.list = list; this.data = data; this.miss = new Set(); }
  find(who, text) { const t = this.list[key(who, text)]; if (!t) this.miss.add(who + ': ' + text); return t || null; }
  /** Nobody says a thing exactly the same way twice. */
  static rate(who) { return HOW[who].r * (1 + (Math.random() - .5) * .028); }
  /** Plays it into out. Returns { stop, env } where env fills in as soon as it has been unpacked. */
  play(c, t, who, out, r) {
    const H = HOW[who], M = { env: [], t: c.currentTime }, live = []; let over = false; const g = c.createGain(); g.gain.value = H.vol; g.connect(out);
    c.decodeAudioData(this.data.slice(t[0], t[0] + t[1])).then(b => {
      if (over) return; let to = g; const add = n => { n.connect(to); to = n; }; /* built from the ear backwards */
      if (H.top) { const f = c.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = H.top; add(f); }
      /* a person in a room, not a microphone: some chest, no fizz on the s, and never quite the same twice */ if (!H.top && !H.horn) for (const [type, f, q, gain] of [['highshelf', 6200, .7, -5 - Math.random() * 2], ['peaking', 210 + Math.random() * 60, .9, 2.2], ['peaking', 2900, 1.1, -2.4]]) { const n = c.createBiquadFilter(); n.type = type; n.frequency.value = f; n.Q.value = q; n.gain.value = gain; add(n); } if (H.horn) for (const [type, f, q, gain] of [['lowpass', 3300, .7], ['peaking', 1650, 1.1, 9], ['highpass', 480, .8]]) { const n = c.createBiquadFilter(); n.type = type; n.frequency.value = f; n.Q.value = q; if (gain) n.gain.value = gain; add(n); }
      if (H.drive) { const s = c.createWaveShaper(); s.curve = curve(H.drive); add(s); }
      if (H.grit) { const a = c.createGain(), o = c.createOscillator(), d = c.createGain(); a.gain.value = 1 - H.grit; o.type = 'triangle'; o.frequency.value = 27 + Math.random() * 7; d.gain.value = H.grit; o.connect(d).connect(a.gain); add(a); o.start(); live.push(o); o.stop(c.currentTime + b.duration / r + 1.2); }
      const at = c.currentTime + .015, one = (k, v, late = 0) => { const s = c.createBufferSource(), q = c.createGain(); s.buffer = b; s.playbackRate.value = r * k; if (!H.horn) { /* the pitch wanders and sinks at the end of the breath, and the pace with it */ const N = Math.max(3, Math.ceil(b.duration * 5)), V = new Float32Array(N), h = Math.random() * 6; for (let i = 0; i < N; i++) { const x = i / (N - 1); V[i] = r * k * (1 + .013 * Math.sin(h + i * .9) + .008 * Math.sin(h * 2 + i * 2.3) + .012 * (.5 - x)); } s.playbackRate.setValueCurveAtTime(V, at + late, Math.max(.1, b.duration / r)); } q.gain.value = v; s.connect(q).connect(to); s.start(at + late); live.push(s); }; one(1, 1); if (H.under) one(H.under, H.uv, .02);
      const d = b.getChannelData(0), n = b.sampleRate / 200.45 * r, E = new Float32Array(Math.ceil(d.length / n)); let m = 1e-4, e = 0; for (let i = 0; i < E.length; i++) { let s = 0; const a = i * n | 0, z = Math.min(d.length, a + n | 0); for (let j = a; j < z; j += 3) s = Math.max(s, Math.abs(d[j])); e = Math.max(s, e * .86); E[i] = e; m = Math.max(m, e); } for (let i = 0; i < E.length; i++) E[i] /= m; M.env.push([at, E]);
    }).catch(() => { });
    return { M, stop() { over = true; for (const s of live) try { s.stop(c.currentTime + .06); } catch { /* already over */ } } };
  }
}
