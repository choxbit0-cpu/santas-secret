/** How much of a noise is left by the time it reaches somebody. Footsteps and machines keep their own simple rule.
 *  A voice is whole for four metres, gone by thirteen, and a wall takes nearly half of it. */
import { clamp } from '../core/util.js';
export function reach(g, [x, y], n) { if (!n.voice) return n.loud; const d = Math.hypot(x - n.x, y - n.y); return n.loud * clamp(1 - (d - 4) / 9) * (d < 1.5 || g.world.phys.sees(x, y, n.x, n.y, 2) ? 1 : .55); }
/** 2 heard, 1 half heard: something, somewhere over there, 0 not at all. */
export function heard(g, at, n) { const d = Math.hypot(at[0] - n.x, at[1] - n.y), R = reach(g, at, n) * 7.5 * g.level.ears; return d <= R ? 2 : d <= R * 2.1 && n.loud > .3 ? 1 : 0; }
