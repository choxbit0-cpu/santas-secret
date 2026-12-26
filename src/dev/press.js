/** Dev only: runs the press line in Shift 3 and drops the hammer on the Nutcracker. */
export async function press(d, tries = 4) {
  const { g } = d, p = g.player, out = [], S = () => g.shifts[3].stats; await d.seed('chase', 3, {}, { slots: [], papers: [] });
  for (let n = 0; n < tries; n++) {
    const c = S().caught + S().crushed, t0 = g.t; let near = 99; const each = () => { if (S().caught + S().crushed > c) throw Error('lost'); if (g.sentry.active) near = Math.min(near, g.sentry.dist()); };
    /* waits beside a press that is about to fall */ const wait = () => { each(); const w = g.world, x = p.x - .75; return w.presses?.some(q => Math.abs(q.x - x) < .55 && Math.abs(q.y - p.y) < 1 && (q.warn || q.z < 1.3)); };
    try {
      await d.until(() => p.enabled && /press line/.test(g.hud.objText || ''), 30); await d.walk(5.2, -7.45, { run: true, near: .4, each: wait }); const crouch = () => { each(); g.input.keys.add('KeyC'); }; g.input.pressed.add('KeyC'); await d.walk(2.9, -7.45, { near: .4, each: crouch }); g.input.keys.delete('KeyC'); if (p.eye < .85) { g.input.pressed.add('KeyC'); await d.step(.1); }
      await d.walk(-11.6, -8.3, { run: true, near: .45, max: 60, each: wait }); await d.use('hlever', 10); await d.step(.35); await d.until(() => Math.abs(g.sentry.xy[0] + 9.55) < .45 && Math.abs(g.sentry.xy[1] + 7.45) < .6, 25, each); g.input.pressed.add('KeyE'); await d.until(() => /flaps/.test(g.hud.objText || ''), 40, each); out.push(`ok ${(g.t - t0).toFixed(0)}s nearest ${near.toFixed(1)}`); return out;
    } catch (e) { g.input.keys.clear(); out.push(`${(e.message || e).slice(0, 90)} at ${p.x.toFixed(1)},${p.y.toFixed(1)} nut ${g.sentry.xy.map(v => v.toFixed(1))} caught ${S().caught} crushed ${S().crushed}`); if (!/lost/.test(e.message)) return out; await d.step(8); }
  } return out;
}
