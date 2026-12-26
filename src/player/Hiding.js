/** Lockers. Climb in, look out through the louvres, keep still. A witness makes the door useless. */
import { B, clamp, angDelta } from '../core/util.js';
export class Hiding {
  constructor(g) { this.g = g; this.at = -1; this.fidget = 0; this.rattles = 0; }
  get active() { return this.at >= 0; }
  /** Something has its ear to the door. */
  get listened() { const { g } = this; return g.sentry.atDoor || g.clock.atDoor || g.warden.atDoor; }
  /** Places the doors and offers every locker of the current area. */
  offer() { const { g } = this, w = g.world; (w.L.lockers || []).forEach((l, i) => { const [x, y, f] = l; g.inter.add('locker' + i, { pos: B(x - Math.sin(f) * .28, y + Math.cos(f) * .28, w.crate ? .62 : 1.0), r: w.crate ? .6 : .42, reach: w.crate ? 1.7 : 1.45, text: w.hideText || 'Hide in the locker', when: () => !this.active && !this.busy && !(w.crate && g.story.no !== 6 && (g.player.rush || g.warden.fsm.name === 'hunt')), on: () => this.enter(i) }); }); }
  reset() { this.at = -1; this.busy = false; this.fidget = this.rattles = 0; this.told = false; this.g.player.hidden = null; this.g.player.hideArm = false; this.g.inter.only = null; }
  async enter(i) {
    const { g } = this, { player: p, audio, world: w } = g, [x0_, y0_, f] = w.L.lockers[i], c = w.crate, x = x0_ - (c ? Math.sin(f) * .17 : 0), y = y0_ + (c ? Math.cos(f) * .17 : 0); this.busy = true; /* somebody may have had the same idea */ if (!c && await g.jumps.spill(i)) { this.busy = false; return; } g.bus.emit('hiding', i); p.canMove = false; p.hideArm = true; p.hidden = { yaw: f, low: c ? .82 : 0 }; w.locker(i, 1, .22); audio.play(c ? 'paper' : 'lockerOpen', { vol: .5 }); const x0 = p.x, y0 = p.y, yaw = p.yaw, t = angDelta(p.yaw, f), out = Math.hypot(x - x0, y - y0); p.torch.on = false;
    await g.tween(.16 + out * .22, k => { p.x = x0 + (x - x0) * k; p.y = y0 + (y - y0) * k; p.yaw = yaw + t * k; if (c) p.lift = .42 * Math.sin(Math.PI * k); }); p.lift = 0; w.locker(i, 0, .28); await g.wait(.24); audio.play(c ? 'woodfit' : 'lockerShut', { vol: .4 }); this.at = i; this.busy = false; this.fidget = 0; this.rattles = 0; this.since = g.t; g.inter.only = 'unhide'; g.inter.add('unhide', { pos: () => { const c = g.r.camera; return c.getWorldPosition(c.position.clone()).add(c.getWorldDirection(c.position.clone())); }, r: 1, reach: 3, text: c ? 'Climb out' : 'Step out', on: () => this.leave() });
  }
  async leave() {
    const { g } = this, { player: p, audio, world: w } = g, i = this.at, [x, y, f] = w.L.lockers[i]; this.busy = true; this.at = -1; g.inter.remove('unhide'); g.inter.only = null; w.locker(i, 1, .22); audio.play(w.crate ? 'paper' : 'lockerOpen', { vol: .5 }); g.bus.emit('left', i); g.bus.emit('noise', { x, y, loud: .3 }); const out = w.crate ? .86 : .72; await g.wait(.12); await g.tween(.32, k => { p.x = x - Math.sin(f) * out * k; p.y = y + Math.cos(f) * out * k; if (w.crate) p.lift = .4 * Math.sin(Math.PI * k); }); p.lift = 0; p.hidden = null; p.hideArm = false; p.canMove = true; this.busy = false; w.locker(i, 0, .5);
  }
  /** Stay in long enough and it turns out there is somebody behind you. Nothing to see, and nothing in there afterwards. */
  async #company() {
    const { g } = this, i = this.at, p = g.player, here = () => this.at === i, back = () => B(p.x + Math.sin(p.hidden?.yaw ?? p.yaw) * .22, p.y - Math.cos(p.hidden?.yaw ?? p.yaw) * .22, .95); this.told = true; g.audio.play('breathIn', { vol: .5, rate: 1.25, pos: back(), ref: .8 }); await g.wait(1.9); if (!here()) return; g.audio.play('breathOut', { vol: .5, rate: 1.25, pos: back(), ref: .8 }); await g.wait(1.7); if (!here()) return; await g.say('pip', 'Has it gone?', { pos: back() }); if (!here()) return; await g.wait(1.2); p.shake = Math.max(p.shake, .2); g.bus.emit('company'); await g.say(null, 'There is no room in here for anybody else.');
  }
  update(dt) {
    if (!this.active) return; if (!this.told && this.g.t - this.since > 21 && this.g.fear < .5 && !this.listened && this.g.story.no < 5) this.#company(); const { g } = this, p = g.player, m = Math.abs(g.input.dx) + Math.abs(g.input.dy); p.yaw = p.hidden.yaw + clamp(angDelta(p.hidden.yaw, p.yaw), -.42, .42); p.pitch = clamp(p.pitch, -.3, .35);
    // only counted while something is listening at the door
    this.fidget = this.listened ? Math.max(0, this.fidget + m - dt * 90) : 0; if (this.fidget > 420) { this.fidget = 0; this.rattles++; g.audio.play(g.world.crate ? 'paper' : 'lockerRattle', { vol: .7 }); g.crates.bump(this.at); g.bus.emit('rattle', this.rattles); }
  }
}
