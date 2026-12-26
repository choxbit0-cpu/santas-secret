/** Dev only: what a frame costs in a set of places. ms is measured with the graphics card made to finish every frame. */
export async function perf(d, list, n = 40) {
  const { g } = d; d.loud(true); const out = {}, c = g.r.gl.getContext(), px = new Uint8Array(4), tick = () => new Promise(r => setTimeout(r)); for (const [name, prep, spin = 0] of list) { try {
    await prep(); await d.step(.6); let calls = 0, tris = 0, ms = 0, cpu = 0, worst = 0; const real = g.r.render; for (let i = 0; i < n + 8; i++) { if (spin) g.player.yaw += spin; const a = performance.now(); g.frame(1 / 60); const b = performance.now(); c.readPixels(0, 0, 1, 1, c.RGBA, c.UNSIGNED_BYTE, px); const e = performance.now(); if (i >= 8) { cpu += b - a; ms += e - a; worst = Math.max(worst, e - a); calls += g.r.gl.info.render.calls; tris += g.r.gl.info.render.triangles; } await tick(); }
    out[name] = { ms: +(ms / n).toFixed(1), cpu: +(cpu / n).toFixed(1), worst: +worst.toFixed(1), calls: Math.round(calls / n), ktris: Math.round(tris / n / 1000) };
  } catch (e) { out[name] = e.message; } } d.loud(false); return out;
}
/** The heaviest places in the game, roughly. */
export function heavy(d) {
  const { g } = d, at = (beat, no, st, x, y, yaw, f) => async () => { d.seed(beat, no, st, { slots: [], papers: [] }); await d.step(2.5); g.player.place(x, y, yaw); g.player.enabled = false; f?.(); };
  return [
    ['factory, day, belt running', at('start', 1, {}, -7, 0, -Math.PI / 2)], ['factory, looking round', at('start', 1, {}, 0, 1.5, 0), .16],
    ['stores, chase', at('cage', 2, {}, 0, 0, 0, () => { g.santa.visible = true; g.santa.form = 'monster'; g.player.torch.has = g.player.torch.on = true; }), .16],
    ['works', at('rounds', 3, {}, 0, 0, 0, () => { g.player.torch.has = g.player.torch.on = true; }), .16],
    ['basement gallery', at('list', 4, {}, 6, .8, Math.PI / 2, () => { g.player.torch.has = g.player.torch.on = true; g.santa.visible = true; g.santa.form = 'monster'; g.santa.at(0, -.8, Math.PI / 2); })], ['basement, looking round', at('list', 4, {}, 6, .8, 0, () => { g.player.torch.has = g.player.torch.on = true; }), .16],
    ['change', at('lock', 5, {}, 0, 0, 0, () => { g.santa.visible = true; g.santa.form = 'human'; g.santa.at(g.player.x, -g.player.y - 3, 0); g.santa.become?.(6); }), 0],
  ];
}
/** Stands in many places and compares the picture with one in which nothing was left out. Returns the worst differences. */
export async function honest(d, areas, per = 12, lie = 0) {
  const { g } = d; d.loud(true); const gl = g.r.gl.getContext(), out = []; for (const [beat, no, st] of areas) {
    d.seed(beat, no, st, { slots: [], papers: [] }); await d.step(3); g.player.enabled = false; g.player.override = true; const [w, h] = [gl.drawingBufferWidth, gl.drawingBufferHeight], G = g.world.phys, bx = new Map(); let bad = 0, worst = 0, hid = 0, at = null, tried = 0, lum = 0; g.santa.visible = true; g.santa.form = 'monster';
    for (let i = 0; i < per; i++) { let x, y, k = 0; do { x = g.world.L?.wide ? 0 : -12 + Math.random() * 24; y = -8 + Math.random() * 16; } while (!G.free(x, y) && k++ < 300); if (k >= 300) continue; tried++; const yaw = Math.random() * 6.28; let X, Y, q = 0; do { X = x + Math.random() * 12 - 6; Y = y + Math.random() * 12 - 6; } while (!G.free(X, Y) && q++ < 100); g.santa.at(X, -Y, 0); g.state = 'view'; const hold = () => { const c = g.r.camera; c.position.set(x, 1.4, -y); c.rotation.set(0, yaw, 0, 'YXZ'); c.fov = 72; c.updateProjectionMatrix(); }; g.fade(0, 0); await d.step(.7, () => { hold(); }); hold();
      if (lie) { const v = g.sight.sets.get(g.world).filter(o => o.shown && g.sight.fr.intersectsBox(o.box)); for (const o of v.slice(0, lie)) { o.shown = false; o.m.layers.disable(0); } } const pic = () => { g.r.dread.wipe = true; g.r.render(0, g.t); g.r.gl.setRenderTarget(null); gl.bindFramebuffer(gl.FRAMEBUFFER, null); const p = new Uint8Array(w * h * 4); gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, p); return p; }; const S = g.sight, L = [...S.sets.get(g.world), ...S.sets.get(g.world).small], H = L.filter(o => !(o.m.layers.mask & 1)), P = S.folk.filter(o => o.gone && o.body.visible); hid += H.length + P.length;  pic(); const a = pic(); H.forEach(o => o.m.layers.enable(0)); P.forEach(o => { o.body.body.visible = true; }); const b = pic(); H.forEach(o => o.m.layers.disable(0)); P.forEach(o => { o.body.body.visible = false; }); let n = 0; for (let j = 0; j < a.length; j += 4) lum += b[j] / a.length * 4; for (let j = 0; j < a.length; j += 4) if (Math.abs(a[j] - b[j]) + Math.abs(a[j + 1] - b[j + 1]) + Math.abs(a[j + 2] - b[j + 2]) > 40) n++; n /= w * h; if (n > .002) bad++; if (n > worst) { worst = n; at = [x, y, yaw, P.length].map(v => +v.toFixed(2)); } }
    out.push({ beat: no + beat, tried, hidden: +(hid / tried).toFixed(1), bad, lum: +(lum / tried).toFixed(1), worst: +(worst * 100).toFixed(2) + '%', at });
  } d.loud(false); return out;
}
/** The same spot with and without Sight, taking turns, so that whatever else the computer is doing hits both alike. Medians, in ms. */
export async function versus(d, list, rounds = 5, n = 16) {
  const { g } = d, out = {}, c = g.r.gl.getContext(), px = new Uint8Array(4), med = a => +a.sort((x, y) => x - y)[a.length >> 1].toFixed(2); d.loud(true); for (const [name, prep, spin = 0] of list) {
    await prep(); await d.step(.5); const T = { true: [], false: [] }, C = { true: [], false: [] }; for (let r = 0; r < rounds * 2; r++) { const on = g.sight.on = r % 2 === 0; for (let i = 0; i < n + 6; i++) { if (spin) g.player.yaw += spin; const a = performance.now(); g.frame(1 / 60); c.bindFramebuffer(c.FRAMEBUFFER, null); g.r.gl.setRenderTarget(null); c.readPixels(0, 0, 1, 1, c.RGBA, c.UNSIGNED_BYTE, px); if (i > 5) { T[on].push(performance.now() - a); C[on].push(g.r.gl.info.render.triangles / 1000); } await new Promise(q => setTimeout(q)); } }
    out[name] = { on: med(T.true), off: med(T.false), slow: +T.true.sort((x, y) => y - x)[4].toFixed(1), slowOff: +T.false.sort((x, y) => y - x)[4].toFixed(1), kOn: Math.round(med(C.true)), kOff: Math.round(med(C.false)) };
  } g.sight.on = true; d.loud(false); return out;
}
