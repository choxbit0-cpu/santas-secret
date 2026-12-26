/** Every close-up there is, drawn frame by frame as a player would see it: catches(d, 'lunge'|'above'|'swallow'|'nut'|'proto'). */
export async function catches(d, which, times) {
  const g = d.g, p = g.player, S = g.shifts[which === 'nut' ? 3 : which === 'proto' ? 4 : 6]; d.snaps.length = 0; const k = ['lunge', 'above', 'swallow'].indexOf(which);
  if (k >= 0) { g.play('start', 6); await d.until(() => p.enabled, 12); await d.step(.6); g.cancel(); g.warden.end(); g.sentry.end(); g.inter.list.clear(); const R = Math.random; Math.random = () => 0; S.way = (k + 2) % 3; const r = S.scare().catch(e => d.log.push('ERR ' + e.stack)); Math.random = R; void r; }
  else if (which === 'nut') { await d.seed('rounds', 3, { fixed: ['steam', 'shaft'] }, { slots: [], papers: [] }); await d.until(() => p.enabled, 14); g.nut.visible = true; g.nut.at(p.x + 1.4, p.y + .2); S.caught().catch(e => d.log.push('ERR ' + e.stack)); }
  else { await d.seed('power', 4, { plugs: ['lamps'] }, { slots: [], papers: [] }); await d.until(() => p.enabled, 14); g.proto.visible = true; g.proto.at(p.x + 1.4, p.y); S.caught().catch(e => d.log.push('ERR ' + e.stack)); }
  let t = 0; for (const T of times) { while (t < T) { await d.step(.025); t += .025; } d.snap(); } d.sheet(); return d.log.filter(q => /ERR|REJ/.test(q));
}
