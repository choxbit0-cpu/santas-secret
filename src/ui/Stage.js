/** Who is standing in the factory behind the title. They take turns, and the lamp goes out whenever they change places. */
import * as THREE from 'three';
import { clamp, rand } from '../core/util.js';
const EYE = [1.4, 1.28, 3.1], AT = [5.05, 2.2], YAW = Math.atan2(EYE[0] - AT[0], EYE[2] - AT[1]);
const CAST = {
  sack: { sec: 15, key: 26, on(g, s) { const b = g.santa; b.form = 'monster'; b.size = 1; Object.assign(b, { hunch: .10, hunchT: .10, jaw: 0, reach: 0, reachT: 0, twitch: 0, kneel: 0, kneelT: 0 }); b.at(AT[0] + .35, AT[1] - .15, YAW); s.sack.position.set(AT[0] + .55, 0, AT[1] + 1.0); s.sack.rotation.y = YAW - .25; s.sack.visible = true; return b; }, run(b, t) { b.cock = .55 * clamp((t - 5) / .5) * clamp((13 - t) * 2); b.jaw = .9 * clamp((t - 8.5) * 2) * clamp((12.5 - t) * 2); b.twitch = t > 8 && t < 9 ? .7 : 0; } },
  nut: { sec: 10, key: 20, on(g) { const b = g.nut; b.rest?.(); b.at(AT[0], -AT[1]); b.root.rotation.y = YAW; b.armT = b.liftT = 0; return b; }, run(b, t) { b.headPitch = .1; b.jawT = t > 6 && t < 6.5 || t > 7 && t < 9 ? 1 : 0; b.headRoll = t > 4 ? .22 * clamp((t - 4) * 6) : 0; } },
  proto: { sec: 10, key: 20, on(g) { const b = g.proto; b.rest?.(); b.at(AT[0], -AT[1]); b.root.rotation.y = YAW; return b; }, run(b, t) { b.jawT = t > 6.5 && t < 8.5 ? 1 : 0; b.reachT = t > 6 ? .6 : 0; } },
  old: { sec: 10, key: 18, on(g) { const b = g.old; b.hang(AT[0], -AT[1], YAW); b.hugT = 0; b.look.w = 1; b.look.target = () => g.r.camera.position; return b; }, run() { } },
  kind: { sec: 9, key: 11, on(g) { const b = g.santa; b.form = 'human'; b.size = 1; Object.assign(b, { hunch: .02, hunchT: .02, jaw: 0, reach: 0, reachT: 0, twitch: 0, kneel: 0, kneelT: 0, cock: 0 }); b.at(AT[0] + .3, AT[1], YAW); return b; }, run(b, t) { b.waveT = t > 2 && t < 6 ? 1 : 0; } },
};
export class Stage {
  constructor(g) { this.g = g; this.on = false; }
  begin() {
    const { g } = this; if (!this.sack) { this.sack = g.assets.models.sack; this.sack.traverse(m => { if (m.isMesh) { m.material = g.assets.mat.get(m.material.name, 'dyn'); m.castShadow = m.receiveShadow = true; } }); g.r.scene.add(this.sack); }
    const P = g.store.progress, all = P.ends?.length >= 4; /* once every way out is known, somebody else keeps the lamp in */ this.order = all ? ['old', 'sack', 'nut', 'proto'] : ['sack', 'nut', 'kind', 'proto', 'old']; this.i = 0; this.on = true; this.#clear(); this.#enter();
  }
  end() { if (!this.on) return; this.on = false; this.#clear(); const { g } = this; g.keyAt = null; g.key.intensity = 0; g.key.distance = 3; }
  #clear() { const { g } = this; this.sack.visible = false; for (const b of [g.santa, g.nut, g.proto, g.old]) b.visible = false; g.santa.cock = 0; g.santa.waveT = 0; g.nut.rest?.(); g.proto.rest?.(); g.nut.visible = g.proto.visible = false; }
  #enter() { const { g } = this, c = this.c = CAST[this.order[this.i % this.order.length]]; this.t = 0; this.gone = false; const b = this.b = c.on(g, this); b.visible = true; if (b === g.santa) { b.look = { ...b.look, w: 1, max: 1.2, speed: 5, target: () => g.r.camera.position }; b.smooth = 9; } b.snap?.(); g.key.distance = 7; g.keyAt = new THREE.Vector3(EYE[0] + 1.2, 2.7, EYE[2] - 1.1); this.dip = rand(3, 6); }
  update(dt) {
    if (!this.on) return; const { g } = this, c = this.c; this.t += dt; const t = this.t; g.santa.speed = 0; c.run(this.b, t); /* a bad bulb */ this.dip -= dt; if (this.dip < -.12) this.dip = rand(2.5, 6); g.key.intensity = c.key * clamp(t * 1.2) * (this.dip < 0 && g.r.flashes ? .45 : 1);
    if (t > c.sec && !this.gone) { this.gone = true; g.fade(1, .25); if (g.audio.ready) g.audio.play('breakerOff', { vol: .22 }); } if (t > c.sec + .55) { this.i++; this.#clear(); this.#enter(); g.fade(0, .9); }
  }
}
