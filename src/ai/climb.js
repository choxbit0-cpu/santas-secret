/** You went over it, so he goes over it. Only for a while after you have shown him how, and only when the way round is long. */
import { B, clamp } from '../core/util.js';
const ease = (a, b, k) => { const q = clamp((k - a) / (b - a)); return q * q * (3 - 2 * q); };
const round = L => L.reduce((n, q, i) => i ? n + Math.hypot(q[0] - L[i - 1][0], q[1] - L[i - 1][1]) : 0, 0);
/** True while he is on top of something and should not be walked anywhere else. */
export function climb(c, speed, dt) {
  const { g, s } = c, p = g.player, r = s.root.position; let o; if (s.over) return true;
  {
    if (speed < 1.6 || g.t < (s.overT ?? 0) || g.t - p.leap.last > 9 || p.hidden) return false; s.overT = g.t + .25; const x = r.x, y = -r.z, D = Math.hypot(p.x - x, p.y - y); if (D < .9 || D > 6 || round([[x, y], ...(c.path || [])]) < D * 1.6 + 1) return false;
    const P = g.world.phys, h = P.hop(x, y, (p.x - x) / D, (p.y - y) / D, { r: .28, reach: 1.1, deep: 2.6, room: .30 }); if (!h || !P.free(h.x, h.y)) return false; const d = Math.hypot(h.x - x, h.y - y); o = s.over = { ...h, x0: x, y0: y, t: 0, T: .75 + .28 * d, n: 0 }; /* once he is up there he comes down the other side, whatever he decides meanwhile */ o.step = dt => over(c, o, dt); g.audio.play('floorcreak', { vol: 1, rate: .8, pos: B(x, y, .8), ref: 3 }); g.audio.play(s.form === 'monster' ? 'santaRoar' : 'breathOut', { vol: .7, rate: 1.15, pos: B(x, y, 1.4), ref: 3 }); g.bus.emit('climbs', s); return true;
  }
}
function over(c, o, dt) {
  const { g, s } = c, p = g.player, r = s.root.position; o.t += dt; const k = Math.min(1, o.t / o.T); r.x = o.x0 + (o.x - o.x0) * k; r.z = -(o.y0 + (o.y - o.y0) * k); r.y = o.top * ease(.02, .34, k) * (1 - ease(.66, .98, k)); s.body.rotation.x = -.42 * Math.sin(Math.PI * clamp(k / .4)) + .46 * Math.sin(Math.PI * clamp((k - .58) / .42)); s.face(o.x, -o.y, 9, dt); s.speed = 2.6; s.ph += dt * 6.5; if (k > .3 && !o.n) { o.n = 1; g.audio.play('drop', { vol: .8, rate: .7, pos: B(...c.xy, .8), ref: 3 }); }
  if (k >= 1) { s.down(); s.overT = g.t + 2.2; g.bus.emit('santaStep', s); p.shake = Math.max(p.shake, .35); c.re = c.repath = 0; }
}
