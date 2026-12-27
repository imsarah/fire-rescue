"""SM_FR_Door: worn, heat-damaged 4-panel apartment door, its 14 splintered break pieces, axe gash and chips.
blender -b --factory-startup --python prop_door.py -- <outdir> [tex|geo|all]
Blender axes: front faces -X, viewer's right is -Y, Z up, origin at bottom centre. Metres."""
import bpy,sys,os,time,math
import numpy as np
ARG=sys.argv[sys.argv.index('--')+1:]; OUT=ARG[0]; MODE=ARG[1] if len(ARG)>1 else 'all'; os.makedirs(OUT,exist_ok=True)
t0=time.time(); W,H,TH=.98,2.13,.045; N=2048; PPM=N/H
PANELS=[(.125,.435,1.10,1.99),(.545,.855,1.10,1.99),(.125,.435,.27,.90),(.545,.855,.27,.90)]
KN=(.915,1.00)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def inside(u,z):
    d=np.full(np.broadcast(u,z).shape,-9.)
    for a,b,c,e in PANELS: d=np.maximum(d,np.minimum(np.minimum(u-a,b-u),np.minimum(z-c,e-z)))
    return d
def profile(t): return np.interp(t,[-.001,0,.002,.004,.006,.010,.015,.020,.024,.05,.062],[0,.002,.0042,.0042,.002,-.004,-.0085,-.0105,-.011,-.011,-.0085])
# ---------- textures
def spec(R,p,lo,hi,az=1,ax=1,k=2.6,n=N):
    f=np.fft.fftfreq(n)*n; g=np.fft.rfftfreq(n)*n; q=np.sqrt((f[:,None]*az)**2+(g[None]*ax)**2)
    amp=np.where((q>=lo)&(q<=hi),np.maximum(q,1e-6)**-p,0)
    a=np.fft.irfft2(np.fft.rfft2(R.standard_normal((n,n)).astype(np.float32))*amp,s=(n,n)); a=(a-a.mean())/a.std(); return np.clip(a/(2*k)+.5,0,1).astype(np.float32)
def worley(R,c,n=N):
    P=R.random((c,c,2)).astype(np.float32); g=((np.arange(n)+.5)/n*c).astype(np.float32); y,x=np.meshgrid(g,g,indexing='ij'); iy,ix=y.astype(int),x.astype(int)
    f1=np.full((n,n),9.,np.float32); f2=f1.copy()
    for a in(-1,0,1):
        for b in(-1,0,1):
            q=P[(iy+a)%c,(ix+b)%c]; d=(iy+a+q[...,0]-y)**2+(ix+b+q[...,1]-x)**2; f2=np.minimum(f2,np.maximum(d,f1)); f1=np.minimum(f1,d)
    return np.sqrt(f1),np.sqrt(f2)
def img(n,a,srgb=False,noalpha=True):
    a=np.clip(a,0,1).astype(np.float32)
    if srgb: a=np.where(a<.0031308,a*12.92,1.055*a**(1/2.4)-.055)
    h,w=a.shape[:2]; b=np.ones((h,w,4),np.float32); b[...,:3]=a[::-1]; im=bpy.data.images.new(n,w,h,alpha=False)
    if not srgb: im.colorspace_settings.name='Non-Color'
    im.pixels.foreach_set(b.ravel()); im.filepath_raw=OUT+'/'+n+'.png'; im.file_format='PNG'; im.save()
def nrm(h_mm,px_mm):
    gx=(np.roll(h_mm,-1,1)-np.roll(h_mm,1,1))/(2*px_mm); gy=(np.roll(h_mm,-1,0)-np.roll(h_mm,1,0))/(2*px_mm); l=np.sqrt(gx*gx+gy*gy+1)
    return np.stack([-gx/l*.5+.5,-gy/l*.5+.5,1/l*.5+.5],-1)
def wood(R,n=N,raw=1.):
    g=spec(R,1.5,1,40,1,.05,n=n); r=spec(R,2.2,.6,8,1,.09,n=n); pores=spec(R,.7,2,60,1,.05,n=n)
    ring=.5+.5*np.sin(r*46+g*5); c=np.array([.50,.31,.155])*raw; d=np.array([.27,.135,.055])*raw; m=(ring*.55+g*.45)[...,None]
    return (d*(1-m)+c*m)*(.8+.4*pores[...,None]),(ring*.12+pores*.35+g*.2)
def paint(seed,front):
    R=np.random.default_rng(seed); w=int(round(W*PPM)); u=((np.arange(w)+.5)/PPM)[None]; z=(H-(np.arange(N)+.5)/PPM)[:,None]
    lo=spec(R,2.1,2,60); mid=spec(R,1.5,12,400); fine=spec(R,.8,60,1000); big=spec(R,2.6,1,10); f1,f2=worley(R,34); g1,g2=worley(R,95)
    lo,mid,fine,big,f1,f2,g1,g2=[q[:,:w] for q in (lo,mid,fine,big,f1,f2,g1,g2)]
    t=inside(u,z); edge=np.minimum(np.minimum(u,W-u),np.minimum(z,H-z)); kd=np.hypot(u-KN[0],z-KN[1])
    wc,wh=wood(R); wc=wc[:,:w]; wh=wh[:,:w]
    # paint coats seen through chips: top grey-green, cream, red primer, wood
    wear=.30*np.exp(-((t-.003)/.0035)**2)+.34*np.exp(-edge/.006)+.22*np.exp(-kd/.075)+.20*ss(.42,.02,z)+.10*ss(.62,.98,u)*np.exp(-((z-1.05)/.45)**2)
    c=lo*.55+mid*.45+(fine-.5)*.10+wear; e=.004
    k1,k2,k3=[ss(x-e,x+e,c) for x in (.745,.80,.865)]
    top=np.array([.175,.205,.170])*(1+.30*(big-.5)+.16*(lo-.5))[...,None]; top=top*(1-.10*ss(.55,.75,mid)[...,None])
    col=top
    for k,q in ((k1,np.array([.44,.385,.27])*(.85+.3*mid[...,None])),(k2,np.array([.115,.052,.036])*(.8+.4*fine[...,None])),(k3,wc)): col=col*(1-k[...,None])+q*k[...,None]
    h=.10*(fine-.5)+.5*(lo-.5)-.32*k1-.28*k2-.25*k3+k3*wh*.5+.12*(1-k3)*wh           # mm
    brush=spec(R,.9,2,40,1,.05)[:,:w]; h+=.10*(brush-.5)*(1-k3)                        # brush marks telegraph the old coats
    rough=.50+.16*(mid-.5)+.22*k1+.28*k3
    ck=spec(R,1.9,1.5,60,1,.16)[:,:w]; ck2=spec(R,1.8,3,90,.5,1)[:,:w]; crk=(np.exp(-((ck-.5)/.005)**2)+.7*np.exp(-((ck2-.5)/.004)**2)*ss(.5,.6,ck))*ss(.50,.68,big*.6+lo*.4)*(1-k1); crk=np.clip(crk,0,1); h-=.20*crk; col=col*(1-.50*crk[...,None])
    # heat: blisters, then burnt-through alligator char at the top and up the latch-side gap
    heat=ss(1.30,2.10,z+.22*(big-.5)+.10*(lo-.5))+.55*np.exp(-(W-u)/.035)*ss(.7,1.7,z)+.35*np.exp(-u/.02)*ss(1.1,1.9,z)
    heat=heat if front else np.clip(heat+.35,0,1.6)
    bl=ss(.60,.90,heat*.75+mid*.55)*(1-k1); dome=np.sqrt(np.clip(1-(g1/.52)**2,0,1)); h+=1.15*bl*dome; col=col*(1-(.35*bl*(1-dome))[...,None]); rough=rough+.12*bl*dome
    burst=ss(.80,.84,heat*.62+lo*.32+mid*.20); ch=ss(.84,.93,heat*.62+lo*.30+mid*.20)
    a1,a2=worley(R,58); a1=a1[:,:w]; a2=a2[:,:w]; al=ss(.02,.16,a2-a1)
    col=col*(1-burst[...,None])+(np.array([.20,.12,.065])*(.5+.8*fine[...,None]))*burst[...,None]
    col=col*(1-ch[...,None])+(np.array([.016,.014,.013])*(.5+1.3*al[...,None])+.035*(ss(.62,.8,mid)*ss(.5,.8,al))[...,None])*ch[...,None]
    h=h*(1-ch)+ch*(1.7*al-1.5+.4*fine)-.35*burst; rough=rough*(1-burst)+.82*burst; rough=rough*(1-ch)+(.62+.3*fine)*ch
    # soot film, water runs through it, hand grime, boot scuffs, scratches
    run=spec(R,1.5,.8,30,1,.05)[:,:w]
    soot=np.clip(ss(.55,2.05,z+.35*(lo-.5)+.25*(big-.5))*.80+.45*np.exp(-edge/.03)*ss(.4,1.6,z),0,.93)*(1-.55*ss(.66,.74,run)*ss(2.0,1.2,z)); soot*=.82+.36*(mid-.3)
    soot=np.clip(soot,0,.95); col=col*(1-soot[...,None])+np.array([.014,.0125,.0115])*soot[...,None]; rough=rough*(1-soot)+.88*soot
    gr=np.clip(.55*np.exp(-kd/.10)*(.5+mid)+.5*ss(.16,.0,z)*(.4+lo),0,.8); col=col*(1-gr[...,None]*.75)+np.array([.03,.024,.018])*gr[...,None]*.75
    sc=np.zeros((N,w),np.float32)
    for i in range(230):
        kick=i<120; x=R.random()*w; y=N-R.exponential(150 if kick else 700)-8; a=R.normal(0,.35) if kick else R.normal(1.2,.6); L=int(R.exponential(60 if kick else 90))+12; q=np.arange(L); cv=R.normal(0,.006)
        xs=np.clip((x+np.cos(a+cv*q)*q),0,w-2).astype(int); ys=np.clip((y+np.sin(a+cv*q)*q),0,N-2).astype(int); s=R.uniform(.3,1)*np.sin(np.pi*(q+1)/(L+1))
        for ox in range(R.integers(1,4) if kick else 1): sc[np.clip(ys+ox,0,N-1),xs]=np.maximum(sc[np.clip(ys+ox,0,N-1),xs],s)
    kz=ss(.45,.30,z); col=col*(1-(sc*kz*.75)[...,None])+np.array([.02,.019,.018])*(sc*kz*.75)[...,None]
    s2=sc*(1-kz)*(1-ch); h-=.35*s2; col=col*(1-.5*s2[...,None])+np.array([.36,.32,.24])*.5*s2[...,None]
    if front: # old lock hole, plugged and painted over
        d=np.hypot(u-.905,z-1.235); h+=-.5*np.exp(-((d-.017)/.0014)**2)+.25*(d<.017)
    ao=1-.55*np.exp(-((t-.022)/.008)**2)-.35*np.exp(-((t+.002)/.004)**2); ao=np.clip(ao-.25*np.exp(-edge/.004),0,1); ao=ao*np.ones_like(h)
    return col,h,rough,ao
def textures():
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2) as ex: F,Bk=ex.map(lambda a:paint(*a),[(11,True),(29,False)])
    w=F[1].shape[1]; col=np.zeros((N,N,3),np.float32)+.02; h=np.zeros((N,N),np.float32); ro=h+.9; ao=h+1
    for x0,(c,hh,r,a) in ((0,F),(960,Bk)): col[:,x0:x0+w]=c; h[:,x0:x0+w]=hh; ro[:,x0:x0+w]=r; ao[:,x0:x0+w]=a
    col[:,1905:]=F[0][:,w-143:]*.8; h[:,1905:]=F[1][:,w-143:]; ro[:,1905:]=F[2][:,w-143:]
    nm=nrm(h,1000/PPM)
    img('T_FR_Door_BC',col*(.55+.45*ao[...,None]),True); img('T_FR_Door_N',nm); img('T_FR_Door_ORM',np.stack([ao,np.clip(ro,.2,1),np.zeros_like(ao)],-1))
    R=np.random.default_rng(5); c,hh=wood(R,1024,1.25); fib=spec(R,.9,2,40,1,.06,n=1024); brk=spec(R,1.3,4,200,1,.35,n=1024); hh=hh+1.6*fib+1.8*brk
    img('T_FR_Splinter_BC',np.clip(c*(.45+.95*fib[...,None])*(.7+.5*brk[...,None]),0,1),True); img('T_FR_Splinter_N',nrm(hh*1.1,.35)); print('tex',round(time.time()-t0,1))
    m=spec(R,1.8,2,200,n=1024); f=spec(R,.8,40,500,n=1024); s=np.clip(ss(.52,.72,m*.7+f*.3)+.25,0,1)
    img('T_FR_DoorMetal_BC',np.array([.42,.29,.13])*(1-s[...,None])+np.array([.055,.042,.03])*s[...,None],True); img('T_FR_DoorMetal_ORM',np.stack([1-.3*s,.32+.45*s+.15*(f-.5),1-.75*s],-1))
    print('tex all',round(time.time()-t0,1))
# ---------- geometry
MATS=['M_Door','M_Splinter','M_Metal']
def mats():
    for n,b in zip(MATS,('T_FR_Door','T_FR_Splinter','T_FR_DoorMetal')):
        m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; p=[x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'][0]
        def tx(s,nc=True):
            f=OUT+'/'+b+s+'.png'
            if not os.path.exists(f): return None
            i=nt.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(f)
            if nc: i.image.colorspace_settings.name='Non-Color'
            return i
        i=tx('_BC',False); i and nt.links.new(i.outputs[0],p.inputs['Base Color'])
        i=tx('_ORM')
        if i: s=nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(i.outputs[0],s.inputs[0]); nt.links.new(s.outputs[1],p.inputs['Roughness']); nt.links.new(s.outputs[2],p.inputs['Metallic'])
        else: p.inputs['Roughness'].default_value=.85
        i=tx('_N')
        if i:
            s=nt.nodes.new('ShaderNodeSeparateColor'); c=nt.nodes.new('ShaderNodeCombineColor'); v=nt.nodes.new('ShaderNodeInvert'); nm=nt.nodes.new('ShaderNodeNormalMap')
            nt.links.new(i.outputs[0],s.inputs[0]); nt.links.new(s.outputs[0],c.inputs[0]); nt.links.new(s.outputs[1],v.inputs[1]); nt.links.new(v.outputs[0],c.inputs[1]); nt.links.new(s.outputs[2],c.inputs[2]); nt.links.new(c.outputs[0],nm.inputs['Color']); nt.links.new(nm.outputs[0],p.inputs['Normal'])
def obj(name,V,F,uv=None,mi=0,smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,v)) for v in V],[],[tuple(map(int,f)) for f in F]); 
    for n in MATS: me.materials.append(bpy.data.materials[n])
    me.polygons.foreach_set('material_index',np.full(len(me.polygons),mi) if np.isscalar(mi) else mi); me.polygons.foreach_set('use_smooth',np.full(len(me.polygons),smooth))
    l=me.uv_layers.new(name='UVMap')
    if uv is not None: l.data.foreach_set('uv',np.asarray(uv,np.float32).ravel())
    me.update(); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); return o
def P(u,x,z): return np.stack(np.broadcast_arrays(x,W/2-u,z),-1)   # door coords -> Blender
def lines(edges,L,step):
    o=[0,.001,.0025,.005,L-.005,L-.0025,L-.001,L]
    for e,s in edges: o+=[e+s*q for q in (-.001,0,.002,.004,.006,.010,.015,.020,.024,.05,.062)]
    o=np.unique(np.round(o,5)); r=[o[0]]
    for a in o[1:]:
        k=int(np.ceil((a-r[-1])/step)); r+=list(np.linspace(r[-1],a,k+1)[1:]) if k>1 else [a]
    return np.array(r)
def slab():
    R=np.random.default_rng(2); us=lines([(a,1) for a in(.125,.545)]+[(b,-1) for b in(.435,.855)],W,.021); zs=lines([(1.10,1),(.27,1),(1.99,-1),(.90,-1)],H,.024); u,z=np.meshgrid(us,zs)
    e=np.minimum(np.minimum(u,W-u),np.minimum(z,H-z)); r=profile(inside(u,z))-.0028*np.clip(1-e/.0028,0,1)**2
    warp=.0009*np.sin(z*3.1+.5)*np.sin(u*2.7+1)+.0004*np.sin(z*17+u*9)
    d=np.zeros_like(u)
    for _ in range(26): a,b,s,q=R.random()*W,min(H,R.exponential(.75)),R.uniform(.006,.022),R.uniform(.0008,.0032); d+=q*np.exp(-((u-a)**2+((z-b)*R.uniform(.5,1.3))**2)/s**2)
    fx=-TH/2-r+d+warp; bx=TH/2+r+warp; wob=.0008*np.sin(z*11)*np.exp(-np.minimum(u,W-u)/.01)
    nz,nu=u.shape; V=np.concatenate([P(u+wob,fx,z).reshape(-1,3),P(u+wob,bx,z).reshape(-1,3)]); O=nz*nu; id=lambda j,i:j*nu+i
    F=[];UV=[]
    fu=lambda j,i:(us[i]*PPM/N,zs[j]/H); bu=lambda j,i:((960+us[i]*PPM)/N,zs[j]/H)
    for j in range(nz-1):
        for i in range(nu-1):
            q=[(j,i),(j,i+1),(j+1,i+1),(j+1,i)]; F.append([id(*k) for k in q]); UV+=[fu(*k) for k in q]
            q=q[::-1]; F.append([O+id(*k) for k in q]); UV+=[bu(*k) for k in q]
    a,b=1925/N,(1925+TH*PPM)/N
    for i in range(nu-1):
        for j,fl in((0,0),(nz-1,1)):
            q=[id(j,i),O+id(j,i),O+id(j,i+1),id(j,i+1)]; w=[(a,us[i]/H),(b,us[i]/H),(b,us[i+1]/H),(a,us[i+1]/H)]; F.append(q[::-1] if fl else q); UV+=w[::-1] if fl else w
    for j in range(nz-1):
        for i,fl in((0,1),(nu-1,0)):
            q=[id(j,i),O+id(j,i),O+id(j+1,i),id(j+1,i)]; w=[(a,zs[j]/H),(b,zs[j]/H),(b,zs[j+1]/H),(a,zs[j+1]/H)]; F.append(q[::-1] if fl else q); UV+=w[::-1] if fl else w
    return obj('Slab',V,F,UV,0)
def boxuv(o,su=.25,sv=.5,only=None):
    me=o.data; n=len(me.loops); co=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); vi=np.zeros(n,int); me.loops.foreach_get('vertex_index',vi); uv=np.zeros(n*2); L=me.uv_layers[0].data; L.foreach_get('uv',uv); uv=uv.reshape(-1,2)
    for p in me.polygons:
        if only is not None and p.material_index!=only: continue
        l=np.arange(p.loop_start,p.loop_start+p.loop_total); c=co[vi[l]]; k=np.argmax(np.abs(p.normal))
        uv[l]=np.stack([c[:,1]/su,c[:,2]/sv] if k==0 else [c[:,0]/su+.37,c[:,2]/sv] if k==1 else [c[:,1]/su,c[:,0]/sv],-1)
    L.foreach_set('uv',uv.ravel())
def lathe(name,u,z,prof,seg=40,side=-1):
    V=[];F=[];n=len(prof)
    for k in range(seg):
        a=2*math.pi*k/seg
        for r,x in prof: V.append((side*(TH/2+x),W/2-u+r*math.cos(a),z+r*math.sin(a)))
    for k in range(seg):
        for i in range(n-1):
            q=[k*n+i,((k+1)%seg)*n+i,((k+1)%seg)*n+i+1,k*n+i+1]; F.append(q if side>0 else q[::-1])
    o=obj(name,V,F,None,2); boxuv(o,.12,.12); return o
def cube(name,u,z,x0,x1,su,sz,rot=0,bev=.0012):
    c,s=math.cos(rot),math.sin(rot); V=[]
    for x in(x0,x1):
        for a,b in((-1,-1),(1,-1),(1,1),(-1,1)): p=a*su/2*c-b*sz/2*s; q=a*su/2*s+b*sz/2*c; V.append((-(TH/2+x),W/2-(u+p),z+q))
    o=obj(name,V,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],None,2,False)
    import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bmesh.ops.bevel(bm,geom=bm.edges,offset=bev,segments=2,affect='EDGES'); bm.to_mesh(o.data); bm.free(); boxuv(o,.12,.12); return o
def screw(n,u,z,x,r=.0042,a=.4):
    out=[]
    for s in(-1,1): out.append(cube(n,u+s*r*.55*math.cos(a+1.57),z+s*r*.55*math.sin(a+1.57),x-.001,x+.0013,r*1.7,r*.75,a,.0005))
    return out
def join(objs,name):
    bpy.ops.object.select_all(action='DESELECT'); 
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]
    if len(objs)>1: bpy.ops.object.join()
    o=bpy.context.object; o.name=name; o.data.name=name; return o
def dup(o,n): c=o.copy(); c.data=o.data.copy(); c.name=n; bpy.context.collection.objects.link(c); return c
def hardware():
    k,z=KN; latch=[cube('esc',k,z+.055,0,.0028,.058,.225,.012)]+screw('s',k-.001,z+.155,.0028,a=.7)+screw('s',k+.002,z-.044,.0028,a=2.2)
    latch+=[lathe('ros',k,z,[(0,.0028),(.026,.0028),(.026,.005),(.021,.009),(.012,.012),(.0105,.030),(.013,.036),(.024,.043),(.0285,.052),(.0275,.061),(.020,.067),(.008,.069),(0,.0692)],48),
            lathe('bolt',k,z+.11,[(0,.0028),(.019,.0028),(.0185,.011),(.015,.0135),(.0145,.0118),(0,.0118)],40),cube('key',k,z+.11,.0110,.0127,.0022,.011,.35,.0003),
            lathe('kb',k,z,[(0,0),(.028,0),(.026,.006),(.011,.010),(.011,.032),(.027,.044),(.025,.062),(0,.068)],32,1)]
    peep=[lathe('peep',.49,1.52,[(0,0),(.0095,0),(.0095,.0022),(.0075,.0034),(.0058,.0030),(.005,.0008),(0,.0008)],28)]
    d=[]; b=.009
    d+=[cube('d4a',.467,1.632,0,.003,.0085,.047,-.52,b*.12),cube('d4b',.4745,1.6135,0,.0031,.041,.0085,.03,b*.12),cube('d4c',.4835,1.622,0,.0032,.0088,.066,.03,b*.12)]
    d+=[cube('d1a',.5215,1.6215,0,.003,.0088,.066,-.09,b*.12),cube('d1b',.5125,1.6455,0,.0031,.0085,.018,-.95,b*.12)]
    hin=[]
    for zz in(.24,1.06,1.88):
        o=cube('hin',.02,zz,-TH-.0025,-TH,.045,.10,0); hin.append(o)
    # each item rides on the wood it is screwed to: the 4 on the strip that stays, the 1 and peephole on the piece hit 2 knocks out
    return latch,d[:3],d[3:]+peep,hin
# fracture cells: vertical cuts follow the grain, breaks across it leave long spikes
CUT=[-.05,.150,.315,.490,.655,.815,W+.05]; BRK=[[.88],[1.36],[.74,1.52],[1.10,1.74],[.93],[1.58]]      # latch side: a tall jagged stump held by the latch, only a short piece above it
# the top rail stays jammed in the frame: every board from the second on tears off below it, so no falling board carries the door's clean top edge
for i_,d_ in ((1,.10),(2,.27),(3,.085),(4,.20),(5,.075)): BRK[i_].append(H-d_)
def ply(q): return 0 if q<.39 else 1 if q<.61 else 2   # front skin, core, back skin
def cutfn(i):
    if i in(0,len(CUT)-1): return lambda z,q:np.full(np.broadcast(z,q).shape,CUT[i])
    R=np.random.default_rng(100+i); g=np.arange(-.1,2.3,.002); L=[]
    for s in range(2):
        a=np.zeros_like(g); p=0
        while p<len(g): n=int(R.uniform(12,130)); m=min(n,len(g)-p); a[p:p+m]=np.linspace(R.normal(0,.0045),R.normal(0,.0065),n)[:m]; p+=n
        L.append(a)
    b=.011*np.sin(g*R.uniform(2,4)+R.uniform(0,6))+.005*np.sin(g*R.uniform(8,13)+R.uniform(0,6)); m=L[0]*.6
    if i!=3: b=b*1.5+{1:.034,2:-.030,4:.036,5:-.020}[i]*(g-1.05)
    pl=[np.interp(g,np.arange(-.1,2.4,.045),R.normal(o,.0045,56)) for o in (R.choice([-1,1])*.005,0,R.choice([-1,1])*.005)]
    return lambda z,q:CUT[i]+np.interp(z,g,b+m+L[0]*.4+pl[ply(q)])*(1-q)+np.interp(z,g,b+m+L[1]*.4+.004*np.sin(g*7+i)+pl[ply(q)])*q
def railbrk(i,j):
    """Where a board snapped off under the top rail: a mostly blunt, stepped break across the grain, and one or two long splinters that split along it."""
    R=np.random.default_rng(1300+i*10+j); a,b=CUT[i],min(CUT[i+1],W); w=b-a; k=R.integers(3,6); xs=np.sort(np.concatenate([[-.1,1.1],a+w*R.uniform(.05,.95,k)])); st=R.uniform(-.030,.030,k+1)
    g=np.arange(-.1,1.1,.0015); base=st[np.clip(np.searchsorted(xs,g)-1,0,k)]+np.interp(g,np.arange(-.1,1.12,.012),R.normal(0,.0045,102))+np.interp(g,np.arange(-.1,1.12,.0035),R.normal(0,.0018,349)); sk=[]
    for n_ in range([0,1,2,0,1,1][i]):
        c=a+w*R.uniform(.15,.85); L=[.0,.06,.25,.0,.12,.045][i]*(1 if n_==0 else .28); wl,wr=R.uniform(.0015,.004),R.uniform(.034,.062)
        if R.random()<.5: wl,wr=wr,wl
        d=np.where(g<c,(c-g)/wl,(g-c)/wr); v=np.clip(1-d,0,1); v=v**1.25*.75+.25*np.floor(v*4+np.interp(g,np.arange(-.1,1.12,.009),R.uniform(-.3,.3,136)))/4*(v>0); sk.append((L*np.clip(v,0,R.uniform(.82,.95)),R.uniform(.25,1.)))
    t=R.choice([-1,1])*R.uniform(.1,.5); mid=(a+b)/2; off=[R.uniform(.022,.050),0,-R.uniform(.0,.018)]; skin=np.interp(g,np.arange(-.1,1.12,.018),R.normal(0,.010,68)); core=np.interp(g,np.arange(-.1,1.12,.0055),R.exponential(.007,222))
    def f(u,q):
        z=BRK[i][j-1]+t*(u-mid)+np.interp(u,g,base)+off[ply(q)]+(np.interp(u,g,skin) if ply(q)==0 else -np.interp(u,g,core)*(ply(q)==1))
        z=np.minimum(z,H-.032-.012*np.interp(u,g,base)/.03)      # the rail is never torn right through to the door's top edge
        for d,back in sk: z=z-np.interp(u,g,d)*(1-q+back*q)
        return z
    return f
def brkfn(i,j):
    if i>0 and j==len(BRK[i]): return railbrk(i,j)
    if j==0: return lambda u,q:np.full(np.broadcast(u,q).shape,-.05)
    if j>len(BRK[i]): return lambda u,q:np.full(np.broadcast(u,q).shape,H+.05)
    R=np.random.default_rng(500+i*10+j); xs=[-.1];A=[0.];B=[0.]
    while xs[-1]<1.1:
        w=R.uniform(.0025,.011); s=R.choice([-1,1]); p=min(R.exponential(.036),.13)*s; xs+=[xs[-1]+w*.5,xs[-1]+w]; A+=[p,p*R.uniform(-.1,.35)]; B+=[p*R.uniform(.3,1.1),p*R.uniform(-.2,.4)]
    xs,A,B=map(np.array,(xs,A,B)); t=R.choice([-1,1])*R.uniform(.35,1.05); mid=(CUT[i]+CUT[i+1])/2
    pl=[]
    for o in (R.uniform(.02,.055)*R.choice([-1,1]),0,R.uniform(.02,.055)*R.choice([-1,1])): x=np.arange(-.1,1.12,R.uniform(.006,.011)); pl.append((x,o+R.exponential(.016,len(x))*R.choice([-1,1],len(x))*(o!=0)))
    return lambda u,q:BRK[i][j-1]+t*(u-mid)+np.interp(u,xs,A)*(1-q)+np.interp(u,xs,B)*q+np.interp(u,*pl[ply(q)])
def cell(i,j,dz=.007):
    cl,ch,hl,hh=cutfn(i),cutfn(i+1),brkfn(i,j),brkfn(i,j+1); K=6; ql=np.array([0,.385,.40,.60,.615,1.]); S=int((CUT[i+1]-CUT[i])/.0022); z0=BRK[i][j-1] if j else -.05; z1=BRK[i][j] if j<len(BRK[i]) else H+.05; T=int((z1-z0)/dz)
    V=[];ix={}
    def add(k,u,q,z):
        if k not in ix: ix[k]=len(V); V.append(P(u,-.05+.1*q,z))
        return ix[k]
    for r,q in enumerate(ql):
        c={}
        for a,cf,nu in((0,cl,CUT[i]),(1,ch,CUT[i+1])):
            for b,hf in((0,hl),(1,hh)): z=float(hf(nu,q)); c[a,b]=(float(cf(z,q)),z)
        for b,hf in((0,hl),(1,hh)):
            for s in range(S+1):
                f=s/S; u=c[0,b][0]*(1-f)+c[1,b][0]*f; e=min(1,min(s,S-s)/3); z=float(hf(u,q)); z=z*e+(c[0,b][1]*(1-f)+c[1,b][1]*f)*(1-e); add((s,b*T,r),u,q,z)
        for a,cf in((0,cl),(1,ch)):
            for t in range(1,T): f=t/T; z=c[a,0][1]*(1-f)+c[a,1][1]*f; e=min(1,min(t,T-t)/3); u=float(cf(z,q)); u=u*e+(c[a,0][0]*(1-f)+c[a,1][0]*f)*(1-e); add((a*S,t,r),u,q,z)
    F=[]; g=lambda s,t,r:ix[(s,t,r)]
    for r in range(K-1):
        for s in range(S): F+=[[g(s,0,r),g(s,0,r+1),g(s+1,0,r+1),g(s+1,0,r)],[g(s,T,r),g(s+1,T,r),g(s+1,T,r+1),g(s,T,r+1)]]
        for t in range(T): F+=[[g(0,t,r),g(0,t+1,r),g(0,t+1,r+1),g(0,t,r+1)],[g(S,t,r),g(S,t,r+1),g(S,t+1,r+1),g(S,t+1,r)]]
    loop=lambda r:[g(s,0,r) for s in range(S)]+[g(S,t,r) for t in range(T)]+[g(s,T,r) for s in range(S,0,-1)]+[g(0,t,r) for t in range(T,0,-1)]
    F+=[loop(0),loop(K-1)[::-1]]
    o=obj('Cell',V,F,None,1,False)
    import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def sliver(R,p,d,up,L,w,th=.35):
    """Thin pointed splinter from p along d."""
    d=d/np.linalg.norm(d); s=np.cross(d,up); s/=np.linalg.norm(s); n=np.cross(s,d); m=p+d*L*R.uniform(.3,.6)
    return [p-s*w/2,p+s*w/2,m+s*w*.42,m-s*w*.42,p+d*L+n*R.normal(0,.004),p-s*w/2-n*w*th,p+s*w/2-n*w*th,m-n*w*th*.85],[(0,1,2,3),(3,2,4),(6,5,7),(1,6,7,2),(5,0,3,7),(2,7,4),(7,3,4)]
def fibres(i,j):
    """Torn wood fibres along every broken edge of piece (i,j); inside the door's thickness, so hidden until the pieces part."""
    R=np.random.default_rng(900+i*10+j); V=[];F=[]; cl,ch,hl,hh=cutfn(i),cutfn(i+1),brkfn(i,j),brkfn(i,j+1)
    def put(u,z,x,du,dz,dx,L,w):
        half=.008 if inside(np.array(u),np.array(z))>-.004 else .018; x*=half; up=np.array([-1.,R.normal(0,.5),0])
        v,f=sliver(R,np.array([x,W/2-u,z]),np.array([dx,-du,dz]),up,L,w,R.uniform(.2,.6)); v=[np.array([q[0],np.clip(q[1],-W/2+.002,W/2-.002),np.clip(q[2],.002,H-.002)]) for q in v]; b=len(V); V.extend(v); F.extend([tuple(b+k for k in q) for q in f])
    for fn,sg,on in ((hl,-1,j>0),(hh,1,j<len(BRK[i]))):
        if not on: continue
        rail=i>0 and (j if sg<0 else j+1)==len(BRK[i])
        for c in R.uniform(.06,.94,4 if rail else 9):        # clumps, not an even comb; under the top rail only a few stray ones
            for _ in range(R.integers(1,5) if rail else R.integers(2,8)):
                x=R.uniform(-1,1); q=.5+x*.2; z0=BRK[i][j-1] if sg<0 else BRK[i][j]; a,b=float(cl(z0,q)),float(ch(z0,q)); u=np.clip(a+(b-a)*(c+R.normal(0,.035)),a+.004,b-.004); z=float(fn(u,q))
                put(u,z-sg*.012,x,R.normal(0,.07),sg,R.normal(0,.06),min(.008+R.exponential(.022),.09) if rail else min(.018+R.exponential(.040),.17),R.uniform(.0008,.0028) if rail else R.uniform(.0012,.0055))
    lo=BRK[i][j-1]+.03 if j else .04; hi=BRK[i][j]-.03 if j<len(BRK[i]) else H-.06
    for fn,sg,on in ((cl,-1,i>0),(ch,1,i<5)):
        if not on or (i>0 and j==len(BRK[i])): continue      # the short rail pieces get no side fibres, they hung down as a fringe
        for c in R.uniform(lo,hi,max(3,int((hi-lo)*9))):
            for _ in range(R.integers(1,5)):
                z=np.clip(c+R.normal(0,.02),lo,hi); x=R.uniform(-1,1); u=float(fn(z,.5+x*.2)); put(u-sg*.003,z,x,sg*R.uniform(.02,.16),R.choice([-1,1]),R.normal(0,.05),min(.025+R.exponential(.045),.20),R.uniform(.001,.0045))
    return obj('fib',V,F,None,1,False)
def extras():
    R=np.random.default_rng(77); V=[];F=[]; up=np.array([-1.,0,0])
    def put(v,f): b=len(V); V.extend(v); F.extend([tuple(b+k for k in q) for q in f])
    # gash: origin at the hit point on the door face, long axis vertical, ragged raw-wood lip round a dark slit
    zz=np.linspace(-.115,.115,26); wd=.017*np.sqrt(np.clip(1-(zz/.118)**2,0,1))
    Lp=[(-.0012,-(a*R.uniform(.7,1.5)+.002),z) for z,a in zip(zz,wd)]+[(-.0012,a*R.uniform(.7,1.5)+.002,z) for z,a in zip(zz[::-1],wd[::-1])]; put(Lp,[tuple(range(len(Lp)))])
    nS=0
    for z,a in zip(R.uniform(-.105,.105,58),R.choice([-1,1],58)):
        h=.014*math.sqrt(1-(z/.118)**2); up_=1 if R.random()<.5 else -1; lift=R.uniform(.12,.75); put(*sliver(R,np.array([-.001,a*h*R.uniform(.7,1.6),z]),np.array([-lift,a*R.uniform(.05,.35),up_]),up,R.uniform(.018,.085),R.uniform(.002,.0065)))
    o=obj('SM_FR_DoorGash',V,F,None,1,False); boxuv(o)
    # dark slit
    D=[(-.0016,-w*.45-.0006,z*.86) for z,w in zip(zz,wd)]+[(-.0016,w*.45+.0006,z*.86) for z,w in zip(zz[::-1],wd[::-1])]; s=obj('slit',D,[tuple(range(len(D)))],[(1.98,.02)]*len(D),0); s.data.uv_layers[0].data.foreach_set('uv',np.tile([.975,.992],len(D)))
    ga=join([o,s],'SM_FR_DoorGash')
    V.clear();F.clear(); C=[]
    for k in range(74):      # needles, flat flakes, a few thick chunks
        kind=0 if k<44 else 1 if k<66 else 2; L=[min(.012+R.exponential(.028),.13),R.uniform(.018,.06),R.uniform(.03,.075)][kind]; w=[R.uniform(.0009,.0035),R.uniform(.008,.024),R.uniform(.010,.018)][kind]
        v,f=sliver(R,np.array([0,R.normal(0,.035),R.normal(0,.06)]),R.normal(0,1,3),R.normal(0,1,3),L,w,[.6,.10,.8][kind]); c=(R.random(),R.random(),R.random(),1); C+=[c]*len(v); put(v,f)
    c=obj('SM_FR_DoorChips',V,F,None,1,False); boxuv(c); a=c.data.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.array(C,np.float32).ravel())
    return ga,c
def geometry():
    mats(); s=slab(); print('slab tris',2*len(s.data.polygons),round(time.time()-t0,1)); latch,num4,num1,hin=hardware(); L=join(latch,'latch'); F4=join(num4,'num4'); F1=join(num1,'num1'); Hi=join(hin,'hin')
    PC=[]; RAIL=[]
    for i in range(6):
        for j in range(len(BRK[i])+1):
            for sv,dz in (('EXACT',.007),('EXACT',.0053),('MANIFOLD',.007),('EXACT',.011),('FLOAT',.0053)):
                c=cell(i,j,dz); p=dup(s,'SM_FR_DoorPiece_%02d'%len(PC)); m=p.modifiers.new('b','BOOLEAN'); m.operation='INTERSECT'; m.solver=sv; m.object=c
                if sv=='EXACT': m.material_mode='TRANSFER'
                bpy.context.view_layer.objects.active=p; bpy.ops.object.select_all(action='DESELECT'); p.select_set(True); bpy.ops.object.modifier_apply(modifier='b'); bpy.data.objects.remove(c)
                z=np.zeros(len(p.data.vertices)*3); p.data.vertices.foreach_get('co',z); ok=len(z)>300 and np.ptp(z[2::3])>(.05 if i>0 and j==len(BRK[i]) else .3)
                if ok: break
                print('retry piece',i,j,sv,len(z)); bpy.data.objects.remove(p)
            p=join([p,fibres(i,j)],p.name); boxuv(p,.25,.5,1); ad=[]
            if i>0 and j==len(BRK[i]): p.name='rail%d'%i; RAIL.append(p); print('rail',i); continue      # goes with the upper hinge piece
            if (i,j)==(5,0): ad=[dup(L,'l')]
            if (i,j)==(2,2): ad=[dup(F4,'f')]
            if (i,j)==(3,1): ad=[dup(F1,'f')]
            if i==0:
                h=dup(Hi,'h'); import bmesh; bm=bmesh.new(); bm.from_mesh(h.data); lo=[v for v in bm.verts if (v.co.z<.88)!=(j==0)]; bmesh.ops.delete(bm,geom=lo,context='VERTS'); bm.to_mesh(h.data); bm.free(); ad=[h]
            if ad: p=join([p]+ad,p.name)
            z=np.zeros(len(p.data.vertices)*3); p.data.vertices.foreach_get('co',z); z=z.reshape(-1,3); print('piece',len(PC),(i,j),'tris',sum(len(f.vertices)-2 for f in p.data.polygons),'bb',z.min(0).round(3) if len(z) else 'EMPTY',z.max(0).round(3) if len(z) else ''); PC.append(p)
    PC[1]=join([PC[1]]+RAIL,'SM_FR_DoorPiece_01'); print('piece 1 with rail, pieces',len(PC))
    print('bool',round(time.time()-t0,1)); D=join([s,L,F4,F1,Hi],'SM_FR_Door'); g,c=extras()
    for o in [D,g,c]+PC:
        for q in o.data.polygons:
            if q.material_index==1: q.use_smooth=False
        o.data.update(); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.quads_convert_to_tris(); bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38)) if o is D else None
        bpy.ops.export_scene.fbx(filepath=OUT+'/'+o.name+'.fbx',use_selection=True,object_types={'MESH'},mesh_smooth_type='FACE',colors_type='LINEAR',add_leaf_bones=False,bake_anim=False,use_tspace=False)
    print('tris door',len(D.data.polygons),'gash',len(g.data.polygons),'chips',len(c.data.polygons))
    bpy.ops.wm.save_as_mainfile(filepath=OUT+'/SM_FR_Door.blend'); print('geo',round(time.time()-t0,1))
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if MODE in('tex','all'): textures()
    if MODE in('geo','all'): geometry()
    print('DONE',round(time.time()-t0,1))
