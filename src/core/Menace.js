/** Works out how close the danger is and drives the fear shader with it. Changes only the picture, never the rules. */
import * as THREE from 'three';
import { clamp, damp } from './util.js';
const CAST = [['stalker', 'santa', 1], ['warden', 'santa', 1], ['tracker', 'santa', 1], ['hunter', 'santa', 1], ['sentry', 'nut', 1], ['clock', 'proto', 1], ['haunt', 'old', .4]], NEAR = 1.6, FAR = 10;
export class Menace {
  constructor(g) { this.g = g; this.d = 0; this.see = 0; this.beat = 0; this.jolt = 0; this.away = 0; this.rest = 0; this.at = new THREE.Vector2(.5, .5); g.bus.on('caught', () => this.strike(1)); }
  /** A single red lurch. Rare on purpose, and never when flashing lights are off. */
  strike(k) { if (this.rest > 0 || !this.g.store.settings.flashes) return; this.rest = 9; this.jolt = k; }
  update(dt) {
    const { g } = this, s = g.store.settings, u = g.r.dread.u, on = g.state === 'play', v = new THREE.Vector3(); let near = 0, seen = null, best = 0;
    if (on) for (const [ai, body, w] of CAST) {
      const a = g[ai], b = g[body]; if (!a.active || !b.visible) continue; const d = a.dist(), k = clamp((FAR - d) / (FAR - NEAR)) * w * (ai === 'clock' && a.fsm.name === 'rest' ? .4 : 1); b.world('head', v); const eye = k > 0 && g.onScreen(v, .5);
      /* through a wall it is only a feeling. Where it is stays for your ears to work out */
      near = Math.max(near, k * (eye ? 1 : .5)); if (eye && k > best) { best = k; seen = v.clone(); }
    }
    if (seen) { if (this.away > 12 && best > .5) this.strike(.7); this.away = 0; const q = seen.project(g.r.camera); this.at.set(q.x * .5 + .5, q.y * .5 + .5); } else this.away += dt;
    const busy = g.bench.active || g.repair.active || g.board.active || g.stock.active, want = on ? Math.max(near * near * .35 + near * .65, clamp((g.fear - .3) * .6)) * (busy ? .35 : g.hiding.active ? .7 : g.player.enabled ? 1 : .6) : 0;
    this.d = damp(this.d, want, want > this.d ? 2.4 : .9, dt); this.see = damp(this.see, seen ? best : 0, 5, dt); this.rest = Math.max(0, this.rest - dt); this.jolt = Math.max(0, this.jolt - dt * 3.2); if (g.audio.beat) { g.audio.beat = false; this.beat = 1; } this.beat *= Math.exp(-dt * 5);
    const K = s.dread; u.uT.value = g.t % 500; u.uMurk.value = g.light.worn * (g.world === g.areas.yard ? .6 : 1) * Math.min(1, K * 1.4); u.uD.value = this.d * K; u.uSee.value = this.see; u.uAt.value.copy(this.at); u.uBeat.value = s.flashes ? this.beat : 0; u.uJolt.value = this.jolt * K; u.uWarp.value = s.bob ? 1 : .25; u.uKeep.value = clamp(this.d * 1.5) * .8 * K;
    const D = g.r.dread, was = D.enabled; if (!was || g.fd.v > .95) D.wipe = true; D.enabled = K > 0 && (u.uMurk.value > .01 || u.uD.value > .01 || this.jolt > 0);
  }
}
