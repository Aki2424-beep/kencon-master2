"""建物・樹木・乗り物・小物（すべて正面 = +Z、原点 = 地面中央）"""
from lib import *
A={}
def asset(f): A[f.__name__]=f; return f
def pad(b,w,d,layer=CONC,col='c9c8c2',h=.12): b.box(0,0,0,w,h,d,layer,col,sides='nsew')
def hedge(b,x,z,l,ax='x',h=1.1): b.box(x,.1,z,l if ax=='x' else .8,h,.8 if ax=='x' else l,GRASS,'5d8a45')
def ac(b,x,y,z,n=1,s=1.):
    for i in range(n): b.box(x+i*2.2*s,y,z,1.7*s,1.3*s,1.2*s,CORR,'cfd4d6'); b.cyl(x+i*2.2*s,y+1.3*s,z,.5*s,.5*s,.12,8,0,'5b6165')
def bush(b,x,z,s=1,seed=0,y=.1,col='6b9a4e'): b.blob(x,y+.5*s,z,.9*s,.75*s,.9*s,col,seed,sub=0)
def parapet(b,w,d,y,h=1.0,t=.35,col='e6e3dc',layer=0,x=0,z=0):
    for sx in(-1,1): b.box(x+sx*(w/2-t/2),y,z,t,h,d,layer,col)
    for sz in(-1,1): b.box(x,y,z+sz*(d/2-t/2),w-2*t,h,t,layer,col)
def cars(b,x,z,n,dx=2.9,r=0,seed=1):
    R=np.random.default_rng(seed); cs=['f2f4f5','2b2f36','b5bcc2','b23b35','2f5f9e','d8dadb']
    for i in range(n):
        if R.random()<.25: continue
        with b.at(x+i*dx,.13,z,r): c=cs[R.integers(len(cs))]; b.box(0,.3,0,1.75,.65,4.1,0,c); b.box(0,.95,-.2,1.5,.5,2.1,0,'27313b',top=(0,c))
# ---- 住宅 ----
def _house(b,wall,roof,kind,seed):
    pad(b,12.5,13.4,SOIL,'b8b59f'); 
    with b.k(TINT): b.box(0,.1,-1.6,8.8,5.5,7.4,HOUSE,wall,cut=[1.6])
    with b.k(TINT): b.box(2.4,.1,2.7,3.9,2.9,1.6,0,wall)
    if kind=='gable': b.gable(0,5.6,-1.6,8.8,7.4,2.5,KAWARA,roof,wall=(0,wall))
    elif kind=='hip': b.hip(0,5.6,-1.6,8.8,7.4,2.6,KAWARA,roof)
    elif kind=='flat': b.box(0,5.6,-1.6,9.2,.5,7.8,0,'e8e8e6',top=(CONC,'b9bbbb')); b.box(0,5.6,-1.6,8.6,.55,7.2,CONC,'aeb1b2'); [b.box(-2+i*2.3,6.1,-2.2,2.1,.1,3.6,SOLAR) for i in range(3)]
    else: b.gable(0,5.6,-1.6,8.8,7.4,2.2,CORR,roof,wall=(0,wall),axis='z')
    b.gable(2.4,3.0,2.7,3.9,1.6,.9,KAWARA if kind!='flat' else CORR,roof,over=.35)
    b.box(2.4,.15,3.56,1.2,2.1,.08,WOOD,'8a5a38'); b.box(-2.2,.1,2.5,3.6,.35,1.2,WOOD,'c9a37a')
    if seed%2: b.box(-3,.13,4.3,2.6,.02,4.8,CONC,'d5d3cc'); cars(b,-3,4.4,1,seed=seed)
    else: b.box(-3.4,.1,4.6,3.6,.1,3.8,GRASS,'86a95e'); bush(b,-4.6,5.4,1.2,seed); bush(b,-2.6,5.6,.9,seed+1,col='7aa35a')
    b.box(-5.9,.1,.4,.25,1.2,12.2,CONC,'d9d5cb'); b.box(5.9,.1,.4,.25,1.2,12.2,CONC,'d9d5cb'); hedge(b,3.8,6.2,3.4)
@asset
def house_a(b): _house(b,'ffffff','566070','gable',1)
@asset
def house_b(b): _house(b,'fbf3e4','8a4f3c','hip',2)
@asset
def house_c(b): _house(b,'f3f5f6','6b7278','flat',3)
@asset
def house_d(b): _house(b,'f6ead8','3f5a78','x',4)
@asset
def minka_a(b):   # 古民家
    pad(b,15,14.5,SOIL,'b19f7e',.08); b.box(0,.1,-1.5,11,3.1,7.2,WOOD,'a98a66',cut=[1]); b.box(0,.2,2.15,9.6,2.5,.12,0,'e9e2cf'); 
    for i in range(6): b.box(-4.8+i*1.92,.2,2.25,.16,2.6,.12,WOOD,'6b4a30')
    b.box(0,.1,2.9,10,.42,1.3,WOOD,'b18f66'); b.hip(0,3.2,-1.5,11,7.2,3.7,KAWARA,'4c525c',over=1.2,ridge=3.2); b.box(0,6.7,-1.5,6.8,.5,.6,0,'3b4048')
    b.box(5.2,.1,4.4,3.6,2.3,3,WOOD,'8f7350'); b.gable(5.2,2.4,4.4,3.6,3,1.1,KAWARA,'565d66',over=.4); bush(b,-5.6,4.6,1.4,3); bush(b,-6,2,1,4)
@asset
def minka_b(b):
    pad(b,14,14.5,SOIL,'ab9a7a',.08); b.box(0,.1,-1.5,9,3,6.4,0,'efe6d2',cut=[1]); b.box(0,.1,1.78,9.1,1.1,.1,WOOD,'6f5038'); b.gable(0,3.1,-1.5,9,6.4,2.9,KAWARA,'5a6470',over=1.1,wall=(0,'efe6d2'))
    b.box(-1.5,.2,1.85,2.4,2,.1,0,'5a4a3c'); b.box(2.4,.9,1.85,2.6,1.4,.1,0,'c9d3d6'); b.box(-5,.05,4.2,3.4,.18,4.6,SOIL,'7d6a4c'); [b.box(-6.2+i*.8,.2,4.2,.35,.45,4.2,GRASS,'6d9a47') for i in range(4)]
    b.gable(4.6,2.3,3.2,3.2,4,1,CORR,'8d7a68',over=.3); b.box(4.6,.1,3.2,3.2,2.2,4,WOOD,'8c6f4d')
# ---- 中層 ----
def roofkit(b,w,d,y,seed=0,tank=True):
    b.box(-w*.22,y,-d*.18,w*.28,2.8,d*.34,CONC,'dcd9d1'); ac(b,w*.08,y,-d*.2,2); 
    if tank: b.cyl(w*.3,y+.8,d*.18,1.3,1.3,2.2,10,0,'e9e6da'); [b.box(w*.3+i,y,d*.18+j,.2,.8,.2,0,'777d80') for i in(-.9,.9) for j in(-.9,.9)]
@asset
def apt_a(b):
    pad(b,25,24,PAVE,'c4bfb4'); b.box(0,.1,-3,21,18,11.5,APT,'fffaf0',cut=[3],top=(CONC,'cfccc4')); b.box(9,.1,-9.6,5,20,3,0,'e2d8c5'); parapet(b,21,11.5,18.1,.9,x=0,z=-3)
    with b.at(0,0,-3): roofkit(b,21,11.5,18.1)
    b.box(-6,.1,3.6,5,3,1.6,0,'8a6f58',top=(0,'efe9dd')); cars(b,-9,8.2,7,seed=3); [bush(b,-10+i*2.5,4.6,1.1,i) for i in range(3,9)]
@asset
def apt_b(b):
    pad(b,25,24,PAVE,'bdb8ae'); b.box(-2.5,.1,-3,17.5,24,11,APT,'f3f4f5',cut=[3],top=(CONC,'c9c9c5')); b.box(8,.1,-3,3.5,26,8,0,'8d6b55',cut=[3]); parapet(b,17.5,11,24.1,1,x=-2.5,z=-3); 
    with b.at(-2.5,0,-3): roofkit(b,17.5,11,24.1)
    cars(b,-9,8.2,7,seed=5); [bush(b,-10+i*2.6,4.3,1.,i) for i in range(8)]
@asset
def apt_t(b):   # タワーマンション
    pad(b,26,26,PAVE,'c9c5bb'); b.box(0,.1,0,22,4.2,22,SHOP,'ffffff',top=(GRASS,'8fb06c')); 
    for x,z in((-5,-5),(5,5)): b.box(x,4.3,z,13,60,13,APT,'fbf7ef',cut=[4])
    b.box(0,4.3,0,9,63,9,GLASS,'dfe9ee'); [b.box(x,64.3,z,13.6,.6,13.6,0,'ffffff',top=(CONC,'c5c8c9')) for x,z in((-5,-5),(5,5))]; b.box(-5,64.9,-5,6,3,6,CORR,'c3c9cc'); b.cyl(5,64.9,5,5,5,.3,20,0,'5a6a62',topcol='7d8f86')
    with b.k(LED): b.box(0,67.3,0,.5,.6,.5,0,'ff4438')
    [bush(b,-10+i*4,11.8,1.2,i) for i in range(6)]
@asset
def shop_a(b):
    pad(b,25,24,PAVE,'cbb9a4'); b.box(-6,.1,-3,11,4.2,14,SHOP,'ffffff'); b.box(-6,4.3,-3,11,6.8,14,OFFICE,'fdeee0',cut=[2]); parapet(b,11,14,11.1,.8,x=-6,z=-3); ac(b,-9,11.1,-5,3)
    b.box(6,.1,-3,12,4.2,14,SHOP,'ffffff',top=(CORR,'c96f4a')); b.box(6,4.3,4.1,10,2.4,.4,0,'f7f2e6'); b.box(6,4.6,4.35,6.5,1.5,.1,0,'d04a3a'); b.gable(6,4.3,-3,12,13,2.6,CORR,'b95f43',over=.3,axis='z')
    b.box(.2,4,3.6,.5,6.5,1.4,0,'2f77bd'); 
    for i in range(4): b.cyl(-9+i*5.5,.1,7.8,.08,.08,2.2,5,0,'dddddd'); b.cyl(-9+i*5.5,2.1,7.8,1.5,.1,.7,8,0,['e15a47','f2c14b','4f9bd1','6fb56c'][i]); b.cyl(-9+i*5.5,.1,7.8,.6,.6,.8,8,0,'f3efe6')
@asset
def shop_b(b):
    pad(b,25,24,PAVE,'c8c0b4'); b.box(0,.1,-3,22,4.4,14,SHOP,'ffffff'); b.box(0,4.5,-3,22,10.2,14,OFFICE,'e8eef2',cut=[2]); b.box(-9.3,.1,3.9,3.2,19,1.6,0,'d8604a'); b.box(3,10.5,4.1,12,3,.35,0,'fbd34e'); parapet(b,22,14,14.7,.9,z=-3); ac(b,-2,14.7,-6,4); b.box(4,14.7,-2,5,2.5,5,CONC,'d9d7d0'); cars(b,-8,8.4,6,seed=8)
@asset
def office_s(b):
    pad(b,25,24,PAVE,'b9bcbd'); b.box(0,.1,-2,17,4,14,SHOP,'ffffff'); b.box(0,4.1,-2,17,20.4,14,OFFICE,'e6e9ea',cut=[3]); b.box(9,.1,-2,2.4,27,9,GLASS,'cfe0e8'); parapet(b,17,14,24.5,1.1,z=-2); ac(b,-5,24.5,-5,3); b.box(3,24.5,0,6,2.6,5,CORR,'c5cbce'); [bush(b,-10+i*2.8,8.6,1.1,i) for i in range(8)]
@asset
def clinic(b):
    pad(b,25,24,PAVE,'d2cfc6'); b.box(0,.1,-3,20,10.2,12,OFFICE,'ffffff',cut=[2]); b.box(0,.1,4,8,3.4,3,GLASS,'e3f1f4',top=(0,'ffffff')); parapet(b,20,12,10.3,.9,z=-3); 
    for w,h in((3.2,1),(1,3.2)): b.box(0,8.4-h/2+.6,3.1,w,h,.25,0,'2e9e63')
    b.box(-4,10.3,-3,4,2,4,CONC,'dedbd2'); b.box(4,10.35,-3,7,.12,6,SOLAR); cars(b,-9,8.6,7,seed=12)
# ---- 高層 ----
@asset
def office_a(b):
    pad(b,26,26,PAVE,'bfc3c6'); b.box(0,.1,0,21,5,21,GLASS,'ffffff',top=(CONC,'d5d5d2')); b.box(0,5.1,-1,18,50.4,17,GLASS,'e8f3fa',cut=[4]); 
    for x in(-9,9): b.box(x,.1,-1,1.1,57.5,17.4,0,'eef1f3')
    parapet(b,18,17,55.5,1.6,z=-1,col='eef1f3'); ac(b,-5,55.5,-4,4,1.2); b.box(2,55.5,2,7,3.4,6,CORR,'bfc6ca'); [bush(b,-11+i*3.1,11.6,1.1,i) for i in range(8)]
    with b.k(LED): b.box(8.9,57.6,7,.5,.5,.5,0,'ff4438')
@asset
def office_b(b):
    pad(b,26,26,PAVE,'c7c3ba'); b.box(0,.1,0,22,4.4,20,SHOP,'ffffff'); b.box(-3,4.5,-1,15,40.8,17,OFFICE,'f3ece0',cut=[4]); b.box(8,4.5,-1,7,47.6,14,GLASS,'dcebf2',cut=[4]); parapet(b,15,17,45.3,1.3,x=-3,z=-1); parapet(b,7,14,52.1,1.3,x=8,z=-1,col='dfe6ea'); b.box(-4,45.3,-2,6,3,7,CONC,'d7d3ca'); ac(b,-9,45.3,4,3); cars(b,-9,11.2,3,seed=4)
@asset
def tower_a(b):   # 逓減する高層ビル
    pad(b,27,27,PAVE,'c3c7ca'); b.box(0,.1,0,23,5.4,23,GLASS,'f4fbff',top=(GRASS,'8bb06a')); y=5.5
    for w,h in((18.5,43.2),(16,28.8),(12.5,14.4)): b.box(0,y,0,w,h,w,GLASS,'dbeaf4',cut=[3],top=(CONC,'d8dadb')); parapet(b,w,w,y+h,1,.4,col='f4f6f7'); y+=h
    for x in(-1,1):
        for z in(-1,1): b.box(x*9.3,5.5,z*9.3,.9,45,.9,0,'f7f8f8')
    b.box(0,y,0,7,4,7,CORR,'cfd6da'); b.cyl(0,y+4,0,.5,.1,17,8,0,'e4e8ea')
    with b.k(LED): b.box(0,y+20.5,0,.7,.8,.7,0,'ff4438')
    [bush(b,-11+i*3.2,12.2,1.2,i) for i in range(8)]
@asset
def tower_b(b):   # 楕円柱のガラスタワー
    pad(b,27,27,PAVE,'cac7bf'); n=60; a=[i/n*2*math.pi for i in range(n+1)]; W,H=TILE[GLASS]; f=lambda t,s:(11.5*s*math.sin(t),8.5*s*math.cos(t)); ys=[.1,4,38,72]; ss=[1,1,1.04,.93]
    for (y0,y1,s0,s1) in zip(ys,ys[1:],ss,ss[1:]):
        for i in range(n):
            p=[f(a[i],s0),f(a[i+1],s0),f(a[i+1],s1),f(a[i],s1)]; nn=[(math.sin(t)/11.5*10,0,math.cos(t)/8.5*10) for t in(a[i],a[i+1],a[i+1],a[i])]
            b.poly([(p[0][0],y0,p[0][1]),(p[1][0],y0,p[1][1]),(p[2][0],y1,p[2][1]),(p[3][0],y1,p[3][1])],GLASS,'e3eef3',uv=[(i*5/n,y0/H),((i+1)*5/n,y0/H),((i+1)*5/n,y1/H),(i*5/n,y1/H)],nor=nn)
    b.poly([(f(t,.93)[0],72,f(t,.93)[1]) for t in a[:-1]],CONC,'dfe2e2'); b.cyl(0,72,0,4.5,4.2,5,16,CORR,'d5dbde'); b.box(0,.1,9.4,12,.5,6,PAVE,'e6e2d8'); b.box(0,4,10.5,11,.35,5,0,'ffffff')
    with b.k(LED): b.box(0,77,0,.6,.6,.6,0,'ff4438')
    [b.blob(x,1.8,z,1.5,1.6,1.5,'6f9f51',i,sub=0) for i,(x,z) in enumerate([(-11,10),(11,10),(-11,-10),(11,-10)])]
# ---- ランドマーク ----
@asset
def school(b):
    pad(b,52,54,SOIL,'c9b48c'); b.box(-4,.1,-16,40,13.6,10,OFFICE,'fff6e6',cut=[2]); b.box(-19,.1,-3,10,10.2,16,OFFICE,'fff6e6',cut=[2]); b.box(-4,.1,-10.6,7,17,2.4,0,'f4c96b'); b.cyl(-4,13.4,-9.3,1.7,1.7,.2,16,0,'ffffff'); 
    with b.at(-4,13.7,-9.2,m=rx(math.pi/2)): b.cyl(0,0,0,1.8,1.8,.25,20,0,'ffffff'); 
    b.box(-4,14.6,-9.0,.2,1.1,.1,0,'2b2f36'); b.box(-3.6,13.7,-9.0,.9,.2,.1,0,'2b2f36')
    parapet(b,40,10,13.7,.8,x=-4,z=-16); b.box(17,.1,-6,14,8,20,CORR,'e9ecec'); b.cyl(0,0,0,0,0,.1,4) if 0 else None
    n=10   # 体育館のかまぼこ屋根
    for i in range(n):
        t0,t1=math.pi*i/n,math.pi*(i+1)/n; P=lambda t:(17-7.3*math.cos(t),8.1+2.6*math.sin(t)); p,q=P(t0),P(t1); b.poly([(p[0],p[1],4.4),(q[0],q[1],4.4),(q[0],q[1],-16.4),(p[0],p[1],-16.4)][::-1],CORR,'4e8fb8')
        b.poly([(17,8.1,4.1),(q[0],q[1],4.1),(p[0],p[1],4.1)],0,'e9ecec')
    # 校庭のトラック・プール
    b.box(-3,.14,14,34,.04,20,SOIL,'d8bd8c'); 
    for r in(8.6,7.4):
        a=[i/28*2*math.pi for i in range(29)]
        for i in range(28): p=lambda t,k:(-3+(r+k)*1.55*math.cos(t),.24,14+(r+k)*math.sin(t)); b.poly([p(a[i],.12),p(a[i],-.12),p(a[i+1],-.12),p(a[i+1],.12)],0,'ffffff')
    b.box(20,.1,16,9,.7,18,CONC,'dfe5e8',top=(0,'4bb6dc')); [b.box(-24.5,.1,2+i*4,1,.1,1,GRASS,'7da15a') for i in range(3)]; [b.blob(-24,3.6,4+i*6,2.2,2.6,2.2,'6f9b4f' if i%2 else 'f3b7c6',i) for i in range(4)]; [b.cyl(-24,.1,4+i*6,.25,.2,2.6,5,0,'7a5b41') for i in range(4)]
@asset
def hospital(b):
    pad(b,54,54,PAVE,'d3d5d3'); b.box(0,.1,-6,40,10.2,24,OFFICE,'ffffff',cut=[2],top=(GRASS,'9dbb7f')); b.box(-4,10.3,-9,26,27.2,13,OFFICE,'fafdff',cut=[2]); b.box(12,10.3,-8,6,30,8,GLASS,'dff1f5'); parapet(b,26,13,37.5,1,x=-4,z=-9); b.cyl(-6,37.6,-9,5.6,5.6,.5,24,0,'4c6b63',topcol='567a6f')
    b.box(-6.9,38.12,-9,.5,.05,4,0,'ffffff');b.box(-5.1,38.12,-9,.5,.05,4,0,'ffffff');b.box(-6,38.12,-9,1.8,.05,.5,0,'ffffff')
    for w,h in((4,1.3),(1.3,4)): b.box(5,32-h/2,-2.4,w,h,.3,0,'d9483b')
    b.box(0,.1,8.5,14,4,6,GLASS,'e8f6f8',top=(0,'ffffff')); b.box(0,4.4,13,16,.5,6,0,'ffffff'); [b.box(x,.1,15.2,.5,4.3,.5,0,'dfe3e4') for x in(-7,7)]; cars(b,-22,21,8,seed=21); cars(b,3,21,7,seed=22); [b.blob(-23+i*5,1.9,24.6,1.5,1.7,1.5,'6b9a4e',i,sub=0) for i in range(10)]
@asset
def cityhall(b):
    pad(b,50,54,PAVE,'d6cfc2'); b.box(0,.1,6,40,13.6,16,OFFICE,'f7efe0',cut=[2]); b.box(0,.1,4,13,37.4,13,OFFICE,'fbf5ea',cut=[2]); b.hip(0,37.5,4,13,13,5,CORR,'3f7a6b',over=.8); b.cyl(0,42,4,.2,.05,7,6,0,'dddddd'); b.box(0,.1,-4,16,14,5,GLASS,'e6f1f3',top=(CONC,'e8e2d6'))
    for i in range(7): b.box(-9+i*3,.6,-7.6,.8,9,.8,0,'fffaf0')
    b.box(0,9.6,-7.4,21,1.2,2.6,0,'f3ead9'); [b.box(0,.1,-10.2+i*.8,22-i,.2+i*.18,.9,CONC,'e5dfd3') for i in range(3)]
    for s in(-1,1): b.box(s*15,.12,-14,14,.25,12,GRASS,'7fa95c'); [b.blob(s*(10+i*4.5),2.8,-14,1.8,2.2,1.8,'6b9a4e',i) for i in range(3)]; [b.cyl(s*(10+i*4.5),.1,-14,.25,.2,2,5,0,'7a5b41') for i in range(3)]
    with b.at(0,30.5,10.7,m=rx(math.pi/2)): b.cyl(0,0,0,2.3,2.3,.25,24,0,'ffffff')
@asset
def station(b):
    pad(b,54,56,PAVE,'c9c9c6'); b.box(0,.1,-6,46,9,20,GLASS,'eaf4f8',cut=[3],top=(CONC,'dfe2e2')); n=12
    for i in range(n):   # 波形の大屋根
        x0,x1=-26+i*52/n,-26+(i+1)*52/n; f=lambda x:12.5+2.4*math.cos(x/26*math.pi*1.5); y0,y1=f(x0),f(x1)
        b.poly([(x0,y0,10),(x1,y1,10),(x1,y1,-20),(x0,y0,-20)],CORR,'f4f7f8'); b.poly([(x0,y0-.5,-20),(x1,y1-.5,-20),(x1,y1-.5,10),(x0,y0-.5,10)],WOOD,'f0cfa4'); b.poly([(x0,y0-.5,10),(x1,y1-.5,10),(x1,y1,10),(x0,y0,10)],0,'ffffff')
    for i in range(6): b.box(-22+i*8.8,.1,8,.7,12.4,.7,0,'f4f4f2')
    b.cyl(0,.1,20,9,9,.5,24,GRASS,'86ae62'); b.cyl(0,.6,20,1,.8,6,10,0,'e9e5da'); b.box(0,6.6,20,2.4,2.4,.6,0,'2c4f7c'); [b.blob(6*math.cos(t),1.6,20+6*math.sin(t),1.3,1.3,1.3,'f1a8bd' if i%2 else '76a356',i,sub=0) for i,t in enumerate(np.arange(8)/8*6.28)]
    for i in range(3):
        with b.at(-20+i*7,.13,16.5,.0): b.box(0,.4,0,2.4,2.6,8,0,['2f7ec2','e5a62e','3f9d62'][i]); b.box(0,1.4,0,2.45,.9,7.6,0,'26323c')
@asset
def stadium(b):
    pad(b,54,56,PAVE,'d0cdc5'); n=36; a=[i/n*2*math.pi for i in range(n+1)]; E=lambda t,r,y:((r+3)*math.cos(t),y,-(r)*math.sin(t))
    for i in range(n):
        t,u=a[i],a[i+1]
        b.poly([E(t,23,.1),E(u,23,.1),E(u,24,13),E(t,24,13)],CONC if i%3 else 0,'f3f3ef' if i%3 else '2f7ec2'); b.poly([E(u,22.4,12),E(t,22.4,12),E(t,14,2),E(u,14,2)],0,['3c79b8','e9eef2','3c79b8','4f8cc7'][i%4]); b.poly([E(u,14,2),E(t,14,2),E(t,14,.1),E(u,14,.1)],0,'ffffff')
        b.poly([E(t,24.6,15.5),E(u,24.6,15.5),E(u,16,17.5),E(t,16,17.5)],0,'fbfcfc'); b.poly([E(u,24.6,15.2),E(t,24.6,15.2),E(t,16,17.2),E(u,16,17.2)],0,'cdd6db')
        if i%3==0: b.beam(E(t,24.4,0),E(t,24.4,15.6),.6,.6,0,'e4e8ea')
    b.box(0,.12,0,30,.12,24,GRASS,'6cae4f'); [b.box(-12+i*6,.25,0,3,.02,20,GRASS,'82c25f') for i in range(5)]; 
    for (x,z,w,d) in((0,0,.25,20),(-13,0,.25,20),(13,0,.25,20),(0,10,26,.25),(0,-10,26,.25)): b.box(x,.3,z,w,.02,d,0,'ffffff')
@asset
def shrine(b):   # 高台の神社
    b.box(0,-1,0,18,1.2,16,STONE,'b8b3a6',top=(SOIL,'c9c0aa')); b.box(0,.2,-3,8,.9,6.5,STONE,'c9c4b8'); b.box(0,1.1,-3,6,3,4.6,WOOD,'b0683f'); b.hip(0,4.1,-3,6,4.6,3.4,KAWARA,'4a5a52',over=1.7,ridge=1.8); b.box(0,7.3,-3,4.6,.4,.5,0,'8a6a3a')
    for s in(-1,1): b.cyl(s*2.6,0,6,.32,.27,5,8,0,'d4432c'); b.box(s*4,.2,2.6,.6,1.6,.6,STONE,'c5c1b6')
    b.box(0,4.9,6,7.4,.5,.7,0,'d4432c'); b.box(0,5.4,6,8,.3,.9,0,'3a3f45'); b.box(0,3.8,6,5.8,.35,.4,0,'d4432c')
@asset
def ferris(b):   # 観覧車（輪は別メッシュ）
    b.box(0,0,0,24,.6,14,PAVE,'e0d6c6'); 
    for s in(-1,1):
        for x in(-9,9): b.beam((x,.5,s*4.4),(0,24,s*1.6),.9,.9,0,'f5f7f8')
        b.beam((-6,8.3,s*3.45),(6,8.3,s*3.45),.5,.5,0,'f5f7f8')
    b.box(0,.6,8,6,3,3,0,'ee6f5b',top=(0,'ffffff'))
@asset
def ferris_wheel(b):
    n=16; a=[i/n*2*math.pi for i in range(n+1)]; P=lambda t,r,z:(r*math.cos(t),r*math.sin(t),z)
    for s in(-1,1):
        for i in range(n): b.beam(P(a[i],20.5,s*1.3),P(a[i+1],20.5,s*1.3),.4,.4,0,'ffffff'); b.beam((0,0,s*1.3),P(a[i],20.5,s*1.3),.16,.16,0,'e8eef2')
    with b.k(LAMP):
        for i in range(n): b.beam(P(a[i],18.6,0),P(a[i+1],18.6,0),.35,.35,0,['ff6f91','ffd166','6fe3c1','6fb7ff'][i%4])
    for i in range(n): x,y,_=P(a[i],20.5,0); b.box(x,y-1.3,0,2,2.3,2,0,['e95f5c','f4b942','58b368','4a90d9'][i%4])
    with b.at(0,0,-2,m=rx(math.pi/2)): b.cyl(0,0,0,1.5,1.5,4,12,0,'f2f4f5',bottom=True)
# ---- 樹木 ----
@asset
def conifer(b):
    b.cyl(0,-.5,0,.32,.2,2.5,5,0,'6a4e39')
    with b.k(LEAF):
        R=np.random.default_rng(2)
        for i,(y,r,h) in enumerate(((1.4,2.9,4),(3.7,2.35,3.7),(6,1.7,3.4),(8.1,1.05,3.2))):
            n=8; a=[(k+R.random()*.35)/n*6.283+i for k in range(n)]; a.append(a[0]+6.283)
            for k in range(n):
                f=.8+.4*R.random(); r0=r*(.84+.3*(k%2)); r1=r*(.84+.3*((k+1)%2)); p=[(r0*math.sin(a[k]),y,r0*math.cos(a[k])),(r1*math.sin(a[k+1]),y,r1*math.cos(a[k+1])),(0,y+h,0)]; no=[(math.sin(a[k]),.55,math.cos(a[k])),(math.sin(a[k+1]),.55,math.cos(a[k+1])),(0,1,0)]
                b.poly(p,GRASS,np.array([rgb('365f3a')*.8,rgb('365f3a')*.8,rgb('5b8a4c')])*(.92+.16*R.random()),nor=no); b.poly([p[1],p[0],(0,y+.7,0)],GRASS,'25422a')
def _broad(b,col,seed,k=1.,t='6d5340',blobs=7,sub=2):
    R=np.random.default_rng(seed); b.cyl(0,-.5,0,.36*k,.22*k,3.2*k,7,0,t)
    with b.k(LEAF):
        b.blob(0,4.9*k,0,2.45*k,2.25*k,2.45*k,col,seed,sub=sub,rough=.13)
        for i in range(blobs-1): a=i/(blobs-1)*6.283+R.random(); b.blob(1.75*k*math.cos(a),(3.7+R.random()*1.5)*k,1.75*k*math.sin(a),(1.5+.5*R.random())*k,(1.3+.4*R.random())*k,(1.5+.5*R.random())*k,rgb(col)*(.9+.2*R.random()),seed+i+1,sub=1,rough=.13)
@asset
def broad_a(b): _broad(b,'5f8f45',3)
@asset
def broad_b(b): _broad(b,'7a9f4a',9,1.05)
@asset
def street(b): _broad(b,'6ca04c',14,.8,blobs=6)
@asset
def cherry(b): _broad(b,'f4b9cb',21,.9,'5b4540',blobs=8)
# ---- 乗り物 ----
def wheels(b,xs,zs,r=.34,w=.24):
    for x in xs:
        for z in zs:
            with b.at(x-w/2,r,z,m=rz(-math.pi/2)): b.cyl(0,0,0,r,r,w,8,0,'1d2024',bottom=True)
def lights(b,w,y,z0,z1):
    with b.k(LAMP): [b.box(s*w,y,z1,.32,.18,.08,0,'fff6d8') for s in(-1,1)]; [b.box(s*w,y,z0,.32,.16,.08,0,'ff3b30') for s in(-1,1)]
@asset
def car_a(b):
    with b.k(TINT): b.box(0,.3,0,1.8,.62,4.4,0,'ffffff'); b.poly([(-.72,1.42,.6),(.72,1.42,.6),(.72,1.42,-1.1),(-.72,1.42,-1.1)],0,'ffffff')
    q=[(-.82,.92,1.5),(.82,.92,1.5),(.82,.92,-1.8),(-.82,.92,-1.8)]; t=[(-.72,1.42,.6),(.72,1.42,.6),(.72,1.42,-1.1),(-.72,1.42,-1.1)]
    for i in range(4): j=(i+1)%4; b.poly([q[i],q[j],t[j],t[i]],0,'1f2a33')
    wheels(b,(-.82,.82),(-1.35,1.35)); lights(b,.62,.6,-2.22,2.22)
@asset
def car_b(b):
    with b.k(TINT): b.box(0,.3,0,1.7,.75,3.6,0,'ffffff'); b.box(0,1.05,-.25,1.6,.72,2.9,0,'26323b',top=(0,'ffffff'))
    wheels(b,(-.78,.78),(-1.1,1.1)); lights(b,.6,.66,-1.82,1.82)
@asset
def truck(b):
    with b.k(TINT): b.box(0,.6,2.9,2.3,2.1,1.9,0,'ffffff')
    b.box(0,1.5,3.0,2.34,.8,1.8,0,'22303a'); b.box(0,.55,-1,2.2,.3,6.6,0,'3a4147'); b.box(0,.85,-1.1,2.4,2.6,6.2,CORR,'eef1f2'); wheels(b,(-1.05,1.05),(-3.2,-2.1,2.6),.48,.3); lights(b,.85,.75,-4.35,3.88)
@asset
def bus(b):
    with b.k(TINT): b.box(0,.4,0,2.5,2.7,10.5,0,'ffffff')
    b.box(0,1.5,0,2.54,1.05,10.1,0,'24313b'); b.box(0,3.1,-1,1.6,.3,4,0,'dfe3e5'); wheels(b,(-1.15,1.15),(-3.2,3.4),.48,.3); lights(b,.9,.7,-5.3,5.3)
@asset
def tram(b):
    for i,z in enumerate((-10.2,0,10.2)):
        b.box(0,.45,z,2.6,1.1,9.6,0,'ffffff'); b.box(0,1.55,z,2.5,1.45,9.6,0,'1f2b36'); b.box(0,3,z,2.56,.5,9.6,0,'2f8f6a',top=(0,'f1f4f4')); b.box(0,.75,z,2.66,.35,9.4,0,'2f8f6a'); b.box(0,3.5,z,1.5,.35,5,0,'d3d9db')
        if i<2: b.box(0,.7,z+5.1,2.1,2.4,.8,CORR,'50585e')
    for s in(-1,1): b.poly([(-1.3*s,.45,s*15),(1.3*s,.45,s*15),(1.1*s,1.3,s*16.4),(-1.1*s,1.3,s*16.4)][::1],0,'ffffff'); b.poly([(-1.1*s,1.3,s*16.4),(1.1*s,1.3,s*16.4),(1.25*s,3.4,s*15),(-1.25*s,3.4,s*15)],0,'1f2b36'); [b.poly([(e*1.25*s,3.4,s*15),(e*1.3*s,.45,s*15),(e*1.1*s,1.3,s*16.4)][::e],0,'ffffff') for e in(-1,1)]
    lights(b,.7,1.1,-16.2,16.2)
def hull(b,L,W,H,col,deck='d9d2c2',bow=.35,dl=0,y0=-.6):
    n=9; S=[]
    for i in range(n+1): t=i/n; z=-L/2+L*t; w=W/2*(1 if t<1-bow else math.sqrt(max(0,1-((t-1+bow)/bow)**2))); r=H*(1+.28*max(0,(t-.6)/.4)**2); S.append((z,w,r))
    for (z0,w0,h0),(z1,w1,h1) in zip(S,S[1:]):
        for s in(-1,1): q=[(s*w0*.8,y0,z0),(s*w1*.8,y0,z1),(s*w1,h1,z1),(s*w0,h0,z0)]; b.poly(q if s<0 else q[::-1],0,col)
        b.poly([(-w0,h0-.35*(dl==0),z0),(-w1,h1-.35*(dl==0),z1),(w1,h1-.35*(dl==0),z1),(w0,h0-.35*(dl==0),z0)],dl,deck)
    z,w,h=S[0]; b.poly([(w*.8,y0,z),(-w*.8,y0,z),(-w,h,z),(w,h,z)],0,col); return S
@asset
def boat(b):   # 漁船
    hull(b,11,3.2,1.5,'f4f6f7'); b.box(0,.35,0,3.3,.25,10,0,'2f6fb0') if 0 else None; b.box(0,1.1,-1.2,1.9,2.1,2.6,0,'ffffff'); b.box(0,2.1,-1.2,1.95,.7,2.4,0,'22323e'); b.box(0,3.2,-1.4,2.3,.15,3.2,0,'3a78b8'); b.cyl(0,3.3,-1.8,.07,.05,3.2,5,0,'dddddd'); b.beam((0,3.4,-2.4),(0,4.6,-5.2),.1,.1,0,'dddddd'); b.box(0,1.15,2.4,1.4,.5,1.6,0,'f2a33a')
    with b.k(LAMP): [b.box(0,6.3-.0,-1.8,.25,.25,.25,0,'fff2c0')]
@asset
def yacht(b):
    hull(b,9,2.6,1.1,'ffffff','c89b6a',.6); b.box(0,.9,-.6,1.4,.7,3.2,0,'f3f5f6'); b.cyl(0,1,.4,.07,.05,11.5,5,0,'e7eaec')
    for x in(.03,): 
        for f in(1,-1): t=[(x,2,-.1),(x,2,-4.1),(x,11.6,.2)]; b.poly(t[::f],0,'fdfdfb'); t=[(x,1.6,4.1),(x,1.8,.7),(x,10.4,.5)]; b.poly(t[::f],0,'e9502f')
@asset
def cargo(b):  # コンテナ船
    hull(b,92,15,6.5,'c0392b','8d5a4a',.24,CORR,-1); b.box(0,-.9,-3,15.1,2.2,84,0,'2d3e50') if 0 else None; b.box(0,6,-36,13,12,8,OFFICE,'ffffff',cut=[2]); b.box(0,18,-36,15,2.4,6,0,'223240',top=(0,'ffffff')); b.box(0,18.2,-40,4,5,3,0,'c0392b')
    R=np.random.default_rng(5); cs=['c94f3d','2f6fb0','3b8f5e','e3a02f','e8eaec','6b4f8f','d9722f']
    for i in range(9):
        for k in range(5):
            for l in range(int(R.integers(2,5))): b.box(-5.2+k*2.6,6.2+l*2.6,-28+i*7,2.45,2.55,6.6,CORR,cs[R.integers(len(cs))])
@asset
def cruise(b):  # クルーズ船
    hull(b,118,17,8,'ffffff','e0c9a4',.3,WOOD,-1)
    for i,(w,l,z) in enumerate(((16,92,-7),(15.6,86,-7),(15,80,-8),(14,70,-8),(13,56,-8))): b.box(0,8+i*3,z,w,3,l,APT,'ffffff',top=(WOOD,'e6d0ab'))
    b.box(0,23,-12,8,3.4,28,GLASS,'e8f4f8',top=(0,'ffffff')); b.box(0,23,-32,5,8,8,0,'1f5c99',top=(0,'14395f')); b.box(0,11.5,37,15,2.4,8,0,'1f3140',top=(0,'ffffff')); b.box(0,23.05,14,8,.5,12,0,'ffffff',top=(0,'41b9df')); b.box(0,5,-3,17.1,.7,100,0,'1f5c99')
@asset
def drone(b):
    b.box(0,0,0,1.5,.5,1.5,0,'f4f6f7'); b.box(0,-.4,.4,.5,.4,.5,0,'1c2328')
    for x in(-1,1):
        for z in(-1,1): b.beam((0,.3,0),(x*1.7,.5,z*1.7),.16,.16,0,'2b333a'); b.cyl(x*1.7,.5,z*1.7,.12,.12,.35,6,0,'f2a33a'); b.cyl(x*1.7,.85,z*1.7,1.05,1.05,.04,10,0,'c9d6de')
    with b.k(LED): b.box(0,-.1,.8,.3,.15,.08,0,'40e0ff'); b.box(0,.5,-.7,.3,.15,.1,0,'ff5040')
@asset
def heli(b):
    b.blob(0,1.7,.6,1.3,1.35,2.5,'f4b32a',1,0,2,0,0); b.box(0,1.8,-3.6,.5,.6,5.6,0,'f4b32a'); b.box(0,2,-6.3,.18,2.2,1.1,0,'d8452e'); b.box(0,1.75,1.9,1.9,.9,1.4,0,'24323e'); [b.beam((s*1.1,.1,-1.5),(s*1.1,.1,2.4),.15,.15,0,'39434a') for s in(-1,1)]; [b.beam((s*.7,1,z),(s*1.1,.1,z),.1,.1,0,'39434a') for s in(-1,1) for z in(-.7,1.5)]; b.cyl(0,2.8,0,.15,.12,.7,6,0,'39434a')
@asset
def rotor_h(b): [b.beam((-5.4*math.cos(t),0,-5.4*math.sin(t)),(5.4*math.cos(t),0,5.4*math.sin(t)),.08,.32,0,'2f383f') for t in(0,math.pi/2)]
@asset
def excavator(b):
    [b.box(s*1.05,0,0,.6,.9,4,0,'2b3035') for s in(-1,1)]; b.box(0,.9,-.3,2.4,1.3,3.2,0,'f2b01e'); b.box(-.65,2.1,.5,1,1.5,1.6,0,'2a3640',top=(0,'f2b01e')); b.beam((.4,1.9,1),(.4,4.6,3.6),.45,.5,0,'f2b01e'); b.beam((.4,4.6,3.6),(.4,2,5.6),.35,.4,0,'f2b01e'); b.box(.4,1.1,5.5,1.1,1,1,0,'4d555b')
@asset
def crane_mast(b):   # タワークレーン（高さ 1 マス 40m）
    b.box(0,0,0,5,1,5,CONC,'d2cfc6'); w=.95
    for x in(-w,w):
        for z in(-w,w): b.beam((x,1,z),(x,40,z),.26,.26,0,'f3b21c')
    for i in range(13):
        y=1+i*3
        for s in(-1,1): b.beam((-w,y,s*w),(w,y+3,s*w),.14,.14,0,'f3b21c'); b.beam((s*w,y,w),(s*w,y+3,-w),.14,.14,0,'f3b21c')
@asset
def crane_jib(b):
    b.box(0,-.6,0,2.4,1.2,2.4,0,'d98f12'); b.box(1.7,-1.2,.4,1.4,1.9,1.6,0,'dfe8ee')
    for s in(-1,1): b.beam((s*.7,.8,-10),(s*.7,.8,34),.22,.22,0,'f3b21c')
    b.beam((0,2.3,-1),(0,2.3,33),.22,.22,0,'f3b21c')
    for i in range(16): z=-1+i*2.15; b.beam((-.7,.8,z),(0,2.3,z+1.07),.1,.1,0,'f3b21c'); b.beam((.7,.8,z+2.15),(0,2.3,z+1.07),.1,.1,0,'f3b21c')
    b.beam((0,.6,0),(0,8,0),.5,.5,0,'f3b21c'); b.beam((0,8,0),(0,2.3,22),.1,.1,0,'e8ecee'); b.beam((0,8,0),(0,.8,-9),.1,.1,0,'e8ecee'); b.box(0,-1.4,-9,2,2.4,2.4,CONC,'8d9296'); b.beam((0,.7,22),(0,-12,22),.09,.09,0,'39434a'); b.box(0,-13,22,.7,1,.7,0,'d8452e')
@asset
def person(b): 
    b.box(-.14,0,0,.2,.8,.24,0,'39424e'); b.box(.14,0,0,.2,.8,.24,0,'39424e')
    with b.k(TINT): b.box(0,.78,0,.56,.68,.34,0,'ffffff')
    b.blob(0,1.68,0,.2,.23,.2,'f1c9a5',1,0,1,0,.02); b.blob(0,1.77,-.03,.22,.18,.22,'3a2c24',1,0,0,0,.02)
@asset
def worker(b):
    b.box(-.14,0,0,.2,.8,.24,0,'2d4a6e'); b.box(.14,0,0,.2,.8,.24,0,'2d4a6e'); b.box(0,.78,0,.58,.68,.36,0,'f47b20'); b.box(0,1.05,0,.6,.12,.38,0,'f6f2b0'); b.blob(0,1.66,0,.2,.22,.2,'f1c9a5',1,0,1,0,.02); b.cyl(0,1.74,0,.3,.27,.06,10,0,'ffd31a'); b.blob(0,1.8,0,.25,.2,.27,'ffd31a',1,0,1,0,.0)
@asset
def station_ts(b):  # トータルステーション（測量機）
    for i in range(3): a=i*2.094; b.beam((1.3*math.sin(a),0,1.3*math.cos(a)),(0,2.6,0),.14,.14,0,'e0a21e')
    b.cyl(0,2.6,0,.4,.4,.2,10,0,'2b333a'); b.box(0,2.8,0,.9,1.3,.7,0,'f5c21b'); 
    with b.at(0,3.45,.2,m=rx(math.pi/2)): b.cyl(0,0,0,.26,.26,.5,10,0,'2b333a')
@asset
def cone(b): b.box(0,0,0,.9,.1,.9,0,'e2481f'); b.cyl(0,.1,0,.32,.06,1.1,8,0,'f0531f'); b.cyl(0,.5,0,.235,.17,.3,8,0,'ffffff')
@asset
def tetra(b):   # 消波ブロック
    for d in((0,1,0),(.943,-.333,0),(-.471,-.333,.816),(-.471,-.333,-.816)):
        d=np.array(d); b.tube([d*.2,d*2.1],.62,6,CONC,'cfccc3'); 
@asset
def tent(b):
    for x in(-3,3):
        for z in(-2,2): b.box(x,0,z,.14,2.4,.14,0,'dddddd')
    b.hip(0,2.4,0,6,4,1.4,0,'ffffff',over=.2); [b.box(-1.8+i*1.8,0,0,1.4,.75,.8,0,'3a78b8',top=(0,'ffffff')) for i in range(3)]

def _grove(b,cone,seed):   # 山林用の低ポリ木立
    R=np.random.default_rng(seed)
    with b.k(LEAF):
        for i in range(8):
            a=i*2.4; d=3.1*math.sqrt(i)+R.random()*1.2; x,z=d*math.cos(a),d*math.sin(a); k=.8+.5*R.random()
            if cone:
                n=6; h=10.5*k; r=2.5*k; c0,c1=rgb('2f5535')*(.85+.3*R.random()),rgb('5c8a4d')*(.85+.3*R.random())
                for (y0,r0,y1) in((.6,r,h*.72),(h*.36,r*.68,h)):
                    for j in range(n):
                        t,u=j/n*6.283+i,(j+1)/n*6.283+i; b.poly([(x+r0*math.sin(t),y0,z+r0*math.cos(t)),(x+r0*math.sin(u),y0,z+r0*math.cos(u)),(x,y1,z)],GRASS,np.array([c0,c0,c1]),nor=[(math.sin(t),.6,math.cos(t)),(math.sin(u),.6,math.cos(u)),(0,1,0)])
            else: b.blob(x,3.9*k,z,3.1*k,3.3*k,3.1*k,rgb(['55843f','6d9546','5d8b48','86a552','4c7a3e'][i%5]),seed*9+i,sub=0 if i%3 else 1,rough=.22)
@asset
def grove_c(b): _grove(b,True,5)
@asset
def grove_b(b): _grove(b,False,6)
