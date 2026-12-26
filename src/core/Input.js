/** Keyboard and mouse. Pointer lock where allowed, otherwise drag to look. */
export class Input {
  constructor(el, bus) {
    this.el = el; this.bus = bus; this.keys = new Set(); this.pressed = new Set(); this.dx = this.dy = 0; this.wheel = 0; this.down = false; this.click = false; this.release = false; this.active = false; this.nolock = false;
    const typing = e => /INPUT|SELECT/.test(e.target?.tagName);
    addEventListener('keydown', e => { if (typing(e)) return; if (['Space', 'Tab', 'ArrowUp', 'ArrowDown'].includes(e.code) && this.active) e.preventDefault(); if (!e.repeat) { this.keys.add(e.code); this.pressed.add(e.code); bus.emit('key', e.code); } });
    addEventListener('keyup', e => this.keys.delete(e.code)); addEventListener('blur', () => { this.keys.clear(); this.down = false; });
    el.addEventListener('contextmenu', e => e.preventDefault()); el.addEventListener('mousedown', e => { if (this.active && e.button === 2) this.alt = true; if (!this.active || e.button) return; if (!this.locked && !this.nolock) { this.lock(); return; } this.down = this.click = true; });
    addEventListener('mouseup', e => { if (e.button) return; if (this.down) this.release = true; this.down = false; });
    addEventListener('mousemove', e => { if (!this.active) return; if (this.locked || this.nolock) { const c = v => Math.max(-140, Math.min(140, v)); this.dx += c(e.movementX || 0); this.dy += c(e.movementY || 0); } });
    addEventListener('wheel', e => { if (this.active) this.wheel += Math.sign(e.deltaY); }, { passive: true });
    document.addEventListener('pointerlockchange', () => { if (!this.locked && this.active && !this.nolock) bus.emit('unlocked'); });
    document.addEventListener('pointerlockerror', () => { this.nolock = true; });
  }
  get locked() { return document.pointerLockElement === this.el; }
  async lock() { this.el.focus(); try { await this.el.requestPointerLock(); } catch { this.nolock = true; } }
  unlock() { if (this.locked) document.exitPointerLock(); }
  held(...c) { return c.some(k => this.keys.has(k)); }
  hit(...c) { return c.some(k => this.pressed.has(k)); }
  flush() { this.pressed.clear(); this.dx = this.dy = this.wheel = 0; this.click = this.release = this.alt = false; }
}
