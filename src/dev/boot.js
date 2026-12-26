/** Dev only: everything the robot needs, on window. */
export async function boot() {
  window.errs = []; addEventListener('error', e => errs.push(e.message)); addEventListener('unhandledrejection', e => errs.push(String(e.reason?.stack || e.reason).slice(0, 300))); const d = window.d = await import('./drive.js'); await d.ready(); const g = window.g = d.g; for (const [k, v] of [['master', 0], ['mic', false], ['music', 0]]) g.store.set(k, v);
  window.C = (await import('../story/chapters.js')).CHAPTERS; window.A = (await import('./all.js')).all; window.sd = (n, id) => { const c = C[n].find(q => q[0] === id); return d.seed(id, n, { ...(c[2]?.stats || {}) }, c[2]?.pockets); }; window.F = (await import('./r5.js')).makeFull(d); window.L = (await import('./line.js')).line; window.TT = (await import('./turn.js')).turn; window.film = (await import('./scene.js')).film;
  const ch = g.choose.bind(g); g.choose = (...a) => { let once = false; const i = g.input, hit = i.hit.bind(i); i.hit = (...k) => (g.choosing && !once && k.includes('Digit1')) ? once = true : hit(...k); return Promise.resolve(ch(...a)).finally(() => { i.hit = hit; }); };
}
