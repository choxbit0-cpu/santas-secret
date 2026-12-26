/** What every shift shares: speech, small observations, and the close-up when he gets you. */
import { jerk, hit, dread, shiver } from '../play/shock.js'; import * as THREE from 'three';
import { B } from '../core/util.js';
export class Shift {
  constructor(g) { this.g = g; }
  say(who, t, o = {}) { return this.g.say(who, t, o); }
  /** A thing the player can look at and have a thought about. */
  think(id, pos, text, line, o = {}) { const L = [].concat(line); let n = 0; this.g.inter.add(id, { pos: B(...pos), text, on: () => this.say(null, L[Math.min(n++, L.length - 1)]), ...o }); }
  /** Waits for one use of an interaction, then removes it. */
  async use(id, o) { let hit = false; this.g.inter.add(id, { ...o, on: () => { hit = true; o.on?.(); } }); await this.g.until(() => hit); this.g.inter.remove(id); }
  /** Bus events that end with the beat. */
  on(e, f) { this.offs.push(this.g.bus.on(e, f)); }
  /** Any loose object, put into whichever area is showing. */
  prop(name, s, x, y, z, ry = 0) { const o = this.g.areas.works.make(name, s); this.g.world.root.add(o); o.position.copy(B(x, y, z)); o.rotation.y = ry; this.props.push(o); return o; }
  /** A paper pinned to something upright, or lying flat. */
  paper(id, x, y, z, text, o = {}) { const m = this.prop('paper', 1, x, y, z, o.ry || 0); if (o.wall) m.rotation.set(Math.PI / 2, 0, 0); this.g.inter.add('p-' + id, { pos: B(x, y, z), r: .32, reach: 1.95, text, on: async () => { this.g.inter.remove('p-' + id); m.removeFromParent(); await this.g.pockets.read(id); o.then?.(); } }); return m; }
  /** Waits until a machine is mended, offering its panel as often as it takes. */
  async mend(id) { const { g } = this, J = g.repair.jobs[id], v = J.panel.getWorldPosition(new THREE.Vector3()); if (J.done) return; g.inter.add('panel-' + id, { pos: v, r: .55, reach: 1.9, text: () => J.touched ? 'Go on mending' : 'Open the panel', when: () => !J.done && !g.repair.active, on: () => { J.touched = true; g.repair.begin(id); } }); await g.until(() => J.done && !g.repair.active); g.inter.remove('panel-' + id); }
  /** Moves the head somewhere the feet cannot follow, and back again when p is null. */
  async lean(p, at, s) {
    const { g } = this, pl = g.player, c = g.r.camera; pl.look = null; if (p) { pl.canMove = false; pl.override = true; pl.hideArm = true; } const a = c.position.clone(), q = c.quaternion.clone(), b = p ? B(...p) : B(pl.x, pl.y, pl.h), m = new THREE.Object3D(); if (p) { const d = B(...at).sub(b).normalize(); m.quaternion.setFromEuler(new THREE.Euler(Math.asin(d.y), Math.atan2(-d.x, -d.z), 0, 'YXZ')); } else m.quaternion.setFromEuler(new THREE.Euler(pl.pitch, pl.yaw, 0, 'YXZ'));
    await g.tween(s, k => { c.position.lerpVectors(a, b, k); c.quaternion.slerpQuaternions(q, m.quaternion, k); }); if (!p) { pl.override = false; pl.canMove = true; pl.hideArm = false; }
  }
  /** Seconds since the last frame, awaited. */
  async tick() { const t = this.g.t; await this.g.wait(0); return this.g.t - t; }
  /** Shared close-up used by the finale and by being caught. */
  /** Four ways for it to end, and never the same one twice running. Sometimes the dark is not the end of it. */
  async scare() {
    const { g } = this; if (g.heat < .2) return this.#tap(); const way = this.way = ((this.way ?? Math.floor(Math.random() * 4)) + 1 + Math.floor(Math.random() * 3)) % 4, twice = this.twice ?? Math.random() < .45 * g.heat; await dread(g, .35 + .3 * g.heat); await [this.#lunge, this.#above, this.#swallow, this.#blinks][way].call(this);
    if (twice && way !== 1) { g.audio.hush(.9, 0); await g.wait(.5 + Math.random() * .6); this.#front(); this.#put(.74, 1.7); g.santa.snap(); g.fade(0, 0); this.#roar(27); const t = g.t; await g.until(() => { this.#put(.74, 1.7); shiver(g.santa.body.rotation, g.t, 1); return g.t - t > .28; }); this.#let(); } g.audio.play('ring', { vol: .10, wet: 0 });
  }
  /** The first night he only taps you on the shoulder. You never see who it was. */
  async #tap() { const { g } = this, { player, audio, light } = g; Object.assign(player, { enabled: false, canMove: false, hideArm: true }); g.santa.visible = false; g.fade(1, .12); audio.hush(1.2, .05); await g.wait(.9); audio.play('breathIn', { vol: .5, rate: .8 }); await g.wait(.7); audio.play('woodfit', { vol: .6, rate: .6 }); player.shake = .4; await g.wait(.6); light.snap('black'); audio.scape('silent', .02); player.look = null; player.hideArm = false; g.setFear(0); await g.say('santa', 'Caught you napping.'); }
  /** In front of you, looking at you, and you at him. */
  #front() { const { g } = this, { player, santa } = g; this.fwd = this.#seize(); santa.look.w = 1; const head = () => santa.world('head'); player.look = { get x() { return head().x; }, get y() { return -head().z; }, get z() { return head().y - .10; }, k: 22 }; }
  #put(D, jaw) { const { player, santa } = this.g, f = this.fwd; santa.root.position.set(player.x + f[0] * D, 0, -(player.y + f[1] * D)); santa.face(player.x, -player.y, 1e3, 1); if (jaw !== undefined) santa.jaw = jaw; }
  #roar(zoom = 22) { hit(this.g, { cry: [['santaRoar', { vol: .85, wet: .3 }], ['cry', { vol: .45, wet: .2, delay: .06 }]], zoom }); this.g.hud.blood(); }
  /** Dark. Then a glimpse of him down the room, standing. Dark. A nearer one. He does not move while you can see him. */
  async #blinks() {
    const { g } = this, { audio } = g; for (const [D, h, t] of [[4.2, .15, .55], [2.5, .5, .45], [1.35, .9, .38]]) { g.fade(1, 0); audio.hush(1, 0); await g.wait(.42); this.#front(); Object.assign(g.santa, { hunch: h, hunchT: h, reach: 0, reachT: 0, twitch: 0, embrace: 0 }); this.#put(D, .2); g.santa.snap(); await g.wait(.05); g.fade(0, 0); audio.play('bone', { vol: .7, rate: .7 + Math.random() * .3 }); const t0 = g.t; await g.until(() => { this.#put(D); return g.t - t0 > t; }); }
    Object.assign(g.santa, { hunchT: 1.05, reachT: 1, twitch: 1.4, embrace: 1 }); this.#roar(24); await g.tween(.18, k => this.#put(1.35 - .55 * jerk(k, 3), .2 + 1.4 * k)); const t0 = g.t; await g.until(() => { this.#put(.80, 1.6); shiver(g.santa.body.rotation, g.t, .8); return g.t - t0 > .55; }); this.#let(); audio.play('bite', { vol: .9, wet: .05 });
  }
  #seize() { const { g } = this, { player, audio, santa, light } = g; g.keyAt = null; santa.stop(); Object.assign(santa, { form: 'monster', hunch: 1.05, hunchT: 1.05, speed: 0, gal: 0, jaw: .2, reach: 1, reachT: 1, twitch: 1.4, visible: true, embrace: 1 }); santa.look.w = 1; santa.look.max = 1.4; Object.assign(player, { enabled: false, canMove: false, hideArm: true }); light.snap('red'); light.level.E = 1.25; g.face(1); g.setFear(1); return [-Math.sin(player.yaw), Math.cos(player.yaw)]; }
  #let() { const { g } = this, { player, audio, santa, light } = g; g.fade(1, 0); g.face(0); light.snap('black'); audio.scape('silent', .02); santa.visible = false; santa.embrace = 0; santa.body.rotation.set(0, 0, 0); santa.body.position.y = 0; player.look = null; player.hideArm = false; g.setFear(0); }
  /** Dark, and quiet, and nobody there. Then he is hanging in front of you the wrong way up. */
  async #above() {
    const { g } = this, { player, audio, santa, light } = g; Object.assign(player, { enabled: false, canMove: false, hideArm: true }); santa.visible = false; light.snap('black'); g.fade(1, 0); audio.scape('silent', .02); audio.play('breathOut', { vol: .7, rate: .7 }); await g.wait(.85); const f = this.#seize(); santa.reach = santa.reachT = .5; santa.hunch = santa.hunchT = .12; santa.body.rotation.z = Math.PI; let H = 3.5; const D = 1.12, head = () => santa.world('head'), put = () => { santa.body.position.y = H; santa.root.position.set(player.x + f[0] * D, 0, -(player.y + f[1] * D)); santa.face(player.x, -player.y, 1e3, 1); }; put(); santa.look.w = 0; santa.snap(); player.look = { x: player.x + f[0], y: player.y + f[1], z: player.h - .02, k: 30 }; await g.wait(.05); const up = head().y - H; g.fade(0, 0); audio.play('bone', { vol: 1, rate: .7 }); await g.tween(.30, k => { H = player.h + .10 - up + .55 * (1 - k); santa.jaw = .3; put(); }); audio.hush(.6, 0); await g.wait(.55); this.#roar(18); await g.tween(.16, k => { santa.jaw = .3 + 1.2 * k; H = player.h + .10 - up - .06 * k; put(); }); g.hud.blood(); await g.wait(.42); this.#let();
  }
  /** He bends down and it goes over your head. */
  async #swallow() {
    const { g } = this, { player, audio, santa } = g, f = this.#seize(), head = () => santa.world('head'); let D = 1.5; const put = () => { santa.root.position.set(player.x + f[0] * D, 0, -(player.y + f[1] * D)); santa.face(player.x, -player.y, 1e3, 1); }; put(); santa.snap(); let dip = .02; player.look = { get x() { return head().x; }, get y() { return -head().z; }, get z() { return head().y - dip; }, k: 14 }; audio.play('sting', { vol: .45 }); audio.play('gurgle', { vol: .8, rate: .7 }); await g.tween(.75, k => { D = 1.5 - .45 * k; santa.jaw = .3 + .9 * k; dip = .02 + .14 * k; put(); }); this.#roar(20); await g.tween(.34, k => { D = 1.05 - .14 * k * k; santa.jaw = 1.2 + 1.1 * k; dip = .16 + .16 * k; put(); }); this.#let(); audio.play('bite', { vol: .9, rate: .9, wet: .05 }); audio.play('gulp', { vol: .7, delay: .55, wet: .05 });
  }
  /** He is just there, and does nothing, for as long as you can stand it. */
  async #lunge() {
    const { g } = this; this.#front(); Object.assign(g.santa, { hunch: .8, hunchT: .8, reach: 0, reachT: 0, twitch: 0, embrace: 0 }); this.#put(1.75, .1); g.santa.snap(); g.audio.hush(1.1, 0); const t0 = g.t, T = .5 + Math.random() * .5; await g.until(() => { this.#put(1.75); g.santa.body.rotation.z = g.t - t0 > T * .5 ? .30 : 0; return g.t - t0 > T; });
    Object.assign(g.santa, { hunchT: 1.05, reachT: 1, twitch: 1.4, embrace: 1 }); this.#roar(); await g.tween(.20, k => this.#put(1.75 - .95 * jerk(k, 3), .2 + 1.4 * k)); g.player.shake = 1.4; const t1 = g.t; await g.until(() => { this.#put(.80, 1.6); shiver(g.santa.body.rotation, g.t, 1); return g.t - t1 > .7; }); this.#let(); g.audio.play('bite', { vol: .8, wet: .05 });
  }
}
