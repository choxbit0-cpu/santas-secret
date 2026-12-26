/** The Nutcracker: rigid parts on pivots, moved like clockwork. Joints snap between positions instead of easing,
 *  the body tips from foot to foot, and the key in its back turns for as long as it is walking. */
import * as THREE from 'three';
import { blob } from './Rig.js';
import { clamp, damp, angDelta } from '../core/util.js';
const PARENT = { head: 'torso', jaw: 'head', spring: 'torso', key: 'torso', eyeL: 'head', eyeR: 'head', L_arm: 'torso', R_arm: 'torso', L_fore: 'L_arm', R_fore: 'R_arm', L_shin: 'L_thigh', R_shin: 'R_thigh' };
const notch = (v, step) => Math.round(v / step) * step, V = new THREE.Vector3();
export class Nutcracker {
  constructor(assets, bus) {
    this.bus = bus; this.root = new THREE.Group(); this.body = new THREE.Group(); this.root.add(this.body); this.p = {}; const piv = assets.nutPivots, at = n => new THREE.Vector3(piv[n][0], piv[n][2], -piv[n][1]);
    for (const m of [...assets.models.nutcracker.children]) { const o = m.clone(); o.traverse(q => { if (!q.isMesh) return; const k = q.material.name; q.material = assets.mat.get(k, 'dyn'); q.castShadow = !/fur/.test(k); q.receiveShadow = true; }); this.p[m.name] = o; }
    for (const [n, o] of Object.entries(this.p)) { const par = PARENT[n]; o.position.copy(at(n)); if (par) o.position.sub(at(par)); (par ? this.p[par] : this.body).add(o); o.userData.home = o.position.clone(); }
    this.blob = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 1.3), new THREE.MeshBasicMaterial({ map: blob(), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 })); this.blob.rotation.x = -Math.PI / 2; this.blob.position.y = .007; this.root.add(this.blob); this.body.scale.setScalar(.95); this.eyes = [this.p.eyeR, this.p.eyeL]; this.rest();
  }
  rest() { Object.assign(this, { speed: 0, ph: 0, step: 0, stride: .62, turning: 0, headYaw: 0, headPitch: 0, hy: 0, hp: 0, lift: 0, liftT: 0, jaw: 0, jawT: 0, arm: 0, armT: 0, wound: 1, shiver: 0, crushed: 0, t: 0 }); this.body.position.set(0, 0, 0); this.body.rotation.set(0, 0, 0); return this; }
  set visible(v) { this.root.visible = v; } get visible() { return this.root.visible; }
  set shadows(v) { if (v === this._sh) return; this._sh = v; for (const o of Object.values(this.p)) o.traverse(m => { if (m.isMesh) m.castShadow = v && !/fur/.test(m.material.name); }); }
  at(x, y, yaw) { this.root.position.set(x, 0, -y); if (yaw !== undefined) this.root.rotation.y = yaw; return this; }
  get xy() { return [this.root.position.x, -this.root.position.z]; }
  world(n, v = new THREE.Vector3()) { this.root.updateWorldMatrix(true, true); const o = this.p[n] || this.root; return n === 'head' ? o.localToWorld(v.set(0, .24, .12)) : v.setFromMatrixPosition(o.matrixWorld); }
  /** Turns the body at a fixed rate, in clicks. Returns how far there is left to go. */
  turn(want, rate, dt) { const d = angDelta(this.root.rotation.y, want), m = Math.min(Math.abs(d), rate * dt); this.root.rotation.y += Math.sign(d) * m; this.turning = Math.abs(d) > .03 ? 1 : 0; return Math.abs(d) - m; }
  yawTo(x, y) { return Math.atan2(x - this.root.position.x, -y - this.root.position.z); }
  /** Points the painted face at a world position; the neck stops at the shoulder. */
  gaze(v, w = 1) { V.copy(v).sub(this.root.position); this.headYaw = clamp(angDelta(this.root.rotation.y, Math.atan2(V.x, V.z)), -1.5, 1.5) * w; this.headPitch = clamp(-Math.atan2(V.y - 1.6, Math.hypot(V.x, V.z)), -.2, .62) * w; }
  tick(dt) {
    if (!this.visible) return; this.t += dt; const { p } = this, moving = this.speed > .08;
    if (moving) { this.ph += this.speed * dt / this.stride * Math.PI; const k = Math.floor(this.ph / Math.PI); if (k !== this.step) { this.step = k; this.bus.emit('nutStep', this); } } else if (this.turning) { this.ph += dt * 5; const k = Math.floor(this.ph / Math.PI); if (k !== this.step) { this.step = k; this.bus.emit('nutTurn', this); } }
    // legs swing straight from the hip and arrive all at once
    const a = moving ? clamp(.28 + this.speed * .16, 0, .72) : this.turning ? .07 : 0, s = Math.sin(this.ph), sw = Math.sign(s) * Math.abs(s) ** .45; this.gait = damp(this.gait || 0, a, 16, dt); const g = this.gait; p.L_thigh.rotation.x = -sw * g; p.R_thigh.rotation.x = sw * g; p.L_shin.rotation.x = Math.max(0, Math.cos(this.ph)) * g * .5; p.R_shin.rotation.x = Math.max(0, -Math.cos(this.ph)) * g * .5;
    const jolt = Math.exp(-((this.ph / Math.PI) % 1) * 7) * g, sh = this.shiver ? Math.sin(this.t * 71) * .012 * this.shiver : 0; this.body.rotation.set(jolt * .06 + this.crushed * 1.35, 0, -sw * g * .13 + sh); this.body.position.y = -(1 - Math.cos(g)) * .5 * Math.abs(sw) + jolt * .010 - Math.abs(this.crushed) * .30; p.torso.rotation.y = sw * g * .16 + sh;
    const hold = this.arm = damp(this.arm, this.armT, 14, dt); p.L_arm.rotation.x = notch(sw * g * .8 - hold * 1.45, .05); p.L_fore.rotation.x = -hold * .35; p.R_arm.rotation.x = notch(-sw * g * .5 - hold * 2.5, .05); p.R_fore.rotation.x = -hold * .5 + .05;
    // the head: ratchets round a tooth at a time, with a click you can hear
    this.hy = damp(this.hy, this.headYaw, 7, dt); this.hp = damp(this.hp, this.headPitch, 7, dt); const q = notch(this.hy, .16); if (q !== this.lastQ) { if (this.lastQ !== undefined) this.bus.emit('nutHead', this); this.lastQ = q; } this.tic = (this.tic ?? 2) - dt; if (this.tic <= 0) { this.cock = this.cock ? 0 : (Math.random() < .5 ? -1 : 1) * (.25 + Math.random() * .55); this.tic = this.cock ? .12 + Math.random() * 1.1 : 1 + Math.random() * 3.2; this.bus.emit('nutHead', this); } this.ck = damp(this.ck || 0, this.cock || 0, 34, dt); p.head.rotation.set(notch(this.hp, .08) + Math.abs(this.ck) * .12, q, sh * 2 + this.ck); this.eyes.forEach((e, i) => { const w = Math.sin(this.t * .7) * Math.sin(this.t * 1.9 + 2) * .12; e.rotation.set(clamp(this.headPitch - notch(this.hp, .08), -.4, .4) + w * .5, clamp(this.headYaw - q, -.55, .55) + w + (i ? .03 : -.03), 0); }); this.lift = damp(this.lift, this.liftT, 9, dt); p.head.position.y = p.head.userData.home.y + this.lift * .11; p.spring.scale.y = 1 + this.lift * 1.1;
    this.jaw = damp(this.jaw, this.jawT, 22, dt); { /* it chatters as it comes */ const ch = moving ? .16 * Math.abs(Math.sin(this.t * 23)) * (.5 + .5 * Math.sin(this.t * 2.1)) : 0, J = this.jaw * .9 + ch; p.jaw.position.y = p.jaw.userData.home.y - J * .085; p.jaw.rotation.x = J * .28; } p.key.rotation.z += dt * (moving ? 1.4 + this.speed : this.turning ? 1 : .12) * this.wound;
  }
}
