/** The Forgotten on his rail. He keeps his distance, slides off when he is approached, and always points at the other one.
 *  Torchlight hurts him: hold it on him and he shakes the rail, and the noise brings what he is warning you about. */
import * as THREE from 'three';
import { B, clamp, damp, rand } from '../core/util.js';
/** The hoist rail as a graph: points it passes over, and which of them join. */
const N = [[-12, .9], [-8.5, .9], [-4.5, .9], [-1, .9], [3.0, .9], [5.8, .9], [9.0, .9], [-8.5, 4.6], [-8.5, 6.2], [5.8, 4.8], [9.4, -3.4], [9.4, -5.2], [3.0, -3.4], [3.0, -6.0], [-3.9, 5.45], [-3.9, 3.45], [-3.9, 7.4], [-.8, 3.45], [-.8, 5.45], [-.8, 7.4], [2.2, 3.45], [2.2, 5.45], [2.2, 7.0], [-4.5, -3.4]];
const E = [[0, 1], [1, 2], [2, 3], [3, 4], [4, 5], [5, 6], [1, 7], [7, 8], [5, 9], [6, 10], [10, 11], [4, 12], [12, 13], [14, 15], [14, 16], [15, 17], [17, 20], [14, 18], [18, 21], [16, 19], [19, 22], [20, 21], [21, 22], [8, 14], [3, 17], [2, 23]];
const LINK = N.map((_, i) => E.filter(e => e.includes(i)).map(e => e[0] === i ? e[1] : e[0]));
export class Haunt {
  constructor(g, body) { this.g = g; this.n = body; this.active = false; this.route = []; this.held = 0; this.trolley = 0; }
  begin(node) { this.active = true; this.node = node; this.route = []; this.held = 0; this.calm = 0; this.fixed = false; const p = this.g.player; this.n.hang(...N[node], Math.atan2(p.x - N[node][0], -p.y + N[node][1])); this.n.speed = 0; this.n.hugT = this.n.hug = 0; this.n.visible = true; }
  end() { this.active = false; this.n.visible = false; this.n.point = null; this.n.speed = 0; }
  dist() { const [x, y] = this.n.xy, p = this.g.player; return Math.hypot(x - p.x, y - p.y); }
  static at(i) { return N[i]; }
  /** A rail behind a closed shutter is no use to him. */
  #shut(a, b) { const w = this.g.world, cut = (n, x) => !w.isOpen(n) && x.includes(a) && x.includes(b); return cut('bench', [2, 23]) || cut('rec', [3, 17]) || cut('fit', [8, 14]); }
  /** Rail distances from the point he is at, never passing within arm's reach of the player. */
  #reach() { const p = this.g.player, D = { [this.node]: 0 }, from = {}, q = [this.node]; while (q.length) { q.sort((a, b) => D[a] - D[b]); const a = q.shift(); for (const b of LINK[a]) { if (this.#shut(a, b)) continue; const mx = (N[a][0] + N[b][0]) / 2, my = (N[a][1] + N[b][1]) / 2; if (Math.hypot(N[b][0] - p.x, N[b][1] - p.y) < 3 || Math.hypot(mx - p.x, my - p.y) < 2.2) continue; const d = D[a] + Math.hypot(N[a][0] - N[b][0], N[a][1] - N[b][1]); if (d < (D[b] ?? 1e9)) { D[b] = d; from[b] = a; q.push(b); } } } return { D, from }; }
  /** Slides to a point on the rail. */
  goto(node) { const { from } = this.#reach(); if (node !== this.node && !(node in from)) return false; const r = []; for (let n = node; n !== this.node; n = from[n]) r.unshift(n); this.route = r; return r.length > 0; }
  /** Somewhere seven to fourteen metres off, in the open if he can. */
  flee(near = 7, far = 14) { const p = this.g.player, { D } = this.#reach(), S = this.g.world.phys; let best = -1, bs = -1e9; for (const k of Object.keys(D).map(Number)) { if (k === this.node) continue; const d = Math.hypot(N[k][0] - p.x, N[k][1] - p.y), s = (d >= near && d <= far ? 6 : -Math.abs(d - near)) + (S.sees(p.x, p.y, ...N[k], 1.8) ? 3 : 0) - D[k] * .15 + rand(0, 1); if (s > bs) { bs = s; best = k; } } return best >= 0 && this.goto(best); }
  beam() { const p = this.g.player, [x, y] = this.n.xy, d = this.dist(); if (!p.lit || d > 13) return 0; const f = [p.lag.x, -p.lag.z], L = Math.hypot(...f) || 1, c = ((x - p.x) * f[0] + (y - p.y) * f[1]) / (d * L); return c < .93 || !this.g.world.phys.sees(p.x, p.y, x, y, 1.6) ? 0 : clamp((c - .93) / .04); }
  #slide(dt) {
    if (!this.route.length) { this.n.speed = damp(this.n.speed, 0, 3, dt); return; } const n = this.n, [tx, ty] = N[this.route[0]], [x, y] = n.xy, dx = tx - x, dy = ty - y, d = Math.hypot(dx, dy), v = this.dist() < 4 ? 3.6 : 2.1; n.speed = damp(n.speed, v, 2.4, dt); const m = Math.min(d, n.speed * dt); if (d > 1e-3) { n.root.position.x += dx / d * m; n.root.position.z -= dy / d * m; } if (d < .05) { this.node = this.route.shift(); if (!this.route.length) this.g.bus.emit('hung', this); }
    this.trolley -= dt * n.speed; if (this.trolley <= 0) { this.trolley = 1.1; this.g.audio.play('trolley', { vol: .55, rate: rand(.85, 1.05), pos: B(...n.xy, 3), ref: 3 }); }
  }
  update(dt) {
    if (!this.active) return; const { n, g } = this, p = g.player, d = this.dist(), proto = g.clock; n.turnTo(p.x, p.y, 1.6, dt); n.look.w = 1; n.look.target = () => g.r.camera.position; n.point = proto.n.visible && (proto.active || this.fixed) ? () => proto.n.world('torso') : null; this.#slide(dt); if (this.fixed) return;
    this.calm -= dt; if (!this.route.length && this.calm <= 0) { if (d < 4.6 || d > 16) { this.calm = 1; this.flee(); } }
    // the light
    const b = this.beam(); this.held = clamp(this.held + (b > .3 ? dt : -dt * .8), 0, 3); if (this.held > .5 && !this.warned) { this.warned = true; g.bus.emit('hauntLit', this); g.audio.play('throat', { vol: .8, pos: n.world('head'), ref: 3 }); } if (this.held < .1) this.warned = false; if (this.held > 1.5) { this.held = 0; n.rattle = 1.6; g.audio.play('railRattle', { vol: 1, pos: B(...n.xy, 3), ref: 5 }); g.bus.emit('noise', { x: p.x, y: p.y, loud: 2.4, rail: true }); g.bus.emit('rattled', this); this.calm = 1.6; g.timer(1.5, () => { if (this.active) this.flee(); }); }
    this.br = (this.br ?? 3) - dt; if (this.br <= 0) { this.br = rand(4, 8); if (d < 9) g.audio.play('throat', { vol: .35, rate: rand(.8, 1), pos: n.world('neck'), ref: 1.8 }); }
  }
}
