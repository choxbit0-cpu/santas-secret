/** What the player carries: six pockets, a folder of papers, and what each thing does when used. */
import * as THREE from 'three';
import { B, rand } from '../core/util.js';
import { PAPERS, RECORD } from './papers.js';
import { drawIcons } from './icons.js';
import { Bag } from '../ui/Bag.js';
export const ITEMS = {
  mint: { name: 'Peppermint', text: 'Settles your breathing. You can run further for a bit.', stack: 3, use: 'Eat it', model: ['mint', 5] },
  soldier: { name: 'Wind-up soldier', text: 'Set it down and walk away. It waits a moment, then starts marching. It’s loud.', stack: 2, use: 'Wind it and set it down', model: ['toy_soldier', 1.5] },
  key: { name: 'Cage key', text: 'Brass. The tag says RECORDS in very careful handwriting.', stack: 1, model: ['key', 5] },
  storekey: { name: 'Stores key', text: 'Iron, with a bit of red string. The tag says STORES.', stack: 1, model: ['doorkey', 4.4] },
  shutkey: { name: 'Shutter key', text: 'The tag says SHUTTERS. Somebody’s chewed the string.', stack: 1, model: ['doorkey', 4.4] },
  sackkey: { name: 'Bench room key', text: 'Warm. It’s been in somebody’s glove.', stack: 1, model: ['doorkey', 4.4] },
  fitkey: { name: 'Fitting room key', text: 'The tag says FITTING ROOM, and under that, “knock first.”', stack: 1, model: ['doorkey', 4.4] },
  gloves: { name: 'Pip’s gloves', text: 'Child sized. There’s chalk on the fingertips.', stack: 1, model: ['gloves', 2.6] },
  bigkey: { name: 'Winding key', text: 'Brass, and as long as my forearm. Nothing on the benches is big enough to need this.', stack: 1, model: ['bigkey', 2.6] },
  cord: { name: 'Second cord', text: 'Red cloth over copper, with a brass plug at each end. It was tucked up in bed like a doll.', stack: 1, model: ['cord', 3] },
  handle: { name: 'Winch handle', text: 'Iron. It’s so cold it ought to burn, but it doesn’t.', stack: 1, model: ['handle', 1.6] },
  bundle: { name: 'Red bundle', text: 'Two hands wrapped in red felt. An old man’s, with a chisel scar on the thumb. They’re still warm.', stack: 1, model: ['bundle', 2.4] },
  drum: { name: 'Toy drum', text: 'Stock. This goes on shelf C2.', stack: 1, model: ['toy_drum', 1.7] },
  bear: { name: 'Bear', text: 'Stock. This goes on shelf B5.', stack: 1, model: ['toy_bear', 1.7] },
};
export const SLOTS = 6;
export class Pockets {
  constructor(g) { this.g = g; RECORD.get = () => g.store.progress; this.slots = []; this.papers = []; this.decoys = []; this.bag = new Bag(g, this); this.enabled = false; }
  /** Icons are pictures of the real models, taken once at load. */
  prepare() { this.icons = drawIcons(this.g, ITEMS); }
  load(d) { this.slots = (d?.slots || []).map(s => ({ ...s })); this.papers = [...(d?.papers || [])]; this.clearDecoys(); this.#show(); }
  get data() { return { slots: this.slots.map(s => ({ ...s })), papers: [...this.papers] }; }
  count(id) { return this.slots.reduce((n, s) => n + (s.id === id ? s.n : 0), 0); }
  /** False when there is no room. */
  add(id, n = 1, quiet = false) { const I = ITEMS[id]; for (; n > 0; n--) { const s = this.slots.find(q => q.id === id && q.n < I.stack); if (s) s.n++; else if (this.slots.length < SLOTS) this.slots.push({ id, n: 1 }); else { this.g.hud.hint('Your pockets are full'); this.g.timer(2.5, () => this.g.hud.hint('')); return false; } } if (!quiet) this.g.audio.play('pickup', { vol: .7 }); this.#show(); return true; }
  remove(id) { const s = this.slots.findLast(q => q.id === id); if (!s) return false; if (--s.n < 1) this.slots.splice(this.slots.indexOf(s), 1); this.#show(); return true; }
  #show() { this.g.hud.pockets(this.enabled ? this.slots : [], this.icons, ITEMS); }
  enable(v) { this.enabled = v; this.#show(); }
  use(i) {
    const s = this.slots[i], g = this.g, p = g.player; if (!s || !p.enabled) return false; const id = s.id;
    if (id === 'mint') { this.remove(id); g.audio.play('crunch', { vol: .6 }); p.stam = 1; p.tired = false; p.mint = 18; return true; }
    if (id === 'soldier') { const [x, y] = g.world.phys.resolve(p.x - Math.sin(p.yaw) * .55, p.y + Math.cos(p.yaw) * .55, .12, true); this.remove(id); const o = g.world.make('toy_soldier', 1.5); o.position.copy(B(x, y)); o.rotation.y = p.yaw; g.world.root.add(o); this.decoys.push({ o, x, y, t: -2.2, k: 0 }); g.audio.play('ratchet', { vol: .5 }); return true; }
    g.say(null, ITEMS[id].text); return true;
  }
  clearDecoys() { for (const d of this.decoys) d.o.removeFromParent(); this.decoys = []; }
  /** Opens a paper, files it, and resolves when it is put away. */
  async read(id) { if (!this.papers.includes(id)) { this.papers.push(id); const P = this.g.store.progress; if (!P.papers?.includes(id)) this.g.store.note({ papers: [...(P.papers || []), id] }); } this.g.audio.play('paper', { vol: .7 }); await this.bag.read(PAPERS[id]); await this.g.jumps.paper(); }
  update(dt) {
    const g = this.g, i = g.input; if (this.enabled && g.player.enabled && !g.choosing && g.choseT !== g.t) { if (i.hit('Tab')) { this.bag.open(); return; } for (let k = 0; k < SLOTS; k++) if (i.hit('Digit' + (k + 1))) this.use(k); }
    for (const d of this.decoys) { d.t += dt; if (d.t < 0 || d.t > 9) continue; const k = Math.floor(d.t * 3.2); d.o.rotation.z = Math.sin(d.t * 20) * .09; const a = d.o.rotation.y, [x, y] = g.world.phys.resolve(d.x - Math.sin(a) * dt * .16, d.y + Math.cos(a) * dt * .16, .1, true); d.x = x; d.y = y; d.o.position.set(x, 0, -y); if (k !== d.k) { d.k = k; g.audio.play(k % 4 === 0 ? 'elfHammer' : 'ratchet', { vol: 1, rate: rand(.8, 1), pos: B(x, y, .1), ref: 2.4 }); if (k % 4 === 0) g.bus.emit('noise', { x, y, loud: 1.7, toy: true }); } }
  }
}
