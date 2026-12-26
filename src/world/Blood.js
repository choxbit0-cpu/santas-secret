/** Blood laid down while the game runs: pools with spatter, and streaks where something was pulled along. */
import * as THREE from 'three';
import { B } from '../core/util.js';
let lift = 0;
const OLD = [.17, .022, .016], FRESH = [.36, .022, .016];
const mesh = (mat, pos, idx, c) => { const n = pos.length / 3, geo = new THREE.BufferGeometry(), t = new Float32Array(n * 4), no = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const k = .85 + .3 * Math.random(); t.set([...c.map(v => Math.sqrt(v * k)), 1], i * 4); no[i * 3 + 1] = 1; } geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(pos), 3)); geo.setAttribute('normal', new THREE.BufferAttribute(no, 3)); geo.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(n * 2), 2)); geo.setAttribute('_tint', new THREE.BufferAttribute(t, 4)); geo.setIndex(idx); const m = new THREE.Mesh(geo, mat.get('wet', 'dyn')); m.receiveShadow = true; return m; };
/** r: radius in metres. fresh: brighter. */
export function pool(world, x, y, r, { fresh = false, drops = 9, z = 0 } = {}) {
  const pos = [], idx = [], fan = (cx, cy, n, f) => { const b = pos.length / 3; pos.push(cx, 0, -cy); for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2, q = f(a); pos.push(cx + Math.cos(a) * q, 0, -(cy + Math.sin(a) * q)); idx.push(b, b + 1 + i, b + 1 + (i + 1) % n); } }, p = [1, 2, 3, 4].map(() => Math.random() * 6.3);
  fan(0, 0, 36, a => r * (1 + .17 * Math.sin(2 * a + p[0]) + .12 * Math.sin(3 * a + p[1]) + .09 * Math.sin(7 * a + p[2]) + .06 * Math.sin(12 * a + p[3]))); for (let k = 0; k < drops; k++) { const a = Math.random() * 6.3, d = r * (1.2 + Math.random()), s = r * (.03 + .1 * Math.random()); fan(Math.cos(a) * d, Math.sin(a) * d, 8, b => s * (1 + .7 * Math.cos(b - a) ** 2)); }
  const m = mesh(world.mat, pos, idx, fresh ? FRESH : OLD); m.position.copy(B(x, y, z + .007 + (lift = (lift + .0004) % .004))); world.root.add(m); return m;
}
export function streak(world, x0, y0, x1, y1, { w = .3, fresh = false } = {}) {
  const pos = [], idx = [], L = Math.hypot(x1 - x0, y1 - y0), ux = (x1 - x0) / L, uy = (y1 - y0) / L; for (let k = 0; k < L * 10; k++) { const t = Math.random() * L, l = .2 + Math.random() * .5, o = (Math.random() + Math.random() - 1) * w, h = .004 + Math.random() * .026, b = pos.length / 3; for (const [a, c] of [[-l / 2, 0], [0, -h], [l / 2, 0], [0, h]]) { const u = t + a, v = o + c; pos.push(ux * u - uy * v, 0, -(uy * u + ux * v)); } idx.push(b, b + 1, b + 2, b, b + 2, b + 3); }
  const m = mesh(world.mat, pos, idx, fresh ? FRESH : OLD); m.position.copy(B(x0, y0, .0065 + (lift = (lift + .0004) % .004))); world.root.add(m); return m;
}
