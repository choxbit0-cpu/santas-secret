/** Santa on his rounds, then Santa hunting. Learnable rules: he hums while he suspects nothing, the humming stops
 *  when he hears you, running and winding are loud, and he cannot follow through anything low.
 *  patrol -> listen -> search -> patrol ; seen for long enough -> follow -> 'found' ; hunt -> 'caught' */
import { B, clamp, damp, rand } from '../core/util.js';
import { StateMachine } from '../core/StateMachine.js';
import { reach, heard } from './earshot.js';
export class Warden {
  constructor(g, santa) { this.g = g; this.s = santa; this.active = false; this.alert = 0; this.path = []; this.fsm = new StateMachine(this, STATES, 'idle'); g.bus.on('noise', n => { if (!this.active) return; if (n.voice && heard(g, this.xy, n) === 1) this.half(n); else this.hear(n.x, n.y, reach(g, this.xy, n), n.toy); }); g.bus.on('step', s => this.hear(s.x, s.y, s.crouch ? 0 : s.run ? 1.05 : .42)); }
  patrol(route, start = 0) { this.route = route; this.leg = start; this.active = true; this.alert = 0; this.dull = 1; const [x, y] = route[start]; this.s.at(x, -y); this.s.visible = true; this.s.form = 'human'; this.s.hunch = this.s.hunchT = .12; this.fsm.go('patrol'); }
  hunt(o = {}) { Object.assign(this, { pace: 2.55, ...o }); this.active = true; this.fsm.go('hunt'); }
  end() { this.active = false; this.duck = false; this.s.speed = 0; this.s.stop(); this.hum(false); if (this.fsm.name !== 'idle') this.fsm.go('idle'); }
  get xy() { return [this.s.root.position.x, -this.s.root.position.z]; }
  dist() { const [x, y] = this.xy; return Math.hypot(x - this.g.player.x, y - this.g.player.y); }
  /** duck: benches and the belt hide a crouching elf. Only while he is looking, never once he is hunting. */
  sees() { const [x, y] = this.xy, p = this.g.player; return this.g.world.phys.sees(x, y, p.x, p.y, this.duck && p.eye < .85 && this.fsm.name !== 'hunt' && this.dist() > 1.6 ? .7 : 1.0); }
  hum(on) { const a = this.g.audio; if (on) a.music('merry', { hum: true, vol: .42, pitch: -24, speed: .8, pos: this.s.root.position }); else if (a.tune?.hum) a.music(null); }
  hear(x, y, loud, toy) { if (!this.active || !loud || !/patrol|listen|search/.test(this.fsm.name)) return; const [a, b] = this.xy, d = Math.hypot(a - x, b - y), R = loud * 7.5 * this.g.level.ears; if (d > R) return; this.spot = [x, y]; if (toy) this.g.bus.emit('lured', this); this.toy = toy; if (this.fsm.name === 'patrol') this.fsm.go('listen'); else if (this.fsm.name === 'search') this.goal = [x, y]; }
  /** Somebody spoke, too far off to be sure. He stops, turns his head roughly that way, and then goes on with his round. */
  half(n) { if (this.fsm.name !== 'patrol' || this.g.t < (this.halfT ?? 0)) return; this.halfT = this.g.t + 9; this.pause = Math.max(this.pause || 0, 2.2); this.s.look = { ...this.s.look, w: .8, speed: 2.5, max: 1.3, target: B(n.x + rand(-3, 3), n.y + rand(-3, 3), 1) }; this.g.bus.emit('halfHeard', this); }
  /** Fills with time in view: quickly up close or behind a lit torch, slowly for someone crouched in the dark. */
  look(dt) { const p = this.g.player, [x, y] = this.xy, d = this.dist(), a = this.s.root.rotation.y, c = ((p.x - x) * Math.sin(a) - (p.y - y) * Math.cos(a)) / Math.max(d, .01), low = p.eye < .85, R = p.lit ? 12 : low ? 4.2 : 7.5; const see = d < R && (c > .30 || d < 1.1) && this.sees() && !(low && this.g.world.phys.low(p.x, p.y, .2) && d > 1.5); this.alert = clamp(this.alert + (see ? (d < 2 ? 3 : .35 + 1.5 * (1 - d / R)) : -.35) * dt * (see ? (this.dull ?? 1) * this.g.level.eyes : 1)); return see; }
  /** Moves along the grid towards a point. True on arrival. */
  walk(x, y, speed, dt) {
    speed *= this.g.level.pace;
    const s = this.s, p = s.root.position; this.re = (this.re ?? 0) - dt; if (this.re <= 0 || this.gx !== x || this.gy !== y) { if (this.re <= 0 || Math.hypot((this.gx ?? 99) - x, (this.gy ?? 99) - y) > .5) { this.re = .4; this.path = this.g.world.phys.path(p.x, -p.z, x, y); this.path.shift(); } this.gx = x; this.gy = y; } if (!this.path.length) { s.speed = damp(s.speed, 0, 6, dt); return true; }
    const [tx, ty] = this.path[0], dx = tx - p.x, dy = ty + p.z, d = Math.hypot(dx, dy); if (d < .22) this.path.shift(); const turn = s.face(tx, -ty, 6, dt), v = speed * clamp(1.35 - turn * .8, .25), m = Math.min(d, v * dt); if (d > 1e-3) { p.x += dx / d * m; p.z -= dy / d * m; } s.speed = damp(s.speed, v, 6, dt); s.ph += v * dt / s.stride * Math.PI; const k = Math.floor(s.ph / Math.PI); if (k !== s.step) { s.step = k; this.g.bus.emit('santaStep', s); } return false;
  }
  update(dt) { if (!this.active) return; this.fsm.update(dt); if (!this.active) return; const h = this.fsm.name === 'hunt', d = this.dist(); this.g.setFear(h ? clamp(1.05 - d / 14, .45, 1) : clamp(Math.max((1 - (d - 1) / 8) * .55, this.alert * .9), .08, 1)); }
}
const face = c => ({ ...c.s.look, w: 1, target: () => c.g.r.camera.position, speed: 7, max: 1.4 });
const STATES = {
  idle: {},
  patrol: { enter(c) { c.hum(true); c.s.look.w = 0; c.pause = 0; }, update(c, dt) { c.look(dt); if (c.alert >= 1) return 'follow'; if (c.alert > .4) { c.spot = [c.g.player.x, c.g.player.y]; return 'listen'; } if (c.pause > 0) { c.pause -= dt; if (c.pause <= 0) c.s.look.w = 0; c.s.speed = damp(c.s.speed, 0, 6, dt); c.s.root.rotation.y += Math.sin(c.pause * 1.6) * dt * .5; return; } if (c.walk(...c.route[c.leg], .92, dt)) { c.leg = (c.leg + 1) % c.route.length; c.pause = rand(.8, 2.2); } } },
  /** The humming stops. He stands and turns his head towards the sound. */
  listen: { enter(c) { c.hum(false); c.s.speed = 0; const [x, y] = c.spot; c.s.look = { ...c.s.look, w: 1, speed: 3, max: 1.4, target: B(x, y, .9) }; c.g.bus.emit('listening', c); }, update(c, dt, t) { c.s.speed = damp(c.s.speed, 0, 8, dt); c.look(dt); if (c.alert >= 1) return 'follow'; if (t > .9) c.s.face(c.spot[0], -c.spot[1], 2.5, dt); if (t > 1.9) { c.goal = c.spot; return 'search'; } } },
  search: { enter(c) { c.wait = 0; c.s.look.w = .4; }, update(c, dt, t) { c.look(dt); if (c.alert >= 1) return 'follow'; if (c.wait > 0) { c.wait -= dt; c.s.speed = damp(c.s.speed, 0, 6, dt); c.s.root.rotation.y += Math.cos(c.wait * 1.9) * dt * 1.1; if (c.wait <= 0) return 'patrol'; return; } if (c.walk(...c.goal, 1.35, dt) || t > 14) c.wait = 3.2; } },
  /** He has seen you and is in no hurry. Break the line of sight and stay quiet to lose him. */
  follow: { enter(c) { c.hum(false); c.lost = 0; c.s.look = face(c); c.g.audio.play('stingSoft', { vol: .6 }); c.g.bus.emit('wardenSees', c); }, update(c, dt) { const p = c.g.player, see = c.sees() && c.dist() < 11; c.lost = see ? 0 : c.lost + dt; if (see) c.goal = [p.x, p.y]; c.walk(...c.goal, 1.75, dt); if (c.dist() < 1.15 && see) { c.active = false; c.s.speed = 0; c.g.bus.emit('found', c); return; } if (c.lost > 3.2) { c.alert = .3; c.spot = c.goal; return 'search'; } } },
  /** The chase. Steady pace, slower while he is feeling his way round shelves, faster when he can see you far off, a little slower on your heels or in torchlight. */
  hunt: { enter(c) { c.hum(false); c.s.look = face(c); c.grab = 0; c.bang = 0; }, update(c, dt) {
    const p = c.g.player, d = c.dist(), lit = p.lit && d < 9 && ((c.xy[0] - p.x) * p.lag.x - (c.xy[1] - p.y) * p.lag.z) / d > .9 && c.sees(), stuck = c.walk(p.x, p.y, c.pace * (!c.sees() && d > 3.5 ? .80 : d > 7 ? 1.15 : d < 2.6 ? .93 : 1) * (lit ? .72 : 1), dt); c.s.reachT = d < 2.6 ? 1 : 0; c.s.jaw = damp(c.s.jaw, d < 4 ? .75 : .3, 3, dt); if (stuck) c.s.face(p.x, -p.y, 8, dt);
    const under = c.g.world.phys.low(p.x, p.y, .2); c.bang -= dt; if (d < 1.9 && !c.sees() && c.bang <= 0) { c.bang = 2.2; c.g.audio.play('cageRattle', { vol: .9, rate: .7, pos: B(...c.xy, 1) }); p.shake = Math.max(p.shake, .7); } c.grab = d < 1.25 && under ? c.grab + dt : 0; if ((d < .92 && !under && c.sees()) || c.grab > 1.6) { c.active = false; c.g.bus.emit('caught', c); } } },
};
