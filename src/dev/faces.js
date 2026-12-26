/** Contact sheets for models and effects: faces | choir | prints. */
import * as THREE from 'three';
export async function sheet(d, what) {
  const g = d.g, c = g.r.camera, L = (p, q, f = 40) => { c.position.set(...p); c.fov = f; c.updateProjectionMatrix(); c.lookAt(...q); }; d.snaps.length = 0;
  const pics = async (n, f) => { for (let i = 0; i < n; i++) await d.step(.05, f); f(); d.snap(); };
  if (what === 'faces') { await d.seed('order3', 1, { made: 2 }); g.cancel(); g.state = 'view'; g.player.override = true; g.fade(0, 0); g.player.torch.on = false; g.light.snap('work'); g.santa.visible = false; let i = 0; for (const [n, m] of [['marnie', 'talk'], ['pip', 'talk'], ['tobias', 'talk'], ['marnie', 'stare']]) { const e = g.elves[n]; for (const q of Object.values(g.elves)) q.visible = q === e; e.at(-8.5, -1.5, 0); e.sit = false; e.act = m === 'stare' ? 'stare' : 'idle'; e.look.w = 1; e.look.target = () => c.position; const f = () => { e.talk = m === 'talk' ? 9 : 0; const h = e.world('head'); L([h.x + .1, h.y + .05, h.z + .62], [h.x, h.y + .03, h.z], 42); }; await pics(14 + i++, f); } }
  if (what === 'lamps') { await d.seed('order3', 1, { made: 2 }); g.cancel(); g.state = 'view'; g.player.override = true; g.fade(0, 0); for (const [m, p, q] of [['work', [-11, 1.4, 1], [0, 1.4, -2]], ['uneasy', [-11, 1.4, 1], [0, 1.4, -2]], ['late', [9, 1.3, 0], [-3, 1.6, 0]], ['dark', [9, 1.3, 0], [-3, 1.6, 0]]]) { g.light.snap(m); await pics(3, () => L(p, q, 72)); } }
  if (what === 'choir' || what === 'prints') {
    const p = g.player; g.play('start', 6); p.enabled = false; await d.until(() => p.enabled, 12); await d.step(.8); g.cancel(); g.warden.end(); g.sentry.end(); g.nut.visible = g.santa.visible = false; p.place(-2, -5.5, 0); p.torch.on = true; p.torch.charge = 1;
    if (what === 'choir') { g.choir.begin([[-2.2, .6], [-1.4, 1.6], [-2.6, 2.4], [-1.8, 3.6], [-1.2, 4.6]], { pace: 1.4, near: 14 }); await d.step(.4); d.snap(); for (let k = 0; k < 3; k++) { p.yaw = Math.PI; await d.step(1.3); p.yaw = 0; await d.step(.05); await d.step(.05); d.snap(); } }
    else { const s = g.santa; Object.assign(s, { form: 'monster', visible: true, hunch: 1, hunchT: 1 }); s.at(-2, 0, 0); s.go([[-2, 4.2]], 3.6); s.look.w = 0; await d.step(.7); d.snap(); await d.step(.5); d.snap(); s.stop(); s.visible = false; p.place(-2, -1.4, 0); p.pitch = -.62; await d.step(.5); d.snap(); p.pitch = 0; g.effects.due.you = 0; await d.step(.35); d.snap(); }
  }
  d.sheet(); return d.log.filter(q => /ERR|REJ/.test(q)).slice(0, 3);
}
