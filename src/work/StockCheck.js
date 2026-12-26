/** Stock taking: count real things on real shelves, write the number down, refill short lots from Returns. */
import { B, clamp, rand } from '../core/util.js';
export class StockCheck {
  constructor(g) { this.g = g; this.sets = {}; this.box = null; const e = this.e = document.createElement('div'); e.className = 'count off'; document.getElementById('ui').append(e); }
  reset() { for (const s of Object.values(this.sets)) s.forEach(o => o.removeFromParent()); this.sets = {}; this.close(); }
  /** Where item k of a bay stands: two rows of four, the back row half hidden behind the front. */
  spot(id, k, n = 8) { const [x, y, z, f] = this.g.areas.stores.L.bays[id], w = n > 6 ? .40 : .46, c = Math.ceil(n / 2), i = k % c, back = k >= c; return [x + (i - (c - 1) / 2) * w + (back ? .09 : 0), y + f * (back ? -.10 : .15), z + .002]; }
  fill(id, make, n, of = n) { this.sets[id] = []; for (let k = 0; k < n; k++) this.set(id, make, k, of); }
  set(id, make, k, of) { const f = this.g.areas.stores.L.bays[id][3], o = make(k), [x, y, z] = this.spot(id, k, of); this.g.areas.stores.put(o, x, y, z, (f < 0 ? 0 : Math.PI) + rand(-.16, .16)); this.sets[id].push(o); return o; }
  front(id, z = .16) { const [x, y, h, f] = this.g.areas.stores.L.bays[id]; return B(x, y + f * .2, h + z); }
  /** Dial overlay. Resolves with the number written, or null if the player steps away. */
  dial(name, book) { this.n = this.last ?? 0; this.name = name; this.book = book; this.active = true; this.#draw(); this.e.classList.remove('off'); this.g.player.canMove = false; return new Promise(r => { this.done = r; }); }
  close(v = null) { if (!this.active) { this.e.classList.add('off'); return; } this.active = false; this.e.classList.add('off'); this.g.player.canMove = true; const f = this.done; this.done = null; f?.(v); }
  #draw() { this.e.innerHTML = `<h4>${this.name}</h4><p>The book says ${this.book}</p><div><b>Q</b><strong>${this.n}</strong><b>E</b></div><p>Click to write it down. Walk away to look again.</p>`; }
  update() { if (!this.active) return; const i = this.g.input, d = (i.hit('KeyE') ? 1 : 0) - (i.hit('KeyQ') ? 1 : 0) - Math.sign(i.wheel); if (d) { this.n = clamp(this.n + d, 0, 20); this.g.audio.play('tick', { vol: .4 }); this.#draw(); } if (i.click || i.hit('Enter')) { this.g.audio.play('pencil', { vol: .6 }); this.close(this.n); } else if (i.hit('KeyS', 'KeyA', 'KeyD', 'ArrowDown')) this.close(null); }
}
