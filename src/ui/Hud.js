import { splatter } from './splatter.js';
import './ui.css';
const el = (c, h = '', p) => { const e = document.createElement('div'); e.className = c; e.innerHTML = h; p.append(e); return e; };
const NAMES = { santa: ['Santa', '#d8746a'], monster: ['Santa', '#d8746a'], whisper: ['Santa', '#a8605a'], marnie: ['Marnie', '#9cc28a'], tobias: ['Tobias', '#d0b070'], pip: ['Pip', '#8fb4d8'], wren: ['You', '#d8c8a0'], pa: ['Loudspeaker', '#d8746a'] };
export class Hud {
  constructor(store) { const u = this.root = document.getElementById('ui'); this.store = store; this.game = el('game off', '', u); const g = this.game; this.dotE = el('dot', '', g); this.pE = el('prompt off', '', g); this.oE = el('obj off', '', g); this.sE = el('sub off', '', g); this.hE = el('hint', '', g); this.cE = el('cursor off', '', g); this.gaE = el('gauge off', '<span></span>', this.cE); this.tE = el('torch off', '<div><span></span></div><p style="margin:0">R to wind</p>', g); this.saveE = el('save off', 'Progress saved', g); this.kE = el('pock off', '', g); this.eE = el('noiseM', '<div><span></span></div><p>Noise</p>', g); this.cardE = el('card off', '', u); this.aE = el('award off', '', u); this.gE = el('glass off', '', g); this.nE = el('tally off', '', g); this.fE = el('fast off', '', u); this.lp = null; }
  show(v) { this.game.classList.toggle('off', !v); }
  prompt(t) { if (t === this.lp) return; this.lp = t; if (t) this.pE.innerHTML = `<b>E</b>${t}`; this.pE.classList.toggle('off', !t); }
  objective(t) { this.oE.classList.add('off'); clearTimeout(this.ot); if (t) this.ot = setTimeout(() => { this.oE.textContent = t; this.oE.classList.remove('off'); }, 500); this.objText = t; }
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
  /** 0 nothing to hurry, 1 it could be, 2 it is being. */
  fast(k) { if (k === this.fk) return; this.fk = k; this.fE.classList.toggle('off', !k); this.fE.classList.toggle('on', k === 2); if (k) this.fE.innerHTML = k === 2 ? 'Hurrying' : 'Hold <b>Space</b> to hurry'; }
  saved() { this.saveE.classList.remove('off'); clearTimeout(this.st); this.st = setTimeout(() => this.saveE.classList.add('off'), 1800); }
  /** A quiet notice that something has been earned. */
  award(name) { this.aE.innerHTML = `<small>Achievement</small>${name}`; this.aE.classList.remove('off'); clearTimeout(this.at); this.at = setTimeout(() => this.aE.classList.add('off'), 4600); }
  /** Spatter across the picture. Painted once, shown for a moment, never over the title or the menus. */
  /** Drawn while loading, so the moment it is needed costs nothing. */
  #lens() { if (this.bE) return; const c = this.bE = splatter(); c.className = 'blood off'; this.game.prepend(c); }
  warm() { this.#lens(); }
  blood(sec = 2.2) {
    this.#lens();
    this.bE.classList.remove('off'); clearTimeout(this.bt); this.bt = setTimeout(() => this.bE.classList.add('off'), sec * 1000);
  }
  card(h, p) { if (!h && !p) { this.cardE.classList.add('off'); return; } this.cardE.innerHTML = `${h ? `<h2>${h}</h2>` : ''}${[].concat(p || []).map(x => `<p>${x}</p>`).join('')}`; this.cardE.classList.remove('off'); }
}
