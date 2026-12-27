/** What you are meant to be doing, and where. Keeps the list of jobs, and hangs a small gold star over the next one. The star goes round
 *  corners: it waits at the furthest part of the way that you can see, so walking towards it always gets you there. */
import * as THREE from 'three';
import { B, damp, clamp } from '../core/util.js';
import { WAY } from './way.js';
const kin = t => t.split(':')[0];
export class Guide {
  constructor(g) { this.g = g; g.hud.guide = this; this.p = new THREE.Vector3(); this.begin(); }
  begin() { this.log = []; this.text = this.left = ''; this.aim = undefined; this.re = 0; this.on = false; this.ask = 0; this.row = null; }
  /** Something was cut short, so whatever was being done has not been done. */
  drop() { this.cut = this.g.t; this.left = ''; }
  get area() { const { g } = this; return Object.keys(g.areas).find(k => g.areas[k] === g.world); }
  find(t) { return WAY[this.area]?.find(([r]) => r.test(t)) || null; }
  /** Called by the hud whenever the objective changes. Gives back the job that this finished, if it finished one. */
  next(t) {
    const was = this.text || this.left; this.re = 0; if (!t) { if (this.text) this.left = this.cut === this.g.t ? '' : this.text; this.text = ''; return null; }
    this.text = t; this.left = ''; this.row = this.find(t); const L = this.log, aside = this.row?.[3]?.aside, old = L.find(j => kin(j.t) === kin(was)); let did = null; if (was && kin(was) !== kin(t) && !aside && old) { old.done = true; did = was; }
    const again = L.findIndex(j => kin(j.t) === kin(t)); if (again >= 0) L.splice(again, 1); L.push({ t, done: false }); if (this.g.player?.rush) did = null; return did;
  }
  get how() { return this.row?.[2] || ''; }
  /** Overrules the table: a place, a list of them, or null to go back to it. */
  point(to) { this.aim = to; this.re = 0; }
  #place(q) {
    const { g } = this, I = g.inter.list; if (typeof q === 'function') q = q(g); if (!q) return null; if (Array.isArray(q)) return { v: B(...q), id: null };
    const at = o => o.pos.isVector3 ? o.pos : o.pos(), ok = o => o && (!o.when || o.when()); if (!q.endsWith('*')) { const o = I.get(q); return ok(o) ? { v: at(o).clone(), id: q } : null; }
    let best = null, bd = 1e9; const k = q.slice(0, -1); for (const [id, o] of I) { if (!id.startsWith(k) || !ok(o)) continue; const v = at(o), d = Math.hypot(v.x - g.player.x, v.z + g.player.y) - (id === this.id ? .6 : 0); if (d < bd) { bd = d; best = { v: v.clone(), id }; } } return best;
  }
  target() { const { aim } = this; if (aim === null) return null; const L = aim !== undefined ? (typeof aim === 'string' || typeof aim === 'function' || typeof aim[0] === 'number' ? [aim] : aim) : this.text ? this.row?.[1] : null; for (const q of L || []) { const r = this.#place(q); if (r) return r; } return null; }
  #plan() {
    const { g } = this, p = g.player, T = this.target(); this.id = T?.id; if (!T) { this.goal = null; return; } const P = g.world.phys, x = T.v.x, y = -T.v.z, far = Math.hypot(x - p.x, y - p.y), near = this.aim === undefined ? this.row?.[3]?.near : 0; if (near && far < near) { this.goal = null; return; }
    const see = (a, b) => P.sees(p.x, p.y, a, b, 1.15), W = P.way(p.x, p.y, x, y, this.aim === undefined && this.row?.[3]?.low); let len = 0, lx = p.x, ly = p.y; for (const [a, b] of W) { len += Math.hypot(a - lx, b - ly); lx = a; ly = b; } len += Math.hypot(x - lx, y - ly);
    /* in the open, or nearly there: hang it on the thing itself */ if (!W.length || far < 1.5 || (see(x + (p.x - x) / far * .5, y + (p.y - y) / far * .5) && len < far * 1.35)) { this.goal = T.v.clone(); this.goal.y += .34; this.len = W.length ? len : far; return; }
    let k = 0; for (let i = W.length - 1; i > 0; i--) if (see(...W[i])) { k = i; break; } const [a, b] = W[Math.max(k, Math.min(3, W.length - 1))]; this.goal = B(a, b, P.low(a, b, .24) ? .55 : 1.15); this.len = len;
  }
  update(dt) {
    const { g } = this, p = g.player, s = g.store.settings; if (g.input.hit('KeyH')) { this.ask = g.t + 8; g.audio.play('chime', { vol: .2, rate: 1.3 }); }
    if ((this.re -= dt) <= 0) { this.re = .35; this.#plan(); } const show = this.goal && p.enabled && (s.guide || g.t < this.ask || g.story.no === 7) && !g.hiding.active && !g.bench.active && !g.repair.active && !g.board.active && !g.stock.active && !p.tumble && !(g.inter.cur && g.inter.cur === this.id);
    if (!show) { if (this.on) { this.on = false; g.hud.star(null); } return; } if (!this.on) { this.on = true; this.p.copy(this.goal); } const k = 1 - Math.exp(-7 * dt); this.p.lerp(this.goal, k);
    const c = g.r.camera, v = this.p.clone(); v.y += .03 * Math.sin(g.t * 2.4); v.applyMatrix4(c.matrixWorldInverse); const back = v.z > -.05, t = Math.tan(c.fov * Math.PI / 360), d = Math.max(.05, Math.abs(v.z)); let x = v.x / (d * t * c.aspect), y = v.y / (d * t); /* behind you, or out of the picture: along the edge, pointing */
    let out = back || Math.abs(x) > .88 || Math.abs(y) > .74; if (out) { if (back) { x = Math.sign(v.x || 1) * Math.max(Math.abs(x), 1.2); y = clamp(y, -.3, .3); } const m = Math.max(Math.abs(x) / .88, Math.abs(y) / .74); x /= m; y /= m; } g.hud.star([x * .5 + .5, .5 - y * .5], this.len, out ? Math.atan2(-y, x * c.aspect) : null, p.rush || g.fear > .6);
  }
}
