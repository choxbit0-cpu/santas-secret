/** Co-workers. Activities: 'work' (hammering), 'idle', 'stare' (stops dead and watches). */
import * as THREE from 'three';
import { Rig } from './Rig.js';
import { clamp, damp, lerp, rand } from '../core/util.js';
/** Each: right arm forward, out, forearm, its turn, hand; the same for the left; shrug, head nod, turn and tilt. */
const SAY = [
  [-.30, .10, -1.00, .25, -.30, -.22, .08, -.90, .25, -.30, .04, -.04, 0, .06], // well, there it is
  [-.55, .04, -1.15, .10, -.15, 0, 0, -.12, 0, 0, 0, .05, -.10, -.05], // now listen
  [-.18, .24, -.85, .35, -.45, -.18, .24, -.85, .35, -.45, .16, -.03, 0, .16], // how should I know
  [-.42, -.10, -1.55, -.35, .10, 0, 0, -.10, 0, 0, .02, .08, .06, -.08], // me?
  [-.10, .02, -.30, 0, 0, -.10, .02, -.30, 0, 0, 0, .09, .16, .08], // between ourselves
  [-.80, .06, -.65, 0, -.20, 0, 0, -.15, 0, 0, .02, -.02, -.12, 0], // over there
]; const IDLE = [
  [-.36, -.12, -1.35, -.30, .10, -.36, -.12, -1.35, -.30, .10, .05, .14, 0, 0], // cold hands
  [-.05, .02, -.15, 0, 0, -.05, .02, -.15, 0, 0, 0, -.03, .55, .05], // who was that
  [-.05, .02, -.15, 0, 0, -.05, .02, -.15, 0, 0, 0, .02, -.60, -.05],
  [-.05, .10, -.20, 0, 0, -.05, .10, -.20, 0, 0, .14, -.16, 0, .12], // a stretch
  [-.30, -.04, -1.10, 0, .25, 0, 0, -.10, 0, 0, 0, .26, -.10, 0], // his nails
];
export class Elf extends Rig {
  constructor(assets, who, bus, hammer) { super(assets, { a: 'elf_' + who }, .36); this.who = who; this.bus = bus; this.act = 'work'; this.w = 1; this.ph = Math.random() * 6; this.blink = 2; this.lid = 0; this.rate = rand(4.3, 5.4); this.talk = 0; this.hit = 0; this.jaw = 0; this.brow = 0; this.dread = 0; this.open = who === 'taken' ? 0 : 1; if (hammer) { this.hammer = hammer; const h = this.bone('handR'); hammer.position.set(.0, -.052, .05); hammer.rotation.set(0, 0, 0); hammer.rotation.y = Math.PI / 2 + Math.PI; h.add(hammer); } }
  tick(dt) {
    if (!this.visible) return; this.w = damp(this.w, this.act === 'work' ? 1 : 0, 5, dt); if (this.act === 'work') { const p = this.ph; this.ph += dt * this.rate; if (Math.floor(p / 6.283 + .5) !== Math.floor(this.ph / 6.283 + .5) && Math.sin(this.ph * .137) > -.55) this.bus.emit('elfHit', this); } this.talk = Math.max(0, this.talk - dt); if (this.act === 'stare') this.lid = damp(this.lid, -.35, 4, dt); else { this.blink -= dt; if (this.blink < -.14) this.blink = Math.random() < .2 ? .12 : rand(1.6, 5); this.lid = this.blink < 0 ? this.open ? 1.45 : 1.25 : 0; }
    /* mouths follow the shape of speech: quick syllables, longer swells, and shut between words. dread: 0 at ease .. 1 seeing something */
    { const q = this.g_ = (this.g_ || 0) + dt, scared = this.act === 'stare' ? 1 : this.dread, syl = this.lips && this.talk > 0 ? this.lips() : Math.max(0, Math.sin(q * 19 + Math.sin(q * 5.3) * 2)) * (.55 + .45 * Math.sin(q * 3.1)) * (Math.sin(q * 2.3) > -.82 ? 1 : 0); this.jaw = damp(this.jaw, this.talk > 0 ? .05 + .27 * syl : .11 * scared, this.talk > 0 ? 26 : 4, dt); this.brow = damp(this.brow, Math.max(scared, this.talk > 0 ? .35 * Math.max(0, Math.sin(q * 1.9)) : 0) - (this.act === 'work' ? .45 : 0), 5, dt); }
    if (this.who === 'taken') { this.soft = .25; this.#wrong(dt); } else this.#manner(dt);
    this.update(dt, this.lastPose = (r, t) => this.who === 'taken' ? this.#taken(t) : this.pose(t));
  }
  /** Hands that say things. A new gesture every second or so of talk, and small private ones when there is nobody to talk to. */
  #manner(dt) {
    const busy = this.sit || this.point || this.grab || this.dash || this.act === 'stare' || this.w > .5, L = this.talk > 0 && this.act !== 'stare' ? SAY : busy ? null : IDLE, m = this.mv ??= { t: rand(1, 4), g: null, v: new Array(14).fill(0), l: 0, wt: 1, wk: 0 }; m.t -= dt;
    if (L !== m.L) { m.L = L; m.t = L === SAY ? .05 : rand(1.5, 5); m.g = null; } if (m.t <= 0) { const rest = L === IDLE && m.g; m.g = !L || rest ? null : L[Math.floor(Math.random() * L.length)]; m.flip = Math.random() < .4 && L === SAY; m.t = L === SAY ? rand(.9, 1.9) : rest || !L ? rand(3, 8) : rand(1.6, 3); }
    const one = this.w > .3 && L === SAY ? .45 : 1; for (let i = 0; i < 14; i++) m.v[i] = damp(m.v[i], (m.g?.[m.flip && i < 10 ? (i + 5) % 10 : i] ?? 0) * one, L === SAY ? 7.5 : 3.6, dt); m.l = damp(m.l, this.talk > 0 && this.lips ? this.lips() : 0, 18, dt);
    /* nobody stands on both feet for long */ m.wt -= dt; if (m.wt <= 0) { m.wt = rand(3, 8); m.to = m.to > 0 ? -1 : 1; } m.wk = damp(m.wk, busy ? 0 : m.to || 0, 1.8, dt);
  }
  #hands(t) {
    const m = this.mv; if (!m) return; const v = m.v, b = m.l; for (const [s, o] of [['R', 0], ['L', 5]]) { this.limb('arm', s, v[o] - .10 * b * Math.abs(v[o + 2]), 0, v[o + 1]); this.limb('fore', s, v[o + 2] - .16 * b * Math.abs(v[o + 2]), v[o + 3], 0); this.limb('hand', s, v[o + 4] + .10 * b); this.limb('clav', s, 0, 0, v[10]); }
    this.add('head', v[11] + .07 * b, v[12], v[13]).add('chest', .02 * b + v[11] * .15, v[12] * .25, 0).add('spine', 0, v[12] * .12, v[13] * .15);
    const k = m.wk; this.shift(.016 * k, -.006 * Math.abs(k), 0); this.add('hips', 0, .05 * k, .055 * k).add('spine', 0, -.03 * k, -.060 * k).add('chest', 0, 0, -.02 * k); for (const s of ['L', 'R']) { const off = Math.max(0, s === 'L' ? -k : k); this.limb('thigh', s, -.13 * off, .10 * off, -.055 * k * (s === 'L' ? 1 : -1)); this.limb('shin', s, .24 * off); this.limb('foot', s, -.11 * off); }
  }
  /** Nothing moves for a long time, and then something has moved. */
  #wrong(dt) {
    this.jk = (this.jk ?? 1) - dt; this.snapT = Math.max(0, (this.snapT || 0) - dt); if (this.jk <= 0) { this.jk = this.act === 'stare' ? rand(1.4, 4.5) : rand(.5, 2.6); this.snapT = .16; this.loll = (this.loll > 0 ? -1 : 1) * rand(.15, .95); this.hitch = rand(-1, 1); this.buzz = Math.random() < .3 ? rand(.25, .6) : 0; if (this.root.visible && Math.random() < .6) this.bus.emit('crick', this); }
    this.buzz = Math.max(0, (this.buzz || 0) - dt); this.smooth = this.snapT > 0 || this.buzz > 0 || this.grab || this.dash ? 55 : 3.5;
  }
  /** Held up by something other than muscle: hung from the shoulders, the head a dead weight, and the arms used as the tools they have become. */
  #taken(t) {
    const b = this.buzz > 0 ? 1 : 0, z = Math.sin(t * 91) * b, z2 = Math.sin(t * 67 + 1) * b, g = this.grab || 0, l = (this.loll ?? .4) * (1 - .6 * g), h = this.hitch || 0, d = this.dash ? 1 : 0, sit = this.sit ? 1 : 0;
    this.add('hips', .06 + .30 * d, 0, .05 * h).add('spine', .16 + .22 * g + .30 * d + .03 * z, .10 * h, -.05 * h).add('chest', .22 + .16 * g + .2 * d, -.10 * h, .06 * h + .04 * z).add('neck', .22 - .10 * g, 0, l * .45).add('head', -.42 - .25 * g - .55 * d + .16 * z, .22 * z2, l * .85 + .12 * z2);
    for (const s of ['L', 'R']) { const k = s === 'L' ? 1 : -1, w = Math.sin(t * (s === 'L' ? .9 : .73) + k); this.limb('clav', s, 0, 0, .12 + .14 * Math.max(0, h * k)); this.limb('arm', s, .10 * w + .10 - .3 * d, 0, .10 + .05 * Math.abs(h)); this.limb('fore', s, -.18 - .10 * Math.max(0, -h * k) + .05 * z, 0, 0); if (sit) { this.limb('thigh', s, -1.45, .1); this.limb('shin', s, 1.45); this.limb('arm', s, -.35); this.limb('fore', s, -.6); } else { this.limb('thigh', s, -.10 - .12 * Math.max(0, h * k), .10, .02); this.limb('shin', s, .20 + .24 * Math.max(0, h * k)); this.limb('foot', s, -.10); }
      if (g) { /* stabbing, one and then the other */ const q = Math.max(0, Math.sin(t * 17 + (s === 'L' ? 0 : Math.PI))); this.limb('arm', s, (-1.75 + .85 * q) * g, 0, (.30 - .22 * q) * g); this.limb('fore', s, (-.95 + .95 * q) * g); } }
    if (this.point) { const k = Math.abs(this.point), a = this.point > 0 ? 'R' : 'L'; this.limb('arm', a, -.15 * k, 0, 1.40 * k).limb('fore', a, .18 * k, 0, .1 * k); }
    if (d) this.walk(this.dash, 1.9, .28); this.shift(0, -.012 - .012 * Math.abs(h), 0);
  }
  /** sit, point (1 right arm out, -1 left) and rest are poses the story sets directly. */
  pose(t) {
    const w = this.w, i = 1 - w, br = Math.sin(t * 1.7), sw = Math.max(0, Math.sin(this.ph)) * (Math.sin(this.ph * .137) > -.55 ? 1 : .1), tk = 0, still = this.act === 'stare' ? 0 : 1;
    this.add('chest', -.02 * br * still + .10 * w).add('spine', .10 * w); this.limb('arm', 'R', -.55 * w - sw * .55 * w - .02, 0, -.26 + .02 * br * still); this.limb('fore', 'R', -1.05 * w - sw * .55 * w - .16 * i, 0, -.05); this.limb('hand', 'R', .15 * w - sw * .25); this.curl('R', .25 + .62 * w, .02);
    this.limb('arm', 'L', -.62 * w - .02 - Math.abs(tk) * .12, 0, -.26); this.limb('fore', 'L', -.95 * w - .16 * i - Math.abs(tk) * .35, .25 * w, -.10 * w); this.curl('L', .28 + .2 * w, .03); this.add('head', tk * .05 + (this.act === 'work' ? .30 * w * (1 - this.look.w) : 0), Math.sin(t * .6) * .05 * still, tk * .06 + Math.sin(t * .43) * .03 * still).add('neck', .1 * w * (1 - this.look.w)); this.shift(Math.sin(t * .7) * .006 * still, -.004, 0);
    if (this.sit) for (const s of ['L', 'R']) { this.limb('thigh', s, -1.45, .1); this.limb('shin', s, 1.45); this.limb('fore', s, -.9, .2); this.limb('arm', s, -.35); }
    if (this.point) { const k = Math.abs(this.point), a = this.point > 0 ? 'R' : 'L'; this.limb('arm', a, -.15 * k, 0, 1.45 * k).limb('fore', a, 0, 0, .2 * k); }
    this.#hands(t); /* reaching for you, and running at nothing */ if (this.grab) for (const s of ['L', 'R']) { this.limb('arm', s, -1.35 * this.grab, 0, .22); this.limb('fore', s, .1, 0, 0); this.curl(s, .35, .16); } if (this.dash) this.walk(this.dash, 1.7);
    for (const s of ['L', 'R']) { this.limb('thigh', s, 0, .12, .03); this.add('lid' + s, this.lid); if (this.open) this.add('brow' + s, -.085 * this.brow, 0, (s === 'L' ? -1 : 1) * .30 * this.brow); } if (this.open) this.add('jaw', this.jaw); this.add('hat1', .05 * sw * w, 0, .04 * Math.sin(t)).add('hat2', .10 * sw * w + .05 * Math.sin(t * 1.4) * still, 0, .06 * Math.sin(t * 1.1) * still);
  }
}
