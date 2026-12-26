/** The Nutcracker on duty. It sees movement, not shapes; it hears tools from across the hall, but its own clockwork
 *  deafens it while it walks; it is quick in a straight line and has to stop to turn; it cannot stoop.
 *  patrol <-> listen -> seek -> search -> patrol ; movement in view -> stare -> chase -> search ; hunt is the scripted pursuit. */
import { B, clamp, damp, rand, angDelta } from '../core/util.js';
import { StateMachine } from '../core/StateMachine.js';
import { reach } from './earshot.js';
const HEAR = 8, SEE = 9, LIT = 13, CONE = .5;
export class Sentry {
  constructor(g, nut) {
    this.g = g; this.n = nut; this.active = false; this.alert = 0; this.path = []; this.fsm = new StateMachine(this, STATES, 'idle'); this.still = 0; this.atDoor = false;
    g.bus.on('noise', e => this.hear(e.x, e.y, this.active ? reach(g, this.xy, e) : 0, e.toy)); g.bus.on('step', s => this.hear(s.x, s.y, s.crouch ? 0 : s.run ? .95 : .55)); g.bus.on('hiding', i => { if (this.active) this.witness = this.fsm.name === 'hunt' || (this.fsm.name === 'chase' && this.dist() < 13 && this.sees()) || (this.fsm.name === 'stare' && this.view().see) ? i : -1; }); g.bus.on('rattle', n => { if (this.active && this.atDoor) { if (n > 1) this.drag(); else this.wait = Math.max(this.wait, 2.4); } });
  }
  patrol(route, start = 0) { Object.assign(this, { route, leg: start, active: true, alert: 0, calm: this.calm ?? 1, witness: -1, spot: null }); this.n.rest(); const [x, y] = route[start]; this.n.at(x, y, this.n.yawTo(...route[(start + 1) % route.length])); this.n.visible = true; this.fsm.go('patrol'); }
  hunt(o = {}) { Object.assign(this, { pace: 2.7, active: true, witness: -1, ...o }); this.fsm.go('hunt'); }
  /** Stands like the statue it was. */
  pose(x, y, yaw) { this.end(); this.n.rest().at(x, y, yaw); this.n.visible = true; }
  end() { this.active = false; this.atDoor = false; this.n.speed = 0; this.n.turning = 0; if (this.fsm.name !== 'idle') this.fsm.go('idle'); }
  get xy() { return this.n.xy; }
  dist() { const [x, y] = this.xy, p = this.g.player; return Math.hypot(x - p.x, y - p.y); }
  sees() { const [x, y] = this.xy, p = this.g.player; return this.g.world.phys.sees(x, y, p.x, p.y, p.eye < .85 ? .7 : 1.0); }
  get walking() { return this.n.speed > .1; }
  /** Its own ratchet drowns out most things. Standing still, it hears a footstep across the room. */
  hear(x, y, loud, toy) { if (!this.active || !loud || /chase|hunt|idle|drag|face/.test(this.fsm.name)) return; const [a, b] = this.xy, d = Math.hypot(a - x, b - y); if (d > loud * HEAR * (this.walking ? .45 : 1) * (.55 + .45 * this.calm) * this.g.level.ears) return; this.spot = [x, y]; if (toy) this.g.bus.emit('lured', this); if (/patrol|listen|stare|leave/.test(this.fsm.name)) this.fsm.go('seek'); else if (d > 1) { this.goal = [x, y]; if (this.fsm.name === 'search' && !this.atDoor) this.fsm.go('seek'); } }
  /** What is in front of the painted eyes, and whether it is moving. */
  view() { const p = this.g.player, [x, y] = this.xy, d = this.dist(), a = this.n.root.rotation.y + this.n.hy, c = ((p.x - x) * Math.sin(a) - (p.y - y) * Math.cos(a)) / Math.max(d, .01); const see = !this.g.hiding.active && d < (p.lit ? LIT : SEE) && c > CONE && this.sees(); return { d, see, moving: this.still < .12 }; }
  look(dt) { const v = this.view(), up = v.see && v.moving; this.alert = clamp(this.alert + (up ? (v.d < 2.4 ? 3.2 : .45 + 1.5 * (1 - v.d / SEE)) * this.calm * this.g.level.eyes : -.30) * dt); return v; }
  /** Watches the player for anything that counts as movement: feet, hands at a machine, a swinging torch. */
  #motion(dt) { const p = this.g.player, spin = Math.abs(angDelta(this.py ?? p.yaw, p.yaw)) / Math.max(dt, 1e-4); this.py = p.yaw; const m = p.speed > .22 || p.torch.cranking || this.g.repair.busy || this.g.mic.loud > .3 || (p.lit && spin > .5 && !p.look); this.still = m ? 0 : this.still + dt; }
  walk(x, y, speed, dt) {
    speed *= this.g.level.pace;
    const n = this.n, [px, py] = n.xy; this.re = (this.re ?? 0) - dt; if (this.re <= 0 || Math.hypot((this.gx ?? 99) - x, (this.gy ?? 99) - y) > .6) { this.re = .35; this.path = this.g.world.phys.path(px, py, x, y); this.path.shift(); this.gx = x; this.gy = y; } while (this.path.length && Math.hypot(this.path[0][0] - px, this.path[0][1] - py) < .24) this.path.shift(); if (!this.path.length) { n.speed = damp(n.speed, 0, 9, dt); n.turning = 0; return true; }
    // look a few cells ahead so corners are taken as corners rather than as a string of small turns
    const P = this.g.world.phys; let k = 0; for (let i = Math.min(this.path.length - 1, 7); i > 0; i--) if (this.#clear(px, py, ...this.path[i], P)) { k = i; break; } const [tx, ty] = this.path[k], left = n.turn(n.yawTo(tx, ty), this.rate ?? 2.4, dt), v = left > .55 ? 0 : speed * (1 - left * .9), dx = tx - px, dy = ty - py, d = Math.hypot(dx, dy) || 1, m = Math.min(d, v * dt * (.55 + .9 * Math.abs(Math.sin(n.ph)))); n.root.position.x += dx / d * m; n.root.position.z -= dy / d * m; n.speed = damp(n.speed, v, 12, dt); if (n.speed > .2) n.turning = 0; return false;
  }
  #clear(x0, y0, x1, y1, P) { const d = Math.hypot(x1 - x0, y1 - y0), n = Math.ceil(d / .16); for (let i = 1; i <= n; i++) if (!P.free(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n)) return false; return true; }
  halt(dt) { this.n.speed = damp(this.n.speed, 0, 14, dt); this.n.turning = 0; }
  /** Nearest hiding place to a point, within reach of it. */
  locker(x, y, r = 4.5) { let best = -1, bd = r; (this.g.world.L.lockers || []).forEach((l, i) => { const d = Math.hypot(l[0] - x, l[1] - y); if (d < bd) { bd = d; best = i; } }); return best; }
  door(i) { const [x, y, f] = this.g.world.L.lockers[i]; return [x - Math.sin(f) * .95, y + Math.cos(f) * .95]; }
  drag() { this.fsm.go('drag'); }
  catch() { this.active = false; this.atDoor = false; this.n.speed = 0; this.g.bus.emit('caught', this); }
  update(dt) { this.#motion(dt); if (!this.active) return; this.fsm.update(dt); if (!this.active) return; const h = /hunt|chase|drag/.test(this.fsm.name), d = this.dist(); if (!this.g.hiding.active && !this.g.player.hidden && this.sees()) { const n = this.fsm.name, moving = this.still < .12; if (d < .74 && (h || (moving && n !== 'idle'))) return this.catch(); if (d < 1.05 && !h && !moving && !/face|leave/.test(n)) this.fsm.go('face'); } this.g.setFear(h ? clamp(1.05 - d / 14, .5, 1) : clamp(Math.max((1 - (d - 1) / 8) * .6, this.alert * .9), .08, 1)); }
}
const STATES = {
  idle: {},
  /** Walks a leg, then stops dead and listens. The stop is the dangerous part. */
  patrol: { enter(c) { c.n.headYaw = c.n.headPitch = 0; c.n.liftT = c.n.jawT = c.n.armT = 0; c.rate = 2.2; c.leash = rand(3.2, 5.5); }, update(c, dt) { c.look(dt); if (c.alert >= 1) return 'chase'; if (c.alert > .32) return 'stare'; c.leash -= dt; if (c.walk(...c.route[c.leg], .98, dt)) { c.leg = (c.leg + 1) % c.route.length; return 'listen'; } if (c.leash < 0) return 'listen'; } },
  /** No footsteps, no ratchet. The head goes round a tooth at a time. */
  listen: { enter(c) { c.wait = rand(2.2, 3.2); c.side = Math.random() < .5 ? 1 : -1; c.g.bus.emit('listening', c); }, update(c, dt, t) { c.halt(dt); c.look(dt); c.n.liftT = .6; c.n.headYaw = c.side * 1.25 * Math.sin(Math.min(1, t / c.wait) * Math.PI * 2); if (c.alert >= 1) return 'chase'; if (c.alert > .32) return 'stare'; if (t > c.wait) return 'patrol'; }, exit(c) { c.n.liftT = 0; } },
  /** Something moved. It looks straight at the place until it moves again or stops mattering. */
  stare: { enter(c) { c.n.liftT = 1.7; c.n.jawT = .7; c.g.audio.play('gurgle', { vol: .4, rate: 1.1, pos: B(...c.xy, 1.6), ref: 2.2 }); c.quiet = 0; c.g.audio.play('stingSoft', { vol: .35 }); c.g.bus.emit('nutStares', c); }, update(c, dt) { c.halt(dt); const p = c.g.player, v = c.view(); if (v.see) { c.n.gaze(B(p.x, p.y, p.h)); c.eyes = [p.x, p.y]; } if (Math.abs(c.n.headYaw) > .5 && c.eyes) c.n.turn(c.n.yawTo(...c.eyes), 1.6, dt); if (v.see && v.moving) { c.quiet = 0; c.alert = clamp(c.alert + (v.d < 3 ? 2.2 : .95) * c.calm * c.g.level.eyes * dt); } else c.quiet += dt; if (c.alert >= 1) return 'chase'; if (c.quiet > 3.2) { c.alert = 0; return 'patrol'; } }, exit(c) { c.n.liftT = 0; } },
  seek: { enter(c) { c.goal = c.spot; c.rate = 2.6; c.n.headYaw = 0; c.n.jawT = 0; c.g.bus.emit('nutHeard', c); }, update(c, dt, t) { c.look(dt); if (c.alert >= 1) return 'chase'; if (c.alert > .6 && c.view().see) return 'stare'; if (c.walk(...c.goal, 1.5, dt) || t > 16) return 'search'; } },
  /** It has walked into something the size of an elf that does not move. It bends down to make sure. */
  face: { enter(c) { c.n.liftT = 1.9; c.g.audio.play('gurgle', { vol: .55, pos: B(...c.xy, 1.6), ref: 2.2 }); c.g.audio.play('stingSoft', { vol: .4 }); c.g.bus.emit('nutFaces', c); }, update(c, dt, t) { c.halt(dt); const p = c.g.player; c.n.gaze(B(p.x, p.y, p.h)); if (Math.abs(c.n.headYaw) > .4) c.n.turn(c.n.yawTo(p.x, p.y), 1.4, dt); c.n.jawT = t > 1.4 && t < 1.75 ? .8 : 0; if (t > .5 && c.still < .12) return c.catch(); if (t > 3.8) { c.g.bus.emit('passed', c); c.alert = 0; c.leg = c.route.length - 1 - (c.leg + c.route.length - 1) % c.route.length; c.route = [...c.route].reverse(); return 'leave'; } }, exit(c) { c.n.liftT = 0; c.n.headPitch = 0; } },
  /** Turns about and goes back the way it came. */
  leave: { update(c, dt, t) { if (c.walk(...c.route[c.leg], .98, dt)) { c.leg = (c.leg + 1) % c.route.length; return 'patrol'; } if (t > 5) return 'patrol'; } },
  /** Arrived. Looks about, then goes and stands at the nearest locker, with its eyes to the louvres. */
  search: { enter(c) { c.wait = 1.8; c.seen = 0; c.pick = c.witness >= 0 ? c.witness : c.locker(...(c.goal || c.xy)); c.atDoor = false; c.peer = 0; }, update(c, dt, t) {
    c.look(dt); if (c.alert >= 1) return 'chase'; if (c.alert > .4 && c.view().see) return 'stare'; if (c.wait > 0 && !c.peer) { c.wait -= dt; c.halt(dt); c.n.headYaw = Math.sin(t * 3) * 1.1; return; } if (c.pick < 0) return 'patrol'; const [x, y] = c.door(c.pick), L = c.g.world.L.lockers[c.pick];
    if (!c.peer) { if (c.walk(x, y, 1.15, dt)) { c.peer = 1; c.wait = 3.4; } if (t > 16) return 'patrol'; return; } c.halt(dt); if (c.n.turn(c.n.yawTo(L[0], L[1]), 2, dt) > .1) return; c.atDoor = c.g.hiding.at === c.pick; c.n.headYaw = 0; c.n.headPitch = .5; c.n.liftT = .4 + .3 * Math.sin(t * 2); if (c.witness === c.pick && c.atDoor) return 'drag'; if (c.atDoor && !c.spoke) { c.spoke = true; c.g.bus.emit('atDoor', c); } c.wait -= dt; if (c.wait <= 0) return 'patrol'; }, exit(c) { c.atDoor = false; c.witness = -1; c.spoke = false; c.n.headPitch = 0; c.n.liftT = 0; } },
  /** It knows what is in there. */
  drag: { enter(c) { c.atDoor = false; c.k = 0; c.n.armT = 1; }, update(c, dt, t) { c.halt(dt); const i = c.g.hiding.at; if (t > .55 && !c.k) { c.k = 1; if (i >= 0) c.g.world.locker(i, 1, .12); c.g.audio.play('lockerOpen', { vol: 1, rate: .8 }); } if (t > .95) { c.catch(); } } },
  chase: { enter(c) { c.lost = 0; c.alert = 1; c.rate = 3.0; c.n.jawT = 0; c.n.armT = .6; c.n.stride = .78; c.g.audio.play('sting', { vol: .22 }); c.g.audio.play('jaw', { vol: .9, pos: B(...c.xy, 1.6), ref: 2.5 }); c.g.bus.emit('nutChase', c); }, update(c, dt) { const p = c.g.player, on = c.dist() < 13 && c.sees() && !c.g.hiding.active; c.lost = on ? 0 : c.lost + dt; if (on) c.goal = [p.x, p.y]; else if (c.lost < .7 && !p.hidden) c.goal = [p.x, p.y]; if (c.witness >= 0 && c.g.hiding.active) { c.goal = c.door(c.witness); if (c.walk(...c.goal, 2.35, dt)) { c.n.turn(c.n.yawTo(p.x, p.y), 4, dt); return 'drag'; } return; } const there = c.walk(...c.goal, 2.35 * (.85 + .15 * c.calm), dt); c.n.jawT = Math.sin(c.n.ph * 2) > 0 ? .8 : 0; if (c.lost > 2.6 || (there && !on)) { c.alert = .2; c.spot = c.goal; return 'search'; } }, exit(c) { c.n.armT = 0; c.n.stride = .62; c.n.jawT = 0; } },
  /** The press line. It always knows where you are, and a wooden gate is only wood. */
  hunt: { enter(c) { c.rate = 3.4; c.n.stride = .85; c.n.armT = .8; c.bang = 0; c.hits = 0; }, update(c, dt) {
    const p = c.g.player, w = c.g.world, d = c.dist(), [x, y] = c.xy; c.n.jawT = d < 5 && Math.sin(c.n.ph * 2) > 0 ? 1 : .1; if (w.gateBox && p.x < w.L.gate[0] + .1 && x > w.L.gate[0]) { const gx = w.L.gate[0] + .72, gy = w.L.gate[1]; if (Math.hypot(x - gx, y - gy) < .5) { c.halt(dt); c.n.turn(-Math.PI / 2, 5, dt); c.bang -= dt; c.n.armT = c.bang > .28 ? 1 : .1; if (c.bang <= 0) { c.bang = .62; if (++c.hits > (c.knocks ?? 3)) w.smash(c.g); else { c.g.audio.play('slam', { vol: .9, rate: 1.2, pos: B(gx, gy, 1.4), ref: 3 }); p.shake = Math.max(p.shake, .5); } } return; } c.walk(gx, gy, c.pace, dt); return; } c.n.armT = d < 2.2 ? 1 : .8;
    const r = w.rams.find(q => q.x < x && x - q.x < 1.15 && Math.abs(q.y - y) < 1.1 && q.z < 1.9); if (r && w.line) { c.halt(dt); return; }
    c.walk(p.x, p.y, c.pace * (d > 7 ? 1.15 : d < 3.2 ? .80 : 1), dt); } , exit(c) { c.n.stride = .62; } },
};
