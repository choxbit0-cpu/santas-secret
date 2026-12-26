/** Skinned character with identity-rest bones. Poses are additive layers in model axes:
 *  +x rot leans forward / swings a hanging limb back, +y turns left, +z rolls towards the character's right. */
import * as THREE from 'three';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
import { clamp, damp, angDelta } from '../core/util.js';
const E = new THREE.Euler(), Q = new THREE.Quaternion(), V = new THREE.Vector3();
let blobTex;
export function blob() { if (blobTex) return blobTex; const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'), g = x.createRadialGradient(64, 64, 4, 64, 64, 62); g.addColorStop(0, 'rgba(0,0,0,.78)'); g.addColorStop(.45, 'rgba(0,0,0,.42)'); g.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128); return blobTex = new THREE.CanvasTexture(c); }
/** [pull, drag, only while he moves softer than this] */
const SPRING = { hat1: [95, 8, 1e3], hat2: [70, 6, 1e3], beard1: [120, 11, 1e3], beard2: [90, 8, 1e3], fore: [260, 22, 16], hand: [200, 17, 16] };
/** Shuffles the hairs of a coat, so that drawing only the first part of the list is a thinner coat and not a bald patch. */
function shuffle(g) {
  if (g.userData.hairs) return g; const I = g.index.array, L = []; let top = -1, s = 0; for (let i = 0; i < I.length; i += 3) { const lo = Math.min(I[i], I[i + 1], I[i + 2]); if (lo > top && i) { L.push([s, i]); s = i; } top = Math.max(top, I[i], I[i + 1], I[i + 2]); } L.push([s, I.length]);
  let r = 7; for (let i = L.length - 1; i > 0; i--) { r = (r * 16807) % 2147483647; const j = r % (i + 1); [L[i], L[j]] = [L[j], L[i]]; } const O = new I.constructor(I.length); let n = 0; for (const [a, b] of L) { O.set(I.subarray(a, b), n); n += b - a; } g.setIndex(new THREE.BufferAttribute(O, 1)); g.userData.hairs = L.length; return g;
}
export class Rig {
  constructor(assets, models, shadow = .5) {
    this.root = new THREE.Group(); this.body = new THREE.Group(); this.root.add(this.body); this.forms = {}; this.t = Math.random() * 50; this.look = { yaw: 0, pitch: 0, w: 0, target: null, eyes: 1 }; this.smooth = 12;
    for (const [k, n] of Object.entries(models)) { const o = clone(assets.models[n]), bones = {}; o.traverse(m => { if (m.isBone) bones[m.name] = { b: m, p: m.position.clone() }; if (m.isMesh) { const nm = m.material.name; m.material = nm === 'glow' ? (this.glow = assets.mat.emitter('eyes', '#ffffff')) : assets.mat.get(nm, 'dyn'); m.castShadow = !/fur|glow/.test(nm); if (nm === 'fur') (this.furs ??= []).push(shuffle(m.geometry)); m.receiveShadow = true; m.frustumCulled = false; } }); this.forms[k] = { o, bones }; o.visible = false; this.body.add(o); }
    this.names = Object.keys(Object.values(this.forms)[0].bones); this.vel = {}; this.cur = {}; this.tgt = {}; this.pos = {}; for (const n of this.names) { this.cur[n] = [0, 0, 0]; this.tgt[n] = [0, 0, 0]; } this.off = [0, 0, 0]; this.offT = [0, 0, 0]; this.form = Object.keys(models)[0];
    this.blob = new THREE.Mesh(new THREE.PlaneGeometry(shadow * 2, shadow * 2), new THREE.MeshBasicMaterial({ map: blob(), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 })); this.blob.rotation.x = -Math.PI / 2; this.blob.position.y = .006; this.root.add(this.blob);
  }
  set form(f) { this._f = f; for (const [k, v] of Object.entries(this.forms)) v.o.visible = k === f; } get form() { return this._f; }
  /** Real shadows are only worth their cost when the torch is on; the soft blob underneath covers the rest. */
  set shadows(v) { if (v === this._sh) return; this._sh = v; for (const { o } of Object.values(this.forms)) o.traverse(m => { if (m.isMesh) m.castShadow = v && !/fur|glow|emit/.test(m.material.name || 'glow'); }); }
  set visible(v) { this.root.visible = v; } get visible() { return this.root.visible; }
  /** From across a room nobody counts his hairs. */
  thin(d) { const k = d < 3 ? 1 : d < 6 ? .62 : .34; if (k === this._thin || !this.furs) return; this._thin = k; for (const g of this.furs) g.setDrawRange(0, Math.ceil(g.index.count * k / 3) * 3); }
  bone(n) { return this.forms[this._f].bones[n].b; }
  world(n, v = new THREE.Vector3()) { this.root.updateWorldMatrix(true, false); const b = this.bone(n); b.updateWorldMatrix(true, false); return v.setFromMatrixPosition(b.matrixWorld); }
  add(n, x, y = 0, z = 0) { const a = this.tgt[n]; if (a) { a[0] += x; a[1] += y; a[2] += z; } return this; }
  /** Mirrored limb helper: z is "outwards" for both sides. */
  limb(n, s, x, y = 0, out = 0) { const k = s === 'L' ? 1 : -1; return this.add(n + s, x, y * k, out * k); }
  curl(s, amt, spread = 0, thumb = amt) { const k = s === 'L' ? -1 : 1; for (let i = 1; i < 5; i++) { const q = amt * (1 + (i - 2.5) * .06); this.add(`f${i}a${s}`, (i - 2.5) * spread, 0, k * q); this.add(`f${i}b${s}`, 0, 0, k * q * 1.1); this.add(`f${i}c${s}`, 0, 0, k * q * .8); } this.add('f0a' + s, 0, 0, k * thumb * .4); this.add('f0b' + s, 0, 0, k * thumb * .6); }
  shift(x, y, z) { this.offT[0] += x; this.offT[1] += y; this.offT[2] += z; }
  /** ph runs half a turn to a step. The heel lands, the knee gives, the weight goes over it and the toes push off; hips and shoulders wring against each other and the head stays out of it. */
  walk(ph, a, crouch = 0) {
    const near = (p, c, w) => { const d = Math.atan2(Math.sin(p - c), Math.cos(p - c)); return Math.exp(-d * d / (w * w)); };
    for (const [s, o] of [['L', 0], ['R', Math.PI]]) { const p = ph + o, sw = Math.sin(p); this.limb('thigh', s, -sw * .52 * a - crouch * .9, 0, crouch * .12); this.limb('shin', s, (Math.max(0, Math.cos(p - .12)) * .88 + .06 + .22 * near(p, 2.25, .5)) * a + crouch * 1.35); this.limb('foot', s, (-.24 * near(p, 1.45, .45) + .42 * near(p, 4.95, .55) - .16 * near(p, 4.0, .7) + .10 * Math.max(0, Math.cos(p))) * a - crouch * .45); const q = Math.sin(p - .22), h = Math.sin(p - .75); this.limb('clav', s, 0, q * .05 * a); this.limb('arm', s, q * .44 * a, 0, .03 * a); this.limb('fore', s, -.22 * a - Math.max(0, -h) * .34 * a); this.limb('hand', s, h * .14 * a); }
    const tw = Math.sin(ph), over = Math.sin(ph - .9); this.shift(over * .022 * a, Math.abs(Math.cos(ph - .15)) * .034 * a - .034 * a, 0); this.add('hips', .02 * Math.cos(2 * ph) * a, tw * .10 * a, over * .055 * a).add('spine', .03 * a, -tw * .07 * a, -over * .040 * a).add('chest', .02 * Math.cos(2 * ph + .6) * a, -tw * .13 * a, -over * .022 * a).add('neck', 0, tw * .05 * a, 0).add('head', .025 * Math.cos(2 * ph + 1.1) * a, tw * .05 * a, over * .012 * a);
  }
  /** The weight of him. He leans into setting off, back from stopping and in towards a turn, his chest gets there before his hips do, and turning on the spot takes steps. */
  #carry(dt) {
    const r = this.root.position, y = this.root.rotation.y, C = this.mass ??= { x: r.x, z: r.z, y, v: 0, slow: 0, w: 0, ph: 0, a: 0 }, k = this.soft ?? 1; if (dt < .004) return; const dx = (r.x - C.x) / dt, dz = (r.z - C.z) / dt, jump = Math.hypot(dx, dz) > 9, f = jump ? 0 : dx * Math.sin(y) + dz * Math.cos(y), w = clamp(angDelta(C.y, y) / dt, -6, 6); C.x = r.x; C.z = r.z; C.y = y; C.v = damp(C.v, f, 14, dt); C.slow = damp(C.slow, f, 3.2, dt); C.w = jump ? 0 : damp(C.w, w, 9, dt);
    const acc = clamp(C.v - C.slow, -1.6, 1.6) * k, bank = clamp(C.w * Math.min(Math.abs(C.v), 3) * .045, -.20, .20) * k; this.haul = [acc, C.w * k]; this.add('hips', acc * .05, 0, -bank * .5).add('spine', acc * .10, C.w * .025 * k, -bank * .6).add('chest', acc * .06, C.w * .04 * k, 0).add('neck', -acc * .06, 0, bank * .4); if (this.look.w < .5) this.add('head', -acc * .10, clamp(C.w * .13, -.4, .4) * k, bank * .4);
    const turn = Math.abs(C.v) < .3 && Math.abs(C.w) > .35 && !this.over ? 1 : 0; C.a = damp(C.a, turn * Math.min(.42, Math.abs(C.w) * .22) * k, 8, dt); C.ph += Math.abs(C.w) * dt * 2.6; if (C.a > .02) this.walk(C.ph, C.a); }
  update(dt, pose) {
    this.t += dt; for (const n of this.names) { const a = this.tgt[n]; a[0] = a[1] = a[2] = 0; } this.offT[0] = this.offT[1] = this.offT[2] = 0; pose?.(this, this.t, dt); this.#carry(dt); this.#gaze(dt); const [sa, sw] = this.haul || [0, 0]; this.add('hat1', -sa * .30, 0, sw * .07).add('hat2', -sa * .45, 0, sw * .12).add('beard1', -sa * .16, 0, sw * .04).add('beard2', -sa * .22, 0, sw * .06);
    const k = 1 - Math.exp(-this.smooth * dt), f = this.forms[this._f].bones; for (const n of this.names) { const c = this.cur[n], t = this.tgt[n], sp = SPRING[n.replace(/[LR]$/, '')]; if (sp && this.smooth < sp[2]) { /* things that hang go past where they were going, and come back */ const v = this.vel[n] ??= [0, 0, 0]; for (let i = 0; i < 3; i++) { v[i] += ((t[i] - c[i]) * sp[0] - v[i] * sp[1]) * dt; c[i] += v[i] * dt; } } else { for (let i = 0; i < 3; i++) c[i] += (t[i] - c[i]) * k; if (this.vel[n]) this.vel[n].fill(0); } const b = f[n]; if (!b) continue; b.b.quaternion.setFromEuler(E.set(c[0], c[1], c[2])); if (n === 'hips') { for (let i = 0; i < 3; i++) this.off[i] += (this.offT[i] - this.off[i]) * k; b.b.position.set(b.p.x + this.off[0], b.p.y + this.off[1], b.p.z + this.off[2]); } }
  }
  snap() { const s = this.smooth; this.smooth = 1e4; this.update(1e-3, this.lastPose); this.smooth = s; }
  #gaze(dt) {
    const L = this.look; let y = 0, p = 0; if (L.target && L.w > 0) { const h = this.world('head'); V.copy(L.target.isVector3 ? L.target : L.target()).sub(h); V.applyQuaternion(this.root.getWorldQuaternion(Q).invert()); y = Math.atan2(V.x, V.z); p = -Math.atan2(V.y, Math.hypot(V.x, V.z)); }
    const mx = Math.max(L.max ?? 1.25, this.owl || 0), W = L.w * (1 - (this.dazed || 0)); L.yaw = damp(L.yaw, clamp(angDelta(0, y), -mx, mx) * W, L.speed ?? 5, dt); L.pitch = damp(L.pitch, clamp(p, -.75, .75) * W, L.speed ?? 5, dt); this.add('neck', L.pitch * .3, L.yaw * .35, 0); this.add('head', L.pitch * .7 - (L.comp || 0), L.yaw * .65, L.tilt || 0); const ey = clamp(y * L.w - L.yaw, -.35, .35) * L.eyes, ep = clamp(p * L.w - L.pitch, -.25, .25) * L.eyes; this.add('eyeL', ep, ey, 0).add('eyeR', ep, ey, 0);
  }
  at(x, z, yaw) { this.root.position.set(x, this.root.position.y, z); if (yaw !== undefined) this.root.rotation.y = yaw; return this; }
  face(x, z, k, dt) { const want = Math.atan2(x - this.root.position.x, z - this.root.position.z), d = angDelta(this.root.rotation.y, want); this.root.rotation.y += d * (1 - Math.exp(-k * dt)); return Math.abs(d); }
}
