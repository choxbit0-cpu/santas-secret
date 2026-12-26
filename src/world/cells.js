/** Cuts a room's big meshes into blocks, so that what is behind the player, or outside the torch, is never drawn. */
import * as THREE from 'three';
const CELL = 8, WORTH = 8000;
export function cells(root) {
  const list = []; root.traverse(m => { if (m.isMesh) m.userData.still = true; if (m.isMesh && !m.isSkinnedMesh && m.geometry.index?.count > WORTH * 3) list.push(m); });
  for (const m of list) {
    const g = m.geometry, I = g.index.array, P = g.attributes.position, box = {}; for (let i = 0; i < I.length; i += 3) { const a = I[i], b = I[i + 1], c = I[i + 2], x = (P.getX(a) + P.getX(b) + P.getX(c)) / 3, z = (P.getZ(a) + P.getZ(b) + P.getZ(c)) / 3; (box[Math.floor(x / CELL) + ',' + Math.floor(z / CELL)] ??= []).push(a, b, c); }
    const parts = Object.values(box); if (parts.length < 2) continue;
    for (const ix of parts) { const q = new THREE.BufferGeometry(), b = new THREE.Box3(), v = new THREE.Vector3(); for (const [k, a] of Object.entries(g.attributes)) q.setAttribute(k, a); q.setIndex(new THREE.BufferAttribute(new Uint32Array(ix), 1)); for (const i of ix) b.expandByPoint(v.fromBufferAttribute(P, i)); q.boundingBox = b; q.boundingSphere = b.getBoundingSphere(new THREE.Sphere()); const o = new THREE.Mesh(q, m.material); o.name = m.name; o.userData.still = true; m.parent.add(o); o.position.copy(m.position); o.quaternion.copy(m.quaternion); o.scale.copy(m.scale); }
    m.removeFromParent();
  }
}
