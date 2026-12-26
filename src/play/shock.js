/** What all the loud moments are made of. Quiet first, then too much, then nothing at all. */
import { rand } from '../core/util.js';
/** Not a slide: it is in one place, and then it is in a nearer one, with nothing in between. */
export const jerk = (k, n = 4) => k >= 1 ? 1 : Math.floor(k * n) / n + .06 * k;
/** Everything stops, even the room. Somebody lets a breath go. */
export async function dread(g, sec) { g.audio.hush(sec + .1, 0, .6); g.audio.play('riser', { vol: .30, rate: 1.05 / Math.max(.35, sec), wet: 0 }); await g.wait(sec); }
/** big 0..1. The picture jumps in at the same moment as the noise does. */
export function hit(g, { big = 1, cry = [], pos, zoom = 20 } = {}) {
  const { audio, player: p } = g; big *= .5 + .5 * g.heat; zoom *= .55 + .45 * g.heat; audio.hush(.04); audio.play('slam', { vol: .62 + .28 * big, wet: .08 }); audio.play('shriek', { vol: .42 + .36 * big, rate: rand(.9, 1.12), wet: .16 }); audio.play('subdrop', { vol: .5 }); for (const [n, o] of cry) audio.play(n, pos ? { ...o, pos, ref: 2.5 } : o);
  p.shake = Math.max(p.shake, 1 + .35 * big); p.kick(-1.1, 1.9, Math.random() < .5 ? 1.6 : -1.6); p.zoom = zoom; g.menace.strike(.8);
}
/** A head that cannot keep still. r is what to shake, and how hard. */
export const shiver = (r, t, k) => { const q = Math.floor(t * 24); r.z = Math.sin(q * 91.7) * .10 * k; r.x = Math.sin(q * 47.3) * .05 * k; };
