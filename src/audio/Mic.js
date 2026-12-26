/** The player's own voice. Loudness, when they are talking, a few phrases, and the last things they said.
 *  Everything happens here: no sound leaves the page, none is written down, and it is all gone when the page is. */
import { clamp } from '../core/util.js';
import { Pupil } from './listen.js';
const SR = 22050, KEEP = SR * 6, TAP = `registerProcessor('tap', class extends AudioWorkletProcessor { constructor() { super(); this.b = new Float32Array(1024); this.n = 0; } process(i) { const d = i[0][0]; if (d) for (const v of d) { this.b[this.n++] = v; if (this.n === 1024) { this.port.postMessage(this.b.slice()); this.n = 0; } } return true; } })`;
export class Mic {
  constructor(g) { this.g = g; this.state = 'off'; this.clips = []; this.words = new Pupil(g.store.words); this.reset(); }
  reset() { this.loud = 0; this.talking = false; this.ring = new Float32Array(KEEP); this.at = 0; this.floor = null; this.first = []; this.ref = null; this.lev = undefined; this.run = this.gap = 0; this.hp = [0, 0]; this.acc = 0; this.sum = 0; this.cnt = 0; this.peak = this.top = 0; this.since = 0; }
  get on() { return this.state === 'on'; }
  /** Whether the browser would let us in without asking. */
  async allowed() { try { return (await navigator.permissions.query({ name: 'microphone' })).state === 'granted'; } catch { return false; } }
  async start() {
    if (this.on) return true; if (!navigator.mediaDevices?.getUserMedia) { this.state = 'none'; return false; } this.state = 'asking';
    try { const st = this.stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: false } }), c = this.ctx = new (window.AudioContext || window.webkitAudioContext)(), src = c.createMediaStreamSource(st), mute = c.createGain(); mute.gain.value = 0; mute.connect(c.destination); this.reset(); c.resume(); let n; try { const u = URL.createObjectURL(new Blob([TAP], { type: 'text/javascript' })); await c.audioWorklet.addModule(u); URL.revokeObjectURL(u); n = new AudioWorkletNode(c, 'tap'); n.port.onmessage = e => this.#live(e.data, c.sampleRate); } catch { n = c.createScriptProcessor(1024, 1, 1); n.onaudioprocess = e => this.#live(e.inputBuffer.getChannelData(0), c.sampleRate); } src.connect(n); n.connect(mute); this.node = n; st.getAudioTracks()[0].onended = () => this.stop('lost'); this.state = 'on'; this.g.ears.start(); return true; } catch (e) { this.stop(e?.name === 'NotFoundError' ? 'none' : 'denied'); return false; }
  }
  stop(state = 'off') { this.g.ears.stop(); this.stream?.getTracks().forEach(t => { t.onended = null; t.stop(); }); this.ctx?.close().catch(() => { }); this.stream = this.ctx = this.node = null; this.state = state; this.clips = []; this.reset(); }
  /** Deaf unless the game is being played, or somebody is setting it up. */
  get awake() { return this.g.state === 'play' || !!this.study; }
  #live(d, sr) { if (this.awake) this.feed(d, sr); else if (this.loud || this.talking) { this.loud = 0; this.talking = false; this.run = 0; } }
  /** Takes in the next stretch of sound, whoever it comes from. */
  feed(d, sr) {
    const step = sr / SR; let s = 0, n = 0; for (const v of d) { this.sum += v; this.cnt++; this.acc++; if (this.acc < step) continue; this.acc -= step; let x = this.sum / this.cnt; this.sum = this.cnt = 0; /* rumble */ const [px, py] = this.hp, y = .972 * (py + x - px); this.hp = [x, y]; this.ring[this.at++ % KEEP] = y; s += y * y; n++; } if (n) this.#level(10 * Math.log10(s / n + 1e-9), n);
  }
  #level(db, n) {
    const { g } = this, dt = n / SR; if (this.floor === null) { this.first.push(db); if (this.first.length > 12) this.floor = clamp(this.first.sort((a, b) => a - b)[4], -78, -30); return; }
    this.floor = clamp(this.floor + (db - this.floor) * (db < this.floor ? .12 : this.talking ? .0006 : .004), -78, -28); /* out of loud speakers the game would be hearing itself */ const own = clamp((g.audio.out() + 32) * .5, 0, 12), bar = Math.max(this.floor + 9, -60) + own - (g.store.settings.hear - 1) * 14; this.ref ??= bar + 18; this.ref = clamp(this.ref, bar + 9, bar + 36);
    const x = db - bar, hot = x > 0; /* a fifth of a second of it, so that one hard consonant is not a shout */ this.lev = this.lev === undefined || !hot && !this.talking ? db : 10 * Math.log10(10 ** (this.lev / 10) * .82 + 10 ** (db / 10) * .18); const v = Math.min(this.lev, db + 6), k = !hot ? 0 : v < this.ref ? .12 + .48 * clamp((v - bar) / (this.ref - bar)) : .6 + .4 * clamp((v - this.ref - 2) / 12); /* what counts as your usual voice: learnt quickly while you are trying it out, slowly once you have reasons to shout */ if (hot && x > 5) this.ref += (db - this.ref) * (this.study ? .04 : .002) * (db > this.ref ? 2.4 : .5); this.run = hot ? this.run + 1 : Math.max(0, this.run - 2); this.loud = this.talking || this.run > 3 ? Math.max(k, this.loud * .84) : this.loud * .84; if (this.loud < .02) this.loud = 0;
    if (!this.talking) { if (this.run >= 4) { this.talking = true; this.from = Math.max(0, this.at - n * 7); this.gap = 0; this.peak = this.top = k; this.since = 9; } else return; }
    this.peak = Math.max(this.peak, k); this.top = Math.max(this.top, k); this.since += dt; if (this.since >= .5 && this.peak > .05) { this.since = 0; g.bus.emit('voice', { loud: this.peak }); this.peak = 0; } this.gap = hot ? 0 : this.gap + dt; const len = (this.at - this.from) / SR; if (this.gap > .36 || len > 4.6) this.#end(len - this.gap);
  }
  #end(sec) {
    this.talking = false; this.run = 0; if (sec < .16) return; const n = Math.min(KEEP - 1, (sec + .06) * SR | 0), d = new Float32Array(n); for (let i = 0; i < n; i++) d[i] = this.ring[(this.from + i) % KEEP]; const loud = this.top, own = this.g.audio.mimicking;
    setTimeout(() => { const said = { sec, loud, d, id: null }; if (this.study) { this.study(said); return; } if (sec < 3.6) said.id = this.words.hear(d); if (!own && sec > .26 && sec < 2.8 && loud > .34) { said.clip = this.keep(d, said.id); } this.g.bus.emit('said', said); }, 0);
  }
  /** Remembers how it sounded, for later. */
  keep(d, id) { let m = 0; for (const v of d) m = Math.max(m, Math.abs(v)); const c = { d: d.map(v => v / (m || 1) * .85), id, t: this.g.t }, f = SR * .02 | 0; for (let i = 0; i < f; i++) { c.d[i] *= i / f; c.d[c.d.length - 1 - i] *= i / f; } this.clips.push(c); if (this.clips.length > 10) this.clips.shift(); return c; }
}
