/** Blood soaked into models that already exist, and the wet parts nobody was meant to see. Runs once, at load. */
import * as THREE from 'three';
const N3 = (x, y, z) => Math.sin(x * 47 + 1.3) * Math.sin(y * 61 + .7) * Math.sin(z * 53 + 2.1) + .6 * Math.sin(x * 113 + y * 97) * Math.sin(z * 131 - y * 71);
/** at(x, y, z) gives 0..1 in the mesh's own rest pose; the edge is broken up so it reads as soaked in, not painted on. */
export function soak(root, at, { amount = .9, only = null, colour = [.19, .017, .014] } = {}) {
  root.traverse(m => { if (!m.isMesh || !m.geometry.attributes._tint) return; const n = m.material.name.split(':')[0]; if (/eye|glow|brass|^$/.test(n) || (only && !only.test(n))) return; const P = m.geometry.attributes.position, T = m.geometry.attributes._tint; for (let i = 0; i < P.count; i++) { const x = P.getX(i), y = P.getY(i), z = P.getZ(i), w = Math.min(1, Math.max(0, at(x, y, z) * 1.25 + .28 * N3(x, y, z) - .12)) * amount; if (T.getX(i) < .13 && T.getY(i) < .1) continue; /* holes stay holes */ if (w < .02 || at(x, y, z) < .02) continue; const k = .75 + .35 * N3(z, x, y); T.setXYZ(i, T.getX(i) * (1 - w) + colour[0] * k * w, T.getY(i) * (1 - w) + colour[1] * k * w, T.getZ(i) * (1 - w) + colour[2] * k * w); } T.needsUpdate = true; });
}
const ball = (x, y, z, cx, cy, cz, r) => Math.max(0, 1 - Math.hypot(x - cx, y - cy, z - cz) / r);
const tinted = (geo, mat, c) => { const n = geo.attributes.position.count, a = new Float32Array(n * 4); for (let i = 0; i < n; i++) { const k = .85 + .3 * Math.random(); a.set([Math.sqrt(c[0] * k), Math.sqrt(c[1] * k), Math.sqrt(c[2] * k), 1], i * 4); } geo.setAttribute('_tint', new THREE.BufferAttribute(a, 4)); const m = new THREE.Mesh(geo, mat); m.castShadow = false; m.receiveShadow = true; return m; };
/** Santa's other shape: hands to the wrist, the bottom of the mouth, and what has run out of it. */
export function bloodySanta(form) { soak(form.o, (x, y, z) => Math.max(Math.abs(x) > .40 ? Math.min(1, (.77 - y) / .20) : 0, z > .02 ? Math.max(.75 * ball(x, y, z, 0, 1.44, .22, .15), .9 * ball(x * 1.6, y * .5, z, 0, .5 * 1.24, .17, .16)) : 0), { amount: .93 }); }
/** The toymaker: where the beard came off, and where the hands did. */
export function bloodyOld(form) { soak(form.o, (x, y, z) => Math.max(z > 0 ? .8 * ball(x, y * .6, z, 0, .6 * 1.62, .10, .17) : 0, Math.abs(x) > .24 ? Math.min(1, (.90 - y) / .13) : 0), { amount: .85, colour: [.17, .02, .018] }); }
/** The Forgotten and the Prototype arrive bloody from Blender or need little; this only wets the Prototype's teeth. */
export function bloodyProto(p) { soak(p.head, (x, y, z) => z > .02 ? ball(x, y, z, 0, .06, .12, .10) : 0, { amount: .8, only: /paint|timber|teeth/ }); }
