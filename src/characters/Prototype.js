/** Drawing no. 1. Rigid oak on iron pins, moved by a spring in its back. It never learned to walk from anybody, so it
 *  has three ways of doing it. Joints jump between notches, each a little late, and everything slackens as the spring dies. */
import * as THREE from 'three';
import { blob } from './Rig.js'; import { stutter } from './Nutcracker.js';
import { clamp, damp, angDelta, rand, pick } from '../core/util.js';
import { bloodyProto } from './gore.js';
const PARENT = { torso: 'pelvis', neck: 'torso', head: 'neck', jaw: 'head', key: 'torso', L_arm: 'torso', R_arm: 'torso', L_fore: 'L_arm', R_fore: 'R_arm', L_hand: 'L_fore', R_hand: 'R_fore', L_thigh: 'pelvis', R_thigh: 'pelvis', L_shin: 'L_thigh', R_shin: 'R_thigh', L_foot: 'L_shin', R_foot: 'R_shin' };
const notch = (v, s) => Math.round(v / s) * s, V = new THREE.Vector3(), sin = Math.sin, cos = Math.cos, up = v => Math.max(0, v);
/** Every gait returns joint angles about x (and sometimes z), the pelvis drop, and which way round the body travels. */
const GAITS = {
  /** Upright. The left leg strides, the splinted right one is thrown after it. */
  walk: { flip: 0, stride: .92, pose: (p, a) => ({ y: -.05 * a - .05 * up(sin(p)) * a, torso: [.20 * a + .05 * sin(p * 2) * a, .22 * sin(p) * a, .10 * sin(p) * a], neck: [.10, 0, 0], head: [-.12, 0, .20 * sin(p * .5) * a], L_arm: [.55 * sin(p) * a - .1, 0, .10], R_arm: [-.35 * sin(p) * a, 0, -.14 - .10 * a], L_fore: [-.35 * a - .15, 0, 0], R_fore: [-.12 - .75 * up(cos(p)) * a, 0, 0], L_thigh: [-.62 * sin(p) * a, 0, .03], L_shin: [.95 * up(cos(p)) * a, 0, 0], L_foot: [-.10 * a, 0, 0], R_thigh: [.48 * sin(p) * a, 0, -.05 - .22 * up(-cos(p)) * a], R_shin: [.12 * a, 0, 0], R_foot: [.1 * a, 0, 0] }) },
  /** On all fours, hands flat, face up. */
  crawl: { flip: 0, stride: .80, pose: (p, a) => ({ y: -.33 + .03 * sin(p * 2) * a, torso: [1.28, .14 * sin(p) * a, .10 * sin(p) * a], neck: [-.42, 0, 0], head: [-.72, 0, .12 * sin(p) * a], L_arm: [-1.30 + .55 * sin(p) * a, 0, .14], R_arm: [-1.30 - .55 * sin(p) * a, 0, -.14], L_fore: [-.25 - .45 * up(cos(p)) * a, 0, 0], R_fore: [-.25 - .45 * up(-cos(p)) * a, 0, 0], L_hand: [.35, 0, 0], R_hand: [.35, 0, 0], L_thigh: [-1.02 + .45 * sin(p) * a, 0, .22], R_thigh: [-1.02 - .45 * sin(p) * a, 0, -.22], L_shin: [1.52 - .3 * sin(p) * a, 0, 0], R_shin: [1.52 + .3 * sin(p) * a, 0, 0], L_foot: [-.5, 0, 0], R_foot: [-.5, 0, 0] }) },
  /** Bent over backwards and running head first, with the face the wrong way up. */
  spider: { flip: 1, stride: .66, pose: (p, a) => ({ y: -.30 + .035 * Math.abs(sin(p)) * a, pelvis: [-.35, 0, 0], torso: [-1.32, 0, .10 * sin(p) * a], neck: [-.45, 0, 0], head: [-.62, 0, .22 * sin(p * .5) * a], L_arm: [1.55 + .5 * sin(p) * a, 0, .30], R_arm: [1.55 - .5 * sin(p) * a, 0, -.30], L_fore: [.12 + .35 * up(cos(p)) * a, 0, 0], R_fore: [.12 + .35 * up(-cos(p)) * a, 0, 0], L_thigh: [-.62 + .42 * sin(p + .6) * a, 0, .26], R_thigh: [-.62 - .42 * sin(p + .6) * a, 0, -.26], L_shin: [1.42, 0, 0], R_shin: [1.42, 0, 0], L_foot: [-.42, 0, 0], R_foot: [-.42, 0, 0] }) },
};
export const GAIT_NAMES = Object.keys(GAITS);
export class Prototype {
  constructor(assets, bus) {
    this.bus = bus; this.root = new THREE.Group(); this.body = new THREE.Group(); this.root.add(this.body); this.p = {}; const piv = assets.protoPivots, at = n => new THREE.Vector3(piv[n][0], piv[n][2], -piv[n][1]);
    for (const m of [...assets.models.prototype.children]) { const o = m.clone(); o.traverse(q => { if (!q.isMesh) return; const k = q.material.name; q.material = assets.mat.get(k, 'dyn'); q.castShadow = !/fur/.test(k); q.receiveShadow = true; }); this.p[m.name] = o; }
    for (const [n, o] of Object.entries(this.p)) { const par = PARENT[n]; o.position.copy(at(n)); if (par) o.position.sub(at(par)); (par ? this.p[par] : this.body).add(o); o.userData.home = o.position.clone(); }
    this.blob = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 1.3), new THREE.MeshBasicMaterial({ map: blob(), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 })); this.blob.rotation.x = -Math.PI / 2; this.blob.position.y = .009; this.root.add(this.blob); bloodyProto(this.p); this.rest();
  }
  /** slack 1: the spring is spent. wind 0..1: how far round the key is. */
  rest() { Object.assign(this, { gait: 'walk', speed: 0, ph: 0, step: 0, turning: 0, slack: 1, slackT: 1, winding: 0, wound: 0, key: 0, keyT: 0, headYaw: 0, headPitch: 0, hy: 0, hp: 0, jaw: 0, jawT: 0, reach: 0, reachT: 0, lean: 0, leanT: 0, twitch: 0, flip: 0, t: 0, amp: 0, hold: 0, windT: 0, watch: 0, watchT: 0, crick: 0, fr: 0, cur: {}, P: null }); this.body.position.set(0, 0, 0); return this; }
  set visible(v) { this.root.visible = v; } get visible() { return this.root.visible; }
  set shadows(v) { if (v === this._sh) return; this._sh = v; for (const o of Object.values(this.p)) o.traverse(m => { if (m.isMesh) m.castShadow = v && !/fur/.test(m.material.name); }); }
  at(x, y, yaw) { this.root.position.set(x, 0, -y); if (yaw !== undefined) this.root.rotation.y = yaw; return this; }
  get xy() { return [this.root.position.x, -this.root.position.z]; }
  world(n, v = new THREE.Vector3()) { this.root.updateWorldMatrix(true, true); const o = this.p[n] || this.root; return n === 'head' ? o.localToWorld(v.set(0, .14, .06)) : v.setFromMatrixPosition(o.matrixWorld); }
  turn(want, rate, dt) { const d = angDelta(this.root.rotation.y, want), m = Math.min(Math.abs(d), rate * dt); this.root.rotation.y += Math.sign(d) * m; this.turning = Math.abs(d) > .03 ? 1 : 0; return Math.abs(d) - m; }
  yawTo(x, y) { return Math.atan2(x - this.root.position.x, -y - this.root.position.z); }
  /** While it is only watching, the neck goes round as far as it needs to. */
  get reachYaw() { return this.watchT ? 2.9 : 1.3; }
  /** Only the upright gait can look about; the other two look where they are going. */
  gaze(v) { V.copy(v).sub(this.root.position); this.headYaw = clamp(angDelta(this.root.rotation.y, Math.atan2(V.x, V.z)), -this.reachYaw, this.reachYaw); this.headPitch = clamp(-Math.atan2(V.y - 1.85, Math.hypot(V.x, V.z)), -.3, .8); }
  /** One tooth of the ratchet: the key jumps and the whole frame is pulled a little straighter. */
  click() { this.keyT += Math.PI / 4; this.hold = 1; }
  tick(dt) {
    if (!this.visible) return; this.t += dt; const { p } = this, G = GAITS[this.gait], moving = this.speed > .08; if (moving) { this.ph += this.speed * dt / G.stride * Math.PI; const k = Math.floor(this.ph / Math.PI); if (k !== this.step) { this.step = k; this.bus.emit('protoStep', this); } } else if (this.turning) this.ph += dt * 4;
    this.amp = damp(this.amp, moving ? clamp(.45 + this.speed * .22, 0, 1) : this.turning ? .25 : 0, 14, dt); this.slack = damp(this.slack, this.slackT, this.slackT > this.slack ? 2.2 : 7, dt); this.winding = damp(this.winding, this.windT ?? 0, 6, dt); this.reach = damp(this.reach, this.reachT, 9, dt); this.jaw = damp(this.jaw, this.jawT, 18, dt); this.lean = damp(this.lean, this.leanT, 7, dt); this.hold = damp(this.hold, 0, 9, dt); this.key = damp(this.key, this.keyT, 26, dt); this.flip = damp(this.flip, G.flip, 5, dt);
    /* it is posed about eleven times a second, never evenly, like something moved by hand between frames */ this.fr -= dt; const fresh = !this.P || this.fr <= 0; if (fresh) { this.fr = rand(.055, .12); } this.watch = damp(this.watch, this.watchT, 3, dt); const P = G.pose(this.ph, this.amp), s = this.slack, w = this.winding, up_ = this.gait === 'walk' ? 1 : 0, q = this.reach, L = this.lean, jerk = this.hold * .10, tw = this.twitch, sway = sin(this.t * 1.1) * .03 * s, add = (n, x, y = 0, z = 0) => { const a = P[n] ??= [0, 0, 0]; a[0] += x; a[1] += y; a[2] += z; };
    /* a frame from another film: for an instant it is moving in one of the other ways */ if (fresh && moving && this.speed > 1.6 && Math.random() < .10) { const O = GAITS[pick(GAIT_NAMES.filter(n => n !== this.gait && GAITS[n].flip === G.flip))]?.pose(this.ph + 1.7, this.amp); if (O) for (const n of ['L_arm', 'R_arm', 'L_fore', 'R_fore', 'neck', 'head']) if (O[n]) P[n] = [...O[n]]; }
    if (moving && up_) { const k = clamp((this.speed - 1.2) / 1.8); add('torso', .26 * k, .16 * k * sin(this.ph), 0); add('head', -.20 * k, 0, .35 * k * sin(this.ph * .5)); add('L_arm', -.85 * k + .45 * k * sin(this.ph * 2), 0, .20 * k); add('R_arm', -.95 * k - .45 * k * sin(this.ph * 2), 0, -.20 * k); }
    // spent: hangs off its own frame, head down, arms loose
    add('torso', (up_ ? .52 : .10) * s - jerk, sway, sway * .6); add('neck', (up_ ? .35 : .45) * s); add('head', (up_ ? .62 : .85) * s - jerk * 1.4 + (tw ? sin(this.t * 37) * .10 * tw : 0), 0, .22 * s + (tw ? sin(this.t * 29) * .12 * tw : 0)); if (up_) { add('L_arm', -.50 * s + sway); add('R_arm', -.42 * s - sway); add('L_thigh', -.14 * s); add('R_thigh', -.10 * s); add('L_shin', .30 * s); add('R_shin', .22 * s); add('L_foot', -.16 * s); add('R_foot', -.12 * s); P.y -= .045 * s; } else P.y -= .12 * s;
    // the arm that goes round behind to find the key
    if (w > .01) { const k = sin(this.key * 4) * .06; for (const [n, x, y, z] of [['R_arm', .62 + k, -.2, .34], ['R_fore', 1.20 + k * 2, 0, .55], ['R_hand', .30, 0, 0]]) { const a = P[n] ??= [0, 0, 0]; a[0] += (x - a[0]) * w; a[1] += (y - a[1]) * w; a[2] += (z - a[2]) * w; } }
    if (q > .01) for (const [n, x, y, z] of [['L_arm', -1.45, -.10, .10], ['R_arm', -1.62, .10, -.08], ['L_fore', -.28, 0, 0], ['R_fore', -.18, 0, 0]]) { const a = P[n] ??= [0, 0, 0]; a[0] += (x - a[0]) * q; a[1] += (y - a[1]) * q; a[2] += (z - a[2]) * q; }
    if (L > .01) { add('torso', .30 * L); add('head', .30 * L, 0, .5 * L); add('L_arm', -2.3 * L); add('R_arm', -2.0 * L); }
    // each joint holds until it has somewhere definite to go, then snaps there
    if (fresh) this.P = P; const K = this.P; for (const [n, o] of Object.entries(p)) { if (n === 'jaw' || n === 'key') continue; const a = K[n] || [0, 0, 0], c = this.cur[n] ??= [...a], g = n === 'head' ? .07 : .05, k = 1 - Math.exp(-(s > .5 ? 7 : 38) * dt); for (let i = 0; i < 3; i++) c[i] += (notch(a[i], g) - c[i]) * k; o.rotation.set(...c); }
    this.hy = damp(this.hy, this.headYaw * up_ * Math.max(1 - s, this.watch), 9, dt); this.hp = damp(this.hp, this.headPitch * up_ * (1 - s), 9, dt); { const q = notch(this.hy, .14); if (q !== this.lq && this.watch > .3) this.bus.emit('nutHead', this); this.lq = q; p.head.rotation.y += q; } p.head.rotation.z += this.crick; p.head.rotation.x += notch(this.hp, .07); p.jaw.rotation.x = .02 + this.jaw * .46 + .08 * s; p.key.rotation.z = -this.key;
    this.py = damp(this.py ?? 0, P.y, s > .5 ? 5 : 16, dt); p.pelvis.position.y = p.pelvis.userData.home.y + this.py; this.body.rotation.y = this.flip * Math.PI; stutter(this, dt, moving && this.speed > 1.4 ? .085 : 0);
  }
}
