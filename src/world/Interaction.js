import * as THREE from 'three';
/** Look-at interaction. Targets: { pos, r, reach, text, on(), when() }. only: id of the single target allowed while hiding */
export class Interaction {
  constructor(game) { this.g = game; this.list = new Map(); this.cur = null; }
  add(id, o) { this.list.set(id, { r: .28, reach: 1.7, ...o }); return id; }
  remove(id) { this.list.delete(id); }
  update() {
    const cam = this.g.r.camera, p = cam.getWorldPosition(new THREE.Vector3()), d = cam.getWorldDirection(new THREE.Vector3()), v = new THREE.Vector3(); let best = null, bs = 1e9;
    if (this.g.player.enabled) for (const [id, o] of this.list) { if ((this.only && id !== this.only) || (o.when && !o.when())) continue; v.copy(o.pos.isVector3 ? o.pos : o.pos()).sub(p); const L = v.length(); if (L > o.reach) continue; const along = v.dot(d); if (along < 0) continue; const off = Math.sqrt(Math.max(L * L - along * along, 0)); if (off < o.r && off + L * .1 < bs) { bs = off + L * .1; best = [id, o]; } }
    /* a press just after the aim slips off still counts */ if (best) { this.last = best; this.lastT = this.g.t; } else if (this.last && this.g.player.enabled && this.g.t - this.lastT < .15 && this.g.input.hit('KeyE')) { const [id, o] = this.last; if (this.list.get(id) === o && !(this.only && id !== this.only) && !(o.when && !o.when())) { this.last = null; this.g.audio.play('tick', { vol: .35 }); o.on(); return; } } const t = best ? (typeof best[1].text === 'function' ? best[1].text() : best[1].text) : null; this.g.hud.prompt(t); this.cur = best?.[0]; if (best && this.g.input.hit('KeyE')) { this.g.audio.play('tick', { vol: .35 }); best[1].on(); }
  }
}
