/** Be careful what you say. Santa takes you at your word, the others wish you would not, and everybody remembers.
 *  Whole sentences come from Ears where the browser can manage them, single phrases from the ones the player has taught. */
import { B, clamp, pick, rand } from '../core/util.js';
import { heard } from '../ai/earshot.js';
import { read, QUICK } from './sense.js';
const HUNT = { // what he says to it while he is after you
  where: ['Right here.', 'You called?', 'Peekaboo!'], brag: ['Not yet.', 'Oh, didn’t I?', 'Give me a minute.'], dare: ['If you insist.', 'Coming!', 'Ready or not...'], brave: ['Not scared? Let’s see.', 'How about now?'], gone: ['No, I haven’t.', 'Still here.', 'Who’s gone?'],
  hide: ['Ooh, I love hide and seek.', 'Are you? Which one?'], scared: ['Good.', 'You should be.', 'I know. I can hear your heart going.'], leave: ['But you are home.', 'Leave? But we’re having such a lovely time.'], sorry: ['Apology accepted.', 'That’s all right. I forgive you. Now, hands.'], xmas: ['And a merry Christmas to you!'],
  cookie: ['Did somebody say cookies?', 'Ooh. Where?'], hungry: ['So am I.'], love: ['Oh. Nobody’s ever said that before.', 'That won’t work. Say it again, though.'], rude: ['That’s coming off the nice list.', 'Right. That’s it.', 'I’m going to remember that.'], threat: ['With those little hands?'], unreal: ['Then why are you holding your breath?', 'Just a game? Then turn round.'],
  quack: ['Who said that?', 'Whose duck is this?'], boo: ['Oh! Don’t do that.'], joke: ['What’s so funny?', 'Go on, share the joke.'], like: ['Do you, now?', 'I’ll remember that.'], name: ['I know. It’s on my list.'], how: ['Oh, you know. Busy time of year.'], thanks: ['You’re very welcome. Now hold still.'],
};
const BOSS = { // and by day, over the rail, with everybody watching
  where: ['Right here, little one.'], santa: ['Yes, little one?'], hello: ['Hello, little one. Hands where I can see them.'], rude: ['That’s coming off the nice list.'], like: ['Do you, now? I’ll make a note.'], scared: ['Of what? There’s only us.'], leave: ['Leave? But you’ve only just got here.'], brag: ['I haven’t started yet.'], unreal: ['Pinch me and see.'], xmas: ['And a merry Christmas to you!'], how: ['Oh, you know. Busy time of year.'], thanks: ['You’re very welcome.'], quack: ['Who said that?'], joke: ['Go on, share the joke.'], any: ['No chatting at the benches, little one.'],
};
const CREW = {
  marnie: {
    hello: ['Hello, love! You found us all right, then?', 'Morning, love. Is it morning?'], santa: ['Shh, love! He likes it when you say his name.', 'He’s upstairs, love. He’s always upstairs.'], scared: ['That’s normal, love. It wears off, and then so do you.', 'Have a mince pie, love. Well. Look at a mince pie.'], leave: ['Leave? Oh, love. And go where?'], joke: ['Ooh, you are a one!'], how: ['Can’t complain, love. I’ve seen what happens.'], thanks: ['Ooh, lovely manners! Don’t let him hear, he’ll want to keep you.'], sorry: ['Nothing to be sorry for, love. Not yet.'],
    rude: ['Language, love! There are toys present.'], cheek: ['He’ll have heard that, love. Stand up straight.'], like: ['Do you, love? I wouldn’t say so out loud. He’ll get you one.'], hungry: ['There’s a mince pie going, love. It’s from nineteen fifty-three.'], help: ['Are you stuck, love? Just do what the card says.'], love: ['Aw, you’re sweet. Keep that quiet as well.'], quack: ['Is that duck back?'], unreal: ['Just a game? Don’t be daft, love. I’ve got a pension.'], xmas: ['Merry Christmas, love! It’s always nearly Christmas in here.'], name: ['That’s a nice name, love. Don’t tell him.'],
    where: ['Upstairs, love. Unless you can hear humming. Can you hear humming?'], brag: ['Don’t say that, love. That’s how the last one went.'], brave: ['No, love, I don’t suppose you are. It’s only your first go.'], knock: ['Who’s there?'], who: ['Who?'], end: ['Oh, that’s terrible, love.'], loud: ['Shh, love. He’ll hear you.'], any: ['You what, love?', 'That’s nice, love. Keep hammering.', 'Speak up, love. No, don’t. Don’t speak up.'],
  },
  tobias: {
    hello: ['Hello. Don’t get attached.', 'Oh. You’re still here.'], santa: ['Don’t. He comes when he’s called.', 'Say it three times, I dare you. No, don’t. Don’t.'], scared: ['Good. The brave ones go first.'], leave: ['I tried that. There’s a gate. That’s all I’m saying.'], joke: ['I laughed at something once. Nineteen eighty-four, I think.'], how: ['I’ve got all my fingers. Ask me again tomorrow.'], thanks: ['Don’t mention it. Really, don’t.'], sorry: ['Save it for him.'],
    rude: ['Fair enough.'], cheek: ['I’ve thought it for years. Never said it out loud, mind.'], like: ['You don’t want to go telling people what you like. Not in here.'], hungry: ['You get used to it.'], help: ['Can’t. Sorry.'], love: ['Right. Well. Back to work, then.'], quack: ['I told him about the duck. He said, what duck?'], unreal: ['That’s what I said.'], xmas: ['Is it? Again?'], name: ['I didn’t hear that. Best if nobody does.'],
    where: ['If you can’t see him, that’s worse.'], brag: ['He’s in no hurry. That’s what gets me.'], brave: ['No. You wouldn’t be. You’re new.'], knock: ['Nobody. Nobody’s ever there.'], loud: ['Not so loud.'], any: ['Are you talking to me?', 'If you say so.', 'Hmm.'],
  },
  pip: {
    hello: ['Hi! You’re new. I like your hat.'], santa: ['He’s got really big hands. I don’t think they’re his, though.'], scared: ['Me too. I count my fingers. It helps.'], leave: ['Can I come with you?'], joke: ['Do another one!'], how: ['I’m good! My hands hurt.'], thanks: ['You’re welcome!'], sorry: ['That’s okay.'], rude: ['That’s not very nice.'], cheek: ['You can’t say that! It’s nearly Christmas!'], like: ['I like horses. I asked for one once.'], hungry: ['I had a biscuit once. It was the best day.'], help: ['I can’t leave my bench. Sorry.'], love: ['You’re nice. You sound like somebody I know.'],
    quack: ['Quack!'], unreal: ['What’s a game?'], xmas: ['Merry Christmas! Did you ask for anything?'], name: ['That’s not your name.'], where: ['He’s watching us. He’s always watching us.'], brag: ['Shh! He hasn’t tried yet.'], brave: ['I am. A bit.'], knock: ['Who’s there?'], who: ['Who?'], end: ['Ha! I don’t get it.'], loud: ['Shh! He’s listening.'], any: ['What?', 'You talk a lot. I like it.'],
  },
};
const RECALL = { marnie: ['You told me you like ', ', love. Careful. He writes things down.', 'You want to be careful telling people what you like, love. He writes it down.'], santa: ['You said you liked ', '.', 'You told me what you like. I do remember, you know.'], pa: ['Somebody here likes ', '. I’ll see what I can do.', 'Somebody’s told us their favourite thing. I’ll see what I can do.'] };
const KIND = /^(?:sorry|xmas|love|cookie|boo)$/, WORSE = /^(?:brag|dare|rude|threat|brave)$/, SAME = { where: 'where', brag: 'brag', brave: 'brave', hello: 'hello', santa: 'santa', help: 'help' };
export const DARK = /night|dark|rounds|under|storm|gale|hunt|red|lockdown|stores|homeCold|homeRed/;
/** Every recorded line in here, by whose voice it needs. */
export function script(things) { const o = []; for (const L of Object.values(HUNT)) for (const t of L) o.push(['santa', t], ['whisper', t]); for (const L of Object.values(BOSS)) for (const t of L) o.push(['santa', t]); for (const [w, D] of Object.entries(CREW)) for (const L of Object.values(D)) for (const t of L) o.push([w, t]); for (const [w, [a, b, c]] of Object.entries(RECALL)) { o.push([w === 'pa' ? 'santa' : w, c]); for (const t of things) o.push([w === 'pa' ? 'santa' : w, a + t + b]); } for (const t of ['Did you hear that?', 'Very good. Now hold still.', 'Who’s there?', 'Who?', 'I heard that, Bench Four.', 'Oh dear. That one was for you.']) o.push(['santa', t]); o.push(['marnie', 'That’ll be yours, love.']); return o; }
export class Tempt {
  constructor(g) { this.g = g; this.used = {}; this.reset(); g.bus.on('heard', h => { h.done = this.hear(h) || h.done; }); }
  reset() { this.t = {}; this.knock = 0; this.day = 3; this.walk = null; }
  get voice() { return this.g.voice; }
  get wished() { return this.g.store.tale.wish || null; }
  #line(L, k) { const r = L.filter(t => t !== this.used[k]), t = pick(r.length ? r : L); return this.used[k] = t; }
  /** Nothing twice in a row, and the good ones rarely enough to stay good. */
  #rest(k, s) { const T = this.g.t; if (T < (this.t[k] ?? 0)) return false; this.t[k] = T + s; return true; }
  /** A sentence, or the beginning of one. True when that was enough. */
  hear(h) {
    const { g } = this, m = read(h.text); if (g.state !== 'play') return false; if (this.knock && h.final) return this.#punchline(); if (!h.final && !QUICK.test(m.id || '')) return false; if (m.wish && h.final) this.#remember(m.wish); g.bus.emit('meant', m); return this.act(m.id, m);
  }
  /** One of the phrases they were taught. True if it means something here. */
  phrase(id) { return SAME[id] && id !== 'help' && id !== 'santa' && id !== 'hello' ? this.act(SAME[id], {}) : false; }
  #remember(w) { const { g } = this, was = this.wished; if (was?.word === w.word) return; g.store.tell({ wish: { ...w, shift: g.story.no } }); g.hud.recall('He’ll remember that'); g.drop.think(); }
  /** Who that was said to, and what comes of it. */
  act(id, m = {}) {
    const { g } = this, p = g.player, V = this.voice; if (!p) return false; const c = V.santa, n = { x: p.x, y: p.y, loud: 2 * Math.max(.3, g.mic.top || 0) ** 1.5 * (g.hiding.active ? .7 : 1), voice: true };
    const others = g.sentry.active || g.clock.active || g.haunt.active, by = b => b.visible ? Math.hypot(b.root.position.x - p.x, b.root.position.z + p.y) : 99;
    if (c) { if (!id) return false; /* bragging carries */ const near = heard(g, c.xy, n) >= (WORSE.test(id) ? 1 : 2); return near || /^(?:where|gone|hide)$/.test(id) ? this.#hunted(id, c, near) : false; }
    if (!p.enabled && !g.bench.active) return false; if (g.hud.talking && !/^(?:where|brag|dare)$/.test(id)) return false;
    // by day it is the others you are talking to, and sometimes him
    const crew = ['marnie', 'tobias', 'pip'].map(k => [k, by(g.elves[k])]).filter(q => q[1] < 6.5).sort((a, b) => a[1] - b[1]), light = !DARK.test(g.audio.mood) && !others;
    if (light && by(g.santa) < 8.5) return this.#boss(id); if (light && crew.length && !(/^(?:where|dare)$/.test(id) && Math.random() < .6)) return this.#crew(crew[0][0], id, m);
    if (!id) return false; if (/^(?:where|dare|brag)$/.test(id)) return this.#corner(id); if (/^(?:gone|brave|unreal|hide)$/.test(id)) return this.#behind(id); if (id === 'quack') return this.#quack(); if (others || light) return false;
    if (HUNT[id] && !g.hud.talking && this.#rest('ear', 16)) { this.#hush(8); g.wait(rand(.7, 1.3)).then(() => { if (!g.hud.talking) V.near(this.#line(HUNT[id], id)); }); return true; } return false;
  }
  /** Whatever it was going to say anyway, it does not. */
  #hush(s) { const V = this.voice; V.id = {}; V.cool = Math.max(V.cool, s); V.tease = Math.max(V.tease, s); }
  // while he is after you -----------------------------------------------------------------------------------------------
  #hunted(id, c, near) {
    const { g } = this, L = HUNT[id]; if (!L) { if (id === 'knock' && near && this.#rest('knock', 60)) { this.#hush(9); this.knock = 1; this.by = 'santa'; this.until = g.t + 14; g.wait(.6).then(() => this.voice.tell('Who’s there?')); return true; } return false; } if (!this.#rest('say:' + id, 7)) return true; this.#hush(9); g.bus.emit('answered', { id });
    const tell = (d = .5, o) => g.wait(d).then(() => { if (this.voice.santa === c || g.santa.visible) this.voice.tell(this.#line(L, id), o); });
    if (id === 'where') { if (!this.#rest('where', 24)) { tell(); return true; } if (this.#appear(c, 5)) { g.wait(.35).then(async () => { await g.until(() => g.onScreen(g.santa.world('head'), .75) || !c.active, 4); if (c.active) this.#sting(); }); tell(1.1); } else tell(); return true; }
    if (WORSE.test(id)) { this.#rage(c, id === 'brave' ? 5 : 8); g.audio.play('santaRoar', { vol: .8, rate: 1.05, pos: g.santa.world('head'), ref: 4 }); tell(.55); return true; }
    if (id === 'gone') { if (c.dist() > 7 && this.#rest('where', 24)) this.#appear(c, 6); if (near && c.dist() < 6) tell(.8); else g.wait(1.2).then(() => this.voice.near(this.#line(L, id))); return true; }
    if (id === 'hide') { const i = g.hiding.at; if (c === g.warden && g.hiding.active && i >= 0 && /patrol|listen|search/.test(c.fsm.name)) { c.pick = i; c.fsm.go('check'); } else if (c.fsm.name !== 'hunt') c.hear?.(g.player.x, g.player.y, 1.4); tell(.7); return true; }
    if (KIND.test(id)) { /* he has a soft side. It does not last */ if (this.#rest('kind', 75)) { if (id === 'cookie' && c === g.warden && /patrol|listen|search|follow/.test(c.fsm.name)) { const q = this.#far(c); if (q) { c.alert = 0; c.goal = q; c.wait = 0; c.fsm.go('search'); } } else g.baubles.stun(c, g.santa, id === 'boo' ? .4 : .9, true); } tell(.35); return true; }
    if (id === 'unreal') { g.player.torch.glitch = .9; tell(1); return true; } if (id === 'quack') { g.audio.play('quack', { vol: .9, pos: B(...c.xy, .1), ref: 4, delay: .5 }); tell(1.1); return true; } if (id === 'joke') { g.audio.play('santaLaugh', { vol: .8, pos: g.santa.world('head'), ref: 4, delay: .3 }); tell(1.8); return true; }
    if (id === 'like' && this.wished) { tell(.6); return true; } tell(); return true;
  }
  /** Straight at you, faster than he ought to be able to, for a few seconds. */
  #rage(c, sec) {
    const { g } = this, p = g.player; c.mad = g.warden.mad = g.t + sec; c.alert = 1; g.bus.emit('raged', c); if (c === g.warden) { c.goal = [p.x, p.y]; if (g.hiding.active) { if (/patrol|listen|search/.test(c.fsm.name) && g.hiding.at >= 0) { c.pick = g.hiding.at; c.fsm.go('check'); } } else if (!/hunt|follow|open/.test(c.fsm.name)) c.fsm.go('follow'); }
    else if (c === g.stalker) { if (c.fsm.name === 'lurk') { if (c.place()) { c.form(); c.fsm.go('approach'); } } else if (c.fsm.name === 'watch') c.fsm.go('approach'); } else if (c === g.tracker) { if (/lost|cast/.test(c.fsm.name)) { c.goal = [p.x, p.y]; c.fsm.go('cast'); } }
  }
  /** Out of the nearest corner you cannot see round. He never lands in view, nor closer than is fair. */
  #appear(c, min) {
    const { g } = this, p = g.player, busy = /check|open|feign|caught|reach|wrench|held|retreat/.test(c.fsm.name); if (busy || g.hiding.active || c.dist() < min + 1 && c.sees?.() || g.santa.visible && g.onScreen(g.santa.world('head'), .5)) return false; const q = this.corner(min, 9); if (!q) return false;
    g.santa.at(q[0], -q[1], Math.atan2(p.x - q[0], q[1] - p.y)); g.santa.visible = true; if (c === g.stalker) { c.form(); c.fsm.go('approach'); } else if (c === g.warden) { c.alert = 1; c.goal = [p.x, p.y]; if (c.fsm.name !== 'hunt') c.fsm.go('follow'); } else if (c === g.tracker) { c.goal = [p.x, p.y]; c.fsm.go('cast'); } g.audio.play('floorcreak', { vol: 1, pos: B(...q, .1), ref: 2.4 }); return true;
  }
  /** Somewhere to step out from: near, reachable, and out of sight until he does. */
  corner(min, max) { return this.#nook(min, max) || this.#nook(Math.max(min, 4), Math.max(max, 7.5), true); }
  /** open: a room with nothing to stand behind. Then it is the dark at the edge of what you can see. */
  #nook(min, max, open) { const { g } = this, p = g.player, P = g.world.phys; let best = null, k = 99; for (let i = 0; i < 70; i++) { const a = rand(0, 6.28), d = rand(min, max), x = p.x + Math.cos(a) * d, y = p.y + Math.sin(a) * d; if (!P.free(x, y) || P.near(x, y, .3) || (open ? (Math.cos(p.yaw) * (y - p.y) - Math.sin(p.yaw) * (x - p.x)) / d > .3 : P.sees(p.x, p.y, x, y, 1.6))) continue; const L = P.path(x, y, p.x, p.y); if (!L.length) continue; let n = 0; for (let j = 1; j < L.length; j++) n += Math.hypot(L[j][0] - L[j - 1][0], L[j][1] - L[j - 1][1]); if (n > max * 1.7) continue; /* rather in front of you than behind */ const f = (-(x - p.x) * Math.sin(p.yaw) + (y - p.y) * Math.cos(p.yaw)) / d, s = n - f * 2.5; if (s < k) { k = s; best = [x, y]; } } return best; }
  #far(c) { const { g } = this, P = g.world.phys, [x, y] = c.xy; for (let i = 0; i < 50; i++) { const a = rand(0, 6.28), d = rand(6, 11), q = [x + Math.cos(a) * d, y + Math.sin(a) * d]; if (P.free(...q) && Math.hypot(q[0] - g.player.x, q[1] - g.player.y) > 6 && P.path(x, y, ...q).length) return q; } return null; }
  #sting() { const { g } = this; g.audio.hush(.2); g.audio.play('sting', { vol: .7 }); g.player.shake = Math.max(g.player.shake, .5); g.menace.strike(.5); }
  // when nothing is ---------------------------------------------------------------------------------------------------------
  /** You asked where he was. He walks out from round the corner, and then he is in your face. He cannot hurt you: this one is a present. */
  #corner(id) {
    const { g } = this, J = g.jumps, s = g.santa, p = g.player; if (this.walk || g.bench.active || !p.canMove || p.look || p.override || p.rush || J.busy || s.visible || g.choir.on || g.haunt.active || g.hiding.active || !this.#rest('corner', 45)) return false; const q = this.corner(2.6, 6.5); if (!q) return this.#behind(id); this.#hush(14); J.busy = true;
    const was = { form: s.form, hunch: s.hunch, hunchT: s.hunchT, jaw: s.jaw, reach: s.reach, reachT: s.reachT, twitch: s.twitch, speed: 0, look: s.look }, run = id !== 'where', L = g.world.phys.path(...q, p.x, p.y); let at = q, i = 1, gone = false, step = 0; const end = this.walk = J.now = () => { if (gone) return; gone = true; this.walk = null; J.now = null; J.busy = false; if (Math.hypot(s.root.position.x - at[0], s.root.position.z + at[1]) < .05) { s.stop(); Object.assign(s, was); s.visible = false; } };
    s.stop(); Object.assign(s, { form: run ? 'monster' : 'human', hunch: run ? 1 : 0, hunchT: run ? 1 : 0, reachT: run ? 1 : 0, jaw: run ? .5 : 0, twitch: 0 }); s.look = { ...was.look, w: 1, max: 1.4, speed: 9, target: () => g.r.camera.position }; s.at(q[0], -q[1], Math.atan2((L[1]?.[0] ?? p.x) - q[0], q[1] - (L[1]?.[1] ?? p.y))); s.root.position.y = 0; s.visible = true; g.audio.hush(1.2, .1, 1); g.audio.play('floorcreak', { vol: 1, pos: B(...q, .1), ref: 2.4 }); let seen = false, t0 = g.t, last = g.t;
    g.on('corner', () => {
      if (gone) return true; if (Math.hypot(s.root.position.x - at[0], s.root.position.z + at[1]) > .05) { gone = true; this.walk = J.now = null; J.busy = false; return true; } const dt = Math.min(.05, g.t - last); last = g.t; if (g.t - t0 > 14) { end(); return true; } while (L[i] && Math.hypot(L[i][0] - at[0], L[i][1] - at[1]) < .15) i++; const to = L[i] || [p.x, p.y], d = Math.hypot(to[0] - at[0], to[1] - at[1]), near = Math.hypot(p.x - at[0], p.y - at[1]), v = run ? 4.4 : seen ? 1.15 : 1.7, m = Math.min(d, v * dt);
      if (d > 1e-3) at = [at[0] + (to[0] - at[0]) / d * m, at[1] + (to[1] - at[1]) / d * m]; s.at(at[0], -at[1]); s.face(to[0], -to[1], 8, dt); s.speed = v; s.ph += v * dt / s.stride * Math.PI; const k = Math.floor(s.ph / Math.PI); if (k !== step) { step = k; g.bus.emit('santaStep', s); } if (!seen && g.onScreen(s.world('head'), .72)) { seen = true; g.audio.play('stingSoft', { vol: .9 }); if (!run) g.say('santa', this.#line(HUNT.where, 'where')); }
      if (near < (run ? 1.9 : 2.1) || !L[i] && near < 2.4) { const yaw = p.yawTo(at[0], at[1]), face = g.onScreen(s.world('head'), .3), scare = g.store.settings.jumps; end(); p.torch.glitch = .3; if (!scare) return true; J.t = 0; /* in your face if there is room for him there, and if not your head is turned to where he is */ const loom = w => J.loom('called', { who: ['santa'], yaw: w }); loom(face ? yaw : p.yaw).then(ok => ok || loom(yaw)).then(ok => { if (!ok) J.behind = 10; }); return true; } return false;
    }, () => { }); return true;
  }
  /** The light goes. When it comes back there is nothing there, unless you turn round. */
  #behind(id) { const { g } = this, p = g.player; if (g.bench.active || !this.#rest('behind', 30)) return false; this.#hush(12); p.torch.glitch = 1.5; if (g.power) g.light.flicker('ABC', 'off', .9); g.audio.hush(1.4, .05); g.wait(1.1).then(() => { g.audio.play('breathOut', { vol: 1, rate: .75, pos: B(p.x + Math.sin(p.yaw) * .6, p.y - Math.cos(p.yaw) * .6, 1.3), ref: 1.2 }); return g.wait(.8); }).then(() => { g.jumps.behind = 14; if (!g.hud.talking) this.voice.near(this.#line(HUNT[id] || HUNT.brave, id)); }); return true; }
  #quack() { const { g } = this, p = g.player; if (!this.#rest('quack', 20)) return false; const a = p.yaw + Math.PI + rand(-.8, .8); this.#hush(8); g.audio.play('quack', { vol: .7, pos: B(p.x - Math.sin(a) * 5, p.y + Math.cos(a) * 5, .3), ref: 3, delay: .9 }); return true; }
  // by day ------------------------------------------------------------------------------------------------------------------
  #boss(id) { const { g } = this; if (this.day > 0) return true; this.day = 11; this.#hush(9); g.wait(.6).then(() => { if (g.santa.visible && !g.hud.talking) g.say('santa', this.#line(BOSS[id] || BOSS.any, 'boss')); }); return true; }
  #crew(k, id, m) {
    const { g } = this, D = CREW[k], e = g.elves[k]; if (this.day > 0 || g.gags.busy || g.frights.busy) return true; const q = id === 'rude' && m.him || id === 'threat' ? 'cheek' : id; if (id === 'knock' && D.who) { this.knock = 1; this.by = k; this.until = g.t + 14; } this.day = 5; this.#hush(7); this.#answer(k, e, this.#line(D[q] || (g.mic.top > .75 ? D.loud : D.any), k + q)); if (q === 'rude' || q === 'cheek') g.store.tell({ rude: (g.store.tale.rude || 0) + 1 }); return true;
  }
  /** They look up from the bench to say it, and then they do not. */
  async #answer(k, e, t) { const { g } = this, w = e.look.w; await g.wait(rand(.35, .7)); if (!e.visible || g.hud.talking) return; e.look = { ...e.look, w: 1, target: () => g.r.camera.position }; await g.say(k, t); await g.wait(.3); if (e.look.w === 1) e.look.w = w; }
  #punchline() {
    const { g } = this, by = this.by, two = this.knock === 1; if (g.t > this.until) { this.knock = 0; return false; } this.knock = two ? 2 : 0; this.until = g.t + 14; this.#hush(9); g.wait(.4).then(async () => { if (by === 'santa') { if (!this.voice.santa) return; if (two) return this.voice.tell('Who?'); g.audio.play('santaLaugh', { vol: .9, pos: g.santa.world('head'), ref: 4 }); await g.wait(1.6); return this.voice.tell('Very good. Now hold still.'); } const e = g.elves[by]; if (e.visible) await g.say(by, CREW[by][two ? 'who' : 'end'][0]); }); return true;
  }
  /** Bringing it up again, when you had stopped thinking about it. */
  recall(who) { const w = this.wished, [a, b, c] = RECALL[who]; return !w ? null : w.kind === 'crate' ? c : a + w.kind + b; }
  /** What they do when there are no words, only that somebody spoke. */
  spoke(id) { return this.act(SAME[id] || id || null); }
  update(dt) { this.day -= dt; if (this.knock && this.g.t > this.until) this.knock = 0; }
}
