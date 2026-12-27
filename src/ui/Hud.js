import { Lens } from './splatter.js';
import './ui.css';
const el = (c, h = '', p) => { const e = document.createElement('div'); e.className = c; e.innerHTML = h; p.append(e); return e; };
const NAMES = { santa: ['Santa', '#d8746a'], monster: ['Santa', '#d8746a'], whisper: ['Santa', '#a8605a'], marnie: ['Marnie', '#9cc28a'], tobias: ['Tobias', '#d0b070'], pip: ['Pip', '#8fb4d8'], wren: ['You', '#d8c8a0'], pa: ['Loudspeaker', '#d8746a'] };
export class Hud {
  constructor(store) { const u = this.root = document.getElementById('ui'); this.store = store; this.game = el('game off', '', u); const g = this.game; this.dotE = el('dot', '', g); this.pE = el('prompt off', '', g); this.oE = el('obj off', '<small>To do</small><s></s><p></p><i></i>', g); this.oT = this.oE.querySelector('p'); this.wE = el('star off', '<div><svg viewBox="0 0 32 32" width="46" height="46" shape-rendering="crispEdges"><path d="M16 1l4 10 11 1-8 7 3 11-10-6-10 6 3-11-8-7 11-1z" fill="#1a1206"/><path d="M16 5l3 8 8 1-6 5 2 8-7-4-7 4 2-8-6-5 8-1z" fill="#f0c24a"/><path d="M16 5l3 8 8 1-11 5z" fill="#ffe9a6"/></svg></div><b></b><span></span>', g); this.lE = el('teach off', '', g); this.sE = el('sub off', '', g); this.hE = el('hint', '', g); this.cE = el('cursor off', '', g); this.gaE = el('gauge off', '<span></span>', this.cE); this.tE = el('torch off', '<div><span></span></div><p>R to wind</p>', g); this.saveE = el('save off', 'Progress saved', g); this.kE = el('pock off', '', g); this.eE = el('noiseM', '<div><span></span></div><p>Noise</p>', g); this.cardE = el('card off', '', u); this.aE = el('award off', '', u); this.gE = el('glass off', '', g); this.nE = el('tally off', '', g); this.fE = el('fast off', '', u); this.lp = null; }
  show(v) { this.game.classList.toggle('off', !v); }
  prompt(t) { if (t === this.lp) return; this.lp = t; if (t) this.pE.innerHTML = `<b>E</b>${t}`; this.pE.classList.toggle('off', !t); }
  /** What to do now. The job before it is shown crossed off for a moment, so that you can tell you have done something. */
  objective(t) {
    const did = this.guide?.next(t), how = this.guide?.how || '', s = this.oE.querySelector('s'); if (t && t === this.objText && !this.oE.classList.contains('off')) return; this.objText = t; this.oE.classList.add('off'); clearTimeout(this.ot); clearTimeout(this.od); if (!t) return;
    this.ot = setTimeout(() => { this.oT.textContent = t; this.oE.querySelector('i').textContent = how; s.textContent = did || ''; this.oE.classList.toggle('did', !!did); this.oE.classList.remove('off', 'new'); void this.oE.offsetWidth; this.oE.classList.add('new'); this.od = setTimeout(() => this.oE.classList.remove('did'), 3200); }, 500);
  }
  /** The gold star: where across the picture (0 to 1 each way), how far, and which way it points when it is off the edge. */
  star(at, far, turn, dim) {
    const e = this.wE; e.classList.toggle('off', !at); if (!at) return; e.style.transform = `translate(${(at[0] * innerWidth).toFixed(1)}px,${(at[1] * innerHeight).toFixed(1)}px)`; const n = Math.max(1, Math.round(far)) + ' m'; if (n !== this.sn) { this.sn = n; e.lastChild.textContent = n; } e.classList.toggle('out', turn !== null); e.classList.toggle('dim', !!dim); if (turn !== null) e.children[1].style.transform = `rotate(${turn.toFixed(2)}rad)`;
  }
  /** One lesson: which keys, what for. */
  teach(o) { this.lE.classList.toggle('off', !o); if (o) this.lE.innerHTML = `<small>${o.n} of ${o.of}</small><div>${o.keys.map(k => `<b${k.length > 1 ? ' class="w"' : ''}>${k}</b>`).join('')}</div><h3>${o.t}</h3><p>${o.note || ''}</p>`; }
  get talking() { return !this.sE.classList.contains('off'); }
  sub(who, t) { if (!t || !this.store.settings.subtitles) { this.sE.classList.add('off'); return; } const n = NAMES[who]; this.sE.style.setProperty('--who', n?.[1] || ''); this.sE.innerHTML = (n ? `<i>${n[0]}</i>` : '') + (n ? '' : '<span style="color:var(--dim);font-style:italic">') + t + (n ? '' : '</span>'); this.sE.classList.remove('off'); }
  hint(t) { if (t === this.lh) return; this.lh = t; const [a, b] = (t || '').split('\n'); this.hE.innerHTML = t ? `<em>${a}</em>${b ? '\n' + b : ''}` : ''; }
  cursor(on, p, state = 'open', c = null) { this.cE.classList.toggle('off', !on); this.dotE.classList.toggle('off', on); this.game.classList.toggle('benching', on); if (p) { this.cE.style.left = (p.x * .5 + .5) * 100 + '%'; this.cE.style.top = (.5 - p.y * .5) * 100 + '%'; if (state !== this.cs) { this.cs = state; this.cE.className = 'cursor ' + state; } } this.gaE.classList.toggle('off', c === null); if (c !== null) this.gaE.firstChild.style.bottom = c * 100 + '%'; }
  torch(T) { this.tE.classList.toggle('off', !T.has); if (T.has) { this.tE.querySelector('span').style.width = T.charge * 100 + '%'; this.tE.classList.toggle('low', T.charge < .25); } }
  /** Row of carried things, each on its number key. */
  pockets(slots, icons, items) { this.kE.classList.toggle('off', !slots.length); this.kE.innerHTML = slots.map((s, i) => `<div><img alt="${items[s.id].name}" src="${icons?.[s.id] || ''}">${s.n > 1 ? `<i>${s.n}</i>` : ''}<u>${i + 1}</u></div>`).join('') + '<span>Tab</span>'; }
  /** Baubles in hand. Below zero there is nothing to throw them at. */
  glass(n, max = 4) { if (n === this.ng) return; this.ng = n; this.gE.classList.toggle('off', n < 0); if (n >= 0) this.gE.innerHTML = Array.from({ length: max }, (_, i) => `<i class="${i < n ? 'on' : ''}"></i>`).join('') + '<p>G to throw</p>'; }
  /** Bells in the Long Night. */
  tally(n, of) { this.nE.classList.toggle('off', n === null); if (n !== null) this.nE.innerHTML = `<b>${n}</b> of ${of}<small>bells</small>`; }
  /** All the noise you are making, 0 to 1. mic: whether your voice counts. */
  noise(v, mic) { const n = Math.min(14, Math.round(v * 14)); if (n !== this.nn) { this.nn = n; this.eE.firstChild.firstChild.style.clipPath = `inset(0 ${100 - n / 14 * 100}% 0 0)`; } if (mic !== this.nm) { this.nm = mic; this.eE.lastChild.textContent = mic ? 'Noise, and your voice' : 'Noise'; } }
  /** How nearly you have been seen: an eye that opens. Below zero nothing here has eyes. */
  eye(v) {
    const n = v < 0 ? -1 : Math.round(Math.min(1, v) * 8); if (n === this.ey) return; this.ey = n; if (!this.eyE) { if (n < 0) return; this.eyE = el('eyeM off', '<svg viewBox="0 0 48 28" width="54" height="32" shape-rendering="crispEdges"><path class="w"/><circle class="i" cx="24" cy="14" r="6"/><rect x="22" y="11" width="4" height="6" fill="#000"/><path class="l"/></svg>', this.game); } this.eyE.classList.toggle('off', n < 0); if (n < 0) return;
    const h = n * 1.5, up = `M3 14 Q24 ${14 - h * 1.9} 45 14`, down = `Q24 ${14 + h * 1.9} 3 14`; this.eyE.querySelector('.w').setAttribute('d', up + down); this.eyE.querySelector('.l').setAttribute('d', up + down); this.eyE.querySelector('.i').setAttribute('r', Math.min(6, h * .8)); this.eyE.querySelector('rect').style.opacity = n > 2 ? 1 : 0; this.eyE.classList.toggle('warm', n > 2 && n < 8); this.eyE.classList.toggle('hot', n >= 8);
  }
  /** 0 nothing to hurry, 1 it could be, 2 it is being. */
  fast(k) { if (k === this.fk) return; this.fk = k; this.fE.classList.toggle('off', !k); this.fE.classList.toggle('on', k === 2); if (k) this.fE.innerHTML = k === 2 ? 'Hurrying' : 'Hold <b>Space</b> to hurry'; }
  saved() { this.saveE.classList.remove('off'); clearTimeout(this.st); this.st = setTimeout(() => this.saveE.classList.add('off'), 1800); }
  /** A quiet notice that something has been earned. */
  award(name) { this.aE.innerHTML = `<small>Achievement</small>${name}`; this.aE.classList.remove('off'); clearTimeout(this.at); this.at = setTimeout(() => this.aE.classList.add('off'), 4600); }
  /** Spatter across the picture. Painted once, shown for a moment, never over the title or the menus. */
  /** Drawn while loading, so the moment it is needed costs nothing. */
  #lens() { if (this.lens) return; this.lens = new Lens(); this.game.prepend(this.lens.el); }
  /** The answers you could give, on their number keys, and how long there is to give one. */
  choices(opts) { if (!opts && !this.chE) return; this.chE ??= el('choose off', '', this.game); this.chE.classList.toggle('off', !opts); if (opts) this.chE.innerHTML = opts.map(([t], i) => `<p><b>${i + 1}</b>${t}</p>`).join('') + '<small>or say nothing</small><div><span></span></div>'; }
  choiceBar(k) { const b = this.chE?.querySelector('span'); if (b) b.style.width = Math.max(0, k) * 100 + '%'; }
  recall(t) { this.saveE.textContent = t; this.saved(); clearTimeout(this.rt); this.rt = setTimeout(() => { this.saveE.textContent = 'Progress saved'; }, 3200); }
  warm() { this.#lens(); }
  /** amount: .3 a few flecks, 1 everything. */
  blood(sec = 2.2, amount = 1) { this.#lens(); this.lens.hit(sec, amount); }
  card(h, p) { if (!h && !p) { this.cardE.classList.add('off'); return; } this.cardE.innerHTML = `${h ? `<h2>${h}</h2>` : ''}${[].concat(p || []).map(x => `<p>${x}</p>`).join('')}`; this.cardE.classList.remove('off'); }
}
