/** Makes a share of the sounds away from the game, so nothing stands still while it works. */
import { buildBank } from './synth.js'; import { breed } from './creatures.js';
const ctx = { createBuffer: (c, n, sr) => { const d = Array.from({ length: c }, () => new Float32Array(n)); return { d, sr, getChannelData: i => d[i] }; } };
onmessage = ({ data: { i, n } }) => { const S = i === n - 1 ? {} : buildBank(ctx, name => { let h = 7; for (const c of name) h = h * 31 + c.charCodeAt(0) >>> 0; return h % (n - 1) === i; }); if (i === n - 1) for (const _ of breed(ctx, S)); const out = [], move = []; for (const [k, l] of Object.entries(S)) for (const b of l) { out.push([k, b.sr, b.loopLen, b.d]); move.push(...b.d.map(q => q.buffer)); } postMessage(out, move); };
