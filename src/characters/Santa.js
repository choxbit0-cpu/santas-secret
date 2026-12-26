/** Santa. One skeleton, two bodies: the good one everybody knows, and the one that was wearing him. */
import * as THREE from 'three';
import { Rig } from './Rig.js';
import { clamp, damp, lerp, rand } from '../core/util.js';
import { bloodySanta } from './gore.js';
/** Ways for him to bend that nobody bends. Bone, forwards, round, outwards. */
const WRONG = [
  [['foreL', 1.9, .4, 0], ['handL', 1.1, 0, .5]], [['neck', 0, .95, .2], ['head', .2, 1.45, .55]], [['clavR', 0, .3, .55], ['armR', .5, 1.5, 1.0], ['foreR', 1.5, 0, 0]], [['spine', 0, .5, .72], ['chest', 0, .55, -.38]],
  [['thighR', -.5, .5, .75], ['shinR', -2.3, 0, 0], ['footR', 0, 1.2, 0]], [['armL', 1.3, 0, 1.35], ['armR', 1.3, 0, 1.35], ['foreL', 1.4, 0, 0], ['foreR', 1.4, 0, 0]], [['head', -.55, -.5, -1.05], ['neck', -.3, 0, -.45]], [['thighL', -.3, -.6, 1.05], ['shinL', -2.1, 0, .3]],
];
export class Santa extends Rig {
  constructor(assets, bus) { super(assets, { human: 'santa_human', monster: 'santa_monster' }, .85); this.bus = bus; this.mode = 'stand'; this.hunch = 0; this.hunchT = 0; this.reach = 0; this.reachT = 0; this.jaw = 0; this.speed = 0; this.ph = 0; this.route = null; this.step = 0; this.breath = 1; this.twitch = 0; this.smooth = 9; this.glow?.level.value.setScalar(9); this.#eyes(); bloodySanta(this.forms.monster); this.#skins(assets); this.crick = 0; this.ck = 2; this.kneel = 0; this.kneelT = 0; }
  /** Both bodies get cloth and skin that can rot through, and each remembers how the other one is put together. */
  #skins(assets) {
    this.U = { uTurn: { value: 0 } }; for (const [k, side] of [['human', 0], ['monster', 1]]) { const F = this.forms[k], O = this.forms[side ? 'human' : 'monster'].bones; F.o.traverse(m => { if (m.isMesh && m.material !== this.glow) { m.material = assets.mat.turning(m.material.name.split(':')[0], side, this.U); m.castShadow = !/fur/.test(m.material.name); } }); for (const [n, b] of Object.entries(F.bones)) b.q = (O[n] || b).p; }
    this.blink = 2; this.ready = true; this.form = this._f;
  }
  /** Naming a shape puts him in it at once, whatever he was in the middle of. */
  set form(f) { super.form = f; if (!this.ready) return; const c = this.change; this.change = null; this.stretch = 0; this.#mix(f === 'monster' ? 1 : 0); c?.done?.(false); }
  get form() { return super.form; }
  /** Turns into the other one while you watch: his hands go first and his face goes last. Resolves true when it is over. */
  become(sec = 5, to = 'monster', o = {}) {
    if (this._f === to && !this.change) return Promise.resolve(true); const from = this.change ? this.change.k : this._f === 'monster' ? 1 : 0; this.change?.done?.(false); this.stop(); return new Promise(done => { this.change = { t: 0, sec, from, to: to === 'monster' ? 1 : 0, k: from, hunch: o.hunch ?? (to === 'monster' ? 1 : .1), done, step: 0, fall: to === 'monster' && from === 0 && sec >= 2 }; this.bus.emit('turn', { s: this, at: 'start', to, sec }); });
  }
  /** Stops him part of the way, for as long as nobody calls the rest. */
  stage(k) { this.change?.done?.(false); this.change = { hold: true, k, from: k, to: k, t: 0, sec: 1, step: 0, fall: true, wrong: k > .15 && k < .85 ? [Math.floor(k * 23) % 8, Math.floor(k * 41 + 3) % 8] : [] }; this.#mix(k); }
  #turning(dt) {
    const c = this.change; if (!c) return; this.speed = 0; this.route = null; if (!c.hold) { c.t += dt; c.k = lerp(c.from, c.to, clamp(c.t / c.sec)); } const k = c.k, up = c.to > c.from || c.hold;
    /* he does not grow, he is pulled: five times, and every time something gives */ const n = Math.floor(clamp((k - .16) / .56) * 5.999); if (n !== c.step) { c.step = n; if (!c.hold) { this.crackT = .2; this.bus.emit('turn', { s: this, at: 'crack', n, up }); } } this.crackT = Math.max(0, (this.crackT || 0) - dt); this.stretch = damp(this.stretch || 0, n / 5 * (1 - .75 * clamp((k - .84) / .16)), 22, dt); if (c.fall && !c.hold) { if (k > .148 && !c.down) { c.down = true; this.crackT = .12; this.bus.emit('turn', { s: this, at: 'fall' }); } c.next = (c.next ?? .16 * c.sec) - dt; if (c.next <= 0 && k < .86) { c.i = (c.i ?? 0) + 1; c.next = k < .5 ? rand(.13, .40) : rand(.22, .50); c.wrong = k > .80 ? [] : [(c.i * 3) % 8, ...(c.wrong || []).slice(0, k < .5 ? 2 : 1)]; this.crackT = .10; this.bus.emit('turn', { s: this, at: 'snap', n: c.i }); } if (k > .52 && !c.back) { c.back = true; this.bus.emit('turn', { s: this, at: 'back' }); } }
    if (up && k > (c.fall ? .90 : .8) && !c.fold && !c.hold) { c.fold = true; this.hunchT = c.hunch; this.bus.emit('turn', { s: this, at: 'face' }); } if (!up && k < .8 && !c.fold) { c.fold = true; this.hunchT = c.hunch; this.reachT = 0; }
    this.#mix(k); if (!c.hold && c.t >= c.sec) { this.change = null; super.form = c.to ? 'monster' : 'human'; this.hunchT = c.hunch; this.#mix(c.to); c.done?.(true); this.bus.emit('turn', { s: this, at: 'end', to: this._f }); }
  }
  /** k 0 is all of the good one, 1 is all of the other. In between both are there, in the same bones. */
  #mix(k) {
    this.k = k; this.U.uTurn.value = k; const mid = k > 0 && k < 1, H = this.forms.human, M = this.forms.monster; if (mid && (k > .5) !== (this._f === 'monster')) super.form = k > .5 ? 'monster' : 'human'; H.o.visible = k < .93; M.o.visible = k > .38;
    const m = Math.floor(clamp((k - .12) / .62) * 12) / 12, s = this.stretch || 0, g = .02 * clamp((k - .5) * 2); { /* every shift there is a little more of him */ const z = lerp(1, this.size ?? 1, k); this.body.scale.set((1 + g + .02 * s) * z, (1 + g + .10 * s) * z, (1 + g + .02 * s) * z); } for (const [n, b] of Object.entries(H.bones)) if (n !== 'hips') b.b.position.lerpVectors(b.p, b.q, m); for (const [n, b] of Object.entries(M.bones)) if (n !== 'hips') b.b.position.lerpVectors(b.q, b.p, m);
    const e = clamp((k - .84) / .10); this.glow?.level.value.setScalar(9 * e); if (this.halo) for (const h of this.halo) h.visible = e > .5;
    if (mid) { const A = this.forms[this._f].bones, Z = this.forms[this._f === 'monster' ? 'human' : 'monster'].bones; for (const n in Z) if (A[n]) { Z[n].b.quaternion.copy(A[n].b.quaternion); if (n === 'hips') { /* his legs are longer than they were a moment ago */ const o = this.off; A[n].b.position.set(A[n].p.x + o[0], lerp(H.bones.hips.p.y, M.bones.hips.p.y, m) + o[1], A[n].p.z + o[2]); Z[n].b.position.copy(A[n].b.position); } } }
  }
  /** The key he is wound with. Given once, worn between the shoulders of both bodies. */
  wearKey(make) { if (this.keys) return; this.keys = Object.values(this.forms).map(f => { const k = make(), b = f.bones.chest.b; b.add(k); return k; }); this.keyed(false); }
  keyed(v) { for (const k of this.keys || []) k.visible = v; }
  /** Takes a hand off at the wrist. side null puts them all back. */
  loseHand(side) { for (const f of Object.values(this.forms)) for (const s of ['L', 'R']) f.bones['hand' + s].b.scale.setScalar(side === s ? .001 : 1); this.lost = side; }
  /** His eyes are black. Close to, there is nothing in them at all; a long way off in the dark they give back what light there is, as an animal's do. */
  #eyes() {
    const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, '#fff'); g.addColorStop(.12, 'rgba(255,255,255,.75)'); g.addColorStop(.35, 'rgba(210,225,255,.16)'); g.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); const m = new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(c), blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, fog: false });
    this.halo = ['L', 'R'].map(s => { const h = new THREE.Sprite(m); h.position.z = .027; h.scale.setScalar(.014); h.onBeforeRender = (r, sc, cam) => { const d = h.getWorldPosition(new THREE.Vector3()).distanceTo(cam.position), k = d * .0052 * clamp((d - 6) / 4); h.scale.setScalar(Math.max(1e-4, k)); }; this.forms.monster.bones['eye' + s].b.add(h); return h; }); this.haloMat = m;
  }
  /** Walk along [[x,z],...]. Resolves on arrival. */
  go(points, speed = 1.05) { this.route = points.map(p => [...p]); this.want = speed; return new Promise(r => { this.arrived?.(false); this.arrived = r; }); }
  /** Off whatever he has climbed on. */
  down() { if (!this.over) return; this.over = null; this.root.position.y = 0; this.body.rotation.x = 0; }
  at(...a) { this.down(); return super.at(...a); }
  stop() { this.down(); this.route = null; const a = this.arrived; this.arrived = null; a?.(false); }
  /** Metres to a step. On all fours they are longer. */
  get stride() { return 1.25 + this.hunch * .35 + .45 * (this.gal || 0); }
  tick(dt) {
    if (!this.visible) return; this.over?.step(dt); /* a doll's jaw: it drops and it shuts, with nothing in between */ this.lip = damp(this.lip || 0, this.lips ? Math.round(this.lips() * 3) / 3 : 0, 34, dt); let sp = 0; /* running, he goes down on his hands. To take hold of somebody he has to get up again */ const run = this._f === 'monster' && this.hunch > .5 && this.kneelT < .1 && this.reachT < .5 && this.speed > (this.galT ? 1.9 : 2.2); if (run && !this.galT) this.bus.emit('allfours', this); this.galT = run ? 1 : 0; this.gal = damp(this.gal || 0, this.galT, this.galT ? 5 : 9, dt);
    if (this.route?.length) { const [x, z] = this.route[0], p = this.root.position, dx = x - p.x, dz = z - p.z, d = Math.hypot(dx, dz), turn = this.face(x, z, 5, dt); sp = this.want * clamp(1.3 - turn); const m = Math.min(d, sp * dt); if (d > 1e-4) { p.x += dx / d * m; p.z += dz / d * m; } if (d < .12) { this.route.shift(); if (!this.route.length) { this.route = null; const a = this.arrived; this.arrived = null; a?.(true); } } }
    this.speed = damp(this.speed, sp, 6, dt); this.ph += this.speed * dt / this.stride * Math.PI; const s = Math.floor(this.ph / Math.PI); if (s !== this.step) { this.step = s; if (this.speed > .15) this.bus.emit('santaStep', this); }
    this.#turning(dt); /* the good one blinks. The other one does not */ this.blink -= dt; if (this.blink < -.15) this.blink = Math.random() < .2 ? .14 : rand(2.2, 5.5); const c = this.change;
    // his neck gives, all at once, and stays that way for a while
    if (this._f === 'monster' && this.hunch > .5) { this.ck -= dt; if (this.ck <= 0) { this.crick = Math.abs(this.crick) > .1 && Math.random() < .5 ? 0 : (Math.random() < .5 ? -1 : 1) * rand(.45, 1.05); this.ck = rand(.35, 2.6); this.smooth = 42; this.bus.emit('crick', this); } else this.smooth = damp(this.smooth, 9, 5, dt); } else { this.crick = 0; this.smooth = 9; } if (c) this.smooth = this.crackT > 0 ? 46 : c.fall ? 13 : 11;
    this.wave = damp(this.wave || 0, this.waveT || 0, 2.2, dt); this.hunch = damp(this.hunch, this.hunchT, this.hunchK ?? 3, dt); this.reach = damp(this.reach, this.reachT, 6, dt); this.kneel = damp(this.kneel, this.kneelT, 3, dt); this.soft = 1 - .8 * (this.gal || 0); this.update(dt, this.lastPose = (r, t) => this.pose(t));
    /* the mouth does not open. It gets longer */ this.maw = damp(this.maw ?? 0, this.jaw, 7, dt); const m = this.maw + .45 * this.lip + .03 * Math.sin(this.t * 2.3), J = this.forms.monster.bones.jaw.b; J.scale.set(1 + .10 * m, .80 + .70 * m, 1 + .08 * m); if (c && this.change) this.#mix(this.k);
  }
  /** Looks at his hands, then at the ceiling, then at you. */
  #agony(t, k) {
    const up = (a, b) => { const q = clamp((k - a) / (b - a)); return q * q * (3 - 2 * q); }, A = up(.02, .18) * (1 - up(.30, .42)), Bk = up(.30, .46) * (1 - up(.78, .90)), C = up(.80, .92) * (1 - up(.95, 1)), j = this.crackT > 0 ? 1 : 0, z = Math.sin(t * 71) * (.03 * Bk + .10 * j), z2 = Math.sin(t * 53 + 1) * (.03 * Bk + .10 * j), q = (this.change?.step || 0) % 2 ? 1 : -1;
    this.add('chest', .26 * A - .30 * Bk + z, .16 * q * Bk, .10 * q * Bk).add('spine', .10 * A - .26 * Bk, 0, -.08 * q * Bk).add('neck', .18 * A - .20 * Bk).add('head', .42 * A - .62 * Bk + z2, z * 1.5, .34 * q * Bk + z).add('jaw', .04 * A + .42 * Bk + .2 * C); this.shift(0, -.03 * A, 0);
    for (const s of ['L', 'R']) { const L = s === 'L', w = Math.sin(t * 23 + (L ? 0 : 2)) * .05 * (A + Bk); this.limb('arm', s, -.62 * A - .25 * Bk + w, 0, .10 * A + (.62 + .10 * (L ? q : -q)) * Bk); this.limb('fore', s, -1.15 * A - .55 * Bk, .25 * A, 0); this.limb('hand', s, -.45 * A - .5 * Bk + w, 0, 0); this.curl(s, .35 * A - .10 * Bk + w * 4, .16 * Bk); this.limb('clav', s, 0, 0, .16 * Bk); }
  }
  /** Going the whole way over, with time to do it in: it doubles him up, it puts him on the floor, it goes through him one joint at a time while he lies there,
   *  it throws him over backwards on his knees, and then the legs unfold underneath. The head comes up last. */
  #broken(t, c) {
    const k = c.k, up = (a, b) => { const q = clamp((k - a) / (b - a)); return q * q * (3 - 2 * q); }, A = up(.01, .07) * (1 - up(.11, .16)), F = up(.095, .150) * (1 - up(.50, .54)), W = up(.50, .54) * (1 - up(.86, .945)), S = up(.66, .85), K = up(.085, .14) * (1 - S), C = up(.90, .95) * (1 - up(.975, 1)), m = Math.floor(clamp((k - .12) / .62) * 12) / 12;
    const on = F + W, hit = this.crackT > 0 ? 1 : 0, z = q => Math.sin(t * (61 + q * 7) + q) * Math.sin(t * (17 + q * 3) + q * 2) * (.05 * on + .10 * hit * on + .03 * A), land = F * Math.exp(-Math.max(0, k - .15) * 60) * .5; this.dazed = clamp(on + A * .6);
    /* knees, then face */ this.shift(0, -lerp(.60, .92, m) * K - lerp(.13, .24, m) * F * K, -.10 * K - .10 * F); for (const s of ['L', 'R']) { this.limb('thigh', s, .12 * K - .78 * F * K - .12 * W * K, 0, .16 * K); this.limb('shin', s, 1.50 * K + .72 * F * K - .42 * Math.sin(S * Math.PI) * W); this.limb('foot', s, .55 * K + .3 * F * K); }
    this.add('spine', .32 * A + .74 * F - .55 * W + z(1), z(2), z(3)).add('chest', .40 * A + (.66 + land) * F - .66 * W + z(4), z(5), z(6)).add('neck', .24 * A + .05 * F - .42 * W, z(7)).add('head', .50 * A - .90 * F - .62 * W + z(8) + .3 * C, z(9) * 2, z(10) * 2).add('jaw', .06 * A + .40 * on);
    for (const [s, q] of [['L', 1], ['R', 5]]) { this.limb('arm', s, -.55 * A - (1.95 + .35 * Math.sin(t * 2.1 + q)) * F + 1.05 * W + z(q), .25 * A, -.14 * A + .34 * F + .42 * W); this.limb('fore', s, -1.45 * A - .25 * F + z(q + 1), .5 * A, 0); this.limb('hand', s, -.4 * A - .75 * F + z(q + 2), 0, 0); this.curl(s, .7 * A + .15 * F + .3 * W + z(q + 3) * 5, .18 * on); }
    /* and whatever is broken at the moment, it stays broken until the next thing goes */ for (const n of c.wrong || []) for (const [b, x, y, o] of WRONG[n]) { const e = on * (/thigh|shin|foot/.test(b) ? .35 + .65 * F : 1); if (/[LR]$/.test(b)) this.limb(b.slice(0, -1), b.at(-1), x * e, y * e, o * e); else this.add(b, x * e, y * e, o * e); }
  }
  pose(t) {
    const G = this._f === 'monster' ? this.gal || 0 : 0, h = this.hunch * (1 - G), a = clamp(this.speed / 1.1), br = Math.sin(t * (1.15 + h * 1.6)) * this.breath * (1 - (this.held || 0)), tw = this.twitch, n = (f, k) => Math.sin(t * f * 13.7 + k) * Math.sin(t * f * 7.3 + k * 3) * tw;
    this.add('spine', .012 * br).add('chest', -.022 * br - .02).add('clavL', 0, 0, .02 * br).add('clavR', 0, 0, -.02 * br);
    for (const s of ['L', 'R']) { const L = s === 'L'; this.limb('arm', s, lerp(-.02, L ? -1.55 : -1.0, h) - (L ? .45 * this.reach : .75 * this.reach) * h, 0, lerp(-.27, L ? -.16 : -.12, h) + this.reach * .10 * h + /* round you, not into your face */ .62 * (this.embrace || 0)); this.limb('fore', s, lerp(-.16, L ? -.55 : -.45, h) + this.reach * .30 * h, 0, lerp(-.06, .04, h)); this.limb('hand', s, lerp(0, L ? .55 : .25, h) + n(1, L ? 1 : 2) * .2, 0, 0); const f = Math.sin(t * (L ? 1.9 : 1.6) + (L ? 0 : 2)) * .10 * h; this.curl(s, lerp(.20, .30, h) + f - this.reach * .12, lerp(.02, .16, h), lerp(.2, .3, h)); }
    this.add('hips', .30 * h).add('spine', .42 * h, 0, .05 * h).add('chest', .46 * h, -.14 * h, .04 * h).add('neck', .10 * h).add('head', -1.12 * h + n(2, 5) * .3, n(1.7, 9) * .4, n(2.3, 4) * .5 + .10 * h + this.crick).add('jaw', this._f === 'monster' ? -.10 * h + .04 * Math.sin(t * 2.3) + .10 * tw * Math.sin(t * 31) : this.jaw * .68 + .36 * this.lip + .05 * h * (1 + Math.sin(t * 3.1)) * .5); this.shift(0, -.055 * h, -.24 * h);
    for (const s of ['L', 'R']) { const L = s === 'L'; this.limb('thigh', s, -.56 * h - (L ? .24 : -.26) * h, 0, .09 * h); this.limb('shin', s, (L ? .50 : .62) * h); this.limb('foot', s, (L ? .02 : -.24) * h, 0, -.06 * h); }
    const kn = this.kneel; if (kn > .01) { this.shift(0, -(this._f === 'monster' ? .92 : .60) * kn, -.05 * kn); this.add('spine', .16 * kn).add('head', .22 * kn * (1 - this.look.w)); for (const s of ['L', 'R']) { this.limb('thigh', s, (.56 * h + .12) * kn - .16 * Math.sin(this.ph + (s === 'L' ? 0 : Math.PI)) * a * kn, 0, .05 * kn); this.limb('shin', s, 1.50 * kn); this.limb('foot', s, .55 * kn); } }
    if (this.change) this.change.fall ? this.#broken(t, this.change) : this.#agony(t, this.change.k); else this.dazed = 0; { /* he smiles with his eyes */ const l = this.blink < 0 ? 1.05 : .10 + .10 * (this.lip || 0); this.add('lidL', l).add('lidR', l); }
    /* the head goes over, as far as heads go and then on */ if (this.cock) this.add('neck', 0, 0, this.cock * .35 * (1 - G)).add('head', 0, 0, this.cock * .65 * (1 - G));
    const wv = this.wave || 0; if (wv > .01) { const q = Math.sin(t * 3.1); this.limb('arm', 'R', -.35 * wv, 0, 1.55 * wv).limb('fore', 'R', -.25 * wv, 0, (1.25 + .10 * q) * wv).limb('hand', 'R', 0, 0, .42 * q * wv); this.curl('R', (-.15 + .28 * Math.max(0, q)) * wv, .14 * wv, 0); }
    /* upright he drags the left leg, and the shoulder over it comes out of its socket and goes back */ if (h > .5) { const m = (h - .5) * 2 * (1 - kn), p = this.ph, st = Math.sin(p), dr = Math.max(0, -st), po = Math.max(0, Math.sin(t * .83)) ** 12; this.add('hips', 0, .12 * st * a * m, -.13 * dr * a * m).add('spine', .08 * dr * a * m, -.10 * st * a * m, .10 * dr * a * m).add('chest', 0, -.16 * st * a * m, .06 * Math.sin(t * .6) * m); this.shift(0, -.055 * dr * a * m, 0); this.limb('clav', 'L', 0, 0, (.34 * po + .10) * m); this.limb('arm', 'L', -.30 * po * m, 0, .22 * po * m); this.limb('arm', 'R', .22 * st * a * m, 0, .05 * m); this.limb('thigh', 'L', .16 * dr * a * m, .25 * m, 0); this.limb('foot', 'L', .30 * dr * a * m, .35 * m, 0); for (const s of ['L', 'R']) for (let i = 1; i < 5; i++) this.add(`f${i}a${s}`, 0, 0, (s === 'L' ? -1 : 1) * .30 * Math.max(0, Math.sin(t * 5.2 - i * 1.1)) * m * (1 - this.reach)); }
    if (a > .02) this.walk(this.ph, a * lerp(.95, 1.15, h) * (1 - .85 * kn) * (1 - G), 0);
    if (G > .01) { // hands and boots, head level, never looking where he puts them
      const p = this.ph, s1 = Math.sin(p); this.shift(0, (-.24 + .055 * Math.cos(p * 2)) * G, -.30 * G); this.add('hips', (.86 + .07 * Math.sin(p * 2)) * G, .10 * s1 * G, .09 * s1 * G).add('spine', .28 * G, .08 * s1 * G, 0).add('chest', .22 * G, .30 * s1 * G, .13 * s1 * G).add('neck', -.34 * G).add('head', (-1.0 + .06 * Math.sin(p * 2 + 1)) * G + n(2, 5) * .3 * G, n(1.7, 9) * .3 * G, (.8 * this.crick + .10 * Math.sin(p * .5)) * G);
      for (const [s, o] of [['L', 0], ['R', Math.PI]]) { const q = Math.sin(p + o), c = Math.max(0, Math.cos(p + o)); this.limb('arm', s, (-1.42 + .82 * q - .25 * c) * G, 0, (.42 + .16 * c) * G); this.limb('fore', s, (-.18 - .75 * c) * G); this.limb('hand', s, (.45 + .5 * c - .3 * q) * G); this.curl(s, (-.05 + .35 * c) * G, .16 * G, 0); this.limb('thigh', s, (-1.22 - .72 * q) * G, .15 * G, .40 * G); this.limb('shin', s, (1.05 + .55 * c) * G); this.limb('foot', s, (-.10 - .25 * c) * G); }
    } const sway = Math.sin(t * .9) * .02 * (1 - a); this.add('hips', 0, 0, sway * .5).add('hat1', .03 * Math.sin(t * 1.2) + .1 * a * Math.sin(this.ph * 2), 0, .04 * Math.sin(t * .8)).add('hat2', .1 * a * Math.sin(this.ph * 2 + 1), 0, .08 * Math.sin(t * .8 + 1)).add('beard1', -.85 * h + .03 * a * Math.sin(this.ph * 2) + .012 * br, 0, .03 * Math.sin(this.ph) * a).add('beard2', -.12 * h + .05 * a * Math.sin(this.ph * 2 - .7), 0, .04 * Math.sin(this.ph - .6) * a);
  }
}
