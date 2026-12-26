/**
 * Model files for the single-file build. Neighbouring vertices are nearly alike, so storing the differences, one byte plane at a
 * time, lets gzip do several times better than on the raw file. squeeze() runs in tools/pack-single.mjs, expand() in the game.
 * Positions keep an eighth of a millimetre, texture coordinates 1/4096.
 */
const SIZE = { 5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4 }, N = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 }, STEP = { POSITION: 8192, TEXCOORD_0: 4096 };
const open = buf => { const d = new DataView(buf), n = d.getUint32(12, true); return { json: JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 20, n))), bin: 28 + n }; };
/** Which stretches of the file can be packed, and how: [offset, count, components, bytes each, step]. */
function plan(j) {
  const use = new Map(); for (const m of j.meshes || []) for (const p of m.primitives) for (const [k, a] of [...Object.entries(p.attributes), ['INDEX', p.indices]]) if (a !== undefined) { const A = j.accessors[a], V = j.bufferViews[A.bufferView]; if (V.byteStride || A.byteOffset || A.sparse) continue; const c = N[A.type], b = SIZE[A.componentType], s = A.componentType === 5126 ? STEP[k] || 0 : 1, old = use.get(A.bufferView); if (c * b * A.count > V.byteLength || (A.componentType === 5126 && !s)) continue; if (!old || old[1] < A.count) use.set(A.bufferView, [V.byteOffset || 0, A.count, c, b, s, A.componentType === 5126]); }
  return [...use.values()];
}
const view = (buf, o, n, b, f) => f ? new Float32Array(buf, o, n) : b === 4 ? new Uint32Array(buf, o, n) : b === 2 ? new Uint16Array(buf, o, n) : new Uint8Array(buf, o, n);
export function squeeze(src) {
  const out = src.slice(0), { json, bin } = open(src); for (const [o, n, c, b, s, f] of plan(json)) { const a = view(src, bin + o, n * c, b, f), w = new Uint8Array(out, bin + o, n * c * b), t = n * c; for (let k = 0; k < c; k++) { let p = 0; for (let i = 0; i < n; i++) { const v = f ? Math.round(a[i * c + k] * s) : a[i * c + k] | 0; let d = v - p | 0; p = v; if (b === 4) d = d << 1 ^ d >> 31; const q = k * n + i; for (let y = 0; y < b; y++) w[q + y * t] = d >>> 8 * y; } } } return out;
}
export function expand(src) {
  const { json, bin } = open(src), out = src.slice(0); for (const [o, n, c, b, s, f] of plan(json)) {
    const r = new Uint8Array(src, bin + o, n * c * b), a = view(out, bin + o, n * c, b, f), t = n * c, g = 1 / s;
    for (let k = 0; k < c; k++) { let p = 0, q = k * n, w = k; if (b === 4) for (let i = 0; i < n; i++, q++, w += c) { const z = r[q] | r[q + t] << 8 | r[q + 2 * t] << 16 | r[q + 3 * t] << 24; p = p + (z >>> 1 ^ -(z & 1)) | 0; a[w] = f ? p * g : p; } else if (b === 2) for (let i = 0; i < n; i++, q++, w += c) { p = p + (r[q] | r[q + t] << 8) & 65535; a[w] = p; } else for (let i = 0; i < n; i++, q++, w += c) { p = p + r[q] & 255; a[w] = p; } }
  } return out;
}
