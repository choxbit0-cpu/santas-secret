/** Path following shared by newer enemies: replans as the goal moves and looks ahead so corners are cut cleanly. */
import { damp } from '../core/util.js';
export class Walker {
  constructor(g, body) { this.g = g; this.n = body; this.path = []; this.re = 0; }
  reset() { this.path = []; this.re = 0; this.gx = this.gy = undefined; }
  #clear(x0, y0, x1, y1, P) { const d = Math.hypot(x1 - x0, y1 - y0), n = Math.ceil(d / .16); for (let i = 1; i <= n; i++) if (!P.free(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n)) return false; return true; }
  /** One step towards (x, y). True once there is nowhere further to go. gait: speed multiplier for the moment. */
  go(x, y, speed, rate, dt, gait = 1) {
    speed *= this.g.level.pace;
    const n = this.n, P = this.g.world.phys, [px, py] = n.xy; this.re -= dt; if (this.re <= 0 || Math.hypot((this.gx ?? 99) - x, (this.gy ?? 99) - y) > .6) { this.re = .32; this.path = P.path(px, py, x, y); this.path.shift(); this.gx = x; this.gy = y; } while (this.path.length && Math.hypot(this.path[0][0] - px, this.path[0][1] - py) < .24) this.path.shift(); if (!this.path.length) { n.speed = damp(n.speed, 0, 9, dt); n.turning = 0; return true; }
    let k = 0; for (let i = Math.min(this.path.length - 1, 8); i > 0; i--) if (this.#clear(px, py, ...this.path[i], P)) { k = i; break; } const [tx, ty] = this.path[k], left = n.turn(n.yawTo(tx, ty), rate, dt), v = left > 1.1 ? 0 : speed * (1 - left * .55), dx = tx - px, dy = ty - py, d = Math.hypot(dx, dy) || 1, m = Math.min(d, v * dt * gait); n.root.position.x += dx / d * m; n.root.position.z -= dy / d * m; n.speed = damp(n.speed, v, 12, dt); if (n.speed > .2) n.turning = 0; return false;
  }
}
