/** Title, pause, and everything that hangs off them: difficulty, chapters, achievements, papers, settings, credits. */
import { LEVELS } from '../core/Difficulty.js';
import { AWARDS, AWARD_COUNT } from '../core/Awards.js';
import { SHIFTS, CHAPTERS, chapters } from '../story/chapters.js';
import { PHRASES } from '../audio/listen.js'; import { PAPERS, PAPER_COUNT } from '../items/papers.js'; import { clock, DAWN } from '../story/LongNight.js';
const el = (c, h, p) => { const e = document.createElement('div'); e.className = c; e.innerHTML = h; p.append(e); return e; };
const WAYS = { hands: 'Good Hands', road: 'The Road', midnight: 'Midnight', toymaker: 'The Toymaker', helper: 'A Good Memory' };
/** Which shift each paper is lying about in. */
const WHERE = { 2: ['rules', 'inspection', 'letter', 'procedure', 'watchlog', 'pipnote', 'drawing', 'ledger'], 3: ['wren', 'service', 'tally', 'slip'], 4: ['orders', 'history', 'boardnote', 'winding', 'diary', 'naughty', 'ward', 'first'], 5: ['unsent', 'application', 'annual', 'packing', 'sent', 'tracks'] };
export class Menu {
  constructor(game) {
    this.g = game; const ui = document.getElementById('ui'); this.e = el('menu off', '', ui); this.load = el('load', '<p>Lighting the lamps</p><div><span></span></div>', ui);
    this.e.addEventListener('keydown', e => this.#key(e));
  }
  progress(f) { this.load.querySelector('span').style.width = f * 100 + '%'; if (f >= 1) this.load.querySelector('p').textContent = 'Winding the toys'; }
  /** The title page, before there is anything behind it. */
  early() { this.load.classList.add('thin'); this.title(); }
  /** Somebody could not wait. */
  waiting() { this.hide(); this.load.classList.remove('thin'); }
  loaded() { this.load.classList.add('off'); }
  failed(m) { this.load.classList.remove('thin', 'off'); this.load.querySelector('p').textContent = m; }
  hide() { this.g.mic.study = null; this.g.hud.cardE.style.visibility = ''; this.e.classList.add('off'); this.page = null; }
  get open() { return !this.e.classList.contains('off'); }
  /** Arrow keys walk the buttons, Escape goes back a page. */
  #key(e) {
    const t = document.activeElement; if (e.code === 'Escape' && this.back) { e.stopPropagation(); this.#tick(); this.back(); return; } const d = { ArrowDown: 1, ArrowUp: -1 }[e.code]; if (!d || /SELECT/.test(t?.tagName)) return; e.preventDefault(); const L = [...this.e.querySelectorAll('button:not(:disabled),input,select')], i = L.indexOf(t); L[(i + d + L.length) % L.length]?.focus();
  }
  #tick() { if (this.g.audio.ready) this.g.audio.play('tick', { vol: .25 }); }
  /** map: button id -> action. back: where Escape leads, if anywhere. */
  #render(page, html, map, { wide = false, back = null, focus = 'button:not(:disabled)' } = {}) {
    this.page = page; this.back = back; this.g.mic.study = null; this.g.hud.cardE.style.visibility = 'hidden'; this.e.innerHTML = html + (back ? '<button id="b" class="back">Back</button>' : ''); this.e.classList.toggle('wide', wide); this.e.classList.remove('off'); this.e.scrollTop = 0;
    for (const [id, f] of Object.entries({ ...map, ...(back ? { b: back } : {}) })) { const b = this.e.querySelector('#' + id); if (b) b.onclick = () => { this.#tick(); f(); }; } this.e.querySelector(focus)?.focus({ preventScroll: true });
  }
  #place(s) { const no = s.shift || 1, c = CHAPTERS[no]?.find(q => q[0] === s.id); return `Shift ${no}${c ? ', ' + c[1] : ''}`; }

  title() {
    const { store } = this.g, s = store.save, P = store.progress, any = P.open > 1 || Object.keys(store.marks).length; this.#render('title', `<h1>Santa's<span>Secret</span></h1><p class="tag">A position has opened at the North Pole. Small hands preferred.</p>${s ? `<button id="c">Continue<small>${this.#place(s)}</small></button>` : ''}<button id="n">New game</button><button id="m">The Long Night<small>${this.#night(P.night)}</small></button>${any ? '<button id="p">Chapters</button>' : ''}<button id="a">Achievements and papers</button><button id="s">Settings</button><button id="k">Controls</button><button id="r">Credits</button><p class="foot">Best with headphones, in the dark. Contains flashing lights, blood and sudden sounds. Flashing lights and loudness can be reduced in Settings.</p>`, { c: () => this.listen(() => this.g.play(s.id, s.shift || 1)), n: () => this.start(), m: () => this.listen(() => this.g.play('start', 6)), p: () => this.shifts(), a: () => this.awards(), s: () => this.settings(() => this.title()), k: () => this.controls(() => this.title()), r: () => this.credits() });
  }
  #night(b) { return !b?.runs ? 'Survival, different every time' : b.wins ? `Survived ${b.wins === 1 ? 'once' : b.wins + ' times'}, quickest ${clock(b.time)}` : `Furthest, ${b.n} of ${DAWN} bells`; }
  start() {
    const { store } = this.g, s = store.save; this.#render('sub', `<h2>New game</h2><div class="levels">${LEVELS.map((l, i) => `<button id="l${i}" class="${i === store.level ? 'on' : ''}">${l.name}<small>${l.kind}</small><p>${l.says}</p></button>`).join('')}</div><p class="foot">You can change this at any time in Settings.${s ? ` Your saved place, ${this.#place(s)}, will be replaced at the first checkpoint.` : ''}</p>`, Object.fromEntries(LEVELS.map((l, i) => ['l' + i, () => { store.set('level', l.id); this.listen(() => this.g.play('start', 1)); }])), { back: () => this.title(), focus: '.levels .on' });
  }

  shifts(no) {
    const { store } = this.g, P = store.progress, s = store.save; no ??= Math.min(P.open, s?.shift || P.open); const L = chapters(store, no), E = P.ends || [], map = {}; SHIFTS.forEach((_, i) => { map['z' + (i + 1)] = () => this.shifts(i + 1); }); L.forEach((c, i) => { map['q' + i] = () => this.#replay(no, c); });
    this.#render('sub', `<h2>Chapters</h2><div class="split"><nav>${SHIFTS.map((n, i) => `<button id="z${i + 1}" class="${i + 1 === no ? 'on' : ''}" ${i + 1 > P.open ? 'disabled' : ''}>${i + 1}. ${i + 1 > P.open ? 'Not reached yet' : n}</button>`).join('')}</nav><section>${L.map((c, i) => `<button id="q${i}" ${c.open ? '' : 'disabled'}>${c.open ? c.name : 'Not reached yet'}${s?.shift === no && s.id === c.id ? '<small>You are here</small>' : ''}</button>`).join('')}</section></div><p class="foot">Playing on ${LEVELS[store.level].name}. ${E.length ? `Ways out found, ${E.length} of 5: ${E.map(k => WAYS[k]).join(', ')}.` : 'Playing a chapter carries on from there to the end of the shift.'}</p>`, map, { wide: true, back: () => this.title(), focus: '#z' + no });
  }
  /** A chapter becomes the saved game, so ask before losing a different one. */
  #replay(no, c) {
    const { store } = this.g, s = store.save, go = () => { this.listen(() => { if (c.id !== 'start') store.recall(no, c.id, c.data); this.g.play(c.id, no); }); }; if (!s || (s.shift === no && s.id === c.id) || (s.id === 'start' && s.shift === no)) { go(); return; }
    this.#render('sub', `<h2>${c.name}</h2><p class="tag">You have a game saved at ${this.#place(s)}. Playing this chapter replaces it.</p><button id="y">Play ${c.name}</button>`, { y: go }, { back: () => this.shifts(no) });
  }

  #tabs(on) { const P = this.g.store.progress; return `<div class="tabs"><button id="t1" class="${on === 1 ? 'on' : ''}">Achievements<small>${(P.awards || []).length} of ${AWARD_COUNT}</small></button><button id="t2" class="${on === 2 ? 'on' : ''}">Papers<small>${P.papers.length} of ${PAPER_COUNT}</small></button></div>`; }
  awards() {
    const has = this.g.store.progress.awards || []; this.#render('sub', `${this.#tabs(1)}<div class="awards">${Object.entries(AWARDS).map(([id, a]) => { const got = has.includes(id); return `<div class="${got ? 'got' : ''}"><h4>${got || !a.veil ? a.name : 'Hidden'}</h4><p>${got || !a.veil ? a.how : 'You will know it when it happens.'}</p></div>`; }).join('')}</div>`, { t2: () => this.papers() }, { wide: true, back: () => this.title(), focus: '#t1' });
  }
  papers(id, page = 0) {
    const has = this.g.store.progress.papers; if (!has.includes(id)) id = null; const P = PAPERS[id], pages = P ? [...P.pages, ...(P.more ? [P.more] : [])] : [], map = { t1: () => this.awards(), pn: () => this.papers(id, page + 1), pp: () => this.papers(id, page - 1) }; for (const k of has) map['f-' + k] = () => this.papers(k);
    this.#render('sub', `${this.#tabs(2)}<div class="split file"><nav>${Object.entries(WHERE).map(([n, L]) => `<h4>Shift ${n}<small>${L.filter(k => has.includes(k)).length} of ${L.length}</small></h4>${L.map(k => has.includes(k) ? `<button id="f-${k}" class="${k === id ? 'on' : ''}">${PAPERS[k].title}</button>` : '<p>Not found</p>').join('')}`).join('')}</nav><section>${P ? `<div class="paper ${P.kind}">${pages[page]}</div><p class="turn">${page ? '<button id="pp">Last page</button>' : ''}${page < pages.length - 1 ? '<button id="pn">Next page</button>' : ''}</p>` : `<p class="tag">${has.length ? 'Choose a paper to read it again.' : 'Papers you find are kept here.'}</p>`}</section></div>`, map, { wide: true, back: () => this.title(), focus: page < pages.length - 1 && P ? '#pn' : id ? '#f-' + id : '#t2' }); if (P) this.e.querySelector('#f-' + id)?.scrollIntoView({ block: 'nearest' });
  }
  credits() {
    const E = this.g.store.progress.ends || [], R = [['Bench One', 'Tobias'], ['Bench Two', 'Pip'], ['Bench Three', 'Marnie'], ['Bench Four', 'Wren, played by you'], ['Bench Five', E.length ? 'There is no Bench Five' : ''], ['Management', 'S. C.'], ['The toymaker', E.includes('toymaker') ? 'S. Claus, 1893' : '']].filter(r => r[1]);
    this.#render('sub', `<h1 class="small">Santa's<span>Secret</span></h1><div class="keys">${R.map(([a, b]) => `<div>${a}</div><span>${b}</span>`).join('')}</div><p class="tag">Story, models, voices, sounds and code were made for this game. The models were built in Blender. It runs on three.js and postprocessing. The carols are traditional.</p>${E.length ? `<p class="foot">Ways out found, ${E.length} of 4: ${E.map(k => WAYS[k]).join(', ')}.${E.length < 5 ? ' There is another.' : ' That is all of them. Thank you for your hands.'}</p>` : ''}`, {}, { back: () => this.title() });
  }
  pause() {
    const { g } = this, s = g.store.save, here = s?.shift === g.story.no ? s.id : 'start'; this.#render('pause', `<h2>On your break</h2><button id="r">Back to work</button><button id="l">${g.story.no === 6 ? 'Start another night' : 'Restart from checkpoint'}</button><button id="s">Settings</button><button id="k">Controls</button><button id="q">Quit to title</button><p class="foot">${g.hud.objText ? g.hud.objText + '. ' : ''}${g.story.no === 6 ? 'Your story save is not touched by this.' : s ? `Saved at ${this.#place(s)}.` : 'Nothing saved yet.'} Playing on ${LEVELS[g.store.level].name}.</p>`, { r: () => g.resume(), l: () => g.play(here), s: () => this.settings(() => this.pause()), k: () => this.controls(() => this.pause()), q: () => g.toTitle() });
  }
  controls(back) { const K = [['W A S D', 'Walk'], ['Mouse', 'Look'], ['Shift', 'Run. While crouched, scramble'], ['Q (hold) in a chase', 'Look behind you'], ['C', 'Crouch'], ['E', 'Use'], ['F', 'Torch on or off'], ['R (hold)', 'Wind the torch. It is not quiet'], ['Q and E at the bench', 'Turn the cradle'], ['A and D at a machine', 'Look over your shoulder'], ['Tab', 'Pockets and papers'], ['1 to 6', 'Use what is in that pocket'], ['G or right mouse', 'Throw a bauble. Noise draws them, a hit stops them'], ['Your voice', 'With the microphone on, whatever hunts you can hear it'], ['Space (hold)', 'Hurry through talk and quiet walks'], ['Esc', 'Pause'], ['F11', 'Full screen']]; this.#render('sub', `<h2>Controls</h2><div class="keys">${K.map(([a, b]) => `<div>${a}</div><span>${b}</span>`).join('')}</div>`, {}, { back }); }
  // the microphone -------------------------------------------------------------------------------------------
  /** Before playing: ask once whether they may listen. After that only when the browser wants asking again. */
  async listen(go) { const { mic, store } = this.g, m = store.settings.mic; if (m === false || mic.on) { go(); return; } if (m && await mic.allowed() && await mic.start()) { go(); return; } this.microphone(go, () => this.title()); }
  /** go: what to do afterwards, or null when it was opened from the settings. */
  microphone(go, back) {
    const { mic, store } = this.g, no = () => { mic.stop(); store.set('mic', false); go ? go() : back(); }, bad = { denied: 'The browser said no. If you want them to hear you, allow the microphone for this page in the address bar and try again.', none: 'No microphone was found.', lost: 'The microphone was unplugged.' }[mic.state];
    if (mic.on) { this.#study(go, back); return; }
    this.#render('mic', `<h2>Do you want them to hear you?</h2><p class="plain">The game can listen through your microphone. Talk while something is hunting you and it will come to where you are. Some of them answer. Some of them keep what you said, and use it.</p><p class="plain">Your voice stays on this computer and is never sent anywhere. Recordings are gone when you close the game. If you teach them the six phrases, only an outline of each is kept, not the sound.</p>${bad ? `<p class="plain" style="color:#d8746a">${bad}</p>` : ''}<button id="y">Let them listen<small>Your browser will ask you too</small></button><button id="x">${go ? 'Play without it' : 'Keep it off'}</button><p class="foot">Headphones work best. You can change this at any time in Settings.</p>`, { y: async () => { const t = this.e.querySelector('#y'); t.disabled = true; t.textContent = 'Waiting for your browser'; const ok = await mic.start(); if (this.page !== 'mic') { if (!go) mic.stop(); return; } store.set('mic', ok ? true : store.settings.mic); ok ? this.#study(go, back) : this.microphone(go, back); }, x: no }, { back });
  }
  /** They are listening: how loud you are, and the six things worth teaching them. */
  #study(go, back) {
    const { mic, store } = this.g, W = mic.words; this.#render('mic', `<h2>They are listening</h2><p class="plain">Say anything, in your normal voice. It should pass the line. If a whisper does, turn it down.</p><div class="hearbar"><span></span></div><div class="panel"><label for="i-hear">Sensitivity</label><input type="range" id="i-hear" min=".3" max="1.7" step=".05" value="${store.settings.hear}"><output></output></div><p class="plain" id="how"></p><div class="sayit">${PHRASES.map(([id, t]) => `<span data-w="${id}">${t}</span>`).join('')}</div>${go ? '<button id="g">Begin</button>' : ''}<button id="f">Teach them again</button><button id="x">Stop listening</button>`, { g: () => go(), f: () => { W.forget(); store.words = null; mic.clips = mic.clips.filter(c => !c.id); show(); }, x: () => { mic.stop(); store.set('mic', false); this.microphone(go, back); } }, { back, focus: go ? '#g' : '#i-hear' });
    const bar = this.e.querySelector('.hearbar'), how = this.e.querySelector('#how'), i = this.e.querySelector('#i-hear'), next = () => PHRASES.find(([id]) => !W.known[id]); i.oninput = () => store.set('hear', +i.value);
    const show = (note = '') => { const n = next(); for (const s of this.e.querySelectorAll('.sayit span')) s.className = W.known[s.dataset.w] ? 'got' : s.dataset.w === n?.[0] ? 'now' : ''; how.textContent = note || (n ? 'Now say these, one at a time, so that he will know them from you. You can skip this.' : 'Good. He knows those now. Say any of them to him and see.'); }; show();
    mic.study = s => { const n = next(); if (!n || s.loud < .2) return; if (s.sec > 2.2 || !W.teach(n[0], s.d)) { show('Only that, on its own. Once more.'); return; } mic.keep(s.d, n[0]); store.words = W.saved; show(); }; const page = {}; this.studying = page;
    const tick = () => { if (this.studying !== page || this.page !== 'mic' || !bar.isConnected) { if (this.studying === page || !this.studying) mic.study = null; return; } bar.firstChild.style.width = mic.loud * 100 + '%'; bar.classList.toggle('warm', mic.loud > .3); bar.classList.toggle('hot', mic.loud > .75); requestAnimationFrame(tick); }; tick();
  }
  settings(back) {
    const { store } = this.g, s = store.settings, R = [['master', 'Master volume', 0, 1, .05], ['music', 'Music', 0, 1, .05], ['sfx', 'Effects and ambience', 0, 1, .05], ['voice', 'Voices', 0, 1, .05], ['sens', 'Mouse sensitivity', .2, 3, .1], ['fov', 'Field of view', 60, 95, 1], ['bright', 'Brightness', .7, 1.6, .05], ['dread', 'Fear effects', 0, 1, .05]], C = [['subtitles', 'Subtitles'], ['flashes', 'Flashing lights'], ['jumps', 'Jump scares'], ['bob', 'Head movement'], ['glide', 'Smooth camera'], ['invert', 'Invert vertical look'], ['smooth', 'Lower sharpness when the game runs slowly']], f = (k, v) => k === 'fov' ? v + '°' : k === 'sens' || k === 'bright' ? (+v).toFixed(2) : Math.round(v * 100) + '%';
    this.#render('sub', `<h2>Settings</h2><div class="panel"><label for="i-level">Difficulty</label><select id="i-level">${LEVELS.map((l, i) => `<option value="${l.id}" ${i === store.level ? 'selected' : ''}>${l.name} (${l.kind.toLowerCase()})</option>`).join('')}</select><span></span><p class="note" id="i-says">${LEVELS[store.level].says}</p>${R.map(([k, n, a, b, d]) => `<label for="i-${k}">${n}</label><input type="range" id="i-${k}" min="${a}" max="${b}" step="${d}" value="${s[k]}"><output>${f(k, s[k])}</output>`).join('')}${C.map(([k, n]) => `<label for="i-${k}">${n}</label><input type="checkbox" id="i-${k}" ${s[k] ? 'checked' : ''}><span></span>`).join('')}<label for="mc">Microphone</label><button id="mc" class="small">${this.g.mic.on || s.mic ? 'They can hear you' : 'Off'}</button><span></span><label for="i-quality">Graphics</label><select id="i-quality">${['low', 'medium', 'high'].map(q => `<option value="${q}" ${s.quality === q ? 'selected' : ''}>${q[0].toUpperCase() + q.slice(1)}</option>`).join('')}</select><span></span></div>`, { mc: () => this.microphone(null, () => this.settings(back)) }, { back, wide: true, focus: '#i-level' });
    const q = k => this.e.querySelector('#i-' + k); for (const [k] of R) { const i = q(k); i.oninput = () => { store.set(k, +i.value); i.nextElementSibling.textContent = f(k, i.value); }; } for (const [k] of C) q(k).onchange = () => store.set(k, q(k).checked); q('quality').onchange = () => store.set('quality', q('quality').value); q('level').onchange = () => { store.set('level', q('level').value); q('says').textContent = LEVELS[store.level].says; };
  }
}
