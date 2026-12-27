"""Tileable noise. T_FR_NoiseVol: 128^3 as 16x8 slices (R soft fbm, G billow, B fine). T_FR_Detail: 1K tile (RG plaster normal, B height). T_FR_Grime: 1K tile (R drips, G scratches, B blotches).
blender -b --factory-startup --python fx_noise.py -- <outdir>"""
import bpy,sys,time
import numpy as np
out=sys.argv[sys.argv.index('--')+1]; R=np.random.default_rng(7); t0=time.time()
def save(n,a):
    h,w=a.shape[:2]; b=np.ones((h,w,4),np.float32); b[...,:3]=np.clip(a,0,1)[::-1]
    im=bpy.data.images.new(n,w,h,alpha=False); im.colorspace_settings.name='Non-Color'; im.pixels.foreach_set(b.ravel()); im.filepath_raw=out+'/'+n+'.png'; im.file_format='PNG'; im.save()
def norm(a,k=2.6): a=(a-a.mean())/a.std(); return np.clip(a/(2*k)+.5,0,1)
def spec(shape,p,lo=1,hi=1e9,an=None):
    f=[np.fft.fftfreq(n)*n for n in shape]; an=an or [1]*len(shape)
    k=np.sqrt(sum((np.expand_dims(q,tuple(j for j in range(len(shape)) if j!=i))*an[i])**2 for i,q in enumerate(f)))
    amp=np.where((k>=lo)&(k<=hi),np.maximum(k,1e-6)**-p,0)
    return norm(np.fft.ifftn(np.fft.fftn(R.standard_normal(shape))*amp).real).astype(np.float32)
n=128
def worley(c):
    P=R.random((c,c,c,3)); g=(np.arange(n)+.5)/n*c; z,y,x=np.meshgrid(g,g,g,indexing='ij'); i=[q.astype(int) for q in (z,y,x)]; best=np.full((n,n,n),9.,np.float32)
    for a in(-1,0,1):
        for b in(-1,0,1):
            for d in(-1,0,1):
                q=P[(i[0]+a)%c,(i[1]+b)%c,(i[2]+d)%c]; best=np.minimum(best,(i[0]+a+q[...,0]-z)**2+(i[1]+b+q[...,1]-y)**2+(i[2]+d+q[...,2]-x)**2)
    return 1-np.clip(np.sqrt(best),0,1)
V=np.stack([spec((n,n,n),2.6,1,40),norm(worley(4)*.6+worley(9)*.28+worley(18)*.14),spec((n,n,n),1.7,5,60)],-1)
atlas=np.zeros((8*n,16*n,3),np.float32)
for s in range(n): r,c=divmod(s,16); atlas[r*n:(r+1)*n,c*n:(c+1)*n]=V[s]
save('T_FR_NoiseVol',atlas); print('vol',time.time()-t0)
m=1024
stip=spec((m,m),.9,30,200); wave=spec((m,m),2.4,1,14); crack=np.abs(spec((m,m),2.0,2,120)-.5); cr=np.exp(-(crack/.004)**2)*(spec((m,m),2.6,1,8)>.62)
h=stip*.35+wave*.35-cr*.55
gx=(np.roll(h,-1,1)-np.roll(h,1,1))*3.2; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*3.2; l=np.sqrt(gx*gx+gy*gy+1)
save('T_FR_Detail',np.stack([-gx/l*.5+.5,-gy/l*.5+.5,norm(h)],-1))
drip=spec((m,m),1.7,1,220,[9,1]); sc=np.zeros((m,m),np.float32)
for _ in range(420):
    x,y=R.random(2)*m; a=R.normal(0,.5)+(R.random()<.3)*1.57; L=int(R.exponential(70))+10; t=np.arange(L); c=R.normal(0,.004)
    xs=(x+np.cos(a+c*t)*t).astype(int)%m; ys=(y+np.sin(a+c*t)*t).astype(int)%m; sc[ys,xs]=np.maximum(sc[ys,xs],R.uniform(.25,1)*np.sin(np.pi*(t+1)/(L+1)))
save('T_FR_Grime',np.stack([drip,sc,spec((m,m),2.1,1,90)],-1)); print('DONE',time.time()-t0)
