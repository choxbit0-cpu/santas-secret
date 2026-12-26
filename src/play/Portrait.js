/** "Our Founder", opposite your bench, and the staff slate by the clock. Neither ever changes while you are looking at it.
 *  The pictures are photographs of the real models, gone over with a small brush. */
import * as THREE from 'three';
import { B } from '../core/util.js';
const W = 208, H = 260, AT = B(-8, 8.95, 2.35), SLATE = B(-12.95, -1.35, 1.62);
/** [who, form, turned away, distance, what you think] */
const SITTERS = [
  ['santa', 'human', .75, 2.3, '“Our Founder.” He’s looking out of the window.'],
  ['santa', 'human', .02, 2.3, '“Our Founder.” I could have sworn he was looking the other way.'],
  ['santa', 'human', 0, 1.25, 'He wasn’t that close before.'],
  [null, '', 0, 0, 'There’s just the chair.'],
  ['taken', '', 0, 1.5, '“Our Founder.” It’s an elf now. Really nice gloves.'],
  ['santa', 'monster', 0, 1.5, 'The varnish has cracked. I hope that’s the varnish.'],
  ['you', '', 0, 1.35, 'It’s me. The paint’s still wet.'],
];
const NAMES = ['OSWIN', 'HALE', 'BRAM', 'ISOLDE', 'CORIN', 'PIP', 'TOBIAS', 'MARNIE'];
/** How many names are struck out, how many are rubbed away so that nobody can say there was one, and the last line. */
const SLATES = [[4, 0, 'New hands', 'Eight names. Four of them are crossed out, and there’s room at the bottom.'], [4, 1, 'WREN', 'There were eight names this morning. Now there are seven. Somebody’s wiped the gap with something wet.'], [1, 5, 'WREN', 'Only Tobias and Marnie aren’t crossed out. And me, at the bottom.'], [0, 6, 'WREN', 'Tobias. Marnie. Me. The rest’s been scrubbed clean.'], [0, 8, 'WREN', 'It just says Wren, with a tiny tick next to it.']];
export class Portrait {
  constructor(g) {
    this.g = g; this.now = this.want = -1; this.pics = []; this.sn = this.sw = -1; const o = this.o = new THREE.Group(), wood = new THREE.MeshStandardMaterial({ color: '#6b4a1c', roughness: .45, metalness: .35 }), bar = (w, h, x, y) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, .07), wood); m.position.set(x, y, .01); o.add(m); };
    this.c = document.createElement('canvas'); this.c.width = W; this.c.height = H; this.tex = new THREE.CanvasTexture(this.c); this.tex.colorSpace = THREE.SRGBColorSpace; this.mat = new THREE.MeshStandardMaterial({ map: this.tex, emissiveMap: this.tex, emissive: '#ffffff', emissiveIntensity: 0, roughness: .7 }); o.add(new THREE.Mesh(new THREE.PlaneGeometry(1.04, 1.3), this.mat)); bar(1.26, .12, 0, .69); bar(1.26, .12, 0, -.69); bar(.12, 1.4, .56, 0); bar(.12, 1.4, -.56, 0); o.position.copy(AT); o.scale.setScalar(1.15); g.factory.root.add(o);
    const s = this.s = document.createElement('canvas'); s.width = 256; s.height = 320; this.stex = new THREE.CanvasTexture(s); this.stex.colorSpace = THREE.SRGBColorSpace; this.smat = new THREE.MeshStandardMaterial({ map: this.stex, emissiveMap: this.stex, emissive: '#ffffff', emissiveIntensity: 0, roughness: .95 }); const q = new THREE.Mesh(new THREE.PlaneGeometry(.62, .78), this.smat), f = new THREE.Mesh(new THREE.BoxGeometry(.70, .86, .03), new THREE.MeshStandardMaterial({ color: '#4a3420', roughness: .8 })); q.position.set(SLATE.x + .02, SLATE.y, SLATE.z); f.position.copy(SLATE); q.rotation.y = f.rotation.y = Math.PI / 2; g.factory.root.add(q, f);
  }
  get chores() { return SITTERS.map((s, k) => () => { this.pics[k] ??= this.#paint(...s); }); }
  /** Both, for the start of a scene: no waiting for you to look away. */
  set(k, s = this.sw) { this.want = k; this.sw = s; this.#hang(); this.#chalk(); }
  offer() { const { g } = this; this.busy = false; g.player.fovAdd = 0; g.inter.add('founder', { pos: AT, r: .8, reach: 9, text: 'Look at the picture', when: () => g.player.y > 1.6 && g.player.x < -3 && !g.warden.active && !g.hunter.active, on: async () => { const p = g.player; if (this.busy || p.look) return; this.busy = true; p.look = { x: AT.x, y: -AT.z, z: AT.y - .1, k: 5 }; await g.tween(.7, k => { p.fovAdd = -40 * k; }); await g.say(null, SITTERS[this.now][4]); await g.tween(.5, k => { p.fovAdd = -40 * (1 - k); }); p.look = null; this.busy = false; } }); g.inter.add('slate', { pos: SLATE, r: .45, reach: 2.1, text: 'Read the slate', when: () => !g.warden.active, on: () => g.say(null, SLATES[this.sn][3]) }); }
  update() {
    const { g } = this; if (g.world !== g.factory) return; const L = g.light.level, lit = g.power ? Math.min(1, L.B ?? 1) : 0; this.mat.emissiveIntensity = .34 * lit; this.smat.emissiveIntensity = .3 * Math.min(1, g.power ? L.A ?? 1 : 0); if (this.want !== this.now && !g.onScreen(AT, .45)) this.#hang(); if (this.sw !== this.sn && !g.onScreen(SLATE, .4)) this.#chalk();
  }
  #hang() { if (this.want < 0 || this.want === this.now) return; const k = this.now = this.want, x = this.c.getContext('2d'); x.drawImage(this.pics[k] ??= this.#paint(...SITTERS[k]), 0, 0); this.tex.needsUpdate = true; }
  #chalk() {
    if (this.sw < 0 || this.sw === this.sn) return; const [cut, gone, last] = SLATES[this.sn = this.sw], x = this.s.getContext('2d'); x.fillStyle = '#1d2422'; x.fillRect(0, 0, 256, 320); for (let i = 0; i < 260; i++) { x.fillStyle = `rgba(200,205,195,${Math.random() * .035})`; x.fillRect(Math.random() * 256, Math.random() * 320, 26, 5); } x.fillStyle = '#c9cbbd'; x.font = '24px "Segoe Script","Bradley Hand",cursive'; x.fillText('On shift today', 26, 36); x.font = '21px "Segoe Script","Bradley Hand",cursive';
    const order = [5, 0, 1, 2, 3, 4, 6, 7], away = new Set(order.slice(0, gone)); let c = cut; NAMES.forEach((n, i) => { const y = 72 + i * 25; if (away.has(i)) { x.fillStyle = 'rgba(190,196,186,.10)'; x.fillRect(22, y - 17, 130, 20); x.fillStyle = '#c9cbbd'; return; } x.fillText(n, 28 + (i % 2) * 3, y); if (c > 0) { c--; x.fillRect(24, y - 8, 14 + n.length * 16, 3); } }); x.fillText(last, 28, 72 + 8 * 25 + 8); if (this.sn === 4) x.fillText('✓', 150, 280); this.stex.needsUpdate = true;
  }
  #paint(who, form, turn, dist) {
    const { g } = this, c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d'), bg = x.createRadialGradient(W * .5, H * .4, 10, W / 2, H / 2, H * .7); bg.addColorStop(0, '#4b3a22'); bg.addColorStop(1, '#120c07'); x.fillStyle = bg; x.fillRect(0, 0, W, H); x.fillStyle = '#2a130c'; x.fillRect(W * .2, H * .34, W * .6, H * .66); x.fillStyle = '#3d1c12'; x.fillRect(W * .25, H * .4, W * .5, H * .6); if (who) this.#sit(x, who, form, turn, dist);
    const src = x.getImageData(0, 0, W, H).data; for (let i = 0; i < 5200; i++) { const a = Math.random() * W, b = Math.random() * H, q = ((b | 0) * W + (a | 0)) * 4, j = (Math.random() - .5) * 16, r = -.6 + Math.sin(a * .03 + b * .02) * .9, l = 2 + Math.random() * 4; x.strokeStyle = `rgba(${src[q] * 1.04 + j + 6},${src[q + 1] * .95 + j + 3},${src[q + 2] * .78 + j},.75)`; x.lineWidth = 1 + Math.random() * 1.2; x.beginPath(); x.moveTo(a, b); x.lineTo(a + Math.cos(r) * l, b + Math.sin(r) * l); x.stroke(); }
    x.strokeStyle = 'rgba(8,5,3,.45)'; x.lineWidth = .6; for (let i = 0; i < (form === 'monster' ? 60 : 16); i++) { let a = Math.random() * W, b = Math.random() * H; x.beginPath(); x.moveTo(a, b); for (let k = 0; k < 6; k++) x.lineTo(a += (Math.random() - .5) * 14, b += (Math.random() - .3) * 12); x.stroke(); } const v = x.createRadialGradient(W / 2, H * .42, H * .25, W / 2, H / 2, H * .72); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(6,3,1,.85)'); x.fillStyle = v; x.fillRect(0, 0, W, H); return c;
  }
  /** Photographs one of the cast on its own, somewhere nobody will see. */
  #sit(x, who, form, turn, dist) {
    const { g } = this, gl = g.r.gl, r = who === 'santa' ? g.santa : g.elves[who], o = r.root, home = o.parent, was = { v: r.visible, f: r.form, p: o.position.clone(), q: o.rotation.clone(), k: r.look }, scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(34, W / H, .05, 12), rt = new THREE.WebGLRenderTarget(W, H, { samples: 4 }), envs = [g.assets.mat?.env?.value, g.areas.stores.mat.env.value].filter(Boolean), keep = envs.map(e => e.clone());
    scene.environment = g.r.scene.environment; envs.forEach(e => e.setRGB(1.1, 1, .85)); const k = new THREE.DirectionalLight('#ffdcae', 3); k.position.set(-1.4, 1.3, 1.2); scene.add(k); if (form) r.form = form; r.visible = true; o.position.set(0, 0, 0); o.rotation.set(0, turn, 0); r.look = { ...r.look, yaw: 0, pitch: 0, w: 0 }; scene.add(o); r.tick(1e-3); o.updateMatrixWorld(true); const h = r.world('head'); cam.position.set(h.x, h.y + .03, h.z + dist); cam.lookAt(h.x, h.y - .07 * dist, h.z); cam.updateMatrixWorld(true);
    const px = new Uint8Array(W * H * 4), tone = gl.toneMapping, clr = gl.getClearColor(new THREE.Color()), al = gl.getClearAlpha(); gl.setRenderTarget(rt); gl.setClearColor(0, 0); gl.clear(); gl.render(scene, cam); gl.readRenderTargetPixels(rt, 0, 0, W, H, px); gl.setRenderTarget(null); gl.setClearColor(clr, al); gl.toneMapping = tone; const t = document.createElement('canvas'); t.width = W; t.height = H; const d = new ImageData(W, H); for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const a = ((H - 1 - j) * W + i) * 4, b = (j * W + i) * 4; for (let n = 0; n < 3; n++) d.data[b + n] = 255 * Math.pow(px[a + n] / 255, 1 / 2.2); d.data[b + 3] = px[a + 3]; } t.getContext('2d').putImageData(d, 0, 0); x.drawImage(t, 0, 0);
    envs.forEach((e, i) => e.copy(keep[i])); rt.dispose(); r.look = was.k; if (form) r.form = was.f; r.visible = was.v; (home || g.r.scene).add(o); o.position.copy(was.p); o.rotation.copy(was.q);
  }
}
