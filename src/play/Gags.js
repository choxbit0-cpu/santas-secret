/** The funny side. Nobody here is trying to be funny, which is the only way it works. Jokes belong to the bright hours; the quack does not. */
import { B, rand } from '../core/util.js';
import { HUNTERS } from './Baubles.js'; import { CHEER } from './Voice.js';
const JOKES = [
  [['tobias', 'What do you call an elf with no hands?'], ['marnie', 'Promoted.']],
  [['marnie', 'Knock knock.'], ['tobias', 'Please don’t open it.']],
  [['tobias', 'I asked him for a day off.'], ['marnie', 'Ooh, what did he say?'], ['tobias', '“Which hand?”']],
  [['marnie', 'Cheer up, love. Might never happen.'], ['tobias', 'It happened on Tuesday.']],
  [['tobias', 'I got employee of the month.'], ['marnie', 'There’s only you left, love.'], ['tobias', 'And I still had to beg.']],
  [['tobias', 'Can you smell lunch?'], ['marnie', 'We don’t have lunch.'], ['tobias', 'Oh dear.']],
  [['pip', 'Is he always that tall?'], ['marnie', 'Only when he stands up, love.']],
  [['marnie', 'If he tells you you’ve got good hands, love, cough.'], ['tobias', 'I’ve had a cough for six years.']],
];
const NOTICES = ['Would the elf who’s hiding please hide better? This is embarrassing.', 'Just a reminder that screaming is for your own time.', 'A hand has been found in the corridor. Please check you’ve still got yours.', 'The staff party’s been cancelled. So have the staff.', 'Somebody’s eaten my sandwich. I will find out who. By weight, if I have to.'];
export class Gags {
  constructor(g) { this.g = g; this.deck = []; this.used = 0; this.reset(); }
  reset() { this.cheer = [...CHEER].sort(() => Math.random() - .5); this.t = rand(28, 50); this.pa = rand(45, 90); this.tense = 0; this.busy = false; this.duck = false; this.last = -1; if (this.down) { this.down.root.rotation.x = 0; this.down.root.position.y = 0; this.down = null; } }
  #deal() { if (!this.deck.length) this.deck = [...JOKES.keys(), 'tumble', 'tumble'].sort(() => Math.random() - .5); return this.deck.shift(); }
  /** Says each line in turn, and gives up if somebody has something that matters to say. */
  async lines(L) { const { g } = this; for (const [who, t] of L) { const e = g.elves[who]; if (e && !e.visible) return; if (g.hud.talking) return; await g.say(who, t); await g.wait(who === L[0][0] ? .55 : .35); } }
  /** Whoever is hunting you has trodden on something. pos: under his boot. */
  async quack(k, body) {
    const { g } = this, pos = B(...g[k].xy, .1); this.duck = true; this.used++; g.audio.hush(1.4, .05); await g.wait(.25); g.audio.play('quack', { vol: 1, pos, ref: 4 }); g.bus.emit('quack'); await g.wait(1.25); if (!g[k].active) return; g.audio.play('quack', { vol: .55, rate: 1.25, pos, ref: 3 }); await g.wait(.7); if (g[k].active && body === g.santa && !g.hud.talking) await g.say('santa', ['Excuse me.', 'That wasn’t me.', 'Whose duck is this?'][this.used % 3]);
  }
  update(dt) {
    const { g } = this, p = g.player, F = g.frights; if (g.state !== 'play' || this.busy) return;
    if (F.bright && !F.busy) {
      /* he does the announcements himself on the first day, and he is lovely */ if (g.story.no === 1 && this.cheer.length && !g.hud.talking && (this.pa -= dt) <= 0) { this.pa = rand(55, 85); this.busy = true; const t = this.cheer.shift(); g.audio.play('bell', { vol: .22, rate: 1.7 }); g.wait(.9).then(() => g.say('pa', t, { pos: B(p.x + 5, p.y + 3, 2.6) })).then(() => { this.busy = false; }); return; }
      /* running on a polished floor */ if (p.enabled && !g.bench.active && p.speed > 2.9 && this.t < 20 && !this.slipped) { this.slipped = true; this.busy = true; g.audio.play('slip', { vol: .7 }); p.fall({ h: .12, down: .34, lie: .7, up: .9, soft: true }).then(async () => { const m = this.crew('marnie'); await (m ? this.lines([['marnie', 'We walk in here, love.']]) : g.say(null, 'Nobody saw that.')); this.busy = false; this.t = rand(30, 55); }); return; }
      if ((this.t -= dt) <= 0) { const own = g.store.tale.wish?.shift < g.story.no && !this.own && this.crew('marnie') && g.tempt.recall('marnie'), q = this.#deal(); this.t = 5; if (own) this.own = true; const go = own ? this.lines([['marnie', own]]) : q === 'tumble' ? this.tumble() : this.joke(JOKES[q]); if (go) { this.busy = true; go.then(() => { this.busy = false; this.t = rand(34, 62); }); } } return;
    }
    if (F.ready && !F.busy && !g.jumps.busy) { if (g.story.no > 1 && g.story.no < 5 && (g.world === g.areas.stores || g.world === g.areas.works || g.world === g.areas.basement) && (this.pa -= dt) <= 0 && !g.hud.talking) { this.pa = rand(110, 190); this.busy = true; const n = this.last = (this.last + 1 + Math.floor(Math.random() * 3)) % NOTICES.length, W = this.told !== g.tempt.wished?.word && g.tempt.recall('pa'); if (W) this.told = g.tempt.wished.word; g.audio.play('bell', { vol: .25, rate: 1.5 }); g.wait(.9).then(() => g.say('pa', W || NOTICES[n], { pos: B(p.x + 5, p.y + 3, 2.6) })).then(() => { this.busy = false; }); return; } }
    /* the worst possible moment: he is right there, he has gone quiet, and you are not breathing */ const h = HUNTERS.find(([a]) => g[a].active && (g[a].dist?.() ?? 9) < 3.6 && !/chase|follow|caught|drag|^run$|held|wrench|reach/.test(g[a].fsm?.name || '')); if (h && !this.duck && !g.hud.talking && (p.hidden || p.speed < .2)) { if ((this.tense += dt) > 2.6) { this.tense = 0; if (Math.random() < .45) this.quack(h[0], g[h[1]]); else this.duck = Math.random() < .3; } } else this.tense = Math.max(0, this.tense - dt);
  }
  crew(n) { return this.g.frights.crew.includes(this.g.elves[n]); }
  joke(L) { return L.every(([w]) => this.crew(w) || !this.g.elves[w]) ? this.lines(L) : null; }
  /** Tobias goes over backwards. He does it most days. */
  tumble() { const e = this.g.elves.tobias; return this.crew('tobias') && e.act === 'work' && !e.sit ? this.#over(e) : null; }
  async #over(e) {
    const { g } = this, R = e.root, at = () => e.world('hips'), act = e.act; this.down = e; R.rotation.order = 'YXZ'; e.act = 'idle'; g.audio.play('slip', { vol: .9, pos: at(), ref: 3 }); await g.tween(.42, k => { R.rotation.x = -1.45 * k * k; R.position.y = .12 * Math.sin(k * 3.14); }); g.audio.play('drop', { vol: 1, rate: .7, pos: at(), ref: 3 }); g.audio.play('boing', { vol: .6, pos: at(), ref: 3, delay: .1 }); await g.wait(1.5); await this.lines([['tobias', 'I’m fine.'], ['marnie', 'Every single day, love.']]); await g.tween(1.1, k => { R.rotation.x = -1.45 * (1 - k); }); R.rotation.x = 0; R.position.y = 0; if (e.act === 'idle') e.act = act; this.down = null;
  }
}
