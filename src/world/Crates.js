/** Presents big enough to sit in. Santa's own rooms have no lockers, but there is always one more present than there ought to be.
 *  While they are out, the room answers the same questions as the rooms that do have lockers. */
import * as THREE from 'three';
import { B, damp, rand } from '../core/util.js';
const W = 2.05, H = 2.1, TOP = .34 * H;
export const HALL = [[-11.7, 4.2, -Math.PI / 2 - .2], [1.2, 7.7, Math.PI - .15], [12.0, -2.2, Math.PI / 2 + .1], [-6.4, -7.0, .15]];
export const SHELVES = [[12.2, 3.3, Math.PI / 2], [-2.5, -4.9, -Math.PI / 2], [1.4, -8.1, .1], [-.7, 8.05, Math.PI - .1]];
export class Crates {
  constructor(g) { this.g = g; this.out = []; }
  /** list: [x, y, facing]. Call after the room has been reset. */
  place(list) {
    this.clear(); const { g } = this, w = this.w = g.world, M = g.areas.works; w.L.lockers = list.map(q => [...q]); w.hideText = 'Climb into the present'; w.crate = true; w.locker = (i, to, s = .25) => { const u = this.out[i]; u.to = to; u.s = s; };
    this.out = list.map(([x, y, f]) => { const o = new THREE.Group(), box = M.make('present'), lid = M.make('present_lid'); box.scale.set(W, H, W); lid.scale.set(W, 1.9, W); o.add(box, lid); o.position.copy(B(x, y)); o.rotation.y = f + Math.PI; w.root.add(o); return { o, lid, a: 0, to: 0, s: .25, up: 0, box: w.phys.add([x, y, .4, .96, .86, .8, f]) }; }); w.phys.rebuild();
  }
  clear() { const w = this.w; for (const c of this.out) { c.o.removeFromParent(); w.phys.remove(c.box); } this.out = []; if (w) { delete w.L.lockers; delete w.locker; delete w.hideText; delete w.crate; } this.w = null; }
  /** A small jolt, seen from outside. */
  bump(i) { const c = this.out[i]; if (c) c.kick = 1; }
  update(dt) {
    if (!this.w) return; const { g } = this, near = g.warden.atDoor || g.sentry.atDoor; this.out.forEach((c, i) => { c.a += Math.sign(c.to - c.a) * Math.min(Math.abs(c.to - c.a), dt / c.s); const inn = g.hiding.at === i; c.up = damp(c.up, inn && c.to < .5 ? near ? .115 : .17 : 0, near ? 9 : 4, dt); c.kick = Math.max(0, (c.kick || 0) - dt * 3); const k = c.a * c.a * (3 - 2 * c.a); c.lid.position.set(0, TOP + c.up + k * .62 + Math.sin(c.kick * 9) * .02 * c.kick, -k * .55); c.lid.rotation.x = -k * 1.15; c.o.rotation.z = Math.sin(c.kick * 21) * .03 * c.kick; });
  }
}
