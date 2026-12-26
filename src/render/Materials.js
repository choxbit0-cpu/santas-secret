/** Material library. Static surfaces read the relightable light bake, moving things use real lights. */
import * as THREE from 'three';
const TILED = { floor: {}, timber: {}, pine: {}, brick: {}, plaster: {}, concrete: {}, iron: { metalness: .75 }, steel: { metalness: .9 }, paint: {}, felt: {}, leather: {}, skin: {}, snowfield: {} };
const FLAT = { eye: { roughness: .06 }, teeth: { roughness: .3 }, snow: { roughness: .9 }, black: { roughness: .95 }, brass: { roughness: .34, metalness: .9 }, wet: { roughness: .16 } };
const PI = Math.PI;
export class Materials {
  /** share: another area's library. Bakes and light banks stay separate, everything else moves together. */
  constructor(tex, share) { this.tex = tex; this.cache = {}; this.banks = Array.from({ length: 6 }, () => new THREE.Color(0, 0, 0)); this.env = { value: new THREE.Color(1, 1, 1) }; this.uniforms = { uBank: { value: this.banks }, lmA: { value: tex.lmA }, lmB: { value: tex.lmB } }; this.time = { value: 0 }; this.torch = { value: 0 }; this.figure = { value: new THREE.Vector4(0, 0, 0, 0) }; this.outside = { value: new THREE.Color() }; if (share) for (const k of ['env', 'time', 'torch', 'figure', 'outside']) this[k] = share[k]; }
  /** mode: 'lm' lightmapped, 'vl' vertex lit, 'dyn' real-time, 'vm' first-person hands (ignore the torch they hold) */
  get(name, mode = 'dyn') {
    const key = name + ':' + mode; if (this.cache[key]) return this.cache[key];
    const t = this.tex, m = new THREE.MeshStandardMaterial({ name: key, ...(FLAT[name] || { roughness: 1 }), ...(TILED[name] || {}) });
    if (TILED[name]) { m.map = t[name + '_c']; m.normalMap = t[name + '_n']; m.roughnessMap = t[name + '_r']; m.roughness = 1; const k = name === 'floor' ? 1.2 : name === 'snowfield' ? 1.5 : 1; m.normalScale.set(k, -k); }
    if (name === 'fur' || name === 'needle') { m.map = t.hair; m.alphaTest = .38; m.alphaToCoverage = true; m.side = THREE.DoubleSide; m.roughness = .95; m.envMapIntensity = .3; }
    if (name === 'snow') m.side = THREE.DoubleSide;
    this.#patch(m, mode); return this.cache[key] = m;
  }
  /** For a body that can come apart: side 0 is the one that rots away, side 1 the one underneath. U.uTurn runs from 0 to 1. */
  turning(name, side, U) {
    const key = name + ':turn' + side; if (this.cache[key]) return this.cache[key]; const base = this.get(name, 'dyn'), m = base.clone(); m.name = key; this.#patch(m, 'dyn'); const first = m.onBeforeCompile, k0 = m.customProgramCacheKey(), S = { value: side };
    m.onBeforeCompile = s => {
      first(s); s.uniforms.uTurn = U.uTurn; s.uniforms.uSide = S;
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vRest; uniform float uTurn, uSide;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvRest=position; /* he goes thin inside his clothes */ transformed-=normal*(1.-uSide)*.075*smoothstep(.15,.65,uTurn)*smoothstep(.55,.85,position.y)*smoothstep(1.66,1.45,position.y)*smoothstep(.40,.25,abs(position.x));');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vRest; uniform float uTurn, uSide;
        float tH(vec3 p){ return fract(sin(dot(p,vec3(127.1,311.7,74.7)))*43758.5453); }
        float tN(vec3 p){ vec3 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(mix(tH(i),tH(i+vec3(1,0,0)),f.x),mix(tH(i+vec3(0,1,0)),tH(i+vec3(1,1,0)),f.x),f.y),mix(mix(tH(i+vec3(0,0,1)),tH(i+vec3(1,0,1)),f.x),mix(tH(i+vec3(0,1,1)),tH(i+vec3(1,1,1)),f.x),f.y),f.z); }`)
        .replace('diffuseColor.rgb*=vTint;', `diffuseColor.rgb*=vTint;
        if(uTurn>.001&&uTurn<.999){ /* from the boots and the hands upwards; the face goes last */
          float n=tN(vRest*8.)*.6+tN(vRest*29.)*.4, o=.34*n+.66*smoothstep(.15,2.05,vRest.y-.55*smoothstep(.38,.55,abs(vRest.x))), p=smoothstep(.40,.90,uTurn)*1.04-.02;
          if(uSide<.5?o<p:o>=p) discard;
          float rot=(1.-uSide)*smoothstep(o-.16,o+.10,smoothstep(.04,.70,uTurn)*1.24-.12), l=dot(diffuseColor.rgb,vec3(.4,.4,.2));
          diffuseColor.rgb=mix(diffuseColor.rgb,l*vec3(.30,.20,.16)*(.5+n),rot*.92);
          diffuseColor.rgb=mix(vec3(.055,.002,.002),diffuseColor.rgb,smoothstep(.0,.045,abs(o-p)));
        }`);
    };
    m.customProgramCacheKey = () => k0 + 't'; return this.cache[key] = m;
  }
  /** Emissive bulbs etc. Colour comes from the tint attribute times a live level. */
  emitter(name, color) {
    if (this.cache['e:' + name]) return this.cache['e:' + name];
    const u = { value: new THREE.Color(color) }, m = new THREE.MeshBasicMaterial({ toneMapped: true }); m.level = u;
    m.onBeforeCompile = s => { s.uniforms.uLevel = u; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 _tint; varying vec3 vTint;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvTint=_tint.rgb*_tint.rgb;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vTint; uniform vec3 uLevel;').replace('#include <color_fragment>', 'diffuseColor.rgb=vTint*uLevel;'); }; m.customProgramCacheKey = () => 'emit';
    return this.cache['e:' + name] = m;
  }
  /** Frosted night window with falling snow. uFigure = (x, height, amount, sway) draws someone outside. */
  window() {
    return this.cache.window ??= new THREE.ShaderMaterial({ uniforms: { t: this.time, uFig: this.figure, uCol: this.outside }, vertexShader: 'varying vec3 w; void main(){ vec4 p=modelMatrix*vec4(position,1.); w=p.xyz; gl_Position=projectionMatrix*viewMatrix*p; }',
      fragmentShader: `varying vec3 w; uniform float t; uniform vec4 uFig; uniform vec3 uCol;
      float h(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
      float n(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
      void main(){ vec3 d=normalize(w-cameraPosition); float s=0.; for(int i=0;i<4;i++){ float k=float(i)+1.; vec3 q=w+d*k*.7/max(abs(d.z),.25); vec2 u=q.xy*vec2(3.2,3.2)/sqrt(k)+vec2(sin(t*.3+k)*.5+t*.35,t*(1.1+.15*k)); vec2 c=floor(u),f=fract(u)-.5; float r=h(c+k*17.); f-=(vec2(h(c+3.),h(c+9.))-.5)*.7; s+=smoothstep(.10,.0,length(f))*step(.45,r)*(.9/k); }
      float fr=n(w.xy*7.)*.5+n(w.xy*19.)*.3+n(w.xy*47.)*.2; float low=smoothstep(1.9,1.2,w.y); float frost=smoothstep(.42,.75,fr+low*.35);
      vec3 q=w+d*.35/max(abs(d.z),.25); vec3 c=uCol*(.35+.5*smoothstep(0.,5.,q.y)+.25*n(q.xy*.5+t*.05)); c+=uCol*s*1.6;
      vec2 p=vec2(q.x-uFig.x-sin(t*.7)*uFig.w,q.y); float H=uFig.y; float body=max(abs(p.x)-(.44-.20*smoothstep(H-.80,H-.42,p.y)),p.y-(H-.44)); float head=length((p-vec2(0,H-.27))*vec2(1.,.82))-.185; float hat=max(abs(p.x+.05*(p.y-H)*4.)-.20*(1.-smoothstep(H-.14,H+.30,p.y)),abs(p.y-H-.06)-.22); float fig=smoothstep(.05,-.05,min(body,min(head,hat)))*uFig.z; vec2 e=vec2(abs(p.x)-.062,p.y-(H-.25)); c*=1.-fig*.93; c+=fig*vec3(1.)*smoothstep(.018,.005,length(e))*1.4;
      c=mix(c,uCol*1.25,frost*.55); gl_FragColor=vec4(c,1.); }` });
  }
  #patch(m, mode) {
    const un = this.uniforms, env = this.env, st = mode === 'lm' || mode === 'vl';
    m.onBeforeCompile = s => {
      Object.assign(s.uniforms, un, { uEnv: env, uTorch: this.torch });
      s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nattribute vec4 _tint; varying vec3 vTint; ${mode === 'lm' ? 'attribute vec2 uv1; varying vec2 vLm;' : ''}${mode === 'vl' ? 'attribute vec4 _la; attribute vec4 _lb; varying vec3 vLA; varying vec3 vLB;' : ''}`)
        .replace('#include <begin_vertex>', `#include <begin_vertex>\nvTint=_tint.rgb*_tint.rgb; ${mode === 'lm' ? 'vLm=uv1;' : ''}${mode === 'vl' ? 'vLA=_la.rgb*_la.rgb; vLB=_lb.rgb*_lb.rgb;' : ''}`);
      let f = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vTint; uniform vec3 uEnv; uniform float uTorch; ${st ? 'uniform vec3 uBank[6];' : ''} ${mode === 'lm' ? 'uniform sampler2D lmA; uniform sampler2D lmB; varying vec2 vLm;' : ''}${mode === 'vl' ? 'varying vec3 vLA; varying vec3 vLB;' : ''}`).replace('#include <color_fragment>', '#include <color_fragment>\ndiffuseColor.rgb*=vTint;');
      let maps = THREE.ShaderChunk.lights_fragment_maps, begin = THREE.ShaderChunk.lights_fragment_begin;
      if (st) {
        maps = `vec3 bA,bB; ${mode === 'lm' ? 'bA=texture2D(lmA,vLm).rgb; bB=texture2D(lmB,vLm).rgb; bA*=bA; bB*=bB;' : 'bA=vLA; bB=vLB;'}
          vec3 baked=bA.r*uBank[0]+bA.g*uBank[1]+bA.b*uBank[2]+bB.r*uBank[3]+bB.g*uBank[4]+bB.b*uBank[5];
          { vec3 gN=normalize(vNormal)*(gl_FrontFacing?1.:-1.); ${mode === 'vl' && /fur|needle/.test(m.name) ? 'gN=geometryNormal;' : ''} vec3 bd=normalize(gN+.9*normalize((viewMatrix*vec4(0.,1.,0.,0.)).xyz)+1e-4); baked*=clamp(dot(geometryNormal,bd)/max(dot(gN,bd),.25),.35,1.6); }
          irradiance+=baked;\n` + maps.replace('iblIrradiance += getIBLIrradiance( geometryNormal );', '').replace('radiance += iblRadiance;','radiance += iblRadiance*min(baked*.55,vec3(1.6));');
        begin = begin.replace(/(#if \( NUM_SPOT_LIGHTS > 0 \) && defined\( RE_Direct \))/, 'reflectedLight.directDiffuse=vec3(0.);\n$1');
      } else {
        maps = maps.replace('iblIrradiance += getIBLIrradiance( geometryNormal );', 'iblIrradiance += getIBLIrradiance( geometryNormal )*uEnv;').replace('radiance += iblRadiance;','radiance += iblRadiance*uEnv;');
        // keep the held torch from burning out the hand that holds it; light it by spill instead
        if (mode === 'vm') begin = begin.replace(/(#if \( NUM_SPOT_LIGHTS > 0 \) && defined\( RE_Direct \))/, 'vec3 vmD=reflectedLight.directDiffuse, vmS=reflectedLight.directSpecular;\n$1').replace(/(#if \( NUM_DIR_LIGHTS > 0 \) && defined\( RE_Direct \))/, 'reflectedLight.directSpecular=vmS; reflectedLight.directDiffuse=vmD+diffuseColor.rgb*vec3(1.,.80,.56)*uTorch*(.08+.75*pow(max(dot(geometryNormal,normalize(vec3(-.35,.45,-.35))),0.),1.5));\n$1');
      }
      // what is painted pitch black is a hole, and a hole has no shine
      if (mode === 'dyn') f = f.replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\n{ float hole=smoothstep(.0008,.0050,max(vTint.r,max(vTint.g,vTint.b))); reflectedLight.directSpecular*=hole; reflectedLight.indirectSpecular*=hole; }');
      // Hair cards: both faces shade like the coat they grow from, strands stay crisp in the distance and roots sit in their own shadow
      if (/fur|needle/.test(m.name)) f = f.replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nnormal=normalize(vNormal); nonPerturbedNormal=normal;')
        .replace('#include <map_fragment>', 'vec4 hc=texture2D(map,vMapUv,-1.2); hc.a*=1.+max(0.,log2(max(length(dFdx(vMapUv)),length(dFdy(vMapUv)))*1024.))*.12; diffuseColor*=vec4(mix(vec3(.8),hc.rgb,.7)*mix(.55,1.,smoothstep(0.,.5,vMapUv.y)),min(hc.a,1.));');
      s.fragmentShader = f.replace('#include <lights_fragment_maps>', maps).replace('#include <lights_fragment_begin>', begin);
    };
    const fam = /fur|needle/.test(m.name) ? 'f' : ''; m.customProgramCacheKey = () => 'ss-' + mode + fam;
  }
}
