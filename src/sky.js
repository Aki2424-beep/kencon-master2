// 空・太陽・海。時刻と天気から光をつくる。
import * as THREE from 'three'; import { G } from './materials.js';
const C = h => new THREE.Color(h);
//        時  天頂      地平      雲      太陽光    強さ  環境光 夜 月
const K = [[0, '#050b1e', '#142241', '#1b2540', '#9db8ff', 1.25, .42, 1], [4.6, '#0a1531', '#33406a', '#3a4468', '#9db4ff', .8, .42, 1], [6, '#3f6fb0', '#f7b98a', '#ffd9bf', '#ffae74', 3.2, .6, .3], [8, '#3f83cf', '#cfe3ee', '#ffffff', '#ffdfb4', 5.2, .95, 0], [12, '#2f79cf', '#c3deef', '#ffffff', '#fff1da', 5.8, 1.1, 0], [15.6, '#3a80cc', '#d9e2e2', '#fffaf2', '#ffdfae', 5.6, 1.0, 0], [17.4, '#3b62a6', '#ffc48a', '#ffd2ab', '#ffa257', 5.0, .75, .25], [18.5, '#2a3a78', '#f0826a', '#c9758c', '#ff7a48', 2.2, .5, .75], [19.6, '#0d1838', '#38406e', '#39426b', '#9db8ff', 1.0, .46, 1], [24, '#050b1e', '#142241', '#1b2540', '#9db8ff', 1.25, .42, 1]];
export const NOISE = `float hs(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hs(i),hs(i+vec2(1,0)),f.x),mix(hs(i+vec2(0,1)),hs(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*ns(p);p=p*2.03+17.;a*=.5;}return s;}`;
export const SKY = `uniform vec3 uZen,uHor,uCloud,uSunC,uSunD; uniform float uStars,uStorm,uTime,uFlash;
vec3 skyBase(vec3 d){ float h=max(d.y,0.); vec3 c=mix(uHor,uZen,pow(smoothstep(0.,.62,h),.62)); float s=max(dot(d,uSunD),0.); c+=uSunC*(pow(s,8.)*.10+pow(s,60.)*.22); c=mix(c,vec3(.16,.19,.22)*(1.-.6*uStars)+uHor*.10,uStorm*.86); return c+uFlash*vec3(.5,.6,.8); }`;
export class Sky {
  constructor(scene, renderer) {
    this.u = { uZen: { value: C('#2f79cf') }, uHor: { value: C('#c3deef') }, uCloud: { value: C('#fff') }, uSunC: { value: C('#fff') }, uSunD: { value: new THREE.Vector3(0, 1, 0) }, uStars: { value: 0 }, uStorm: { value: 0 }, uTime: G.uTime, uFlash: { value: 0 } };
    const mk = env => new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, depthTest: false, uniforms: this.u, defines: env ? { ENV: 1 } : {}, vertexShader: `varying vec3 vD; void main(){ vD=position; vec4 p=projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position,1.); gl_Position=p.xyww; }`,
      fragmentShader: NOISE + SKY + `varying vec3 vD; void main(){ vec3 d=normalize(vD); vec3 c=skyBase(d);
        #ifndef ENV
        float s=max(dot(d,uSunD),0.); c+=uSunC*smoothstep(.99955,.9998,s)*mix(5.,1.2,uStars)*(1.-uStorm);
        if(d.y>.0&&uStars>0.){ vec2 q=d.xz/(d.y+.35)*95.; vec2 i=floor(q); float r=hs(i); vec2 o=fract(q)-.5-(vec2(hs(i+3.),hs(i+7.))-.5)*.6; c+=vec3(.9,.95,1.)*step(.955,r)*smoothstep(.11,.0,length(o))*uStars*(.55+.45*sin(uTime*2.+r*90.))*smoothstep(.03,.25,d.y)*(1.-uStorm); }
        #endif
        if(d.y>.012){ vec2 q=d.xz/(d.y+.16)*1.5+vec2(uTime*.004,uTime*.0015)*(1.+uStorm*7.); float n=fb(q+fb(q*1.8)*.55); float cv=smoothstep(mix(.54,.26,uStorm),mix(.86,.66,uStorm),n); float lt=fb(q+uSunD.xz*.22+fb(q*1.8)*.55); vec3 cc=mix(uCloud,uCloud*.62+uHor*.12,smoothstep(.35,.85,lt)); cc=mix(cc,vec3(.17,.19,.225)*(1.-.55*uStars)*(.6+1.1*n),uStorm); cc+=uFlash*n*vec3(.9,1.,1.3); c=mix(c,cc,cv*smoothstep(.012,.17,d.y)*.93); }
        gl_FragColor=vec4(c,1.); }` });
    const g = new THREE.SphereGeometry(1, 40, 24); this.mesh = new THREE.Mesh(g, mk(false)); this.mesh.frustumCulled = false; this.mesh.renderOrder = -10; scene.add(this.mesh);
    this.envScene = new THREE.Scene(); const e = new THREE.Mesh(g, mk(true)); e.frustumCulled = false; this.envScene.add(e); const gr = new THREE.Mesh(new THREE.CircleGeometry(9, 24).rotateX(-Math.PI / 2), this.gm = new THREE.MeshBasicMaterial({ color: '#59664a' })); gr.position.y = -.35; this.envScene.add(gr);
    this.pm = new THREE.PMREMGenerator(renderer); this.scene = scene; scene.fog = new THREE.FogExp2(0xc3deef, .0005);
    this.sun = new THREE.DirectionalLight(0xffffff, 3); scene.add(this.sun, this.sun.target); this.hemi = new THREE.HemisphereLight(0xbfd9ff, 0x6b7355, .35); scene.add(this.hemi); this.hour = -1; this.storm = 0; this.last = null;
  }
  set(hour, storm, force) {
    hour = (hour + 24) % 24; let i = 0; while (K[i + 1][0] < hour) i++; const a = K[i], b = K[i + 1], t = (hour - a[0]) / (b[0] - a[0]), mix = k => C(a[k]).lerp(C(b[k]), t), num = k => a[k] + (b[k] - a[k]) * t, u = this.u;
    u.uZen.value.copy(mix(1)); u.uHor.value.copy(mix(2)); u.uCloud.value.copy(mix(3)); const sc = mix(4), night = num(7); u.uStorm.value = storm; u.uStars.value = Math.max(0, night * 1.2 - .2);
    // 太陽は南寄りを東から西へ。夜は月
    const day = hour > 5.4 && hour < 18.9, h = day ? (hour - 5.4) / 13.5 : ((hour + 24 - 18.9) % 24) / 10.5, az = Math.PI * (h - .5) * 1.12, el = Math.sin(h * Math.PI) * (day ? .92 : .8) + .06; const d = u.uSunD.value.set(-Math.sin(az) * Math.cos(el), Math.sin(el) * .86, Math.cos(az) * .5 * Math.cos(el) + .34).normalize(); this.dir = d;
    const it = num(5) * (1 - .82 * storm) * THREE.MathUtils.smoothstep(d.y, .02, .16); this.sun.color.copy(sc); this.sun.intensity = it; u.uSunC.value.copy(sc).multiplyScalar(Math.min(1.6, num(5) * .55) * (1 - storm));
    this.hemi.intensity = .16 + num(6) * .32; this.hemi.color.copy(u.uZen.value).lerp(u.uHor.value, .5); this.hemi.groundColor.set('#6f7654').multiplyScalar(.3 + num(6) * .6);
    const f = this.scene.fog.color.copy(u.uHor.value).lerp(u.uZen.value, .18); f.lerp(C('#2b3238').multiplyScalar(1 - .6 * u.uStars.value), storm * .85); this.scene.fog.density = .00036 + storm * .0011;
    this.amb = num(6) * (1 - .45 * storm); this.scene.environmentIntensity = .3 + .95 * this.amb; G.uNight.value = Math.min(1, night + storm * .45); this.night = night; { const d = (1 - Math.min(1, night * 1.6)) * (1 - storm * .6); G.uAmb.value.set(1 + .42 * d, 1 + .16 * d, 1 - .10 * d); }
    const key = Math.round(hour * 3) + storm.toFixed(1); if (force || key !== this.last) { this.last = key; this.gm.color.set('#5f6a4c').multiplyScalar(.12 + num(6) * .75); const o = this.env; this.env = this.pm.fromScene(this.envScene, 0, .1, 100); this.scene.environment = this.env.texture; o?.dispose(); }
    this.hour = hour; this.storm = storm;
  }
}
export function makeWater(sky, height, refl) {
  const g = new THREE.PlaneGeometry(1, 1, 220, 220).rotateX(-Math.PI / 2), p = g.attributes.position; for (let i = 0; i < p.count; i++) { let x = p.getX(i) * 2, z = p.getZ(i) * 2; const s = v => Math.sign(v) * (Math.abs(v) * 420 + Math.abs(v) ** 6 * 6500); p.setXYZ(i, s(x), 0, s(z) + 120); }
  const m = new THREE.ShaderMaterial({ transparent: true, uniforms: { ...sky.u, uH: { value: height }, uRef: { value: refl?.texture || null }, uRefOn: { value: 0 }, uRefM: { value: new THREE.Matrix4() }, uClear: { value: 0 }, uWave: { value: 0 }, uLevel: { value: 0 }, uFog: { value: 0 }, uFogC: { value: null }, uSunI: { value: 1 }, uNightW: G.uNight, uXray: G.uXray, uScan: G.uScan, uScanCol: G.uScanCol, uBlue: G.uBlue },
    vertexShader: `uniform float uTime,uWave,uLevel; varying vec3 vW; varying vec4 vR; uniform mat4 uRefM; void main(){ vec4 w=modelMatrix*vec4(position,1.); float a=(.10+uWave*1.7)*smoothstep(95.,230.,w.z); w.y+=uLevel+a*(sin(w.x*.045+uTime*1.1)+sin(w.z*.06-uTime*1.4+w.x*.02)+.6*sin((w.x+w.z)*.11+uTime*2.1)); vW=w.xyz; vR=uRefM*w; gl_Position=projectionMatrix*viewMatrix*w; }`,
    fragmentShader: NOISE + SKY + `uniform sampler2D uH,uRef; uniform float uRefOn,uClear,uWave,uFog,uSunI,uNightW,uXray,uLevel; uniform vec3 uFogC,uScanCol; uniform vec4 uScan,uBlue; varying vec3 vW; varying vec4 vR;
      vec2 wv(vec2 p,float t){ return vec2(ns(p+vec2(t,t*.4))-ns(p+vec2(t+.35,t*.4)),ns(p+vec2(t,t*.4))-ns(p+vec2(t,t*.4+.35))); }
      void main(){ vec2 hu=vec2((vW.x+620.)/1240.,(vW.z+760.)/1240.); float inb=step(0.,hu.x)*step(hu.x,1.)*step(0.,hu.y)*step(hu.y,1.); float th=mix(-24.,texture2D(uH,hu).r,inb); float dep=vW.y-th; if(dep<-.25) discard; if(uXray>.02&&th>.3&&uLevel<.4) discard;
        vec3 V=cameraPosition-vW; float dist=length(V); V/=dist; float t=uTime*(.5+uWave*.6), k=1.+uWave*1.6; vec2 n2=(wv(vW.xz*.32,t)*.55+wv(vW.xz*vec2(.11,.13)+9.,t*.55)*.42+wv(vW.xz*.9,t*1.7)*.28)*k; n2*=mix(1.,.35,smoothstep(300.,2600.,dist)); vec3 N=normalize(vec3(n2.x*.85,1.,n2.y*.85));
        float F=.03+.97*pow(1.-max(dot(N,V),0.),5.); vec3 R=reflect(-V,N); R.y=abs(R.y); vec3 rc=skyBase(R); if(uRefOn>.5){ vec2 ru=vR.xy/vR.w+n2*vec2(.05,.085); vec4 q=texture2D(uRef,ru); rc=mix(rc,q.rgb,q.a); }
        float day=1.-uNightW; vec3 dee=mix(vec3(.060,.105,.075),vec3(.010,.105,.165),uClear), sha=mix(vec3(.19,.21,.11),vec3(.075,.42,.42),uClear); float turb=mix(.42,.15,uClear); vec3 body=mix(sha,dee,1.-exp(-dep*turb)); float mud=smoothstep(1.4,4.2,uLevel); body=mix(body,vec3(.25,.19,.10),mud*.72); body*=(.055+.945*day)*mix(1.,.45,uStorm); body+=body*max(0.,uWave)*.3;
        vec3 c=mix(body,rc,F); vec3 H=normalize(V+uSunD); float glt=max(dot(N,H),0.); c+=uSunC*min(pow(glt,340.)*5.,1.5)*uSunI+uSunC*pow(glt,40.)*.07*uSunI;
        float fo=smoothstep(1.35+uWave*1.5,.0,dep)*(.35+.65*ns(vW.xz*.55+vec2(sin(uTime*.6)*.6,uTime*.12)))*step(-.2,dep); fo=max(fo,uWave*smoothstep(.62,.85,ns(vW.xz*.12+vec2(uTime*.5,0.))*ns(vW.xz*.6-uTime*.3)*2.)*.55*smoothstep(120.,200.,vW.z)); c=mix(c,vec3(.92,.96,.97)*(.14+.86*day),clamp(fo*.75*(1.-.7*mud),0.,1.));
        if(uScan.w>0.){ float d=distance(vW.xz,uScan.xy); vec2 g=abs(fract(vW.xz/8.)-.5); c+=uScanCol*uScan.w*(exp(-pow((d-uScan.z)/5.,2.))*1.6+smoothstep(uScan.z,uScan.z-3.,d)*smoothstep(.46,.495,max(g.x,g.y))*.5); }
        if(uBlue.w>0.){ float d=distance(vW.xz,uBlue.xy); float q=uBlue.w*smoothstep(uBlue.z,uBlue.z-14.,d); vec2 g=abs(fract(vW.xz/12.)-.5); c=mix(c,vec3(.008,.06,.2)+vec3(.12,.4,.7)*step(.485,max(g.x,g.y))*.6,q); }
        float fg=1.-exp(-pow(uFog*dist,2.)); c=mix(c,uFogC,fg); float al=max(mud*.94*smoothstep(-.1,.35,dep),mix(smoothstep(-.25,1.0,dep)*mix(.93,.80,uClear)+.07,1.,smoothstep(.5,4.,dep))); gl_FragColor=vec4(c,al);
        #include <colorspace_fragment>
      }` });
  const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.renderOrder = 2; return o;
}
