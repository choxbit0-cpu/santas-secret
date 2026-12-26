/** Glass baubles: the one thing an elf can throw. Breaking one makes a noise somewhere else; hitting something with one stops
 *  it for a moment, and then it knows where you are. They lie about wherever something is hunting, in different places each time. */
import * as THREE from 'three';
import { B, rand } from '../core/util.js';
export const HUNTERS = [['stalker', 'santa'], ['warden', 'santa'], ['tracker', 'santa'], ['hunter', 'santa'], ['sentry', 'nut'], ['clock', 'proto']];
const MAX = 4, LYING = 5, COOL = 4.5;
/** Glass that needs no lamp: the reflections are painted. */
function glass(hex, k = 1) {
  const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), g = x.createRadialGradient(24, 20, 2, 32, 32, 34), q = new THREE.Color(hex), s = v => `rgb(${q.r * v * 255 | 0},${q.g * v * 255 | 0},${q.b * v * 255 | 0})`; g.addColorStop(0, '#fff2dc'); g.addColorStop(.16, s(1.1)); g.addColorStop(.7, s(.32)); g.addColorStop(1, s(.8)); x.fillStyle = g; x.fillRect(0, 0, 64, 64); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return new THREE.MeshMatcapMaterial({ matcap: t, color: new THREE.Color(k, k, k) });
}
const glow = (() => { let t; return () => { if (t) return t; const c = document.createElement('canvas'); c.width = c.height = 32; const x = c.getContext('2d'), g = x.createRadialGradient(16, 16, 0, 16, 16, 16); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(.3, 'rgba(255,255,255,.25)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 32, 32); return t = new THREE.CanvasTexture(c); }; })();
/** A small shining thing on the floor, with a glint that comes and goes so that it can be found in the dark. */
export class Shiny {
  constructor(g, hex, r = .075) { this.g = g; this.o = new THREE.Group(); const m = new THREE.Mesh(Shiny.ball ??= new THREE.SphereGeometry(1, 14, 10), glass(hex, .75)), cap = new THREE.Mesh(Shiny.cap ??= new THREE.CylinderGeometry(.24, .28, .3, 8), glass('#d9b25a', .7)); m.scale.setScalar(r); cap.scale.setScalar(r); cap.position.y = r * 1.08; this.s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glow(), color: hex, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, fog: false })); this.s.position.y = r; this.o.add(m, cap, this.s); this.ph = rand(0, 6); this.r = r; this.o.visible = false; g.r.scene.add(this.o); }
  put(x, y) { this.x = x; this.y = y; this.o.position.copy(B(x, y, this.r)); this.o.visible = true; }
  hide() { this.o.visible = false; }
  tick(t) { const k = Math.max(0, Math.sin(t * 2.1 + this.ph)) ** 6; this.s.scale.setScalar(this.r * (2.2 + 5 * k)); this.s.material.opacity = .16 + .6 * k; }
}
/** A random spot the player can really walk to, or null when this try was not good enough. */
export function spot(g, others = [], near = 3, apart = 3.2) {
  const P = g.world.phys, G = P.G, p = g.player, x = G.x + rand(.5, G.w * G.c - .5), y = G.y + rand(.5, G.h * G.c - .5), d = Math.hypot(x - p.x, y - p.y); if (d < near || d > 17 || !P.free(x, y) || P.near(x, y, .26) || others.some(o => Math.hypot(o.x - x, o.y - y) < apart)) return null; const way = P.path(p.x, p.y, x, y); return way.length && Math.hypot(way.at(-1)[0] - x, way.at(-1)[1] - y) < .6 ? [x, y] : null;
}
export class Baubles {
  constructor(g) {
    this.g = g; this.n = 0; this.on = false; this.lying = Array.from({ length: LYING }, (_, i) => new Shiny(g, ['#c8281e', '#2c7a3c', '#c8902a'][i % 3])); this.air = []; this.bits = []; this.out = new Map(); this.cool = new Map(); this.spare = []; this.shard = new THREE.TetrahedronGeometry(.022); this.told = false;
    for (let i = 0; i < 36; i++) { const m = new THREE.Mesh(this.shard, glass(['#c8281e', '#c8902a'][i % 2], .7)); m.visible = false; g.r.scene.add(m); this.spare.push({ m, v: new THREE.Vector3(), t: 0 }); }
  }
  /** Called whenever a scene begins: nothing is carried over. */
  begin(n = 0) { this.n = n; this.on = false; this.world = null; this.out.clear(); this.cool.clear(); for (const b of this.lying) b.hide(); for (const a of this.air) a.s.o.removeFromParent(); this.air = []; for (const s of this.spare) s.m.visible = false; this.g.hud.glass(-1); }
  get hunted() { return HUNTERS.filter(([a]) => this.g[a].active); }
  /** True while something is stunned; the game then leaves it out of the frame. */
  held(ai) { return this.out.has(ai); }
  #deal(dt) {
    const g = this.g; if (this.world !== g.world) { this.world = g.world; this.n = Math.max(this.n, 2); this.due = 0; for (const b of this.lying) b.hide(); if (!this.told && !g.player.rush) { this.told = true; g.timer(9, () => g.hud.hint('G or right mouse throws a bauble\nThe noise draws them. A hit stops them for a moment')); g.timer(16, () => g.hud.hint('')); } }
    this.due -= dt; if (this.due > 0) return; const b = this.lying.find(q => !q.o.visible); if (!b) { this.due = 5; return; } const at = spot(g, this.lying.filter(q => q.o.visible)); if (at) { b.put(...at); this.due = this.lying.every(q => q.o.visible) ? 5 : g.t - (this.since ?? 0) < 4 ? 0 : 18; }
  }
  throw() {
    const g = this.g, p = g.player, s = this.spareBall ??= []; const c = g.r.camera, d = c.getWorldDirection(new THREE.Vector3()), r = new THREE.Vector3().crossVectors(d, c.up).normalize(), b = { s: s.pop() || new Shiny(g, '#c8281e'), p: c.position.clone().addScaledVector(r, .12).addScaledVector(d, .25), v: d.multiplyScalar(11.5).add(new THREE.Vector3(0, 1.5, 0)), t: 0 }; g.r.scene.add(b.s.o); b.s.o.visible = true; b.p.y -= .08; this.air.push(b); this.n--; g.audio.play('breathOut', { vol: .16, rate: 1.7 }); p.shake = Math.max(p.shake, .12);
  }
  #fly(a, dt) {
    const g = this.g, P = g.world.phys; for (let k = 0; k < 4; k++) {
      const h = dt / 4; a.v.y -= 9.8 * h; a.p.addScaledVector(a.v, h); a.t += h; const x = a.p.x, y = -a.p.z, z = a.p.y;
      for (const [ai, body] of this.hunted) { const b = g[body]; if (!b.visible || z > 2.3) continue; const [bx, by] = g[ai].xy; if (Math.hypot(bx - x, by - y) < .55) { this.#smash(a, g[ai], b); return true; } }
      if (z < .06 || a.t > 4 || P.near(x, y, .05, P.b.filter(b => b.z0 < z && b.z1 > z))) { this.#smash(a); return true; }
    } a.s.o.position.copy(a.p); a.s.o.rotation.x += dt * 14; return false;
  }
  #smash(a, ai, body) {
    const g = this.g, x = a.p.x, y = -a.p.z; a.s.o.visible = false; this.spareBall.push(a.s); g.audio.play('glass', { vol: 1, rate: rand(1.1, 1.35), pos: a.p.clone(), ref: 3.2 }); let n = 0; for (const s of this.spare) { if (s.t > 0 || n >= 12) continue; n++; s.t = 1.6; s.m.visible = true; s.m.position.copy(a.p); s.v.set(rand(-1.6, 1.6), rand(.4, 2.6), rand(-1.6, 1.6)).addScaledVector(a.v, -.06); }
    if (ai) this.stun(ai, body); g.bus.emit('noise', { x, y, loud: 1.9 });
  }
  /** Stops a hunter where it stands. It cannot be done twice in a row. */
  stun(ai, body, k = 1, kind = false) { const g = this.g; if (this.out.has(ai) || this.cool.has(ai) || !ai.active) return false; this.out.set(ai, { t: g.level.stun * k, body, twitch: body.twitch }); body.speed = 0; if ('turning' in body) body.turning = 0; if ('twitch' in body) body.twitch = 2.2; if ('shiver' in body) body.shiver = 1; g.audio.play(body === g.santa ? 'growl' : body === g.nut ? 'jaw' : 'protoCry', { vol: .9, rate: 1.2, pos: body.world('head'), ref: 3 }); if (!kind) g.bus.emit('stunned', ai); return true; }
  update(dt) {
    const g = this.g, i = g.input, p = g.player, live = this.hunted.length > 0; if (live && !this.on) this.since = g.t; this.on = live;
    for (const [ai, o] of [...this.out]) { o.t -= dt; o.body.speed = 0; if (o.t > 0 && ai.active) continue; this.out.delete(ai); this.cool.set(ai, COOL); if ('twitch' in o.body) o.body.twitch = o.twitch; if ('shiver' in o.body) o.body.shiver = 0; if (ai.active) ai.hear?.(p.x, p.y, 3); }
    for (const [ai, t] of [...this.cool]) if (t < dt) this.cool.delete(ai); else this.cool.set(ai, t - dt);
    if (live) { this.#deal(dt); for (const b of this.lying) { if (!b.o.visible) continue; b.tick(g.t); if (this.n < MAX && p.enabled && Math.hypot(b.x - p.x, b.y - p.y) < .62) { b.hide(); this.n++; g.audio.play('chime', { vol: .28, rate: 1.7 }); } } if ((i.hit('KeyG') || i.alt) && p.enabled && this.n > 0 && !g.hiding.active && !g.repair.active && !g.board.active) this.throw(); } else if (this.world) { for (const b of this.lying) b.hide(); this.world = null; }
    this.air = this.air.filter(a => !this.#fly(a, dt)); for (const s of this.spare) if (s.t > 0) { s.t -= dt; s.v.y -= 9.8 * dt; s.m.position.addScaledVector(s.v, dt); if (s.m.position.y < .02) { s.m.position.y = .02; s.v.set(s.v.x * .5, -s.v.y * .25, s.v.z * .5); } s.m.rotation.x += dt * s.v.x * 6; s.m.rotation.y += dt * 5; if (s.t <= 0) s.m.visible = false; } g.hud.glass(live && p.enabled ? this.n : -1, MAX);
  }
}
