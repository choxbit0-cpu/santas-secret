/** The practice round. The dormitory and the stores with the lamps on, one thing to learn at a time, and Santa playing hide and seek.
 *  Nothing here is saved, and he only ever finds you. */
import { B } from '../core/util.js';
import { Shift } from './Shift.js';
import { SHELVES } from '../world/Crates.js';
const GAP = [-.3, 2.1], BOX = 3, DOOR = [-3.8, 0, 1.1], ROUND = [[5.05, 7.3], [-1.9, 7.3], [-2.1, 1.0], [5.05, 1.2], [5.05, -1.1], [11.8, -1.0], [11.9, 5.2], [5.05, 5.25]];
export class Training extends Shift {
  no = 7; quiet = true;
  leave() { const { g } = this; g.hud.teach(null); g.guide.point(undefined); g.shifts[2].leave(); g.pockets.load(null); }
  async run() {
    const { g } = this, { player: p, hud, audio, light, guide } = g, S2 = g.shifts[2]; this.dying = false; S2.reset('start', { slots: [], papers: [] }); g.inter.list.clear(); const w = g.world; g.elves.tobias.visible = false; g.elves.marnie.at(-10.2, -3.35, 2.0); g.crates.place(SHELVES); g.hiding.offer(); S2.door('dorm', 'Open the door'); g.baubles.told = true;
    g.drawers.place([[-12.66, 5.62, Math.PI / 2], [-5.42, 2.72, -Math.PI / 2], [-11.7, 1.5, Math.PI]], { kind: 'dorm', key: 'storekey', mints: 0 }); g.drawers.due = 2; g.drawers.lock('stores', 'storekey', { pos: [-3.15, 0, 1.05], open: () => audio.play('doorOpen', { vol: .7, pos: w.open('stores'), ref: 2 }) });
    hud.card('Practice', 'You can leave any time with Esc.'); g.fade(1, 0); guide.point(null); await g.wait(2.2); hud.card(); g.fade(0, 1.4); p.enabled = true; await g.wait(.5); this.say('marnie', 'Up you get, love! You were out like a light.'); await g.wait(1.4);

    let turned = 0; const from = [p.x, p.y]; await this.learn(1, 'Look around', ['Mouse'], 'Move the mouse.', null, () => (turned += Math.abs(g.input.dx) + Math.abs(g.input.dy)) > 700);
    await this.learn(2, 'Walk to the gold star', ['W', 'A', 'S', 'D'], 'The star shows where to go next. The number is how far away it is.', [-8.1, 3.4, 1.0], () => Math.hypot(p.x + 8.1, p.y - 3.4) < .9 && Math.hypot(p.x - from[0], p.y - from[1]) > 1);
    this.say('marnie', 'Oh, the key! It’s in one of the drawers in here, love. I never remember which.'); await this.learn(3, 'Find the key in the drawers', ['E'], 'Look at a drawer and press E. Your next job is always written at the top left.', 'dr-*', () => g.pockets.count('storekey') > 0);
    await this.learn(4, 'Unlock the stores', ['E'], 'Doors open with E too. If one’s locked, the key is in a drawer nearby.', ['lock-stores', [-2, 0, 1]], () => w.isOpen('stores'));
    let ran = 0, end = 0; const ends = [[-1.8, -4.4, 1.0], [-1.8, 3.9, 1.0]]; await this.learn(5, 'Run to the star', ['Shift', 'W'], 'Running is fast but loud, and you get out of breath.', () => ends[end], () => { if (p.speed > 2.4) ran += g.t - this.last; if (Math.hypot(p.x - ends[end][0], p.y - ends[end][1]) < 1) { if (ran > .7) return true; end = 1 - end; guide.point(() => ends[end]); } return false; });
    let over = false; const off = g.bus.on('vault', () => { over = true; }); this.offs = [off]; await this.learn(6, 'Climb over the counter', ['Space'], 'Walk up to it and press Space. You can get over most low things.', () => p.x < .7 ? [1.0, 0, .8] : [.4, 0, .8], () => over && !p.leap.up); off(); this.offs = [];
    let under = false; await this.learn(7, 'Crawl under the shelf', ['C', 'W'], 'Hold C to crouch. He’s too big to follow you through.', () => under ? [GAP[0], p.y > GAP[1] ? 3.3 : .9, .8] : [...GAP, .45], () => { const low = w.phys.low(p.x, p.y, .2); if (low) under = true; return under && !low; });
    light.set('dark', 1.2); audio.play('breakerOff', { vol: .7 }); audio.music(null); audio.scape('night', 2); for (const e of Object.values(g.elves)) e.visible = false; Object.assign(p.torch, { has: true, on: false, charge: .3 }); await this.learn(8, 'Turn on your torch', ['F'], 'It’s bright, so he can see it from further away.', null, () => p.torch.on);
    await this.learn(9, 'Wind it up', ['R'], 'Hold R. It fades when you don’t wind it, and winding is noisy.', null, () => { p.torch.charge = Math.max(p.torch.charge, .12); return p.torch.charge > .9; });
    let calm = 0; await this.learn(10, 'Sneak to the star', ['C', 'W'], 'The bar at the bottom left is how loud you are. Crouch and it stays low.', [-1.7, 6.9, .8], () => { if (p.eye < .85 && p.speed > .3) calm += g.t - this.last; return Math.hypot(p.x + 1.7, p.y - 6.9) < 1.1 && calm > .8; });
    await this.seek();
  }
  /** One thing to do. Everything about it is on screen until it is done. */
  async learn(n, t, keys, note, to, done) {
    const { g } = this; this.last = g.t; g.hud.objective(t); g.guide.point(to); await g.wait(.35); g.hud.teach({ n, of: 14, t, keys, note }); await g.until(() => { const r = done(); this.last = g.t; return r; }); g.audio.play('chime', { vol: .35, rate: 1.25 }); g.hud.teach(null); await g.wait(.55);
  }
  /** Santa counts, and you hide. */
  async seek() {
    const { g } = this, { player: p, warden: W } = g, d = () => W.dist(); this.dying = false;
    await this.learn(11, 'Hide in the big present', ['E'], 'He’s coming to look for you. This time he’s only playing.', 'locker' + BOX, () => g.hiding.active);
    this.patrol(0); let met = false; const t0 = g.t; await this.learn(12, 'Keep still until he’s gone past', ['Wait'], 'If he hums, he hasn’t noticed anything. If he stops, he has.', null, () => { if (d() < 2.4) met = true; return (met && d() > 4.6) || g.t - t0 > 26; });
    await this.learn(13, 'Climb out and throw a bauble', ['E', 'G'], 'Throw it away from where you’re going. He’ll go to see what broke.', null, () => { if (g.baubles.n < 1) g.baubles.n = 2; return g.baubles.air.length > 0; });
    await this.learn(14, 'Get back to the door', ['C'], 'The eye next to the noise bar opens when he can see you. Don’t let it open all the way.', DOOR, () => p.x < -2.9 && Math.abs(p.y) < 1.1);
    W.end(); g.santa.visible = false; g.guide.point(null); p.enabled = false; g.hud.objective(''); this.say('marnie', 'Lovely! See, that’s all there is to it.'); g.store.note({ trained: true }); g.fade(1, 1.6); await g.wait(1.9); g.hud.card('That’s all of it', ['Follow the gold star, and do what it says at the top left.', this.then === 'new' ? 'Now for your first day.' : 'You can practise again whenever you like.']); await g.wait(4); this.done();
  }
  patrol(leg) { const { g } = this, W = g.warden; W.patrol(ROUND, leg); W.dull = .3; W.nosy = Infinity; g.setFear(.1); }
  /** Found. He pats you on the head and counts again. */
  async found() {
    const { g } = this, { player: p, hud } = g; if (this.dying) return; this.dying = true; g.cancel(); hud.teach(null); g.guide.point(null); g.hiding.reset(); g.inter.remove('unhide'); g.warden.end(); p.enabled = false; const s = g.santa; p.look = { get x() { return s.root.position.x; }, get y() { return -s.root.position.z; }, get z() { return s.world('head').y; }, k: 5 }; hud.hint(''); hud.objective(''); await this.say('santa', 'There you are!'); g.fade(1, .8); await g.wait(1); s.visible = false; s.reachT = 0; p.look = null;
    hud.card('He found you', ['Get out of his sight and he’ll forget. Crouch, and he won’t hear you.', 'Once more.']); await g.wait(3.6); hud.card(); Object.assign(p, { canMove: true, hideArm: false, hidden: null, lift: 0 }); g.crates.out.forEach(c => { c.to = 0; }); p.place(-1.7, 6.9, 0); g.setFear(0); g.fade(0, .8); p.enabled = true; this.seek();
  }
  caught() { return this.found(); }
  /** On to the first shift, or back to the title. */
  done() { const { g } = this; g.store.note({ trained: true }); if (this.then === 'new') g.play('start', 1); else g.toTitle(); }
}
