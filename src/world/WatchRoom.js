/** Four security cameras and the monitors that show them. Feeds are real renders of the live world,
 *  one per tick, so the player can see themself from behind. Some figures exist only in the picture. */
import * as THREE from 'three';
import { B, damp } from '../core/util.js';
const NAMES = ['1  FACTORY FLOOR', '2  STORES', '3  DORMITORY', '4  WATCH ROOM'], W = 448, H = 336;
export class WatchRoom {
  constructor(g, stores) {
    this.g = g; this.w = stores; this.on = false; this.main = 0; this.k = 0; this.t = 0; this.ghosts = [];
    const rt = () => new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 2 }); this.feeds = [0, 1, 2, 3].map(rt); this.spare = rt();
    this.cams = stores.L.cams.map(([x, y, z, a, b, c], i) => { if (i === 3) { a = -11.35; b = -2.95; c = .78; } const m = new THREE.PerspectiveCamera(i === 3 ? 37 : 66, W / H, .08, 40); m.position.copy(B(x, y, z)); m.lookAt(B(a, b, c)); m.updateMatrixWorld(); return m; });
    const labels = NAMES.map(n => { const c = document.createElement('canvas'); c.width = 512; c.height = 48; const x = c.getContext('2d'); x.font = '30px "Courier New",monospace'; x.fillStyle = '#fff'; x.fillText(n, 14, 34); return new THREE.CanvasTexture(c); });
    this.screens = stores.L.screens.map(([x, y, z, w, h, tilt], i) => { const m = new THREE.ShaderMaterial({ uniforms: { tex: { value: null }, lab: { value: labels[0] }, t: { value: 0 }, sig: { value: 0 }, on: { value: 0 }, seed: { value: i * 7.3 } }, vertexShader: 'varying vec2 u; void main(){ u=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
      fragmentShader: `varying vec2 u; uniform sampler2D tex,lab; uniform float t,sig,on,seed; float h(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
      void main(){ vec2 c=u-.5; vec2 p=.5+c*(1.+.10*dot(c,c)); float line=floor(p.y*168.); p.x+=(h(vec2(line,floor(t*18.)+seed))-.5)*(.003+.10*sig*sig)+.02*sig*sin(p.y*9.+t*5.); p.y=fract(p.y+sig*.35*step(.7,h(vec2(floor(t*7.),seed))));
      vec3 q=texture2D(tex,clamp(p,0.,1.)).rgb; float l=dot(q,vec3(.35,.5,.15)); l=1.-exp(-l*5.2); l=l*l*(3.-2.*l)*.45+l*.55; float n=h(vec2(floor(p.x*230.),line)+floor(fract(t)*30.)*3.7); l=mix(l+(n-.5)*.10,n,sig*.85); l*=.82+.18*sin(p.y*168.*6.2832); l*=1.-.9*dot(c,c); l+=.05*smoothstep(.06,.0,abs(fract(p.y+t*.09)-.5));
      float a=texture2D(lab,vec2(u.x*1.15,(u.y-.03)*10.5)).a*step(.03,u.y)*step(u.y,.125); l=mix(l,.95,a*(1.-sig)); vec3 g=mix(vec3(.62,.86,.74),vec3(.9,1.,.94),l)*l*1.25; float dot0=smoothstep(1.,0.,length(c)*2.)*.02; gl_FragColor=vec4(mix(vec3(.004,.006,.005)+dot0*.2,g+.006,on),1.); }` }); const o = new THREE.Mesh(new THREE.PlaneGeometry(w, h), m); o.position.copy(B(x, y, z)); o.rotation.order = 'YXZ'; o.rotation.set(tilt, Math.PI / 2, 0); stores.root.add(o); return { o, m: m.uniforms, labels }; });
    this.glow = 0;
  }
  /** Shows camera i on the big screen; the other three fill the row above. */
  tune(i) { this.main = i; }
  power(v) { this.on = v; }
  static(v = 1) { for (const s of this.screens) s.m.sig.value = Math.max(s.m.sig.value, v); }
  which(k) { return k === 0 ? this.main : (this.main + k) % 4; }
  render(i) {
    const { g } = this, gl = g.r.gl, sc = g.r.scene, F = i === 0 ? g.areas.factory : this.w, away = F !== g.world, vm = [g.player.vm.visible, g.player.hands.visible], fog = sc.fog.density; g.player.vm.visible = g.player.hands.visible = this.w.dust.visible = false;
    if (away) { g.world.root.visible = false; F.root.visible = true; g.light.lend(F, this.away || { A: .30, B: .45, C: .22, D: .6, M: .8 }); sc.fog.density = .02; } this.before?.(i); const s = gl.shadowMap.autoUpdate; gl.shadowMap.autoUpdate = false; gl.setRenderTarget(this.spare); gl.render(sc, this.cams[i]); gl.setRenderTarget(null); gl.shadowMap.autoUpdate = s; this.after?.(i);
    if (away) { F.root.visible = false; g.world.root.visible = true; g.light.restore(); sc.fog.density = fog; } [g.player.vm.visible, g.player.hands.visible] = vm; this.w.dust.visible = true; [this.feeds[i], this.spare] = [this.spare, this.feeds[i]];
  }
  update(dt) {
    this.t += dt; const p = this.g.player, near = this.g.world === this.w && p.x < -8 && p.y < .6; this.screens.forEach((s, k) => { const i = this.which(k); s.m.tex.value = this.feeds[i].texture; s.m.lab.value = s.labels[i]; s.m.t.value = this.t % 600; s.m.sig.value = damp(s.m.sig.value, 0, 2.6, dt); s.m.on.value = damp(s.m.on.value, this.on && !s.dead ? 1 : 0, 14, dt); });
    if (!this.on || !near) return; this.k = (this.k + 1) % 12; if (this.k % 2 === 0) this.render(this.main); else if (this.k % 4 === 1) this.render(this.which(1 + ((this.k / 4) | 0) % 3));
  }
}
