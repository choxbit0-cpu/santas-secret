/** The hall Wren and Pip grew up in. It is walked in one direction, over and over: the lobby at the end is the lobby at the
 *  beginning, so stepping through costs one frame and nobody can see the join. Same interface as the other areas. */
import * as THREE from 'three';
import { B, damp } from '../core/util.js';
import { Physics } from './Physics.js';
const EMIT = { bulbA: 'A', bulbB: 'B', bulbC: 'C', bulbD: 'D', beacon: 'beacon', xmas: 'xmas' };
/** Everything that comes and goes between one time round and the next. */
const DRESS = ['words_a', 'words_b', 'pics_b', 'pics_c', 'fingers', 'tape', 'shade', 'coat_wren', 'coat_pip', 'gift_wren', 'gift_pip'];
export class Home {
  constructor(assets, scene, factory, bus) {
    const { layout, mat } = assets.areas.home, M = assets.models; this.L = layout; this.mat = mat; this.lib = factory.lib; this.it = factory.shared; this.bus = bus; this.phys = new Physics(layout.colliders, true); this.root = new THREE.Group(); scene.add(this.root); this.d = {}; this.bulbs = { glow: factory.bulbs.glow }; this.dust = factory.dust; this.officeLit = 0; this.t = 0;
    for (const [n, mode] of [['arch', 'lm'], ['props', 'vl']]) M.home.getObjectByName(n).traverse(m => { if (!m.isMesh) return; m.material = mat.get(m.material.name, mode); m.receiveShadow = true; m.castShadow = mode === 'lm'; m.matrixAutoUpdate = false; }); this.root.add(M.home);
    for (const n of [...M.home_dyn.children]) { n.traverse(m => { if (!m.isMesh) return; const k = m.material.name; if (k === 'window') m.material = mat.window(); else if (EMIT[k]) { m.material = mat.emitter(EMIT[k], '#ffffff'); this.bulbs[EMIT[k]] = m.material.level.value; } else { m.material = mat.get(k, 'dyn'); m.castShadow = m.receiveShadow = true; } }); this.d[n.name] = n; this.root.add(n); }
    this.lamps = [['A', 0, .4, 1.7, 5, 8], ['A', 5.2, 4.15, 1.7, 5, 8], ['B', 5.4, 6.8, 1.6, 5, 6], ['B', .55, -4.1, 1.75, 1.6, 3], ['B', 10.1, 3.6, 1.75, 1.6, 3], ['D', -.1, 4.2, .9, 1.6, 4], ['E', 0, .6, 1.6, 2.2, 9], ['E', 5.4, 4.15, 1.6, 2.2, 9]]; this.doors = {}; for (const [k, [x, y, side]] of Object.entries(layout.doors)) this.doors[k] = { x, y, side, a: 0, to: 0, k: 4, o: this.d['door_' + k], box: null }; this.reset();
  }
  make(name, s = 1) { const o = (this.it[name] || this.lib[name]).clone(); o.scale.setScalar(s); return o; }
  surface() { return 'Wood'; }
  room(x, y) { return y < -3.15 || x > 9.15 ? 'lobby' : y > 5.15 ? 'bed' : 'hall'; }
  reset() { this.phys.clear(); for (const d of Object.values(this.doors)) { d.a = d.to = 0; d.box = null; } for (const k of Object.keys(this.doors)) this.#bar(k, true); this.dress({}); this.phys.rebuild(); }
  #bar(k, on) { const d = this.doors[k]; if (on && !d.box) d.box = this.phys.add(d.side ? [d.x, d.y, 1, .2, .9, 2, 0] : [d.x, d.y, 1, .9, .2, 2, 0]); else if (!on && d.box) { this.phys.remove(d.box); d.box = null; } }
  /** to: 0 shut .. 1 wide open. Anything past half lets a person through. now: without being seen to move. */
  door(k, to, speed = 4, now = false) { const d = this.doors[k]; d.to = to; d.k = speed; if (now) d.a = to; this.#bar(k, to < .5); this.phys.rebuild(); }
  dress(on) { for (const k of DRESS) this.d[k].visible = !!on[k]; }
  /** From the lobby at the end to the one at the beginning. Position, direction of travel and torch all turn with it. */
  wrap(p) { const along = p.x - 9.3, [vx, vy] = [p.vx, p.vy]; p.x = -(p.y - 4.15); p.y = -4.9 + along; p.yaw += Math.PI / 2; p.vx = -vy; p.vy = vx; const { x, z } = p.lag; p.lag.x = z; p.lag.z = -x; for (const k of ['a', 'b']) this.door(k, 0, 4, true); }
  update(dt) { this.t += dt; this.mat.time.value = this.t % 3600; for (const d of Object.values(this.doors)) { d.a = damp(d.a, d.to, d.k, dt); d.o.rotation.y = d.a * 1.62; } }
}
