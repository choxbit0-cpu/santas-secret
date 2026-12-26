/** The tunes themselves are played by the machines in the building. This is for when no machine is on, and one plays anyway:
 *  a few bars, a long way off, and it always stops before the end. More often every shift, and more out of tune. */
import { B, rand } from '../core/util.js';
import { HUNTERS } from './Baubles.js';
export class Score {
  constructor(g) { this.g = g; this.t = rand(25, 50); this.on = null; }
  update(dt) {
    const { g } = this, a = g.audio, H = g.heat, p = g.player; a.age = H; if (g.state !== 'play' || !a.ready) return; const hunted = HUNTERS.some(([k]) => g[k].active && /hunt|chase|follow|caught/.test(g[k].fsm?.name || ''));
    if (this.on) { if (a.tune !== this.on) { this.on = null; return; } if (hunted || (this.left -= dt) < 0 || g.hud.talking) { if (hunted) a.music(null); else a.windDown(1.6); this.on = null; } return; }
    if (a.tune || hunted || H < .25 || g.hud.talking || g.world === g.areas.yard || (g.power && g.elves.marnie.visible)) return; if ((this.t -= dt) > 0) return; this.t = rand(35, 75) * (1.7 - .8 * H); const w = rand(0, 6.28), d = rand(7, 11);
    a.music(Math.random() < .5 ? 'halls' : 'merry', { vol: .15 + .09 * H, speed: .62, pitch: -4 - 3 * H, i: 0, pos: B(p.x + Math.cos(w) * d, p.y + Math.sin(w) * d, 1.6) }); this.on = a.tune; this.left = rand(6, 13);
  }
}
