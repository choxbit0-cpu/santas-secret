/**
 * The fear shader. Two dials: murk (how far the colours have rotted) follows the lighting mood,
 * and dread (how close something is) follows the monsters. Runs on the raw picture, before bloom and tone mapping.
 * It keeps a small copy of the last frame, so that faces stay behind for a moment after you look away.
 */
import * as THREE from 'three';
import { Pass } from 'postprocessing';
const VERT = 'varying vec2 vUv; void main(){ vUv=position.xy*.5+.5; gl_Position=vec4(position.xy,1.,1.); }';
const FRAG = `
precision highp float; varying vec2 vUv; uniform sampler2D tIn,tOld,tDepth; uniform vec2 uRes,uAt,uClip; uniform float uT,uMurk,uD,uBeat,uJolt,uSee,uWarp,uKeep; uniform mat4 uInv; uniform mat3 uCam;
float h1(float p){ p=fract(p*.1031); p*=p+33.33; p*=p+p; return fract(p); }
float h2(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float h3(vec3 p){ p=fract(p*.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); }
float n3(vec3 p){ vec3 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z); }
float lum(vec3 c){ return dot(c,vec3(.2126,.7152,.0722)); }
vec3 pic(vec2 u){ return min(texture2D(tIn,clamp(u,.001,.999)).rgb,vec3(12.)); }
float cap(vec2 p,vec2 a,vec2 b,float r0,float r1){ vec2 q=p-a,d=b-a; float k=clamp(dot(q,d)/dot(d,d),0.,1.); return length(q-d*k)-mix(r0,r1,k); }
/* Somebody standing in the dark. x: body, y: face, z: the holes in the face. */
vec3 figure(vec2 p,float k){
  vec2 hd=p-vec2(.03*sin(k*40.),.40); float a=.5*(h1(k*7.3)-.5); hd=mat2(cos(a),-sin(a),sin(a),cos(a))*hd;
  float b=cap(p,vec2(0.,.27),vec2(0.,-.1),.085,.06); b=min(b,cap(p,vec2(-.10,.27),vec2(-.15,-.22),.026,.014)); b=min(b,cap(p,vec2(.10,.27),vec2(.14,-.26),.026,.014)); b=min(b,cap(p,vec2(-.04,-.1),vec2(-.06,-.52),.04,.022)); b=min(b,cap(p,vec2(.04,-.1),vec2(.05,-.52),.04,.022));
  float f=length(hd*vec2(1.5,.92))-.090; float e=min(length((hd-vec2(-.028,.018))*vec2(1.,.8)),length((hd-vec2(.028,.018))*vec2(1.,.8)))-.013; float m=length((hd-vec2(.004,-.046))*vec2(1.6,.48))-.017;
  return vec3(smoothstep(.02,-.02,min(b,f)),smoothstep(.02,-.06,f)*(.55+.45*smoothstep(-.09,.08,hd.y+hd.x*.8)),smoothstep(.020,-.010,min(e,m))); }
void main(){
  float asp=uRes.x/uRes.y,w=uD*uWarp; vec2 c=vUv-.5; c.x*=asp; float r=length(c); vec2 u=vUv;
  /* the walls breathe, worst at the edge of sight */
  vec2 fl=vec2(n3(vec3(c*3.,uT*.45)),n3(vec3(c*3.+9.,uT*.38)))-.5; u+=fl*w*.024*smoothstep(.12,.9,r); u-=c*vec2(1./asp,1.)*uBeat*w*.012*r;
  /* the picture bends round whatever is looking at you, and stretches its face */
  vec2 m=vUv-uAt; float md=length(m*vec2(asp,.72)),pull=uSee*w*exp(-md*md*22.); u-=m*pull*vec2(.10,.30)*(1.+.35*uBeat);
  /* smear outwards */
  vec2 dir=u-mix(vec2(.5),uAt,uSee*.5); float am=w*.018*smoothstep(.35,1.,r)+uJolt*.035; vec3 col=vec3(0.); for(int i=0;i<7;i++) col+=pic(u-dir*am*float(i)/6.); col/=7.;
  /* murk: everything goes the colour of old wallpaper, olive in one place and rust in another. Real red survives, and burns. */
  if(uMurk>.001){ float l=lum(col),red=smoothstep(.45,.80,(col.r-max(col.g,col.b))/(col.r+.0005)),patchy=smoothstep(.3,.7,n3(vec3(c*1.4+uCam[2].xz*2.5,uT*.05))); vec3 wall=mix(vec3(1.62,.95,.24),vec3(1.32,1.10,.20),patchy); vec3 g=mix(l*wall,col*vec3(1.25,.42,.40),red); g=mix(g,vec3(l*1.30,l*.90,l*.58),smoothstep(.5,2.4,l)*.8); g=mix(g,col,.28)*1.12;
    float gl=lum(g); g*=1.+1.1*exp(-gl*26.); g+=wall*.0024*smoothstep(1.25,.2,r); g*=mix(.62,1.,smoothstep(.0,.012,lum(g))); col=mix(col,g,uMurk); }
  /* figures. They keep their place in the room, and are never where you look. */
  vec4 v=uInv*vec4(vUv*2.-1.,1.,1.); vec3 d=normalize(uCam*(v.xyz/v.w)),fw=-uCam[2]; float z=texture2D(tDepth,u).x*2.-1.,far=2.*uClip.x*uClip.y/(uClip.y+uClip.x-z*(uClip.y-uClip.x));
  float hollow=smoothstep(.22,1.,uD*.8+uMurk*.3)*step(.12,uD);
  if(hollow>.001){ const float N=13.; float step1=6.28318/N,az=atan(d.x,-d.z),el=asin(clamp(d.y,-1.,1.)),id=floor(az/step1); float e=uT/7.+h1(id+40.)*9.,ep=floor(e),k=h2(vec2(id+20.,ep)),life=smoothstep(0.,.25,fract(e))*smoothstep(1.,.8,fract(e));
    if(k<.30+.45*uD){ float k2=h1(k*91.+ep),siz=mix(.30,.52,k2),ca=(id+.5+(k2-.5)*.4)*step1; vec3 fd=vec3(sin(ca),0.,-cos(ca)); float off=acos(clamp(dot(normalize(vec3(fw.x,.0001,fw.z)),fd),-1.,1.)); vec2 p=vec2(az-ca,el+.03)/siz; p.x+=(n3(vec3(p*7.,uT*1.4))-.5)*.035; vec3 F=figure(p,k);
      float l=lum(col),on=hollow*life*smoothstep(.24,.46,off)*smoothstep(2.4,4.5,far); float black=1.-smoothstep(.006,.05,l); col*=1.-F.x*on*.72*(1.-smoothstep(.1,.5,l)); col+=on*black*F.y*(1.-F.z)*vec3(.0135,.0112,.0062)*(1.+uD); } }
  /* what you just saw stays a moment longer than it should */
  vec3 old=min(texture2D(tOld,vUv+vec2(0.,-.0012)*uD).rgb,vec3(.7)); col=max(col,old*vec3(.86,.60,.46)*uKeep*.42);
  /* the dark comes in from the edges, in fingers, with something wet along them */
  vec2 q=(vUv-.5)*vec2(2.35,2.); float rr=length(q); vec2 dn=q/max(rr,.001); float ri=1.-abs(2.*n3(vec3(dn*5.5,rr*1.5-uT*.16))-1.),fi=ri*.65+.35*(1.-abs(2.*n3(vec3(dn*13.,rr*3.-uT*.24+5.))-1.)); fi*=fi*fi; /* corners only: the middle and the sides stay clear, however bad it gets */ float edge=mix(2.1,1.34,uD)-fi*.20*uD-.04*uBeat*uD,dark=smoothstep(edge,edge+.42,rr); float lip=dark*(1.-dark)*4.*smoothstep(.25,.8,fi);
  col*=1.-dark*.82; col+=vec3(.030,.0015,.0010)*lip*uD*uD*(.5+.5*uBeat);
  /* the moment it sees you */
  col=mix(col,vec3(lum(col)*2.4,lum(col)*.10,lum(col)*.06),uJolt*.32); gl_FragColor=vec4(max(col,0.),1.); }`;
const KEEP = 'precision highp float; varying vec2 vUv; uniform sampler2D tNow,tOld; uniform float uK; void main(){ vec3 a=min(texture2D(tNow,vUv).rgb,vec3(2.)),b=texture2D(tOld,vUv).rgb; gl_FragColor=vec4(max(a,b*uK),1.); }';
const mat = (f, u) => new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: f, uniforms: Object.fromEntries(Object.entries(u).map(([k, v]) => [k, { value: v }])), depthTest: false, depthWrite: false, toneMapped: false });
export class Dread extends Pass {
  constructor(camera) {
    super('Dread'); this.eye = camera; this.needsDepthTexture = true; const t = () => new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, depthBuffer: false }); this.old = t(); this.next = t();
    this.main = mat(FRAG, { tIn: null, tOld: null, tDepth: null, uRes: new THREE.Vector2(1, 1), uAt: new THREE.Vector2(.5, .5), uClip: new THREE.Vector2(.03, 60), uT: 0, uMurk: 0, uD: 0, uBeat: 0, uJolt: 0, uSee: 0, uWarp: 1, uKeep: 0, uInv: new THREE.Matrix4(), uCam: new THREE.Matrix3() }); this.copy = mat(KEEP, { tNow: null, tOld: null, uK: 0 }); this.u = this.main.uniforms; this.fullscreenMaterial = this.main;
  }
  setDepthTexture(t) { this.u.tDepth.value = t; }
  setSize(w, h) { this.u.uRes.value.set(w, h); const a = Math.max(2, w >> 2), b = Math.max(2, h >> 2); this.old.setSize(a, b); this.next.setSize(a, b); }
  render(gl, input, output, dt = .016) {
    const u = this.u, c = this.eye; if (this.wipe) u.uKeep.value = 0; u.tIn.value = input.texture; u.tOld.value = this.old.texture; u.uClip.value.set(c.near, c.far); u.uInv.value.copy(c.projectionMatrixInverse); u.uCam.value.setFromMatrix4(c.matrixWorld);
    this.fullscreenMaterial = this.main; gl.setRenderTarget(this.renderToScreen ? null : output); gl.render(this.scene, this.camera);
    this.copy.uniforms.tNow.value = input.texture; this.copy.uniforms.tOld.value = this.old.texture; this.copy.uniforms.uK.value = this.wipe ? 0 : Math.exp(-dt * 2.6); this.wipe = false; this.fullscreenMaterial = this.copy; gl.setRenderTarget(this.next); gl.render(this.scene, this.camera); [this.old, this.next] = [this.next, this.old]; this.fullscreenMaterial = this.main;
  }
}
