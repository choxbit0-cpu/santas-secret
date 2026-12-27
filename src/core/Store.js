/** Settings, checkpoint saves, and the chapters they leave behind. Falls back to memory if storage is blocked. */
import { levelOf } from './Difficulty.js';
const mem = {};
const get = k => { try { return JSON.parse(localStorage.getItem(k)); } catch { return mem[k] ?? null; } };
const set = (k, v) => { mem[k] = v; try { localStorage.setItem(k, JSON.stringify(v)); } catch { /* private mode */ } };
export const DEFAULTS = { master: .9, music: .7, sfx: .9, voice: .9, sens: 1, fov: 72, bright: 1, subtitles: true, bob: true, invert: false, flashes: true, jumps: true, glide: true, dread: 1, quality: 'high', smooth: true, level: 'full', mic: null, hear: 1, guide: true };
export class Store {
  constructor(bus) { this.bus = bus; this.settings = { ...DEFAULTS, ...(get('ss.settings') || {}) }; }
  set(k, v) { this.settings[k] = v; if (k === 'level') this.run.low = Math.min(this.run.low, this.level); set('ss.settings', this.settings); this.bus.emit('settings', this.settings); }
  get level() { return levelOf(this.settings.level); }
  /** Outlines of the phrases the player taught it. */
  get words() { return get('ss.words'); }
  set words(v) { set('ss.words', v); }
  get save() { return get('ss.save'); }
  /** Which shift the running story belongs to; checkpoints are filed under it. */
  shift = 1;
  /** The attempt in progress. low: the easiest difficulty used in it. part: it did not begin at the start of the shift. */
  run = { low: 1, part: false };
  begin(id) { const s = this.save, on = id !== 'start' && s?.shift === this.shift; this.run = { low: on ? Math.min(s.low ?? 1, this.level) : this.level, part: on ? !!s.part : id !== 'start' }; }
  checkpoint(id, data = {}, quiet = false) {
    const was = this.save, s = { v: 1, shift: this.shift, id, data, at: Date.now(), ...this.run }; set('ss.save', s);
    // the first save of a beat is also kept as a chapter, exactly as the player walked into it
    if (id !== 'start' && (was?.id !== id || was?.shift !== this.shift)) { const M = this.marks, k = this.shift + ':' + id; if (!M[k] || M[k].part || !s.part) set('ss.marks', { ...M, [k]: s }); }
    if (!quiet) this.bus.emit('checkpoint', id);
  }
  get marks() { return get('ss.marks') || {}; }
  /** Makes a chapter the current save. data stands in when the chapter was never reached with this version of the game. */
  recall(shift, id, data) { const m = this.marks[shift + ':' + id]; set('ss.save', { v: 1, shift, id, data: m?.data ?? data, at: Date.now(), low: Math.min(m?.low ?? 1, this.level), part: m ? !!m.part : true }); }
  /** Things that outlive a playthrough: shifts unlocked, papers found, achievements, how earlier shifts went. */
  get progress() { return get('ss.progress') || { open: 1, papers: [] }; }
  note(o) { set('ss.progress', { ...this.progress, ...o }); this.bus.emit('noted', o); }
  clear() { set('ss.save', null); }
  /** What this one playthrough remembers: where you hide, and what you did about the others. Wiped by a new game. */
  get tale() { return get('ss.tale') || {}; }
  tell(o) { set('ss.tale', { ...this.tale, ...o }); }
  retell() { set('ss.tale', {}); }
}
