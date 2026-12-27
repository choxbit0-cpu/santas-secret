import * as THREE from 'three';
import { Dread } from './Dread.js'; import { LINES } from '../core/util.js';
import { EffectComposer, RenderPass, EffectPass, BloomEffect, ToneMappingEffect, ToneMappingMode, Effect } from 'postprocessing';
/** Last step, on the small picture: vignette, tint, breathing warp, fade, then sixteen-bit colour with a dither, as a PlayStation 2 put it out. */
class Lens extends Effect {
  constructor() {
    super('Lens', `uniform float uT,uVig,uSat,uFade,uWarp,uRed; uniform vec3 uTint; uniform float uBright;
      float b2(vec2 a){ a=floor(a); return fract(a.x/2.+a.y*a.y*.75); } float b4(vec2 a){ return b2(.5*a)*.25+b2(a); }
      void mainUv(inout vec2 uv){ vec2 c=uv-.5; float r=dot(c,c); uv+=c*r*uWarp*(.6+.4*sin(uT*2.1))+uWarp*.004*vec2(sin(uv.y*18.+uT*2.),cos(uv.x*16.+uT*1.7)); /* whole pixels: a bent picture, never a soft one */ uv=(floor(uv*resolution)+.5)*texelSize; }
      void mainImage(const in vec4 i,const in vec2 uv,out vec4 o){ vec3 c=i.rgb; float l=dot(c,vec3(.2126,.7152,.0722)); c=mix(vec3(l),c,uSat)*uTint; vec2 q=uv-.5; q.x*=1.15; float v=smoothstep(.85,.18,length(q)*(1.+uVig*.55)); c*=mix(1.,v,clamp(.35+uVig*.6,0.,1.)); c=mix(c,vec3(c.r*1.15+.05*uRed,c.g*(1.-uRed*.6),c.b*(1.-uRed*.6)),uRed);
        c=pow(max(c,0.),vec3(1./uBright))*(1.-uFade); c=pow(c,vec3(1./2.2)); c=floor(c*31.+b4(gl_FragCoord.xy)+.03)/31.; o=vec4(pow(max(c,0.),vec3(2.2)),i.a); }`,
      { uniforms: new Map(Object.entries({ uT: 0, uVig: .3, uSat: 1, uFade: 1, uWarp: 0, uRed: 0, uTint: new THREE.Vector3(1, 1, 1), uBright: 1 }).map(([k, v]) => [k, new THREE.Uniform(v)])) });
  }
  get u() { return Object.fromEntries(this.uniforms); }
}
export class Renderer {
  constructor(canvas) {
    const r = this.gl = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', stencil: false }); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.toneMapping = THREE.NoToneMapping; r.info.autoReset = false;
    this.scene = new THREE.Scene(); this.scene.background = new THREE.Color(0x020203); this.scene.fog = new THREE.FogExp2(0x0a0806, .012); this.camera = new THREE.PerspectiveCamera(72, 1, .03, 60); this.scene.add(this.camera);
    this.composer = new EffectComposer(r, { frameBufferType: THREE.HalfFloatType, multisampling: 0 }); this.lens = new Lens(); this.u = this.lens.u; this.bloom = new BloomEffect({ mipmapBlur: true, luminanceThreshold: 1, luminanceSmoothing: .25, intensity: .75, radius: .72 });
    this.composer.addPass(new RenderPass(this.scene, this.camera)); this.dread = new Dread(this.camera); this.composer.addPass(this.dread); this.composer.addPass(new EffectPass(this.camera, this.bloom, new ToneMappingEffect({ mode: ToneMappingMode.ACES_FILMIC }), this.lens)); this.quality = 'high'; this.scale = 1; this.resize(); addEventListener('resize', () => this.resize());
  }
  setQuality(q) { this.quality = q; this.resize(); }
  /** Below 1 the pixels get bigger, by one step at the most: any further and it only looks blurred. */
  setScale(s) { this.scale = Math.min(1, Math.max(.7, s)); this.resize(); }
  resize() { const w = innerWidth || 1280, h = innerHeight || 720; /* fewer lines than the screen has, like the console, but enough to read a label by, and always a whole number of screen pixels to each of ours. Sharp is the screen's own. */ const n = this.quality === 'sharp' ? Math.max(1, Math.round(h * devicePixelRatio / 1200)) : Math.max(2, Math.round(h * devicePixelRatio / { low: 360, medium: 480, high: 640 }[this.quality] / this.scale)); LINES.value = h * devicePixelRatio / n; this.gl.setPixelRatio(devicePixelRatio / n); this.composer.setSize(w, h); this.camera.aspect = w / h; this.camera.updateProjectionMatrix(); }
  /** Reflections are photographed once, in the finished factory, by tools/env.mjs. Taking the picture at every start meant building every shader twice. */
  photograph(pos) { this.scene.environment = null; const p = new THREE.PMREMGenerator(this.gl), t = p.fromScene(this.scene, 0, .1, 60, { position: pos, size: 64 }), { width: w, height: h } = t, a = new Uint16Array(w * h * 4); const c = this.gl.getContext(); this.gl.setRenderTarget(t); c.readPixels(0, 0, w, h, c.RGBA, c.HALF_FLOAT, a); this.gl.setRenderTarget(null); const o = new Uint16Array(2 + w * h * 3); o[0] = w; o[1] = h; for (let i = 0; i < w * h; i++) for (let k = 0; k < 3; k++) o[2 + k * w * h + i] = a[i * 4 + k]; return new Uint8Array(o.buffer); }
  /** Hangs that picture up, then lets the graphics driver build all shaders side by side while the loading bar is still showing. */
  async prepare(env) {
    const [w, h] = env, n = w * h, a = new Uint16Array(n * 4); for (let i = 0; i < n; i++) { for (let k = 0; k < 3; k++) a[i * 4 + k] = env[2 + k * n + i]; a[i * 4 + 3] = 15360; } const t = new THREE.DataTexture(a, w, h, THREE.RGBAFormat, THREE.HalfFloatType, THREE.CubeUVReflectionMapping, THREE.ClampToEdgeWrapping, THREE.ClampToEdgeWrapping, THREE.LinearFilter, THREE.LinearFilter); t.needsUpdate = true; this.scene.environment = t;
    this.gl.setRenderTarget(this.composer.inputBuffer); try { await this.gl.compileAsync(this.scene, this.camera); } finally { this.gl.setRenderTarget(null); }
  }
  render(dt, t) { this.u.uT.value = t % 1000; this.gl.info.reset(); this.composer.render(dt); }
}
