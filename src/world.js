// 青波市の3D空間。まちの状態（施設レベル・密度・時刻・天気）を受け取り、動く街として見せる。
import * as THREE from 'three';
import { G, uber, hologram, geometry, textureArray } from './materials.js'; import { Sky, makeWater } from './sky.js'; import { Post } from './post.js'; import { Traffic } from './traffic.js'; import { Effects } from './effects.js';
export const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const PROJ = {   // 施設ID → 使うメッシュとカメラ
  road_new: { m: ['road_new'], c: [116, 4, -30], d: 150, el: .72, az: .1, top: 14 }, bridge: { m: ['bridge'], c: [7, 22, 118], d: 175, el: .30, az: .55, top: 66 }, express: { m: ['express'], c: [30, 16, -240], d: 220, el: .42, az: .35, top: 34 }, lrt: { m: ['lrt'], c: [122, 5, -50], d: 130, el: .56, az: .1, top: 14 },
  levee: { m: ['levee'], c: [0, 4, -80], d: 190, el: .5, az: .25, top: 12 }, gate: { m: ['gate', 'gate_door'], c: [11, 12, 30], d: 125, el: .34, az: 2.62, top: 28 }, park: { m: ['park'], c: [-108, 5, -96], d: 95, el: .62, az: .3, top: 13 }, dam: { m: ['dam'], c: [-100, 40, -650], d: 230, el: .24, az: .12, top: 76 },
  breakwater: { m: ['breakwater'], c: [250, 8, 300], d: 170, el: .36, az: .7, top: 33 }, fishport: { m: ['fishport'], c: [124, 5, 158], d: 120, el: .46, az: .3, top: 15 }, terminal: { m: ['terminal'], c: [270, 14, 175], d: 210, el: .42, az: .6, top: 30 }, turbine: { m: ['cruisepier'], c: [-335, 36, 385], d: 330, el: .13, az: 2.45, top: 60 },
  purify: { m: ['purify'], c: [-316, 28, -148], d: 125, el: .5, az: .55, top: 44 }, pipes: { m: ['pipes', 'plaza'], c: [60, 2, -40], d: 230, el: .75, az: .35, top: 13 }, treat: { m: ['treat'], c: [-262, 8, 124], d: 125, el: .52, az: .3, top: 24 }, beach: { m: ['beach', 'temple'], c: [-135, 4, 150], d: 120, el: .42, az: .25, top: 11 }
};
export const VIEWS = { home: { c: [16, 16, -30], d: 560, el: .40, az: .46 }, all: { c: [10, 6, -30], d: 560, el: .62, az: .32 } };
export const IDS = [['road_new', 'bridge', 'express', 'lrt'], ['levee', 'gate', 'park', 'dam'], ['breakwater', 'fishport', 'terminal', 'turbine'], ['purify', 'pipes', 'treat', 'beach']];
const TURB = [[-330, 330], [-430, 400], [-250, 410], [-360, 490], [-520, 300]];
const ease = { out: t => 1 - (1 - t) ** 3, back: t => 1 + 2.4 * (t - 1) ** 3 + 1.4 * (t - 1) ** 2, io: t => t * t * (3 - 2 * t) };
export { ease };
export class World {
  constructor(el, A, q = 'high') {
    this.el = el; this.A = A; this.q = q; const r = this.r = new THREE.WebGLRenderer({ antialias: false, powerPreference: 'high-performance', stencil: false }); r.info.autoReset = false; el.append(r.domElement); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap; r.autoClear = true;
    const L = this.L = A.layout, s = this.scene = new THREE.Scene(); this.cam = new THREE.PerspectiveCamera(34, 1, 4, 9000); this.tw = []; this.time = 0; this.speed = 1; this.meshes = {}; this.inst = {}; this.mats = {};
    G.uAlb.value = textureArray(A.albedo, q === 'low' ? 256 : 512, true); G.uNrm.value = textureArray(A.normal, q === 'low' ? 256 : 512, false);
    const gt = G.uGround.value = new THREE.Texture(A.ground); gt.colorSpace = THREE.SRGBColorSpace; gt.flipY = false; gt.anisotropy = 8; gt.needsUpdate = true;
    this.sky = new Sky(s, r); this.post = new Post(r); this.mat = uber(); this.solid = uber({ solid: true });
    // --- 地形・水面 ---
    const tg = this.geo('terrain'); this.ter = new THREE.Mesh(tg, uber({ terrain: true })); this.ter.receiveShadow = true; this.ter.castShadow = q !== 'low'; s.add(this.ter); this.heightTex(tg);
    this.refl = q === 'high' ? new THREE.WebGLRenderTarget(512, 512, { type: THREE.HalfFloatType }) : null; this.water = makeWater(this.sky, this.hTex, this.refl); this.wu = this.water.material.uniforms; this.wu.uFogC.value = s.fog.color; s.add(this.water);
    const under = new THREE.Mesh(new THREE.PlaneGeometry(1600, 1600).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#0b1a26' })); under.position.y = -62; this.under = under; under.visible = false; s.add(under);
    this.rivers();
    // --- 一品もの ---
    for (const n of ['road_old', 'oldbridge', 'jetty', 'road_new', 'bridge', 'express', 'lrt', 'levee', 'gate', 'gate_door', 'park', 'dam', 'breakwater', 'fishport', 'terminal', 'cruisepier', 'purify', 'pipes', 'temple', 'plaza', 'treat', 'beach']) { const sol = n === 'pipes' || n === 'temple', m = sol ? uber({ solid: true }) : uber(), o = new THREE.Mesh(this.geo(n), m); o.receiveShadow = !sol; o.castShadow = !sol && n !== 'road_old'; o.visible = false; if (sol) for (let a = o.geometry.attributes.aAux.data.array, i = 1; i < a.length; i += 4) a[i] = 5; s.add(o); this.meshes[n] = o; }
    for (const n of ['road_old', 'oldbridge', 'jetty']) this.meshes[n].visible = true;
    this.gateY = 9.2; this.meshes.gate_door.position.y = 9.2;
    // --- 可動部 ---
    const I = (n, list, m) => { const o = this.instanced(n, list.length, m); list.forEach((p, i) => o.setMatrixAt(i, new THREE.Matrix4().compose(V3(p[0], p[1], p[2]), new THREE.Quaternion().setFromAxisAngle(V3(0, 1, 0), p[3] || 0), V3(1, 1, 1)))); o.count = list.length; o.visible = false; return o; };
    this.gant = I('gantry', [[228, 4, 191], [262, 4, 191], [308, 4, 191]]); this.trol = I('trolley', [[228, 38, 200], [262, 38, 190], [308, 38, 210]]); this.turb = I('turbine', TURB.map(p => [p[0], 0, p[1]])); this.rot = I('rotor', TURB.map(p => [p[0], 71.4, p[1] + 4.4])); this.skim = I('skimmer', [[-294, 4, 137], [-269, 4, 137], [-244, 4, 137]]);
    this.wheel = I('ferris_wheel', [[176, 28, 137]]); 
    // --- 建物 ---
    this.slots = L.slots.map((d, i) => ({ ...d, i, on: false, k: 0, seed: (Math.sin(i * 12.99) * 43758.5 % 1 + 1) % 1 })); const by = {}; for (const d of this.slots) (by[d.t] ||= []).push(d);
    const pal = ['#ffffff', '#f7ecd6', '#e9eef2', '#f3dcc4', '#dfe7d6', '#f6e3e0', '#e4ddd0', '#d6e2ea'].map(c => new THREE.Color(c));
    this.b = {}; for (const t in by) { const o = this.instanced(t, by[t].length); by[t].forEach((d, k) => { d.k = k; const c = pal[Math.floor(d.seed * 7.99)]; o.aInst.setXYZW(k, c.r, c.g, c.b, d.seed); }); this.b[t] = { o, list: by[t] }; }
    for (const d of this.slots) this.setSlot(d, 0);
    // --- 樹木 ---
    const KT = ['conifer', 'broad_a', 'broad_b', 'street', 'cherry', 'grove_c', 'grove_b']; this.trees = {}; const tb = {}; L.trees.forEach(t => (tb[t[0] + '_' + t[6] + (t[6] ? '' : '_' + Math.floor(t[1] / 330) + '_' + Math.floor(t[3] / 330))] ||= []).push(t)); /* 山林は区画ごとに分けて、見えない区画は描かない */ const M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), Y = V3(0, 1, 0);
    for (const k in tb) { const [a, g] = k.split('_').map(Number); let l = tb[k]; if (q !== 'high' && g === 0) l = l.filter((_, i) => i % 10 < (q === 'low' ? 5 : 8)); const o = this.instanced(KT[a], l.length); l.forEach((t, i) => { M4.compose(V3(t[1], t[2] + (g === 3 ? 1.2 : 0), t[3]), Q.setFromAxisAngle(Y, t[5]), V3(t[4], t[4] * (.9 + (i % 5) * .05), t[4])); o.setMatrixAt(i, M4); }); o.count = l.length; o.full = l.length; (this.trees[g] ||= []).push(o); if (g >= 2) o.visible = false; if (g === 0) { o.computeBoundingSphere(); o.frustumCulled = true; } o.castShadow = q === 'high' || g > 0; }
    this.traffic = new Traffic(this); this.fx = new Effects(this);
    // --- カメラ ---
    const v = VIEWS.home; this.view = { c: V3(...v.c), d: v.d, el: v.el, az: v.az }; this.goal = { c: V3(...v.c), d: v.d, el: v.el, az: v.az }; this.shake = 0; this.idle = 0; this.auto = false; this.stiff = 2.2; this.inset = { t: 0, b: 0, l: 0, r: 0 }; this.controls(); this.follow = null;
    const lt = this.sky.sun; lt.castShadow = true; lt.shadow.mapSize.setScalar(q === 'high' ? 4096 : q === 'mid' ? 3072 : 1536); lt.shadow.intensity = .8; lt.shadow.radius = 1.6; lt.shadow.bias = -.0004; lt.shadow.normalBias = .9; lt.shadow.camera.near = 50; lt.shadow.camera.far = 2200; 
    this.hour = 8.5; this.hourGoal = 8.5; this.storm = 0; this.stormGoal = 0; this.levels = [0, 0, 0, 0]; this.density = 0; this.clear = 0; this.clearGoal = 0; this.flood = 0; this.floodGoal = 0; this.waveGoal = 0; this.lakeK = 0; this.sky.set(this.hour, 0, true); this.resize(); this.applySlots(0, true); 
    this.clock = performance.now(); this.running = true; this.frames = 0; this.slow = 0; new ResizeObserver(() => this.resize()).observe(el);
  }
  geo(n) { return (this.gc ||= {})[n] ||= geometry(this.A.man, this.A.bin, n); }
  instanced(n, max, m) { const g = this.geo(n).clone(), a = new THREE.InstancedBufferAttribute(new Float32Array(max * 4).fill(1), 4); g.setAttribute('aInst', a); const o = new THREE.InstancedMesh(g, m || this.mat, max); o.aInst = a; o.castShadow = o.receiveShadow = true; o.frustumCulled = false; o.count = max; this.scene.add(o); return o; }
  heightTex(g) {   // 水深用の高さマップ：地形メッシュを真上から撮る
    const S = this.q === 'low' ? 512 : 1024, rt = new THREE.WebGLRenderTarget(S, S, { type: THREE.HalfFloatType, format: THREE.RGBAFormat }); const c = new THREE.OrthographicCamera(-620, 620, 620, -620, 1, 2000); c.position.set(0, 1000, -140); c.up.set(0, 0, 1); c.lookAt(0, 0, -140); const sc = new THREE.Scene(), m = new THREE.ShaderMaterial({ side: THREE.DoubleSide, vertexShader: 'varying float h; void main(){ h=position.y; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); gl_Position.x*=-1.; }', fragmentShader: 'varying float h; void main(){ gl_FragColor=vec4(h,h,h,1.); }' }); sc.add(new THREE.Mesh(g, m)); this.r.setRenderTarget(rt); this.r.render(sc, c); this.r.setRenderTarget(null); this.hTex = rt.texture;
  }
  rivers() {   // 上流の川面とダム湖（傾いた水面なので別メッシュ）
    const P = this.L.river.filter(p => p[0] <= -320), pos = [], ix = []; P.forEach((p, i) => { const w = p[2] + 5; for (const s of [-1, 1]) pos.push(p[1] + s * w, p[3] + .15, p[0]); if (i) { const k = i * 2; ix.push(k - 2, k, k - 1, k - 1, k, k + 1); } }); const mk = (pos, ix) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(ix); g.computeVertexNormals(); return g; };
    const m = this.rm = new THREE.ShaderMaterial({ uniforms: { ...this.sky.u, uN: G.uNight, uFogC: { value: this.scene.fog.color }, uFog: { value: 0 }, uFlow: { value: 1 } }, side: THREE.DoubleSide, vertexShader: 'varying vec3 vW; void main(){ vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }', fragmentShader: `uniform vec3 uFogC,uSunC,uZen,uHor; uniform float uTime,uN,uFog,uFlow,uStorm; varying vec3 vW; float hs(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);} float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hs(i),hs(i+vec2(1,0)),f.x),mix(hs(i+vec2(0,1)),hs(i+vec2(1,1)),f.x),f.y);}
      void main(){ vec3 V=normalize(cameraPosition-vW); float n=ns(vec2(vW.x*.3,vW.z*.12-uTime*1.6*uFlow))+.6*ns(vec2(vW.x*.7,vW.z*.3-uTime*2.4*uFlow)); vec3 c=mix(vec3(.03,.13,.14),vec3(.10,.26,.24),n*.6)*(1.-.88*uN); float F=.05+.6*pow(1.-V.y,4.); c=mix(c,mix(uHor,uZen,.45)*(1.-.5*uStorm),F); c+=smoothstep(1.12,1.4,n)*uFlow*.35*(1.-.85*uN); float d=distance(cameraPosition,vW); c=mix(c,uFogC,1.-exp(-pow(uFog*d,2.))); gl_FragColor=vec4(c,1.); }` });
    this.scene.add(new THREE.Mesh(mk(pos, ix), m)); const [dz, ly] = this.L.dam, cx = P.find(p => p[0] >= dz)[1]; const lm = m.clone(); lm.uniforms = { ...m.uniforms, uFlow: { value: 0 } };
    this.lake = new THREE.Mesh(new THREE.PlaneGeometry(420, 560).rotateX(-Math.PI / 2), lm); this.lake.position.set(cx - 50, 20, dz - 283); this.lakeY = ly; this.lake.visible = false; this.scene.add(this.lake);
    const sp = []; const si = []; for (let i = 0; i <= 14; i++) { const t = i / 14, y = 57 - t * 49, z = dz + 9 + (57 - 6 - y > 0 ? (51 - y) * .74 : 0); for (const s of [-1, 1]) sp.push(cx + s * 22, y + .9, z + .7); if (i) { const k = i * 2; si.push(k - 2, k, k - 1, k - 1, k, k + 1); } }
    const wm = new THREE.ShaderMaterial({ transparent: true, side: THREE.DoubleSide, uniforms: { uTime: G.uTime, uN: G.uNight, uA: { value: 0 } }, vertexShader: 'varying vec3 p; void main(){ p=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: `varying vec3 p; uniform float uTime,uN,uA; float hs(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);} float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hs(i),hs(i+vec2(1,0)),f.x),mix(hs(i+vec2(0,1)),hs(i+vec2(1,1)),f.x),f.y);} void main(){ float n=ns(vec2(p.x*1.1,p.y*.22+uTime*3.))*.6+ns(vec2(p.x*3.,p.y*.5+uTime*5.))*.4; float g=step(1.6,abs(mod(p.x+200.,12.)-6.)); gl_FragColor=vec4(vec3(.86,.94,.97)*(1.-.75*uN),smoothstep(.28,.62,n)*uA); }` }); this.spill = new THREE.Mesh(mk(sp, si), wm); this.spill.visible = false; this.spill.renderOrder = 3; this.scene.add(this.spill);
  }
  // ---------------------------------------------------------------- 建物の増減
  setSlot(d, k) { const m = this._m ||= new THREE.Matrix4(), q = this._q ||= new THREE.Quaternion(), s = d.s * (k > .001 ? 1 : 0); q.setFromAxisAngle(V3(0, 1, 0), d.r); m.compose(V3(d.x, d.y - .05, d.z), q, V3(s * Math.min(1, .55 + k * .45), Math.max(.0001, s * k), s * Math.min(1, .55 + k * .45))); const o = this.b[d.t].o; o.setMatrixAt(d.k, m); o.instanceMatrix.needsUpdate = true; d.v = k; if (d.t === 'ferris') { this.wheel.visible = k > .02; this.wheelK = k; } }
  applySlots(D, instant, focus) {
    this.density = D; let n = 0; const list = []; for (const d of this.slots) { const on = D >= d.a - 1e-6 && D < d.b; if (on !== d.on) { d.on = on; list.push(d); } }
    if (focus) list.sort((a, b) => Math.hypot(a.x - focus[0], a.z - focus[2]) - Math.hypot(b.x - focus[0], b.z - focus[2]));
    for (const d of list) { if (instant) { this.setSlot(d, d.on ? 1 : 0); continue; } const from = d.v || 0, big = this.b[d.t].o.geometry.boundingBox.max.y > 20; this.tween(d.on ? (big ? 2 : .9) : .45, t => this.setSlot(d, d.on ? (big ? ease.io(t) : ease.back(t)) : from * (1 - t)), d.on ? .5 + n * .045 : n * .045); if (d.on && n < 26) this.tween(.01, () => { }, .5 + n * .045).then(() => this.fx.dust(V3(d.x, d.y, d.z), big ? 14 : 7, big ? 9 : 5)); n++; }
    for (const o of this.trees[1] || []) o.count = Math.round(o.full * (1 - .72 * D)); this.urbanGoal = D < .02 ? 0 : 60 + 330 * D; if (instant) G.uUrban.value = this.urbanGoal; this.traffic.setDensity(D, this.levels); return list.length;
  }
  // ---------------------------------------------------------------- 施設
  /** 施設の表示状態を反映（演出なし） */
  setLevels(L, D, instant = true) { this.levels = [...L]; for (let f = 0; f < 4; f++) for (let k = 0; k < 4; k++) this.showProject(IDS[f][k], k < L[f]); this.clearGoal = this.clearFor(L); if (instant) this.clear = this.clearGoal; this.applySlots(D, instant); }
  clearFor(L) { return .22 + [0, .02, .06, .5, .78][L[3]]; }
  showProject(id, on) {
    for (const m of PROJ[id].m) { this.meshes[m].visible = on; this.meshes[m].material.build.value.set(1e4, 0, 0); } this.meshes.pipes.visible = false; this.meshes.temple.visible = false; const M = this.meshes, T = g => (this.trees[g] || []).forEach(o => o.visible = on);
    if (id === 'road_new') { M.road_old.visible = M.oldbridge.visible = !on; T(2); } if (id === 'levee') T(3); if (id === 'fishport') M.jetty.visible = !on; if (id === 'terminal') { this.gant.visible = this.trol.visible = on; } if (id === 'turbine') { this.turb.visible = this.rot.visible = on; this.turb.position.y = this.rot.position.y = 0; } if (id === 'treat') this.skim.visible = on; if (id === 'dam') { this.lake.visible = this.spill.visible = on; this.lakeK = on ? 1 : 0; this.spill.material.uniforms.uA.value = on ? .8 : 0; this.lake.position.y = on ? this.lakeY : 20; } this.traffic.setProject(id, on);
  }
  site(id) { return PROJ[id]; }
  // ---------------------------------------------------------------- 時間
  tween(dur, fn, delay = 0) { return new Promise(res => this.tw.push({ t: -delay, dur, fn, res })); }
  wait(s) { return this.tween(s, () => { }); }
  setHour(h) { this.hourGoal = h; }
  // ---------------------------------------------------------------- カメラ
  look(v, o = {}) { const g = this.goal, p = typeof v === 'string' ? (PROJ[v] || VIEWS[v]) : v; g.c.set(...p.c); g.d = p.d * (o.k || 1); g.el = p.el; let a = p.az + (o.az || 0); while (a - this.view.az > Math.PI) a -= 2 * Math.PI; while (a - this.view.az < -Math.PI) a += 2 * Math.PI; g.az = a; this.stiff = o.stiff || 2.4; this.follow = null; if (o.cut) { this.view.c.copy(g.c); Object.assign(this.view, { d: g.d, el: g.el, az: g.az }); } }
  controls() {
    const e = this.r.domElement, P = new Map(); e.style.touchAction = 'none'; let pd = 0, pm = null; const g = this.goal;
    e.addEventListener('pointerdown', v => { e.setPointerCapture(v.pointerId); P.set(v.pointerId, [v.clientX, v.clientY]); this.auto = false; this.stiff = 9; pd = 0; });
    e.addEventListener('pointermove', v => { const o = P.get(v.pointerId); if (!o) return; const dx = v.clientX - o[0], dy = v.clientY - o[1]; P.set(v.pointerId, [v.clientX, v.clientY]); this.touched = this.time; if (this.follow) { this.follow.az = (this.follow.az || 0) - dx * .006; return; }
      if (P.size === 1 && !(v.buttons & 2) && !v.shiftKey) { g.az -= dx * .005; g.el = Math.min(1.35, Math.max(.09, g.el + dy * .004)); }
      else if (P.size === 1) this.pan(dx, dy); else { const a = [...P.values()], d = Math.hypot(a[0][0] - a[1][0], a[0][1] - a[1][1]), m = [(a[0][0] + a[1][0]) / 2, (a[0][1] + a[1][1]) / 2]; if (pd) { this.zoom(pd / d); this.pan(m[0] - pm[0], m[1] - pm[1]); } pd = d; pm = m; } });
    const up = v => { P.delete(v.pointerId); pd = 0; }; e.addEventListener('pointerup', up); e.addEventListener('pointercancel', up); e.addEventListener('wheel', v => { v.preventDefault(); this.touched = this.time; this.auto = false; this.stiff = 9; this.zoom(Math.exp(v.deltaY * .0012)); }, { passive: false }); e.addEventListener('contextmenu', v => v.preventDefault());
  }
  zoom(k) { this.goal.d = Math.min(1100, Math.max(38, this.goal.d * k)); }
  pan(dx, dy) { const g = this.goal, k = g.d / this.h * 1.1, a = g.az; g.c.x -= (dx * Math.cos(a) + dy * Math.sin(a)) * k; g.c.z -= (-dx * Math.sin(a) + dy * Math.cos(a)) * k; g.c.x = Math.min(420, Math.max(-420, g.c.x)); g.c.z = Math.min(360, Math.max(-640, g.c.z)); }
  project(x, y, z) { const p = V3(x, y, z).project(this.cam); return { x: (p.x * .5 + .5) * this.w, y: (-p.y * .5 + .5) * this.h, ok: p.z < 1 && p.z > -1 }; }
  /** 街は q に応じた細かさで描き、仕上げで画面本来の解像度（最大3倍）に拡大する */
  resize() {
    const w = this.w = Math.max(2, this.el.clientWidth), h = this.h = Math.max(2, this.el.clientHeight), dpr = Math.min(devicePixelRatio || 1, 3), q = this.q, fit = (r, mp) => Math.min(r, Math.sqrt(mp * 1e6 / (w * h)));
    const out = fit(Math.max(1, dpr), 6), max = q === 'high' ? fit(2.5, 4.6) : q === 'mid' ? fit(2.25, 2.4) : fit(1.5, 1); this.pr = Math.min(out, max) * (this.scale || 1);
    this.r.setPixelRatio(1); const cw = Math.round(w * out), ch = Math.round(h * out); if (this.r.domElement.width !== cw || this.r.domElement.height !== ch) this.r.setSize(cw, ch, false); Object.assign(this.r.domElement.style, { width: '100%', height: '100%', display: 'block' });
    const W = Math.round(w * this.pr), H = Math.round(h * this.pr); this.post.samples = q === 'low' ? 2 : 4; this.post.size(W, H); this.refl?.setSize(W >> 1, H >> 1); this.dirty = true;
  }
  setInset(o) { Object.assign(this.inset, o); }
  camera(dt) {
    const v = this.view, g = this.goal, k = 1 - Math.exp(-this.stiff * dt); if (this.auto) g.az += dt * .022; this.insS ||= { ...this.inset }; for (const i in this.inset) this.insS[i] += (this.inset[i] - this.insS[i]) * (1 - Math.exp(-4 * dt)); const ins = this.insS;
    if (this.follow) { const f = this.follow, p = f.get(); if (p) { const a = p.r + (f.az || 0); const c = this.cam; const eye = V3(p.x - Math.sin(a) * f.back, p.y + f.up, p.z - Math.cos(a) * f.back), at = V3(p.x + Math.sin(a) * 14, p.y + f.look, p.z + Math.cos(a) * 14); f.e = f.e ? f.e.lerp(eye, 1 - Math.exp(-5 * dt)) : eye; f.a = f.a ? f.a.lerp(at, 1 - Math.exp(-6 * dt)) : at; c.near = .6; c.fov = 58; c.aspect = this.w / this.h; c.position.copy(f.e); c.lookAt(f.a); c.updateProjectionMatrix(); v.c.set(p.x, p.y, p.z); v.az = g.az; return; } }
    v.c.lerp(g.c, k); v.d += (g.d - v.d) * k; v.el += (g.el - v.el) * k; v.az += (g.az - v.az) * k;
    const c = this.cam, fw = Math.max(80, this.w - ins.l - ins.r), fh = Math.max(80, this.h - ins.t - ins.b), fov0 = 34; c.fov = fov0; c.near = Math.max(1.5, v.d * .02); const d = v.d * Math.max(.95 * this.h / fw, .82 * this.h / fh), ce = Math.cos(v.el); this.dist = d;
    c.position.set(v.c.x + Math.sin(v.az) * ce * d, v.c.y + Math.sin(v.el) * d, v.c.z + Math.cos(v.az) * ce * d); if (this.shake > .001) { const s = this.shake * d * .006; c.position.x += Math.sin(this.time * 41) * s; c.position.y += Math.sin(this.time * 53) * s * .7; }
    c.aspect = this.w / this.h; c.lookAt(v.c); const ox = (ins.l - ins.r) / 2, oy = (ins.t - ins.b) / 2; c.setViewOffset(this.w, this.h, -ox, -oy, this.w, this.h); this.post.out.uniforms.uFocus.value.y = .5 - oy / this.h;
  }
  shadowFit() { const l = this.sky.sun, c = l.shadow.camera, f = this.view.c, R = Math.min(430, Math.max(110, this.dist * .62)); if (this.follow) f.y = 5; const s = R * 2 / l.shadow.mapSize.x, x = Math.round(f.x / s / 8) * s * 8, z = Math.round((f.z - R * .12) / s / 8) * s * 8; l.target.position.set(x, 0, z); l.position.copy(l.target.position).addScaledVector(this.sky.dir, 1000); if (this.sR !== R) { this.sR = R; c.left = c.bottom = -R; c.right = c.top = R; c.updateProjectionMatrix(); } l.shadow.normalBias = .3 + R * .0016; }
  reflect() {
    const c = this.cam, m = this.mc ||= new THREE.PerspectiveCamera(); if (c.position.y < 1) return; m.fov = c.fov; m.aspect = c.aspect; m.near = c.near; m.far = 2600; m.projectionMatrix.copy(c.projectionMatrix); const n = V3(0, 1, 0), t = V3(0, 0, -1).applyQuaternion(c.quaternion).add(c.position); m.position.set(c.position.x, -c.position.y, c.position.z); m.up.set(0, 1, 0).applyQuaternion(c.quaternion); m.up.y *= -1; m.up.negate(); m.up.set(0, 1, 0).applyQuaternion(c.quaternion).reflect(n); m.lookAt(t.x, -t.y, t.z); m.updateMatrixWorld(); m.projectionMatrix.copy(c.projectionMatrix);
    const pl = this.pl ||= new THREE.Plane(), P = pl.setFromNormalAndCoplanarPoint(n, V3(0, .05, 0)).applyMatrix4(m.matrixWorldInverse), cp = new THREE.Vector4(P.normal.x, P.normal.y, P.normal.z, P.constant), pm = m.projectionMatrix, e = pm.elements, q = new THREE.Vector4((Math.sign(cp.x) + e[8]) / e[0], (Math.sign(cp.y) + e[9]) / e[5], -1, (1 + e[10]) / e[14]); cp.multiplyScalar(2 / cp.dot(q)); e[2] = cp.x; e[6] = cp.y; e[10] = cp.z + 1; e[14] = cp.w;
    this.wu.uRefM.value.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(c.projectionMatrix.clone().copy(m.projectionMatrix)).multiply(m.matrixWorldInverse);
    const hide = [this.water, this.sky.mesh, this.under, ...this.fx.noReflect()], vis = hide.map(o => o.visible); hide.forEach(o => o.visible = false); const sa = this.r.shadowMap.autoUpdate; this.r.shadowMap.autoUpdate = false; this.r.setRenderTarget(this.refl); this.r.setClearColor(0, 0); this.r.clear(); this.r.render(this.scene, m); this.r.shadowMap.autoUpdate = sa; hide.forEach((o, i) => o.visible = vis[i]); this.wu.uRefOn.value = 1;
  }
  // ---------------------------------------------------------------- 毎フレーム
  step(dt) {
    dt = Math.min(.1, dt) * this.speed; this.time += dt; const T = this.time; G.uTime.value = T;
    for (let i = this.tw.length - 1; i >= 0; i--) { const w = this.tw[i]; w.t += dt; if (w.t < 0) continue; const k = Math.min(1, w.t / w.dur); w.fn(k); if (k >= 1) { this.tw.splice(i, 1); w.res(); } }
    const ap = (a, b, s) => a + (b - a) * (1 - Math.exp(-s * dt)); let dh = ((this.hourGoal - this.hour) % 24 + 36) % 24 - 12; if (dh < -.5 && !this.hourFree) dh += 24; this.hour = (this.hour + Math.min(Math.max(dh, this.hourFree ? -12 : -.4), 12) * (1 - Math.exp(-1.1 * dt)) + 24) % 24; this.storm = ap(this.storm, this.stormGoal, 1.2); if (Math.abs(this.storm - this.stormGoal) < .004) this.storm = this.stormGoal; this.sky.set(this.hour, this.storm); this.post.th = 2.1 - 1.25 * this.sky.night;
    this.clear = ap(this.clear, this.clearGoal, .7); this.flood = ap(this.flood, this.floodGoal, .9); const w = this.wu; w.uClear.value = this.clear; w.uWave.value = this.wave = ap(this.wave || 0, this.waveGoal, 1); w.uLevel.value = this.flood; w.uFog.value = this.scene.fog.density; this.rm.uniforms.uFog.value = this.scene.fog.density; this.lake.material.uniforms.uFog.value = this.scene.fog.density; w.uSunI.value = 1 - this.storm; G.uWet.value = ap(G.uWet.value, this.storm > .3 ? 1 : 0, this.storm > .3 ? .8 : .12); G.uWind.value = 1 + this.storm * 5; G.uUrban.value = ap(G.uUrban.value, this.urbanGoal || 0, .8); G.uLit.value = this.hour > 22 || this.hour < 5 ? .38 : .62; this.shake = ap(this.shake, this.shakeGoal || 0, 5); G.uQuake.value = this.shake;
    this.under.visible = G.uXray.value > .05; const X = G.uXray.value > .01; this.meshes.pipes.visible = X && (this.levels[3] >= 2 || this.xforce); this.meshes.temple.visible = X && (this.levels[3] >= 4 || this.xforce);
    // 可動部
    const m = this._a ||= new THREE.Matrix4(), q = this._b ||= new THREE.Quaternion(); if (this.rot.visible) TURB.forEach((p, i) => { q.setFromAxisAngle(V3(0, 0, 1), -T * (.9 + this.storm * 1.2) - i); m.compose(V3(p[0], 71.4, p[1] + 4.4), q, V3(1, 1, 1)); this.rot.setMatrixAt(i, m); this.rot.instanceMatrix.needsUpdate = true; });
    if (this.wheel.visible) { q.setFromAxisAngle(V3(0, 1, 0), .12).multiply(new THREE.Quaternion().setFromAxisAngle(V3(0, 0, 1), T * .12)); const k = this.wheelK ?? 1; m.compose(V3(176, 28 * k, 137), q, V3(k, k, k)); this.wheel.setMatrixAt(0, m); this.wheel.instanceMatrix.needsUpdate = true; }
    if (this.skim.visible) { [-294, -269, -244].forEach((x, i) => { q.setFromAxisAngle(V3(0, 1, 0), T * .25 + i); m.compose(V3(x, 4, 137), q, V3(1, 1, 1)); this.skim.setMatrixAt(i, m); }); this.skim.instanceMatrix.needsUpdate = true; }
    if (this.trol.visible) { [228, 262, 308].forEach((x, i) => { m.makeTranslation(x, 38, 203 + 24 * Math.sin(T * .22 + i * 2.1)); this.trol.setMatrixAt(i, m); }); this.trol.instanceMatrix.needsUpdate = true; }
    this.traffic.step(dt, T); this.fx.step(dt, T); this.camera(dt); this.shadowFit();
  }
  draw() { this.r.info.reset(); const xr = G.uXray.value > .02; this.water.visible = true; const slowSh = this.frames % (this.q === 'low' || this.lite ? 3 : this.q === 'mid' ? 2 : 1); /* 影の描き直しは数コマに1回 */ this.r.shadowMap.autoUpdate = !slowSh; if (this.refl && !xr && this.q === 'high') this.reflect(); else this.wu.uRefOn.value = 0; if (this.refl && this.q === 'high' && !xr) this.r.shadowMap.needsUpdate = true; this.post.render(this.scene, this.cam); this.frames++; }
  start() { const f = () => { if (this.dead) return; this.raf = requestAnimationFrame(f); const n = performance.now(), dt = (n - this.clock) / 1000; if (this.q === 'low' && dt < 1 / 40) return; this.clock = n; if (!this.running || document.hidden) return; this.step(dt); this.draw(); this.onframe?.(dt); this.adapt(dt); }; f(); }
  /** 重いときだけ解像度を少しずつ下げ、余裕が戻れば上げ直す（読み込みなどの一瞬の停止は数えない） */
  adapt(dt) {
    if (this.noAdapt || this.frames < 60 || dt > .2) return; this.avg = (this.avg ?? 1 / 50) * .97 + dt * .03; const n = performance.now() / 1000, since = n - (this.lastA ??= n), s = this.scale || 1;
    const go = k => { this.lastA = n; this.avg = 1 / 40; this.scale = k; this.resize(); };
    if (this.avg > 1 / 26 && since > 3) { if (this.raised && since < 12) this.ceil = s * .98; this.raised = false; if (s > .62) go(Math.max(.6, s * .87)); else if (!this.lite) { this.lite = true; this.lastA = n; this.avg = 1 / 40; } }
    else if (this.avg < 1 / 46 && since > 6 && s < 1) { const k = Math.min(1, s * 1.12); if (k <= (this.ceil ?? 1)) { go(k); this.raised = true; } }
  }
}
