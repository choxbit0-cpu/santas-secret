/** Skinned character with identity-rest bones. Poses are additive layers in model axes:
 *  +x rot leans forward / swings a hanging limb back, +y turns left, +z rolls towards the character's right. */
import * as THREE from 'three';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
import { clamp, damp, angDelta } from '../core/util.js';
const E = new THREE.Euler(), Q = new THREE.Quaternion(), V = new THREE.Vector3();
let blobTex;
export function blob() { if (blobTex) return blobTex; const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'), g = x.createRadialGradient(64, 64, 4, 64, 64, 62); g.addColorStop(0, 'rgba(0,0,0,.78)'); g.addColorStop(.45, 'rgba(0,0,0,.42)'); g.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128); return blobTex = new THREE.CanvasTexture(c); }
export class Rig {
  constructor(assets, models, shadow = .5) {
    this.root = new THREE.Group(); this.body = new THREE.Group(); this.root.add(this.body); this.forms = {}; this.t = Math.random() * 50; this.look = { yaw: 0, pitch: 0, w: 0, target: null, eyes: 1 }; this.smooth = 12;
    for (const [k, n] of Object.entries(models)) { const o = clone(assets.models[n]), bones = {}; o.traverse(m => { if (m.isBone) bones[m.name] = { b: m, p: m.position.clone() }; if (m.isMesh) { const nm = m.material.name; m.material = nm === 'glow' ? (this.glow = assets.mat.emitter('eyes', '#ffffff')) : assets.mat.get(nm, 'dyn'); m.castShadow = !/fur|glow/.test(nm); m.receiveShadow = true; m.frustumCulled = false; } }); this.forms[k] = { o, bones }; o.visible = false; this.body.add(o); }
    this.names = Object.keys(Object.values(this.forms)[0].bones); this.cur = {}; this.tgt = {}; this.pos = {}; for (const n of this.names) { this.cur[n] = [0, 0, 0]; this.tgt[n] = [0, 0, 0]; } this.off = [0, 0, 0]; this.offT = [0, 0, 0]; this.form = Object.keys(models)[0];
    this.blob = new THREE.Mesh(new THREE.PlaneGeometry(shadow * 2, shadow * 2), new THREE.MeshBasicMaterial({ map: blob(), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 })); this.blob.rotation.x = -Math.PI / 2; this.blob.position.y = .006; this.root.add(this.blob);
  }
  set form(f) { this._f = f; for (const [k, v] of Object.entries(this.forms)) v.o.visible = k === f; } get form() { return this._f; }
  /** Real shadows are only worth their cost when the torch is on; the soft blob underneath covers the rest. */
  set shadows(v) { if (v === this._sh) return; this._sh = v; for (const { o } of Object.values(this.forms)) o.traverse(m => { if (m.isMesh) m.castShadow = v && !/fur|glow|emit/.test(m.material.name || 'glow'); }); }
  set visible(v) { this.root.visible = v; } get visible() { return this.root.visible; }
  bone(n) { return this.forms[this._f].bones[n].b; }
  world(n, v = new THREE.Vector3()) { this.root.updateWorldMatrix(true, false); const b = this.bone(n); b.updateWorldMatrix(true, false); return v.setFromMatrixPosition(b.matrixWorld); }
  add(n, x, y = 0, z = 0) { const a = this.tgt[n]; if (a) { a[0] += x; a[1] += y; a[2] += z; } return this; }
  /** Mirrored limb helper: z is "outwards" for both sides. */
  limb(n, s, x, y = 0, out = 0) { const k = s === 'L' ? 1 : -1; return this.add(n + s, x, y * k, out * k); }
  curl(s, amt, spread = 0, thumb = amt) { const k = s === 'L' ? -1 : 1; for (let i = 1; i < 5; i++) { const q = amt * (1 + (i - 2.5) * .06); this.add(`f${i}a${s}`, (i - 2.5) * spread, 0, k * q); this.add(`f${i}b${s}`, 0, 0, k * q * 1.1); this.add(`f${i}c${s}`, 0, 0, k * q * .8); } this.add('f0a' + s, 0, 0, k * thumb * .4); this.add('f0b' + s, 0, 0, k * thumb * .6); }
  shift(x, y, z) { this.offT[0] += x; this.offT[1] += y; this.offT[2] += z; }
  walk(ph, a, crouch = 0) {
    for (const [s, o] of [['L', 0], ['R', Math.PI]]) { const p = ph + o, sw = Math.sin(p); this.limb('thigh', s, -sw * .52 * a - crouch * .9, 0, crouch * .12); this.limb('shin', s, Math.max(0, Math.cos(p)) * .85 * a + .08 * a + crouch * 1.35); this.limb('foot', s, -Math.max(0, -sw) * .2 * a - crouch * .45 + Math.max(0, Math.cos(p)) * .15 * a); this.limb('arm', s, sw * .42 * a); this.limb('fore', s, -.25 * a - Math.max(0, -sw) * .2 * a); }
    this.shift(Math.sin(ph) * .018 * a, Math.abs(Math.cos(ph)) * .030 * a - .03 * a, 0); this.add('hips', 0, Math.sin(ph) * .08 * a, Math.sin(ph) * .035 * a); this.add('chest', 0, -Math.sin(ph) * .11 * a, 0);
  }
  update(dt, pose) {
    this.t += dt; for (const n of this.names) { const a = this.tgt[n]; a[0] = a[1] = a[2] = 0; } this.offT[0] = this.offT[1] = this.offT[2] = 0; pose?.(this, this.t, dt); this.#gaze(dt);
    const k = 1 - Math.exp(-this.smooth * dt), f = this.forms[this._f].bones; for (const n of this.names) { const c = this.cur[n], t = this.tgt[n]; for (let i = 0; i < 3; i++) c[i] += (t[i] - c[i]) * k; const b = f[n]; if (!b) continue; b.b.quaternion.setFromEuler(E.set(c[0], c[1], c[2])); if (n === 'hips') { for (let i = 0; i < 3; i++) this.off[i] += (this.offT[i] - this.off[i]) * k; b.b.position.set(b.p.x + this.off[0], b.p.y + this.off[1], b.p.z + this.off[2]); } }
  }
  snap() { const s = this.smooth; this.smooth = 1e4; this.update(1e-3, this.lastPose); this.smooth = s; }
  #gaze(dt) {
    const L = this.look; let y = 0, p = 0; if (L.target && L.w > 0) { const h = this.world('head'); V.copy(L.target.isVector3 ? L.target : L.target()).sub(h); V.applyQuaternion(this.root.getWorldQuaternion(Q).invert()); y = Math.atan2(V.x, V.z); p = -Math.atan2(V.y, Math.hypot(V.x, V.z)); }
    const mx = Math.max(L.max ?? 1.25, this.owl || 0); L.yaw = damp(L.yaw, clamp(angDelta(0, y), -mx, mx) * L.w, L.speed ?? 5, dt); L.pitch = damp(L.pitch, clamp(p, -.75, .75) * L.w, L.speed ?? 5, dt); this.add('neck', L.pitch * .3, L.yaw * .35, 0); this.add('head', L.pitch * .7 - (L.comp || 0), L.yaw * .65, L.tilt || 0); const ey = clamp(y * L.w - L.yaw, -.35, .35) * L.eyes, ep = clamp(p * L.w - L.pitch, -.25, .25) * L.eyes; this.add('eyeL', ep, ey, 0).add('eyeR', ep, ey, 0);
  }
  at(x, z, yaw) { this.root.position.set(x, this.root.position.y, z); if (yaw !== undefined) this.root.rotation.y = yaw; return this; }
  face(x, z, k, dt) { const want = Math.atan2(x - this.root.position.x, z - this.root.position.z), d = angDelta(this.root.rotation.y, want); this.root.rotation.y += d * (1 - Math.exp(-k * dt)); return Math.abs(d); }
}
