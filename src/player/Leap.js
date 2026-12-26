/** Space. On open floor a hop. Facing something low with floor behind it, over it goes: a hand on the edge and both legs after.
 *  There is no standing on things, so nowhere is safe up there, and it never gets you anywhere you could not have walked round to. */
import * as THREE from 'three';
import { B, clamp } from '../core/util.js';
const G = 9.6, UP = 2.5, R = .20, ease = (a, b, k) => { const q = clamp((k - a) / (b - a)); return q * q * (3 - 2 * q); };
const ray = new THREE.Raycaster();
export class Leap {
  constructor(p) { this.p = p; this.last = -99; this.told = 0; this.push = 0; this.stop(); }
  stop() { this.over = null; this.z = 0; this.v = 0; this.y = this.pitch = this.roll = 0; this.wait = 0; }
  get up() { return !!this.over || this.z > 0; }
  /** Colliders are only boxes. This asks the furniture itself whether there is anything standing on it. */
  clear(o) {
    const { p } = this, W = p.g.world.root, L = []; W.traverseVisible(m => { if (m.isMesh && !m.isSkinnedMesh && !m.material.transparent) L.push(m); }); const d = Math.hypot(o.x - p.x, o.y - p.y), dir = B(o.x - p.x, o.y - p.y, 0).normalize(); ray.far = d; ray.near = .05;
    for (const h of [o.top + .34, o.top + .75]) { ray.set(B(p.x, p.y, h), dir); if (ray.intersectObjects(L, false).length) return false; } return true;
  }
  #find(mx, my) { const { p } = this, L = Math.hypot(mx, my), a = p.yaw, fx = -Math.sin(a), fy = Math.cos(a), dx = L ? (fx * my + fy * mx) / L : fx, dy = L ? (fy * my - fx * mx) / L : fy, P = p.g.world.phys; return P.hop(p.x, p.y, dx, dy, { r: R, reach: p.speed > 2.4 ? .95 : .62 }); }
  update(dt, i, { mx, my, crouch }) {
    const { p } = this, g = p.g, a = g.audio; this.wait = Math.max(0, this.wait - dt); const free = p.enabled && p.canMove && !p.look && !p.tumble && !p.hidden && !p.override && !g.bench.active && !g.repair.active && !g.board.active && !g.stock.active && !g.choosing;
    if (this.over) { this.#climb(dt); return; }
    if (free && !this.z && !this.wait && !crouch && i.hit('Space')) {
      const o = this.#find(mx, my); if (o && this.clear(o)) { const d = Math.hypot(o.x - p.x, o.y - p.y), slow = p.tired || p.stam < .12; this.over = { ...o, x0: p.x, y0: p.y, t: 0, T: (.40 + .17 * d) * (slow ? 1.5 : p.speed > 2.4 ? .86 : 1), side: Math.random() < .5 ? 1 : -1, n: 0 }; p.vx = p.vy = 0; p.stam = Math.max(0, p.stam - .2); this.told = 9; p.kick(-.5, -.3, 0); a.play('tap', { vol: .8, rate: .7 }); if (slow) a.play('gasp', { vol: .4, wet: .05 }); g.bus.emit('vault', o); }
      else { this.v = UP; this.z = .001; p.stam = Math.max(0, p.stam - .06); p.kick(-.45, .1, 0); }
    }
    if (this.z > 0) { this.v -= G * dt; this.z += this.v * dt; if (this.z <= 0) this.#land(.7); this.y = Math.max(0, this.z); }
    /* leaning on something you could get over: say so, a few times */ if (free && this.told < 3 && my > 0 && p.speed < .5 && !crouch) { this.push += dt; if (this.push > .45) { this.push = -6; if (this.#find(0, 1)) { this.told++; g.hud.hint('Space to climb over'); g.timer(3, () => g.hud.hint('')); } } } else if (this.push > 0) this.push = 0;
  }
  #climb(dt) {
    const { p } = this, o = this.over, a = p.g.audio; o.t += dt; const k = Math.min(1, o.t / o.T), s = ease(.02, .98, k) * .7 + k * .3; p.x = o.x0 + (o.x - o.x0) * s; p.y = o.y0 + (o.y - o.y0) * s; p.vx = p.vy = 0;
    this.y = (o.top * .58 + .10) * ease(0, .36, k) * (1 - ease(.60, .98, k)); this.pitch = -.20 * Math.sin(Math.PI * Math.min(1, k * 1.15)) + .05 * Math.sin(Math.PI * k * 2); this.roll = o.side * .11 * Math.sin(Math.PI * k); if (k > .42 && !o.n) { o.n = 1; a.play('step' + p.g.world.surface(o.x0, o.y0), { vol: .3, rate: 1.25 }); }
    if (k >= 1) { const w = Math.hypot(o.x - o.x0, o.y - o.y0) || 1; p.vx = (o.x - o.x0) / w * 2; p.vy = (o.y - o.y0) / w * 2; this.over = null; this.pitch = this.roll = 0; this.last = p.g.t; this.#land(1); }
  }
  #land(loud) { const { p } = this, g = p.g; if (loud === 1) g.bus.emit('landed'); this.z = this.y = this.v = 0; this.wait = .16; p.kick(-.85 * loud, .30, .2 * (Math.random() - .5)); p.stepD = 0; g.audio.play('step' + g.world.surface(p.x, p.y), { vol: .75 * loud, rate: .82, wet: .12 }); g.audio.play('drop', { vol: .22 * loud, rate: 1.3 }); g.bus.emit('noise', { x: p.x, y: p.y, loud: .85 * loud }); }
}
