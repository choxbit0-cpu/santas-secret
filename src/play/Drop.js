/** You did say you liked them. One very large one of whatever it was falls out of the ceiling, once, and again when it is all over.
 *  There is a shadow on the floor and a whistle, and nearly two seconds to move. */
import * as THREE from 'three';
import { B, rand } from '../core/util.js';
import { HUNTERS } from './Baubles.js';
const M = (c, e = .06) => new THREE.MeshStandardMaterial({ color: c, roughness: .75, flatShading: true, emissive: c, emissiveIntensity: e });
const cyl = (r0, r1, h, c, y, n = 12) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(r1, r0, h, n), M(c)); m.position.y = y + h / 2; return m; }, ball = (r, c, x, y, z, s = [1, 1, 1]) => { const m = new THREE.Mesh(new THREE.SphereGeometry(r, 12, 8), M(c)); m.position.set(x, y, z); m.scale.set(...s); return m; };
const dome = (r, c, y, s) => { const m = new THREE.Mesh(new THREE.SphereGeometry(r, 14, 6, 0, 6.29, 0, 1.571), M(c)); m.position.y = y; m.scale.y = s; return m; }, ring = (R, r, c, y) => { const m = new THREE.Mesh(new THREE.TorusGeometry(R, r, 8, 16), M(c)); m.rotation.x = Math.PI / 2; m.position.y = y; return m; }, dots = (n, R, y, h, C, s = .05) => Array.from({ length: n }, (_, i) => { const a = i * 2.4, r = R * Math.sqrt((i + .5) / n); return ball(s, C[i % C.length], Math.cos(a) * r, y + h * Math.sqrt(1 - (r / R) ** 2 * .9), Math.sin(a) * r, [1, .5, 1.5]); });
/** What each of them looks like, sitting on the floor, about a metre and a half across. */
const MAKE = {
  burgers: () => [cyl(.68, .76, .2, '#b9702c', 0), cyl(.78, .78, .17, '#4a2413', .2), (() => { const m = new THREE.Mesh(new THREE.BoxGeometry(1.3, .05, 1.3), M('#e8a91c')); m.position.y = .4; m.rotation.y = .5; return m; })(), cyl(.74, .72, .08, '#b8281c', .43), cyl(.86, .82, .07, '#4f8a26', .5, 9), dome(.78, '#c47a31', .56, .62), ...dots(16, .6, .56, .46, ['#f0e2b4'], .045)],
  pizza: () => [cyl(.95, .95, .1, '#c98a3c', 0, 16), cyl(.84, .84, .06, '#b98a2a', .08, 16), ...[0, 1, 2, 3, 4, 5, 6].map(i => { const a = i * .9, r = i ? .55 : 0, m = cyl(.15, .15, .04, '#9c2517', .13, 9); m.position.x = Math.cos(a) * r; m.position.z = Math.sin(a) * r; return m; })],
  doughnuts: () => [ring(.5, .3, '#c98a45', .3), (() => { const m = ring(.5, .31, '#d8668f', .37); m.scale.z = .75; return m; })(), ...Array.from({ length: 18 }, (_, i) => { const a = i * .35, r = .5 + .14 * Math.sin(i * 2.1); return ball(.035, ['#f4e04a', '#5ab0e0', '#f0f0f0'][i % 3], Math.cos(a) * r, .59, Math.sin(a) * r, [1, .6, 2]); })],
  cookies: () => [cyl(.8, .74, .2, '#b98545', 0, 13), ...dots(12, .62, .2, .01, ['#3a1c0e'], .09)],
  cake: () => [cyl(.8, .8, .45, '#cdb9a4', 0, 16), cyl(.55, .55, .4, '#cdb9a4', .45, 16), ring(.8, .06, '#b8283a', .45), ring(.55, .05, '#b8283a', .85), ...[0, 1, 2, 3, 4].flatMap(i => { const a = i * 1.257, c = cyl(.025, .025, .22, '#7ab0d8', .85, 6), f = ball(.045, '#ffb030', 0, 1.12, 0, [1, 1.6, 1]); f.material.emissiveIntensity = 1; for (const m of [c, f]) { m.position.x = Math.cos(a) * .32; m.position.z = Math.sin(a) * .32; } return [c, f]; })],
  bananas: () => [0, 1, 2].flatMap(k => Array.from({ length: 9 }, (_, i) => { const a = -1 + i * .25; return ball(.17 - Math.abs(i - 4) * .018, i === 0 || i === 8 ? '#4a3414' : '#e6c02e', Math.sin(a) * .85, .95 - Math.cos(a) * .75, (k - 1) * .26, [1.2, 1, 1]); })),
  ducks: () => [ball(.62, '#b98a14', 0, .48, 0, [1, .78, 1.2]), ball(.38, '#b98a14', 0, 1.1, .42), ball(.17, '#d8641c', 0, 1.05, .82, [1.3, .4, 1.1]), ball(.06, '#111111', .2, 1.2, .73), ball(.06, '#111111', -.2, 1.2, .73), ball(.24, '#b98a14', 0, .72, -.75, [1, .8, 1.2])],
  football: () => [ball(.7, '#e6e2d8', 0, .7, 0), ...[[0, 1, 0], [.9, .4, 0], [.28, .4, .85], [-.72, .4, .52], [-.72, .4, -.52], [.28, .4, -.85], [0, -1, 0], [-.9, -.4, 0], [.72, -.4, .52], [-.28, -.4, .85], [-.28, -.4, -.85], [.72, -.4, -.52]].map(([x, y, z]) => ball(.2, '#1a1a1c', x * .55, .7 + y * .55, z * .55))],
  money: () => [cyl(.85, .85, .2, '#c79a28', 0, 18), ring(.76, .05, '#e8c558', .2), cyl(.3, .3, .06, '#e8c558', .18, 5)],
  'ice cream': () => [cyl(.12, .5, .9, '#b9803c', 0, 10), ball(.5, '#e8a0b0', 0, 1.1, 0), ball(.4, '#f0e8d4', .1, 1.62, 0), ball(.12, '#b01c24', .1, 2.05, 0)],
};
export class Drop {
  constructor(g) { this.g = g; this.reset(); }
  reset() { this.clear(); this.due = Infinity; this.busy = false; const w = this.g.store.tale.wish; if (w && !w.fell) this.think(); }
  clear() { for (const o of [this.o, this.s]) o?.removeFromParent(); this.o = this.s = null; }
  /** It has been asked for. It takes them a little while to make. */
  think() { this.due = this.g.t + rand(75, 150); }
  get word() { return this.g.store.tale.wish?.word || ''; }
  /** No model for it: a crate, with the word on. */
  #crate(word) {
    const M0 = this.g.areas.works, o = new THREE.Group(), a = M0.make('present'), b = M0.make('present_lid'), H = 1.9; a.scale.set(1.7, H, 1.7); b.scale.set(1.7, 1.7, 1.7); b.position.y = .34 * H; o.add(a, b); const c = document.createElement('canvas'); c.width = 256; c.height = 64; const x = c.getContext('2d'); x.fillStyle = '#d9c79c'; x.fillRect(0, 0, 256, 64); x.fillStyle = '#2a1408'; x.textAlign = 'center'; x.textBaseline = 'middle'; let s = 44; do x.font = `bold ${s}px Georgia, serif`; while (x.measureText(word.toUpperCase()).width > 236 && --s > 12); x.fillText(word.toUpperCase(), 128, 34); const t = new THREE.CanvasTexture(c); t.magFilter = THREE.NearestFilter; t.colorSpace = THREE.SRGBColorSpace;
    for (let k = 0; k < 4; k++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(.8, .2), new THREE.MeshStandardMaterial({ map: t, roughness: .9 })), r = k * Math.PI / 2, d = .43 * 1; m.position.set(Math.sin(r) * d, .36, Math.cos(r) * d); m.rotation.y = r; o.add(m); } return o;
  }
  build(w) { const o = new THREE.Group(), f = MAKE[w.kind]; f ? o.add(...f()) : o.add(this.#crate(w.word)); o.rotation.y = rand(0, 6); return o; }
  /** Comes down on a spot. Resolves when it has landed. */
  async fall(w, x, y, sec = 1.9, from = 7) {
    const { g } = this; this.clear(); const o = this.o = this.build(w), s = this.s = new THREE.Mesh(new THREE.CircleGeometry(.95, 20), new THREE.MeshBasicMaterial({ color: '#000', transparent: true, opacity: 0, depthWrite: false })); s.rotation.x = -Math.PI / 2; s.position.copy(B(x, y, .03)); s.renderOrder = 2; o.position.copy(B(x, y, from)); g.world.root.add(o, s); g.audio.play('whistle', { vol: .8, rate: 1.9 / sec, pos: B(x, y, 2.5), ref: 4 }); const spin = rand(-1.6, 1.6), r0 = o.rotation.y, t0 = g.t;
    await g.until(() => { const k = Math.min(1, (g.t - t0) / sec); o.position.y = from * (1 - k * k); o.rotation.y = r0 + spin * k; s.scale.setScalar(.25 + .75 * k); s.material.opacity = .72 * k; return k >= 1; }); g.audio.play('splat', { vol: 1, pos: B(x, y, .3), ref: 4 }); g.audio.play('drop', { vol: 1, rate: .55 }); g.audio.play('subdrop', { vol: .5 }); const p = g.player; p.shake = Math.max(p.shake, 1.3); g.bus.emit('noise', { x, y, loud: 1.6 }); g.tween(.3, k => { const q = 1 - .28 * Math.sin(Math.PI * k); o.scale.set(1 + (1 - q) * .8, q, 1 + (1 - q) * .8); });
  }
  get fair() { const { g } = this, p = g.player; return g.state === 'play' && g.story.no < 5 && p.enabled && p.canMove && !p.look && !p.rush && !p.override && !p.hidden && !g.hiding.active && !g.bench.active && !g.repair.active && !g.board.active && !g.stock.active && !g.hud.talking && !g.jumps.busy && !g.tempt.walk && !g.choir.on && !g.haunt.active && g.world !== g.areas.home && g.fear < .5 && !HUNTERS.some(([a]) => g[a].active); }
  update() { const { g } = this; if (g.t < this.due || this.busy || !this.fair) return; this.due = Infinity; const w = g.store.tale.wish; if (w && !w.fell) this.#deliver(w); }
  async #deliver(w) {
    const { g } = this, p = g.player; this.busy = true; g.store.tell({ wish: { ...w, fell: true } }); const x = p.x, y = p.y; await this.fall(w, x, y); if (Math.hypot(p.x - x, p.y - y) < .9 && !p.hidden && g.state === 'play') { await this.squash(w); return; }
    const v = B(x, y, .5); this.s?.removeFromParent(); this.busy = false; await g.wait(1.1); const m = g.elves.marnie; if (!g.hud.talking) await (m.visible && m.root.position.distanceTo(p.pos) < 14 ? g.say('marnie', 'That’ll be yours, love.') : g.say('pa', 'Oh dear. That one was for you.', { pos: B(p.x + 5, p.y + 3, 2.6) })); await g.wait(12); await g.until(() => !g.onScreen(v, .3) && Math.hypot(p.x - x, p.y - y) > 4, 200); this.clear();
  }
  /** It was on top of you. */
  async squash(w) { const { g } = this, S = g.store.save, no = g.story.no; g.cancel(); g.player.enabled = false; g.fade(1, 0); g.inter.list.clear(); g.hud.objective(''); g.hud.hint(''); this.clear(); g.bus.emit('squashed'); g.audio.hush(1.6, 0); await g.wait(1.3); g.audio.play('quack', { vol: .4, rate: .8 }); g.hud.card('', `Well. You did say you liked ${w.word}.`); await g.wait(3.6); g.hud.card(); this.busy = false; g.play(S?.shift === no ? S.id : 'start', no); }
  /** Last of all. The story is finished, it is Christmas morning, and somebody looks up. */
  async finale() {
    const { g } = this, w = g.store.tale.wish, p = g.player; if (!w) return; g.cancel(); g.enter('factory'); g.key.intensity = 0; g.keyAt = null; g.santa.visible = g.old.visible = false; for (const e of Object.values(g.elves)) e.visible = false; g.light.snap('dawn'); g.audio.scape('dawn', 1); g.setFear(0); p.enabled = false; p.lift = 0; p.look = null; p.override = false; p.torch.has = p.torch.on = false; p.place(-6, -4.6, .3); g.inter.list.clear(); g.fade(0, 1.8); await g.wait(2.4); await g.say(null, 'Well. At least that’s all over.'); await g.wait(.5); const x = p.x, y = p.y; this.clear();
    g.audio.play('click', { vol: .6 }); await g.say('pa', w.kind === 'crate' ? 'You told me what you like. I do remember, you know.' : `You said you liked ${w.kind}.`, { pos: B(x + 4, y + 3, 3) }); const go = this.fall(w, x, y, 2.3, 9); p.look = { get x() { return x - .02; }, get y() { return y + .3; }, z: 9, k: 3 }; await Promise.race([go, g.until(() => this.o && this.o.position.y < 1.9)]); g.fade(1, 0); await go; g.bus.emit('squashed'); this.clear(); p.look = null; await g.wait(1.4); g.audio.play('quack', { vol: .5 }); g.hud.card('', `You did say you liked ${w.word}.`); await g.wait(4.2); g.hud.card(); g.store.tell({ wish: null });
  }
}
