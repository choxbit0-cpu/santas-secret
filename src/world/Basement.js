/** Shift 4 area: everything under the red door. Same interface as the other areas, plus a power board that can only feed one room. */
import * as THREE from 'three';
import { B, clamp, damp } from '../core/util.js';
import { Physics } from './Physics.js';
const EMIT = { bulbA: 'A', bulbB: 'B', bulbC: 'C', bulbD: 'D', ember: 'ember', beacon: 'beacon' }, LIFT = 2.46, SHUT = ['rec', 'bench', 'fit'];
/** Aisles through the records, by the y of their middle. */
export const AISLES = [3.5, 5.45, 7.4];
export class Basement {
  constructor(assets, scene, factory, bus) {
    const { layout, mat } = assets.areas.basement, M = assets.models; this.L = layout; this.mat = mat; this.lib = factory.lib; this.factory = factory; this.bus = bus; this.phys = new Physics(layout.colliders, true); this.root = new THREE.Group(); scene.add(this.root); this.d = {}; this.it = factory.shared; this.bulbs = { glow: factory.bulbs.glow }; this.dust = factory.dust; this.officeLit = 0; this.t = 0; this.tweens = []; this.shut = {}; this.hideText = 'Hide in the wardrobe';
    for (const [n, mode] of [['arch', 'lm'], ['props', 'vl']]) M.basement.getObjectByName(n).traverse(m => { if (!m.isMesh) return; m.material = mat.get(m.material.name, mode); m.receiveShadow = true; m.castShadow = mode === 'lm'; m.matrixAutoUpdate = false; }); this.root.add(M.basement);
    for (const n of [...M.basement_dyn.children]) { n.traverse(m => { if (!m.isMesh) return; const k = m.material.name; if (EMIT[k]) { m.material = mat.emitter(EMIT[k], '#ffffff'); this.bulbs[EMIT[k]] = m.material.level.value; } else { m.material = mat.get(k, 'dyn'); m.castShadow = m.receiveShadow = true; } }); if (n.name.startsWith('it_')) this.it[n.name.slice(3)] = n; else { this.d[n.name] = n; this.root.add(n); } }
    for (const k of ['locker_door', 'cab_fall']) this.root.remove(this.d[k]);
    this.lockers = layout.lockers.map(([, , , hx, hy, rz]) => { const o = this.d.locker_door.clone(); o.position.copy(B(hx, hy)); o.rotation.y = rz; o.userData = { rz, a: 0, to: 0, s: .2 }; this.root.add(o); return o; });
    this.fallen = [0, 1].map(() => { const o = this.d.cab_fall.clone(); o.visible = false; this.root.add(o); return o; }); { const [x, y, z] = layout.panels.dynamo; this.panel = this.make('panel'); this.panel.position.copy(B(x, y, z)); this.root.add(this.panel); }
    this.lamps = [['A', -5.6, .5, 2.4, 12, 10], ['A', 5.9, .8, 2.4, 12, 11], ['B', -.8, 5.7, 2.4, 12, 9], ['C', -4.4, -4.6, 2.6, 14, 10], ['D', 10.4, 5.0, 2.2, 9, 7], ['M', -4.9, -5.4, 3.0, 9, 8], ['E', -6, 1.6, 2.6, 13, 13], ['E', 4, 1.6, 2.6, 13, 13]]; this.reset();
  }
  make(name, s = 1) { const o = (this.it[name] || this.lib[name]).clone(); o.scale.setScalar(s); return o; }
  /** Boards upstairs of the brick rooms, stone everywhere else. */
  surface(x) { const y = this.standY ?? 0; return (y > -1.4 && y < 2.75) || (x > 8.4 && y > 2.7) || (x < -4.7 && y > 2.7) || (x > -9.3 && x < -.2 && y < -1.4) || (x > 6.3 && y < -1.4) ? 'Wood' : 'Stone'; }
  carry(x, y) { this.standY = y; return 0; }
  put(o, x, y, z = 0, ry = 0) { o.position.copy(B(x, y, z)); o.rotation.y = ry; this.root.add(o); return o; }
  /** Which room a point is in. The guard room is the safe one. */
  room(x, y) { return y > 2.75 ? x > 8.45 ? 'guard' : x > 3.05 ? 'dynamo' : x > -4.75 ? 'records' : 'fitting' : y > -1.35 ? 'gallery' : x < -9.35 ? 'post' : x < -.15 ? 'bench' : x < 6.25 ? 'parts' : 'nursery'; }
  safe(x, y) { return this.room(x, y) === 'guard'; }
  reset() {
    this.phys.clear(); this.shut = {}; this.tweens = []; for (const n of SHUT) this.close(n, true); this.lockers.forEach(o => { o.userData.a = o.userData.to = 0; }); this.fallen.forEach(o => { o.visible = false; }); this.spin = this.run = 0; this.plankBox = null; if (this.planks) this.planks.visible = false; this.postA = this.postT = 0; this.hatchA = this.hatchT = 0; this.hoist = 0;
    const [px, py] = this.L.post, [hx, hy] = this.L.hatch; this.postBox = this.phys.add([px, py, 1.3, 1.1, .30, 2.6, 0]); this.hatchBox = this.phys.add([hx, hy, .42, .30, .95, .84, 0]); this.phys.rebuild();
  }
  // shutters, the picture that is a door, the letter hatch ------------------------------------------------------
  open(n, s = 1.4) { if (this.shut[n]) { this.phys.remove(this.shut[n]); this.shut[n] = null; this.phys.rebuild(); this.#lift(n, LIFT, s); } const [x, y] = this.L.doors[n]; return B(x, y, 1); }
  close(n, now = false, s = .5) { if (!this.shut[n]) { const [x, y, w, ax] = this.L.doors[n]; this.shut[n] = this.phys.add([x, y, 1.3, ax ? .30 : w, ax ? w : .30, 2.6, 0]); if (!now) this.phys.rebuild(); } const [x, y] = this.L.doors[n]; this.#lift(n, 0, now ? 0 : s); return B(x, y, .4); }
  isOpen(n) { return !this.shut[n]; }
  #lift(n, to, s) { const o = this.d['door_' + n]; o.rotation.x = 0; this.tweens = this.tweens.filter(t => t.o !== o); if (!s) o.position.y = to; else this.tweens.push({ o, a: o.position.y, b: to, t: 0, s }); }
  /** Something hits a shutter from the other side. */
  dent(n, k) { this.d['door_' + n].rotation.x = k * .05; }
  openPost() { if (!this.postBox) return; this.phys.remove(this.postBox); this.postBox = null; this.phys.rebuild(); this.postT = 1; }
  openHatch() { if (!this.hatchBox) return; this.phys.remove(this.hatchBox); this.hatchBox = null; this.phys.rebuild(); this.hatchT = 1; }
  /** Planks across the low hole between the records and the dynamo, until something comes through them. */
  board(on) { if (on === !!this.plankBox) return; if (on) { this.plankBox = this.phys.add([3.05, 5.2, .45, .30, .95, .9, 0]); if (!this.planks) { this.planks = new THREE.Group(); const m = this.mat.get('pine', 'dyn'); for (const [z, r] of [[.16, .03], [.42, -.05], [.69, .04]]) for (const sx of [-1, 1]) { const g = new THREE.BoxGeometry(.03, .19, 1.12), n = g.attributes.position.count; g.setAttribute('_tint', new THREE.BufferAttribute(new Float32Array(n * 4).fill(.68), 4)); const o = new THREE.Mesh(g, m); o.position.copy(B(3.05 + sx * .17, 5.2, z)); o.rotation.x = r * sx; o.castShadow = o.receiveShadow = true; this.planks.add(o); } this.root.add(this.planks); } } else { this.phys.remove(this.plankBox); this.plankBox = null; } this.planks.visible = on; this.phys.rebuild(); }
  locker(i, to, s = .25) { const u = this.lockers[i].userData; u.to = to; u.s = s; }
  /** Blocks every aisle through the records but one. */
  topple(open, x = .55) { let k = 0; AISLES.forEach((y, i) => { if (i === open) return; const o = this.fallen[k++]; o.visible = true; o.position.copy(B(x, y)); o.rotation.y = k % 2 ? .12 : Math.PI - .1; this.phys.add([x, y, .55, 1.25, 1.36, 1.1, 0]); }); this.phys.rebuild(); }
  sound(n, x, y, z) { this.bus.emit('machine', { n, pos: B(x, y, z) }); }
  update(dt) {
    this.t += dt; this.mat.time.value = this.t % 3600; this.run = damp(this.run, this.spin, .7, dt); this.d.rotor.rotation.x += dt * 9 * this.run;
    for (const m of this.tweens) { m.t = Math.min(1, m.t + dt / m.s); m.o.position.y = m.a + (m.b - m.a) * (m.b < m.a ? m.t * m.t : m.t); } this.tweens = this.tweens.filter(m => m.t < 1); for (const n of SHUT) { const o = this.d['door_' + n]; o.rotation.x = damp(o.rotation.x, 0, 9, dt); }
    for (const o of this.lockers) { const u = o.userData; u.a += Math.sign(u.to - u.a) * Math.min(Math.abs(u.to - u.a), dt / u.s); o.rotation.y = u.rz - u.a * 1.9; }
    this.postA = damp(this.postA, this.postT, 2.2, dt); this.d.door_post.rotation.y = this.postA * 1.75; this.hatchA = damp(this.hatchA, this.hatchT, 9, dt); this.d.hatch.rotation.z = -this.hatchA * 1.5; this.d.hoist_arm.rotation.z = damp(this.d.hoist_arm.rotation.z, this.hoist ? .8 : -.55, 10, dt);
  }
}
