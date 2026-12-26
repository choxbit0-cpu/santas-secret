/** What is wrong with each machine. Trains are written as gear sizes and bend angles, so the pegs always mesh.
 *  '*' marks the two wheels that belong to the machine; the ones between are missing and have to be found in the tray. */
export const SIZE = { s: .05, m: .07, l: .09, x: .11 }, TEETH = { s: 10, m: 14, l: 18, x: 22 };
const train = (x, y, sizes, bends) => { const out = []; sizes.forEach((q, i) => { const k = q[0], fixed = q[1] === '*'; if (i) { const p = out[i - 1], d = SIZE[p.k] + SIZE[k], a = bends[i - 1] * Math.PI / 180; x = p.x + Math.cos(a) * d; y = p.y + Math.sin(a) * d; } out.push({ x, y, k, fixed }); }); return out; };
export const MACHINES = {
  wrap: { name: 'Wrap-o-matic', pegs: train(-.38, -.05, ['m*', 'l', 's', 'm*'], [35, -38, 22]), tray: ['s', 'm', 'l'], pins: [], valves: [], jams: [], lever: [.36, -.12] },
  reclaim: { name: 'Reclaimer', pegs: train(-.40, .08, ['m*', 's', 'l', 'm*'], [-30, 24, -20]), tray: ['l', 'x', 's'], pins: [[.20, .16]], valves: [], jams: [{ part: 'jf_arm_black_L', at: [-.27, .05], r: 1.1 }, { part: 'jf_head_asleep', at: [-.13, .02], r: -.7 }, { part: 'jf_arm_white_R', at: [-.33, -.06], r: 2.4 }], lever: [.38, -.12] },
  steam: { name: 'Governor', pegs: train(-.40, -.10, ['s*', 'l', 'm*'], [40, -10]), tray: ['m', 'l', 's'], pins: [], valves: [[.10, .12], [.30, .12]], jams: [], lever: [.40, -.16] },
  dynamo: { name: 'Dynamo', pegs: train(-.41, -.02, ['m*', 'x', 's', 'm', 'l*'], [30, -35, 25, -20]), tray: ['s', 'm', 'x', 'l'], pins: [[.30, .24], [.41, .24]], valves: [[.32, .08]], jams: [], lever: [.43, -.16] },
  shaft: { name: 'Line shaft', pegs: train(-.41, .10, ['s*', 'x', 'm', 's', 'l*'], [-40, 32, -28, 18]), tray: ['m', 's', 'x', 'l'], pins: [[.33, .20], [.43, .20]], valves: [], jams: [], lever: [.40, -.17] },
};
