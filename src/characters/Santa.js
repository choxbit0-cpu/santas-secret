/** Santa. One skeleton, two bodies. He never blinks. */
import * as THREE from 'three';
import { Rig } from './Rig.js';
import { clamp, damp, lerp, rand } from '../core/util.js';
import { bloodySanta } from './gore.js';
export class Santa extends Rig {
  constructor(assets, bus) { super(assets, { human: 'santa_human', monster: 'santa_monster' }, .85); this.bus = bus; this.mode = 'stand'; this.hunch = 0; this.hunchT = 0; this.reach = 0; this.reachT = 0; this.jaw = 0; this.speed = 0; this.ph = 0; this.route = null; this.step = 0; this.breath = 1; this.twitch = 0; this.smooth = 9; this.glow?.level.value.setScalar(9); this.#eyes(); bloodySanta(this.forms.monster); this.crick = 0; this.ck = 2; this.kneel = 0; this.kneelT = 0; }
  /** The key he is wound with. Given once, worn between the shoulders of both bodies. */
  wearKey(make) { if (this.keys) return; this.keys = Object.values(this.forms).map(f => { const k = make(), b = f.bones.chest.b; b.add(k); return k; }); this.keyed(false); }
  keyed(v) { for (const k of this.keys || []) k.visible = v; }
  /** Takes a hand off at the wrist. side null puts them all back. */
  loseHand(side) { for (const f of Object.values(this.forms)) for (const s of ['L', 'R']) f.bones['hand' + s].b.scale.setScalar(side === s ? .001 : 1); this.lost = side; }
  /** Small halo on each pupil so his eyes read as two points of light from across the hall. */
  #eyes() {
    const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, '#fff'); g.addColorStop(.12, 'rgba(255,255,255,.75)'); g.addColorStop(.35, 'rgba(210,225,255,.16)'); g.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); const m = new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(c), blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, fog: false });
    this.halo = ['L', 'R'].map(s => { const h = new THREE.Sprite(m); h.position.z = .021; h.scale.setScalar(.014); h.onBeforeRender = (r, sc, cam) => { const d = h.getWorldPosition(new THREE.Vector3()).distanceTo(cam.position), k = Math.max(.014, d * .0075); h.scale.setScalar(k); }; this.forms.monster.bones['eye' + s].b.add(h); return h; }); this.haloMat = m;
  }
  /** Walk along [[x,z],...]. Resolves on arrival. */
  go(points, speed = 1.05) { this.route = points.map(p => [...p]); this.want = speed; return new Promise(r => { this.arrived?.(false); this.arrived = r; }); }
  stop() { this.route = null; const a = this.arrived; this.arrived = null; a?.(false); }
  /** Metres to a step. On all fours they are longer. */
  get stride() { return 1.05 + this.hunch * .35 + .45 * (this.gal || 0); }
  tick(dt) {
    if (!this.visible) return; /* a doll's jaw: it drops and it shuts, with nothing in between */ this.lip = damp(this.lip || 0, this.lips ? Math.round(this.lips() * 3) / 3 : 0, 34, dt); let sp = 0; /* running, he goes down on his hands. To take hold of somebody he has to get up again */ const run = this._f === 'monster' && this.hunch > .5 && this.kneelT < .1 && this.reachT < .5 && this.speed > (this.galT ? 1.9 : 2.2); if (run && !this.galT) this.bus.emit('allfours', this); this.galT = run ? 1 : 0; this.gal = damp(this.gal || 0, this.galT, this.galT ? 5 : 9, dt);
    if (this.route?.length) { const [x, z] = this.route[0], p = this.root.position, dx = x - p.x, dz = z - p.z, d = Math.hypot(dx, dz), turn = this.face(x, z, 5, dt); sp = this.want * clamp(1.3 - turn); const m = Math.min(d, sp * dt); if (d > 1e-4) { p.x += dx / d * m; p.z += dz / d * m; } if (d < .12) { this.route.shift(); if (!this.route.length) { this.route = null; const a = this.arrived; this.arrived = null; a?.(true); } } }
    this.speed = damp(this.speed, sp, 6, dt); this.ph += this.speed * dt / this.stride * Math.PI; const s = Math.floor(this.ph / Math.PI); if (s !== this.step) { this.step = s; if (this.speed > .15) this.bus.emit('santaStep', this); }
    // his neck gives, all at once, and stays that way for a while
    if (this._f === 'monster' && this.hunch > .5) { this.ck -= dt; if (this.ck <= 0) { this.crick = Math.abs(this.crick) > .1 && Math.random() < .5 ? 0 : (Math.random() < .5 ? -1 : 1) * rand(.45, 1.05); this.ck = rand(.35, 2.6); this.smooth = 42; this.bus.emit('crick', this); } else this.smooth = damp(this.smooth, 9, 5, dt); } else { this.crick = 0; this.smooth = 9; }
    this.wave = damp(this.wave || 0, this.waveT || 0, 2.2, dt); this.hunch = damp(this.hunch, this.hunchT, this.hunchK ?? 3, dt); this.reach = damp(this.reach, this.reachT, 6, dt); this.kneel = damp(this.kneel, this.kneelT, 3, dt); this.update(dt, this.lastPose = (r, t) => this.pose(t));
    /* the mouth does not open. It gets longer */ this.maw = damp(this.maw ?? 0, this.jaw, 7, dt); const m = this.maw + .45 * this.lip + .03 * Math.sin(this.t * 2.3), J = this.forms.monster.bones.jaw.b; J.scale.set(1 + .22 * m, .86 + .62 * m, 1 + .12 * m);
  }
  pose(t) {
    const G = this._f === 'monster' ? this.gal || 0 : 0, h = this.hunch * (1 - G), a = clamp(this.speed / 1.1), br = Math.sin(t * (1.15 + h * 1.6)) * this.breath * (1 - (this.held || 0)), tw = this.twitch, n = (f, k) => Math.sin(t * f * 13.7 + k) * Math.sin(t * f * 7.3 + k * 3) * tw;
    this.add('spine', .012 * br).add('chest', -.022 * br - .02).add('clavL', 0, 0, .02 * br).add('clavR', 0, 0, -.02 * br);
    for (const s of ['L', 'R']) { const L = s === 'L'; this.limb('arm', s, lerp(-.02, L ? -1.55 : -1.0, h) - (L ? .45 * this.reach : .75 * this.reach) * h, 0, lerp(-.27, L ? -.16 : -.12, h) + this.reach * .10 * h); this.limb('fore', s, lerp(-.16, L ? -.55 : -.45, h) + this.reach * .30 * h, 0, lerp(-.06, .04, h)); this.limb('hand', s, lerp(0, L ? .55 : .25, h) + n(1, L ? 1 : 2) * .2, 0, 0); const f = Math.sin(t * (L ? 1.9 : 1.6) + (L ? 0 : 2)) * .10 * h; this.curl(s, lerp(.20, .30, h) + f - this.reach * .12, lerp(.02, .16, h), lerp(.2, .3, h)); }
    this.add('hips', .30 * h).add('spine', .42 * h, 0, .05 * h).add('chest', .46 * h, -.14 * h, .04 * h).add('neck', .10 * h).add('head', -1.12 * h + n(2, 5) * .3, n(1.7, 9) * .4, n(2.3, 4) * .5 + .10 * h + this.crick).add('jaw', this._f === 'monster' ? -.10 * h + .04 * Math.sin(t * 2.3) + .10 * tw * Math.sin(t * 31) : this.jaw * .68 + .36 * this.lip + .05 * h * (1 + Math.sin(t * 3.1)) * .5); this.shift(0, -.055 * h, -.24 * h);
    for (const s of ['L', 'R']) { const L = s === 'L'; this.limb('thigh', s, -.56 * h - (L ? .24 : -.26) * h, 0, .09 * h); this.limb('shin', s, (L ? .50 : .62) * h); this.limb('foot', s, (L ? .02 : -.24) * h, 0, -.06 * h); }
    const kn = this.kneel; if (kn > .01) { this.shift(0, -.60 * kn, -.05 * kn); this.add('spine', .16 * kn).add('head', .22 * kn * (1 - this.look.w)); for (const s of ['L', 'R']) { this.limb('thigh', s, (.56 * h + .12) * kn - .16 * Math.sin(this.ph + (s === 'L' ? 0 : Math.PI)) * a * kn, 0, .05 * kn); this.limb('shin', s, 1.50 * kn); this.limb('foot', s, .55 * kn); } }
    /* the head goes over, as far as heads go and then on */ if (this.cock) this.add('neck', 0, 0, this.cock * .35 * (1 - G)).add('head', 0, 0, this.cock * .65 * (1 - G));
    const wv = this.wave || 0; if (wv > .01) { const q = Math.sin(t * 3.1); this.limb('arm', 'R', -.35 * wv, 0, 1.55 * wv).limb('fore', 'R', -.25 * wv, 0, (1.25 + .10 * q) * wv).limb('hand', 'R', 0, 0, .42 * q * wv); this.curl('R', (-.15 + .28 * Math.max(0, q)) * wv, .14 * wv, 0); }
    if (a > .02) this.walk(this.ph, a * lerp(.95, 1.15, h) * (1 - .85 * kn) * (1 - G), 0);
    if (G > .01) { // hands and boots, head level, never looking where he puts them
      const p = this.ph, s1 = Math.sin(p); this.shift(0, (-.24 + .055 * Math.cos(p * 2)) * G, -.30 * G); this.add('hips', (.86 + .07 * Math.sin(p * 2)) * G, .10 * s1 * G, .09 * s1 * G).add('spine', .28 * G, .08 * s1 * G, 0).add('chest', .22 * G, .20 * s1 * G, .07 * s1 * G).add('neck', -.34 * G).add('head', (-1.0 + .06 * Math.sin(p * 2 + 1)) * G + n(2, 5) * .3 * G, n(1.7, 9) * .3 * G, (.8 * this.crick + .10 * Math.sin(p * .5)) * G);
      for (const [s, o] of [['L', 0], ['R', Math.PI]]) { const q = Math.sin(p + o), c = Math.max(0, Math.cos(p + o)); this.limb('arm', s, (-1.42 + .82 * q - .25 * c) * G, 0, (.20 + .10 * c) * G); this.limb('fore', s, (-.18 - .75 * c) * G); this.limb('hand', s, (.45 + .5 * c - .3 * q) * G); this.curl(s, (-.05 + .35 * c) * G, .16 * G, 0); this.limb('thigh', s, (-1.22 - .72 * q) * G, 0, .24 * G); this.limb('shin', s, (1.05 + .55 * c) * G); this.limb('foot', s, (-.10 - .25 * c) * G); }
    } const sway = Math.sin(t * .9) * .02 * (1 - a); this.add('hips', 0, 0, sway * .5).add('hat1', .03 * Math.sin(t * 1.2) + .1 * a * Math.sin(this.ph * 2), 0, .04 * Math.sin(t * .8)).add('hat2', .1 * a * Math.sin(this.ph * 2 + 1), 0, .08 * Math.sin(t * .8 + 1)).add('beard1', -.85 * h + .03 * a * Math.sin(this.ph * 2) + .012 * br, 0, .03 * Math.sin(this.ph) * a).add('beard2', -.12 * h + .05 * a * Math.sin(this.ph * 2 - .7), 0, .04 * Math.sin(this.ph - .6) * a);
  }
}
