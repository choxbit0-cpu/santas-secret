/** The last hunt, on the factory floor. spring runs from 1 to 0 and each third of it is a different fight.
 *  1 light holds him, and straining against it costs him spring  2 he reaches across the belt  3 he crawls */
import { B, clamp, damp, rand } from '../core/util.js';
import { StateMachine } from '../core/StateMachine.js';
export class Hunter {
  constructor(g, santa) { this.g = g; this.s = santa; this.active = false; this.spring = 1; this.phase = 1; this.mercy = 1; this.fsm = new StateMachine(this, STATES, 'idle'); }
  begin(phase, x, y) { const s = this.s; this.active = true; this.phase = phase; this.spring = [1, 1, .66, .33, .33][phase]; s.stop(); s.at(x, -y, 0); s.visible = true; s.form = 'monster'; s.hunch = s.hunchT = 1; s.twitch = .5; s.jaw = .3; s.look = { ...s.look, w: 1, speed: 8, max: 1.4, target: () => this.g.r.camera.position }; this.immune = 0; this.round = 0; this.window = undefined; this.fsm.go(phase === 4 ? 'run' : phase === 3 ? 'crawl' : 'prowl'); }
  end() { this.active = false; this.s.speed = 0; this.s.stop(); if (this.fsm.name !== 'idle') this.fsm.go('idle'); }
  get xy() { return [this.s.root.position.x, -this.s.root.position.z]; }
  dist() { const [x, y] = this.xy, d = Math.hypot(x - this.g.player.x, y - this.g.player.y); return this.s.over ? Math.max(1.4, d) : d; }
  sees() { return this.g.world.phys.sees(...this.xy, this.g.player.x, this.g.player.y, 1.0); }
  get reaching() { return this.active && this.fsm.name === 'reach' && this.fsm.time > .45; }
  grab(r) { if (this.dist() < r && this.sees()) { this.active = false; this.g.bus.emit('caught', this); return true; } return false; }
  update(dt) { if (!this.active) return; this.immune = Math.max(0, this.immune - dt); this.round = Math.max(0, this.round - dt); this.fsm.update(dt); if (!this.active) return; const d = this.dist(); this.g.setFear(clamp(1.0 - d / 15, .3, 1) * (this.phase === 3 ? .7 : 1)); }
}
/** Across the belt from him, near enough to be worth reaching for. */
const across = (c, p) => { const y = c.xy[1]; return p.x > -7 && p.x < 12.4 && Math.abs(p.y) < 2.3 && Math.sign(p.y) !== Math.sign(y); };
const STATES = {
  idle: {},
  prowl: { enter(c) { c.s.reachT = 0; c.s.hunchT = 1; }, update(c, dt, t) {
    const p = c.g.player, d = c.dist(); const lit = c.phase === 1 && !c.immune && c.g.stalker.beam() > .3; if (lit && d < 5.2) return 'held'; c.s.reachT = d < 2.6 ? 1 : 0; c.s.jaw = damp(c.s.jaw, d < 4 ? .8 : .3, 3, dt);
    if (c.phase === 2 && !c.round && across(c, p)) { const x = clamp(Math.abs(p.x - 4.2) < 2 ? 3.95 : p.x, -6.6, 12), y = -Math.sign(p.y) * 1.0; const there = c.g.warden.walk(x, y, 2.5 * c.mercy, dt); if (Math.hypot(c.xy[0] - x, c.xy[1] - y) < .55 || (there && Math.abs(c.xy[1]) < 1.9)) return 'reach'; return; }
    c.g.warden.walk(p.x, p.y, (c.phase === 1 ? (lit ? 1.2 : d > 7 ? 2.6 : 2.1) : d > 7 ? 2.75 : 2.35) * c.mercy, dt); c.grab(.95); } },
  /** He cannot move, and he will not stop trying. You can hear what it costs him. */
  held: { enter(c) { c.s.speed = 0; c.tick = 0; c.lost = 0; c.g.audio.play('stingSoft', { vol: .6 }); c.g.bus.emit('hunterHeld', c); }, update(c, dt, t) {
    const T = c.g.player.torch; c.s.speed = 0; c.s.twitch = 1.5; c.s.jaw = Math.min(1, c.s.jaw + dt * .4); c.lost = c.g.stalker.beam() < .2 ? c.lost + dt : 0; if (c.lost > .3) return 'prowl'; c.spring -= dt / 34 * c.g.level.hold; T.charge = Math.max(0, T.charge - dt / 8); c.tick -= dt; if (c.tick <= 0) { c.tick = .16; c.g.audio.play('ratchet', { vol: .8, rate: .55 + t * .05, pos: B(...c.xy, 1.4), ref: 3 }); }
    if (c.spring <= .66) { c.active = false; c.g.bus.emit('hunterPhase', 2); return; } if (t > 2.6) return 'wrench'; }, exit(c) { c.s.twitch = .5; } },
  /** Tears himself out of the beam sideways, and the torch goes with it. */
  wrench: { enter(c) { const p = c.g.player, [x, y] = c.xy, k = Math.random() < .5 ? 1 : -1, d = Math.max(c.dist(), .1), opts = [k, -k].map(q => [x - (p.y - y) / d * 3.2 * q, y + (p.x - x) / d * 3.2 * q]).filter(q => c.g.world.phys.free(...q)); c.to = opts[0] || [x, y]; c.g.player.torch.glitch = .8; c.immune = 1.5; c.g.audio.play('santaRoar', { vol: .9, rate: 1.3, pos: B(x, y, 1.6), ref: 4 }); c.s.bus.emit('crick', c.s); }, update(c, dt, t) { const there = c.g.warden.walk(...c.to, 3.7, dt); c.grab(.9); if (there || t > .95) return 'prowl'; } },
  /** Both arms over the belt. Lean on it and he has you. Stand a step back and he has not. */
  reach: { enter(c) { c.s.speed = 0; c.s.reachT = 1; c.g.audio.play('santaRoar', { vol: .8, rate: .9, pos: B(...c.xy, 1.2), ref: 3 }); c.g.bus.emit('hunterReach', c); }, update(c, dt, t) { const p = c.g.player; c.s.speed = 0; c.s.hunchT = 1.12; c.s.face(p.x, -p.y, 9, dt); c.s.jaw = damp(c.s.jaw, 1, 4, dt); if (t > .7 && Math.abs(p.y) < .96 && c.grab(2.0)) return; if (t > (c.window ?? 4.2) || (t > .8 && (!across(c, p) || c.dist() > 3.6))) { c.round = c.window ? 3.5 : 5; return 'prowl'; } }, exit(c) { c.s.hunchT = 1; } },
  /** All of what is left in the spring, at once. He is always about to have you: he gains when you waste a step, and hangs back a hair when you do not. */
  run: { enter(c) { c.s.hunchT = 1.05; c.s.reachT = 0; c.s.twitch = 1; c.next = rand(2.6, 4); c.sw = 0; }, update(c, dt) { const p = c.g.player, d = c.dist(); c.next -= dt; c.sw = Math.max(0, c.sw - dt); let v = d > 7 ? 4.8 : d > 2.9 ? 3.7 : d > 2.1 ? 3.12 : 2.7; if (c.next <= 0 && d < 3.8) { c.next = rand(3, 4.6); c.sw = 1.1; c.g.bus.emit('swipe', c); } if (c.sw > .75) v = 4.1; else if (c.sw > 0) v = 2.3; c.s.reachT = c.sw > .8 ? 1 : 0; c.s.jaw = damp(c.s.jaw, c.sw > 0 ? 1.2 : .6, 8, dt); c.g.warden.walk(p.x, p.y, v * c.mercy, dt); c.grab(.92); } },
  /** What is left of him. It gets slower every time the clock strikes. */
  crawl: { enter(c) { c.s.hunchT = .72; c.s.hunchK = 1.6; c.s.kneelT = 1; c.s.reachT = 1; c.crawl = 1.15; }, update(c, dt, t) { const p = c.g.player; c.s.jaw = damp(c.s.jaw, .5, 2, dt); if (c.crawl > .05) { c.g.warden.walk(p.x, p.y, c.crawl * c.mercy * (.65 + .35 * Math.sin(c.g.t * 3.2)), dt); if (t > 2.6) c.grab(.85); } else c.s.speed = damp(c.s.speed, 0, 5, dt); } },
};
