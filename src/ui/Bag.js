/** Pockets screen and paper reader. Keyboard, wheel and click only, so the mouse stays captured. */
const div = (c, p, h = '') => { const e = document.createElement('div'); e.className = c; e.innerHTML = h; p.append(e); return e; };
import { ITEMS, SLOTS } from '../items/Pockets.js';
import { PAPERS } from '../items/papers.js';
export class Bag {
  constructor(g, pockets) { this.g = g; this.p = pockets; const u = document.getElementById('ui'); this.e = div('bag off', u); this.r = div('reader off', u); this.sel = 0; }
  open() { this.g.state = 'bag'; this.mode = 'bag'; this.sel = Math.min(this.sel, SLOTS + this.p.papers.length - 1); this.g.audio.play('paper', { vol: .4, rate: 1.3 }); this.#draw(); this.e.classList.remove('off'); document.body.classList.add('bagging'); }
  read(P) { this.back = this.g.state === 'bag' ? 'bag' : 'play'; this.g.state = 'read'; this.mode = 'read'; this.paper = P.more ? { ...P, pages: [...P.pages, P.more] } : P; this.page = 0; this.#page(); this.r.classList.remove('off'); this.g.input.pressed.clear(); return new Promise(r => { this.done = r; }); }
  /** Closes everything at once, for restarts. */
  hide() { document.body.classList.remove('bagging'); this.e.classList.add('off'); this.r.classList.add('off'); this.mode = null; this.done = null; }
  #page() { const P = this.paper, last = this.page === P.pages.length - 1; this.r.innerHTML = `<div class="paper ${P.kind}">${P.pages[this.page]}</div><p><b>E</b>${last ? P.last || 'Put it away' : 'Turn the page'}</p>`; }
  #turn() { if (this.page < this.paper.pages.length - 1) { this.page++; this.g.audio.play('paper', { vol: .6 }); this.#page(); return; } this.r.classList.add('off'); this.g.audio.play('paper', { vol: .4, rate: .8 }); this.mode = this.back === 'bag' ? 'bag' : null; this.g.state = this.back; const f = this.done; this.done = null; f?.(); }
  close() { document.body.classList.remove('bagging'); this.e.classList.add('off'); this.mode = null; this.g.state = 'play'; }
  update() {
    const i = this.g.input; if (this.mode === 'read') { if (i.hit('KeyE', 'Space', 'Enter') || i.click) this.#turn(); return; } if (this.mode !== 'bag') return; if (i.hit('Tab', 'KeyQ')) { this.close(); return; }
    const n = SLOTS + this.p.papers.length, s = this.sel, P = s >= SLOTS; let t = s; if (i.hit('KeyD', 'ArrowRight')) t = P ? s : s % 3 === 2 ? (n > SLOTS ? SLOTS : s) : s + 1; if (i.hit('KeyA', 'ArrowLeft')) t = P ? 2 : s % 3 ? s - 1 : s; if (i.hit('KeyS', 'ArrowDown')) t = P ? Math.min(n - 1, s + 1) : s < 3 ? s + 3 : s; if (i.hit('KeyW', 'ArrowUp')) t = P ? Math.max(SLOTS, s - 1) : s > 2 ? s - 3 : s; if (i.wheel) t = Math.max(0, Math.min(n - 1, s + Math.sign(i.wheel)));
    if (t !== s) { this.sel = t; this.g.audio.play('tick', { vol: .25 }); this.#draw(); }
    if (i.hit('KeyE', 'Enter') || i.click) { if (this.sel >= SLOTS) this.p.read(this.p.papers[this.sel - SLOTS]); else if (ITEMS[this.p.slots[this.sel]?.id]?.use) { const k = this.sel; this.close(); this.p.use(k); } }
  }
  #draw() {
    const p = this.p, it = ITEMS[p.slots[this.sel]?.id], pp = PAPERS[p.papers[this.sel - SLOTS]]; const cells = Array.from({ length: SLOTS }, (_, k) => { const s = p.slots[k]; return `<div class="cell${k === this.sel ? ' on' : ''}">${s ? `<img alt="${ITEMS[s.id].name}" src="${p.icons[s.id]}">${s.n > 1 ? `<i>${s.n}</i>` : ''}` : ''}<u>${k + 1}</u></div>`; }).join('');
    this.e.innerHTML = `<section><h3>Pockets</h3><div class="cells">${cells}</div></section><section><h3>Papers</h3><ul>${p.papers.map((id, k) => `<li class="${k + SLOTS === this.sel ? 'on' : ''}">${PAPERS[id].title}</li>`).join('') || '<li class="none">Nothing yet</li>'}</ul></section><footer>${it ? `<h4>${it.name}</h4><p>${it.text}</p>${it.use ? `<p class="k"><b>E</b>${it.use}</p>` : ''}` : pp ? `<h4>${pp.title}</h4><p>${pp.by}</p><p class="k"><b>E</b>Read it</p>` : '<h4>&nbsp;</h4><p>An empty pocket.</p>'}<p class="k"><b>Tab</b>Close</p></footer>`;
  }
}
