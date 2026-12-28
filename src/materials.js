// 街ぜんぶを1つの材質で描く「万能マテリアル」。素材はテクスチャ配列（Blender 製アトラス）から選ぶ。
import * as THREE from 'three';
export const G = {               // 街全体で共有するユニフォーム
  uAlb: { value: null }, uNrm: { value: null }, uTime: { value: 0 }, uNight: { value: 0 }, uLit: { value: .5 }, uWet: { value: 0 }, uWind: { value: 1 },
  uScan: { value: new THREE.Vector4(0, 0, -1, 0) }, uScanCol: { value: new THREE.Color('#35e0ff') }, uBlue: { value: new THREE.Vector4(0, 0, 0, 0) }, uXray: { value: 0 },
  uGround: { value: null }, uUrban: { value: 0 }, uFlood: { value: -9 }, uAmb: { value: new THREE.Vector3(1, 1, 1) }, uFloodC: { value: new THREE.Vector4(0, 0, 1, 0) }, uQuake: { value: 0 }
};
const HEAD_V = `
attribute vec4 aCol; attribute vec2 aUv; attribute vec2 aAux;
#ifdef USE_INSTANCING
attribute vec4 aInst;
#endif
varying vec4 vC; varying vec2 vU; flat varying float vLayer; flat varying float vKind; flat varying float vSeed; varying vec3 vW; varying vec3 vWN;
uniform float uTime,uWind,uQuake;`;
const BODY_V = `
#include <begin_vertex>
vC=aCol; vU=aUv; vLayer=aAux.x; vKind=aAux.y; vSeed=0.;
vec4 w0=vec4(transformed,1.);
#ifdef USE_INSTANCING
 vSeed=aInst.w; if(aAux.y>3.5) vC.rgb*=aInst.rgb; w0=instanceMatrix*w0;
#endif
w0=modelMatrix*w0;
if(aAux.y>2.5&&aAux.y<3.5){ float k=max(0.,position.y-1.)*.035*uWind; transformed.x+=k*sin(uTime*1.7+w0.x*.09+w0.z*.05); transformed.z+=k*.6*cos(uTime*1.3+w0.z*.08); }
if(uQuake>0.){ float k=max(0.,position.y)*uQuake*.02; transformed.x+=k*sin(uTime*17.+w0.x*.03); transformed.z+=k*cos(uTime*14.+w0.z*.03); }
vW=w0.xyz;`;
const HEAD_F = `
uniform sampler2DArray uAlb,uNrm; uniform float uTime,uNight,uLit,uWet,uXray,uUrban,uFlood; uniform vec4 uScan,uBlue,uFloodC; uniform vec3 uScanCol; uniform vec3 uBuild,uTintM,uAmb;
#ifdef TERRAIN
uniform sampler2D uGround;
#endif
varying vec4 vC; varying vec2 vU; flat varying float vLayer; flat varying float vKind; flat varying float vSeed; varying vec3 vW; varying vec3 vWN;
const float RG[16]=float[16](.62,.86,.92,.84,.58,.48,.80,.42,.78,.7,.85,.97,.9,.8,.3,.97);
const float MT[16]=float[16](0.,0.,0.,0.,0.,.25,0.,.15,0.,0.,0.,0.,0.,0.,.4,0.);
float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
vec3 lin(vec3 c){return c*(c*(c*.305306011+.682171111)+.012522878);}
float bayer(vec2 p){ivec2 i=ivec2(p)&3;int k=i.x+i.y*4;const float M[16]=float[16](0.,8.,2.,10.,12.,4.,14.,6.,3.,11.,1.,9.,15.,7.,13.,5.);return (M[k]+.5)/16.;}
float gMask; vec3 gFx;`;
/** @param {object} o terrain / own uniforms */
export function uber(o = {}) {
  const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .8, metalness: 0, side: o.side ?? THREE.FrontSide });
  m.build = { value: new THREE.Vector3(1e4, 0, 0) }; m.tintM = { value: new THREE.Color(1, 1, 1) };
  if (o.terrain) m.defines = { ...m.defines, TERRAIN: '' };
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, G, { uBuild: m.build, uTintM: m.tintM });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>' + HEAD_V).replace('#include <begin_vertex>', BODY_V)
      .replace('#include <beginnormal_vertex>', `#include <beginnormal_vertex>
      { vec3 n0=objectNormal;
      #ifdef USE_INSTANCING
        n0=mat3(instanceMatrix)*n0;
      #endif
      vWN=mat3(modelMatrix)*n0; }`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>' + HEAD_F)
      .replace('#include <map_fragment>', `
      if(uXray>0.&&vKind<4.5){ float x=uXray*.86;
       #ifndef XRAYSOLID
        if(bayer(gl_FragCoord.xy)<x) discard;
       #endif
      }
      if(vW.y>uBuild.x){ if(bayer(gl_FragCoord.xy)>uBuild.y) discard; }
      vec3 tx=texture(uAlb,vec3(vU,vLayer)).rgb; vec3 nt=texture(uNrm,vec3(vU,vLayer)).rgb; gMask=nt.z; vec3 wn=normalize(vWN);
      #ifdef TERRAIN
       vec2 gu=vec2((vW.x+620.)/1240.,(vW.z+760.)/1240.); float inb=step(0.,gu.x)*step(gu.x,1.)*step(0.,gu.y)*step(gu.y,1.);
       vec3 gc=mix(lin(vC.rgb),texture(uGround,gu).rgb,inb*smoothstep(0.,.03,min(min(gu.x,1.-gu.x),min(gu.y,1.-gu.y))));
       vec3 tx2=texture(uAlb,vec3(vU*2.6,11.)).rgb,tx3=texture(uAlb,vec3(vU*.43+.37,11.)).rgb; gc*=mix(vec3(1.),tx2*1.4,.62)*mix(vec3(1.),tx3*1.4,.38);
       float cy=(1.-smoothstep(.12,.45,abs(vW.y-4.)))*smoothstep(.985,.999,wn.y); float d=length((vW.xz-vec2(70.,-35.))*vec2(1.,1.15)); float ub=cy*(1.-smoothstep(uUrban-60.,uUrban,d+30.*(texture(uAlb,vec3(vU*.13,15.)).r-.8)*4.));
       gc=mix(gc,lin(vec3(.60,.66,.47))*tx2*1.15,ub*.85); diffuseColor.rgb=gc; gMask=0.;
      #else
       diffuseColor.rgb=tx*lin(vC.rgb)*uTintM;
      #endif
      float up=clamp(wn.y,0.,1.); diffuseColor.rgb*=1.-.38*uWet*(1.-gMask);`)
      .replace('#include <roughnessmap_fragment>', `float roughnessFactor=mix(RG[int(vLayer+.5)],.07,gMask); roughnessFactor=mix(roughnessFactor,min(roughnessFactor,.32),uWet*up*.8);`)
      .replace('#include <metalnessmap_fragment>', `float metalnessFactor=mix(MT[int(vLayer+.5)],.35,gMask);`)
      .replace('#include <normal_fragment_maps>', `
      { vec2 t2=nt.xy*2.-1.; vec3 q0=dFdx(-vViewPosition),q1=dFdy(-vViewPosition); vec2 s0=dFdx(vU),s1=dFdy(vU); vec3 N=normal;
        vec3 q1p=cross(q1,N),q0p=cross(N,q0); vec3 T=q1p*s0.x+q0p*s1.x,Bt=q1p*s0.y+q0p*s1.y; float dt=max(dot(T,T),dot(Bt,Bt)); float sc=dt==0.?0.:inversesqrt(dt);
        float fd=1.-smoothstep(150.,900.,length(vViewPosition)); normal=normalize(T*(t2.x*sc*fd)+Bt*(t2.y*sc*fd)+N*sqrt(max(.05,1.-dot(t2,t2)))); }`)
      .replace('#include <aomap_fragment>', `
      { float ao=mix(.22,1.,vC.a); reflectedLight.indirectDiffuse*=ao*uAmb; reflectedLight.indirectSpecular*=ao*mix(vec3(1.),uAmb,roughnessFactor); reflectedLight.directDiffuse*=mix(.72,1.,vC.a); }`)
      .replace('#include <emissivemap_fragment>', `
      gFx=vec3(0.);
      if(gMask>.3&&vLayer>5.5&&vLayer<10.5){ vec2 cn=vLayer<6.5?vec2(4.):vLayer<7.5?vec2(8.,4.):vLayer<8.5?vec2(4.):vLayer<9.5?vec2(4.,1.):vec2(4.,2.); vec2 cl=floor(vU*cn); float h=h21(cl+vSeed*37.7+vec2(vLayer,floor(vW.x*.02+vW.z*.02))),h2=h21(cl*1.7+vSeed*11.+3.);
        float on=smoothstep(h-.02,h+.02,uLit*(vLayer>8.5&&vLayer<9.5?2.:1.)); vec3 wc=vLayer>6.5&&vLayer<8.5?mix(vec3(1.,.84,.58),vec3(.80,.90,1.),h2*h2):mix(vec3(1.,.70,.36),vec3(1.,.88,.62),h2); gFx+=wc*on*uNight*gMask*(.28+.75*h2*h2); }
      if(uNight>.02&&vKind<4.5){ float cd=length((vW.xz-vec2(60.,-45.))*vec2(1.,1.12)); float lit=exp(-max(0.,vW.y-4.5)/10.)*(1.-smoothstep(uUrban*.75,uUrban+70.,cd)); float pl=.35+.65*pow(.5+.5*sin(vW.x*.21)*sin(vW.z*.21),1.6); float rd=vLayer>1.5&&vLayer<3.5?1.35:.62; gFx+=diffuseColor.rgb*vec3(1.,.72,.42)*lit*pl*rd*uNight*.85; }
      if(vKind>.5&&vKind<1.5) gFx+=lin(vC.rgb)*uNight*4.5; if(vKind>1.5&&vKind<2.5) gFx+=lin(vC.rgb)*(1.2+2.2*step(.5,fract(uTime*.6+vSeed)));
      if(uScan.w>0.){ float d=distance(vW.xz,uScan.xy); float ring=exp(-pow((d-uScan.z)/5.,2.)); float in_=smoothstep(uScan.z,uScan.z-3.,d); vec2 g=abs(fract(vW.xz/8.)-.5); float gl=smoothstep(.46,.495,max(g.x,g.y)); float ct=smoothstep(.40,.48,abs(fract(vW.y/2.5)-.5)); gFx+=uScanCol*uScan.w*(ring*2.2+in_*(gl*.55+ct*.5+.05)); }
      if(vW.y>uBuild.x){ vec2 g=abs(fract(vW.xz/3.)-.5); gFx+=vec3(.08,.55,1.)*(.5+.6*step(.42,max(g.x,g.y))+.4*step(.4,abs(fract(vW.y/3.)-.5))); }
      gFx+=vec3(1.,.72,.25)*uBuild.z*exp(-abs(vW.y-uBuild.x)*.55);
      totalEmissiveRadiance+=gFx;`)
      .replace('#include <opaque_fragment>', `
      if(uBlue.w>0.){ float d=distance(vW.xz,uBlue.xy); float k=uBlue.w*smoothstep(uBlue.z,uBlue.z-14.,d); vec2 g=abs(fract(vW.xz/6.+.5)-.5); float gy=abs(fract(vW.y/4.)-.5); float fr=pow(1.-abs(dot(normalize(vViewPosition),normal)),2.); float ln=max(step(.47,max(g.x,g.y)),step(.46,gy)*(1.-up)); vec2 fw=fwidth(vU*4.); float lum=dot(outgoingLight,vec3(.3,.6,.1));
        vec3 bp=vec3(.012,.085,.26)+vec3(.10,.42,.75)*(lum*.55+fr*.8)+vec3(.35,.75,1.)*ln*.55; outgoingLight=mix(outgoingLight,bp,k); outgoingLight+=vec3(.3,.8,1.)*uBlue.w*exp(-pow((d-uBlue.z)/7.,2.))*1.6; }
      if(vKind>4.5) outgoingLight=lin(vC.rgb)*(1.1+.5*sin(uTime*3.+vW.x*.08+vW.z*.08));
      #include <opaque_fragment>`);
    m.userData.s = s;
  };
  m.customProgramCacheKey = () => 'uber' + (o.terrain ? 'T' : '') + (o.solid ? 'S' : '');
  if (o.solid) m.defines = { ...m.defines, XRAYSOLID: '' };
  return m;
}
/** 計画中の建造物を映すホログラム */
export function hologram(col = '#3cc8ff') {
  return new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: { uTime: G.uTime, uCol: { value: new THREE.Color(col) }, uA: { value: 0 }, uTop: { value: 1e4 } },
    vertexShader: `varying vec3 vN,vV,vW; void main(){ vec4 p=vec4(position,1.);
      #ifdef USE_INSTANCING
       p=instanceMatrix*p;
      #endif
      vec4 w=modelMatrix*p; vW=w.xyz; vN=normalize(mat3(modelMatrix)*normal); vV=normalize(cameraPosition-w.xyz); gl_Position=projectionMatrix*viewMatrix*w; }`,
    fragmentShader: `uniform float uTime,uA,uTop; uniform vec3 uCol; varying vec3 vN,vV,vW; void main(){ if(vW.y>uTop) discard; float f=pow(1.-abs(dot(normalize(vN),normalize(vV))),1.6); float s=.5+.5*sin(vW.y*2.2-uTime*5.); vec2 g=abs(fract(vW.xz/5.)-.5); float l=step(.47,max(g.x,g.y))+step(.46,abs(fract(vW.y/4.)-.5)); gl_FragColor=vec4(uCol*(.10+f*.8+s*.09+l*.28),1.)*uA; }` });
}
export function geometry(man, bin, name) {
  const d = man[name]; if (!d) throw Error('mesh ' + name); const g = new THREE.BufferGeometry(), n = d.v; let o = d.o;
  // 列ごと（SoA, Fortran order）に並んだ量子化データを戻す
  const q = new Uint16Array(bin, o, n * 3); o += n * 6; const p = new Float32Array(n * 3); for (let k = 0; k < 3; k++) for (let i = 0; i < n; i++) p[i * 3 + k] = q[k * n + i] * d.s + d.lo[k];
  const u = new Int16Array(bin, o, n * 2); o += n * 4; const uv = new Float32Array(n * 2); for (let i = 0; i < n; i++) { uv[i * 2] = u[i] / 256; uv[i * 2 + 1] = u[n + i] / 256; }
  const nr = new Int8Array(bin, o, n * 3); o += n * 3; const nn = new Int8Array(n * 4); for (let i = 0; i < n; i++) { nn[i * 4] = nr[i]; nn[i * 4 + 1] = nr[n + i]; nn[i * 4 + 2] = nr[2 * n + i]; }
  const c = new Uint8Array(bin, o, n * 4); o += n * 4; const cc = new Uint8Array(n * 4); for (let k = 0; k < 4; k++) for (let i = 0; i < n; i++) cc[i * 4 + k] = c[k * n + i];
  const a = new Uint8Array(bin, o, n * 2), aa = new Uint8Array(n * 4); for (let i = 0; i < n; i++) { aa[i * 4] = a[i]; aa[i * 4 + 1] = a[n + i]; }
  g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('aUv', new THREE.BufferAttribute(uv, 2));
  g.setAttribute('normal', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(nn, 4), 3, 0, true)); g.setAttribute('aCol', new THREE.BufferAttribute(cc, 4, true)); g.setAttribute('aAux', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(aa, 4), 2, 0, false));
  g.setIndex(new THREE.BufferAttribute(d.b ? new Uint32Array(bin, d.io, d.i) : new Uint16Array(bin, d.io, d.i), 1)); g.computeBoundingSphere(); g.computeBoundingBox(); return g;
}
export function textureArray(img, size, srgb) {
  const cv = document.createElement('canvas'); cv.width = cv.height = size * 4; const x = cv.getContext('2d', { willReadFrequently: true }); x.drawImage(img, 0, 0, size * 4, size * 4);
  const out = new Uint8Array(size * size * 4 * 16); for (let i = 0; i < 16; i++) { const d = x.getImageData((i % 4) * size, (i >> 2) * size, size, size).data, w = size * 4; for (let y = 0; y < size; y++) out.set(d.subarray(y * w, y * w + w), (i * size + size - 1 - y) * w); }
  const t = new THREE.DataArrayTexture(out, size, size, 16); t.format = THREE.RGBAFormat; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true; return t;
}
