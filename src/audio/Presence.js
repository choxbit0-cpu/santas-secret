/** Everything that hunts you is alive, and can be heard to be. Each has its own breath, its own temper and its own way of having found you.
 *  Listens to the event bus and looks at what each of them is doing. Changes only the sound, never the rules. */
import { B, clamp, rand } from '../core/util.js';
const CAST = [['stalker', 'santa'], ['warden', 'santa'], ['tracker', 'santa'], ['hunter', 'santa'], ['sentry', 'nut'], ['clock', 'proto']], SANTA = ['stalker', 'warden', 'tracker', 'hunter'];
export class Presence {
  constructor(g) {
    this.g = g; this.a = g.audio; this.clear(); const b = g.bus, found = (who, cool = 13) => () => this.found(who, cool);
    b.on('spotted', found('santa')); b.on('wardenSees', found('santa')); b.on('nutChase', found('nut')); b.on('protoSees', found('proto')); b.on('allfours', s => { if (s.visible && this.cool.santa < 7) this.found('santa', 16, .8); });
    b.on('stunned', () => { for (const k of SANTA) if (g[k].active) return this.#cry('santa', .55, 1.25); if (g.sentry.active) this.#cry('nut', .5, 1.2); else if (g.clock.active) this.#cry('proto', .5, 1.2); });
    b.on('santaStep', s => { if (!s.galT || !s.visible) return; this.a.play('santaHand', { vol: .95, rate: rand(.9, 1.1), pos: s.root.position.clone(), ref: 2.8 }); if (this.odd = !this.odd) this.#from(s, 'santaPant', { vol: .85, rate: rand(.92, 1.08), ref: 3 }); });
    b.on('held', () => this.a.play('gasp', { vol: .8, wet: .05 })); b.on('fright', () => this.a.hush(.5, .25));
  }
  clear() { this.next = { santa: 1, nut: 1, proto: 4, old: 5, choir: 2, you: 0 }; this.cool = { santa: 0, nut: 0, proto: 0 }; this.gasp = 0; this.laugh = 9; this.out = false; this.still = 0; }
  #from(body, n, o = {}) { return this.a.play(n, { ref: 2.2, follow: () => body.visible ? body.world('head') : null, ...o }); }
  #cry(who, vol, rate = 1) { const { g } = this, [n, b] = { santa: ['santaRoar', g.santa], nut: ['nutScream', g.nut], proto: ['protoScream', g.proto] }[who]; if (b.visible) this.#from(b, n, { vol: vol * (who === 'nut' ? 1.9 : who === 'proto' ? 1.25 : 1.15), rate: rate * rand(.96, 1.04), ref: 5.5, roll: .9, wet: .8 }); }
  /** The room goes quiet. You breathe in. Then it lets you know. */
  found(who, cool = 13, vol = 1) { if (this.cool[who] > 0) return; const { g } = this; this.cool[who] = cool; this.a.hush(.42, .05); if (this.gasp <= 0) { this.gasp = 11; this.a.play('gasp', { vol: .5, wet: .04, delay: .05 }); } const id = this.id = {}; g.timer(.40, () => { if (this.id === id && g.state === 'play') this.#cry(who, .72 * vol); }); }
  update(dt) {
    const { g, a } = this; if (!a.ready || g.state !== 'play') return; const T = this.next, p = g.player; for (const k in T) T[k] -= dt; for (const k in this.cool) this.cool[k] -= dt; this.gasp -= dt; const held = k => g.baubles.held(g[k]); { let k = 0; for (const [n, b] of CAST) if (g[n].active && g[b].visible) k = Math.max(k, clamp(1 - (g[n].dist() - 2) / 9)); a.close(k); }
    // Santa: in, out, and a wait that is slightly too long
    const ai = SANTA.find(k => g[k].active && !held(k)), s = g.santa; if (ai && s.visible) {
      const c = g[ai], d = c.dist(), st = c.fsm.name; this.laugh -= dt; if (s.form !== 'monster') { if (T.santa <= 0 && d < 4.5) { this.#from(s, st === 'listen' || st === 'search' ? 'santaSniff' : 'santaOut', { vol: .30, rate: 1.12, ref: 1.4 }); T.santa = rand(3.2, 4.6); } }
      else if (!s.galT && T.santa <= 0) { if (/listen|search|lost|cast|prowl/.test(st) && Math.random() < .55) { this.#from(s, 'santaSniff', { vol: 1.6, rate: rand(.85, 1.02) }); T.santa = rand(1.3, 2.2); } else { const near = clamp(1 - d / 9); this.out = !this.out; this.#from(s, this.out ? 'santaOut' : 'santaIn', { vol: 1.0 + .5 * near, rate: rand(.92, 1.04) * (1 + .22 * near), ref: 2.4 }); T.santa = (this.out ? 2.1 + rand(.1, .9) * (1 - near) : 1.15) / (1 + .22 * near); } }
      if (this.laugh <= 0 && s.form === 'monster' && d > 7 && !s.talk) { this.laugh = rand(26, 44); this.#from(s, 'santaLaugh', { vol: .8, ref: 4.5, wet: 1 }); T.santa = 4.8; }
    }
    // the Nutcracker: works while it walks. When they stop there is a second sound underneath
    if (g.sentry.active && g.nut.visible && !held('sentry')) { const c = g.sentry, hot = /chase|hunt|drag/.test(c.fsm.name); this.still = c.walking ? 0 : this.still + dt; if (T.nut <= 0) { if (hot) { this.#from(g.nut, 'nutGrind', { vol: 1.3, rate: rand(.9, 1.15), ref: 2.6 }); T.nut = rand(.9, 1.5); } else if (this.still > .7) { this.#from(g.nut, 'nutBreath', { vol: 1.3, rate: rand(.92, 1.04), ref: 1.9 }); T.nut = 2.5; } else if (/seek|search/.test(c.fsm.name)) { this.#from(g.nut, 'nutGrind', { vol: .8, rate: .85 }); T.nut = rand(2.4, 4); } } } else this.still = 0;
    // the Prototype: other people's words, only while it is slack
    if (g.clock.active && g.proto.visible && !held('clock') && T.proto <= 0) { const quiet = /rest|creep|lean/.test(g.clock.fsm.name); if (quiet) { this.#from(g.proto, 'protoSay', { vol: .62, rate: rand(.86, 1.02), ref: 2.4, wet: .8 }); T.proto = rand(9, 17); } else T.proto = 2; }
    if (g.haunt.active && g.old.visible && T.old <= 0) { this.#from(g.old, 'oldHum', { vol: .5, rate: rand(.92, 1), ref: 2.4, wet: .9 }); T.old = rand(13, 24); }
    // the choir: the nearest one you are not looking at tries to say something
    if (g.choir.on && p.enabled && T.choir <= 0) { let best = null, bd = 6.5; for (const e of g.choir.pool) { if (!e.o.visible || e.unseen < .3) continue; const d = Math.hypot(e.x - p.x, e.y - p.y); if (d < bd) { bd = d; best = e; } } if (best) { a.play('choirHum', { vol: .55, rate: rand(.88, 1.1), pos: B(best.x, best.y, 1), ref: 1.5 }); T.choir = rand(2.6, 5); } else T.choir = .4; }
    // you
    if (T.you <= 0 && p.enabled && !p.hidden && p.stam < .55) { a.play('pant', { vol: .12 + .5 * (.55 - p.stam), rate: rand(.94, 1.08), wet: .03 }); T.you = .62 + p.stam * .5; }
  }
}
