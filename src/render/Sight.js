/** Draws what can be seen and nothing else. The graphics card is asked, box by box, whether anything of a block of the building or of a
 *  person would reach the screen; what is behind a wall is left out until it would. Whoever is out of sight also moves less often. */
import * as THREE from 'three';
const KEEP = 16, SKIN = .4, BIG = 1200 * 3, S = new THREE.Sphere(), M = new THREE.Matrix4();
const ROOM = 4, OUT = 1.4;
/* a copy of something out of sight is not itself out of sight */ const copy = THREE.Object3D.prototype.copy; THREE.Object3D.prototype.copy = function (s, deep) { copy.call(this, s, deep); this.layers.mask = 1; return this; };
const unit = new THREE.BoxGeometry(1, 1, 1), ghost = new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false, transparent: true, side: THREE.DoubleSide, fog: false, toneMapped: false });
export class Sight {
  constructor(g) { this.g = g; this.gl = g.r.gl.getContext(); this.on = true; this.n = 0; this.warm = 20; this.eye = new THREE.Vector3(1e3); this.fr = new THREE.Frustum(); this.sets = new Map(); this.root = new THREE.Group(); g.r.scene.add(this.root); this.folk = null; this.hidden = 0; }
  #item(o) {
    const b = new THREE.Mesh(unit, ghost), it = { box: new THREE.Box3(), b, last: this.n, q: null, open: false, sent: 0, ...o }; b.renderOrder = 1000; b.castShadow = b.receiveShadow = false; b.matrixAutoUpdate = false; b.frustumCulled = false; const gl = this.gl;
    b.onBeforeRender = (r, s, cam) => { if (cam !== this.g.r.camera || it.q || !this.ask) return; it.q = it.own ??= gl.createQuery(); it.sent = this.n; it.open = true; gl.beginQuery(gl.ANY_SAMPLES_PASSED_CONSERVATIVE, it.q); }; b.onAfterRender = () => { if (it.open) { it.open = false; gl.endQuery(gl.ANY_SAMPLES_PASSED_CONSERVATIVE); } }; this.root.add(b); return it;
  }
  #place(it) { const { min: a, max: c } = it.box; M.makeScale(c.x - a.x, c.y - a.y, c.z - a.z).setPosition((a.x + c.x) / 2, (a.y + c.y) / 2, (a.z + c.z) / 2); it.b.matrix.copy(M); it.b.matrixWorldNeedsUpdate = true; }
  /** The still, solid blocks of an area. */
  #area(w) {
    if (this.sets.has(w)) return this.sets.get(w); const L = []; w.root.updateWorldMatrix(true, true); w.root.traverse(m => { if (!m.isMesh || m.isInstancedMesh || m.isSkinnedMesh || !m.userData.still || m.material.transparent || (m.geometry.index?.count ?? 0) < BIG) return; const it = this.#item({ m }); if (!m.geometry.boundingBox) m.geometry.computeBoundingBox(); it.box.copy(m.geometry.boundingBox).applyMatrix4(m.matrixWorld).expandByScalar(SKIN); this.#place(it); L.push(it); }); this.sets.set(w, L); L.rooms = new Map(); L.small = []; this.#scan(w, L); return L;
  }
  /** Everything little goes by the piece of floor it stands on. Looked through again now and then, since things get put down and taken away. */
  #scan(w, L) {
    L.next = this.n + 90; const seen = L.known ??= new WeakSet(); for (const it of L) seen.add(it.m); L.small = L.small.filter(o => { let p = o.m; while (p && p !== w.root) p = p.parent; if (!p) o.m.layers.enable(0), seen.delete(o.m); return p; });
    w.root.traverse(m => { if (!m.isMesh || m.isInstancedMesh || m.isSkinnedMesh || !m.frustumCulled || seen.has(m)) return; const g = m.geometry; if (!g.boundingSphere) g.computeBoundingSphere(); const r = g.boundingSphere.radius * m.matrixWorld.getMaxScaleOnAxis(); if (!(r < OUT)) return; seen.add(m); L.small.push({ m, r, c: g.boundingSphere.center }); });
  }
  #little(L, at) {
    if (this.n > L.next) this.#scan(this.g.world, L); const px = innerHeight / (2 * Math.tan(this.g.r.camera.fov * Math.PI / 360)) * .5; for (const o of L.small) { const e = o.m.matrixWorld.elements, c = o.c, x = e[0] * c.x + e[4] * c.y + e[8] * c.z + e[12], y = e[1] * c.x + e[5] * c.y + e[9] * c.z + e[13], z = e[2] * c.x + e[6] * c.y + e[10] * c.z + e[14]; const k = Math.floor(x / ROOM) * 1000 + Math.floor(z / ROOM); let q = L.rooms.get(k); if (!q) { const X = Math.floor(x / ROOM) * ROOM, Z = Math.floor(z / ROOM) * ROOM; q = this.#item({ room: true }); q.box.min.set(X - OUT, -.3, Z - OUT); q.box.max.set(X + ROOM + OUT, 5, Z + ROOM + OUT); this.#place(q); L.rooms.set(k, q); } const D = Math.hypot(x - at.x, y - at.y, z - at.z), v = !this.on || this.warm > 0 || y > 5 || y < -.4 || (q.shown !== false && o.r / D * px > 1.5); if (v !== o.v) { o.v = v; v ? o.m.layers.enable(0) : o.m.layers.disable(0); } if (!v) this.hidden++; }
  }
  #people() { const { g } = this; return this.folk ??= [g.santa, g.nut, g.proto, g.old, ...Object.values(g.elves)].map(body => this.#item({ body, acc: 0 })); }
  /** Called instead of body.tick. */
  tick(body, dt) { const it = this.#people().find(q => q.body === body); if (!this.on || !it.gone) { if (it.acc) { dt += it.acc; it.acc = 0; } body.tick(dt); return; } it.acc += dt; if (it.acc >= .05) { body.tick(it.acc); it.acc = 0; } }
  /** Everything is drawn for a moment: after a cut, a jump, or when somebody appears out of nowhere. */
  open() { this.warm = 14; }
  update() {
    const { g, gl } = this, cam = g.r.camera; this.n++; cam.updateMatrixWorld(); this.fr.setFromProjectionMatrix(M.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); const at = S.center.setFromMatrixPosition(cam.matrixWorld); if (at.distanceTo(this.eye) > 1 || g.world !== this.w) this.open(); this.eye.copy(at); const old = this.w; this.w = g.world; if (old && old !== this.w) for (const it of this.sets.get(old) || []) { it.m.layers.enable(0); it.shown = true; it.b.visible = false; } if (old && old !== this.w && this.sets.has(old)) { const L = this.sets.get(old); for (const o of L.small) { o.m.layers.enable(0); o.v = true; } for (const q of L.rooms.values()) q.b.visible = false; }
    if (this.warm > 0) this.warm--; this.ask = this.on; this.hidden = 0; let i = 0; const L = this.#area(g.world); for (const it of L) this.#one(it, i++, at); for (const it of L.rooms.values()) this.#one(it, i++, at); this.#little(L, at); for (const it of this.#people()) {
      const b = it.body, p = b.root.position; if (!b.visible) { it.gone = true; it.b.visible = false; it.was = false; continue; } const y = p.y; if (!it.was || Math.hypot(p.x - it.x, p.z - it.z) > .6) it.last = this.n + 6; it.was = true; it.x = p.x; it.z = p.z; it.box.min.set(p.x - 1.5, y - .6, p.z - 1.5); it.box.max.set(p.x + 1.5, y + 3.3, p.z + 1.5); this.#place(it); this.#one(it, i++, at);
    }
  }
  #one(it, i, at) {
    const { gl } = this; if (it.q && !it.open) { if (gl.getQueryParameter(it.q, gl.QUERY_RESULT_AVAILABLE)) { if (gl.getQueryParameter(it.q, gl.QUERY_RESULT)) it.last = Math.max(it.last, this.n); it.q = null; } else if (this.n - it.sent > 6) it.last = Math.max(it.last, this.n); }
    const front = this.fr.intersectsBox(it.box); if (!front && !it.body) it.last = Math.max(it.last, this.n); if (this.warm || it.box.containsPoint(at)) it.last = Math.max(it.last, this.n); const show = !this.on || this.n - it.last < KEEP; it.b.visible = this.on && front && (this.n + i) % 4 === 0;
    if (it.room) { it.shown = show; return; } if (it.m) { if (show !== it.shown) { it.shown = show; show ? it.m.layers.enable(0) : it.m.layers.disable(0); } } else { const v = show && (front || !this.on || this.warm > 0); it.body.body && (it.body.body.visible = v); it.gone = !v; if (v) it.body.thin?.(it.body.root.position.distanceTo(at)); } if (!show) this.hidden++;
  }
}
