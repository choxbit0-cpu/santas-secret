/** The Prototype on its spring. It winds itself, one click for one second of movement, and the count is never the same twice.
 *  rest -> wind -> run -> rest ; run may break into feint (stopped, head up, not finished) or lean (down against a cupboard).
 *  hunt is the scripted pursuit, where it has learned to wind without stopping for long. */
import { B, clamp, damp, rand, pick } from '../core/util.js';
import { StateMachine } from '../core/StateMachine.js';
import { reach } from './earshot.js';
import { GAIT_NAMES } from '../characters/Prototype.js';
import { Walker } from './Walker.js';
const GAP = .44, SEE = 8.5, LIT = 11, LINE = [10.4, 1.85];
/** Places it drifts to when it has heard nothing. */
const HAUNTS = [[-11, .6], [-8.5, 4.2], [-6.2, 6.4], [-3, .8], [1.2, .8], [3.0, -3.4], [5.8, 1.2], [7.6, .7], [9.4, -3.2], [-7.4, .7]];
export class Clockwork {
  constructor(g, body) {
    this.g = g; this.n = body; this.w = new Walker(g, body); this.active = false; this.charge = 0; this.wound = 0; this.unseen = 0; this.creepIn = 14; this.atDoor = false; this.runs = 0; this.fsm = new StateMachine(this, STATES, 'idle');
    g.bus.on('noise', e => this.hear(e.x, e.y, this.active ? reach(g, this.xy, e) : 0, e.toy)); g.bus.on('step', s => this.hear(s.x, s.y, s.crouch ? 0 : s.run ? 1 : .5)); g.bus.on('hiding', i => { if (this.active) this.witness = this.fsm.name === 'run' && this.rush && this.lost < .8 ? i : -1; }); g.bus.on('rattle', () => { if (this.active && this.atDoor) this.charge += 1.5; });
  }
  /** Starts it, spent, at a point. first: seconds before it finds its key. */
  begin(x, y, yaw = 0, first = 3) { Object.assign(this, { active: true, goal: null, spot: null, rush: false, witness: -1, lost: 9, charge: 0, runs: 0, calm: this.calm ?? 1 }); this.w.reset(); this.n.rest().at(x, y, yaw); this.n.visible = true; this.fsm.go('rest'); this.wait = first; }
  pose(x, y, yaw, o = {}) { this.end(); this.n.rest().at(x, y, yaw); Object.assign(this.n, o); this.n.visible = true; }
  /** Always knows where the player is. burst: seconds of running between windings. */
  hunt(o = {}) { Object.assign(this, { active: true, pace: 3.75, burst: 3.0, clicks: 3, witness: -1, slips: 2, ...o }); this.w.reset(); this.n.slackT = 0; this.n.visible = true; this.fsm.go('hunt'); }
  end() { this.active = false; this.lazy = 1; this.atDoor = false; this.n.speed = 0; this.n.turning = 0; this.n.windT = 0; if (this.fsm.name !== 'idle') this.fsm.go('idle'); }
  get xy() { return this.n.xy; }
  /** How often it is allowed to be somewhere else. */
  nerve = 1;
  get moving() { return /run|hunt|lean/.test(this.fsm.name); }
  dist() { const [x, y] = this.xy, p = this.g.player; return Math.hypot(x - p.x, y - p.y); }
  sees() { const [x, y] = this.xy, p = this.g.player; return this.g.world.phys.sees(x, y, p.x, p.y, p.eye < .85 ? .75 : 1.1); }
  /** One glass eye and no lids. It sees well in the dark and best of all when a torch is burning. */
  spots() { const p = this.g.player, d = this.dist(); if (this.g.hiding.active || p.hidden || d > (p.lit ? LIT : SEE * this.calm) * (.6 + .4 * this.g.level.eyes) || this.g.world.safe(p.x, p.y)) return false; const a = this.n.root.rotation.y, [x, y] = this.xy, c = ((p.x - x) * Math.sin(a) - (p.y - y) * Math.cos(a)) / Math.max(d, .01); return (c > -.1 || d < 2) && this.sees(); }
  /** Sound shortens its rest and gives it somewhere to go. Walls muffle but do not hide. */
  hear(x, y, loud, toy) { if (!this.active || !loud || /hunt|idle/.test(this.fsm.name)) return; const [a, b] = this.xy, d = Math.hypot(a - x, b - y), R = loud * 9 * (.6 + .4 * this.calm) * this.g.level.ears; if (d > R) return; if (toy) this.g.bus.emit('lured', this); this.spot = [x + rand(-.4, .4), y + rand(-.4, .4)]; if (this.fsm.name === 'rest') this.wait -= loud * (1 - d / R) * 1.6; if (/run|feint/.test(this.fsm.name) && !this.rush) { this.goal = this.spot; this.spot = null; } }
  /** Keeps it on its own side of the red line, whatever it is after. */
  aim(x, y) { return this.g.world.safe(x, y) && !this.crosses ? LINE : [x, y]; }
  onScreen(c = .3) { return this.g.onScreen(this.n.world('torso'), c); }
  /** Somewhere between it and the player that the player is not looking at, three to four and a half metres short. */
  ambush() { const g = this.g, p = g.player, P = g.world.phys, path = P.path(...this.xy, p.x, p.y), f = [-Math.sin(p.yaw), Math.cos(p.yaw)]; let L = 0; for (let i = path.length - 2; i > 0; i--) { const [x, y] = path[i]; L += Math.hypot(x - path[i + 1][0], y - path[i + 1][1]); if (L < 2.9) continue; if (L > 5) break; const d = Math.hypot(x - p.x, y - p.y); if (d < 2.6 || g.world.safe(x, y)) continue; if (((x - p.x) * f[0] + (y - p.y) * f[1]) / d < .25 || !P.sees(p.x, p.y, x, y, 1.6)) return [x, y]; } return null; }
  door(i) { const [x, y, f] = this.g.world.L.lockers[i]; return [x - Math.sin(f) * .80, y + Math.cos(f) * .80]; }
  halt(dt) { this.n.speed = damp(this.n.speed, 0, 16, dt); this.n.turning = 0; }
  catch() { this.active = false; this.atDoor = false; this.n.speed = 0; this.n.windT = 0; this.g.bus.emit('caught', this); }
  click(k = 0) { this.n.click(); this.g.audio.play('windClick', { vol: 1, rate: .94 + k * .012, pos: this.n.world('key'), ref: 4.6, roll: .8 }); this.g.bus.emit('wound', this); }
  /** The escapement, heard while it runs: quick when full, slow when it is nearly spent. */
  #tick(dt) { this.tk = (this.tk ?? 0) - dt; if (this.moving && this.tk <= 0) { this.tk = .13 + .20 * (1 - clamp(this.charge / 4)); this.g.audio.play('ratchet', { vol: .5, rate: .62, pos: this.n.world('key'), ref: 2.6 }); } }
  update(dt) {
    if (!this.active) return; this.#tick(dt); this.fsm.update(dt); if (!this.active) return; const p = this.g.player, d = this.dist(), s = this.fsm.name, hid = this.g.hiding.active || !!p.hidden;
    if (this.moving && s !== 'lean' && !hid && d < .78 && this.sees()) return this.catch(); if (/rest|wind|feint|creep/.test(s) && !hid && d < .46 && d > .01) { const [x, y] = this.xy; [p.x, p.y] = this.g.world.phys.resolve(x + (p.x - x) / d * .46, y + (p.y - y) / d * .46, .2, p.eye < .85); }
    this.g.setFear(s === 'hunt' ? clamp(1.05 - d / 14, .45, 1) : s === 'creep' && this.met ? .85 : this.moving ? clamp((1 - (d - 1) / 11) * (this.rush ? 1 : .75), .1, 1) : clamp((1 - (d - 1) / 7) * .5, .08, .5));
  }
}
const STATES = {
  idle: {},
  /** Spent. Head hanging, jaw open, safe to walk past, as long as nothing wakes it. */
  rest: { enter(c) { c.wait = rand(4.5, 8) * (2 - c.calm) * (c.lazy || 1); c.n.slackT = 1; c.n.jawT = 0; c.n.windT = 0; c.rush = false; c.n.twitch = 0; if (c.runs) { c.g.audio.play('springDown', { vol: .8, pos: c.n.world('key'), ref: 3 }); c.g.bus.emit('spent', c); } }, update(c, dt) { c.halt(dt); c.wait -= dt; const p = c.g.player, d = c.dist(), on = c.onScreen(.35); c.creepIn -= dt; c.unseen = on ? 0 : c.unseen + dt;
    // the body is spent, the head is not
    c.n.watchT = d < 3.6 && on && !c.held && c.n.gait === 'walk' ? 1 : 0; if (c.n.watchT) c.n.gaze(B(p.x, p.y, p.h)); if (c.wait <= 0 && !c.held) return 'wind'; if (c.runs && !c.held && c.creepIn <= 0 && c.unseen > 2.4 && d > 5 && d < 15 && p.enabled && !c.g.hiding.active && !c.g.world.safe(p.x, p.y)) { const q = c.ambush(); if (q) { c.there = q; return 'creep'; } c.creepIn = 2; } }, exit(c) { c.n.watchT = 0; } },
  /** It was over there. Nobody wound it. Harmless, once: when it has been seen it goes slack again. */
  creep: { enter(c) { const [x, y] = c.there, p = c.g.player; c.met = 0; c.creepIn = rand(38, 60) / c.nerve; c.n.at(x, y); c.n.root.rotation.y = c.n.yawTo(p.x, p.y); c.n.gait = 'walk'; c.n.slack = c.n.slackT = 0; c.n.jaw = c.n.jawT = 1.1; c.n.reachT = .55; c.told = false; }, update(c, dt, t) {
    c.halt(dt); const p = c.g.player; c.n.gaze(B(p.x, p.y, p.h)); if (!c.told && t > .7) { c.told = true; c.g.audio.play('floorcreak', { vol: 1, rate: .8, pos: B(...c.xy, .1), ref: 2.6 }); } if (!c.met && c.onScreen(.72)) { c.met = 1e-3; c.g.audio.play('sting', { vol: .3 }); c.g.audio.play('bone', { vol: 1, rate: .7, pos: c.n.world('head'), ref: 4 }); c.n.crick = (Math.random() < .5 ? -1 : 1) * 1.15; c.n.twitch = 1; p.shake = Math.max(p.shake, .35); c.g.bus.emit('crept', c); } if (c.met) { c.met += dt; /* a lamp somewhere catches the face, and lets go of it */ const h = c.n.world('head'), e = c.g.r.camera.position; c.g.keyAt = h.clone().lerp(e, Math.min(.6, .55 / Math.max(.3, h.distanceTo(e)))); c.g.keyAt.y -= .28; c.g.key.intensity = 3 * clamp(1.25 - c.met) * (Math.sin(c.met * 47) * Math.sin(c.met * 19) > -.45 ? 1 : .15); if (c.met > 1.15) return 'rest'; } else if (t > 9) return 'rest'; }, exit(c) { if (c.met) { c.g.key.intensity = 0; c.g.keyAt = null; } c.n.reachT = 0; c.n.crick = 0; c.n.twitch = 0; c.met = 0; } },
  /** The arm goes round behind. Every click is a second. */
  wind: { enter(c) { c.left = c.next ?? Math.round(rand(4, 6 + Math.min(5, 1 + c.runs))); c.next = null; c.n1 = c.left; c.k = 0; c.n.windT = 1; c.n.gait = pick(GAIT_NAMES.filter(q => c.runs === 0 ? q === 'walk' : q !== c.n.gait)); c.g.bus.emit('winding', c); }, update(c, dt, t) { c.halt(dt); if (t < .7) return; c.k -= dt; if (c.k <= 0 && c.left > 0) { c.k = GAP; c.left--; c.charge = c.n1 - c.left; c.n.slackT = .9 - .9 * c.charge / c.n1; c.click(c.charge); } else if (c.left <= 0 && c.k < -.35) return 'run'; }, exit(c) { c.n.windT = 0; } },
  run: { enter(c, prev) { c.n.slackT = 0; if (prev === 'wind') { c.runs++; if (Math.random() < .4) c.g.audio.play('protoLaugh', { vol: .8, rate: rand(.85, 1.05), pos: c.n.world('head'), ref: 3.6 }); if (c.n.gait !== 'walk') c.g.audio.play('bone', { vol: 1, rate: .75, pos: c.n.world('torso'), ref: 3.4 }); c.fooled = false; { const i = c.spot || c.goal2 ? -1 : c.g.habits.due(20); c.goal = c.spot || c.goal2?.(c) || (i >= 0 ? c.door(i) : pick(HAUNTS)); c.door2 = i; } c.spot = null; } c.lost = 9; }, update(c, dt) {
    const p = c.g.player, see = c.spots(); c.lost = see ? 0 : c.lost + dt; if (see && !c.rush) { c.rush = true; c.g.audio.play('protoCry', { vol: .8, pos: c.n.world('head'), ref: 3 }); c.g.bus.emit('protoSees', c); } if (see || (c.rush && c.lost < .9 && !p.hidden)) c.goal = [p.x, p.y]; if (c.witness >= 0 && c.g.hiding.active) { c.goal = c.door(c.witness); c.rush = true; } const [gx, gy] = c.aim(...c.goal), fast = c.rush ? 3.35 * (.85 + .15 * c.calm) : 2.0, there = c.w.go(gx, gy, fast, c.rush ? 6 : 4, dt); c.charge -= dt * (c.rush ? 1.3 : 1); c.n.jawT = c.rush ? .7 + .3 * Math.sin(c.n.ph) : .1; c.n.reachT = c.rush && c.dist() < 2.2 && c.n.gait === 'walk' ? 1 : 0; if (c.n.gait === 'walk') c.rush ? c.n.gaze(B(p.x, p.y, p.h)) : c.n.headYaw = 0;
    if (c.charge <= 0) return 'rest'; if (there) { if (c.door2 >= 0 && !see) { const i = c.door2; c.door2 = -1; c.g.habits.warn(i, 'It'); if (c.g.hiding.at === i) { c.witness = i; c.charge = Math.min(c.charge, 3.2); return 'lean'; } } if (c.witness >= 0 && c.g.hiding.active) return 'lean'; if (c.rush && c.lost > .9) c.rush = false; if (!see) { c.goal = c.spot || pick(HAUNTS.filter(h => Math.hypot(h[0] - gx, h[1] - gy) < 9)); c.spot = null; } } if (!c.rush && !c.fooled && c.runs > 1 && c.charge > 2 && c.charge < 4 && c.dist() < 9 && Math.random() < dt * .5) return 'feint'; }, exit(c) { c.n.reachT = 0; c.n.jawT = 0; } },
  /** Stops dead with its head up. It has not finished. */
  feint: { enter(c) { c.fooled = true; c.wait = rand(1.4, 2.4); c.n.twitch = 1; c.g.bus.emit('feint', c); }, update(c, dt) { c.halt(dt); if (c.n.gait === 'walk') c.n.gaze(B(c.g.player.x, c.g.player.y, c.g.player.h)); c.wait -= dt; if (c.wait <= 0 || (c.spots() && c.dist() < 3.2)) { if (c.dist() < 7 && !c.g.hiding.active) c.goal = [c.g.player.x, c.g.player.y]; return 'run'; } }, exit(c) { c.n.twitch = 0; } },
  /** It knows which door. It has nothing to open it with, so it runs down leaning on it. */
  lean: { enter(c) { c.i = c.witness; c.n.gait = 'walk'; c.atDoor = true; c.th = 0; c.g.bus.emit('leaning', c); }, update(c, dt) { c.halt(dt); const L = c.g.world.L.lockers[c.i]; c.n.turn(c.n.yawTo(L[0], L[1]), 5, dt); c.n.leanT = 1; c.charge -= dt; c.th -= dt; if (c.th <= 0) { c.th = rand(.5, 1.3); c.g.audio.play(Math.random() < .5 ? 'lockerRattle' : 'knock', { vol: .7, rate: rand(.7, .9), pos: c.n.world('head'), ref: 2 }); if (c.g.hiding.active) c.g.player.shake = Math.max(c.g.player.shake, .25); } if (!c.g.hiding.active) { c.rush = true; return 'run'; } if (c.charge <= 0) { c.g.bus.emit('outlasted', c); return 'rest'; } }, exit(c) { c.n.leanT = 0; c.atDoor = false; c.witness = -1; } },
  /** Runs, stops to wind, runs. The gap opens and closes. */
  hunt: { enter(c) { c.phase = c.first ? 'wind' : 'go'; c.left = c.clicks; c.k = .1; c.charge = c.burst; c.n.gait = 'crawl'; }, update(c, dt) {
    const p = c.g.player; if (c.phase === 'wind') { c.halt(dt); c.n.windT = 1; c.n.slackT = .25; c.k -= dt; if (c.k <= 0) { if (c.left-- > 0) { c.k = .30; c.click(c.clicks - c.left); } else { c.phase = 'go'; c.charge = c.burst; c.n.windT = 0; c.n.slackT = 0; c.n.crick = 0; c.n.gait = pick(GAIT_NAMES.filter(q => q !== c.n.gait)); c.g.audio.play('protoCry', { vol: .55, rate: rand(.9, 1.15), pos: c.n.world('head'), ref: 3.4 }); } } return; }
    const d = c.dist(); c.n.jawT = .6 + .4 * Math.sin(c.n.ph); c.n.reachT = d < 2 && c.n.gait === 'walk' ? 1 : 0; c.charge -= dt; /* twice in a pursuit the spring gives out with its fingers already closing */ if (c.slips > 0 && d < 1.5 && c.pace > 2) { c.slips--; c.phase = 'wind'; c.left = c.clicks; c.k = .55; c.n.reachT = 1; c.n.jawT = 1.2; c.n.crick = rand(-.9, .9); p.shake = Math.max(p.shake, .6); c.g.audio.play('springDown', { vol: .9, pos: c.n.world('torso'), ref: 3 }); c.g.audio.play('bone', { vol: 1, rate: .8, pos: c.n.world('head'), ref: 3 }); c.g.bus.emit('slipped', c); return; } const [x, y] = c.aim(p.x, p.y), there = c.w.go(x, y, c.pace * (d > 9 ? 1.12 : d < 2.6 ? .88 : 1), 8, dt); if (there && c.atLine === undefined && c.g.world.safe(p.x, p.y)) { c.atLine = true; c.g.bus.emit('atLine', c); } if (c.charge <= 0) { c.phase = 'wind'; c.left = c.clicks; c.k = .25; } }, exit(c) { c.n.windT = 0; c.n.reachT = 0; c.n.jawT = 0; c.atLine = undefined; c.first = false; } },
};
