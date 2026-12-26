/** Talking, in both directions. Whatever hunts you hears you through the microphone, by the same rules as a footstep, and may answer.
 *  Santa talks while he hunts whether there is a microphone or not. Nothing here knows where you are: it only passes on noise. */
import { B, pick, rand } from '../core/util.js'; import { heard } from '../ai/earshot.js'; import { DARK as NIGHT } from './Tempt.js';
const SANTA = ['stalker', 'warden', 'tracker', 'hunter'];
const ANSWER = {
  santa: ['Yes?', 'That’s what they call me.', 'You know my name. I know yours.'], hello: ['Well, hello, little one.', 'Hello. Hello. Hello.'], help: ['Nobody’s coming.', 'I am helping.', 'Oh, they all say that one.'],
  please: ['Lovely manners. It won’t change anything.', 'Please what?'], away: ['But I live here.', 'You first.'], where: ['Closer than that.', 'Behind you.'],
  any: ['I heard that.', 'What a tiny little voice.', 'Say that again?', 'Who are you talking to?', 'Keep talking. It really helps.', 'Ooh, I’ll keep that one.'], loud: ['There’s no need to shout. I’m right here.', 'Louder.'], soft: ['I can hear you whispering, you know.', 'You don’t have to whisper.'], after: ['Is that how it goes?', 'Did I get it right?', 'I’ve got your voice now.'],
};
const TAUNT = { hunt: ['I only want the hands!', 'Ooh, nearly.', 'Slow down, you’ll hurt them!', 'They all run like that.'], lost: ['I can smell the glue on you.', 'You’re breathing ever so loudly.', 'Come on out. I’ll be quick.', 'I’ve got your size written down.', 'Count with me. One. Two.'], held: ['Is that for me?', 'Your arm’s getting tired.', 'Keep it on me. Please.'], near: ['Don’t turn round.', 'I’m not over there.', 'Warm hands.', 'You missed one.'] };
/** The other one does not make jokes. He does not use short forms either, and he is in no hurry. */
const EVIL = {
  santa: ['He is not here any more.', 'That name is worn out.', 'Say it again. Slower.'], hello: ['We have met.', 'There is no need for that now.'], help: ['No one is listening but me.', 'Help is a long way from here.'],
  please: ['They all say please.', 'No.'], away: ['I do not leave.', 'There is nowhere to go.'], where: ['Look up.', 'Nearer than the light reaches.', 'Behind you. Always behind you.'],
  any: ['I know that voice.', 'Talk. I am following it.', 'Your voice is shaking.', 'I will wear that voice.', 'Every word brings me closer.'], loud: ['The whole house heard you.', 'Scream. It is the only bell I answer.'], soft: ['Whispers are loud in here.', 'I hear you under your breath.'], after: ['Your voice fits me.', 'Now there are two of you.'],
  hunt: ['Run. It keeps them warm.', 'Every door leads back to me.', 'Your legs will give out. Mine will not.', 'I have never lost one.', 'You are only running deeper.'],
  lost: ['You cannot hide forever.', 'I have all night. You have one breath.', 'I can hear your heart.', 'Every cupboard opens in the end.', 'I was old when this place was built.', 'Come out, and I will only take the hands.', 'The others hid there too.'],
  held: ['The light will die before I do.', 'Do not look away.', 'It is burning lower, little one.'], near: ['I am already here.', 'Do not turn around.', 'You stopped breathing. I noticed.', 'I am standing where you were.'],
};
/** The good one, over the loudspeaker, while there still is one. */
export const CHEER = ['Ho, ho, ho! Good morning, everybody! What a day to be an elf!', 'There’s cocoa by the stove, little ones. Extra marshmallows for anybody who smiles!', 'You’re all doing wonderfully. I’m so proud of you, I could pop!', 'Somebody’s singing out there, and it’s lovely. Don’t you dare stop!', 'Three cheers for Bench Four! First day, and not one finger lost!', 'Merry nearly Christmas, my dears! Biscuits at four!'];
const DARK = /night|dark|rounds|under|storm|gale|hunt|red|lockdown|watch|stores|homeCold|homeRed/;
export class Voice {
  constructor(g) {
    this.g = g; this.din = 0; /* the meter: whatever is loud, close to you and your doing */ const make = N => { this.din = Math.max(this.din, Math.min(1, (N / 2) ** .667)); }; g.bus.on('step', s => make(s.crouch ? .03 : s.run ? 1.05 : .42)); g.bus.on('noise', n => { if (!n.voice && Math.hypot(n.x - g.player.x, n.y - g.player.y) < 1.6) make(n.loud); }); this.begin(); this.used = {}; g.bus.on('voice', v => this.#out(v.loud)); g.bus.on('said', s => this.#said(s)); g.bus.on('caught', () => { this.hold = 6; });
  }
  begin() { this.cool = 0; this.tease = rand(9, 16); this.echo = rand(30, 60); this.hold = 0; this.shushed = false; this.id = {}; }
  /** Never the same line twice running. */
  /** What he answers depends on which of them is answering. */
  #say(k, kind) { const M = this.g.santa.form === 'monster' && EVIL[k]; return this.#line(M || (kind || ANSWER)[k], k); }
  #line(L, k) { const r = L.filter(t => t !== this.used[k]), t = pick(r.length ? r : L); return this.used[k] = t; }
  get santa() { const { g } = this, k = SANTA.find(k => g[k].active && !g.baubles.held(g[k])); return k && g.santa.visible ? g[k] : null; }
  get quiet() { const { g } = this; return g.state === 'play' && !g.audio.busy && this.hold <= 0 && !g.hud.talking; }
  /** How far it carries. Under your breath a step or two, in a room most of it, shouted all of it. */
  #out(loud) {
    const { g } = this, p = g.player; if (g.state !== 'play') return; const shut = g.hiding.active, N = 2 * loud ** 1.5 * (shut ? .7 : 1); g.bus.emit('noise', { x: p.x, y: p.y, loud: N, voice: true });
    // inside a locker with something at the door, talking is the same as banging on it
    if (shut && loud > .3 && (g.sentry.atDoor || g.clock.atDoor)) { g.hiding.rattles++; g.bus.emit('rattle', g.hiding.rattles); }
  }
  /** Santa speaks from where he is, in whichever voice he is wearing. */
  tell(t, o = {}) { const { g } = this; return g.say(o.near ? 'whisper' : g.santa.form === 'monster' ? 'monster' : 'santa', t, o); }
  /** In your ear. He is not there. */
  near(t) { const { g } = this, p = g.player, s = Math.random() < .5 ? 1 : -1, y = p.hidden?.yaw ?? p.yaw; return g.say('whisper', t, { pos: B(p.x + Math.cos(y) * .32 * s + Math.sin(y) * .14, p.y + Math.sin(y) * .32 * s - Math.cos(y) * .14, 1.2) }); }
  async #said(s) {
    const { g } = this, p = g.player, id = this.id = {}, ok = () => this.id === id && this.quiet, dist = k => g[k].active && !g.baubles.held(g[k]) ? g[k].dist() : 99; if (g.state !== 'play') return; if (s.id && g.tempt.phrase(s.id)) return; /* only what has heard you answers */ const n = { x: p.x, y: p.y, loud: 2 * s.loud ** 1.5 * (g.hiding.active ? .7 : 1), voice: true }, near = k => dist(k) < 99 ? heard(g, g[k].xy, n) : 0;
    // the sewn ones try to say it with you
    if (g.choir.on && s.loud > .2) { const L = g.choir.pool.filter(e => e.o.visible && Math.hypot(e.x - p.x, e.y - p.y) < 8).slice(0, 3); L.forEach((e, i) => g.audio.play('choirHum', { vol: .7, rate: rand(.9, 1.15), pos: B(e.x, e.y, 1), ref: 1.7, delay: .25 + i * .22 })); }
    if (g.haunt.active && g.old.visible && this.cool <= 0) { this.cool = 8; g.audio.play('oldHum', { vol: .6, delay: .5, pos: g.old.world('head'), ref: 2.6, wet: .9 }); return; }
    if (this.cool > 0 && !(s.id && this.cool < 6)) return; const c = this.santa;
    const got = c ? heard(g, c.xy, n) : 0;
    if (got === 1) { if (Math.random() < .3) { this.cool = 14; await g.wait(rand(.9, 1.5)); if (ok()) await this.tell('Is somebody there?'); } return; }
    if (got === 2) {
      if (!s.id && Math.random() > .62) return; this.cool = 11; /* where it can tell the words apart, it waits for them */ await g.wait(g.ears.ready ? rand(1.2, 1.6) : rand(.45, 1.0)); if (!ok()) return; g.audio.hush(.25, .2, 1.2);
      if (!s.id && s.clip && g.santa.form === 'monster' && Math.random() < .45) { await this.repeat(s.clip, 'santa', g.santa); if (this.id === id && this.quiet && Math.random() < .7) await this.tell(this.#say('after')); }
      else await this.tell(this.#say(ANSWER[s.id] ? s.id : s.loud > .75 ? 'loud' : s.loud < .3 ? 'soft' : 'any')); g.bus.emit('answered', s); return;
    }
    // the Prototype is made of other people's voices, and has room for one more
    if (near('clock') === 2 && s.clip) { this.cool = 12; await g.wait(rand(.8, 1.8)); if (g.state === 'play' && g.clock.active) { await this.repeat(s.clip, 'proto', g.proto); g.bus.emit('answered', s); } return; }
    // the Nutcracker says nothing. Whoever is inside it does
    if (near('sentry') === 2 && dist('sentry') < 7 && s.clip && Math.random() < .6) { this.cool = 14; g.audio.play('nutGrind', { vol: .8, rate: .8, follow: () => g.nut.world('head'), ref: 2 }); await g.wait(1.3); if (g.state === 'play' && g.sentry.active) { await this.repeat(s.clip, 'nut', g.nut); g.bus.emit('answered', s); } return; }
    if (c || g.sentry.active || g.clock.active || g.haunt.active) return;
    // by day there is always somebody near enough to be frightened for you
    if (!NIGHT.test(g.audio.mood) && (g.bench.active || p.enabled && p.canMove)) { if (!g.ears.ready && this.quiet) g.tempt.spoke(s.id); return; }
    // and in the dark, with nobody there at all, it comes back. Late, and from the wrong side
    if (s.clip && DARK.test(g.audio.mood) && p.enabled && this.echo <= 0) { this.echo = rand(70, 130); this.cool = 8; await g.wait(rand(3, 5.5)); if (g.state === 'play' && p.enabled) this.behind(s.clip); }
  }
  /** Your own words out of its mouth. */
  async repeat(c, how, body) { const { g } = this, len = g.audio.mimic(c.d, how, { follow: () => body.visible ? body.world('head') : null }), t0 = g.t; if ('lip' in body) body.lips = () => .35 + .45 * Math.abs(Math.sin((g.t - t0) * 11)); await g.wait(len + .3); if ('lip' in body) body.lips = null; }
  behind(c, d = 2.6) { const { g } = this, p = g.player, a = p.yaw + Math.PI + rand(-.6, .6); return g.audio.mimic(c.d, 'yours', { pos: B(p.x - Math.sin(a) * d, p.y + Math.cos(a) * d, 1.05), vol: .7 }); }
  update(dt) {
    const { g } = this; if (g.state !== 'play') return; this.din *= Math.exp(-dt * 2.6); g.hud.noise(Math.max(this.din, g.mic.on ? g.mic.loud : 0), g.mic.on); this.cool -= dt; this.echo -= dt; this.hold -= dt; const c = this.santa; if (!c || g.santa.form !== 'monster' && c !== g.warden) return; if ((this.tease -= dt) > 0) return; if (!this.quiet) { this.tease = 2; return; }
    const st = c.fsm.name, d = c.dist(), hid = g.hiding.active || g.player.hidden; this.tease = rand(15, 27); if (g.santa.form !== 'monster') { this.tease = 6; return; }
    // far off, sometimes, it is you asking for help
    const own = g.mic.clips.find(q => q.id === 'help') || (g.mic.clips.length && pick(g.mic.clips)); if (own && d > 6.5 && Math.random() < .4) { this.repeat(own, Math.random() < .5 ? 'yours' : 'santa', g.santa); return; }
    if (/held/.test(st)) this.tell(this.#say('held', TAUNT)); else if ((d > 7 || hid) && Math.random() < .5) this.near(this.#say('near', TAUNT)); else this.tell(this.#say(/lost|cast|search|listen/.test(st) || !c.sees?.() ? 'lost' : 'hunt', TAUNT));
  }
}
export const LINES = { santa: [...Object.values(ANSWER).flat(), ...Object.values(TAUNT).flat(), 'Is somebody there?', ...Object.values(EVIL).flat(), ...CHEER], whisper: [...EVIL.near, ...TAUNT.near, ...ANSWER.where] };
