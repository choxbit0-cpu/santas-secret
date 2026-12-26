/** Drives the six baked light groups, matching real lights for moving objects, bulbs and fog. */
import * as THREE from 'three';
import { B, damp, clamp } from '../core/util.js';
const GOLD = '#ffd9a6', KEYS = 'ABCDME';
/** Overall brightness of each light group, applied equally to the bake and to the real lights. */
const EXPOSE = { A: 2.35, B: 2.35, C: 2.35, D: 2.0, M: 5.4, E: 6.5 };
export const MOODS = {
  work: { A: 1, B: 1, C: 1, D: 1, M: .35, E: 0, fog: '#1a0f07', dens: .010, sat: 1.06, tint: [1.03, 1, .95], vig: .25, grain: .03 },
  uneasy: { A: .9, B: .95, C: .55, D: .8, M: .5, E: 0, fog: '#130d09', dens: .014, sat: .92, tint: [1, 1, .97], vig: .4, grain: .04 },
  dark: { A: 0, B: 0, C: 0, D: 0.02, M: 0.85, E: 0, fog: '#05080f', dens: .030, sat: .72, tint: [.90, .98, 1.12], vig: .75, grain: .075 },
  red: { A: 0, B: 0, C: 0, D: .02, M: .30, E: 1, fog: '#170303', dens: .034, sat: .95, tint: [1.08, .94, .92], vig: .5, grain: .07 },
  /** Shift 2 */
  dorm: { A: .8, B: .6, C: .5, D: 1.05, M: .55, E: 0, fog: '#150c06', dens: .012, sat: 1.04, tint: [1.03, 1, .95], vig: .35, grain: .035 },
  watch: { A: 0.1, B: 0.34, C: .12, D: 0.3, M: 0.5, E: 0, fog: '#0a0b0c', dens: 0.026, sat: .85, tint: [.98, 1, 1.03], vig: .6, grain: .055 },
  glare: { A: 1, B: 1.05, C: 1.1, D: .3, M: .5, E: 0, fog: '#120d08', dens: .012, sat: .95, tint: [1.02, 1, .96], vig: .35, grain: .045 },
  hunt: { A: 0, B: 0, C: 0, D: .05, M: 0.85, E: 0.95, fog: '#16050a', dens: .026, sat: .92, tint: [1.05, .96, .97], vig: .42, grain: .07 },
  /** Shift 3 */
  late: { A: .12, B: .55, C: .22, D: 1.0, M: .8, E: 0, fog: '#0f0a08', dens: .017, sat: .98, tint: [1.02, 1, .98], vig: .5, grain: .045 },
  lateStill: { A: 0, B: 0.13, C: 0, D: 0.42, M: 0.75, E: 0, fog: '#080809', dens: 0.03, sat: .82, tint: [.97, 1, 1.05], vig: .65, grain: .06 },
  works: { A: 0.55, B: 0.22, C: 0.08, D: 0.55, M: 0.55, E: 0, fog: '#0e0a07', dens: 0.026, sat: .92, tint: [1.02, 1, .97], vig: .45, grain: .05 },
  rounds: { A: 0, B: 0, C: 0, D: 0.3, M: 0.85, E: .10, fog: '#06080c', dens: 0.038, sat: .78, tint: [.94, .99, 1.08], vig: .6, grain: .07 },
  line: { A: .32, B: .55, C: 1.0, D: 1, M: .8, E: .75, fog: '#170a06', dens: .024, sat: .96, tint: [1.05, .98, .94], vig: .4, grain: .06 },
  /** Shift 4 */
  errand: { A: .9, B: 1, C: .8, D: 1, M: .5, E: 0, fog: '#1a0f08', dens: .012, sat: 1.0, tint: [1.03, 1, .95], vig: .32, grain: .035 },
  under: { A: 0, B: 0, C: 0, D: 0.42, M: 0.8, E: 0, fog: '#07080b', dens: 0.044, sat: .78, tint: [.96, .99, 1.05], vig: .65, grain: .07 },
  underA: { A: 0.5, B: 0, C: 0, D: 0.46, M: 0.8, E: 0, fog: '#0e0806', dens: 0.034, sat: .92, tint: [1.02, .99, .97], vig: .5, grain: .055 },
  underB: { A: 0, B: 0.56, C: 0, D: 0.42, M: 0.8, E: 0, fog: '#08090a', dens: 0.04, sat: .82, tint: [.98, 1, 1.02], vig: .6, grain: .065 },
  underC: { A: 0, B: 0, C: 0.6, D: 0.42, M: 0.8, E: 0, fog: '#0a0908', dens: 0.038, sat: .86, tint: [1, 1, 1], vig: .58, grain: .06 },
  run: { A: .22, B: .22, C: .22, D: .46, M: 2.1, E: .36, fog: '#0d070c', dens: .022, sat: .88, tint: [1.02, .98, 1.02], vig: .40, grain: .07 },
  loose: { A: .10, B: .22, C: .10, D: .9, M: 1.0, E: 1, fog: '#140405', dens: .026, sat: .95, tint: [1.06, .95, .94], vig: .45, grain: .065 },
  /** Shift 5 */
  eve: { A: 1, B: 1, C: .95, D: 1.25, M: .5, E: 0, fog: '#1e1108', dens: .010, sat: 1.08, tint: [1.04, 1, .94], vig: .28, grain: .03 },
  lock: { A: 0, B: 0, C: 0, D: .10, M: .70, E: .74, fog: '#1a0404', dens: .030, sat: .96, tint: [1.07, .95, .93], vig: .45, grain: .065 },
  lock2: { A: 0, B: 0, C: 0, D: .10, M: 0.62, E: 0.62, fog: '#160405', dens: .031, sat: .94, tint: [1.05, .96, .95], vig: .5, grain: .065 },
  lock3: { A: 0, B: 0, C: 0, D: .10, M: 0.72, E: 0.34, fog: '#100507', dens: .032, sat: .90, tint: [1.02, .97, .98], vig: .55, grain: .07 },
  den: { A: 0.45, B: 0.55, C: .10, D: 0.85, M: .55, E: 0, fog: '#0f0906', dens: 0.024, sat: .98, tint: [1.03, 1, .96], vig: .48, grain: .05 },
  denRed: { A: 0, B: 0.36, C: .16, D: 0.5, M: 0.65, E: .75, fog: '#140606', dens: .024, sat: .95, tint: [1.05, .97, .95], vig: .5, grain: .06 },
  dock: { A: 0.12, B: 0.26, C: 0.28, D: 0.42, M: 0.9, E: .55, fog: '#0b0a0e', dens: 0.03, sat: .88, tint: [1, .99, 1.02], vig: .5, grain: .06 },
  storm: { A: .50, B: .55, C: .50, D: .55, M: .30, E: .5, fog: '#3a4659', dens: .150, sat: .80, tint: [.97, 1, 1.05], vig: .5, grain: .06 },
  road: { A: .5, B: .5, C: .5, D: .5, M: .62, E: 0, fog: '#66728a', dens: .135, sat: .62, tint: [.98, 1, 1.03], vig: .35, grain: .05 },
  last: { A: 0, B: 0, C: 0, D: 0.36, M: 0.9, E: .62, fog: '#0f0508', dens: .026, sat: .9, tint: [1.02, .97, 1], vig: .5, grain: .07 },
  spent: { A: 0, B: 0, C: 0, D: .42, M: 2.5, E: 0, fog: '#070a12', dens: .026, sat: .74, tint: [.95, .99, 1.08], vig: .6, grain: .065 },
  dawn: { A: .30, B: .34, C: .30, D: .7, M: 3.1, E: 0, fog: '#5a616e', dens: .014, sat: .92, tint: [1.01, 1, 1], vig: .2, grain: .03 },
  /** Between Shifts 3 and 4 */
  home: { A: 1, B: 1, C: 0, D: 1.2, M: .35, E: 0, fog: '#1c1007', dens: .014, sat: 1.08, tint: [1.05, 1, .93], vig: .34, grain: .03 },
  homeKnock: { A: .30, B: .7, C: 1.5, D: .8, M: .5, E: 0, fog: '#0e0a08', dens: .024, sat: .95, tint: [1.02, 1, .98], vig: .5, grain: .05 },
  homeCold: { A: .07, B: 0.15, C: .12, D: .12, M: 1.1, E: 0, fog: '#07090d', dens: .050, sat: .72, tint: [.95, .99, 1.07], vig: .62, grain: .07 },
  homeRed: { A: 0, B: .16, C: 0, D: 0, M: .35, E: 1.0, fog: '#170303', dens: .070, sat: .95, tint: [1.08, .94, .92], vig: .55, grain: .07 },
  homeLast: { A: 0, B: 0.15, C: 0, D: 0.95, M: .55, E: 0, fog: '#0a0705', dens: .045, sat: .86, tint: [1.02, .99, .97], vig: .62, grain: .06 },
  black: { A: 0, B: 0, C: 0, D: 0, M: .10, E: 0, fog: '#000000', dens: .04, sat: .5, tint: [1, 1, 1], vig: 1, grain: .06 },
  menu: { A: 0, B: 0, C: .5, D: .55, M: 1.1, E: 0, fog: '#070a12', dens: .020, sat: .85, tint: [.97, .99, 1.07], vig: .7, grain: .05 },
};
export class Lighting {
  constructor(r, assets, world) {
    this.r = r; const s = r.scene; this.color = { A: new THREE.Color(GOLD), B: new THREE.Color(GOLD), C: new THREE.Color(GOLD), D: new THREE.Color('#ffae66'), M: new THREE.Color('#6f96e8'), E: new THREE.Color('#ff1a0c') };
    this.gain = { A: 1.05, B: 1.05, C: 1.05, D: .95, M: .62, E: 1.15 }; this.level = {}; this.mul = {}; this.flick = {}; for (const k of KEYS) { this.level[k] = 0; this.mul[k] = 1; } this.mood = 'black'; this.speed = 2; this.fog = new THREE.Color(); this.cur = { dens: .02, sat: 1, vig: .3, grain: .03, tint: [1, 1, 1] };
    // eight lights whichever area is loaded, so shaders never recompile on the way through a door
    this.pts = Array.from({ length: 8 }, () => { const l = new THREE.PointLight('#fff', 0, 10, 1.3); s.add(l); return l; }); this.use(world);
    this.hemi = new THREE.HemisphereLight('#ffffff', '#302018', 0); s.add(this.hemi); this.moon = new THREE.DirectionalLight('#7ea2ff', 0); this.moon.position.set(3, 7, -10); s.add(this.moon); this.t = 0;
  }
  /** Points everything at another area: its bake, its bulbs, its lamp positions. */
  use(world) { this.world = world; this.mat = world.mat; this.scale = world.L.scale; this.place(world); }
  place(world) { world.lamps.forEach(([k, x, y, z, i, d], n) => { const l = this.pts[n]; l.color.copy(this.color[k]); l.position.copy(B(x, y, z)); l.distance = d; l.userData = { k, i }; }); }
  /** Lights an area for a camera feed without disturbing the one the player is in. Call restore() afterwards. */
  lend(world, lv) { const v = k => (lv[k] || 0) * EXPOSE[k]; for (const [i, k] of [...KEYS].entries()) world.mat.banks[i].copy(this.color[k]).multiplyScalar(v(k) * this.gain[k] * world.L.scale[k] * Math.PI); this.place(world); for (const l of this.pts) l.intensity = v(l.userData.k) * l.userData.i; }
  restore() { this.place(this.world); for (const l of this.pts) l.intensity = this.mul[l.userData.k] * l.userData.i * EXPOSE[l.userData.k]; for (const [i, k] of [...KEYS].entries()) this.mat.banks[i].copy(this.color[k]).multiplyScalar(this.mul[k] * EXPOSE[k] * this.gain[k] * this.scale[k] * Math.PI); }
  set(mood, speed = 2) { this.mood = mood; this.speed = speed; return this; }
  snap(mood) { this.set(mood); const m = MOODS[mood]; for (const k of KEYS) this.level[k] = m[k]; Object.assign(this.cur, { dens: m.dens, sat: m.sat, vig: m.vig, grain: m.grain, tint: [...m.tint] }); this.fog.set(m.fog); this.flick = {}; for (const k of KEYS) this.mul[k] = 1; return this; }
  /** mode: 'buzz' uneven tube flicker, 'die' stutters then stays off, 'off' forced off, null clears */
  flicker(keys, mode, time = Infinity) { for (const k of keys) { if (mode) this.flick[k] = { mode, t: 0, time }; else delete this.flick[k]; } }
  update(dt, extra) {
    this.t += dt; const m = MOODS[this.mood], c = this.cur, sp = this.speed, amb = new THREE.Color(0, 0, 0), tmp = new THREE.Color(), safe = !this.r.flashes;
    for (const [i, k] of [...KEYS].entries()) {
      this.level[k] = damp(this.level[k], m[k], sp, dt); let f = 1; const q = this.flick[k];
      if (q) { q.t += dt; const n = Math.sin(this.t * 61 + i * 7) + Math.sin(this.t * 37.3) + Math.sin(this.t * 97.1 + i); if (q.mode === 'buzz') f = safe ? .8 + .1 * n / 3 : n > -.4 ? 1 : .18; else if (q.mode === 'die') f = q.t > .5 ? 0 : safe ? 1 - q.t * 2 : n > .3 ? .9 : .1; else f = 0; if (q.t > q.time) { delete this.flick[k]; } }
      if (k === 'D') f *= .93 + .05 * Math.sin(this.t * 9.1) + .03 * Math.sin(this.t * 23.7); if (k === 'E') f *= safe ? .8 : .62 + .38 * Math.sin(this.t * 3.4);
      const v0 = this.mul[k] = Math.max(0, this.level[k] * f), v = v0 * EXPOSE[k]; this.mat.banks[i].copy(this.color[k]).multiplyScalar(v * this.gain[k] * this.scale[k] * Math.PI);
      tmp.copy(this.color[k]).multiplyScalar(v * ({ A: .30, B: .30, C: .22, D: .12, M: .10, E: .14 })[k]); amb.add(tmp);
    }
    for (const l of this.pts) l.intensity = this.mul[l.userData.k] * l.userData.i * EXPOSE[l.userData.k]; this.hemi.color.copy(amb); this.hemi.groundColor.copy(amb).multiplyScalar(.45); this.hemi.intensity = 1.5; this.moon.intensity = this.mul.M * .22 * EXPOSE.M; this.mat.env.value.copy(amb).multiplyScalar(1.1);
    this.mat.outside.value.set('#6f92d8').multiplyScalar(.10 + .16 * this.mul.M); for (const k of 'ABCDM') this.world.bulbs[k]?.setScalar(1).multiply(this.color[k]).multiplyScalar(this.mul[k] * 9); this.world.bulbs.xmas?.setScalar(.12 + this.mul.D * 3.4); this.world.bulbs.ember?.set('#ff5a18').multiplyScalar(.25 + this.mul.D * 3); this.world.bulbs.beacon?.set('#ff1a0c').multiplyScalar(.03 + this.mul.E * 9); { const o = Math.max(this.mul.C, this.world.officeLit); this.world.bulbs.officeback?.set('#ffa04a').multiplyScalar(o * 2.2); this.world.bulbs.office?.set('#ffa04a').multiplyScalar(o * .5 + .01); }
    c.dens = damp(c.dens, m.dens, sp, dt); this.r.scene.fog.density = c.dens * (this.world.fogK ?? 1); this.fog.lerp(tmp.set(m.fog), 1 - Math.exp(-sp * dt)); this.r.scene.fog.color.copy(this.fog).multiplyScalar(this.world.fogL ?? 1); this.r.scene.background.copy(this.r.scene.fog.color);
    for (const k of ['sat', 'vig', 'grain']) c[k] = damp(c[k], m[k], sp, dt); for (let i = 0; i < 3; i++) c.tint[i] = damp(c.tint[i], m.tint[i], sp, dt); this.worn = Math.max(clamp((c.vig - .30) / .25), clamp(this.level.E * .9)) * .92; const u = this.r.u, fear = extra.fear || 0; const old = this.worn * (this.r.dread.u.uMurk.value > .01 ? 1 : 0), to = (a, b) => a + (b - a) * old; u.uSat.value = to(c.sat - fear * .25, 1); u.uVig.value = clamp(to(c.vig, .4) + fear * .10, 0, 1.6); u.uTint.value.set(to(c.tint[0], 1.05), to(c.tint[1], 1), to(c.tint[2], .88)); u.uWarp.value = damp(u.uWarp.value, fear * .22, 3, dt);
  }
}
