/** Santa in the dark. Rule the player can learn: torchlight holds him, darkness lets him come.
 *  lurk -> approach <-> held -> retreat -> lurk ... ; reaching the player = caught. */
import { B, clamp, rand, damp } from '../core/util.js';
import { climb } from './climb.js'; import { StateMachine } from '../core/StateMachine.js';
const POSTS = [[-11.6, 3.6], [-7.4, 7.6], [-1.6, 7.2], [6.0, 2.8], [10.8, .9], [11.5, -2.2], [7.4, -7.2], [3.0, -6.6], [-2.6, -6.6], [-8.2, -6.4], [-11.6, -6.4], [2.6, 7.6], [8.9, 6.8]];
export class Stalker {
  constructor(g, santa) { this.g = g; this.s = santa; this.active = false; this.aggro = 0; this.meets = 0; this.repath = 0; this.path = []; this.fsm = new StateMachine(this, STATES, 'lurk'); this.g.bus.on('noise', n => { if (this.active && this.fsm.name === 'lurk') this.patience -= n.loud * (/* he is nowhere near yet */ n.voice ? .1 : .35); }); }
  begin(aggro = 0) { this.active = true; this.aggro = aggro; this.meets = 0; this.fsm.go('lurk'); }
  end() { this.active = false; this.s.visible = false; this.s.stop(); }
  get xy() { return [this.s.root.position.x, -this.s.root.position.z]; }
  dist() { const [x, y] = this.xy, d = Math.hypot(x - this.g.player.x, y - this.g.player.y); return this.s.over ? Math.max(1.4, d) : d; }
  /** 0..1 how squarely the torch beam is on him, with line of sight. */
  beam() { const p = this.g.player, [x, y] = this.xy, d = this.dist(); if (!p.lit || d > 13) return 0; const f = [p.lag.x, -p.lag.z], L = Math.hypot(...f) || 1, c = ((x - p.x) * f[0] + (y - p.y) * f[1]) / (d * L); if (c < .90 || !this.g.world.phys.sees(p.x, p.y, x, y, 1.6)) return 0; return clamp((c - .90) / .06); }
  onScreen(x, y) { const p = this.g.player, d = Math.hypot(x - p.x, y - p.y), c = ((x - p.x) * -Math.sin(p.yaw) + (y - p.y) * Math.cos(p.yaw)) / d; return c > .55 && this.g.world.phys.sees(p.x, p.y, x, y, 1.6); }
  update(dt) { if (!this.active) return; this.fsm.update(dt); const d = this.dist(), near = this.s.visible ? clamp(1 - (d - 1.5) / 9) : 0; this.g.setFear(Math.max(near * .85, .12)); }
  place() {
    const p = this.g.player, ok = POSTS.map(q => ({ q, d: Math.hypot(q[0] - p.x, q[1] - p.y) })).filter(o => o.d > 6.5 && o.d < 15 && !this.onScreen(...o.q)); if (!ok.length) return false; ok.sort((a, b) => a.d - b.d); const [x, y] = ok[Math.floor(rand(0, Math.min(3, ok.length)))].q; this.s.stop(); this.s.at(x, -y); this.s.root.rotation.y = Math.atan2(p.x - x, -p.y + y); this.s.visible = true; return true;
  }
  chase(dt, speed) {
    speed *= this.g.level.pace * (this.mad > this.g.t ? 1.35 : 1); if (climb(this, speed, dt)) return;
    const p = this.g.player, s = this.s.root.position; this.repath -= dt; if (this.repath <= 0) { this.repath = .4; this.path = this.g.world.phys.path(s.x, -s.z, p.x, p.y); this.path.shift(); } let t = this.path[0] || [p.x, p.y]; const [dx, dy] = [t[0] - s.x, t[1] + s.z], d = Math.hypot(dx, dy); if (d < .25) this.path.shift(); const m = Math.min(d, speed * dt); if (d > 1e-3) { s.x += dx / d * m; s.z -= dy / d * m; } this.s.face(t[0], -t[1], 7, dt); const st = 1.25; this.s.speed = damp(this.s.speed, speed, 5, dt); this.s.ph += speed * dt / st * Math.PI; const k = Math.floor(this.s.ph / Math.PI); if (k !== this.s.step) { this.s.step = k; this.g.bus.emit('santaStep', this.s); }
  }
  form() { const mon = this.meets >= 1; this.s.form = mon ? 'monster' : 'human'; this.s.hunchT = mon ? 1 : 0; this.s.hunch = this.s.hunchT; this.s.jaw = mon ? .3 : 0; this.s.reachT = 0; this.s.twitch = mon ? .5 : 0; this.s.look = { ...this.s.look, w: 1, target: () => this.g.r.camera.position, speed: 9, max: 1.4 }; }
}
const STATES = {
  lurk: { enter(c) { c.s.visible = false; c.patience = rand(4, 7) - c.aggro * 2; }, update(c, dt) { c.patience -= dt; if (c.patience <= 0) { if (!c.place()) { c.patience = .5; return; } c.form(); c.g.audio.play('floorcreak', { pos: B(...c.xy, .1), vol: .9 }); return 'watch'; } } },
  /** Stands still until noticed, or until he gets bored of waiting. */
  watch: { update(c, dt, t) { if (c.beam() > .3) return 'held'; if (t > 3.5 - c.aggro * 1.5) return 'approach'; } },
  approach: { enter(c) { c.repath = 0; }, update(c, dt) { if (c.beam() > .3) return 'held'; c.chase(dt, (c.meets ? 2.05 : 1.4) + c.aggro * .35); c.s.reachT = c.dist() < 3 ? 1 : 0; if (c.dist() < .95) return 'caught'; }, exit(c) { c.s.speed = 0; } },
  /** Frozen by light. Hold the beam long enough and he gives ground, but the torch suffers. */
  held: { enter(c) { c.seen = 0; c.jumped = false; const d = c.dist(); c.g.audio.play(c.meets ? 'sting' : 'stingSoft', { vol: d < 5 ? .85 : .55 }); c.g.bus.emit('santaSeen', c); }, update(c, dt, t) { c.s.speed = 0; const b = c.beam(); if (b < .2) { c.lost = (c.lost || 0) + dt; if (c.lost > .35) { c.lost = 0; return 'approach'; } } else { c.lost = 0; c.seen += dt; c.s.jaw = Math.min(1, c.s.jaw + dt * .3 * (c.meets ? 1 : 0)); } /* the torch blinks, and he has not moved, except that he is nearer */ if (c.meets && !c.jumped && c.seen > .9 && c.dist() > 4.6) { c.jumped = true; c.g.player.torch.glitch = .16; const [x, y] = c.xy, p = c.g.player, path = c.g.world.phys.path(x, y, p.x, p.y), to = path.find(([a, b]) => Math.hypot(a - p.x, b - p.y) < Math.max(3, c.dist() * .58)); if (to) c.g.timer(.07, () => { if (c.fsm.name === 'held') { c.s.at(to[0], -to[1]); c.s.root.rotation.y = Math.atan2(p.x - to[0], -p.y + to[1]); c.g.audio.play('bone', { vol: 1, pos: c.s.world('head'), ref: 3 }); c.s.crick = 1; } }); } if (c.seen > 2.1) return 'retreat'; } },
  retreat: { enter(c) { c.g.player.torch.glitch = .75; c.g.audio.play('breathOut', { pos: B(...c.xy, 1.8), vol: 1 }); c.gone = false; c.meets++; }, update(c, dt, t) { if (t > .28 && !c.gone) { c.gone = true; c.s.visible = false; } if (t > .9) return 'lurk'; } },
  caught: { enter(c) { c.active = false; c.g.bus.emit('caught', c); }, update() {} },
};
