/** Minimal event bus. Systems emit, story listens. */
export class Events {
  #m = new Map();
  on(k, f) { if (!this.#m.has(k)) this.#m.set(k, new Set()); this.#m.get(k).add(f); return () => this.#m.get(k)?.delete(f); }
  emit(k, d) { this.#m.get(k)?.forEach(f => f(d)); }
  once(k) { return new Promise(r => { const off = this.on(k, d => { off(); r(d); }); }); }
}
