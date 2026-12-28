"""建コンマスター2: 素材アトラス生成（Blender Cycles + numpy）
4x4 レイヤー。albedo.png(RGB) と normal.png(nx, ny, 窓マスク) を出力する。
建物の外壁・屋根瓦は Blender で実際にモデリングした部材を正投影レンダリングして焼き込む。"""
import numpy as np, math, random, os, sys, time
from PIL import Image
OUT=sys.argv[-1]; os.makedirs(OUT,exist_ok=True)
S=512
rng=np.random.default_rng(7); random.seed(7)

# ---------- numpy 側：継ぎ目のないノイズ ----------
def noise(beta=1.6,lo=2,hi=200,seed=0,ax=1,ay=1,n=S):
    r=np.random.default_rng(seed); f=np.fft.fft2(r.standard_normal((n,n)))
    ky=np.fft.fftfreq(n)[:,None]*n*ay; kx=np.fft.fftfreq(n)[None,:]*n*ax
    k=np.hypot(kx,ky); w=np.where((k>=lo)&(k<=hi),1/np.maximum(k,1)**beta,0)
    a=np.real(np.fft.ifft2(f*w)); a-=a.min(); return a/a.max()
def nrm(h,s):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*s; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*s
    z=1/np.sqrt(dx*dx+dy*dy+1); return -dx*z, dy*z
def pack(rgb,h=None,s=4,mask=None,nxy=None):
    nx,ny=nxy if nxy is not None else (nrm(h,s) if h is not None else (np.zeros((S,S)),)*2)
    m=np.zeros((S,S)) if mask is None else mask
    return np.clip(rgb,0,1), np.clip(np.dstack([nx*.5+.5,ny*.5+.5,m]),0,1)
def mix(a,b,t): return np.array(a)*(1-t[...,None])+np.array(b)*t[...,None]
def voronoi(nx,ny,j=.8,seed=3):
    r=np.random.default_rng(seed); yy,xx=np.mgrid[0:S,0:S]/S
    d1=np.full((S,S),9.);d2=d1.copy();idx=np.zeros((S,S),int)
    for i in range(nx):
        for k in range(ny):
            px=(i+.5+(k%2)*.5+(r.random()-.5)*j)/nx; py=(k+.5+(r.random()-.5)*j)/ny
            dx=np.abs(xx-px%1);dx=np.minimum(dx,1-dx)*nx; dy=np.abs(yy-py);dy=np.minimum(dy,1-dy)*ny
            d=np.maximum(np.abs(dx),np.abs(dy))*.6+np.hypot(dx,dy)*.5
            c=d<d1; d2=np.where(c,d1,np.minimum(d2,d)); idx=np.where(c,i*ny+k,idx); d1=np.where(c,d,d1)
    return d1,d2,idx
L={}
yy,xx=np.mgrid[0:S,0:S]/S
n1=noise(1.7,1,60,1);n2=noise(.6,20,250,2);n3=noise(1.3,4,120,3)
L[0]=pack(np.repeat((.93+.07*n1-.04*n2)[...,None],3,2),n2*.3+n1*.5,1.2)
# 1 コンクリート：型枠パネル目地・Pコン穴・雨だれ
g=.80+.13*n1-.09*n2; j=np.zeros((S,S))
for k in range(2):
    j=np.maximum(j,np.exp(-((yy*2-k)%2-0)**2*9e3)); j=np.maximum(j,np.exp(-((xx*2-k)%2)**2*9e3))
hole=np.zeros((S,S))
for a in (.125,.375,.625,.875):
    for b in (.125,.375,.625,.875): hole=np.maximum(hole,(np.hypot(xx-a,yy-b)<.011)*1.)
drip=noise(1.5,2,200,9,ax=.25,ay=6)
g=g-.22*j-.25*hole-.13*np.clip(drip-.55,0,1)*2
L[1]=pack(mix((.95,.94,.90),(.78,.79,.78),n3)*g[...,None]*1.08,n2*.25-j*.8-hole,3)
# 2 アスファルト
sp=noise(.05,40,256,4); ag=noise(.3,60,256,41); st=np.clip((ag-.62)*6,0,1)   # 骨材の粒。大きなムラは入れない
g=.66+.20*(sp-.5)+.05*(n1-.5)+.16*st
L[2]=pack(np.repeat(g[...,None],3,2)*np.array([1.0,1.0,.99]),sp*.7+st*.5,1.8)
# 3 インターロッキング舗装
bx=(xx*8+(np.floor(yy*16)%2)*.5); fx=bx%1; fy=(yy*16)%1
gr=np.minimum(np.minimum(fx,1-fx)*2,np.minimum(fy,1-fy)); joint=np.clip(1-gr*11,0,1)
bid=np.floor(bx)%8*17+np.floor(yy*16)*31; rv=(np.sin(bid*12.9898)*43758.5)%1
g=.86+.13*(rv-.5)*2*.8+.08*(n2-.5)-.35*joint
L[3]=pack(np.repeat(g[...,None],3,2)*(1+(rv[...,None]-.5)*np.array([.08,0,-.08])),(1-joint)*.8+n2*.15,3)
# 5 波板（コンテナ・折板屋根）
w=np.clip(np.sin(xx*2*np.pi*16)*1.9,-1,1)*.5+.5
g=.80+.17*w+.06*(n1-.5)-.10*np.clip(drip-.5,0,1)
L[5]=pack(np.repeat(g[...,None],3,2),w,6)
# 11 草地・畑・樹葉
gn=noise(.55,14,256,5); gb=noise(.35,40,256,51,ax=1.8,ay=.6)
L[11]=pack(mix((.70,.78,.60),(1.06,1.07,.96),np.clip(gn*.55+gb*.45,0,1)),gn*.5+gb*.5,4)
# 12 石積み護岸
d1,d2,idx=voronoi(9,9,.55); e=np.clip((d2-d1)*3.2,0,1); rv=(np.sin(idx*78.233)*43758.5)%1
g=(.62+.38*rv)*(.35+.65*e)*(.86+.28*n3)
L[12]=pack(np.repeat(g[...,None],3,2)*np.array([1.04,1.02,.98]),np.sqrt(e)*.9+n3*.35,9)
# 13 ウッドデッキ
b=np.floor(yy*10); f=(yy*10)%1; rv=(np.sin(b*91.7)*43758.5)%1
gr=noise(1.1,2,250,6,ax=9,ay=.6); gp=np.clip(1-np.minimum(f,1-f)*18,0,1)
L[13]=pack(mix((1.0,.86,.70),(.72,.56,.42),gr)*((.84+.2*rv)*(1-.65*gp))[...,None],(1-gp)*.8+gr*.2,3)
# 14 太陽光パネル
fx=(xx*4)%1;fy=(yy*2)%1; fr=((np.minimum(fx,1-fx)<.022)|(np.minimum(fy,1-fy)<.012))*1.
cx=(xx*24)%1;cy=(yy*24)%1; gl=((np.minimum(cx,1-cx)<.03)|(np.minimum(cy,1-cy)<.03))*1.
L[14]=pack(mix(mix((.05,.10,.24),(.24,.32,.46),gl*.6),(.82,.84,.86),fr),fr,3,(1-fr)*.45)
# 15 土・砂
L[15]=pack(mix((.80,.76,.70),(1.04,1.02,1.0),n3*.6+n2*.4),n3*.7+n2*.5,4)

if 'np' in sys.argv:   # 地面・舗装などの計算だけで作る面を差し替える（Blender の焼き込みはそのまま）
    A=np.array(Image.open(f'{OUT}/albedo.png').convert('RGB'));N=np.array(Image.open(f'{OUT}/normal.png').convert('RGB'))
    for i in L:
        r,c=divmod(i,4); A[r*S:r*S+S,c*S:c*S+S]=(L[i][0]*255+.5).astype(np.uint8); N[r*S:r*S+S,c*S:c*S+S]=(L[i][1]*255+.5).astype(np.uint8)
    Image.fromarray(A).save(f'{OUT}/albedo.png'); Image.fromarray(N).save(f'{OUT}/normal.png'); print('np layers',sorted(L)); sys.exit()
# ---------- Blender 側：外壁・瓦を実モデルから焼き込み ----------
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=False
sc.render.film_transparent=False; sc.view_settings.view_transform='Raw'
sc.render.resolution_x=sc.render.resolution_y=S*2
w=bpy.data.worlds.new('w'); sc.world=w
MATS={}
def mat(name,col,kind='wall'):
    k=(name,tuple(col))
    if k in MATS: return MATS[k]
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    o=nt.nodes.new('ShaderNodeOutputMaterial'); e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1)
    nt.links.new(e.outputs[0],o.inputs[0]); m['kind']=kind; MATS[k]=m; return m
objs=[]
def box(x,y,z,sx,sy,sz,m):  # x:横 y:高さ z:手前
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,-z,y)); o=bpy.context.object; o.scale=(sx,sz,sy); o.data.materials.append(m); objs.append(o); return o
def cyl(x,y,z,r,l,m,axis='y',seg=24):
    rot={'y':(0,0,0),'x':(0,math.pi/2,0),'z':(math.pi/2,0,0)}[axis]
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=l,location=(x,-z,y),rotation=rot,vertices=seg); o=bpy.context.object; o.data.materials.append(m); objs.append(o); return o
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
def shoot(W,H,tag):
    """アルベド / 法線 / AO / 窓マスクを素材差し替えで撮影"""
    co.location=(W/2,-60,H/2); co.rotation_euler=(math.pi/2,0,0); cam.ortho_scale=max(W,H)
    sc.render.pixel_aspect_x=1;sc.render.pixel_aspect_y=1
    # 縦横比をタイルに合わせて撮り、正方形へ縮小
    if W>=H: sc.render.resolution_x=S*2; sc.render.resolution_y=int(round(S*2*H/W))
    else: sc.render.resolution_y=S*2; sc.render.resolution_x=int(round(S*2*W/H))
    res={}
    def rend(name,samples):
        sc.cycles.samples=samples; f=f'{OUT}/_{tag}_{name}.png'
        sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_depth='16'; sc.render.filepath=f
        bpy.ops.render.render(write_still=True)
        im=bpy.data.images.load(f); im.colorspace_settings.name='Non-Color'; a=np.array(im.pixels[:]).reshape(im.size[1],im.size[0],-1)[::-1,:,:3]; bpy.data.images.remove(im); os.remove(f)
        out=[np.array(Image.fromarray(a[...,c].astype(np.float32)).resize((S,S),Image.BOX)) for c in range(3)]
        return np.dstack(out)
    alb=rend('alb',16)
    def override(fn):
        saved=[]
        for o in objs:
            saved.append(o.data.materials[0]); o.data.materials[0]=fn(o.data.materials[0])
        return saved
    def restore(s):
        for o,m in zip(objs,s): o.data.materials[0]=m
    wm,bm=mat('_w',(1,1,1)),mat('_b',(0,0,0))
    s=override(lambda m: wm if m['kind']=='glass' else bm); mask=rend('mask',16)[...,0]; restore(s)
    nm=bpy.data.materials.get('_n')
    if not nm:
        nm=bpy.data.materials.new('_n'); nm.use_nodes=True; nt=nm.node_tree; nt.nodes.clear()
        g=nt.nodes.new('ShaderNodeNewGeometry'); v=nt.nodes.new('ShaderNodeVectorMath'); v.operation='MULTIPLY_ADD'; v.inputs[1].default_value=(.5,.5,.5); v.inputs[2].default_value=(.5,.5,.5)
        e=nt.nodes.new('ShaderNodeEmission'); o=nt.nodes.new('ShaderNodeOutputMaterial')
        nt.links.new(g.outputs['Normal'],v.inputs[0]); nt.links.new(v.outputs[0],e.inputs[0]); nt.links.new(e.outputs[0],o.inputs[0])
        am=bpy.data.materials.new('_a'); am.use_nodes=True; nt=am.node_tree; nt.nodes.clear()
        a=nt.nodes.new('ShaderNodeAmbientOcclusion'); a.inputs['Distance'].default_value=1.6; a.samples=8
        e=nt.nodes.new('ShaderNodeEmission'); o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(a.outputs['AO'],e.inputs[0]); nt.links.new(e.outputs[0],o.inputs[0])
    s=override(lambda m: nm); n=rend('nrm',16); restore(s)
    s=override(lambda m: bpy.data.materials['_a']); ao=rend('ao',48)[...,0]; restore(s)
    # 上からの光で落ちる柔らかい影を簡易的に加える
    alb=alb*(0.38+0.62*ao)[...,None]
    r=pack(alb,mask=np.clip(mask,0,1),nxy=(n[...,0]*2-1,n[...,2]*2-1))
    for o in list(objs): bpy.data.objects.remove(o,do_unlink=True)
    objs.clear(); return r
def lin(h): return tuple(int(h[i:i+2],16)/255 for i in (0,2,4))   # Raw 出力なので sRGB 値をそのまま扱う
CUR=['e9e2d2','d8dee0','f0ead9','c9b79a','a7b6bd','efe9e4','bcae98','8f9aa0']
def curtain(x,y,z,w,h):
    c=lin(random.choice(CUR)); f=random.choice([0,.28,.5,.5,1,.78])
    if f>0: box(x-w/2+w*f/2,y,z,w*f,h,.02,mat('cur',[v*.50 for v in c],'glass'))
GL=lambda k=0:mat(f'gl{k}',[(.20,.27,.33),(.16,.22,.28),(.25,.32,.38),(.13,.18,.24)][k%4],'glass')

# 6 マンション：バルコニー付き 4戸x4層
random.seed(3); W,H,b,f=14.,12.,3.5,3.
wall=mat('w',lin('f2efe9'));white=mat('wh',lin('ffffff'));sash=mat('sa',lin('b9bec2'));rail=mat('ra',lin('d7dfe2'));dark=mat('dk',lin('7d8287'))
for i in range(-1,5):
    for k in range(-1,5):
        x,y=i*b+b/2,k*f; box(x,y+f/2,-1.3,b,f,.1,wall)
        box(x,y+.09,-.6,b,.2,1.4,white); box(x-b/2,y+f/2,-.62,.12,f,1.3,wall)
        random.seed(i%4*9+k%4*31+5)
        box(x-.2,y+1.2,-1.24,2.5,2.05,.06,sash)
        for s in(-1,1):
            box(x-.2+s*.6,y+1.2,-1.20,1.1,1.9,.03,GL(random.randrange(4)))
        curtain(x-.2,y+1.2,-1.17,2.25,1.85)
        box(x+1.4,y+.5,-.95,.62,.6,.3,white); cyl(x+1.4,y+.5,-.78,.2,.04,dark,'z')
        box(x,y+.72,.02,b-.1,.92,.05,rail); box(x,y+1.22,.03,b,.07,.12,sash)
        for t in range(5): box(x-b/2+.35+t*.7,y+.72,.06,.04,.95,.04,sash)
        if random.random()<.55:
            for t in range(random.randrange(2,5)): box(x-1.1+t*.55,y+1.75,-.35,.42,.7+.2*random.random(),.03,mat('l',lin(random.choice(['e86a5c','6aa6d8','f3d36b','ffffff','f4f4f4','8ccf9a','f0a7bf']))))
L[6]=shoot(W,H,'apt')
# 7 ガラスカーテンウォール
random.seed(4); W,H=12.,14.4
for i in range(-1,9):
    for k in range(-1,5):
        x,y=i*1.5+.75,k*3.6; random.seed(i%8*13+k%4*7)
        g=random.random()*.07; box(x,y+2.05,-.05,1.5,2.6,.04,mat(f'cg{int(g*100)}',(.52+g,.66+g,.76+g),'glass')); 
        box(x,y+.36,-.03,1.5,.72,.05,mat('sp',(.55,.65,.72)))
        if random.random()<.4: h=.5+random.random()*1.3; box(x,y+3.35-h/2,-.02,1.36,h,.02,mat('bl',(.72,.78,.82),'glass'))
        box(x-.75,y+1.8,.05,.07,3.6,.2,sash); box(x,y+.74,.02,1.5,.06,.12,sash); box(x,y,.03,1.5,.08,.14,sash)
L[7]=shoot(W,H,'glass')
# 8 タイル張りオフィス（ポツ窓）
random.seed(5); W,H=12.8,13.6
for i in range(-1,5):
    for k in range(-1,5):
        x,y=i*3.2+1.6,k*3.4; random.seed(i%4*3+k%4*17)
        box(x-1.35,y+1.7,0,.5,3.4,.3,wall);box(x+1.35,y+1.7,0,.5,3.4,.3,wall);box(x,y+.45,0,2.2,.9,.3,wall);box(x,y+3.15,0,2.2,.5,.3,wall)
        box(x,y+1.9,-.14,2.2,2.,.04,sash)
        for s in(-1,1): box(x+s*.53,y+1.9,-.10,.98,1.86,.03,GL(random.randrange(4)))
        if random.random()<.6: h=.4+random.random()*1.2; box(x,y+2.83-h/2,-.07,2.05,h,.02,mat('b2',(.62,.64,.62),'glass'))
        box(x,y+.92,.12,2.3,.08,.2,white)
        for t in range(9): box(x,y+.4*t,.152,3.2,.022,.004,mat('jt',(.72,.70,.66)))
L[8]=shoot(W,H,'office')
# 9 店舗・エントランス 4 店 x 1 層
random.seed(8); W,H=16.,4.
aw=['d9483b','2f7ec2','f0b429','3f9d62']
for i in range(-1,5):
    x=i*4+2; random.seed(i%4+2); c=mat('aw',lin(aw[i%4]))
    box(x,2,-.9,4,4,.1,wall); box(x-1.95,2,0,.25,4,.5,wall)
    box(x,3.45,.05,3.75,.75,.14,c)
    for t in range(4): box(x-.9+t*.6,3.45,.13,.34,.36,.02,white)
    box(x,1.45,-.3,3.6,2.8,.05,sash)
    for t in range(3): box(x-1.18+t*1.18,1.5,-.26,1.08,2.55,.03,mat('sg',(.50,.44,.34),'glass'))
    for t in range(6): box(x-1.45+t*.58,.75+.35*random.random(),-.23,.4,.7,.02,mat('gd',lin(random.choice(['caa46a','8a9f6b','d7c3a0','a86f54','7fa1b5'])),'glass'))
    for t in range(9): box(x-1.68+t*.42,3.0-.02,.45,.42,.22,.02,c if t%2 else white)
L[9]=shoot(W,H,'shop')
# 10 住宅外壁：サイディング＋窓 4 間 x 2 層
random.seed(11); W,H=9.6,5.6
for r in range(-1,30): box(W/2,r*.2+.1,-.01+.0,W*1.6,.185,.03,wall)
box(W/2,H/2,-.05,W*2,H*2,.03,mat('jj',lin('b9b4ab')))
for i in range(-1,5):
    for k in range(2):
        x,y=i*2.4+1.2,k*2.8; random.seed(i%4*5+k); big=(i%4+k)%3!=0; ww,hh=(1.7,1.5) if big else (.8,1.0); cy=y+1.45
        box(x,cy,.02,ww+.14,hh+.14,.08,sash)
        for s in(-1,1): box(x+s*ww/4,cy,.05,ww/2-.05,hh,.03,GL(random.randrange(4)))
        curtain(x,cy,.075,ww-.06,hh-.02)
        box(x,cy+hh/2+.12,.14,ww+.3,.06,.26,sash)
box(W/2,2.8,.03,W*1.6,.14,.06,white)
L[10]=shoot(W,H,'house')
# 4 瓦屋根
random.seed(12); W,H=2.4,2.4; n=8
for i in range(-1,n+1):
    for k in range(-1,n+2):
        x,y=(i+.5)*W/n,k*H/n; random.seed(i%n*7+k%n*13); v=.80+.2*random.random()
        o=cyl(x,y,-k*.0+.0,W/n*.56,H/n*1.06,mat(f'kw{int(v*20)}',(v,v,v)),'y',20); o.scale=(1,.55,1); o.rotation_euler=(math.radians(-7),0,0)
        cyl(x+W/n/2,y,.02,W/n*.16,H/n*1.02,mat(f'kv{int(v*20)}',(v*.9,)*3),'y',12)
L[4]=shoot(W,H,'kawara')

A=np.zeros((S*4,S*4,3));N=np.zeros((S*4,S*4,3))
for i in range(16):
    r,c=divmod(i,4); A[r*S:r*S+S,c*S:c*S+S]=L[i][0]; N[r*S:r*S+S,c*S:c*S+S]=L[i][1]
Image.fromarray((A*255+.5).astype(np.uint8)).save(f'{OUT}/albedo.png'); Image.fromarray((N*255+.5).astype(np.uint8)).save(f'{OUT}/normal.png')
print('done')
