/** The Long Night: no story, one life, a different night every time. Bells ring somewhere in the stores; each one found makes a
 *  noise and makes the night worse. Twelve bring the morning. */
import { B, rand } from '../core/util.js';
import { Shift } from './Shift.js';
import { ROUNDS } from './Shift2.js';
import { Shiny, spot } from '../play/Baubles.js'; import { SHELVES } from '../world/Crates.js';
export const DAWN = 12;
const LIVE = 2, NUT = [[5.05, 5.25], [5.05, -1.1], [11.8, -1.0], [5.05, 1.2], [-2.0, .9], [-2.0, -5.0], [5.05, -7.4]];
/** One of these is drawn for each night. */
const TWISTS = {
  plain: ['He is humming tonight.', () => {}], early: ['The Nutcracker is up early.', n => { n.nutAt = 0; }], wound: ['He has been wound twice.', n => { n.fast = 1.12; }], cold: ['Somebody left the torch out in the cold.', n => { n.g.drain = 42; }], glass: ['Somebody has dropped a box of baubles.', n => { n.glass = 4; }], sweets: ['There were peppermints under the pillow.', n => { n.g.pockets.add('mint', 2, true); }], lamps: ['The lamps are on. They will not stay on.', n => { n.lamps = true; }], choir: ['The others are out of bed.', n => { n.choirAt = 1; }], toys: ['The soldiers are already wound.', n => { n.g.pockets.add('soldier', 1, true); }],
};
export class LongNight extends Shift {
  no = 6;
  get best() { return { n: 0, runs: 0, wins: 0, time: 0, ...this.g.store.progress.night }; }
  leave() { const { g } = this; g.choir.end(); g.hiding.reset(); g.crates.clear(); for (const a of ['warden', 'sentry']) g[a].end(); g.stock.reset(); g.nut.visible = false; g.pockets.load(null); g.pockets.enable(false); g.hud.tally(null); this.bells?.forEach(b => b.hide()); g.elves.taken.visible = false; g.r.scene.fog.density = .02; }
  async run() {
    const { g } = this, { player: p, hud, audio, light, santa, warden, sentry } = g; g.shifts[2].reset('night', { slots: [{ id: 'mint', n: 1 }, { id: 'soldier', n: 1 }], papers: [] }); g.inter.list.clear(); const w = g.world; for (const d of ['cage', 'booth', 'dorm', 'stores']) w.open(d, .01); w.phys.rebuild(); g.crates.place(SHELVES); g.hiding.offer(); this.bells ??= Array.from({ length: LIVE }, () => new Shiny(g, '#e8b93c', .085)); this.bells.forEach(b => { b.hide(); b.due = 0; b.ring = rand(1, 4); });
    Object.assign(this, { n: 0, t: 0, fast: 1, nutAt: 5, choirAt: 8, glass: 2, lamps: false, over: false, lost: 0, seen: 0, hot: false, spare: g.store.level < 2 }); g.drain = 80; const keys = Object.keys(TWISTS).filter(k => k !== this.was), k = this.was = keys[Math.floor(rand(0, keys.length))]; TWISTS[k][1](this); g.baubles.begin(this.glass);
    p.place(-8.1, 3.3, Math.PI); p.torch.has = p.torch.on = true; light.snap(this.lamps ? 'late' : 'dark'); audio.scape('night', 1); audio.play('bell', { vol: .5, rate: .6 }); hud.card('The Long Night', [TWISTS[k][0], `Find ${DAWN} bells. Listen for them.`]); g.fade(1, 0); await g.wait(1.9); hud.card(); g.fade(0, .6); p.enabled = true; g.setFear(.15);
    w.L.tips.forEach(([x, y], i) => g.inter.add('tip' + i, { pos: B(x, y, 1.2), r: .8, reach: 1.9, text: 'Pull the rack over', when: () => !w.fallen[i], on: () => { for (const [ai, b] of [[warden, santa], [sentry, g.nut]]) if (ai.active && Math.hypot(ai.xy[0] - x, ai.xy[1] - y) < 2.7) g.timer(.7, () => g.baubles.stun(ai, b, 1.6)); w.topple(i, g); } }));
    warden.patrol(ROUNDS, Math.floor(rand(3, ROUNDS.length - 2))); warden.dull = .5; hud.tally(0, DAWN); if (!this.nutAt) this.#nut();
    await this.#loop();
  }
  async #loop() { while (this.n < DAWN) { const dt = await this.tick(); this.t += dt; this.#ring(dt); this.#him(dt); } await this.#dawn(); }
  /** Once a night he only puts you back to bed. It costs two bells. */
  async #again1() {
    const { g } = this, { player: p, hud, audio, light, santa: s, warden, sentry } = g, nut = this.n >= this.nutAt; this.spare = false; g.cancel(); hud.hint(''); g.hiding.reset(); g.inter.remove('unhide'); p.rush = false; warden.end(); sentry.end(); await this.scare(); hud.card('Back to bed', ['He will only do that once tonight.', this.n ? 'Two of the bells have gone out.' : 'Listen before you move.']); this.n = Math.max(0, this.n - 2); hud.tally(this.n, DAWN); this.hot = false; this.lost = this.seen = 0;
    Object.assign(s, { form: 'human', hunch: .12, hunchT: .12, reach: 0, reachT: 0, jaw: 0, twitch: 0, speed: 0 }); g.nut.visible = false; g.nut.rest(); await g.wait(3.4); hud.card(); Object.assign(p, { look: null, override: false, canMove: true, hideArm: false, hidden: null, shake: 0, stam: 1, tired: false, offerT: 0 }); p.place(-8.1, 3.3, Math.PI); p.torch.has = p.torch.on = true; p.torch.charge = Math.max(p.torch.charge, .8); g.face(0); light.snap(this.n > 6 ? 'hunt' : 'dark'); audio.scape('night', 1); g.setFear(.15); warden.patrol(ROUNDS, Math.floor(rand(3, ROUNDS.length - 2))); warden.dull = Math.min(1.2, .5 + this.n * .06); if (nut) this.#nut(); if (this.n >= this.choirAt) this.#choir(); g.fade(1, 0); g.fade(0, .8); p.enabled = true; await this.#loop();
  }
  #nut() { const { g } = this; if (g.sentry.active) return; const far = NUT.map(([x, y], i) => [Math.hypot(x - g.player.x, y - g.player.y), i]).sort((a, b) => b[0] - a[0])[0][1]; g.sentry.calm = .7; g.sentry.patrol(NUT, far); g.audio.play('ratchet', { vol: 1, rate: .5, pos: B(...NUT[far], 1), ref: 5 }); }
  /** Five of them, as far from you as the stores allow. */
  #choir() { const { g } = this, L = []; for (let k = 0; k < 60 && L.length < 5; k++) { const at = spot(g, L.map(([x, y]) => ({ x, y })), 6, 2.5); if (at) L.push(at); } g.choir.begin(L, { hold: 1, loud: 1.4, pace: 1.35, near: 14 }); g.audio.play('woodfit', { vol: .8, rate: .7 }); }
  #ring(dt) {
    const { g } = this, p = g.player; for (const b of this.bells) {
      if (!b.o.visible) { if ((b.due -= dt) > 0) continue; const at = spot(g, this.bells.filter(q => q.o.visible), 6.5, 6); if (at) { b.put(...at); b.ring = .4; } continue; }
      b.tick(g.t); if ((b.ring -= dt) <= 0) { b.ring = rand(2.6, 4.2); g.audio.play('sleighbell', { vol: .55, rate: 1.5, pos: B(b.x, b.y, .2), ref: 1.8, roll: 1.1 }); }
      if (Math.hypot(b.x - p.x, b.y - p.y) < .65) { b.hide(); b.due = 2.5; this.n++; g.audio.play('sleighbell', { vol: .9, rate: 1.2 }); g.audio.play('chime', { vol: .4, rate: 1 + this.n * .05 }); g.bus.emit('noise', { x: b.x, y: b.y, loud: .9 }); g.hud.tally(this.n, DAWN); this.#worse(); }
    }
  }
  /** What each bell costs. */
  #worse() {
    const { g } = this, n = this.n, say = t => { g.hud.hint(t); g.timer(4.5, () => g.hud.hint('')); }; g.warden.dull = Math.min(1.2, .5 + n * .06);
    if (n === this.nutAt) { this.#nut(); say('Something else has started walking'); } if (n === this.choirAt) { this.#choir(); say('They only move when you are not looking'); } if (n === 3 && this.lamps) { for (const q of 'ABC') g.light.flicker(q, g.r.flashes ? 'die' : 'off'); g.audio.play('breakerOff', { vol: .9 }); g.light.set('dark', 1.5); } if (n === 7) { g.light.set('hunt', .5); g.audio.play('below', { vol: .8 }); say('He knows you are up'); } if (n === 10) { g.player.torch.glitch = 1.2; g.audio.play('protoLaugh', { vol: .7 }); say('Two more'); } if (n === 11) this.#roused();
  }
  #roused() { const { g } = this, s = g.santa; this.hot = true; this.lost = 0; s.become(1.35); s.twitch = .6; g.audio.scape('hunt', .4); g.menace.strike(1); g.bus.emit('chase', 1); /* a moment to understand what you are looking at */ this.rise = 1.3; g.warden.hunt({ pace: .05 }); g.player.rush = true; g.player.tired = false; g.player.stam = Math.max(g.player.stam, .7); }
  /** Seen, he stops pretending. Out of sight for long enough, he puts his face back on. */
  #him(dt) {
    const { g } = this, W = g.warden, s = g.santa; if (!W.active) return; if (g.baubles.held(W)) { if (this.hot && !W.sees()) this.lost += dt * 1.6; return; } if (W.fsm.name === 'follow') { /* long enough to get round a corner, if you go now */ if (!this.seen) { g.hud.hint('He has seen you\nBreak his line of sight'); g.timer(3, () => g.hud.hint('')); } if ((this.seen += dt) > 1.1) { this.seen = 0; this.#roused(); } return; } this.seen = 0; if (W.fsm.name !== 'hunt') return; if (this.rise > 0 && (this.rise -= dt) <= 0) W.pace = (2.0 + this.n * .04) * this.fast; this.lost = W.sees() || W.dist() < 1.8 ? 0 : this.lost + dt; if (this.lost > 2.4 + this.n * .2) { this.hot = false; g.player.rush = false; s.become(1.8, 'human', { hunch: .12 }); s.twitch = 0; s.jaw = 0; s.reachT = 0; W.alert = 0; W.goal = [g.player.x + rand(-3, 3), g.player.y + rand(-3, 3)]; W.fsm.go('search'); g.audio.scape('night', 3); g.bus.emit('chase', 0); }
  }
  #note(win) { const b = this.best, t = Math.round(this.t); this.g.store.note({ night: { n: Math.max(b.n, this.n), runs: b.runs + 1, wins: b.wins + (win ? 1 : 0), time: win ? Math.min(b.time || 1e9, t) : b.time } }); return b; }
  async #again() { const { g } = this; const hit = g.until(() => g.input.hit('KeyE')); await hit; g.hud.card(); g.play('start', 6); }
  async #dawn() { const { g } = this, { player: p, audio, hud, light } = g; g.choir.end(); g.warden.end(); g.sentry.end(); g.santa.visible = g.nut.visible = false; this.bells.forEach(b => b.hide()); g.setFear(0); hud.tally(null); audio.scape('silent', .4); await g.wait(.8); light.set('glare', .8); for (const q of 'ABC') light.flicker(q, null); audio.play('breakerOn', { vol: .8 }); audio.play('bell', { vol: .6 }); await g.wait(2.6); p.enabled = false; g.fade(1, 1.6); const b = this.#note(true), t = Math.round(this.t); g.bus.emit('dawn'); await g.wait(1.7); hud.card('Morning', [`Twelve bells in ${clock(t)}.${b.time && b.time <= t ? ` Your quickest is ${clock(b.time)}.` : b.time ? ' That is your quickest.' : ''}`, 'He would like you to do it again tonight.', 'Press E for another night, or Esc to stop.']); await this.#again(); }
  async caught() {
    if (this.spare) return this.#again1(); const { g } = this, bells = this.n; const b = this.#note(false), nut = !g.sentry.active && g.sentry.fsm.name !== 'idle' && g.warden.active; g.cancel(); g.inter.list.clear(); g.hud.hint(''); g.hud.tally(null); this.bells.forEach(q => q.hide()); const who = nut ? g.nut : g.santa, s = who.root.position; g.warden.end(); g.sentry.end(); const p = g.player; p.yaw = p.yawTo(s.x, -s.z); g.nut.visible = false; await this.scare(); await g.wait(.5);
    g.hud.card(bells ? `${bells} ${bells === 1 ? 'bell' : 'bells'}` : 'Not one bell', [bells > b.n ? 'That is the furthest you have got.' : b.n ? `The furthest you have got is ${b.n}.` : 'They ring where they lie. Stand still and listen.', 'Press E for another night, or Esc to stop.']); await this.#again();
  }
  found() { return this.caught(); }
}
export const clock = t => `${Math.floor(t / 60)}:${String(t % 60).padStart(2, '0')}`;
