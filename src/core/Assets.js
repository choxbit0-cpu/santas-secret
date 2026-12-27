import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { Materials } from '../render/Materials.js';
import { expand } from './squeeze.js'; import { Takes } from '../audio/takes.js'; import { cells } from '../world/cells.js';
const TEX = ['floor', 'timber', 'pine', 'brick', 'plaster', 'iron', 'steel', 'paint', 'felt', 'leather', 'skin', 'concrete', 'snowfield'];
const MODELS = ['factory', 'factory_dyn', 'santa_human', 'santa_monster', 'elf_marnie', 'elf_pip', 'elf_tobias', 'player_arm', 'player_grip', 'stores', 'stores_dyn', 'elf_taken', 'elf_you', 'works', 'works_dyn', 'nutcracker', 'basement', 'basement_dyn', 'office', 'office_dyn', 'yard', 'yard_dyn', 'home', 'home_dyn', 'prototype', 'forgotten', 'choir', 'drawers', 'sack'];
/** In the single-file build every asset is a block of text further down the page. The game starts before the browser has read that far,
 *  so a block is waited for, taken as soon as the one after it has begun, and thrown away. */
async function part(p) { for (; ;) { const e = document.querySelector(`script[data-a="${p}"]`); if (e && (e.nextElementSibling || document.readyState !== 'loading')) { const t = e.textContent; e.remove(); return t; } if (!e && document.readyState !== 'loading') throw new Error('missing ' + p); await new Promise(r => setTimeout(r, 25)); } }
export class Assets {
  constructor(renderer) { this.r = renderer; this.models = {}; this.tex = {}; }
  async load(onProgress) {
    // single-file builds embed assets as data URLs on window.SS_EMBED, models squeezed and gzipped
    const E = globalThis.SS_EMBED; const model = async n => { const p = n + '.glb'; if (!E) return gl.loadAsync(await url(p)); const z = await url(p); return gl.parseAsync(expand(await new Response((await fetch(z)).body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()), ''); };
    const url = async p => E ? part(p) : new URL('assets/' + p, document.baseURI).href; let done = 0; const jobs = []; const track = p => { jobs.push(p.then(v => { done++; onProgress(done / total); return v; })); }; const total = TEX.length * 3 + 15 + MODELS.length + 10;
    const tl = new THREE.TextureLoader(), an = this.r.capabilities.getMaxAnisotropy();
    const tex = (k, p, o = {}) => track(url(p).then(u => tl.loadAsync(u)).then(t => { Object.assign(t, { wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, flipY: false, anisotropy: Math.min(4, an), ...o }); this.tex[k] = t; }));
    for (const n of TEX) { tex(n + '_c', `tex/${n}_c.webp`, { colorSpace: THREE.SRGBColorSpace }); tex(n + '_n', `tex/${n}_n.webp`); tex(n + '_r', `tex/${n}_r.webp`); }
    tex('hair', 'tex/hair.webp', { colorSpace: THREE.SRGBColorSpace });
    for (const n of ['lmA', 'lmB', 'stores_lmA', 'stores_lmB', 'works_lmA', 'works_lmB', 'basement_lmA', 'basement_lmB', 'office_lmA', 'office_lmB', 'yard_lmA', 'yard_lmB', 'home_lmA', 'home_lmB']) tex(n, n + '.webp', { flipY: false, wrapS: THREE.ClampToEdgeWrapping, wrapT: THREE.ClampToEdgeWrapping, anisotropy: 1 });
    const gl = new GLTFLoader(); for (const n of MODELS) track(model(n).then(g => { if (/^(factory|stores|works|basement|office)$/.test(n)) cells(g.scene); this.models[n] = g.scene; }));
    this.areas = { factory: {}, stores: {}, works: {}, basement: {}, office: {}, yard: {}, home: {} }; for (const [n, a] of Object.entries(this.areas)) track(url(n + '.json').then(u => fetch(u)).then(r => r.json()).then(j => { a.layout = j; }));
    track(url('nutcracker.json').then(u => fetch(u)).then(r => r.json()).then(j => { this.nutPivots = j; })); track(url('prototype.json').then(u => fetch(u)).then(r => r.json()).then(j => { this.protoPivots = j; }));
    track((E ? url('env.bin').then(u => fetch(u)).then(r => new Response(r.body.pipeThrough(new DecompressionStream('gzip')))) : url('env.bin').then(u => fetch(u))).then(r => r.arrayBuffer()).then(b => { this.env = new Uint16Array(b); }));
    /* the recorded voices are not waited for: nobody speaks until long after the first picture */ this.takes = Promise.all([url('voices.json').then(u => fetch(u)).then(r => r.json()), url('voices.bin').then(u => fetch(u)).then(r => E ? new Response(r.body.pipeThrough(new DecompressionStream('gzip'))) : r).then(r => r.arrayBuffer())]).then(([l, b]) => new Takes(l, b)).catch(() => null);
    await Promise.all(jobs); const T = this.tex, A = this.areas; this.layout = A.factory.layout; this.mat = A.factory.mat = new Materials(T); A.stores.mat = new Materials({ ...T, lmA: T.stores_lmA, lmB: T.stores_lmB }, this.mat); A.works.mat = new Materials({ ...T, lmA: T.works_lmA, lmB: T.works_lmB }, this.mat); A.basement.mat = new Materials({ ...T, lmA: T.basement_lmA, lmB: T.basement_lmB }, this.mat); for (const n of ['office', 'yard', 'home']) A[n].mat = new Materials({ ...T, lmA: T[n + '_lmA'], lmB: T[n + '_lmB'] }, this.mat); return this;
  }
}
