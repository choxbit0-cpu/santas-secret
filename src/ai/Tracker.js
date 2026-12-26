/** Santa in the whiteout. He sees no further than you do, so he follows your footprints. A gust fills them in.
 *  track <-> sight ; no prints left -> lost (the bells stop) -> cast -> track. Reaching the player = caught. */
import { B, clamp, damp, rand } from '../core/util.js';
import { StateMachine } from '../core/StateMachine.js';
import { heard } from './earshot.js';
export class Tracker {
  constructor(g, santa) { this.g = g; this.s = santa; this.active = false; this.mercy = 1; this.fsm = new StateMachine(this, STATES, 'idle'); g.bus.on('santaStep', () => { if (this.active) g.audio.play('sleighbell', { vol: .75, rate: rand(.94, 1.06), pos: santa.world('hips'), ref: 3.2, roll: .9 }); }); g.bus.on('noise', n => { if (this.active && /lost|cast/.test(this.fsm.name) && (n.voice ? heard(g, this.xy, n) === 2 : n.loud > .4 && this.away(n.x, n.y) < 9)) this.goal = [n.x, n.y]; }); }
  begin(x, y, wait = 0) { const s = this.s; this.active = true; s.stop(); s.at(x, -y, 0); s.visible = true; s.form = 'monster'; s.hunch = s.hunchT = .55; s.twitch = .3; s.jaw = .3; s.look = { ...s.look, w: 1, speed: 4, max: 1.3, target: () => this.g.r.camera.position }; this.wait = wait; this.seen = 0; this.fsm.go(wait ? 'lost' : 'track'); }
  end() { this.active = false; this.s.visible = false; this.s.stop(); this.s.haloMat.opacity = 1; if (this.fsm.name !== 'idle') this.fsm.go('idle'); }
  get xy() { return [this.s.root.position.x, -this.s.root.position.z]; }
  away(x, y) { const [a, b] = this.xy; return Math.hypot(a - x, b - y); }
  dist() { return this.away(this.g.player.x, this.g.player.y); }
  /** How far anybody can see at the moment. */
  get range() { return 7.2 - 4.9 * this.g.world.gust; }
  sees() { const [x, y] = this.xy, p = this.g.player, d = this.dist(); return d < this.range * (.6 + .4 * this.g.level.eyes) * (p.lit ? 1.35 : 1) * (p.eye < .85 && !p.lit ? .7 : 1) && this.g.world.phys.sees(x, y, p.x, p.y, 1.0); }
  /** The freshest of the player's prints he can reach from where he stands. */
  print() { let best = null; for (const q of this.g.world.prints) if (!q.big && q.a > .15 && q.t > (this.last ?? -1) && this.away(q.x, q.y) < 4.2 && this.g.world.phys.sees(...this.xy, q.x, q.y, 1) && (!best || q.t < best.t)) best = q; return best; }
  update(dt) { if (!this.active) return; this.fsm.update(dt); if (!this.active) return; const d = this.dist(), w = this.g.world; this.s.haloMat.opacity = clamp(1.5 - d / (13 - 7 * w.gust)); this.g.setFear(clamp(1.05 - d / 13, .18, 1)); if (d < 1.0 && w.phys.sees(...this.xy, this.g.player.x, this.g.player.y, 1) && !w.phys.low(this.g.player.x, this.g.player.y, .2)) { this.active = false; this.g.bus.emit('caught', this); } }
}
const STATES = {
  idle: {},
  track: { enter(c) { c.s.hunchT = .55; c.s.reachT = 0; c.at = null; }, update(c, dt) {
    if (c.sees()) return 'sight'; if (!c.at || c.away(c.at.x, c.at.y) < .55) { if (c.at) c.last = c.at.t; c.at = c.print(); if (!c.at) return 'lost'; } const gone = c.at.a <= .05; if (gone) { c.at = null; return 'lost'; }
    c.g.warden.walk(c.at.x, c.at.y, 2.15 * c.mercy, dt); } },
  /** He has you. Straight at you, a little slower than you can run on the packed way and faster than you can wade. */
  sight: { enter(c, prev) { c.miss = 0; c.s.hunchT = 1; if (c.g.t - (c.cried ?? -20) > 14) { c.cried = c.g.t; c.g.audio.play('santaIn', { vol: .9, pos: c.s.world('head'), ref: 4 }); } c.g.bus.emit('spotted', c); const w = c.g.world; /* the weather takes your side, a little */ if (!w.gustT) w.next = Math.min(w.next, 5); }, update(c, dt) {
    const p = c.g.player, d = c.dist(); c.miss = c.sees() ? 0 : c.miss + dt; c.s.reachT = d < 2.6 ? 1 : 0; c.s.jaw = damp(c.s.jaw, d < 4 ? .8 : .3, 3, dt); c.last = c.g.world.prints.findLast?.(q => !q.big && c.away(q.x, q.y) < 3)?.t ?? c.last; c.g.warden.walk(p.x, p.y, (d < 2.4 ? 2.3 : 2.7) * c.mercy * (p.lit && c.g.stalker.beam() > .3 ? .78 : 1), dt); if (c.miss > 1.1) return 'track'; } },
  /** No prints, no player. He stands still, and so do the bells. */
  lost: { enter(c) { c.s.speed = 0; c.hold = Math.max(c.wait || 0, rand(2.6, 4.2)); c.wait = 0; c.s.hunchT = .3; c.s.reachT = 0; c.goal = null; c.g.bus.emit('lostTrail', c); }, update(c, dt, t) { c.s.speed = damp(c.s.speed, 0, 8, dt); c.s.root.rotation.y += Math.sin(t * 1.3) * dt * .8; if (c.sees()) return 'sight'; if (c.goal || t > c.hold) return 'cast'; if (t > 1.2 && c.g.world.gust < .3 && c.print()) return 'track'; } },
  /** Goes to where the rope would have taken you, and looks at the ground. */
  cast: { enter(c) { const p = c.g.player; if (!c.goal) { const posts = c.g.world.L.ropes.flat().map(q => ({ q, d: Math.hypot(q[0] - p.x, q[1] - p.y) })).filter(o => o.d > 3 && o.d < 9); c.goal = posts.length ? posts[Math.floor(Math.random() * posts.length)].q : [p.x + rand(-4, 4), p.y + rand(-4, 4)]; } }, update(c, dt, t) { if (c.sees()) return 'sight'; if (c.g.world.gust < .3 && c.print()) return 'track'; if (c.g.warden.walk(...c.goal, 1.9 * c.mercy, dt) || t > 12) return 'lost'; } },
};
