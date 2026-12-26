/** States are plain objects: { enter(ctx, prev), update(ctx, dt) -> next state name | undefined, exit(ctx) }. */
export class StateMachine {
  constructor(ctx, states, initial) { this.ctx = ctx; this.states = states; this.time = 0; this.name = null; this.go(initial); }
  go(name) {
    if (!this.states[name]) throw new Error('unknown state ' + name);
    const prev = this.name; this.states[prev]?.exit?.(this.ctx, name); this.name = name; this.time = 0; this.states[name].enter?.(this.ctx, prev);
  }
  update(dt) { this.time += dt; const n = this.states[this.name].update?.(this.ctx, dt, this.time); if (n && n !== this.name) this.go(n); }
}
