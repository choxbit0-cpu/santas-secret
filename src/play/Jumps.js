/** The loud ones. They live in the places that used to be safe: a locker, a paper, the light coming back on, the way you came.
 *  Rules: never while something is really after you, never over a voice, never twice the same way running, and with room to
 *  breathe in between. They cannot hurt you, make no noise that anything else can hear, and never take the controls away. */
import * as THREE from 'three';
import { B, rand, clamp, angDelta } from '../core/util.js';
import { HUNTERS } from './Baubles.js'; import { jerk, dread, hit, shiver } from './shock.js';
const g_ = J => J.g.heat, CHASE = /hunt|chase|follow|caught|drag|seek|search|face|stare/, V = new THREE.Vector3();
/** Who can do it. at: puts them d metres in front, k 0..1 how far into the lunge. */
const CAST = {
  santa: {
    body: g => g.santa.root, shake: g => g.santa.body.rotation,
    free: g => !g.santa.visible && !['stalker', 'warden', 'tracker', 'hunter'].some(k => g[k].active), from: 1.9, to: .90, cry: [['santaRoar', { vol: .85, wet: .3 }], ['cry', { vol: .5, wet: .2, delay: .05 }]],
    keep: g => { const s = g.santa; return { form: s.form, hunch: s.hunch, hunchT: s.hunchT, jaw: s.jaw, reach: s.reach, reachT: s.reachT, twitch: s.twitch, speed: s.speed, look: s.look }; },
    on(g) { const s = g.santa; s.stop(); Object.assign(s, { form: 'monster', hunch: 1.05, hunchT: 1.05, reach: 1, reachT: 1, twitch: 1.4, speed: 0, gal: 0, jaw: .3 }); s.look = { ...s.look, w: 1, max: 1.4, speed: 20, target: () => g.r.camera.position }; s.root.position.y = 0; s.visible = true; },
    at(g, x, y, k) { const s = g.santa, p = g.player; s.at(x, -y); s.face(p.x, -p.y, 1e3, 1); s.jaw = .3 + 1.2 * k; g.jumps.mark = s.root.position.clone(); if (!k) s.snap(); }, head: g => g.santa.world('head'), off(g, was, J) { const s = g.santa, ours = !J.mark || s.root.position.distanceToSquared(J.mark) < 1e-4; s.body.rotation.set(0, 0, 0); s.body.position.y = 0; if (ours) { Object.assign(s, was); s.visible = false; } else s.look = was.look; J.mark = null; },
  },
  taken: {
    body: g => g.elves.taken.root, shake: g => g.elves.taken.body?.rotation,
    free: g => !g.elves.taken.visible, from: 1.7, to: .46, cry: [['scream', { vol: .9, rate: 1.25, wet: .2 }], ['cry', { vol: .5, rate: 1.3, wet: .2 }]], on(g, J) { const e = g.frights.stand(g.player.x + 1, g.player.y); e.grab = 1; J.lent = e; },
    at(g, x, y, k) { const e = g.elves.taken, p = g.player; e.at(x, -y, Math.atan2(p.x - x, y - p.y)); e.root.rotation.x = .16 * k; if (!k) e.snap(); }, head: g => g.elves.taken.world('head'), off(g) { g.elves.taken.grab = 0; g.elves.taken.root.rotation.x = 0; g.frights.gone(); },
  },
  choir: {
    body: g => g.choir.pool[0].o,
    free: g => !g.choir.on && !g.choir.pool[0].o.visible, from: 1.6, to: .48, cry: [['protoCry', { vol: .8, rate: 1.35 }], ['cry', { vol: .6, rate: 1.45, wet: .2 }]], on(g) { g.choir.pool[0].o.visible = true; },
    at(g, x, y, k) { const o = g.choir.pool[0].o, p = g.player; o.position.copy(B(x, y, 0)); o.rotation.y = Math.atan2(p.x - x, y - p.y); o.rotation.z = Math.sin(g.t * 71) * .05 * k; }, head: g => V.copy(g.choir.pool[0].o.position).setY(.98).clone(), off(g) { const o = g.choir.pool[0].o; o.visible = false; o.rotation.z = 0; },
  },
};
const WHEN = { dash: .3, turn: .3, nape: .5, louvre: .3, bench: .5, paper: .5, light: .5, over: .5, spill: .5, closer: .8, dark: .55 };
export class Jumps {
  constructor(g) { this.g = g; this.past = []; this.cast = []; this.t = 40; this.last = ''; this.reset(); g.bus.on('landed', () => this.over()); g.bus.on('caught', () => { this.t = Math.max(this.t, 45); }); }
  reset() { this.busy = false; this.yaws = []; this.off = 0; this.wasOn = false; this.down = 0; this.idle = 0; this.inside = rand(6, 15); this.behind = 0; }
  /** Everything back where it was, whatever was going on. */
  stop() { this.now?.(); this.now = null; this.reset(); }
  begin() { this.stop(); this.t = Math.max(12, Math.min(this.t, rand(22, 45))); }
  /** Nothing is after you, nobody is speaking, and it has been long enough. */
  get ok() { const p = this.g.player; return p.enabled && !p.override && this.calm; }
  get calm() {
    const g = this.g, p = g.player; return g.store.settings.jumps && g.state === 'play' && !this.busy && this.t <= 0 && !p.look && !p.rush && !g.choir.on && !g.haunt.active && !g.frights.boss && g.fd.v < .05 && g.fd.t < .05 && g.fearT < .6 && !g.hud.talking
      && HUNTERS.every(([a]) => !g[a].active || (!CHASE.test(g[a].fsm?.name || '') && (g[a].dist?.() ?? 9) > 5));
  }
  /** Which of them have started happening yet. None on the first shift. */
  pick(kind) { return this.g.heat >= (WHEN[kind] ?? .5) && this.calm && !this.past.includes(kind); }
  /** Somebody who is not needed elsewhere, and not whoever it was last time if that can be helped. */
  #who(want) { const L = (want || Object.keys(CAST)).filter(k => CAST[k].free(this.g)); return L.find(k => !this.cast.includes(k)) || L[0]; }
  #room(yaw, d) { const p = this.g.player, P = this.g.world.phys, x = p.x - Math.sin(yaw) * d, y = p.y + Math.cos(yaw) * d; return P.sees(p.x, p.y, x, y, .9) && !P.near(x, y, .2); }
  #done(kind, who) { this.past = [kind, ...this.past].slice(0, 2); if (who) this.cast = [who]; this.t = rand(48, 95) * (2 - g_(this)); this.idle = 0; this.last = kind; this.g.bus.emit('jump', kind); }
  #hit(cry, o) { hit(this.g, { cry, ...o }); this.g.audio.play('gasp', { vol: .7, wet: .05, delay: .62 }); }
  /** A face, in yours. free: it need not have floor to stand on, there is a door between you. */
  async loom(kind, { who, free, wait = 0, style, hold = .42, yaw = this.g.player.yaw, over } = {}) {
    const { g } = this, p = g.player, k0 = this.#who(who), C = CAST[k0]; if (!C || (!free && !this.#room(yaw, C.to + .25))) return false; this.busy = true; this.#done(kind, k0); if (wait) { await dread(g, wait); if (!p.enabled || p.look || !C.free(g)) { this.busy = false; return false; } if (!free) yaw = p.yaw; if (!free && !this.#room(yaw, C.to + .25)) { this.busy = false; return false; } }
    /* it stands there first, about one time in two, and that is worse. Now and then the dark is not the end of it */ const way = this.way = style ?? (free ? 'rush' : ['rush', 'still', 'still', 'twice'][Math.floor(Math.random() * (g.heat > .5 ? 4 : 3))]), was = C.keep?.(g), look = { get x() { return C.head(g).x; }, get y() { return -C.head(g).z; }, get z() { return C.head(g).y; }, k: 18 }; C.on(g, this); let D = C.from; const c = g.r.camera.position, [x0, y0] = over ? [c.x, -c.z] : [p.x, p.y], put = k => { D = C.from + ((free && !over ? Math.max(.8, C.to) : C.to) - C.from) * k * k + (over ? .14 : 0); C.at(g, x0 - Math.sin(yaw) * D, y0 + Math.cos(yaw) * D, k); if (over) C.body(g).position.y = over; /* with a door in the way the light has to be on his side of it */ g.keyAt = C.head(g).lerp(g.r.camera.position, free && !over ? .22 : .55).add(new THREE.Vector3(0, free && !over ? -.34 : -.22, 0)); if (free && !over) g.key.intensity = 2.4; };
    const end = this.now = () => { if (over) C.body(g).position.y = 0; C.off(g, was, this); g.keyAt = null; g.face(0); if (p.look === look) p.look = null; this.now = null; }; put(0); if (!free && !over) p.look = look; g.face(1); const S = C.shake?.(g); if (way === 'still') { g.audio.hush(.5, 0); g.audio.play('bone', { vol: .5, rate: .8 }); const t1 = g.t, T = rand(.30, .55); await g.until(() => { put(0); if (S && g.t - t1 > T * .55) S.z = .34; return g.t - t1 > T; }); } this.#hit(C.cry); if (free && !over) for (let k = 0; k < 3; k++) g.audio.play('lockerRattle', { vol: 1, delay: k * .11 });
    const stay = async (sec, k = 1) => { const t = g.t; await g.until(() => { put(k); if (S) shiver(S, g.t, 1); return g.t - t > sec; }); }; await g.tween(.17, k => put(jerk(k, 3))); await stay(hold); const black = g.fd.t < .05; if (black) g.fade(1, 0); if (black && way === 'twice') { g.audio.hush(.7, 0); await g.wait(rand(.45, .8)); if (g.fd.t === 1) { g.fade(0, 0); this.#hit(C.cry, { big: .8, zoom: 27 }); await stay(.24, 1.06); g.fade(1, 0); } } end(); await g.wait(.16); if (black && g.fd.t === 1) g.fade(0, .55); this.busy = false; return true;
  }
  /** Something your size goes past in front of you, very fast, on its hands and feet if it is him. */
  async dash() {
    const { g } = this, p = g.player, P = g.world.phys, fx = -Math.sin(p.yaw), fy = Math.cos(p.yaw), at = (d, w) => [p.x + fx * d + fy * w, p.y + fy * d - fx * w], s = Math.random() < .5 ? 1 : -1; let a, b; /* as wide a run as there is floor for, straight across the way you are going */ const reach = (d, side) => { let w = 0; while (w < 2.8 && !P.near(...at(d, (w + .2) * side), .26) && P.sees(...at(d, 0), ...at(d, (w + .2) * side), .3)) w += .2; return w; };
    for (const d of [1.9, 2.6, 3.2, 2.1, 3.8, 4.6]) { if (P.near(...at(d, 0), .26) || !P.sees(p.x, p.y, ...at(d, 0), .5)) continue; const l = reach(d, s), r = reach(d, -s); if (l + r > 2.4) { a = at(d, l * s); b = at(d, -r * s); break; } } if (!a) return false;
    const who = this.#who(['santa', 'taken']); if (!who) return false; this.busy = true; this.#done('dash', who); const C = CAST[who], was = C.keep?.(g), yaw = Math.atan2(b[0] - a[0], a[1] - b[1]), body = who === 'santa' ? g.santa : g.elves.taken; C.on(g, this); if (who === 'santa') Object.assign(g.santa, { reach: 0, reachT: 0, gal: 1, jaw: .6 }); const end = this.now = () => { body.dash = 0; C.off(g, was, this); this.now = null; };
    g.audio.play('sting', { vol: .55 }); g.audio.play(who === 'santa' ? 'santaPant' : 'gasp', { vol: 1, rate: 1.2, pos: B(...a, 1), ref: 2.5 }); const n = 6; for (let k = 0; k < n; k++) g.audio.play(who === 'santa' ? 'stepBoot' : 'step' + g.world.surface(p.x, p.y), { vol: 1, rate: who === 'santa' ? 1.2 : 1.5, pos: B(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n, .1), ref: 2.6, delay: k * .085 }); p.shake = Math.max(p.shake, .6);
    let q = 0; const T = who === 'santa' ? .62 : .5, t0 = g.t; await g.until(() => { q = Math.min(1, (g.t - t0) / T); const x = a[0] + (b[0] - a[0]) * q, y = a[1] + (b[1] - a[1]) * q; body.at(x, -y, yaw); this.mark = body.root.position.clone(); body.root.rotation.x = who === 'santa' ? 0 : .3; if (who === 'santa') { g.santa.speed = 5; g.santa.gal = 1; } else body.dash = 1 + q * 16; return q >= 1; }); end(); this.busy = false; return true;
  }
  /** Lowering a paper. If there is a wall behind it, then it is behind you instead. */
  async paper() { if (!this.pick('paper') || Math.random() > .6) return; if (!await this.loom('paper')) this.behind = 12; }
  /** You have your head in a drawer. Something breathes on the back of your neck, and it waits for you to turn round. */
  async nape() { if (!this.pick('nape') || Math.random() > .35) return; const { g } = this, p = g.player, a = p.yaw + Math.PI, at = d => B(p.x - Math.sin(a) * d, p.y + Math.cos(a) * d, 1.1); this.past = ['nape', ...this.past].slice(0, 2); g.audio.hush(1.8, .1); await g.wait(.7); g.audio.play('floorcreak', { vol: .9, pos: at(1.1).setY(.1), ref: 1.5 }); await g.wait(.75); g.audio.play('breathOut', { vol: 1, rate: .75, pos: at(.45), ref: 1 }); this.behind = 7; }
  /** Over the bench in the dark, and it is waiting where you land. */
  over() { const { g } = this; if (g.power && g.elves.marnie.visible) return; if (this.pick('over') && Math.random() < .4) this.loom('over', { style: 'rush' }); }
  /** The locker is taken. Returns true if you did not get in. */
  async spill(i) {
    if (!this.pick('spill') || Math.random() > .4) return false; const { g } = this, p = g.player, [x, y, f] = g.world.L.lockers[i], e = g.frights.stand(x, y); if (!e) return false; this.busy = true; this.#done('spill', 'taken'); const end = this.now = () => { e.grab = 0; e.root.rotation.x = 0; e.root.position.y = 0; g.frights.gone(); this.now = null; };
    e.at(x + Math.sin(f) * .05, -(y - Math.cos(f) * .05), f + Math.PI); e.snap(); const head = { get x() { return e.world('head').x; }, get y() { return -e.world('head').z; }, get z() { return e.world('head').y; }, k: 9 }; p.look = head; g.world.locker(i, 1, .22); g.audio.play('lockerOpen', { vol: .7 }); await g.wait(.5); this.#hit(CAST.taken.cry); e.grab = 1; g.keyAt = B(x - Math.sin(f) * .5, y + Math.cos(f) * .5, 1.1); g.face(1);
    await g.tween(.42, k => { const d = .5 * k; e.at(x - Math.sin(f) * d, -(y + Math.cos(f) * d)); e.root.rotation.order = 'YXZ'; e.root.rotation.x = 1.42 * k * k; e.root.position.y = .1 * k; }); g.audio.play('drop', { vol: 1, rate: .7 }); g.face(0); g.keyAt = null; await g.wait(.5); if (p.look === head) p.look = null; const q = B(x - Math.sin(f) * 1.1, y + Math.cos(f) * 1.1, .2); await g.until(() => !g.onScreen(q, .55), 4); if (p.torch.on) p.torch.glitch = .3; end(); g.world.locker(i, 0, .5); this.busy = false; return true;
  }
  update(dt) {
    const { g } = this, p = g.player, T = p.torch; if (g.state !== 'play' || (!p.enabled && !g.bench.active)) return; this.t -= dt; this.behind -= dt; this.yaws.push([g.t, p.yaw]); while (this.yaws.length > 1 && g.t - this.yaws[0][0] > .7) this.yaws.shift(); if (!T.on) this.off += dt; const lit = T.on && !this.wasOn && this.off > 2.5; this.wasOn = T.on; if (T.on) this.off = 0; if (!g.hiding.active) this.inside = rand(6, 15); const b = g.bench, rose = b.active && this.down > 5 && (b.up || 0) > .55; this.down = b.active && (b.up || 0) < .15 ? this.down + dt : rose || !b.active ? 0 : this.down;
    // looking up from the bench: a face where the belt should be
    if (rose && this.pick('bench')) return void this.loom('bench', { who: ['taken', 'choir'], free: true, yaw: 0, over: .52 });
    if (!this.ok) return; if (this.t < 0) this.idle += dt; const night = !g.power || !g.elves.marnie.visible, free = !g.hiding.active && !b.active && !g.repair.active && !g.board.active && !g.stock.active && p.canMove;
    // through the louvres, once it has gone quiet out there
    if (g.hiding.active && p.hidden && (this.inside -= dt) < 0 && this.pick('louvre')) return void this.loom('louvre', { free: true, yaw: p.hidden.yaw, hold: .55, wait: rand(.9, 1.7) });
    if (!free) return; const turned = Math.abs(angDelta(this.yaws[0][1], p.yaw)) > 1.9; if (turned && (this.behind > 0 || (night && this.pick('turn') && Math.random() < .5))) { this.behind = 0; this.yaws.length = 0; return void this.loom('turn'); } if (turned) this.yaws.length = 0;
    if (lit && night && this.pick('light') && Math.random() < .6) return void this.loom('light', { style: 'still' }); if (night && this.idle > 14 && p.speed > .8 && this.pick('dash')) { this.idle = 6; return void this.dash(); }
    if (night && this.idle > 30 && g.heat >= WHEN.dark) { this.idle = 18; if (T.on && this.#room(p.yaw, 1.2)) { T.glitch = .7; this.busy = true; g.audio.play('click', { vol: .6 }); const T0 = rand(.7, 2.1); T.glitch = T0; if (T0 > 1.2) for (const [k, v] of [[1.1, .5], [.45, .9]]) g.audio.play('floorcreak', { vol: v, rate: .8, delay: T0 - k, pos: B(p.x - Math.sin(p.yaw) * k * 2, p.y + Math.cos(p.yaw) * k * 2, .1), ref: 1.6 }); g.wait(T0).then(() => { this.busy = false; if (p.enabled && !p.look) this.loom('dark', { style: Math.random() < .5 ? 'rush' : 'twice' }); }); } }
  }
}
