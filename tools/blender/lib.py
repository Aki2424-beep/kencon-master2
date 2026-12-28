"""モデリング補助ライブラリ（three.js と同じ Y-up 座標で形を組み、Blender で AO を焼いて書き出す）"""
import numpy as np, math, json, gzip
from contextlib import contextmanager
TILE=[(6,6),(4,4),(5,5),(3.2,3.2),(2.4,2.4),(4,4),(14,12),(12,14.4),(12.8,13.6),(16,4),(9.6,5.6),(8,8),(5,5),(3,3),(6.6,4),(7,7)]
PLAIN,CONC,ASPH,PAVE,KAWARA,CORR,APT,GLASS,OFFICE,SHOP,HOUSE,GRASS,STONE,WOOD,SOLAR,SOIL=range(16)
LAMP,LED,LEAF,TINT=1,2,3,4     # kind: 夜だけ光る / 常時光る / 葉（風） / インスタンス色で着色
def rgb(h):
    if isinstance(h,str): h=h.lstrip('#'); return np.array([int(h[i:i+2],16) for i in(0,2,4)],float)
    return np.array(h,float)
def ry(a): c,s=math.cos(a),math.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rx(a): c,s=math.cos(a),math.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def rz(a): c,s=math.cos(a),math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
class B:
    def __init__(s,name): s.name=name; s.P=[];s.N=[];s.C=[];s.U=[];s.L=[];s.K=[];s.F=[];s.n=0; s.M=np.eye(3);s.T=np.zeros(3); s.kind=0
    @contextmanager
    def at(s,x=0,y=0,z=0,r=0,k=1,m=None):
        M,T=s.M,s.T; s.T=T+M@np.array([x,y,z],float); s.M=M@(ry(r) if m is None else m)*k
        yield s
        s.M,s.T=M,T
    @contextmanager
    def k(s,kind): o=s.kind; s.kind=kind; yield; s.kind=o
    def poly(s,pts,layer=0,col='ffffff',uv=None,nor=None,tris=None,ao=None):
        p=np.array(pts,float)
        if nor is None:
            a=p[1]-p[0]; b=p[2]-p[0]; n=np.cross(a,b)
            if np.linalg.norm(n)<1e-9 and len(p)>3: n=np.cross(p[2]-p[0],p[3]-p[0])
            n=n/(np.linalg.norm(n)+1e-12); nor=np.repeat(n[None],len(p),0)
        else: nor=np.array(nor,float)
        if uv is None:
            n=nor.mean(0); W,H=TILE[layer]; q=p
            if abs(n[1])>.72*np.linalg.norm(n): uv=np.stack([q[:,0]/W,-q[:,2]/H],1)
            else:
                t=np.array([n[2],0,-n[0]]); t=t/(np.linalg.norm(t)+1e-9); t=np.array([t[0],0,t[2]])
                uv=np.stack([q@t/W,(q[:,1])/H/max(.35,math.sqrt(1-min(1,abs(n[1]))**2))],1)
        uv=np.array(uv,float); uv=uv-np.floor(uv.min(0))
        P=(s.M@p.T).T+s.T; N=(s.M@nor.T).T; N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
        c=rgb(col); C=np.repeat(c[None],len(p),0) if c.ndim==1 else c
        s.P.append(P);s.N.append(N);s.C.append(C);s.U.append(uv);s.L.append(np.full(len(p),layer));s.K.append(np.full(len(p),s.kind))
        if tris is None: tris=[(0,i,i+1) for i in range(1,len(p)-1)]
        for t in tris: s.F.append((t[0]+s.n,t[1]+s.n,t[2]+s.n))
        s.n+=len(p)
    def box(s,x,y,z,w,h,d,layer=0,col='ffffff',top=None,r=0,cut=None,bottom=False,fit=True,sides='nsew',notop=False):
        """y は底面。fit=外壁の柱割りが割り切れるよう UV を丸める。cut=AO 用の分割高さ"""
        W,H=TILE[layer]
        with s.at(x,y,z,r):
            ys=[0]+[c for c in (cut or []) if c<h*.98]+[h]; a,b=w/2,d/2
            S={'s':((-a,b),(a,b),w),'e':((a,b),(a,-b),d),'n':((a,-b),(-a,-b),w),'w':((-a,-b),(-a,b),d)}
            for q in sides:
                p0,p1,l=S[q]; f=l/W
                if fit and layer in(APT,GLASS,OFFICE,HOUSE,SHOP): m={APT:4,GLASS:8,OFFICE:4,HOUSE:4,SHOP:4}[layer]; f=max(1,round(f*m))/m
                for y0,y1 in zip(ys,ys[1:]):
                    s.poly([(p0[0],y0,p0[1]),(p1[0],y0,p1[1]),(p1[0],y1,p1[1]),(p0[0],y1,p0[1])],layer,col,uv=[(0,y0/H),(f,y0/H),(f,y1/H),(0,y1/H)] if fit else None)
            tl,tc=top or ((layer if layer not in(APT,GLASS,OFFICE,HOUSE,SHOP) else CONC),col)
            if not notop: s.poly([(-a,h,b),(a,h,b),(a,h,-b),(-a,h,-b)],tl,tc)
            if bottom: s.poly([(-a,0,-b),(a,0,-b),(a,0,b),(-a,0,b)],tl,tc)
    def cyl(s,x,y,z,r0,r1,h,seg=16,layer=0,col='ffffff',cap=True,topcol=None,smooth=True,bottom=False,uvw=None):
        if seg>=10 and smooth and max(r0,r1)>=1: seg=max(seg,min(56,int(16*max(r0,r1)**.5)//4*4))   # 大きな円柱ほど細かく割る
        W,H=TILE[layer]; a=np.arange(seg+1)/seg*2*math.pi
        with s.at(x,y,z):
            sl=(r0-r1)/max(h,1e-6)
            for i in range(seg):
                a0,a1=a[i],a[i+1]; p=[(r0*math.sin(a0),0,r0*math.cos(a0)),(r0*math.sin(a1),0,r0*math.cos(a1)),(r1*math.sin(a1),h,r1*math.cos(a1)),(r1*math.sin(a0),h,r1*math.cos(a0))]
                n=[(math.sin(t),sl,math.cos(t)) for t in(a0,a1,a1,a0)] if smooth else None
                w=max(r0,r1)*2*math.pi/W; w=max(1,round(w)) if w>1 else w
                s.poly(p,layer,col,uv=[(i/seg*w,0),((i+1)/seg*w,0),((i+1)/seg*w,h/H),(i/seg*w,h/H)],nor=n)
            if cap and r1>1e-3: s.poly([(r1*math.sin(t),h,r1*math.cos(t)) for t in a[:-1]],layer,topcol or col)
            if bottom: s.poly([(r0*math.sin(t),0,r0*math.cos(t)) for t in a[:-1][::-1]],layer,topcol or col)
    def beam(s,p,q,w,h=None,layer=0,col='ffffff'):
        """2点間の角材"""
        p,q=np.array(p,float),np.array(q,float); h=h or w; d=q-p; l=np.linalg.norm(d); f=d/l
        up=np.array([0,1,0.]) if abs(f[1])<.95 else np.array([1,0,0.]); r=np.cross(f,up); r/=np.linalg.norm(r); u=np.cross(r,f)
        c=[p+r*a*w/2+u*b*h/2 for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]; e=[v+d for v in c]
        for i in range(4):
            j=(i+1)%4; s.poly([c[j],c[i],e[i],e[j]],layer,col,uv=None)
        s.poly(c,layer,col); s.poly(e[::-1],layer,col)
    def tube(s,pts,r,seg=8,layer=0,col='ffffff'):
        pts=np.array(pts,float); rings=[]
        for i,p in enumerate(pts):
            f=pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]; f/=np.linalg.norm(f); up=np.array([0,1,0.]) if abs(f[1])<.95 else np.array([1,0,0.])
            a=np.cross(f,up);a/=np.linalg.norm(a);b=np.cross(a,f); rings.append([(p+r*(a*math.cos(t)+b*math.sin(t)),a*math.cos(t)+b*math.sin(t)) for t in np.arange(seg)/seg*2*math.pi])
        L=0
        for i in range(len(pts)-1):
            l=np.linalg.norm(pts[i+1]-pts[i])/TILE[layer][1]
            for k in range(seg):
                j=(k+1)%seg; A,Bb,C,D=rings[i][k],rings[i+1][k],rings[i+1][j],rings[i][j]
                s.poly([A[0],Bb[0],C[0],D[0]],layer,col,uv=[(k/seg,L),(k/seg,L+l),((k+1)/seg,L+l),((k+1)/seg,L)],nor=[A[1],Bb[1],C[1],D[1]])
            L+=l
    def gable(s,x,y,z,w,d,h,layer=KAWARA,col='555b66',wall=None,over=.6,axis='x',th=.18):
        """切妻屋根。axis=棟の方向"""
        with s.at(x,y,z,0 if axis=='x' else math.pi/2):
            if axis!='x': w,d=d,w
            a,b=w/2+over,d/2+over; sl=h/(d/2); y0=-over*sl
            for g in(1,-1):
                p=[(-a*g,y0,b*g),(a*g,y0,b*g),(a*g,h,0),(-a*g,h,0)]; q=[(u,v-th,t) for u,v,t in p]
                W,H=TILE[layer]; l=math.hypot(b,h-y0)
                s.poly(p,layer,col,uv=[(0,0),(2*a/W,0),(2*a/W,l/H),(0,l/H)]); s.poly(q[::-1],PLAIN,'d8d2c4')
                s.poly([q[0],q[1],p[1],p[0]],PLAIN,'e8e4da')
                for e in(0,1): u=p[1-e][0]; P=[(u,y0-th,b*g),(u,h-th,0),(u,h,0),(u,y0,b*g)]; s.poly(P if e==0 else P[::-1],PLAIN,'e8e4da')
            s.box(0,h-.12,0,2*a,.28,.42,PLAIN,col)
            if wall:
                for g in(1,-1): t=[(w/2*g,0,d/2),(w/2*g,0,-d/2),(w/2*g,h,0)]; s.poly(t if g>0 else [t[1],t[0],t[2]],wall[0],wall[1])
    def hip(s,x,y,z,w,d,h,layer=KAWARA,col='555b66',over=.7,ridge=None):
        with s.at(x,y,z):
            a,b=w/2+over,d/2+over; r=ridge if ridge is not None else max(0,(w-d)/2); W,H=TILE[layer]; y0=-.12
            s.poly([(-a,y0,b),(a,y0,b),(r,h,0),(-r,h,0)],layer,col); s.poly([(a,y0,-b),(-a,y0,-b),(-r,h,0),(r,h,0)],layer,col)
            s.poly([(a,y0,b),(a,y0,-b),(r,h,0)],layer,col); s.poly([(-a,y0,-b),(-a,y0,b),(-r,h,0)],layer,col)
            s.poly([(-a,y0,-b),(a,y0,-b),(a,y0,b),(-a,y0,b)],PLAIN,'d8d2c4')
    def strip(s,L,R,layer,col,vscale=None,u=(0,1),flip=False):
        """左右の点列でつくる帯（道路など）"""
        L,R=np.array(L,float),np.array(R,float); v=0; W,H=TILE[layer]
        for i in range(len(L)-1):
            l=np.linalg.norm((L[i+1]+R[i+1]-L[i]-R[i])/2); w=np.linalg.norm(R[i]-L[i])/W; v2=v+l/H
            q=[R[i],R[i+1],L[i+1],L[i]]
            s.poly(q[::-1] if flip else q,layer,col,uv=(lambda a:a[::-1] if flip else a)([(w,v),(w,v2),(0,v2),(0,v)])); v=v2
            if v>60: v-=math.floor(v)
    def blob(s,x,y,z,rx_,ry_,rz_,col,seed=0,layer=GRASS,sub=1,rough=.22,colvar=.12,flat=False):
        """葉のかたまり・岩：変形イコスフィア"""
        V,F=ICO[sub]; r=np.random.default_rng(seed); d=1+rough*(r.random(len(V))-.5)*2; p=V*d[:,None]*np.array([rx_,ry_,rz_])+np.array([x,y,z])
        n=V/np.array([rx_,ry_,rz_])*ry_; n=n/np.linalg.norm(n,axis=1)[:,None]; c=rgb(col)*(1+colvar*(r.random((len(V),1))-.5)*2)*(0.80+.20*(V[:,1:2]*.5+.5)); c=np.clip(c,0,255)
        for f in F: s.poly(p[list(f)],layer,c[list(f)],nor=None if flat else n[list(f)])
def _ico():
    t=(1+5**.5)/2; V=np.array([(-1,t,0),(1,t,0),(-1,-t,0),(1,-t,0),(0,-1,t),(0,1,t),(0,-1,-t),(0,1,-t),(t,0,-1),(t,0,1),(-t,0,-1),(-t,0,1)],float); V/=np.linalg.norm(V[0])
    F=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
    out=[(V,F)]
    for _ in range(3):
        V=list(map(tuple,V)); G=[]; m={}
        def mid(a,b):
            k=(min(a,b),max(a,b))
            if k not in m: q=(np.array(V[a])+np.array(V[b])); q/=np.linalg.norm(q); m[k]=len(V); V.append(tuple(q))
            return m[k]
        for a,b,c in F: x,y,z=mid(a,b),mid(b,c),mid(c,a); G+=[(a,x,z),(b,y,x),(c,z,y),(x,y,z)]
        V=np.array(V);F=G; out.append((V,F))
    return out
ICO=_ico()

# ---------- Blender ----------
import bpy
def scene_reset(samples=48):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=samples
    w=bpy.data.worlds.new('w'); sc.world=w; w.light_settings.distance=9
    return sc
def to_obj(b,mats=None,ao=None):
    P=np.concatenate(b.P); F=np.array(b.F); me=bpy.data.meshes.new(b.name)
    co=np.stack([P[:,0],-P[:,2],P[:,1]],1); me.vertices.add(len(co)); me.vertices.foreach_set('co',co.ravel())
    me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,3)); me.polygons.foreach_set('loop_total',np.full(len(F),3))
    L=np.concatenate(b.L)[F[:,0]]
    if mats: 
        for m in mats: me.materials.append(m)
        me.polygons.foreach_set('material_index',L.astype(np.int32))
    uv=me.uv_layers.new(name='uv'); uv.data.foreach_set('uv',np.concatenate(b.U)[F.ravel()].astype(np.float32).ravel())
    C=np.concatenate(b.C)/255; A=np.ones((len(P),4),np.float32); A[:,:3]=np.where(C<=.04045,C/12.92,((C+.055)/1.055)**2.4)
    if ao is not None: A[:,:3]*=1  # レンダリング時は Cycles が本物の GI を計算する
    at=me.color_attributes.new('col','FLOAT_COLOR','POINT'); at.data.foreach_set('color',A.ravel())
    me.update(); me.validate()
    N=np.concatenate(b.N); me.normals_split_custom_set_from_vertices(np.stack([N[:,0],-N[:,2],N[:,1]],1).tolist())
    o=bpy.data.objects.new(b.name,me); bpy.context.scene.collection.objects.link(o); return o
def bake_ao(b,ground=True,dist=9,samples=40,gy=0):
    sc=bpy.context.scene; sc.cycles.samples=samples; sc.world.light_settings.distance=dist
    m=bpy.data.materials.get('bk') or bpy.data.materials.new('bk'); o=to_obj(b,[m]); 
    for p in [o.data]: p.polygons.foreach_set('material_index',np.zeros(len(p.polygons),np.int32))
    g=None
    if ground:
        P=np.concatenate(b.P); c=(P.min(0)+P.max(0))/2; e=(P.max(0)-P.min(0)).max()*2+20
        bpy.ops.mesh.primitive_plane_add(size=e,location=(c[0],-c[2],gy-.03)); g=bpy.context.object
    a=o.data.color_attributes.new('ao','FLOAT_COLOR','CORNER'); o.data.color_attributes.active_color=a; o.data.attributes.active_color=a
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
    sc.render.bake.target='VERTEX_COLORS'; bpy.ops.object.bake(type='AO')
    v=np.zeros(len(o.data.loops)*4,np.float32); o.data.color_attributes['ao'].data.foreach_get('color',v); v=v.reshape(-1,4)[:,0]
    F=np.array(b.F).ravel(); s=np.zeros(len(o.data.vertices)); n=np.zeros_like(s); np.add.at(s,F,v); np.add.at(n,F,1); ao=s/np.maximum(n,1)
    # 同じ位置・同じ向きの頂点は平均してノイズを消す
    P=np.concatenate(b.P);N=np.concatenate(b.N); k=np.round(np.concatenate([P*20,N*3],1)).astype(np.int64); _,inv=np.unique(k,axis=0,return_inverse=True); inv=inv.ravel()
    s=np.bincount(inv,ao);n=np.bincount(inv); ao=(s/n)[inv]
    me=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    if g: gm=g.data; bpy.data.objects.remove(g); bpy.data.meshes.remove(gm)
    b.ao=np.clip(ao,0,1); return b.ao
class Pack:
    """ゲーム用バイナリ（量子化 SoA）"""
    def __init__(s): s.buf=bytearray(); s.man={}
    def add(s,b,ao=None):
        P=np.concatenate(b.P);N=np.concatenate(b.N);C=np.concatenate(b.C);U=np.concatenate(b.U);L=np.concatenate(b.L);K=np.concatenate(b.K); F=np.array(b.F)
        A=getattr(b,'ao',np.ones(len(P))) if ao is None else ao
        lo=P.min(0); sc=(P.max(0)-lo).max()/65535 or 1
        q=np.round((P-lo)/sc).astype(np.uint16); n=np.round(N*127).astype(np.int8); c=np.clip(np.round(np.column_stack([C,A*255])),0,255).astype(np.uint8); u=np.clip(np.round(U*256),-32768,32767).astype(np.int16)
        a=np.column_stack([L,K]).astype(np.uint8)
        row=np.concatenate([q.astype(np.int32),n,c//2*2,u,a],1); _,ix,inv=np.unique(row,axis=0,return_index=True,return_inverse=True); inv=inv.ravel()
        # 出現順に並べ替えて圧縮・キャッシュ効率を上げる
        od=np.argsort(ix); rk=np.empty_like(od); rk[od]=np.arange(len(od)); ix=ix[od]; I=rk[inv][F.ravel()]
        T=I.reshape(-1,3); T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]; I=T.ravel()
        while len(s.buf)%4: s.buf.append(0)
        off=len(s.buf); big=len(ix)>65535
        for arr in(q[ix],u[ix],n[ix],c[ix],a[ix]): s.buf+=arr.tobytes('F')
        while len(s.buf)%4: s.buf.append(0)
        io=len(s.buf); s.buf+=I.astype(np.uint32 if big else np.uint16).tobytes()
        s.man[b.name]=dict(o=off,v=int(len(ix)),i=int(len(I)),io=io,b=int(big),lo=[round(float(t),4) for t in lo],s=float(sc))
        return len(ix),len(I)//3
    def save(s,path): open(path+'.bin','wb').write(s.buf); json.dump(s.man,open(path+'.json','w'),separators=(',',':'))
