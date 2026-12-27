/** Dev only: does every job on the to-do list have an entry, a place, and a way there? Watches while the robot plays. */
export function signs(d) {
  const { g } = d, G = g.guide, seen = new Map(), up = G.update.bind(G); const big = []; let cells = 0, slow = 0, n = 0, sum = 0;
  G.update = dt => { const t0 = performance.now(); up(dt); const ms = performance.now() - t0; slow = Math.max(slow, ms); if (ms > 12) big.push([+ms.toFixed(0), G.area, G.text.slice(0, 24), cells.toFixed(0)]); cells = 0; sum += ms; n++; const t = G.text; if (!t || !g.player.enabled) return; const k = G.area + ' | ' + t, s = seen.get(k) || { row: 0, none: 0, got: 0, far0: null, far: 0, ids: new Set() }; s.row = !!G.row; if (G.target()) { s.got++; if (G.goal) { s.far0 ??= +G.len.toFixed(1); s.far = +G.len.toFixed(1); s.ids.add(G.id || 'point'); } } else s.none++; seen.set(k, s); };
  return { report: () => [...seen].map(([k, s]) => `${!s.row ? 'NO ROW ' : !G || (s.none && !s.got) ? 'no place ' : s.none > 40 ? `gaps ${s.none}/${s.none + s.got} ` : ''}${k} ${s.far0}>${s.far} ${[...s.ids].join(',')}`), time: () => [big.sort((a, b) => b[0] - a[0]).slice(0, 12), slow.toFixed(1), (sum / n).toFixed(3), n] };
}
