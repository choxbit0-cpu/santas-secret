/** Somebody is watching, and you are not altogether sure what you saw. Nothing here can touch you, and nothing here is ever explained:
 *  eyes that look back from behind things, a toy that is always in the next place, words that were something else a moment ago. */
import * as THREE from 'three';
import { B, rand, clamp, damp } from '../core/util.js';
import { HUNTERS } from './Baubles.js';
const PAIRS = 7, LIES = ['He’s standing behind you', 'Don’t look at it', 'You’ve done this before', 'You’re not Wren', 'Go back to sleep', 'Stop reading and turn round', 'There used to be four of you', 'It likes it when you hide'];
function iris() { const c = document.createElement('canvas'); c.width = 32; c.height = 16; const x = c.getContext('2d'); for (let j = 0; j < 16; j++) for (let i = 0; i < 32; i++) { const u = (i - 15.5) / 15, v = (j - 7.5) / 7, lid = 1 - u * u, r = Math.hypot(u * 2.1, v); if (Math.abs(v) > lid) continue; const p = r < .34 ? 0 : r < .9 ? 1 : .42; x.fillStyle = p ? `rgb(${255 * p},${205 * p},${120 * p})` : '#000'; x.fillRect(i, j, 1, 1); } const t = new THREE.CanvasTexture(c); t.magFilter = THREE.NearestFilter; t.minFilter = THREE.LinearFilter; return t; }
export class Watched {
  constructor(g) {
    this.g = g; this.k = 0; const map = iris(), geo = new THREE.PlaneGeometry(.085, .046); this.pool = Array.from({ length: PAIRS }, () => { const o = new THREE.Group(), m = new THREE.MeshBasicMaterial({ map, transparent: true, depthWrite: false, fog: false, blending: THREE.AdditiveBlending }); for (const s of [-1, 1]) { const q = new THREE.Mesh(geo, m); q.position.x = s * .075; q.rotation.z = s * .16; o.add(q); } o.visible = false; o.renderOrder = 5; g.r.scene.add(o); return { o, m, on: false }; }); this.begin();
  }
  begin() { for (const e of this.pool) { e.on = false; e.o.visible = false; } this.next = rand(3, 7); this.say = rand(18, 34); this.lie = rand(35, 70); this.shadow = rand(30, 60); this.#drop(); if (this.told) { clearTimeout(this.told); this.told = null; this.g.hud?.oE.classList.remove('lie'); } this.g.player.twist = 0; }
  #drop() { this.toy?.o.removeFromParent(); this.toy = null; }
  /** The bright rooms are left alone, and so is the open yard. */
  get dark() { const g = this.g, L = g.light.level; return g.state === 'play' && g.store.settings.dread > 0 && g.world !== g.areas.yard && (L.A || 0) + (L.B || 0) + (L.C || 0) < 1.1 && g.light.mood !== 'black' && g.player.enabled && !g.player.override; }
  #open() {
    const g = this.g, p = g.player, P = g.world.phys, e = this.pool.find(q => !q.on); if (!e) return; for (let k = 0; k < 40; k++) { const a = rand(0, 6.283), d = rand(4.5, 13), x = p.x + Math.cos(a) * d, y = p.y + Math.sin(a) * d, z = [.32, .95, 1.05, 1.9, 2.25][Math.random() * 5 | 0], v = B(x, y, z); if (P.near(x, y, .14) || !P.near(x, y, .55) || !P.sees(p.x, p.y, x, y, Math.min(z, 1))) continue; if (g.onScreen(v, .5) && d < 8) continue; Object.assign(e, { on: true, x, y, z, lit: 0, seen: 0, life: rand(14, 34), a: 0, want: 1, blink: rand(1, 4) }); e.o.position.copy(v); e.o.scale.setScalar(z > 1.5 ? 1.5 : 1); return; }
  }
  update(dt) {
    const { g } = this, p = g.player, on = this.dark, near = HUNTERS.some(([a]) => g[a].active && (g[a].dist?.() ?? 9) < 5), cam = g.r.camera.position; let seen = 0, n = 0;
    if (on && (this.next -= dt) <= 0) { const most = Math.min(PAIRS, 1 + Math.round(g.story.no * .9)); if (this.pool.filter(e => e.on).length < most) this.#open(); this.next = rand(2.5, 7); }
    for (const e of this.pool) {
      if (!e.on) continue; const v = e.o.position, d = Math.hypot(p.x - e.x, p.y - e.y), look = g.onScreen(v, .80); e.life -= dt; n++; if (look) { e.seen += dt; seen = Math.max(seen, 1 - d / 15); } const beam = p.torch.out > .3 && d < 10 && p.lag.dot(v.clone().sub(cam).normalize()) > .955; e.lit = beam ? e.lit + dt : 0;
      /* the light puts them out. Being stared at does not: another pair opens */ if (e.want && (!on || d < 2.6 || e.lit > .28 || e.life < 0)) { e.want = 0; if (e.lit > .28 && d < 7) g.audio.play('tap', { vol: .35, rate: 1.6, pos: v, ref: 1.6 }); } if (e.seen > 2.4 && !e.friend && on) { e.friend = 1; const f = this.pool.find(q => !q.on); if (f && !g.world.phys.near(e.x + .3, e.y + .2, .05)) { Object.assign(f, { on: true, x: e.x + .3, y: e.y + .2, z: e.z + rand(.18, .4), lit: 0, seen: 0, friend: 1, life: 9, a: 0, want: 1, blink: 2 }); f.o.position.copy(B(f.x, f.y, f.z)); f.o.scale.setScalar(1); } }
      e.a = damp(e.a, e.want, e.want ? 2.5 : 16, dt); if (!e.want && e.a < .03) { e.on = false; e.friend = 0; e.o.visible = false; continue; } e.blink -= dt; if (e.blink < -.12) e.blink = rand(2, 6); const lid = e.blink < 0 ? .08 : 1; e.o.visible = true; e.o.lookAt(cam); e.o.scale.setScalar((e.z > 1.5 ? 1.3 : 1) * (.9 + d * .075)); e.o.children.forEach(q => { q.scale.y = lid; }); e.m.color.setScalar(e.a * clamp(.35 + d * .06, 0, .95));
    }
    /* the feeling of it: the room leans, and what you can see closes in */ this.k = damp(this.k, on ? clamp(seen * .8 + n * .06 + g.fear * .25) : 0, seen ? .9 : .5, dt); const K = this.k * g.store.settings.dread * (g.store.settings.bob ? 1 : 0); p.twist = K * (.030 * Math.sin(g.t * .31) + .016 * Math.sin(g.t * .83 + 1));
    if (!on) return; const quiet = !g.hud.talking && !g.jumps.busy && !g.frights.busy && !p.rush;
    if (quiet && !near && (this.say -= dt) <= 0) { this.say = rand(16, 34); const a = p.yaw + (Math.random() < .5 ? 1 : -1) * rand(1.2, 2.2); for (let i = 0; i < 1 + (g.story.no > 2); i++) g.audio.play('whisper', { vol: .5, rate: rand(.8, 1.15), delay: i * .7, pos: B(p.x + Math.sin(a + i * 3) * .8, p.y + Math.cos(a + i * 3) * .8, 1.1), ref: 1 }); }
    if (quiet && (this.lie -= dt) <= 0) { this.lie = rand(50, 95); this.#lie(); } this.#follow(dt, quiet && !near);
  }
  /** What it says you are doing, for a moment, is not what you are doing. */
  #lie() { const h = this.g.hud, o = h.oE, was = h.objText; if (!was || o.classList.contains('off')) { this.lie = 6; return; } const T = h.oT; T.textContent = LIES[Math.random() * LIES.length | 0]; o.classList.add('lie'); this.g.audio.play('staticBurst', { vol: .16, rate: .6 }); this.told = setTimeout(() => { this.told = null; o.classList.remove('lie'); if (h.objText === was) T.textContent = was; }, 850); }
  /** One bear. You did not put it there. You did not put it there either. */
  #follow(dt, ok) {
    const g = this.g, p = g.player, T = this.toy; if (!T) { if (!ok || (this.shadow -= dt) > 0) return; const s = this.#spot(5.5) || this.#spot(4) || this.#spot(2.8); if (!s) { this.shadow = 3; return; } const o = g.areas.works.make('toy_bear', 1.75); g.world.root.add(o); this.toy = { o, n: 0, met: 0, away: 0, w: g.world }; this.#seat(s); return; }
    if (T.w !== g.world) { this.#drop(); this.shadow = rand(30, 60); return; } const v = T.o.position.clone(); v.y = .25; const see = g.onScreen(v, .62), d = Math.hypot(v.x - p.x, v.z + p.y); if (see && d < 9) { T.met += dt; T.away = 0; } else T.away += dt; if (T.met < .5 || T.away < 1.1 || !ok) { if (T.away > 60) { this.#drop(); this.shadow = rand(40, 80); } return; }
    if (++T.n > 3) { this.#drop(); this.shadow = rand(70, 130); g.audio.play('squeak', { vol: .8, rate: .6, pos: B(p.x + Math.sin(p.yaw) * .8, p.y - Math.cos(p.yaw) * .8, .8), ref: 1.2 }); g.wait(.9).then(() => { if (!g.hud.talking) g.audio.speak('Wren', 'whisper', B(p.x + Math.sin(p.yaw) * .6, p.y - Math.cos(p.yaw) * .6, 1.1)); }); return; }
    const s = this.#spot([0, 3.6, 2.4, 1.5][T.n]); if (!s) { T.n--; T.away = 0; return; } this.#seat(s); T.met = 0; g.audio.play('squeak', { vol: .4, rate: .75, pos: B(...s, .2), ref: 1.6 });
  }
  /** Somewhere you are not looking. */
  #spot(d) { const g = this.g, p = g.player, P = g.world.phys; for (let k = 0; k < 10; k++) { const a = p.yaw + (Math.random() < .5 ? 1 : -1) * rand(1.25, 2.7), x = p.x - Math.sin(a) * d, y = p.y + Math.cos(a) * d; if (!P.near(x, y, .22) && P.sees(p.x, p.y, x, y, .4)) return [x, y]; } return null; }
  #seat([x, y]) { const p = this.g.player, o = this.toy.o; o.position.copy(B(x, y, 0)); o.rotation.y = Math.atan2(p.x - x, y - p.y); }
}
