// 仕上げ：ブルーム・トーンマッピング・色調・ジオラマ風ぼかし
import * as THREE from 'three';
const VS = 'varying vec2 u; void main(){ u=uv; gl_Position=vec4(position.xy,0.,1.); }';
export class Post {
  constructor(r) {
    this.r = r; this.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); this.q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); this.q.frustumCulled = false; this.sc = new THREE.Scene(); this.sc.add(this.q); this.mips = []; this.bloom = true; this.samples = 4;
    const M = (fs, u) => new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: fs, uniforms: u, depthTest: false, depthWrite: false });
    this.down = M(`varying vec2 u; uniform sampler2D t; uniform vec2 px; uniform float th; void main(){ vec3 c=texture2D(t,u).rgb*4.; for(int i=0;i<4;i++){ vec2 o=vec2(i<2?-1.:1.,i%2==0?-1.:1.); c+=texture2D(t,u+o*px).rgb; } c/=8.; c=min(c,vec3(12.)); if(th>0.){ float l=max(c.r,max(c.g,c.b)); c*=smoothstep(th,th+.9,l); } gl_FragColor=vec4(c,1.); }`, { t: { value: null }, px: { value: new THREE.Vector2() }, th: { value: 0 } });
    this.up = M(`varying vec2 u; uniform sampler2D t; uniform vec2 px; void main(){ vec3 c=vec3(0.); for(int i=0;i<8;i++){ float a=float(i)*.7854; float w=i%2==0?1.:2.; c+=texture2D(t,u+vec2(cos(a),sin(a))*px*(i%2==0?2.:1.4)).rgb*w; } gl_FragColor=vec4(c/12.,1.); }`, { t: { value: null }, px: { value: new THREE.Vector2() } }); this.up.blending = THREE.AdditiveBlending; this.up.transparent = true;
    this.out = M(`varying vec2 u; uniform sampler2D t,b,s; uniform float uB,uExp,uVig,uTilt,uSat,uFade,uAsp,uFl; uniform vec3 uTint; uniform vec2 uFocus;
      vec3 aces(vec3 x){ const mat3 A=mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777),B=mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602); x=A*x; vec3 a=x*(x+.0245786)-.000090537,c=x*(.983729*x+.432951)+.238081; return clamp(B*(a/c),0.,1.); }
      void main(){ vec3 c=texture2D(t,u).rgb; float d=abs(u.y-uFocus.y); float k=smoothstep(uFocus.x,uFocus.x+.38,d)*uTilt; if(k>.01) c=mix(c,texture2D(s,u).rgb,k*.85); c+=texture2D(b,u).rgb*uB; c*=uExp*uTint; c=aces(c); float l=dot(c,vec3(.2126,.7152,.0722)); c=mix(vec3(l),c,uSat); c=mix(c,c*c*(3.-2.*c),.42); vec2 v=(u-.5)*vec2(min(1.,uAsp),1.); c*=1.-uVig*smoothstep(.25,.85,length(v)*1.25); c=pow(c,vec3(1./2.2)); c=mix(c,vec3(1.),uFl); c*=1.-uFade; c+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5)-.5)/255.; gl_FragColor=vec4(c,1.); }`,
      { t: { value: null }, b: { value: null }, s: { value: null }, uB: { value: .42 }, uExp: { value: 1.2 }, uVig: { value: .28 }, uTilt: { value: .55 }, uSat: { value: 1.16 }, uFade: { value: 0 }, uAsp: { value: 1 }, uFl: { value: 0 }, uTint: { value: new THREE.Vector3(1, 1, 1) }, uFocus: { value: new THREE.Vector2(.2, .5) } });
  }
  size(w, h) {
    this.rt?.dispose(); this.mips.forEach(m => m.dispose()); const o = { type: THREE.HalfFloatType, depthBuffer: true, samples: this.samples }; this.rt = new THREE.WebGLRenderTarget(w, h, o); this.mips = []; let a = w, b = h; for (let i = 0; i < 6; i++) { a = Math.max(2, a >> 1); b = Math.max(2, b >> 1); this.mips.push(new THREE.WebGLRenderTarget(a, b, { type: THREE.HalfFloatType, depthBuffer: false })); } this.out.uniforms.uAsp.value = w / h; this.soft ||= null; this.soft?.dispose(); this.soft = new THREE.WebGLRenderTarget(w >> 1, h >> 1, { type: THREE.HalfFloatType, depthBuffer: false });
  }
  pass(m, dst, clear = true) { this.q.material = m; const r = this.r; r.setRenderTarget(dst); const ac = r.autoClear; r.autoClear = clear; r.render(this.sc, this.cam); r.autoClear = ac; }
  render(scene, cam) {
    const r = this.r; r.setRenderTarget(this.rt); r.clear(); r.render(scene, cam); const d = this.down.uniforms, u = this.up.uniforms, o = this.out.uniforms, set = (U, t) => { U.t.value = t.texture; U.px.value.set(1 / t.width, 1 / t.height); };
    if (this.bloom) { set(d, this.rt); d.th.value = 0; this.pass(this.down, this.soft); set(d, this.soft); d.th.value = 0; const tmp = this.mips[1]; this.pass(this.down, tmp); set(u, tmp); this.up.blending = THREE.NoBlending; this.pass(this.up, this.soft); this.up.blending = THREE.AdditiveBlending;
      let s = this.rt; this.mips.forEach((m, i) => { set(d, s); d.th.value = i ? 0 : this.th ?? .95; this.pass(this.down, m); s = m; }); for (let i = this.mips.length - 1; i > 0; i--) { set(u, this.mips[i]); this.pass(this.up, this.mips[i - 1], false); } o.b.value = this.mips[0].texture; o.s.value = this.soft.texture; } else { o.uB.value = 0; o.uTilt.value = 0; }
    o.t.value = this.rt.texture; this.pass(this.out, null);
  }
}
