/** What Santa does with himself when nobody has told him to do anything. None of it changes where he is or what he knows.
 *  His face stays on you after the rest of him has turned to go. Looked at, he stops breathing and his head begins to tilt. */
import { clamp, damp } from '../core/util.js';
const HUNTS = ['stalker', 'warden', 'tracker', 'hunter'];
export function manner(g, dt) {
  const s = g.santa, M = s.man ??= { w: 0, side: 1, met: 0 }; if (!s.visible || g.state !== 'play') { s.owl = 0; s.cock = 0; s.waveT = 0; s.held = 0; M.w = 0; return; }
  const p = g.player, [x, y] = [s.root.position.x, -s.root.position.z], d = Math.hypot(x - p.x, y - p.y), ai = HUNTS.find(k => g[k].active), still = s.speed < .15 && s.kneelT < .1, seen = p.enabled && d < 11 && g.onScreen(s.world('head'), .82), back = ((p.x - x) * Math.sin(s.root.rotation.y) - (p.y - y) * Math.cos(s.root.rotation.y)) / Math.max(d, .1) < .1;
  // walking away. The neck should not allow it
  const leave = !ai && p.enabled && s.route && back && d > 1.6 && d < 10; if (leave && !M.kept) M.kept = { ...s.look }; if (leave) Object.assign(s.look, { w: 1, speed: 2.2, target: () => g.r.camera.position }); else if (M.kept) { s.look = M.kept; M.kept = null; } s.owl = leave || (ai && s.look.w > .5) ? 2.35 : 0;
  // being looked at
  const watch = seen && still && s.look.w > .5 && (ai || !g.audio.busy); if (watch) { if (!M.w) M.side = Math.random() < .5 ? -1 : 1; M.w += dt; } else M.w = 0; s.cock = damp(s.cock || 0, watch ? M.side * clamp((M.w - .8) * .24, 0, .92) : 0, watch ? 5 : 14, dt); s.held = damp(s.held || 0, watch ? 1 : 0, 4, dt);
  // in the dark, before he has started, he waves
  s.waveT = s.form === 'human' && ai === 'stalker' && /watch|held/.test(g.stalker.fsm.name) && d > 3 ? 1 : M.wave ? 1 : 0;
}
