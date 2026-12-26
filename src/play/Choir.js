/** The ones who were put away. They stand where they are left, facing you, and they are only ever nearer when you look back.
 *  They cannot kill anybody. What they do is take hold. */
import * as THREE from 'three';
import { B, rand } from '../core/util.js';
export class Choir {
  constructor(g) {
    this.g = g; this.on = false; this.pool = Array.from({ length: 7 }, (_, i) => { const o = new THREE.Group(), m = g.assets.models.choir.clone(); m.traverse(q => { if (q.isMesh) { q.material = g.assets.mat.get(q.material.name, 'dyn'); q.castShadow = q.receiveShadow = true; } }); o.add(m); const c = m.children, show = k => c.forEach((q, n) => { q.visible = n === k; }); show(i % 3); m.scale.setScalar(.92 + .05 * ((i * 5) % 4)); m.rotation.z = [.0, .07, -.05, .1, -.09, .03, -.03][i]; m.rotation.x = [.02, .10, -.03, .05, .12, 0, .07][i]; o.visible = false; g.r.scene.add(o); return { o, i, x: 0, y: 0, show, v: i % 3 }; });
  }
  /** spots: where they stand. hold: seconds they keep you. loud: how far off it is heard. pace: metres a second, unwatched. */
  begin(spots, o = {}) { this.end(); Object.assign(this, { on: true, hold: .8, loud: 0, pace: 1.7, near: 11, sting: 0, held: 0 }, o); spots.slice(0, this.pool.length).forEach((s, i) => { const e = this.pool[i], [x, y] = this.g.world.phys.resolve(...s, .22); Object.assign(e, { x, y, unseen: 0, moved: 0, path: null, think: rand(0, .5), step: 0, done: false, v: i % 3 }); e.show(e.v); this.#put(e); this.#turn(e); e.o.visible = true; }); }
  end() { this.on = false; for (const e of this.pool) e.o.visible = false; }
  #put(e) { e.o.position.copy(B(e.x, e.y, 0)); }
  #turn(e) { const p = this.g.player; e.o.rotation.y = Math.atan2(p.x - e.x, -p.y + e.y); }
  update(dt) {
    if (!this.on) return; const { g } = this, p = g.player, P = g.world.phys; this.sting -= dt; if (!p.enabled) return;
    for (const e of this.pool) {
      if (!e.o.visible) continue; const d = Math.hypot(p.x - e.x, p.y - e.y), seen = d < 13 && (g.onScreen(B(e.x, e.y, 1.0), .60) || g.onScreen(B(e.x, e.y, .4), .74));
      if (seen) { if (e.moved > .5 && d < 3.4 && this.sting <= 0) { this.sting = 5; g.audio.play('stingSoft', { vol: .8, rate: 1.1 }); p.shake = Math.max(p.shake, .5); } e.unseen = e.moved = 0; e.path = null; continue; }
      e.unseen += dt; if (e.unseen < .22 || d > this.near) continue; this.#turn(e); /* never standing as you left them, and within reach they reach */ { const v = d < 1.9 ? 1 : (e.i + Math.floor((e.gone = (e.gone || 0) + dt) / 1.3)) % 3; if (v !== e.v) { e.v = v; e.show(v); } }
      if (d < .72) { if (e.unseen > .55 && !this.held && !p.hidden && !e.done) this.#take(e); continue; }
      if ((e.think -= dt) <= 0) { e.think = .6; e.path = P.sees(e.x, e.y, p.x, p.y, .5) ? null : P.path(e.x, e.y, p.x, p.y, P.small).slice(1); } while (e.path?.length && Math.hypot(e.path[0][0] - e.x, e.path[0][1] - e.y) < .3) e.path.shift();
      const [tx, ty] = e.path?.[0] || [p.x, p.y], L = Math.hypot(tx - e.x, ty - e.y) || 1, m = Math.min(this.pace * dt, L); let x = e.x + (tx - e.x) / L * m, y = e.y + (ty - e.y) / L * m; [x, y] = P.resolve(x, y, .19); if (this.pool.some(q => q !== e && q.o.visible && Math.hypot(q.x - x, q.y - y) < .5 && Math.hypot(q.x - p.x, q.y - p.y) < d)) continue; e.x = x; e.y = y; e.moved += m; e.step += m; this.#put(e);
      if (e.step > .42) { e.step = 0; g.audio.play('step' + g.world.surface(e.x, e.y), { vol: .42, rate: 1.5 + Math.random() * .2, pos: B(e.x, e.y, .1), ref: 1.6 }); }
    }
  }
  /** Small hands, from behind. */
  async #take(e) {
    const { g } = this, p = g.player; e.done = true; this.held = 1; const could = p.canMove; p.canMove = false; p.torch.glitch = this.hold; p.shake = 1; g.audio.play('sting', { vol: .55 }); g.audio.play('breathIn', { vol: 1, rate: 1.5, pos: B(e.x, e.y, 1), ref: 1 }); for (let k = 0; k < 3; k++) g.audio.play('woodfit', { vol: .6, rate: 1.2 + k * .15, delay: k * .09 }); g.audio.speak('Stay.', 'pip', B(e.x, e.y, 1)); g.bus.emit('held', e); if (this.loud) g.bus.emit('noise', { x: e.x, y: e.y, loud: this.loud });
    await g.wait(this.hold); p.canMove = could; this.held = 0; e.o.visible = false; g.audio.play('drop', { vol: .8, rate: .8, pos: B(e.x, e.y, .2), ref: 1.6 });
  }
}
