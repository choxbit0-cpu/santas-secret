/** Lockers. Climb in, look out through the louvres, keep still. A witness makes the door useless. */
import { B, clamp, angDelta } from '../core/util.js';
export class Hiding {
  constructor(g) { this.g = g; this.at = -1; this.fidget = 0; this.rattles = 0; }
  get active() { return this.at >= 0; }
  /** Places the doors and offers every locker of the current area. */
  offer() { const { g } = this, w = g.world; (w.L.lockers || []).forEach((l, i) => { const [x, y, f] = l; g.inter.add('locker' + i, { pos: B(x - Math.sin(f) * .28, y + Math.cos(f) * .28, 1.0), r: .42, reach: 1.45, text: w.hideText || 'Hide in the locker', when: () => !this.active && !this.busy, on: () => this.enter(i) }); }); }
  reset() { this.at = -1; this.busy = false; this.fidget = this.rattles = 0; this.told = false; this.g.player.hidden = null; this.g.player.hideArm = false; this.g.inter.only = null; }
  async enter(i) {
    const { g } = this, { player: p, audio, world: w } = g, [x, y, f] = w.L.lockers[i]; this.busy = true; /* somebody may have had the same idea */ if (await g.jumps.spill(i)) { this.busy = false; return; } g.bus.emit('hiding', i); p.canMove = false; p.hideArm = true; p.hidden = { yaw: f }; w.locker(i, 1, .22); audio.play('lockerOpen', { vol: .5 }); const x0 = p.x, y0 = p.y, yaw = p.yaw, t = angDelta(p.yaw, f), out = Math.hypot(x - x0, y - y0); p.torch.on = false;
    await g.tween(.16 + out * .22, k => { p.x = x0 + (x - x0) * k; p.y = y0 + (y - y0) * k; p.yaw = yaw + t * k; }); w.locker(i, 0, .28); await g.wait(.24); audio.play('lockerShut', { vol: .4 }); this.at = i; this.busy = false; this.fidget = 0; this.rattles = 0; this.since = g.t; g.inter.only = 'unhide'; g.inter.add('unhide', { pos: () => { const c = g.r.camera; return c.getWorldPosition(c.position.clone()).add(c.getWorldDirection(c.position.clone())); }, r: 1, reach: 3, text: 'Step out', on: () => this.leave() });
  }
  async leave() {
    const { g } = this, { player: p, audio, world: w } = g, i = this.at, [x, y, f] = w.L.lockers[i]; this.busy = true; this.at = -1; g.inter.remove('unhide'); g.inter.only = null; w.locker(i, 1, .22); audio.play('lockerOpen', { vol: .5 }); g.bus.emit('noise', { x, y, loud: .3 }); await g.wait(.12); await g.tween(.32, k => { p.x = x - Math.sin(f) * .72 * k; p.y = y + Math.cos(f) * .72 * k; }); p.hidden = null; p.hideArm = false; p.canMove = true; this.busy = false; w.locker(i, 0, .5);
  }
  /** Stay in long enough and it turns out there is somebody behind you. Nothing to see, and nothing in there afterwards. */
  async #company() {
    const { g } = this, i = this.at, p = g.player, here = () => this.at === i, back = () => B(p.x + Math.sin(p.hidden?.yaw ?? p.yaw) * .22, p.y - Math.cos(p.hidden?.yaw ?? p.yaw) * .22, .95); this.told = true; g.audio.play('breathIn', { vol: .5, rate: 1.25, pos: back(), ref: .8 }); await g.wait(1.9); if (!here()) return; g.audio.play('breathOut', { vol: .5, rate: 1.25, pos: back(), ref: .8 }); await g.wait(1.7); if (!here()) return; await g.say('pip', 'Has it gone?', { pos: back() }); if (!here()) return; await g.wait(1.2); p.shake = Math.max(p.shake, .2); g.bus.emit('company'); await g.say(null, 'There is no room in here for anybody else.');
  }
  update(dt) {
    if (!this.active) return; if (!this.told && this.g.t - this.since > 21 && this.g.fear < .5 && !this.g.sentry.atDoor && !this.g.clock.atDoor && this.g.story.no < 5) this.#company(); const { g } = this, p = g.player, m = Math.abs(g.input.dx) + Math.abs(g.input.dy); p.yaw = p.hidden.yaw + clamp(angDelta(p.hidden.yaw, p.yaw), -.42, .42); p.pitch = clamp(p.pitch, -.3, .35);
    // only counted while something is listening at the door
    this.fidget = g.sentry.atDoor || g.clock.atDoor ? Math.max(0, this.fidget + m - dt * 90) : 0; if (this.fidget > 420) { this.fidget = 0; this.rattles++; g.audio.play('lockerRattle', { vol: .7 }); g.bus.emit('rattle', this.rattles); }
  }
}
