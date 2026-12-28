"""全モデル → AO焼き込み → assets/world.bin + .json / ground.png / .blend"""
import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *; import buildings,infra,layout; from PIL import Image
only=set(sys.argv[2:]); OUT=sys.argv[1]; scene_reset(); pk=Pack(); t0=time.time(); tot=0
NOAO={'road_old','road_new','pipes','temple','rotor','rotor_h','skimmer','trolley','ferris_wheel','drone','crane_mast','crane_jib','cone'}
for src,base in((buildings.A,None),(infra.I,infra.BASE)):
    for name,f in src.items():
        if only and name not in only: continue
        b=B(name); f(b); t=time.time()
        if name not in NOAO: g=0 if base is None else base[name]; bake_ao(b,ground=g is not None,gy=g or 0,dist=5 if name in('person','worker','car_a','car_b') else 11,samples=28 if len(b.F)>4000 else 40)
        v,n=pk.add(b); tot+=n; print(f'{name:14s} tri {n:6d} vtx {v:6d} {time.time()-t:.1f}s',flush=True)
if not only or 'terrain' in only:
    b=B('terrain'); infra.terrain(b); bake_ao(b,ground=False,dist=60,samples=32); v,n=pk.add(b); print('terrain',n,v); tot+=n
    S=4096; ex=(-620,620,-760,480); X,Z=np.meshgrid(np.linspace(ex[0],ex[1],S),np.linspace(ex[2],ex[3],S)); H=layout.height(X,Z); gy,gx=np.gradient(H,(ex[1]-ex[0])/S); C=infra.ground_color(X,Z,H,1/np.sqrt(1+gx*gx+gy*gy))
    T=np.zeros((S,S)); 
    for k,x,y,z,s,r,g in [(t[0],*t[1:]) for t in layout.trees]:   # 森の足元を暗く
        if g: continue
        i,j=int((z-ex[2])/(ex[3]-ex[2])*S),int((x-ex[0])/(ex[1]-ex[0])*S); w=18
        if w<i<S-w and w<j<S-w: yy,xx=np.mgrid[-w:w+1,-w:w+1]; T[i-w:i+w+1,j-w:j+w+1]+=np.exp(-(xx*xx+yy*yy)/104)
    C*= (1-.42*np.clip(T,0,1))[...,None]; Image.fromarray((np.clip(C,0,1)*255).astype(np.uint8)).save(OUT+'/ground.png')
pk.save(OUT+'/world'); print('total tris',tot,'bytes',len(pk.buf),'gz',len(gzip.compress(bytes(pk.buf),6)),f'{time.time()-t0:.0f}s')
