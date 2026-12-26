/** Co-workers. Activities: 'work' (hammering), 'idle', 'stare' (stops dead and watches). */
import * as THREE from 'three';
import { Rig } from './Rig.js';
import { clamp, damp, rand } from '../core/util.js';
export class Elf extends Rig {
  constructor(assets, who, bus, hammer) { super(assets, { a: 'elf_' + who }, .36); this.who = who; this.bus = bus; this.act = 'work'; this.w = 1; this.ph = Math.random() * 6; this.blink = 2; this.lid = 0; this.rate = rand(4.3, 5.4); this.talk = 0; this.hit = 0; this.jaw = 0; this.brow = 0; this.dread = 0; this.open = who === 'taken' ? 0 : 1; if (hammer) { this.hammer = hammer; const h = this.bone('handR'); hammer.position.set(.0, -.052, .05); hammer.rotation.set(0, 0, 0); hammer.rotation.y = Math.PI / 2 + Math.PI; h.add(hammer); } }
  tick(dt) {
    if (!this.visible) return; this.w = damp(this.w, this.act === 'work' ? 1 : 0, 5, dt); if (this.act === 'work') { const p = this.ph; this.ph += dt * this.rate; if (Math.floor(p / 6.283 + .5) !== Math.floor(this.ph / 6.283 + .5) && Math.sin(this.ph * .137) > -.55) this.bus.emit('elfHit', this); } this.talk = Math.max(0, this.talk - dt); if (this.act === 'stare') this.lid = damp(this.lid, -.35, 4, dt); else { this.blink -= dt; if (this.blink < -.14) this.blink = Math.random() < .2 ? .12 : rand(1.6, 5); this.lid = this.blink < 0 ? this.open ? 1.45 : 1.25 : 0; }
    /* mouths follow the shape of speech: quick syllables, longer swells, and shut between words. dread: 0 at ease .. 1 seeing something */
    { const q = this.g_ = (this.g_ || 0) + dt, scared = this.act === 'stare' ? 1 : this.dread, syl = this.lips && this.talk > 0 ? this.lips() : Math.max(0, Math.sin(q * 19 + Math.sin(q * 5.3) * 2)) * (.55 + .45 * Math.sin(q * 3.1)) * (Math.sin(q * 2.3) > -.82 ? 1 : 0); this.jaw = damp(this.jaw, this.talk > 0 ? .05 + .27 * syl : .11 * scared, this.talk > 0 ? 26 : 4, dt); this.brow = damp(this.brow, Math.max(scared, this.talk > 0 ? .35 * Math.max(0, Math.sin(q * 1.9)) : 0) - (this.act === 'work' ? .45 : 0), 5, dt); }
    this.update(dt, this.lastPose = (r, t) => this.pose(t));
  }
  /** sit, point (1 right arm out, -1 left) and rest are poses the story sets directly. */
  pose(t) {
    const w = this.w, i = 1 - w, br = Math.sin(t * 1.7), sw = Math.max(0, Math.sin(this.ph)) * (Math.sin(this.ph * .137) > -.55 ? 1 : .1), tk = this.talk > 0 ? Math.sin(t * 13) * .5 + Math.sin(t * 7.7) * .5 : 0, still = this.act === 'stare' ? 0 : 1;
    this.add('chest', -.02 * br * still + .10 * w).add('spine', .10 * w); this.limb('arm', 'R', -.55 * w - sw * .55 * w - .02, 0, -.26 + .02 * br * still); this.limb('fore', 'R', -1.05 * w - sw * .55 * w - .16 * i, 0, -.05); this.limb('hand', 'R', .15 * w - sw * .25); this.curl('R', .25 + .62 * w, .02);
    this.limb('arm', 'L', -.62 * w - .02 - Math.abs(tk) * .12, 0, -.26); this.limb('fore', 'L', -.95 * w - .16 * i - Math.abs(tk) * .35, .25 * w, -.10 * w); this.curl('L', .28 + .2 * w, .03); this.add('head', tk * .05 + (this.act === 'work' ? .30 * w * (1 - this.look.w) : 0), Math.sin(t * .6) * .05 * still, tk * .06 + Math.sin(t * .43) * .03 * still).add('neck', .1 * w * (1 - this.look.w)); this.shift(Math.sin(t * .7) * .006 * still, -.004, 0);
    if (this.sit) for (const s of ['L', 'R']) { this.limb('thigh', s, -1.45, .1); this.limb('shin', s, 1.45); this.limb('fore', s, -.9, .2); this.limb('arm', s, -.35); }
    if (this.point) { const k = Math.abs(this.point), a = this.point > 0 ? 'R' : 'L'; this.limb('arm', a, -.15 * k, 0, 1.45 * k).limb('fore', a, 0, 0, .2 * k); }
    /* reaching for you, and running at nothing */ if (this.grab) for (const s of ['L', 'R']) { this.limb('arm', s, -1.35 * this.grab, 0, .22); this.limb('fore', s, .1, 0, 0); this.curl(s, .35, .16); } if (this.dash) this.walk(this.dash, 1.7);
    for (const s of ['L', 'R']) { this.limb('thigh', s, 0, .12, .03); this.add('lid' + s, this.lid); if (this.open) this.add('brow' + s, -.085 * this.brow, 0, (s === 'L' ? -1 : 1) * .30 * this.brow); } if (this.open) this.add('jaw', this.jaw); this.add('hat1', .05 * sw * w, 0, .04 * Math.sin(t)).add('hat2', .10 * sw * w + .05 * Math.sin(t * 1.4) * still, 0, .06 * Math.sin(t * 1.1) * still);
  }
}
