"""青波市の都市計画（地形・道路網・区画・施設位置）。Blender とゲーム本体の両方がこの結果を使う。単位 m、Y-up、南(+Z)が海。"""
import numpy as np, math, json, sys
rng=np.random.default_rng(20)
GY=4.0                                  # 市街地の標高
sm=lambda a,b,x: (lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
# ---------- 河川 ----------
RZ=np.array([-1700,-1200,-900,-700,-520,-380,-260,-120,0,120,260]); RX=np.array([-330,-250,-150,-110,-62,-22,-30,-5,10,6,8])
from numpy.polynomial import polynomial as _p
def spline(xk,yk):
    n=len(xk); h=np.diff(xk); A=np.zeros((n,n)); r=np.zeros(n); A[0,0]=A[-1,-1]=1
    for i in range(1,n-1): A[i,i-1]=h[i-1];A[i,i]=2*(h[i-1]+h[i]);A[i,i+1]=h[i]; r[i]=6*((yk[i+1]-yk[i])/h[i]-(yk[i]-yk[i-1])/h[i-1])
    m=np.linalg.solve(A,r)
    def f(x):
        x=np.asarray(x,float); i=np.clip(np.searchsorted(xk,x)-1,0,n-2); a=xk[i+1]-x; b=x-xk[i]; H=h[i]
        return (m[i]*a**3+m[i+1]*b**3)/(6*H)+(yk[i]/H-m[i]*H/6)*a+(yk[i+1]/H-m[i+1]*H/6)*b
    return f
rivx=spline(RZ.astype(float),RX.astype(float))
def rivw(z): return np.interp(z,[-1700,-900,-700,-640,-520,-330,-240,20,60,90,118,160,230],[8,14,16,18,13,17,21,24,33,48,60,88,130])   # 水面の半幅
def rivy(z): return np.interp(z,[-1700,-1000,-720,-655,-520,-330],[60,44,20,11,6,0])        # 水面の高さ
DAMZ=-655; LAKEY=54
# ---------- ノイズ ----------
_g=rng.random((256,256))
def vn(x,z):
    xi=np.floor(x).astype(int);zi=np.floor(z).astype(int);u=x-xi;v=z-zi;u=u*u*(3-2*u);v=v*v*(3-2*v);G=lambda a,b:_g[a%256,b%256]
    return (G(xi,zi)*(1-u)+G(xi+1,zi)*u)*(1-v)+(G(xi,zi+1)*(1-u)+G(xi+1,zi+1)*u)*v
def fbm(x,z,o=5,rid=False):
    s=0;a=.5;t=0
    for i in range(o):
        n=vn(x+i*37.1,z+i*17.7); n=1-abs(2*n-1) if rid else n; s=s+a*n;t+=a;a*=.5;x=x*2.03;z=z*2.03
    return s/t
def coast(x): return 150+6*np.sin(np.asarray(x)/47)+4*np.sin(np.asarray(x)/19+1)     # 自然海岸線の z
TERR=[(-318,-150,40,34,24.),(-262,122,48,30,4.)]                                       # 造成テラス（中心,半幅,標高）
def height(x,z):
    x=np.asarray(x,float);z=np.asarray(z,float); cx=rivx(z);d=np.abs(x-cx)
    # 山地：北と東西に立ち上がる
    mN=sm(-275,-640,z); mW=sm(-330,-620,x)*sm(260,60,z); mE=sm(345,640,x)*sm(230,20,z); m=1-(1-mN)*(1-mW)*(1-mE)
    r=fbm(x/330+3,z/330+9,5,True); r2=fbm(x/90,z/90,4); hill=m*(36+230*r**2*sm(-300,-1300,z)+120*r**1.5+30*(r2-.4)+30*sm(-700,-1500,z))
    # 谷：川に沿って山を削る
    vw=np.interp(z,[-1700,-1000,-760,-660,-600,-420,-280],[60,95,105,62,70,120,260]); vy=rivy(z)+2.5
    t=sm(vw*.38,vw*1.75,d); base=np.where(z<-275,vy*(1-sm(-330,-275,z))+GY*sm(-330,-275,z),GY); H=base+hill*np.where(z<-270,t,1)*1.0
    # ダム左右岸の尾根を確保
    k=np.exp(-((z-DAMZ)/60)**2); H=np.maximum(H,k*np.clip((d-30)*.95+rivy(z),0,86)*(d<200))
    # 配水池の丘
    H=np.maximum(H,GY+24*np.exp(-(((x+330)/85)**2+((z+150)/75)**2)**1.6)); H=np.maximum(H,GY+15*np.exp(-(((x+355)/48)**2+((z-30)/42)**2)))
    # 海岸〜海底
    c=coast(x); beach=sm(-60,-110,x); s1=np.where(beach>.5,42,24); H=np.where(z>c-14,H*(1-sm(-14,s1,z-c))+(-3.2)*sm(-14,s1,z-c),H); H=H-9*sm(20,150,z-c)-6*sm(150,500,z-c)
    # 河道
    w=rivw(z); bed=rivy(z)-3.6-1.5*sm(40,160,z); bank=sm(w-7,w+6.5,d); H=np.where(d<w+7,np.minimum(H,bed*(1-bank)+np.maximum(H,rivy(z)+1.2)*bank),H)
    for (px,pz,a,b,y) in TERR:
        q=np.maximum(np.abs(x-px)/a,np.abs(z-pz)/b); H=H*sm(1.0,1.42,q)+y*(1-sm(1.0,1.42,q))
    return H
# ---------- 道路網（ゆるいうねりをかけて区画整理っぽさを崩す） ----------
def warp(x,z):
    x=np.asarray(x,float);z=np.asarray(z,float); k=sm(35,70,np.abs(x-rivx(z)))
    return x+k*7*np.sin((z+60)/75), z+6*np.sin((x-10)/90)
XS=[-270,-205,-140,-75, 62,120,190,260,325]; ZS=[-205,-130,-60,10,75]
roads=[]
def road(pts,w,kind='local',id=None,step=6):
    p=[];
    for (a,b) in zip(pts,pts[1:]):
        n=max(1,int(round(math.dist(a,b)/step)));
        for i in range(n): p.append((a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n))
    p.append(pts[-1]); X,Z=warp([q[0] for q in p],[q[1] for q in p]); roads.append(dict(id=id or f'r{len(roads)}',w=w,kind=kind,p=[[round(float(a),2),round(float(b),2)] for a,b in zip(X,Z)]))
for x in XS:
    road([(x,-205),(x,75)],18 if x==120 else 9,'avenue' if x==120 else 'local',f'x{x}')
for z in ZS:
    if z==-60: road([(-270,z),(-75,z)],12,'main','zW');road([(62,z),(325,z)],12,'main','zE')
    else: road([(-270,z),(-75,z)],8,'local',f'w{z}');road([(62,z),(325,z)],8,'local',f'e{z}')
road([(-75,-60),(-52,-60)],12,'main','bW'); road([(38,-60),(62,-60)],12,'main','bE')     # 旧橋への取り付き
# ---------- 区画 ----------
blocks=[]
for bank,cols in(('W',[-270,-205,-140,-75]),('E',[62,120,190,260,325])):
    for c in range(len(cols)-1):
        for r in range(4): blocks.append((bank,c,r,cols[c],cols[c+1],ZS[r],ZS[r+1]))
slots=[]
def slot(t,x,z,r=0,t0=0.,t1=9.,s=1.):
    X,Z=warp(x,z); e=1.5; ax,az=warp(x+e,z); a=-math.atan2(float(az-Z),float(ax-X))
    slots.append(dict(t=t,x=round(float(X),2),z=round(float(Z),2),r=round(r+a,3),a=round(t0,3),b=round(t1,3),s=round(s,2)))
HOUSES=['house_a','house_b','house_c','house_d']; OLD=['minka_a','minka_b']
MID=['apt_a','apt_b','shop_a','shop_b','office_s','clinic']; TALL=['office_a','office_b','tower_a','tower_b','apt_t']
special={('W',2,1):'park',('E',0,2):'plaza',('W',1,2):'school',('E',2,1):'hospital',('E',3,2):'stadium',('E',0,1):'cityhall',('E',1,0):'station'}
order={}
def rnd(a,b): return float(rng.uniform(a,b))
for (bank,c,r,x0,x1,z0,z1) in blocks:
    cx,cz=(x0+x1)/2,(z0+z1)/2; rw=lambda v:9 if v==120 else 5; ax,bx=x0+rw(x0)+1.5,x1-rw(x1)-1.5; az,bz=z0+7.5,z1-7.5
    sp=special.get((bank,c,r)); core=math.hypot(cx-125,(cz+25)*1.1); t=np.clip(core/330,0,1)    # 中心ほど早く高密度に
    if sp in('park','plaza'): continue
    big={'school':.30,'hospital':.45,'stadium':.62,'cityhall':.38,'station':.52}.get(sp)
    nx=max(2,int((bx-ax)//13.5)); wx=(bx-ax)/nx
    fr=[(ax+wx*(i+.5),az+7,0) for i in range(nx)]+[(ax+wx*(i+.5),bz-7,math.pi) for i in range(nx)]
    if bz-az>50: fr+=[(ax+7,cz,math.pi/2),(bx-7,cz,-math.pi/2)]
    core_t=.20+.62*t+rnd(-.05,.05); dens=core<118 and not big; mid=118<=core<205 and not big and rng.random()<.8
    for i,(x,z,a) in enumerate(fr):
        old=rng.random()<(.30 if bank=='W' else .16); t0=0. if old else max(.03,.10+.55*t+rnd(-.12,.16)); t1=9.
        if big: t1=big
        elif dens: t1=core_t
        elif mid: t1=.42+.45*t+rnd(-.03,.05)*0
        if t0>=t1-.04: 
            if not old: continue
        slot(str(rng.choice(OLD)) if old else str(rng.choice(HOUSES)),x+rnd(-.8,.8),z+rnd(-.8,.8),a+math.pi,t0,t1 if t1<9 else 9,rnd(.95,1.08))
    if big: slot(sp,cx,cz,math.pi if sp in('cityhall',) else 0,big,9)
    elif dens or mid:
        k=core_t if dens else .42+.45*t; q=[(ax+(bx-ax)*u,az+(bz-az)*v) for u in(.26,.74) for v in(.26,.74)]
        for i,(x,z) in enumerate(q):
            ty=str(rng.choice(TALL if dens and rng.random()<.46 else MID)); fa=0 if z>cz else math.pi
            t2=9.
            if dens and ty in MID and core<100 and i%2==0: t2=min(.93,k+.32+rnd(0,.1)); slot(str(rng.choice(['tower_a','tower_b','office_b'])),x,z,fa,t2,9)
            slot(ty,x,z,fa,k+.012*i,t2)
# 郊外：北の山裾・西の丘のまばらな古民家
for x,z,a in[(-300,-60,1.6),(-305,-95,1.5),(-168,-226,3.1),(-120,-227,3.3),(352,-150,-1.5),(350,-20,-1.6),(-300,60,1.6),(-168,93,3.1),(-128,95,3.2),(-98,92,3.1),(150,94,3.1),(222,96,3.2)]:
    if abs(z)<230 or True: slots.append(dict(t=str(rng.choice(OLD)),x=x,z=z,r=round(a,2),a=0,b=9 if z>-225 else .55,s=1))
slots.append(dict(t='shrine',x=-350,z=32,r=1.2,a=0,b=9,s=1)); slots.append(dict(t='ferris',x=176,z=137,r=0.12,a=.72,b=9,s=1))
slots.append(dict(t='landmark',x=155,z=45,r=0.,a=.86,b=9,s=1)) if False else None
for s_ in slots: s_['y']=round(float(height(s_['x'],s_['z'])),2)
# ---------- 樹木 ----------
def clear(x,z,m=0):
    for rd in roads:
        P=np.array(rd['p']); d=np.hypot(P[:,0]-x,P[:,1]-z).min()
        if d<rd['w']/2+3.5+m: return False
    return True
trees=[]
def tree(k,x,z,s,g=0): trees.append((k,round(float(x),1),round(float(height(x,z)),1),round(float(z),1),round(float(s),2),round(float(rng.uniform(0,6.28)),2),g))
n=0
while n<3300:       # 山林
    x=rng.uniform(-980,980);z=-rng.uniform(-60,1250)
    if rng.random()<sm(600,1300,math.hypot(x,z+100))*.75: continue
    h=float(height(x,z)); w=float(rivw(z)); d=abs(x-float(rivx(z)))
    if h<8 or d<w+17 or (z<DAMZ+4 and h<LAKEY+3 and d<220) or (abs(z-DAMZ)<26 and d<95): continue
    if h<14 and -332<x<345 and z>-275: continue
    if any(abs(x-a)<c+11 and abs(z-b)<e+11 for a,b,c,e,_ in TERR) or math.hypot(x+350,z-32)<14 or (abs(z+252)<24): continue
    if fbm(x/60+5,z/60+2,3)<.30: continue
    con=fbm(x/140+50,z/140+8,3)>.52; tree('grove_c' if con else 'grove_b',x,z,rng.uniform(.9,1.35)*(1+.35*sm(300,900,math.hypot(x,z)))); n+=1
for _ in range(330):   # 里の木立（開発が進むと減る g=1）
    x=rng.uniform(-330,340);z=rng.uniform(-262,140); d=abs(x-float(rivx(z)))
    if d<float(rivw(z))+20 or not clear(x,z) or float(height(x,z))<3.8: continue
    if any(math.hypot(s['x']-x,s['z']-z)<13 for s in slots if s['a']==0): continue
    if (abs(x+262)<78 and abs(z-122)<48) or (abs(x+318)<56 and abs(z+150)<50): continue   # 水処理施設・浄水場の敷地
    tree('broad_a' if rng.random()<.5 else 'broad_b',x,z,rng.uniform(.7,1.1),1)
for rd in roads:      # 街路樹（道路整備後 g=2）
    if rd['kind'] in('avenue','main') and rd['id'][0]!='b':
        P=np.array(rd['p'])
        for i in range(1,len(P)-1,2):
            t=P[i+1]-P[i-1]; t/=np.linalg.norm(t); nn=np.array([-t[1],t[0]])
            for s in(-1,1):
                q=P[i]+nn*s*(rd['w']/2+2.1)
                if min(abs(q[1]-warp(q[0],zz)[1]) for zz in ZS)>10 or rd['kind']=='main' and min(abs(q[0]-xx) for xx in XS)>14: tree('street',q[0],q[1],rng.uniform(.8,1.),2)
for sgn in(-1,1):      # 堤防の桜（河川整備後 g=3）
    for z in np.arange(-232,20,13.):
        if abs(z+60)<14 : continue
        tree('cherry',float(rivx(z))+sgn*(float(rivw(z))+17.5),z,rng.uniform(.8,1.05),3)
if __name__=='__main__':
    KT=['conifer','broad_a','broad_b','street','cherry','grove_c','grove_b']
    json.dump(dict(gy=GY,roads=roads,slots=slots,trees=[[KT.index(t[0]),*t[1:]] for t in trees],
        river=[[float(z),round(float(rivx(z)),2),round(float(rivw(z)),2),round(float(rivy(z)),2)] for z in range(-1200,261,20)],dam=[DAMZ,LAKEY]),open(sys.argv[1],'w'),separators=(',',':'))
    from collections import Counter; print(Counter(s['t'] for s in slots)); print(len(slots),'slots',len(trees),'trees',len(roads),'roads')
