/** Chests of drawers, and the doors that want what is in one of them. The key is dealt, not hidden: it is never in the first drawer
 *  you try and always in one of the first few, whichever ones those are, so nobody has to empty the room. */
import * as THREE from 'three';
import { B, rand } from '../core/util.js';
const Z = [.655, .425, .195], OUT = .25;
/** What Wren says about the rest of them. */
export const FOUND = {
  dorm: ['Socks. Not one of them matches.', 'A spoon. Just the one spoon.', 'It’s full of hair. Combed hair. I’m shutting that.', 'A list of nice things to say to Tobias. It’s blank.', 'A rubber duck. I’m not asking.'],
  works: ['Screws, sorted by how sad they look.', 'A sandwich. It’s older than I am.', 'Somebody’s thumb. It’s wood, thank goodness.', 'An accident form. Under “cause” it just says “me.”', 'A mouse. He’s got a better bed than I have.'],
  cellar: ['Glass eyes. They’ve all rolled round to face me.', 'Baby teeth, with name tags on.', 'A note. “If you’re reading this, shut the drawer quietly.”', 'That’s my handwriting. I’ve never been down here.', 'A birthday card for it. Nobody signed.'],
};
export const LOCKS = {
  sackkey: { door: 'the shutter', line: 'Got it. It’s still warm. I don’t like that it’s warm.' }, storekey: { door: 'the stores', line: 'Got it. It says “STORES.”' }, shutkey: { door: 'the shutter', line: 'Got it. It says “SHUTTERS.”' }, fitkey: { door: 'the door', line: '“FITTING ROOM.” I don’t like that.' },
};
export class Drawers {
  constructor(g) {
    this.g = g; this.list = []; this.lib = {}; const m = g.assets.models.drawers; for (const o of [...m.children]) { o.traverse(q => { if (q.isMesh) { q.material = g.assets.mat.get(q.material.name, 'dyn'); q.castShadow = q.receiveShadow = true; } }); this.lib[o.name] = o; } g.factory.shared.doorkey = this.lib.doorkey;
  }
  /** spots: [x, y, yaw], where yaw 0 faces south. key: which key is in there, if there is one left to find. */
  place(spots, { kind = 'dorm', key = null, mints = 1 } = {}) {
    this.clear(); const { g } = this, w = this.w = g.world; this.kind = kind; this.key = key; this.opened = 0; this.due = 2 + Math.floor(rand(0, 3)); this.lines = [...FOUND[kind]].sort(() => Math.random() - .5); this.mints = mints;
    this.list = spots.map(([x, y, yaw], i) => {
      const o = new THREE.Group(), side = Math.abs(Math.sin(yaw)) > .5, f = [Math.sin(yaw), -Math.cos(yaw)]; o.add(this.lib.chest.clone()); o.position.copy(B(x, y)); o.rotation.y = yaw; w.root.add(o); const c = { o, box: w.phys.add([x, y, .43, side ? .44 : .66, side ? .66 : .44, .86, 0]) };
      Z.forEach((z, j) => { const d = this.lib.drawer.clone(); d.position.set(0, z, .20); o.add(d); const q = { d, open: 0, id: `dr-${i}-${j}`, at: [x + f[0] * .22, y + f[1] * .22, z], f }; g.inter.add(q.id, { pos: () => B(q.at[0] + f[0] * q.open * .12, q.at[1] + f[1] * q.open * .12, z), r: .15, reach: 1.75, text: () => q.item ? 'Take the key' : 'Open the drawer', when: () => !q.done && !g.hiding.active, on: () => q.item ? this.#take(q) : this.#open(q) }); }); return c;
    }); w.phys.rebuild(); return this;
  }
  clear() { for (const c of this.list) { c.o.removeFromParent(); this.w.phys.remove(c.box); } for (const id of [...this.g.inter.list.keys()]) if (id.startsWith('dr-') || id.startsWith('lock-')) this.g.inter.remove(id); this.list = []; }
  async #open(q) {
    const { g } = this, a = g.audio, at = B(...q.at); q.done = true; this.opened++; a.play('floorcreak', { vol: .4, rate: rand(1.5, 1.8), pos: at, ref: 2 }); a.play('woodfit', { vol: .5, rate: .7, pos: at, ref: 2, delay: .24 }); g.bus.emit('noise', { x: q.at[0], y: q.at[1], loud: .45 }); if (this.kind !== 'dorm') g.jumps.nape(); const mine = this.key && !g.pockets.count(this.key) && this.opened >= this.due;
    if (mine) { q.item = this.key; this.key = null; const k = this.lib.doorkey.clone(); k.scale.setScalar(1.9); k.rotation.set(-Math.PI / 2, 0, rand(-.6, .6)); k.position.set(.02, -.05, -.05); k.rotation.order = 'YXZ'; q.d.add(k); q.k = k; }
    await g.tween(.32, k => { q.open = k; q.d.position.z = .20 + OUT * (1 - (1 - k) ** 2); }); if (mine) { q.done = false; return; } if (this.mints > 0 && Math.random() < .3 && g.pockets.add('mint')) { this.mints--; return; }
    /* about half of them are only empty */ if (g.hud.talking || Math.random() < .35) return; const L = this.lines.pop(); if (!L) return; if (/duck/.test(L)) a.play('quack', { vol: .5, pos: at }); g.say(null, L);
  }
  #take(q) { const { g } = this; if (!g.pockets.add(q.item)) return; const id = q.item; q.k.removeFromParent(); q.item = null; q.done = true; g.say(null, LOCKS[id].line); g.bus.emit('gotkey', id); }
  /** A locked door. asked runs once, the first time somebody tries it without the key. */
  lock(id, key, { pos, r = .5, reach = 1.8, asked, open }) {
    const { g } = this; let tried = false; g.inter.add('lock-' + id, { pos: B(...pos), r, reach, text: () => g.pockets.count(key) ? `Unlock ${LOCKS[key].door}` : `Try ${LOCKS[key].door}`, on: async () => {
      const at = B(...pos); if (!g.pockets.count(key)) { g.audio.play('lock', { vol: .55, pos: at, ref: 2 }); if (!tried) { tried = true; asked?.(); g.hud.hint('Some doors need a key\nLook in the drawers'); g.timer(5, () => g.hud.hint('')); } return; }
      g.inter.remove('lock-' + id); g.pockets.remove(key); g.audio.play('lock', { vol: .7, rate: .85, pos: at, ref: 2 }); g.bus.emit('noise', { x: pos[0], y: pos[1], loud: .5 }); await g.wait(.45); open(); g.bus.emit('unlocked-door', id); } });
  }
}
