"""Flame flipbook: Mantaflow gas simulation, projected to a looping 8x8 sheet (R emission, G heat, B smoke; sqrt encoded).
blender -b --factory-startup --python fx_flame.py -- <out.png> <res> <vorticity> <burn_rate> <seed> [first frame]"""
import bpy,sys,os,time,shutil,math,random
import numpy as np
AR=sys.argv[sys.argv.index('--')+1:]; out,res,vort,burn,seed=AR[:5]; FUEL=float(AR[5]) if len(AR)>5 else .6; BUOY=float(AR[6]) if len(AR)>6 else 1.1; res=int(res); vort=float(vort); burn=float(burn); seed=int(seed)
WARM=36; N=64; X=14; last=WARM+N+X
random.seed(seed); t0=time.time()
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
S=bpy.context.scene; S.render.fps=30; S.frame_start=1; S.frame_end=last
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,.93)); dom=bpy.context.object; dom.scale=(.98,.98,1.96)
bpy.ops.object.transform_apply(location=False,scale=True)
md=dom.modifiers.new('F','FLUID'); md.fluid_type='DOMAIN'; d=md.domain_settings
d.domain_type='GAS'; d.resolution_max=res; d.use_adaptive_domain=False
cache=out+'_cache'; shutil.rmtree(cache,ignore_errors=True); d.cache_directory=cache
d.cache_type='ALL'; d.cache_frame_start=1; d.cache_frame_end=last
for k,v in dict(vorticity=vort,burning_rate=burn,flame_vorticity=0.6,flame_smoke=0.6,flame_ignition=1.3,flame_max_temp=2.6,alpha=0.6,beta=BUOY,use_dissolve_smoke=True,dissolve_speed=30,time_scale=1.0,use_collision_border_top=False).items():
    try: setattr(d,k,v)
    except Exception as e: print('SET',k,e)
for i in range(13):
    a=random.uniform(0,6.28); r=random.uniform(.04,.34)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=random.uniform(.03,.075),location=(r*math.cos(a),r*math.sin(a)*.7,.07+random.uniform(0,.12)))
    f=bpy.context.object; f.scale.z=.5; fm=f.modifiers.new('F','FLUID'); fm.fluid_type='FLOW'; fs=fm.flow_settings
    fs.flow_type='FIRE'; fs.flow_behavior='INFLOW'; fs.surface_distance=1.0
    for fr in range(1,last+8,5): fs.fuel_amount=FUEL*random.choice([.15,.6,1,1.6]); fs.keyframe_insert('fuel_amount',frame=fr)
bpy.context.view_layer.objects.active=dom; dom.select_set(True)
print('BAKE',bpy.ops.fluid.bake_all(),round(time.time()-t0,1))
TW,TH=256,512
acc=[]
def up(a,h,w):
    H,Wd=a.shape; y=np.clip((np.arange(h)+.5)*H/h-.5,0,H-1); x=np.clip((np.arange(w)+.5)*Wd/w-.5,0,Wd-1)
    y0=y.astype(int); x0=x.astype(int); y1=np.minimum(y0+1,H-1); x1=np.minimum(x0+1,Wd-1); fy=(y-y0)[:,None]; fx=(x-x0)[None]
    fy=fy*fy*(3-2*fy); fx=fx*fx*(3-2*fx)
    return (a[y0][:,x0]*(1-fx)+a[y0][:,x1]*fx)*(1-fy)+(a[y1][:,x0]*(1-fx)+a[y1][:,x1]*fx)*fy
for f in range(WARM+1,last+1):
    S.frame_set(f); e=dom.evaluated_get(bpy.context.evaluated_depsgraph_get()); ds=e.modifiers[0].domain_settings
    nx,ny,nz=ds.domain_resolution
    def grid(n):
        g=getattr(ds,n); a=np.zeros(len(g),np.float32)
        if len(g): g.foreach_get(a)
        return a.reshape(nz,ny,nx) if len(g)==nx*ny*nz else np.zeros((nz,ny,nx),np.float32)
    fl=grid('flame_grid'); den=grid('density_grid')
    f_=np.clip(fl,0,1); sh=4*f_*(1-f_)*(f_>.02)+.12*f_; L=np.exp(-np.cumsum(sh*.10+den*.05,axis=1)*96.0/ny)
    I=(sh*L).sum(1)/ny; H=f_.sum(1)/ny; D=1-np.exp(-den.sum(1)*4/ny)
    acc.append([up(q,TH,TW) for q in (I,H,D)])
A=np.array(acc)
print('MAX',A.max((0,2,3)),'mean',A.mean((0,2,3)),(nx,ny,nz))
B=A[:N].copy()
for i in range(X):
    w=(i+1)/(X+1); B[i]=A[N+i]*(1-w)+A[i]*w
B[:,0]/=np.percentile(B[:,0],99.8); B[:,1]/=max(np.percentile(B[:,1],99.8),1e-4)
yy=np.linspace(0,1,TH)[:,None]; xx=np.linspace(-1,1,TW)[None]
mask=np.clip((1-np.abs(xx))/.12,0,1)*np.clip((1-yy)/.12,0,1)*np.clip(yy/.05,0,1); B*=mask
B=np.sqrt(np.clip(B,0,1))
sheet=np.zeros((TH*8,TW*8,4),np.float32); sheet[...,3]=1
for i in range(N):
    r,c=divmod(i,8); y0=(7-r)*TH; sheet[y0:y0+TH,c*TW:(c+1)*TW,:3]=np.moveaxis(B[i],0,-1)
def savepng(p,a):
    h,w,_=a.shape; im=bpy.data.images.new('o',w,h,alpha=False); im.colorspace_settings.name='Non-Color'; im.pixels.foreach_set(a.ravel()); im.filepath_raw=p; im.file_format='PNG'; im.save()
savepng(out,sheet); savepng(out.replace('.png','_prev.png'),sheet[::4,::4].copy())
shutil.rmtree(cache,ignore_errors=True)
print('DONE',round(time.time()-t0,1))
