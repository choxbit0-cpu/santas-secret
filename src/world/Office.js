/** Shift 5 area: Santa's office, the room behind his clock, and the loading dock. Same interface as the other areas. */
import * as THREE from 'three';
import { B, damp } from '../core/util.js';
import { Physics } from './Physics.js';
const EMIT = { bulbA: 'A', bulbB: 'B', bulbC: 'C', bulbD: 'D', ember: 'ember', beacon: 'beacon' }, LOW = .87;
export class Office {
  constructor(assets, scene, factory, bus) {
    const { layout, mat } = assets.areas.office, M = assets.models; this.L = layout; this.mat = mat; this.lib = factory.lib; this.it = factory.shared; this.factory = factory; this.bus = bus; this.phys = new Physics(layout.colliders, true); this.root = new THREE.Group(); scene.add(this.root); this.d = {}; this.bulbs = { glow: factory.bulbs.glow }; this.dust = factory.dust; this.officeLit = 0; this.t = 0; this.hideText = 'Hide in the wardrobe'; this.hour = 7.1;
    for (const [n, mode] of [['arch', 'lm'], ['props', 'vl']]) M.office.getObjectByName(n).traverse(m => { if (!m.isMesh) return; m.material = mat.get(m.material.name, mode); m.receiveShadow = true; m.castShadow = mode === 'lm'; m.matrixAutoUpdate = false; }); this.root.add(M.office);
    for (const n of [...M.office_dyn.children]) { n.traverse(m => { if (!m.isMesh) return; const k = m.material.name; if (EMIT[k]) { m.material = mat.emitter(EMIT[k], '#ffffff'); this.bulbs[EMIT[k]] = m.material.level.value; } else { m.material = mat.get(k, 'dyn'); m.castShadow = m.receiveShadow = true; } }); this.d[n.name] = n; this.root.add(n); }
    { const m = this.d.pane; m.traverse(q => { if (q.isMesh) { q.material = q.material.clone(); const src = mat.get('eye', 'dyn'); q.material.onBeforeCompile = src.onBeforeCompile; q.material.customProgramCacheKey = src.customProgramCacheKey; q.material.transparent = true; q.material.opacity = .22; q.material.depthWrite = false; q.castShadow = false; } }); }
    this.root.remove(this.d.locker_door); this.lockers = layout.lockers.map(([, , , hx, hy, rz]) => { const o = this.d.locker_door.clone(); o.position.copy(B(hx, hy)); o.rotation.y = rz; o.userData = { rz, a: 0, to: 0, s: .2 }; this.root.add(o); return o; });
    this.lamps = [['A', 4, -.2, 2.6, 13, 9], ['A', 8.4, -.2, 2.6, 13, 9], ['D', 11.5, .3, .7, 9, 7], ['B', 3.4, 6.3, 2.2, 12, 8], ['C', -9.2, 0, 3.4, 15, 12], ['C', -4.2, 0, 3.4, 15, 12], ['E', -1.2, -3.2, 2.9, 15, 13], ['M', -10.8, 0, 1.8, 10, 9]]; this.reset();
  }
  make(name, s = 1) { const o = (this.it[name] || this.lib[name]).clone(); o.scale.setScalar(s); return o; }
  surface(x) { return x < -.75 ? 'Stone' : 'Wood'; }
  room(x, y) { return x < -.75 ? 'dock' : y > 4.55 ? 'box' : y < -4.35 ? 'landing' : 'office'; }
  reset() { this.phys.clear(); this.lockers.forEach(o => { o.userData.a = o.userData.to = 0; }); this.doorA = this.doorT = this.clockA = this.clockT = this.roll = this.rollT = 0; this.wheel = 0; this.stopped = false; const [dx, dy] = this.L.door, [cx, cy] = this.L.clock; this.doorBox = this.phys.add([dx, dy, 1.3, 1.3, .3, 2.6, 0]); this.clockBox = this.phys.add([cx, 4.55, 1.3, .95, .3, 2.6, 0]); this.#gate(0); this.phys.rebuild(); }
  door(open) { this.doorT = open ? 1 : 0; if (open && this.doorBox) { this.phys.remove(this.doorBox); this.doorBox = null; this.phys.rebuild(); } else if (!open && !this.doorBox) { const [x, y] = this.L.door; this.doorBox = this.phys.add([x, y, 1.3, 1.3, .3, 2.6, 0]); this.phys.rebuild(); } }
  openClock() { this.clockT = 1; if (this.clockBox) { this.phys.remove(this.clockBox); this.clockBox = null; this.phys.rebuild(); } }
  /** The dock door, 0 shut to 1 fully up. At a third of the way an elf can crawl out, and nobody else can. */
  raise(k) { const was = this.rollT >= .32; this.rollT = Math.min(1, k); if ((k >= .32) !== was) this.#gate(k); }
  #gate(k) { if (this.rollBox) this.phys.remove(this.rollBox); const z0 = k >= .32 ? LOW : 0; this.rollBox = this.phys.add([-12.55, 0, (z0 + 3) / 2, .3, 3.3, 3 - z0, 0]); this.phys.rebuild(); }
  locker(i, to, s = .25) { const u = this.lockers[i].userData; u.to = to; u.s = s; }
  update(dt) {
    this.t += dt; this.mat.time.value = this.t % 3600; for (const o of this.lockers) { const u = o.userData; u.a += Math.sign(u.to - u.a) * Math.min(Math.abs(u.to - u.a), dt / u.s); o.rotation.y = u.rz - u.a * 1.9; }
    this.doorA = damp(this.doorA, this.doorT, 3, dt); this.d.office_door.rotation.y = this.doorA * 1.65; this.clockA = damp(this.clockA, this.clockT, 1.6, dt); const [cx] = this.L.clock, a = -this.clockA * 1.75; this.d.clock_door.rotation.y = a; for (const k of ['clock_hour', 'clock_min', 'pendulum']) this.d[k].visible = this.clockA < .02;
    this.roll = damp(this.roll, this.rollT, 6, dt); this.d.roller.position.y = this.roll * 2.7; this.d.chainwheel.rotation.x = this.wheel; this.d.clock_hour.rotation.z = -this.hour / 12 * Math.PI * 2; this.d.clock_min.rotation.z = -(this.hour % 1) * Math.PI * 2; this.d.pendulum.rotation.z = this.stopped ? 0 : Math.sin(this.t * Math.PI) * .13;
  }
}
