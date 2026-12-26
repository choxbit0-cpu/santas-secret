/** Whole sentences. Only ever the browser's own listener that works on this computer: if it has none, or would have to send
 *  the sound away to understand it, this stays shut and the taught phrases do the job instead. */
const LANG = 'en-US', ASK = { langs: [LANG], processLocally: true }, late = (p, s) => Promise.race([p, new Promise(r => setTimeout(r, s * 1000, null))]);
export class Ears {
  constructor(g) { this.g = g; this.state = 'unknown'; this.want = false; this.R = globalThis.SpeechRecognition; }
  get ready() { return this.state === 'ready'; }
  /** none: this browser cannot. get: it could, once it has fetched its English. ready: it can. */
  async look() { const { R } = this; if (this.state !== 'unknown') return this.state; let a = null; try { if (R?.available && 'processLocally' in R.prototype) a = await late(R.available(ASK), 3); } catch { /* then it cannot */ } return this.state = a === 'available' ? 'ready' : a === 'downloadable' || a === 'downloading' ? 'get' : 'none'; }
  async fetch() { try { if (await this.R.install(ASK)) this.state = 'ready'; } catch { /* no harm done */ } if (this.ready && this.g.mic.on) this.start(); return this.ready; }
  async start() { this.want = true; if (await this.look() === 'ready' && this.want) this.#open(); }
  stop() { this.want = false; const r = this.r; this.r = null; try { r?.abort(); } catch { /* it had stopped already */ } }
  #open() {
    if (this.r || !this.want) return; const r = new this.R(); r.processLocally = true; if (r.processLocally !== true) { this.state = 'none'; return; } this.r = r; r.lang = LANG; r.continuous = true; r.interimResults = true; r.maxAlternatives = 1; let done = -1;
    r.onresult = e => { for (let i = e.resultIndex; i < e.results.length; i++) { const q = e.results[i], text = q[0].transcript.trim(); if (!text || i <= done) continue; if (this.take(text, q.isFinal) || q.isFinal) done = i; } };
    r.onerror = e => { if (/not-allowed|service|language/.test(e.error)) { this.state = 'none'; this.want = false; } };
    r.onend = () => { if (this.r === r) this.r = null; if (this.want) setTimeout(() => this.#open(), 400); };
    const t = this.g.mic.stream?.getAudioTracks()[0]; try { t ? r.start(t) : r.start(); } catch { try { r.start(); } catch { this.r = null; } }
  }
  /** Hands on what was said, unless it was the game talking. True once somebody has done something about it. */
  take(text, final) {
    const { g } = this; if (this.study) { this.study(text); return false; } if (g.state !== 'play') return false; const a = text.toLowerCase().replace(/[^a-z ]/g, ''), b = (g.lastSaid?.t > performance.now() - 6000 ? g.lastSaid.text : '').toLowerCase().replace(/[^a-z ]/g, ''); if (b && a.length > 3 && b.includes(a)) return false; const h = { text, final, done: false }; g.bus.emit('heard', h); return h.done;
  }
}
