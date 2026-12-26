/** Shift 2 area: dormitory, corridor, watch room, stores and records cage. Same interface as Factory. */
import * as THREE from 'three';
import { B, clamp, damp, rand } from '../core/util.js';
import { Physics } from './Physics.js';
const EMIT = { bulbA: 'A', bulbB: 'B', bulbC: 'C', bulbD: 'D', xmas: 'xmas', ember: 'ember', beacon: 'beacon' };
export class Stores {
  /** factory lends its toys, dust and torch glow; both areas share one coordinate envelope. */
  constructor(assets, scene, factory) {
    const { layout, mat } = assets.areas.stores, M = assets.models; this.L = layout; this.mat = mat; this.lib = factory.lib; this.factory = factory; this.phys = new Physics(layout.colliders, true); this.root = new THREE.Group(); scene.add(this.root); this.d = {}; this.it = factory.shared; this.bulbs = { glow: factory.bulbs.glow }; this.dust = factory.dust; this.officeLit = 0; this.t = 0; this.shut = {}; this.moving = [];
    for (const [n, mode] of [['arch', 'lm'], ['props', 'vl']]) M.stores.getObjectByName(n).traverse(m => { if (!m.isMesh) return; m.material = mat.get(m.material.name, mode); m.receiveShadow = true; m.castShadow = mode === 'lm'; m.matrixAutoUpdate = false; }); this.root.add(M.stores);
    for (const n of [...M.stores_dyn.children]) { n.traverse(m => { if (!m.isMesh) return; const k = m.material.name; if (k === 'window') m.material = mat.window(); else if (EMIT[k]) { m.material = mat.emitter(EMIT[k], '#ffffff'); this.bulbs[EMIT[k]] = m.material.level.value; } else { m.material = mat.get(k, 'dyn'); m.castShadow = m.receiveShadow = true; } }); if (n.name.startsWith('it_')) this.it[n.name.slice(3)] = n; else { this.d[n.name] = n; this.root.add(n); } }
    this.tips = [this.d.tip_rack, this.d.tip_rack.clone()]; this.root.add(this.tips[1]); this.tips.forEach((o, i) => { const [x, y, flip] = layout.tips[i]; o.position.copy(B(x, y)); o.rotation.order = 'YXZ'; o.rotation.y = flip ? Math.PI : 0; }); this.home = {}; for (const k of ['chest', 'hole_curtain']) this.home[k] = this.d[k].position.clone();
    const L = layout.lamps, near = (k, n) => L.filter(l => l[3] === k && l[2] > 1)[n]; this.lamps = [['A', .9, 0, 3.0, 13, 11], ['B', 5.1, 0, 2.6, 13, 11], ['C', 11, -3.5, 2.6, 13, 11], ['D', -9, 4.2, 1.7, 7, 8], ['D', -8.8, 0, 1.9, 5, 7], ['E', -2.2, -1.35, 2.5, 13, 11], ['E', 12, 1.2, 2.5, 15, 13], ['E', 4.9, -7.8, 2.6, 13, 12]]; this.#rubble(); this.snow = this.#snow(); this.reset();
  }
  /** Copies a prop out of either area's library. */
  make(name, s = 1) { const o = (this.it[name] || this.lib[name]).clone(); o.scale.setScalar(s); return o; }
  surface(x) { return x > -5 ? 'Stone' : 'Wood'; }
  reset() {
    this.phys.clear(); this.shut = {}; this.moving = []; for (const n of ['dorm', 'booth', 'stores', 'cage']) this.close(n, true); this.tips.forEach(o => { o.rotation.x = o.rotation.z = 0; }); this.fallen = [false, false]; for (const [x, y] of this.L.tips) this.phys.add([x < 0 ? x - .25 : x + .25, y, 1.15, .52, 1.95, 2.3, 0]); this.tipBox = [...this.phys.dyn.slice(-2)]; for (const k in this.home) this.d[k].position.copy(this.home[k]); this.d.hole_curtain.rotation.z = 0; this.d.hole_curtain.scale.set(1, 1, 1); this.chestBox = this.phys.add([-5.42, 6.75, .2, .52, .76, .42, 0]); this.rubble.forEach(r => { r.visible = false; }); this.phys.rebuild();
  }
  // doors -----------------------------------------------------------------------------
  #leaves(n) { return { dorm: [['door_dorm', 1.75]], booth: [['door_booth', -1.75]], stores: [['door_stores_a', -1.65], ['door_stores_b', 1.65]], cage: [['door_cage', -1.75]] }[n]; }
  /** Swings a door. Returns the point the sound should come from. */
  open(n, s = 1.1) { if (!this.shut[n]) return null; this.phys.remove(this.shut[n]); this.shut[n] = null; this.phys.rebuild(); this.#swing(n, 1, s); const [x, y] = this.L.doors[n]; return B(x, y, 1); }
  close(n, now = false, s = .5) { if (this.shut[n]) return; const [x, y, w, ax] = this.L.doors[n]; this.shut[n] = this.phys.add([x, y, 1.1, ax ? .12 : w, ax ? w : .12, 2.2, 0]); if (!now) this.phys.rebuild(); this.#swing(n, 0, now ? 0 : s); }
  isOpen(n) { return !this.shut[n]; }
  #swing(n, to, s) { for (const [k, a] of this.#leaves(n)) { const o = this.d[k]; this.moving = this.moving.filter(m => m.o !== o); if (!s) o.rotation.y = a * to; else this.moving.push({ o, a: o.rotation.y, b: a * to, t: 0, s }); } }
  // falling racks -----------------------------------------------------------------------
  #rubble() { this.rubble = []; for (const [i, [x, y, f]] of this.L.tips.entries()) { const g = new THREE.Group(), k = f ? -1 : 1; for (let j = 0; j < 13; j++) { const o = this.make(j % 4 ? 'box' : ['toy_ballt', 'toy_drum', 'toy_blocks'][(j / 4) | 0] || 'box', j % 4 ? rand(.9, 1.35) : 1.3); o.position.copy(B(x + k * rand(.5, 2.0), y + rand(-1, 1), 0)); o.rotation.set(j % 3 ? 0 : 1.2, rand(0, 6), 0); if (j % 3 === 0) o.position.y = .09; g.add(o); } g.visible = false; this.root.add(g); this.rubble.push(g); } }
  /** Topples rack i across its aisle. It ends leaning on the shelves opposite: an elf can crouch under, Santa cannot pass. */
  async topple(i, g) { if (this.fallen[i]) return; this.fallen[i] = true; const o = this.tips[i], [x, y, f] = this.L.tips[i], at = B(x, y, 1); g.audio.play('floorcreak', { vol: 1, pos: at, ref: 3 }); await g.tween(.75, k => { o.rotation.z = -.86 * k * k * k; }); g.audio.play('shelfCrash', { vol: 1, pos: B(x + (f ? -1 : 1), y, .4), ref: 3.5 }); g.player.shake = Math.max(g.player.shake, 1.1 - Math.hypot(g.player.x - x, g.player.y - y) * .08); this.rubble[i].visible = true; this.phys.remove(this.tipBox[i]); const k = f ? -1 : 1; this.phys.add([x + k * .92, y, 1.6, 2.0, 1.95, 1.42, 0]); this.phys.rebuild(); g.bus.emit('noise', { x, y, loud: 2 }); }
  /** Snow on the new elf's blanket. Never explained. */
  #snow() { const g = new THREE.Group(), [x, y] = this.L.beds.player, m = this.mat.get('snow', 'dyn'); for (let i = 0; i < 9; i++) { const q = new THREE.IcosahedronGeometry(rand(.05, .11), 2), p = q.attributes.position; for (let k = 0; k < p.count; k++) p.setXYZ(k, p.getX(k), p.getY(k) * .22 + .006 * Math.sin(p.getX(k) * 60) * Math.cos(p.getZ(k) * 50), p.getZ(k)); q.computeVertexNormals(); q.setAttribute('_tint', new THREE.BufferAttribute(new Float32Array(p.count * 4).fill(.96), 4)); const o = new THREE.Mesh(q, m); o.position.copy(B(x + rand(-.02, .38), y + rand(-.22, .22), .462)); g.add(o); } this.root.add(g); return g; }
  put(o, x, y, z = 0, ry = 0) { o.position.copy(B(x, y, z)); o.rotation.y = ry; this.root.add(o); return o; }
  update(dt) {
    this.t += dt; this.mat.time.value = this.t % 3600; for (const m of this.moving) { m.t = Math.min(1, m.t + dt / m.s); const k = m.t; m.o.rotation.y = m.a + (m.b - m.a) * (1 - (1 - k) ** 3); } this.moving = this.moving.filter(m => m.t < 1); this.d.hole_curtain.rotation.x = Math.sin(this.t * 1.1) * .012;
  }
}
