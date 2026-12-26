/** Achievements. Most are read off the record a shift leaves when it ends, the rest off things that happen on the way. */
import { PAPER_COUNT } from '../items/papers.js';
const D = (name, how, o = {}) => ({ name, how, ...o });
export const AWARDS = {
  day1: D('New hands', 'Finish Shift 1.'), day2: D('One short', 'Finish Shift 2.'), day3: D('Who will hold the door?', 'Finish Shift 3.'), day4: D('Tomorrow, then', 'Finish Shift 4.'),
  hands: D('Good hands', 'Wind him.', { veil: 1 }), road: D('It is a good road', 'Keep walking.', { veil: 1 }), midnight: D('Only wood, and a coat', 'Pull the key out.', { veil: 1 }), toymaker: D('Is it bedtime?', 'Give the old man back what was taken.', { veil: 1 }), helper: D('Good ears', 'Give him three names.', { veil: 1 }), kept: D('Four pairs of boots', 'Stand up for all three of them.'), slip: D('This one again', 'Wait out something that only pretended to leave.'), ways: D('All five arms', 'Find every way out.'),
  steady: D('Small. Steady.', 'Finish Shift 1 without a wrong order or a dent.'), exact: D('Counting fingers', 'Finish Shift 2 without one miscount.'),
  lamp: D('Light holds him', 'Finish Shift 1 without being caught.'), bed: D('Slept like a stone', 'Finish Shift 2 without being caught or walked back to bed.'), press: D('Hands clear', 'Finish Shift 3 without being caught or crushed.'), clicks: D('You counted', 'Finish Shift 4 without being caught.'), eve: D('Never once had hold of you', 'Finish Shift 5 without being caught.'),
  toy: D('Be a toy', 'Keep still while the Nutcracker looks you in the face, until it gives up.'), empty: D('Nobody in here', 'Stay hidden while the Prototype runs down against the door.'), lure: D('Somebody else’s footsteps', 'Send something the wrong way with a wind-up soldier.'), snow: D('No tracks', 'Cross the yard without him ever seeing you.'),
  post: D('Every Friday', 'Find the letter from 1893.'), tin: D('Such good hands', 'Dig where the ground’s been dug before.'), file: D('The whole file', `Read all ${PAPER_COUNT} papers.`),
  knock: D('Not yet', 'Something behind a door has an answer for you.', { veil: 1 }), company: D('Room for one more', 'You weren’t the only one hiding.', { veil: 1 }),
  heard: D('It answered', 'With the microphone on, say something to whatever is hunting you.', { veil: 1 }), wish: D('You did ask', 'Get exactly what you said you wanted.', { veil: 1 }), glass: D('Good arm', 'Stop something with a bauble.'), dawn: D('Twelve bells', 'See the morning in The Long Night.'),
  over: D('Overtime', 'Finish any shift on Overtime.'), double: D('Time and a half', 'Finish all five shifts on Overtime.'),
};
export const AWARD_COUNT = Object.keys(AWARDS).length;
export class Awards {
  constructor(g) {
    this.g = g; this.queue = []; this.t = 0; const b = g.bus; b.on('noted', o => this.#read(o)); b.on('bond', () => { if (['pip', 'marnie', 'tobias'].every(n => g.bond(n) > 0)) this.give('kept'); }); for (const [e, id] of [['passed', 'toy'], ['outlasted', 'empty'], ['lured', 'lure'], ['dug', 'tin'], ['knocked', 'knock'], ['company', 'company'], ['unseen', 'snow'], ['stunned', 'glass'], ['squashed', 'wish'], ['answered', 'heard'], ['dawn', 'dawn'], ['waited', 'slip']]) b.on(e, () => this.give(id));
    { /* a game played before achievements existed still counts */ const P = g.store.progress; for (let n = 1; n < P.open; n++) this.give('day' + n); for (const e of P.ends || []) this.give(e); if (P.ends?.length >= 5) this.give('ways'); if (P.s5?.dug) this.give('tin'); this.#papers(P); this.queue = []; }
  }
  get has() { return this.g.store.progress.awards || []; }
  give(id) { const h = this.has; if (h.includes(id)) return; this.g.store.note({ awards: [...h, id] }); this.queue.push(id); }
  #papers(P) { if (P.papers?.length >= PAPER_COUNT) this.give('file'); if (P.papers?.includes('first')) this.give('post'); }
  #read(o) {
    if (o.awards) return; const R = this.g.store.run, full = !R.part; if (o.papers) this.#papers(o);
    for (const n of [1, 2, 3, 4, 5]) { const s = o['s' + n]; if (!s) continue; if (n < 5) this.give('day' + n); if (full && !s.caught && !s.found && !s.crushed) this.give(['lamp', 'bed', 'press', 'clicks', 'eve'][n - 1]); if (full && n === 1 && !s.wrong && !s.dents) this.give('steady'); if (full && n === 2 && !s.wrong) this.give('exact'); if (full && R.low === 2) { this.give('over'); const O = [...new Set([...(this.g.store.progress.over || []), n])]; this.g.store.note({ over: O }); if (O.length === 5) this.give('double'); } }
    if (o.ends) { this.give(o.last); if (o.ends.length >= 5) this.give('ways'); }
  }
  /** Shown one at a time, and never while something is after you. */
  update(dt) { if ((this.t -= dt) > 0 || !this.queue.length || this.g.fear > .42 || this.g.state === 'pause') return; const id = this.queue.shift(); this.g.hud.award(AWARDS[id].name); if (this.g.audio.ready) this.g.audio.play('punch', { vol: .35, rate: 1.25 }); this.t = 5.5; }
}
