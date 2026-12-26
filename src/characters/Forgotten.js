/** What the parts list left of the old toymaker. Hangs from the hoist rail by the back of his nightshirt, never touches the
 *  floor, and has no hands: the sleeves end empty. One of them is always pointing. */
import * as THREE from 'three';
import { Rig } from './Rig.js';
import { clamp, damp, angDelta, rand } from '../core/util.js';
import { bloodyOld } from './gore.js';
const DOWN = new THREE.Vector3(0, -1, 0), V = new THREE.Vector3(), Q = new THREE.Quaternion();
export class Forgotten extends Rig {
  constructor(assets, bus) { super(assets, { a: 'forgotten' }, .42); this.bus = bus; this.smooth = 5; this.speed = 0; this.sway = 0; this.swing = 0; this.rattle = 0; this.point = null; this.pw = { L: 0, R: 0 }; this.pq = { L: new THREE.Quaternion(), R: new THREE.Quaternion() }; this.hug = 0; this.hugT = 0; this.nod = 0; this.fit = 0; this.fitIn = 5; bloodyOld(this.forms.a); }
  get xy() { return [this.root.position.x, -this.root.position.z]; }
  /** Blender coordinates, like everything the story places. */
  hang(x, y, yaw) { this.root.position.set(x, 0, -y); if (yaw !== undefined) this.root.rotation.y = yaw; return this; }
  tick(dt) {
    if (!this.visible) return; const a = this.speed; this.sway = damp(this.sway, clamp(a * .16, 0, .30), 2.2, dt); this.swing += dt * 1.7; this.rattle = Math.max(0, this.rattle - dt); /* now and then his head shakes too fast to see, and stops */ this.fitIn -= dt; if (this.fitIn <= 0) { this.fit = rand(.35, .8); this.fitIn = rand(6, 13); this.bus.emit('fit', this); } this.fit = Math.max(0, this.fit - dt); this.smooth = this.fit > 0 || this.rattle > 0 ? 70 : 5; this.hug = damp(this.hug, this.hugT, 7, dt); this.update(dt, this.lastPose = (r, t) => this.pose(t)); this.#aim(dt);
  }
  pose(t) {
    const f = this.fit > 0 || this.rattle > .2 ? 1 : 0, s = Math.sin(this.swing), r = this.rattle > 0 ? Math.sin(t * 46) * .10 * Math.min(1, this.rattle) : 0, tr = this.sway, n = Math.sin(t * 2.6) * this.nod * .22;
    // he trails behind the trolley: the body lags, the toes last of all
    this.add('hips', tr * .8 + s * .02, 0, s * .025 + r).add('spine', -.05 + tr * .2, 0, r).add('chest', .06, 0, -r).add('neck', .22 + n, 0, 0).add('head', .12 + n, 0, .10 + Math.sin(t * .37) * .05 - r * 2 + f * .55 * Math.sin(t * 83) * Math.sin(t * 31)).add('head', f * .2 * Math.sin(t * 61), f * .6 * Math.sin(t * 97)).add('jaw', .10 + f * .4 + .05 * Math.sin(t * 1.3)).add('hook', -tr * .5, 0, -s * .02 - r);
    this.add('gown1', tr * .7 + s * .03, 0, s * .03).add('gown2', tr * .9 + Math.sin(this.swing - .7) * .05, 0, Math.sin(this.swing - .6) * .05).add('apron', -tr * .2 + s * .02);
    for (const [i, k] of [['L', 0], ['R', .8]]) { this.limb('thigh', i, tr * .5 + Math.sin(this.swing - .4 + k) * .05, 0, 0); this.limb('shin', i, .16 + tr * .7 + Math.sin(this.swing - .9 + k) * .06); this.limb('foot', i, .55 + tr * .4); this.limb('arm', i, .06 + tr * .5 + s * .03 - 1.35 * this.hug, .5 * this.hug, .06); this.limb('fore', i, -.10 - .75 * this.hug, .9 * this.hug, 0); this.limb('cuff', i, tr * .6 + Math.sin(this.swing * 1.3 - 1 + k) * .10 + .5 * this.hug, 0, 0); }
  }
  /** Lifts whichever sleeve is on the right side and lays it along the line to the thing he is pointing at. */
  #aim(dt) {
    const T = this.point; let side = null, dir = null; if (T) { V.copy(T.isVector3 ? T : T()).sub(this.root.position); V.y = clamp(V.y - 1.75, -.8, .4); const a = angDelta(this.root.rotation.y, Math.atan2(V.x, V.z)); side = this.last && Math.abs(a) < .3 ? this.last : a > 0 ? 'L' : 'R'; this.last = side; dir = V.clone().normalize(); }
    this.root.updateWorldMatrix(true, true); for (const s of ['L', 'R']) { this.pw[s] = damp(this.pw[s], s === side ? 1 : 0, 3, dt); const b = this.bone('arm' + s); if (s === side) { b.parent.getWorldQuaternion(Q).invert(); const l = dir.clone().applyQuaternion(Q); this.pq[s].slerp(new THREE.Quaternion().setFromUnitVectors(DOWN, l), 1 - Math.exp(-6 * dt)); } if (this.pw[s] > .01) { b.quaternion.slerp(this.pq[s], this.pw[s]); this.bone('fore' + s).quaternion.slerp(new THREE.Quaternion(), this.pw[s] * .8); } }
  }
  /** Turns slowly on the hook to face a point. */
  turnTo(x, y, k, dt) { return this.face(x, -y, k, dt); }
}
