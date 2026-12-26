/** What they have learned about you. Every hiding place you use is remembered for the whole playthrough, and whatever is hunting
 *  you goes to the favourite first. It always lets you know that it has noticed before it does anything about it:
 *    used twice  -> it is checked first, and it may wait outside
 *    used again after that warning -> it is opened. Then the slate is clean. */
import { HUNTERS } from '../play/Baubles.js';
export class Habits {
  constructor(g) { this.g = g; this.warned = new Set(); g.bus.on('hiding', i => { if (!HUNTERS.some(([a]) => g[a].active)) return; const h = this.all, k = this.key(i); h[k] = Math.min(6, (h[k] || 0) + 1); this.last = k; g.store.tell({ hides: h }); }); }
  begin() { this.warned.clear(); this.next = 0; }
  get all() { return { ...(this.g.store.tale.hides || {}) }; }
  key(i) { const { g } = this; return Object.keys(g.areas).find(k => g.areas[k] === g.world) + ':' + i; }
  times(i) { return this.all[this.key(i)] || 0; }
  /** The place you have used most here, once it is a habit. -1 while there is none. */
  fav(min = 2) { const L = this.g.world.L.lockers || []; let best = -1, n = min - .5; L.forEach((_, i) => { const t = this.times(i) + (this.last === this.key(i) ? .1 : 0); if (t > n) { n = t; best = i; } }); return best; }
  /** Time for whoever is on its rounds to go and look there without being asked. */
  due(gap = 34) { const { g } = this; if (g.t < (this.next || 0)) return -1; const i = this.fav(); if (i < 0) return -1; this.next = g.t + gap / Math.max(.6, g.level.ears); return i; }
  /** Said once for each place, and always before it matters. */
  warn(i, who) { const k = this.key(i), { g } = this; if (this.times(i) < 2 || this.warned.has(k)) return; g.timer(.1, () => { this.warned.add(k); g.hud.hint(`${who} remembers this hiding place\nTry a different one next time`); g.timer(6, () => g.hud.hint('')); }); g.bus.emit('learned', i); }
  /** Warned, and in the same place again. */
  known(i) { return this.warned.has(this.key(i)) && this.times(i) > 2; }
  forget(i) { const h = this.all, k = this.key(i); delete h[k]; this.warned.delete(k); this.g.store.tell({ hides: h }); }
}
