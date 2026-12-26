/** Dev-only: one contact sheet of the fear shader in very different places. */
export async function looks(d, only) {
  const { g } = d, out = [], P = g.player, C = await import('/src/story/chapters.js'), ch = (n, id) => C.CHAPTERS[n].find(q => q[0] === id)[2];
  const go = async (n, id, st = {}) => { const c = ch(n, id); await d.seed(id, n, { ...c.stats, ...st }, c.pockets); await d.until(() => P.enabled, 12).catch(() => { }); };
  const ahead = m => [P.x - Math.sin(P.yaw) * m, P.y + Math.cos(P.yaw) * m], put = (ai, body, m, sec = 1.6) => d.step(sec, () => { const [x, y] = ahead(m); ai.active = true; body.visible = true; body.root.position.set(x, body.root.position.y, -y); body.root.rotation.y = P.yaw + Math.PI * 0; });
  const snap = async n => { for (let i = 0; i < 24; i++) { await d.step(.04); g.r.render(.04, g.t); } d.snap(); out.push(n + ' d' + g.menace.d.toFixed(2) + ' see' + g.menace.see.toFixed(2)); };
  const S = {
    work: async () => { await go(1, 'order3'); P.place(-2, .5, -1); await d.step(1.5); },
    rounds: async () => { await go(3, 'rounds'); g.sentry.end(); P.place(4.4, 2.6, 1.57); await d.step(2); },
    nut: async () => { await go(3, 'rounds'); g.sentry.end(); P.place(4.4, 2.6, 1.57); P.torch.on = true; g.setFear(.6); await put(g.sentry, g.nut, 2.6); },
    stores: async () => { await go(2, 'night'); await d.step(2); },
    santa: async () => { await go(2, 'night'); P.torch.on = true; g.warden.end?.(); g.santa.form = 'monster'; g.setFear(.8); await put(g.warden, g.santa, 2.8); },
    face: async () => { await go(1, 'blackout'); g.stalker.end?.(); P.place(-2, .5, -1); await d.step(1); g.light.snap('dark'); P.torch.on = true; P.torch.charge = 1; g.santa.form = 'monster'; g.setFear(.8); await put(g.stalker, g.santa, 2.4); },
    away: async () => { P.torch.on = false; const f = () => { g.menace.d = .75; g.setFear(.7); }; g.stalker.active = false; g.santa.visible = false; await d.step(3, f); },
    shapes: async () => { P.yaw += 1.2; const f = () => { g.menace.d = .6; g.setFear(.8); }; await d.step(5, f); },
    ...Object.fromEntries([0, 1, 2, 3].map(i => ['turn' + i, async () => { if (!i) { await go(3, 'rounds'); g.sentry.end(); P.place(-3, 3.5, 0); P.torch.on = false; } P.yaw = i * 1.57 + .4; await d.step(6, () => { g.menace.d = .75; g.setFear(.8); }); }])),
    under: async () => { await go(4, 'list'); await d.step(2); },
    lock: async () => { await go(5, 'lock', { ends: 1 }); await d.step(2.5); },
    storm: async () => { await go(5, 'storm'); await d.step(2.5); },
    hunt: async () => { await go(5, 'hunt'); await d.step(5); },
  };
  for (const k of only || Object.keys(S)) try { await S[k](); await snap(k); } catch (e) { out.push(k + ' FAIL ' + e.message.slice(0, 120)); }
  return out.join('\n');
}
