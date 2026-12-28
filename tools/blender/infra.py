"""16のインフラ施設・道路網・地形（ワールド座標で造形）"""
from lib import *
import layout as Y
from layout import rivx,rivw,rivy,warp,height,GY,roads
I={}; BASE={}
def infra(gy=GY):
    def d(f): I[f.__name__]=f; BASE[f.__name__]=gy; return f
    return d
def off(P,d):
    P=np.array(P,float); t=np.gradient(P,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; return P+np.stack([-t[:,1],t[:,0]],1)*d     # +d = 進行方向の右
def P3(P,y): P=np.asarray(P); return [(a[0],(y[i] if hasattr(y,'__len__') else y),a[1]) for i,a in enumerate(P)]
def nearroad(rd,q,m=0):
    for o in roads:
        if o is rd: continue
        P=np.array(o['p']); 
        if np.hypot(P[:,0]-q[0],P[:,1]-q[1]).min()<max(o['w']/2,3.1)+m: return o
    return None
def lamp(b,x,z,y=GY,r=0,h=8,two=False):
    with b.at(x,y,z,r):
        b.cyl(0,0,0,.14,.09,h,5,0,'8d989f',cap=False)
        for s in((1,-1) if two else (1,)):
            b.beam((0,h,0),(0,h+.5,s*2.2),.1,.1,0,'8d989f')
            with b.k(LAMP): b.box(0,h+.32,s*2.2,.42,.16,1.0,0,'ffe9b8',bottom=True)
def rail(b,P,y,h=1.1,col='dfe5e8',post=True):
    for a,c in zip(P3(P,y),P3(P,y)[1:]):
        b.beam((a[0],a[1]+h,a[2]),(c[0],c[1]+h,c[2]),.12,.12,0,col); b.beam((a[0],a[1]+h*.5,a[2]),(c[0],c[1]+h*.5,c[2]),.08,.08,0,col)
        if post: b.box(a[0],a[1],a[2],.12,h,.12,0,col)
@infra()
def road_old(b):
    for k,rd in enumerate(roads):
        if rd['id'][0]=='b': continue
        w=rd['w']*(.42 if rd['kind']!='local' else .5); y=GY+.10+k*.004; P=rd['p']; m=rd['kind']!='local'
        b.strip(P3(off(P,-w/2),y),P3(off(P,w/2),y),ASPH if m else SOIL,'b9b5ac' if m else 'b09b78')
        if not m: b.strip(P3(off(P,-.35),y+.03),P3(off(P,.35),y+.03),GRASS,'8fa36a')
@infra()
def road_new(b):
    for k,rd in enumerate(roads):
        if rd['id'][0]=='b': continue
        w=rd['w']; y=GY+.12+k*.004; P=np.array(rd['p']); av=rd['kind']; my=y+.05
        b.strip(P3(off(P,-w/2),y),P3(off(P,w/2),y),ASPH,'8a8e94')
        S=1.9 if av=='local' else 3.4
        for i in range(len(P)-1):
            m=(P[i]+P[i+1])/2
            if nearroad(rd,m,.5): continue
            q=P[i:i+2]
            t=q[1]-q[0]; t=t/np.linalg.norm(t); nn=np.array([-t[1],t[0]])
            for s in(-1,1):
                a,c=nn*s*(w/2),nn*s*(w/2+S); L,R=(q+c,q+a) if s<0 else (q+a,q+c); b.strip(P3(L,GY+.27),P3(R,GY+.27),PAVE,'d3cdc2' if av=='local' else 'd8c7b4')
                e=(q+a) if s>0 else (q+a)[::-1]; b.poly([(e[1][0],y,e[1][1]),(e[0][0],y,e[0][1]),(e[0][0],GY+.27,e[0][1]),(e[1][0],GY+.27,e[1][1])],0,'d9d9d4')
                g=(q+nn*s*(w/2-.45)); b.strip(P3(g-nn*.08,my),P3(g+nn*.08,my),0,'f4f4f0')
            if av=='local' :
                if i%2==0: b.strip(P3(q-nn*.08,my),P3(q+nn*.08,my),0,'f4f4f0')
            elif av=='main': b.strip(P3(q-nn*.09,my),P3(q+nn*.09,my),0,'f2c640')
            else:
                for s in(-1,1): 
                    b.strip(P3(q+nn*s*3.7-nn*.1,my),P3(q+nn*s*3.7+nn*.1,my),0,'f4f4f0')
            if av!='local' and i%4==1:
                for s in(-1,1): p=q[0]+nn*s*(w/2+1); lamp(b,p[0],p[1],GY+.27,math.atan2(-nn[0]*s,-nn[1]*s))
        # 交差点の横断歩道と停止線
        for i in range(1,len(P)-1):
            o=nearroad(rd,P[i],2.2); o2=nearroad(rd,P[i],.2)
            if o and not o2:
                t=P[i+1]-P[i-1]; t=t/np.linalg.norm(t); nn=np.array([-t[1],t[0]]); n=int(w/1.1)
                for j in range(n): c=P[i]+nn*(j-(n-1)/2)*1.05; b.strip(P3([c-t*1.5-nn*.27,c+t*1.5-nn*.27],my),P3([c-t*1.5+nn*.27,c+t*1.5+nn*.27],my),0,'f7f7f3')
    # 若葉川の橋（架け替え後）
    _mid(b,12,True)
def _mid(b,w,new):
    xs=np.linspace(-60,46,28); _,z=warp(xs,np.full(28,-60.)); X,_=warp(xs,np.full(28,-60.)); P=np.stack([X,z],1); f=lambda x:GY+.12+(2.7 if new else 1.2)*np.clip((x+58)/22,0,1)*np.clip((44-x)/22,0,1); ys=f(xs)
    b.strip(P3(off(P,-w/2),ys),P3(off(P,w/2),ys),ASPH if new else WOOD,'8a8e94' if new else 'a58a66')
    for s in(-1,1):
        q=off(P,s*w/2); 
        for i in range(len(P)-1):
            a,c=(i,i+1) if s>0 else (i+1,i); water=abs(xs[i]-float(rivx(-60)))<34; d=1.5 if water else 6
            b.poly([(q[c][0],ys[c]-d,q[c][1]),(q[a][0],ys[a]-d,q[a][1]),(q[a][0],ys[a]+.1,q[a][1]),(q[c][0],ys[c]+.1,q[c][1])],CONC if new else WOOD,'e3e0d8' if new else '8a7050')
        rail(b,q,ys,1.1,'2f7e8f' if new else '8a7050')
    b.strip(P3(off(P,w/2),ys-1.5),P3(off(P,-w/2),ys-1.5),CONC if new else WOOD,'b9b6ae' if new else '7c6447')
    if new:
        for i in range(len(P)-1): 
            if i%2==0: q=P[i:i+2]; b.strip(P3(q+[0,-.1],ys[i:i+2]+.05),P3(q+[0,.1],ys[i:i+2]+.05),0,'f2c640')
        for x in(-14,16): X,Z=warp(x,-60); b.box(float(X),-5,float(Z),2.2,10.4,10.5,CONC,'d9d6cd')
        for x in(-24,2,28):
            for s in(-1,1): X,Z=warp(x,-60); lamp(b,float(X),float(Z)+s*5.8,GY+2.7,0 if s<0 else math.pi)
    else:
        for x in np.arange(-22,30,6.5): X,Z=warp(x,-60); [b.cyl(float(X),-5,float(Z)+s*1.8,.3,.3,9.7,6,WOOD,'7c6447') for s in(-1,1)]
@infra(0)
def oldbridge(b): _mid(b,4.6,False)
# ---------------------------------------------------------------- 道路
def deckpath(pts,step=5):
    """(x,y,z) 制御点を Catmull-Rom で滑らかに"""
    p=np.array(pts,float); q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); o=[]
    for i in range(1,len(q)-2):
        n=max(2,int(np.linalg.norm(q[i+1]-q[i])/step))
        for k in range(n): t=k/n; o.append(.5*((2*q[i])+(-q[i-1]+q[i+1])*t+(2*q[i-1]-5*q[i]+4*q[i+1]-q[i+2])*t*t+(-q[i-1]+3*q[i]-3*q[i+1]+q[i+2])*t**3))
    o.append(p[-1]); return np.array(o)
def viaduct(b,D,w,th=1.6,side='e6e4dd',lay=ASPH,lines=True,barrier=None,ground=GY,skirt=True):
    P=D[:,[0,2]]; y=D[:,1]; L,R=off(P,-w/2),off(P,w/2); b.strip(P3(L,y),P3(R,y),lay,'8a8e94')
    for s,q in((-1,L),(1,R)):
        o=off(P,s*(w/2+.35))
        for i in range(len(P)-1):
            a,c=(i,i+1) if s>0 else (i+1,i); d0=[(y[k]-ground+.3) if (skirt and y[k]-ground<3.2) else th for k in(a,c)]
            b.poly([(o[c][0],y[c]-d0[1],o[c][1]),(o[a][0],y[a]-d0[0],o[a][1]),(o[a][0],y[a]+.85,o[a][1]),(o[c][0],y[c]+.85,o[c][1])],CONC,side); b.poly([(q[a][0],y[a],q[a][1]),(q[c][0],y[c],q[c][1]),(q[c][0],y[c]+.85,q[c][1]),(q[a][0],y[a]+.85,q[a][1])],CONC,side)
            b.poly([(o[c][0],y[c]+.85,o[c][1]),(o[a][0],y[a]+.85,o[a][1]),(q[a][0],y[a]+.85,q[a][1]),(q[c][0],y[c]+.85,q[c][1])],CONC,'f1efe9')
            if barrier: b.poly([(o[c][0],y[c]+.85,o[c][1]),(o[a][0],y[a]+.85,o[a][1]),(o[a][0],y[a]+2.6,o[a][1]),(o[c][0],y[c]+2.6,o[c][1])],0,barrier); b.poly([(o[a][0],y[a]+.85,o[a][1]),(o[c][0],y[c]+.85,o[c][1]),(o[c][0],y[c]+2.6,o[c][1]),(o[a][0],y[a]+2.6,o[a][1])],0,barrier)
    b.strip(P3(off(P,w/2+.35),y-th),P3(off(P,-w/2-.35),y-th),CONC,'c9c6be')
    if lines:
        for d in(-(w/2-.6),w/2-.6): b.strip(P3(off(P,d-.09),y+.05),P3(off(P,d+.09),y+.05),0,'f4f4f0')
        for i in range(0,len(P)-1): 
            q=P[i:i+2]; b.strip(P3(off(P,-.1)[i:i+2],y[i:i+2]+.05),P3(off(P,.1)[i:i+2],y[i:i+2]+.05),0,'f2c640' if w<13 or 1 else 'f4f4f0')
            if w>12 and i%2==0:
                for s in(-1,1): b.strip(P3(off(P,s*w/4-.08)[i:i+2],y[i:i+2]+.05),P3(off(P,s*w/4+.08)[i:i+2],y[i:i+2]+.05),0,'f4f4f0')
def bridge_path():
    wx,wz=warp(-205,75); ex,ez=warp(190,75)
    return deckpath([(float(wx),GY+.2,float(wz)),(-206,GY+.2,96),(-202,GY+.3,110),(-190,GY+.8,117),(-172,3.0+GY,118),(-125,12,118),(-78,17,118),(-38,18.2,118),(7,18.8,118),(52,18.2,118),(92,17,118),(135,11.6,118),(170,6.6,118),(183,GY+.9,116),(191,GY+.3,108),(192,GY+.2,96),(float(ex),GY+.2,float(ez))])
@infra(0)
def bridge(b):      # 青波大橋：2主塔斜張橋
    D=bridge_path(); viaduct(b,D,14,1.7,'f0eee8'); RED='d5432a'
    dy=lambda x:float(np.interp(x,D[4:-4,0],D[4:-4,1]))
    for s in(-1,1):
        X=np.arange(-78,93,8.5); 
        for a,c in zip(X,X[1:]): b.beam((a,dy(a)-1.4,118+s*7.6),(c,dy(c)-1.4,118+s*7.6),.9,1.5,0,RED)
    for tx in(-38,52):
        b.box(tx,-9,118,15,9.5,27,CONC,'d2cfc6',cut=[6]); 
        for s in(-1,1):
            z0,z1=118+s*10.6,118+s*6.4; prev=None
            for k in range(9):
                t0,t1=k/9,(k+1)/9; y0,y1=.5+t0*60,.5+t1*60; za=z0+(z1-z0)*min(1,t0*1.6);zb=z0+(z1-z0)*min(1,t1*1.6); w0,w1=5.2-2*t0,5.2-2*t1; d0,d1=3.8-1.2*t0,3.8-1.2*t1
                q=lambda w,d,y,z:[(tx-w/2,y,z+d/2),(tx+w/2,y,z+d/2),(tx+w/2,y,z-d/2),(tx-w/2,y,z-d/2)]; A,Bq=q(w0,d0,y0,za),q(w1,d1,y1,zb)
                for i in range(4): j=(i+1)%4; b.poly([A[i],A[j],Bq[j],Bq[i]],0,'fbfaf6')
            b.poly(Bq,0,'fbfaf6'); b.box(tx,60.5,z1,3.6,1.6,3,0,RED)
            for i in range(10):
                y=57-i*2.5
                for q in(-1,1): x=tx+q*(41-i*3.7); b.beam((tx,y,z1),(x,dy(x)+.4,118+s*7.5),.24,.24,0,RED)
        b.box(tx,14,118,4.2,2.4,20,0,'fbfaf6',bottom=True); b.box(tx,44,118,2.8,2.6,12.6,0,'fbfaf6',bottom=True); b.box(tx,56,118,2.6,1.8,12.6,0,'fbfaf6',bottom=True)
        with b.k(LED): [b.box(tx,62.1,118+s*6.4,.7,.7,.7,0,'ff4030') for s in(-1,1)]
    for x in(-78,-104,-132,-156,92,116,140,160): b.box(x,-6,118,3,dy(x)+4.4,11,CONC,'d6d3ca',cut=[10]); b.box(x,dy(x)-3,118,3.6,1.6,14.4,CONC,'dedbd2',bottom=True)
    for x in np.arange(-165,170,22): [lamp(b,x,118+s*7.4,dy(x)+.8,0 if s<0 else math.pi,7) for s in(-1,1)]
def exp_path():
    xs=np.arange(-470,480,10.); return np.stack([xs,np.full(len(xs),18.5)+1.2*np.sin(xs/140),-252+7*np.sin(xs/105)],1)
def portals():
    D=exp_path(); out=[]
    for r in(range(len(D)//2,-1,-1),range(len(D)//2,len(D))):
        for i in r:
            if height(D[i,0],D[i,2])>D[i,1]+9: out.append(i); break
        else: out.append(r[-1])
    return out
@infra()
def express(b):     # バイパス高架とトンネル
    D=exp_path(); i0,i1=portals(); D=D[max(0,i0-2):i1+3]; viaduct(b,D,15,1.9,'eceae3',barrier='b9d6dc',skirt=False)
    cx=float(rivx(-252)); 
    for k in range(0,len(D),3):
        x,y,z=D[k]; g=float(height(x,z))
        if abs(x-cx)<30 or g>y-3: continue
        b.box(x,g-2,z,2.6,y-g-1.2,3.6,CONC,'dcd9d0',cut=[4]); b.box(x,y-3.4,z,2.8,1.7,12,CONC,'e4e1d9',bottom=True)
    zy=lambda x:(float(np.interp(x,D[:,0],D[:,1])),float(np.interp(x,D[:,0],D[:,2])))
    for s in(-1,1):   # アーチ橋
        A=[(cx+u*34,zy(cx+u*34)[0]-1+15*(1-u*u),zy(cx+u*34)[1]+s*8.4) for u in np.linspace(-1,1,15)]
        for p,q in zip(A,A[1:]): b.beam(p,q,1.3,1.5,0,'2f8f8a')
        for p in A[1:-1]: b.beam(p,(p[0],zy(p[0])[0]-1,p[2]),.25,.25,0,'e9eef0')
        b.box(cx+s*34,-3,zy(cx+s*34)[1],5,20,17,CONC,'d6d3ca')
    for u in np.linspace(-.6,.6,5): y,z=zy(cx+u*34); b.beam((cx+u*34,y-1+15*(1-u*u),z-8.4),(cx+u*34,y-1+15*(1-u*u),z+8.4),.5,.6,0,'2f8f8a')
    for i in(i0,i1):   # トンネル坑口
        D2=exp_path(); x,y,z=D2[i]; s=1 if i==i0 else -1
        with b.at(x,y,z,-math.pi/2*s if 0 else (math.pi/2 if s>0 else -math.pi/2)):
            b.box(0,-14,-3,30,14,5,CONC,'cfccc3'); n=14; T=[math.pi*k/n for k in range(n+1)]; R=9.2
            for k in range(n):
                p,q=(-R*math.cos(T[k]),1+R*.92*math.sin(T[k])),(-R*math.cos(T[k+1]),1+R*.92*math.sin(T[k+1])); top=13
                b.poly([(p[0],p[1],0),(p[0],top,0),(q[0],top,0),(q[0],q[1],0)][::-1] if 0 else [(p[0],p[1],0),(q[0],q[1],0),(q[0],top,0),(p[0],top,0)],CONC,'e2dfd6'); b.poly([(p[0],p[1],0),(p[0],p[1],-16),(q[0],q[1],-16),(q[0],q[1],0)],0,'5c5f63')
            for s2 in(-1,1): b.box(s2*12.2,0,-1,6,13,2,CONC,'e2dfd6')
            b.box(0,13,-1.4,31,1.2,3.4,CONC,'efede6'); b.poly([(-R,0,-15.9),(R,0,-15.9),(R,11,-15.9),(-R,11,-15.9)],0,'15181b'); b.box(0,10.6,.1,9,1.6,.2,0,'1f6b4a')
            with b.k(LAMP): [b.box(s3*5,8.2-.0,-2-j*4,.5,.2,1.6,0,'ffb347',bottom=True) for s3 in(-1,1) for j in range(3)]
    R=deckpath([(262,18.2,-244),(232,17.4,-239),(200,14.8,-235),(165,9.6,-231),(140,5.6,-227),(127,GY+.3,-219),(float(warp(120,-205)[0]),GY+.2,float(warp(120,-205)[1]))]); viaduct(b,R,7,1.3,'eceae3')
    for k in range(3,len(R)-7,4): x,y,z=R[k]; g=float(height(x,z)); (y-g>3.4) and b.box(x,g-1,z,1.8,y-g-.2,2.4,CONC,'dcd9d0')
@infra()
def lrt(b):        # 次世代路面電車（芝生軌道）
    rd=[r for r in roads if r['id']=='x120'][0]; P=np.array(rd['p']); y=GY+.26
    for i in range(len(P)-1):
        q=P[i:i+2]; m=q.mean(0); c=nearroad(rd,m,.5); n=off(P,1)[i]-P[i]
        b.strip(P3(q-n*3.5,y-.02),P3(q+n*3.5,y-.02),PAVE if c else GRASS,'c9c2b5' if c else '84ad5c')
        for d in(-2.45,-1.05,1.05,2.45): b.strip(P3(q+n*(d-.07),y+.05),P3(q+n*(d+.07),y+.05),0,'8f979c')
        if i%5==2 and not c: b.cyl(m[0],y,m[1],.13,.1,7,5,0,'50606a',cap=False); b.beam((m[0]-n[0]*2,y+6.6,m[1]-n[1]*2),(m[0]+n[0]*2,y+6.6,m[1]+n[1]*2),.1,.1,0,'50606a')
    for d in(-1.75,1.75): q=off(P,d); [b.beam((a[0],y+6.3,a[1]),(c[0],y+6.3,c[1]),.045,.045,0,'3b444b') for a,c in zip(q,q[1:])]
    for z in(-168,-95,-25,42):
        i=int(np.argmin(abs(P[:,1]-warp(120,z)[1]))); t=P[i+1]-P[i-1]; a=math.atan2(t[0],t[1])
        for s in(-1,1):
            with b.at(P[i][0],GY+.2,P[i][1],a): b.box(s*4.6,0,0,1.8,.55,24,PAVE,'e2ddd2'); b.box(s*4.9,3.1,0,2.2,.18,16,0,'ffffff',bottom=True); [b.box(s*5.4,.5,k,.14,2.6,.14,0,'5d6b74') for k in(-7,0,7)]; b.box(s*5.45,.6,2,.06,1.9,8,0,'a9cdd6')
            with b.k(LAMP): 
                with b.at(P[i][0],GY+.2,P[i][1],a): b.box(s*4.9,3.0,0,.3,.08,14,0,'fff1cf',bottom=True)
# ---------------------------------------------------------------- 河川
def bankprofile(b,zs,prof,sgn):
    """prof(z)-> [(d,y,layer,col)...] 川岸の断面を z 方向へ押し出す"""
    for z0,z1 in zip(zs,zs[1:]):
        A,Bq=prof(z0),prof(z1); f=lambda z,d:float(rivx(z))+sgn*(float(rivw(z))+d)
        for k in range(len(A)-1):
            p=[(f(z0,A[k][0]),A[k][1],z0),(f(z1,Bq[k][0]),Bq[k][1],z1),(f(z1,Bq[k+1][0]),Bq[k+1][1],z1),(f(z0,A[k+1][0]),A[k+1][1],z0)]
            q=np.array(p); W,H=TILE[A[k+1][2]]; l=math.hypot(A[k+1][0]-A[k][0],A[k+1][1]-A[k][1]); uv=[(-z0/W,0),(-z1/W,0),(-z1/W,l/H),(-z0/W,l/H)]
            if sgn>0: p=p[::-1]; uv=uv[::-1]
            b.poly(p,A[k+1][2],A[k+1][3],uv=uv)
@infra(0)
def levee(b):       # 堤防・護岸
    zs=np.arange(-262,53,7.); e=lambda z:float(np.clip((z+262)/14,0,1)*np.clip((52-z)/8,0.0,1))
    def prof(z): k=e(z); h=lambda v:GY+(v-GY)*k; return [(-3,-1.6,0,''),(3.2,2.1,STONE,'cfc9bb'),(4.6,2.2,PAVE,'d9d3c6'),(9,h(6.3),GRASS,'86ac5b'),(9.4,h(6.6),CONC,'e6e3da'),(13.6,h(6.55),PAVE,'d8c9b0'),(14,h(6.3),CONC,'e6e3da'),(21,GY-.1,GRASS,'7ea556')]
    for s in(-1,1):
        bankprofile(b,zs,prof,s)
        for z in np.arange(-250,40,28): 
            if abs(z+60)>12: lamp(b,float(rivx(z))+s*(float(rivw(z))+13.2),z,6.5,0,3.6)
        for z in np.arange(-240,30,40): x=float(rivx(z))+s*(float(rivw(z))+6.5); [b.box(x+s*(i*.8-1.5),2.2+i*.8,z,1.1,.8,5,CONC,'dcd8ce') for i in range(5)]
    zs2=np.arange(46,107,6.)
    def prof2(z): return [(-3,-1.8,0,''),(5,3.3,STONE,'c9c4b7'),(6,4.9,CONC,'dedbd2'),(7.2,4.9,CONC,'e6e3da'),(7.6,GY-.1,CONC,'dedbd2')]
    bankprofile(b,zs2,prof2,1)
GZ=30.
@infra(-3)
def gate(b):        # 青波水門
    cx=float(rivx(GZ)); X=[cx-28.5,cx-9.5,cx+9.5,cx+28.5]
    for x in X:
        b.box(x,-5,GZ,4,24,13,CONC,'e4e1d8',cut=[7]); b.box(x,19,GZ,6.4,5.2,9,0,'fdfdfb',top=(CONC,'d8d5cc')); b.hip(x,24.3,GZ,6.4,9,2,CORR,'2f7ba6',over=.8,ridge=0); b.box(x,20.4,GZ+4.55,4.6,2,.1,0,'2a3b47')
        b.poly([(x-2,-4,GZ+6.5),(x+2,-4,GZ+6.5),(x,-4,GZ+10)],0,'d2cfc6') if 0 else None
    for a,c in zip(X,X[1:]): b.box((a+c)/2,18.2,GZ+2.6,15,.8,2.6,0,'2f7ba6',bottom=True); b.box((a+c)/2,16.4,GZ-2,15,2.2,2.6,0,'f2f4f4',bottom=True); b.box((a+c)/2,7.4,GZ-5,15.4,.9,4,CONC,'d9d6cd',bottom=True)
    for s in(-1,1): b.box(cx+s*41,-3,GZ,21.5,9.8,9,CONC,'dcd9d0'); lamp(b,cx+s*36,GZ+3,6.8)
@infra(-3)
def gate_door(b):
    cx=float(rivx(GZ))
    for i in(-1,0,1): 
        x=cx+i*19; b.box(x,0,GZ+1,14.8,8,.8,0,'d8503a',bottom=True); [b.box(x,.6+k*2.2,GZ+1.7,14.8,.5,.8,0,'e97a5f') for k in range(4)]; [b.box(x+k*3.6,0,GZ+1.6,.4,8,.6,0,'e97a5f') for k in(-2,-1,0,1,2)]
@infra()
def park(b):        # 若葉川防災公園（多目的調節池）
    X,Z=map(float,warp(-107.5,-95)); 
    with b.at(X,GY,Z,.06):
        b.box(0,.02,0,54,.1,54,GRASS,'8fb865'); n=30; a=[i/n*2*math.pi for i in range(n+1)]; r=lambda t:1+.16*math.sin(2*t+.6)+.08*math.sin(3*t)
        E=lambda t,k,y:((15.5*r(t)+k)*math.cos(t)*1.05,y,-(12.5*r(t)+k)*math.sin(t))
        for i in range(n):
            t,u=a[i],a[i+1]
            for (k0,y0,k1,y1,l,c) in((0,.2,1.1,.5,STONE,'c9c3b4'),(1.1,.5,3.4,.52,PAVE,'e0d2ba'),(3.4,.52,7.4,2.1,GRASS,'86b05c'),(7.4,2.1,10,.1,GRASS,'7ba552')): b.poly([E(t,k0,y0),E(t,k1,y1),E(u,k1,y1),E(u,k0,y0)],l,c)
        # 八ツ橋・あずまや・遊具
        for i in range(8): b.box(-13+i*3.6,.75,-1+(i%2)*1.6,4.2,.25,2,WOOD,'c99c6c'); [b.box(-13+i*3.6+s*1.6,-.3,-1+(i%2)*1.6,.25,1.1,.25,WOOD,'8a6a48') for s in(-1,1)]
        b.box(-19,.5,17,6,.4,6,WOOD,'c9a077'); [b.box(-19+i*2.5,.8,17+j*2.5,.3,2.8,.3,WOOD,'8c6a49') for i in(-1,1) for j in(-1,1)]; b.hip(-19,3.6,17,6,6,2,WOOD,'9c6b45',over=.8,ridge=0)
        b.box(18,.12,19,12,.1,11,SOIL,'e3c793'); b.box(16,.2,18,2,2.6,2,0,'f2b632'); b.gable(16,2.8,18,2,2,1.1,0,'e2574c',over=.2); b.beam((17,2.6,18),(21.5,.4,18),1,.12,0,'4aa3d6'); [b.beam((14+i*1.6,.2,22.5),(14+i*1.6,3,22),.14,.14,0,'e2574c') for i in range(4)]; b.beam((14,3,22),(18.8,3,22),.14,.14,0,'e2574c')
        for i,(x,z,c) in enumerate([(-23,-21,'f6b6cb'),(-15,-23,'f4a9c2'),(-4,-24,'f8c3d3'),(8,-23,'f6b6cb'),(18,-22,'f4a9c2'),(24,-13,'f8c3d3'),(24,2,'f6b6cb'),(-24,-8,'f8c3d3'),(-24,5,'f4a9c2'),(-8,23,'74a554'),(3,24,'6b9c4c'),(9,22,'f6b6cb')]):
            b.cyl(x,0,z,.35,.22,3,5,0,'5b4540')
            with b.k(LEAF): b.blob(x,4.6,z,2.5,2.1,2.5,c,i,sub=1); b.blob(x+1.5,3.9,z+.8,1.6,1.4,1.6,c,i+40,sub=0); b.blob(x-1.3,4.1,z-1,1.6,1.4,1.6,c,i+60,sub=0)
        [lamp(b,18.5*math.cos(t),14.8*math.sin(t),.5,0,3.4) for t in np.arange(8)/8*6.283+.3]
@infra(10)
def dam(b):         # 青波ダム
    z0=Y.DAMZ; cx=float(rivx(z0)); top=62; n=22; xs=np.linspace(cx-98,cx+98,n+1); foot=lambda x:max(6,float(np.clip((abs(x-cx)-30)*.95,0,86))+4)
    sp=lambda x:abs(x-cx)<24
    for x0,x1 in zip(xs,xs[1:]):
        m=(x0+x1)/2; c='d9d6cc' if int((m-cx+200)//9)%2 else 'd1cec4'; f0,f1=foot(x0),foot(x1); f=min(f0,f1); t=top-(5 if sp(m) else 0)
        Q=[(z0-4,t),(z0+4.5,t),(z0+4.5,t-6)]; bot=z0+4.5+(t-6-f)*.74; k=max(1,int((t-6-f)//9)); 
        for i in range(k):   # 下流面の打継ぎ段
            ya,yb=t-6-(t-6-f)*i/k,t-6-(t-6-f)*(i+1)/k; za,zb=z0+4.5+(t-6-ya)*.74,z0+4.5+(t-6-yb)*.74; b.poly([(x0,yb,zb),(x1,yb,zb),(x1,ya,za),(x0,ya,za)],CONC,c)
        b.poly([(x0,t-6,z0+4.5),(x1,t-6,z0+4.5),(x1,t,z0+4.5),(x0,t,z0+4.5)],CONC,'e2dfd6'); b.poly([(x0,t,z0+4.5),(x1,t,z0+4.5),(x1,t,z0-4),(x0,t,z0-4)],ASPH if not sp(m) else CONC,'a9acb0'); b.poly([(x1,f-2,z0-4),(x0,f-2,z0-4),(x0,t,z0-4),(x1,t,z0-4)],CONC,'cbc8be')
    for i in range(5):   # 洪水吐きゲート
        x=cx-24+i*12; b.box(x,top-14,z0+3,2.2,20,14,CONC,'e6e3da'); b.box(x,top+6,z0+2,4,4,6,0,'f5f5f2',top=(CORR,'3a7f9c'))
        if i<4: b.box(x+6,top-9,z0+4,9.8,8,.8,0,'d8503a'); b.box(x+6,top+4.6,z0+1,9.8,.8,4,0,'eef0ef',bottom=True)
        for s,k in((0,.0),): b.poly([(x-1,5,z0+4.5+51*.74+1),(x+1,5,z0+4.5+51*.74+1),(x+1,top-10,z0+8.5),(x-1,top-10,z0+8.5)],CONC,'e6e3da')
    b.box(cx-46,4,z0+52,24,16,16,CONC,'ece9e0',top=(CORR,'4b7f8f'),cut=[3]); b.box(cx-46,8,z0+60.1,18,7,.2,GLASS,'dfeef2'); b.box(cx,6,z0+66,54,2.4,3,CONC,'d2cfc5')
    for s in(-1,1): [lamp(b,cx+s*(34+i*16),z0+3.6,top,0,4) for i in range(4)]; b.box(cx+s*66,top,z0,9,7,7,0,'f6f4ee',top=(CORR,'3a7f9c'))
# ---------------------------------------------------------------- 港湾
BW=deckpath([(376,3,168),(380,3,235),(356,3,288),(300,3,318),(228,3,322)],6)
@infra(-9)
def breakwater(b):  # 防波堤と灯台
    P=BW[:,[0,2]]; y=np.full(len(P),3.2); b.strip(P3(off(P,-4),y),P3(off(P,4),y),CONC,'d9d6cd')
    for s in(-1,1):
        q=off(P,s*4); [b.poly([(q[c][0],-10,q[c][1]),(q[a][0],-10,q[a][1]),(q[a][0],3.2,q[a][1]),(q[c][0],3.2,q[c][1])],CONC,'c9c6bd') for a,c in ([(i,i+1) if s>0 else (i+1,i) for i in range(len(P)-1)])]
    o=off(P,-3.4); [b.beam((a[0],3.9,a[1]),(c[0],3.9,c[1]),1,1.6,CONC,'e2dfd6') for a,c in zip(o,o[1:])]
    R=np.random.default_rng(4); T=[(0,1,0),(.943,-.333,0),(-.471,-.333,.816),(-.471,-.333,-.816)]
    for i in range(1,len(P)-1):
        for r_ in range(3):
            q=off(P,-(6+r_*3.1))[i]; m=rz(R.uniform(0,6))@ry(R.uniform(0,6))@rx(R.uniform(0,6))
            with b.at(q[0]+R.uniform(-1,1),2.3-r_*1.9+R.uniform(-.4,.4),q[1]+R.uniform(-1,1),m=m):
                for d in T: d=np.array(d); b.beam(d*-.2,d*2.3,1.5,1.5,CONC,'cbc8bf' if (i+r_)%3 else 'bdbab1')
    x,_,z=BW[-1]; b.cyl(x,-10,z,11,10,13.6,20,CONC,'d2cfc6'); b.cyl(x,3.6,z,5,4.7,1.6,16,CONC,'eeece5'); cs=['ffffff','d8432e','ffffff','d8432e','ffffff']
    for i in range(5): r0,r1=3.6-i*.34,3.6-(i+1)*.34; b.cyl(x,5.2+i*4.2,z,r0,r1,4.2,18,0,cs[i],cap=False)
    b.cyl(x,26.2,z,3,3,.5,18,0,'f2f2ee',bottom=True); b.cyl(x,29.6,z,2.5,.2,2,16,0,'d8432e')
    with b.k(LAMP): b.cyl(x,26.7,z,1.6,1.6,2.9,14,0,'fff3b8',cap=False)
@infra(-6)
def jetty(b):       # 開発前の木の桟橋
    for i in range(12): b.box(112,1.5,146+i*3,3.4,.25,2.8,WOOD,'a98c68'); (i%2==0) and [b.box(112+s*1.5,-5,146+i*3,.35,7.2,.35,WOOD,'76603f') for s in(-1,1)]
    b.box(120,3,141,8,3.2,6,WOOD,'95795a'); b.gable(120,6.2,141,8,6,2,CORR,'8d7463')
@infra(-6)
def fishport(b):    # 漁港と魚市場
    b.box(124,-6,152,80,9.6,38,CONC,'d6d3ca',top=(CONC,'d3d0c7')); b.box(124,3.62,150,78,.05,34,ASPH,'b9bcbf'); b.box(118,3.6,140.5,44,5.6,11,0,'f7f6f1',cut=[1.2]); b.gable(118,9.2,140.5,44,11,2.6,CORR,'2d7fc1',over=.9,wall=(0,'f7f6f1')); b.box(118,3.7,146.2,40,3.6,.2,0,'39454e'); b.box(118,7.6,146.3,18,1.4,.2,0,'e2574c')
    [b.box(100.5+i*5,3.6,146.6,.5,4.2,.6,0,'f7f6f1') for i in range(8)]
    b.box(152,3.6,142,14,4.2,9,SHOP,'ffffff'); b.box(152,7.8,142,14,5.6,9,HOUSE,'fff4df',top=(CONC,'d9d3c4')); R=np.random.default_rng(3)
    for i in range(26): b.box(88+R.uniform(0,70),3.65,152+R.uniform(0,13),1.6,.7+.7*R.integers(0,2),1.1,0,['3a8fd0','e9eef0','f2a33a','e9eef0'][i%4])
    for i in range(14): b.box(87+i*5.7,3.6,170.3,.6,.7,.6,0,'39424a')
    b.box(158,3.6,164,2.4,1.6,2.4,0,'f2b632'); b.beam((158,5,164),(158,12,170),.5,.5,0,'f2b632'); b.cyl(158,12,169.6,.05,.05,.1,4)
    [lamp(b,90+i*22,166,3.6,0,7,True) for i in range(4)]
TX0,TX1,TZ0,TZ1=196,352,128,198
@infra(-6)
def terminal(b):    # みなと埠頭 コンテナターミナル
    b.box((TX0+TX1)/2,-10,(TZ0+TZ1)/2,TX1-TX0,14,TZ1-TZ0,CONC,'d6d3ca'); b.box((TX0+TX1)/2,4.02,(TZ0+TZ1)/2,TX1-TX0-3,.06,TZ1-TZ0-3,ASPH,'a3a8ad'); R=np.random.default_rng(8); cs=['c94f3d','2f6fb0','3b8f5e','e3a02f','e8eaec','7a4f9a','d9722f','2f6fb0','c94f3d']
    for r_ in range(4):
        for c in range(9):
            for w in range(3):
                for l in range(int(R.integers(1,5))): b.box(207+c*14.6+(0),4.1+l*2.6,139+r_*12+w*2.7-2.7,12.2,2.55,2.45,CORR,cs[int(R.integers(9))])
    for z in(182,194.5): b.box((TX0+TX1)/2,4.08,z,TX1-TX0-4,.12,.4,0,'6c747a')
    for x in(200,348): 
        for z in(134,176): b.cyl(x,4,z,.5,.3,24,6,0,'c5ccd0'); b.box(x,27.6,z,4,1,1.4,0,'d9dfe2'); 
    with b.k(LAMP): [b.box(x,27.4,z,3.6,.25,1.2,0,'fff3d0',bottom=True) for x in(200,348) for z in(134,176)]
    b.box(338,4.1,147,16,11,14,OFFICE,'ffffff'); b.box(203,4.1,133,8,3,5,0,'f2f4f4')
    [b.box(TX0+6+i*12,3.2,198.4,1.4,1.8,.8,0,'22282d') for i in range(13)]
@infra(4)
def gantry(b):      # ガントリークレーン（原点=岸壁中央）
    RED='e0472d'
    for x in(-8,8):
        for z in(-6.3,6.3): b.beam((x,0,z),(x*.8,36,z),1.2,1.2,0,RED); b.box(x,0,z,3,1.4,1.6,0,'39434a')
        b.beam((x,13,-6.3),(x,13,6.3),1,1.2,0,RED); b.beam((x*.8,34.5,-6.3),(x*.8,34.5,6.3),1,1.2,0,RED); b.beam((x,13,-6.3),(x*.8,34,6.3),.5,.5,0,RED); b.beam((x*.62,36,-22),(x*.62,36,42),1.1,1.7,0,RED)
        b.beam((x*.7,36,4),(0,54,2),.8,.8,0,RED); b.beam((x*.7,36,-6),(0,54,2),.6,.6,0,RED); b.beam((0,54,2),(x*.62,36.6,38),.28,.28,0,'f3f3ef'); b.beam((0,54,2),(x*.62,36.6,20),.28,.28,0,'f3f3ef'); b.beam((0,54,2),(x*.62,36.6,-20),.28,.28,0,'f3f3ef')
    for z in(-6.3,6.3): b.beam((-8,12,z),(8,12,z),1,1.4,0,RED); b.beam((-6.4,35,z),(6.4,35,z),1,1.2,0,RED)
    for z in(-22,-8,20,42): b.beam((-5,36,z),(5,36,z),.7,.9,0,RED)
    b.box(0,37,-12,9,4.4,9,CORR,'f4f5f5')
    with b.k(LED): b.box(0,54,2,.6,.8,.6,0,'ff4030')
@infra(36)
def trolley(b): b.box(0,0,0,8,1.6,4,0,'f2b632'); b.box(3,-3,1,2,2.6,2.4,0,'dfe9ee'); [b.beam((x,0,z),(x,-15,z),.08,.08,0,'2b333a') for x in(-2,2) for z in(-1,1)]; b.box(0,-16,0,12,.8,2.4,0,'f2b632'); b.box(0,-18.6,0,12.2,2.55,2.45,CORR,'2f6fb0')
@infra(-6)
def cruisepier(b):  # 旅客ターミナル
    b.box(134,-9,192,104,12.8,13,CONC,'dcd9d0',top=(WOOD,'dcbf95')); b.box(92,-6,179,9,9.6,16,CONC,'d6d3ca'); n=9
    b.box(134,3.8,191,58,6,8,GLASS,'eaf6fa',top=(0,'ffffff'))
    for i in range(n): x=108+i*6.5; b.poly([(x-3.2,9.8,197.2),(x+3.2,9.8,197.2),(x+3.2,14.5,190),(x-3.2,11.8,190)],0,'ffffff'); b.poly([(x-3.2,9.6,197.2),(x-3.2,11.6,190),(x+3.2,14.3,190),(x+3.2,9.6,197.2)],0,'dfe6e9'); b.poly([(x+3.2,9.8,184.6),(x-3.2,9.8,184.6),(x-3.2,11.8,190),(x+3.2,14.5,190)],0,'ffffff')
    [lamp(b,88+i*15,196.6,3.8,math.pi,5) for i in range(7)]; [b.box(88+i*9,3.8,198,.8,.8,.8,0,'2b333a') for i in range(11)]
@infra(-4)
def turbine(b):     # 洋上風力（ナセルまで）
    b.cyl(0,-9,0,3.4,3.4,13,12,0,'f2c230'); b.cyl(0,4,0,5,5,.6,12,0,'dfe3e4',bottom=True); b.cyl(0,4.6,0,2.4,1.4,66,14,0,'fdfefe',cap=False); b.box(0,69.6,-1.2,3.4,3.6,9,0,'fdfefe',bottom=True)
    with b.k(LED): b.box(0,73.2,-4,.7,.7,.7,0,'ff4030')
@infra(None)
def rotor(b):
    with b.at(0,0,0,m=rx(math.pi/2)): b.cyl(0,-1,0,1.5,.5,3.2,10,0,'fdfefe',bottom=True)
    for i in range(3):
        with b.at(m=rz(i*2.0944)):
            S=[(1,1.0,.9),(6,2.6,.5),(18,1.8,.3),(32,.5,.12)]
            for (y0,w0,d0),(y1,w1,d1) in zip(S,S[1:]):
                q=lambda y,w,d:[(-w*.35,y,d),(w*.65,y,d*.4),(w*.65,y,-d*.4),(-w*.35,y,-d)]; A,Bq=q(y0,w0,d0),q(y1,w1,d1); [b.poly([A[i2],A[(i2+1)%4],Bq[(i2+1)%4],Bq[i2]],0,'ffffff' if y1<32 else 'f7f7f7') for i2 in range(4)]
            b.box(0,30,0,.9,2,.3,0,'e2574c')
# ---------------------------------------------------------------- 上下水道
@infra(24)
def purify(b):      # 浄水場・配水池
    with b.at(-318,24,-150):
        b.box(0,-.4,0,76,.5,62,GRASS,'93b56b'); b.box(0,0,4,68,.14,9,ASPH,'9a9ea3')
        for i in range(4): x=-24+i*13; b.box(x,0,-15,11.6,1.6,20,CONC,'e0ddd4',top=(0,'3f9fd0')); b.box(x,1.6,-15,.4,.25,20,CONC,'e8e5dc'); b.box(x,1.6,-20,11.6,.25,.5,CONC,'e8e5dc'); b.box(x,1.6,-10,11.6,.25,.5,CONC,'e8e5dc')
        b.box(-20,0,20,26,7.6,13,OFFICE,'fbfdfd',cut=[2]); b.box(-20,7.7,20,18,.15,9,SOLAR); b.cyl(16,0,20,12,12,11,36,CONC,'e9edee',topcol='cfd8dc'); b.cyl(16,7.6,20,12.12,12.12,1.4,36,0,'2f8fd0',cap=False); b.cyl(16,11,20,12.3,1,2.4,36,0,'5fb3e0'); [b.beam((27.6+i*.0,1+i*1.1,18+i*.6),(27.6,1+i*1.1,18.8+i*.6),.6,.1,0,'9aa3a8') for i in range(9)]
        b.cyl(31,0,-16,4.4,4.4,16,20,CONC,'eef1f1'); b.cyl(31,16,-16,4.8,.4,2.4,20,0,'2f8fd0')
        for z in(-2,0): b.tube([(-30,.9,z),(20,.9,z),(24,.9,z+2),(24,.9,10)],.6,8,0,'2f8fd0')
        [b.blob(-36+i*8,1.6,29.5,1.9,1.9,1.9,'6d9c4d',i,sub=0) for i in range(10)]
def pipe_routes():
    r=[]; 
    for rd in roads: r.append([(p[0],0.6,p[1]) for p in rd['p'][::2]]+[(rd['p'][-1][0],.6,rd['p'][-1][1])])
    return r
@infra(None)
def pipes(b):       # 地下の上下水道ネットワーク（地下ビューで表示）
    for k,rd in enumerate(roads):
        P=np.array(rd['p'])[::2]; R=.9 if rd['kind']!='local' else .6
        if rd['id'][0]!='b': b.tube(P3(off(P,-1.6),1.0),R,6,0,'38a7ff'); b.tube(P3(off(P,1.6),-1.4),R*1.5,6,0,'ffa24a')
    a=warp(-270,-130); b.tube([(-318,20,-140),(-296,8,-136),(float(a[0]),1,float(a[1]))],1.6,8,0,'38a7ff'); w=warp(-270,75); b.tube([(float(w[0]),-1.4,float(w[1])),(-268,-1.4,100),(-262,1,112)],2.2,8,0,'ffa24a')
    for x in np.linspace(-70,60,2): pass
    b.tube([(-75,-6,-60),(-40,-9,-60),(30,-9,-60),(62,-6,-60)],1.8,8,0,'ffa24a'); b.tube([(-75,-4,-58),(-40,-7,-58),(30,-7,-58),(62,-4,-58)],1.2,8,0,'38a7ff')
@infra(None)
def temple(b):      # 地下雨水調整池（“地下神殿”）
    with b.at(-150,-40,18):
        b.box(0,-1,0,96,1,54,CONC,'8fb7c9')
        for i in range(8):
            for k in range(4): b.box(-42+i*12,0,-21+k*14,2.6,20,6,CONC,'bfe0ee'); b.box(-42+i*12,18,-21+k*14,4.6,2,8,CONC,'bfe0ee')
        b.box(0,20,0,96,1,54,0,'7fa9bb',notop=True)
        b.cyl(60,-6,0,14,14,44,24,CONC,'9fcadb',cap=False); b.cyl(60,-6,0,13,13,1,24,0,'3f9fd0'); b.tube([(48,4,0),(40,4,0)],5,12,0,'9fcadb')
@infra()
def plaza(b):       # 水の広場（噴水）
    X,Z=map(float,warp(91,-25))
    with b.at(X,GY,Z,.05):
        b.box(0,.02,0,46,.24,56,PAVE,'e3d8c5')
        for sx in(-1,1):
            for sz in(-1,1): b.box(sx*14,.2,sz*18,13,.35,14,GRASS,'86b35c'); b.cyl(sx*14,0,sz*18,.35,.25,3.4,5,0,'6d5340')
        with b.k(LEAF): [b.blob(sx*14+i*1.3,5.0+(i%2)*.4,sz*18+(i-1)*1.2,2.3,2,2.3,'6da24b',i*7+sx+50,sub=0 if i else 1) for sx in(-1,1) for sz in(-1,1) for i in range(3)]
        b.cyl(0,.2,0,11,11,.7,36,STONE,'ded9cc',topcol='ded9cc'); b.cyl(0,.92,0,10,10,.05,36,0,'57b9e0'); b.cyl(0,.9,0,4.2,4,1.3,24,STONE,'ded9cc'); b.cyl(0,2.2,0,3.6,3.6,.06,24,0,'6fcbeb'); b.cyl(0,2.2,0,1.1,.7,2,14,STONE,'e9e5da'); b.cyl(0,4.2,0,2,2.2,.4,18,STONE,'e9e5da',topcol='6fcbeb')
        for i in range(8): t=i/8*6.283+.39; b.box(14.5*math.cos(t),.26,14.5*math.sin(t),2.4,.5,.8,WOOD,'c08f5f',r=-t+math.pi/2)
        [lamp(b,s*20,z,.2,0,4.4) for s in(-1,1) for z in(-24,-8,8,24)]
@infra()
def treat(b):       # 緑丘水再生センター
    with b.at(-262,GY,122):
        b.box(0,-.4,0,97,.55,61,GRASS,'93b870'); b.box(0,.1,-2,92,.1,6,ASPH,'9da1a6')
        for i in range(3): x=-32+i*25; b.cyl(x,.1,15,11.4,11.4,2.8,36,CONC,'dedbd2',topcol='dedbd2'); b.cyl(x,2.92,15,10.4,10.4,.05,36,0,'3b9fc6'); b.cyl(x,2.9,15,1.6,1.6,1.4,14,CONC,'eceae3')
        for i in range(5): x=-41+i*10.4; b.box(x,.1,-17,9.4,2,20,CONC,'dedbd2',top=(0,'7fa3a0' if i%2 else '6f9aa6')); b.box(x,2.1,-17,.5,.3,20,0,'eceae3'); [b.box(x,2.1,-25+k*5.4,9.4,.3,.5,0,'eceae3') for k in range(4)]
        for z in(-22,-9):   # 卵形消化タンク
            S=[(0,4.4),(3,6),(8,6.9),(13,5.8),(17,3),(18.6,1.1)]; [b.cyl(20.5,.1+y0,z,r0,r1,y1-y0,22,0,'f3f6f7',cap=y1>18) for (y0,r0),(y1,r1) in zip(S,S[1:])]
        b.beam((20.5,19,-22),(20.5,19,-9),1.2,.6,0,'2f8f6a'); b.box(38,.1,-15,17,9,22,OFFICE,'fbfdfb',cut=[2],top=(GRASS,'86b35c')); b.box(38,9.3,-15,10,.15,16,SOLAR); b.cyl(41,.1,14,6.4,6.4,8,24,CORR,'e9eef0'); b.cyl(41,8.1,14,6.4,.6,2.8,24,0,'52b788')
        [b.tube([(x,1,3.6),(x,1,-6)],.7,8,0,'2f8f6a') for x in(-32,-7,18)]; [b.blob(-46+i*9.4,1.7,28.8,1.8,1.9,1.8,'6d9c4d',i,sub=0) for i in range(11)]
@infra(None)
def skimmer(b): b.beam((-10,3.4,0),(10,3.4,0),.7,.35,0,'f2c230'); b.beam((-10,4.4,0),(10,4.4,0),.12,.12,0,'e8eef0'); b.box(0,3.3,0,1.6,1.8,1.6,0,'f3f6f7'); [b.beam((s*9.9,3.4,0),(s*9.9,2.8,0),.7,.7,0,'39434a') for s in(-1,1)]
@infra(None)
def beach(b):       # 青波ビーチ
    h=lambda x,z:float(height(x,z)); R=np.random.default_rng(6); cs=['e2574c','3a9bd6','f2b632','ffffff','58b368','f28fb0']
    D=np.array([(x,float(height(x,133+6*math.sin(x/47)))+.35,133+6*math.sin(x/47)) for x in np.arange(-196,-86,5.)]); b.strip(P3(off(D[:,[0,2]],-2.6),D[:,1]),P3(off(D[:,[0,2]],2.6),D[:,1]),WOOD,'d9b487'); 
    [b.box(p[0],p[1]-1.6,p[2]+s*2.4,.3,1.6,.3,WOOD,'8a6a48') for p in D[::2] for s in(-1,1)]
    for i in range(30):
        x=R.uniform(-190,-84); z=Y.coast(x)-6+R.uniform(0,15); y=h(x,z); c=cs[i%6]; b.cyl(x,y,z,.08,.08,2.3,5,0,'eeeeee',cap=False); 
        n=8; a=[k/n*6.283 for k in range(n+1)]; 
        for k in range(n): b.poly([(x+1.9*math.sin(a[k]),y+1.9,z+1.9*math.cos(a[k])),(x+1.9*math.sin(a[k+1]),y+1.9,z+1.9*math.cos(a[k+1])),(x,y+2.7,z)],0,c if k%2 else 'ffffff'); b.poly([(x+1.9*math.sin(a[k+1]),y+1.88,z+1.9*math.cos(a[k+1])),(x+1.9*math.sin(a[k]),y+1.88,z+1.9*math.cos(a[k])),(x,y+2.6,z)],0,'cccccc')
        b.box(x+1.6,y+.1,z+.4,.8,.18,2,0,cs[(i+3)%6])
    x,z=-150,141; y=h(x,z); b.box(x,y,z,12,.6,8,WOOD,'d9b487'); b.box(x,y+.6,z-1,9,3,5,0,'fdfaf2'); b.hip(x,y+3.6,z-1,9,5,2,WOOD,'c98f54',over=1.4); b.box(x,y+1.5,z+1.6,6,1,.1,0,'39a0a8')
    x,z=-112,152; y=h(x,z); [b.beam((x+i*1.2,y-.4,z+k*1.2),(x+i*.8,y+3,z+k*.8),.18,.18,WOOD,'ffffff') for i in(-1,1) for k in(-1,1)]; b.box(x,y+3,z,2.2,.2,2.2,WOOD,'ffffff'); b.hip(x,y+5,z,2,2,.9,0,'e2574c',over=.3,ridge=0); [b.box(x+i*.9,y+3.2,z+k*.9,.1,1.8,.1,0,'ffffff') for i in(-1,1) for k in(-1,1)]
    for i in range(18): b.blob(-190+i*6.4,.15,186+3*math.sin(i),.5,.5,.5,'f28a2e',1,0,0,0,0)
# ---------------------------------------------------------------- 地形
def terrain(b):
    u=np.concatenate([-420-np.geomspace(6,1180,26)[::-1],np.arange(-420,-80,6),np.arange(-80,81,4),np.arange(86,421,6),420+np.geomspace(6,1180,26)])
    z=np.concatenate([-420-np.geomspace(6,1300,34)[::-1],np.arange(-420,120,6),np.arange(120,240,4.5),240+np.geomspace(6,460,16)])
    U,Z=np.meshgrid(u,z); g=np.clip(1-(np.abs(U)-60)/200,0,1); X=U+rivx(np.clip(Z,-1700,260))*g*g*(3-2*g); H=height(X,Z); r,c=H.shape
    e=2.; nx=-(height(X+e,Z)-height(X-e,Z))/(2*e); nz=-(height(X,Z+e)-height(X,Z-e))/(2*e); N=np.stack([nx,np.ones_like(nx),nz],-1); N/=np.linalg.norm(N,axis=-1)[...,None]
    C=ground_color(X,Z,H,N[...,1]); idx=np.arange(r*c).reshape(r,c); q=[idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]]
    b.P=[np.stack([X,H,Z],-1).reshape(-1,3)]; b.N=[N.reshape(-1,3)]; b.C=[C.reshape(-1,3)*255]; b.U=[np.stack([(X/16),(Z/16)],-1).reshape(-1,2)]; b.L=[np.full(r*c,GRASS)]; b.K=[np.zeros(r*c,int)]
    b.F=np.concatenate([np.stack([q[0],q[1],q[2]],-1).reshape(-1,3),np.stack([q[0],q[2],q[3]],-1).reshape(-1,3)]).tolist(); b.n=r*c
def ground_color(x,z,h,ny):
    """地表色 0..1 sRGB"""
    f=Y.fbm; sm=Y.sm; m=lambda a,b,t:a*(1-t[...,None])+b*t[...,None]; c=lambda s:rgb(s)/255
    n=f(x/45,z/45,5); n2=f(x/7+9,z/7,3); col=m(c('7f9d55')*np.ones((*x.shape,3)),c('a3b46c'),sm(.3,.7,n)); col=m(col,c('8f8a5c'),.35*sm(.6,.75,n2))
    forest=sm(6.5,17,h); col=m(col,m(c('3f5d33')*np.ones((*x.shape,3)),c('5f7a43'),n2),forest*.92)
    # 田畑のパッチワーク（市街地の平地）
    flat=(np.abs(h-GY)<.25)&(z>-272)&(z<118)&(np.abs(x)<352); X,Z=x+4*np.sin(z/60),z+3*np.sin(x/70); cu=np.floor(X/19);cv=np.floor(Z/29); s=(np.sin(cu*127.1+cv*311.7)*43758.5)%1; fu=X/19-cu;fv=Z/29-cv; ridge=np.minimum(np.minimum(fu,1-fu)*19,np.minimum(fv,1-fv)*29)
    pal=np.array([c('8fae4f'),c('a9bd5e'),c('c7bd6a'),c('7c9f4a'),c('b7a473'),c('96b88a'),c('d2c06c'),c('87a85a')]); pc=pal[(s*8).astype(int)%8]; rows=.94+.09*np.sin(X*2.6)*(s>.3); pc=pc*rows[...,None]; pc=m(pc,c('9d9a63'),1-sm(.35,.9,ridge)); col=np.where((flat&(s>.12))[...,None],m(pc,col,.25*np.ones_like(x)),col)
    # 岩肌・砂浜・川原・海底
    col=m(col,m(c('8d8878')*np.ones((*x.shape,3)),c('6f6b5e'),n2),sm(.80,.66,ny)*sm(8,16,h)); shore=sm(3.75,3.1,h)*sm(-420,-300,z); sand=m(c('d9c79c')*np.ones((*x.shape,3)),c('c8b487'),n2); col=m(col,sand,shore*sm(90,125,z)); d=np.abs(x-rivx(z))-rivw(z); gravel=m(c('b3ab97')*np.ones((*x.shape,3)),c('8f8a78'),n2); col=m(col,gravel,sm(6,2.0,d)*sm(125,95,z)*sm(-1200,-900,z)); col=m(col,c('8f8f74'),sm(-.2,-4,h)*.75)
    return np.clip(col,0,1)
