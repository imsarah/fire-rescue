"""Shared helpers for the FireRescue prop scripts: solids from distance fields, a tiny shader language, baking, previews, export.
Every prop script runs as: blender -b --factory-startup --python prop_x.py -- <outdir> [quick]"""
import bpy,bmesh,sys,os,math,time
import numpy as np
from mathutils import Vector,Matrix
A=sys.argv[sys.argv.index('--')+1:]; OUT=A[0]; QUICK='quick' in A; os.makedirs(OUT,exist_ok=True); T0=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True); SC=bpy.context.scene; SC.render.engine='CYCLES'; SC.cycles.device='CPU'
def log(*a): print('[%5.1f]'%(time.time()-T0),*a,flush=True)
# ---------------- value noise used to push geometry around
class Noise:
    def __init__(s,seed,n=32): s.g=np.random.default_rng(seed).random((n,n,n)).astype(np.float32); s.n=n
    def __call__(s,P,sc,oc=3):
        P=np.asarray(P,np.float32); o=0;a=1;t=0
        for k in range(oc):
            q=P*sc*2**k+k*7.31; i=np.floor(q).astype(int); f=q-i; f=f*f*(3-2*f); i%=s.n; j=(i+1)%s.n; X,Y,Z=i[...,0],i[...,1],i[...,2]; x,y,z=j[...,0],j[...,1],j[...,2]; u,v,w=f[...,0],f[...,1],f[...,2]; g=s.g
            c=((g[X,Y,Z]*(1-u)+g[x,Y,Z]*u)*(1-v)+(g[X,y,Z]*(1-u)+g[x,y,Z]*u)*v)*(1-w)+((g[X,Y,z]*(1-u)+g[x,Y,z]*u)*(1-v)+(g[X,y,z]*(1-u)+g[x,y,z]*u)*v)*w
            o=o+a*c; t+=a; a*=.5
        return o/t
def sst(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
# ---------------- distance fields
class Field:
    def __init__(s,lo,hi,h):
        s.lo=np.array(lo,float); s.h=h; n=np.ceil((np.array(hi)-s.lo)/h).astype(int)+1; ax=[(s.lo[i]+np.arange(n[i])*h).astype(np.float32) for i in range(3)]; s.P=np.stack(np.meshgrid(*ax,indexing='ij'),-1); s.d=np.full(s.P.shape[:3],1.,np.float32)
    def cap(s,a,b,ra,rb=None,P=None):
        P=s.P if P is None else P; a=np.array(a,np.float32); b=np.array(b,np.float32); rb=ra if rb is None else rb; ab=b-a; t=np.clip(((P-a)@ab)/max(float(ab@ab),1e-9),0,1); return np.linalg.norm(P-a-t[...,None]*ab,axis=-1)-(ra+(rb-ra)*t)
    def chain(s,pts,rs,k=.004):
        d=None
        for i in range(len(pts)-1): e=s.cap(pts[i],pts[i+1],rs[i],rs[i+1]); d=e if d is None else smin(d,e,k)
        return d
    def box(s,c,half,r=.01,R=None,P=None):
        P=(s.P if P is None else P)-np.array(c,np.float32)
        if R is not None: P=P@np.array(R,np.float32)
        q=np.abs(P)-(np.array(half,np.float32)-r); return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r
    def ell(s,c,r): q=(s.P-np.array(c,np.float32))/np.array(r,np.float32); l=np.linalg.norm(q,axis=-1); return (l-1)*min(r)
    def add(s,d,k=0): s.d=smin(s.d,d,k) if k else np.minimum(s.d,d)
    def cut(s,d,k=0): s.d=-smin(-s.d,d,k) if k else np.maximum(s.d,-d)
    def mesh(s,name,mat,tris=None):
        import openvdb
        a=s.d.copy(); a[0]=a[-1]=1; a[:,0]=a[:,-1]=1; a[:,:,0]=a[:,:,-1]=1
        g=openvdb.FloatGrid(1.0); g.copyFromArray(a); p,q=g.convertToQuads(0.0); p=p*s.h+s.lo
        o=obj(name,p,q[:,::-1],mat); 
        bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
        mod(o,'SMOOTH',factor=.5,iterations=2)
        if tris: dec(o,tris)
        return o
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def rotm(ax,deg): return np.array(Matrix.Rotation(math.radians(deg),3,ax))
# ---------------- meshes
def obj(name,V,F,mat=None,smooth=True):
    me=bpy.data.meshes.new(name); V=np.asarray(V,np.float32); me.from_pydata(V.tolist(),[],[tuple(int(k) for k in f) for f in F]); 
    if mat: me.materials.append(mat)
    me.polygons.foreach_set('use_smooth',np.full(len(me.polygons),smooth)); me.update(); o=bpy.data.objects.new(name,me); SC.collection.objects.link(o); return o
def only(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
def mod(o,t,**k):
    only(o); m=o.modifiers.new('m',t)
    for a,b in k.items(): setattr(m,a,b)
    bpy.ops.object.modifier_apply(modifier='m'); return o
def ntri(o): return sum(len(p.vertices)-2 for p in o.data.polygons)
def dec(o,t):
    n=ntri(o); return mod(o,'DECIMATE',ratio=t/n) if n>t else o
def verts(o): v=np.zeros(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',v); return v.reshape(-1,3)
def setv(o,v): o.data.vertices.foreach_set('co',np.asarray(v,np.float32).ravel()); o.data.update(); return o
def norms(o): v=np.zeros(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('normal',v); return v.reshape(-1,3)
def warp(o,seed,sc,amp,oc=2,along=None):
    """Push vertices with noise: along normals, or in all axes."""
    v=verts(o); N=Noise(seed)
    if along=='n': return setv(o,v+norms(o)*((N(v,sc,oc)-.5)*2*amp)[:,None])
    return setv(o,v+np.stack([N(v+q,sc,oc)-.5 for q in (0,11.3,23.7)],-1)*2*np.array(amp))
def box(c,s,mat,r=.002,rot=None,seg=2,cuts=0,name='box'):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); 
    for v in bm.verts: v.co=Vector((v.co.x*s[0],v.co.y*s[1],v.co.z*s[2]))
    if cuts:
        L=max(s); 
        for i in range(3):
            n=int(s[i]/L*cuts)
            if n>0: bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if abs((e.verts[0].co-e.verts[1].co).normalized()[i])>.99],cuts=n,use_grid_fill=True)
    if r: 
        es=[e for e in bm.edges if len(e.link_faces)==2 and e.calc_face_angle()>.5]; bmesh.ops.bevel(bm,geom=es,offset=min(r,min(s)*.45),segments=seg,affect='EDGES',profile=.5)
    M=Matrix.Translation(c)@(rot.to_4x4() if rot is not None else Matrix.Identity(4)); bm.transform(M); me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); o=bpy.data.objects.new(name,me); SC.collection.objects.link(o); return o
def euler(x=0,y=0,z=0): return (Matrix.Rotation(math.radians(z),3,'Z')@Matrix.Rotation(math.radians(y),3,'Y')@Matrix.Rotation(math.radians(x),3,'X'))
def lathe(prof,mat,seg=40,M=None,name='lathe'):
    """prof: list of (radius,height) about Z."""
    n=len(prof); V=[(r*math.cos(2*math.pi*k/seg),r*math.sin(2*math.pi*k/seg),z) for k in range(seg) for r,z in prof]; F=[(k*n+i,((k+1)%seg)*n+i,((k+1)%seg)*n+i+1,k*n+i+1) for k in range(seg) for i in range(n-1)]
    o=obj(name,V,F,mat); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    if M is not None: bm.transform(M)
    bm.to_mesh(o.data); bm.free(); return o
def tube(pts,r,mat,seg=12,sub=6,name='tube',oval=1.,up=None):
    """Smooth tube through points; r is a number or one radius per point."""
    P=np.array(pts,float); r=np.full(len(P),r) if np.isscalar(r) else np.array(r,float)
    if sub>1 and len(P)>2:
        Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[];ro=[]
        for i in range(len(P)-1):
            for t in np.linspace(0,1,sub,endpoint=False): a,b,c,d=Q[i:i+4]; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)); ro.append(r[i]*(1-t)+r[i+1]*t)
        o.append(P[-1]); ro.append(r[-1]); P=np.array(o); r=np.array(ro)
    T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-12; u=np.array(up if up is not None else ([0,0,1] if abs(T[0][2])<.9 else [1,0,0]),float); V=[]
    for p,t,q in zip(P,T,r):
        u=u-t*(u@t); u/=np.linalg.norm(u); w=np.cross(t,u); V+=[p+q*(u*math.cos(a)*oval+w*math.sin(a)) for a in np.arange(seg)*2*math.pi/seg]
    n=len(P); F=[(i*seg+k,i*seg+(k+1)%seg,(i+1)*seg+(k+1)%seg,(i+1)*seg+k) for i in range(n-1) for k in range(seg)]+[tuple(range(seg))[::-1],tuple((n-1)*seg+k for k in range(seg))]
    return obj(name,V,F,mat)
def sheet(nu,nv,fn,mat,thick=0,name='sheet'):
    u,v=np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv),indexing='ij'); V=np.stack(np.broadcast_arrays(*fn(u,v)),-1).reshape(-1,3); F=[(i*nv+j,(i+1)*nv+j,(i+1)*nv+j+1,i*nv+j+1) for i in range(nu-1) for j in range(nv-1)]
    o=obj(name,V,F,mat); return mod(o,'SOLIDIFY',thickness=thick,offset=0) if thick else o
def place(o,loc=(0,0,0),R=None,s=1.): o.data.transform(Matrix.Translation(loc)@(R.to_4x4() if R is not None else Matrix.Identity(4))@Matrix.Scale(s,4)); o.data.update(); return o
def dup(o): c=o.copy(); c.data=o.data.copy(); SC.collection.objects.link(c); return c
def join(L,name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in L: o.select_set(True)
    bpy.context.view_layer.objects.active=L[0]
    if len(L)>1: bpy.ops.object.join()
    o=bpy.context.object; o.name=name; o.data.name=name; return o
# ---------------- shader language: S objects behave like numbers / colours
NT=None
def _nd(t,**k):
    n=NT.nodes.new('ShaderNode'+t)
    for a,b in k.items(): setattr(n,a,b)
    return n
def _in(n,i,v):
    if isinstance(v,S): NT.links.new(v.k,n.inputs[i])
    elif isinstance(v,(tuple,list)): n.inputs[i].default_value=tuple(v)+((1,) if len(v)==3 and len(n.inputs[i].default_value)==4 else ())
    else:
        try: n.inputs[i].default_value=v
        except Exception: n.inputs[i].default_value=(v,)*len(n.inputs[i].default_value)
def _m(op,*a):
    n=_nd('Math',operation=op)
    for i,x in enumerate(a): _in(n,i,x)
    return S(n.outputs[0])
class S:
    def __init__(s,k): s.k=k
    def __add__(s,o): return _m('ADD',s,o)
    __radd__=__add__
    def __mul__(s,o): return _m('MULTIPLY',s,o)
    __rmul__=__mul__
    def __sub__(s,o): return _m('SUBTRACT',s,o)
    def __rsub__(s,o): return _m('SUBTRACT',o,s)
    def __truediv__(s,o): return _m('DIVIDE',s,o)
    def __pow__(s,o): return _m('POWER',s,o)
    def sat(s): n=_nd('Clamp'); _in(n,0,s); return S(n.outputs[0])
def ss(a,b,x):
    n=_nd('MapRange',interpolation_type='SMOOTHSTEP'); inv=a>b; _in(n,0,x); _in(n,1,min(a,b)); _in(n,2,max(a,b)); _in(n,3,1. if inv else 0.); _in(n,4,0. if inv else 1.); return S(n.outputs[0])
def pos(): return S(_nd('NewGeometry').outputs['Position'])
def sep(v): n=_nd('SeparateXYZ'); _in(n,0,v); return [S(q) for q in n.outputs]
def comb(x,y,z): n=_nd('CombineXYZ'); _in(n,0,x); _in(n,1,y); _in(n,2,z); return S(n.outputs[0])
def _vec(st,off,P):
    n=_nd('VectorMath',operation='MULTIPLY_ADD'); _in(n,0,P if P is not None else pos()); n.inputs[1].default_value=st; n.inputs[2].default_value=(off,off*1.7,off*.6); return S(n.outputs[0])
def noise(sc,det=4,ro=.55,st=(1,1,1),off=0.,P=None,dist=0.): n=_nd('TexNoise'); _in(n,'Vector',_vec(st,off,P)); _in(n,'Scale',sc); _in(n,'Detail',det); _in(n,'Roughness',ro); _in(n,'Distortion',dist); return S(n.outputs[0])
def vor(sc,feat='F1',st=(1,1,1),off=0.,P=None,rand=1.): n=_nd('TexVoronoi',feature=feat); _in(n,'Vector',_vec(st,off,P)); _in(n,'Scale',sc); _in(n,'Randomness',rand); return S(n.outputs['Distance'])
def cells(sc,st=(1,1,1),off=0.): n=_nd('TexVoronoi'); _in(n,'Vector',_vec(st,off,None)); _in(n,'Scale',sc); return sep(S(n.outputs['Color']))
def mix(a,b,f):
    n=_nd('Mix',data_type='RGBA'); n.clamp_factor=True; _in(n,0,f); _in(n,6,a if isinstance(a,(S,tuple,list)) else (a,a,a)); _in(n,7,b if isinstance(b,(S,tuple,list)) else (b,b,b)); return S(n.outputs[2])
def cmul(c,f): n=_nd('Mix',data_type='RGBA',blend_type='MULTIPLY'); _in(n,0,1.); _in(n,6,c); _in(n,7,comb(f,f,f)); return S(n.outputs[2])
def sin(x): return _m('SINE',x)
def mx(a,b): return _m('MAXIMUM',a,b)
def mn(a,b): return _m('MINIMUM',a,b)
def ab(a): return _m('ABSOLUTE',a)
def frac(a): return _m('FRACT',a)
def flo(a): return _m('FLOOR',a)
def edge(r=.004):
    """Convex-edge mask: where a rounded normal differs from the real one and the spot is open."""
    b=_nd('Bevel',samples=6); _in(b,0,r); g=_nd('NewGeometry'); d=_nd('VectorMath',operation='DOT_PRODUCT'); NT.links.new(b.outputs[0],d.inputs[0]); NT.links.new(g.outputs['Normal'],d.inputs[1]); return ((1.0-S(d.outputs['Value']))*6.).sat()*ss(.35,.75,cav(r*3))
def cav(d=.02): n=_nd('AmbientOcclusion',samples=6); _in(n,'Distance',d); return S(n.outputs['AO'])
def upz(): n=_nd('NewGeometry'); return sep(S(n.outputs['Normal']))[2]
MATS={}
def mat(name,fn):
    """fn() returns (basecolour, roughness, metallic, height in metres)."""
    global NT
    m=bpy.data.materials.new(name); m.use_nodes=True; NT=m.node_tree; NT.nodes.clear(); bc,ro,me,h=fn(); p=_nd('BsdfPrincipled'); _in(p,'Base Color',bc); _in(p,'Roughness',ro); _in(p,'Metallic',me)
    if h is not None: b=_nd('Bump'); _in(b,'Strength',1.); _in(b,'Distance',1.); _in(b,'Height',h); NT.links.new(b.outputs[0],p.inputs['Normal'])
    out=_nd('OutputMaterial'); NT.links.new(p.outputs[0],out.inputs[0]); em=_nd('Emission'); MATS[m.name]=dict(bc=bc,ro=ro,me=me,out=out,p=p,em=em,ao=cav(.06)); return m
# ---------------- bake, preview, export
def unwrap(o,margin=.004,angle=60): only(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(angle),island_margin=margin,area_weight=.3); bpy.ops.object.mode_set(mode='OBJECT')
def bake(o,tname,res):
    only(o); ims={}; SC.render.bake.margin=8; SC.render.bake.normal_g='NEG_Y'; SC.cycles.use_denoising=False
    def go(ch,typ,sm,nc=True):
        im=bpy.data.images.new(tname+ch,res,res,float_buffer=False); im.colorspace_settings.name='Non-Color' if nc else 'sRGB'
        for m in o.data.materials:
            d=MATS[m.name]; nt=m.node_tree; t=nt.nodes.get('BK') or nt.nodes.new('ShaderNodeTexImage'); t.name='BK'; t.image=im; nt.nodes.active=t
            if typ=='EMIT':
                v=d[ch]; e=d['em'].inputs[0]
                if isinstance(v,S): nt.links.new(v.k,e)
                else:
                    for l in list(e.links): nt.links.remove(l)
                    e.default_value=(tuple(v)+(1,)) if isinstance(v,(tuple,list)) else (v,v,v,1)
                nt.links.new(d['em'].outputs[0],d['out'].inputs[0])
            else: nt.links.new(d['p'].outputs[0],d['out'].inputs[0])
        SC.cycles.samples=sm; bpy.ops.object.bake(type=typ); a=np.zeros(res*res*4,np.float32); im.pixels.foreach_get(a); ims[ch]=a.reshape(res,res,4); return im
    go('bc','EMIT',12,False); go('ro','EMIT',4); go('me','EMIT',4); go('ao','EMIT',16); n=go('n','NORMAL',4)
    ao=ims['ao'][...,0]; b=ims['bc'].copy(); b[...,:3]*=(.62+.38*ao)[...,None]; b[...,3]=1; orm=np.stack([ao,np.clip(ims['ro'][...,0],.08,1),ims['me'][...,0],np.ones_like(ao)],-1)
    for s,a,nc in (('BC',b,False),('ORM',orm,True),('N',ims['n'],True)):
        im=bpy.data.images.new('T_FR_%s_%s'%(tname,s),res,res); im.colorspace_settings.name='Non-Color' if nc else 'sRGB'; im.pixels.foreach_set(a.astype(np.float32).ravel()); im.filepath_raw='%s/T_FR_%s_%s.png'%(OUT,tname,s); im.file_format='PNG'; im.save(); ims[s]=im
    m=bpy.data.materials.new('M_'+tname); m.use_nodes=True; nt=m.node_tree; p=[x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'][0]
    def tx(k): i=nt.nodes.new('ShaderNodeTexImage'); i.image=ims[k]; return i.outputs[0]
    nt.links.new(tx('BC'),p.inputs['Base Color']); q=nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(tx('ORM'),q.inputs[0]); nt.links.new(q.outputs[1],p.inputs['Roughness']); nt.links.new(q.outputs[2],p.inputs['Metallic'])
    q=nt.nodes.new('ShaderNodeSeparateColor'); c=nt.nodes.new('ShaderNodeCombineColor'); v=nt.nodes.new('ShaderNodeInvert'); k=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tx('N'),q.inputs[0]); nt.links.new(q.outputs[0],c.inputs[0]); nt.links.new(q.outputs[1],v.inputs[1]); nt.links.new(v.outputs[0],c.inputs[1]); nt.links.new(q.outputs[2],c.inputs[2]); nt.links.new(c.outputs[0],k.inputs['Color']); nt.links.new(k.outputs[0],p.inputs['Normal'])
    o.data.materials.clear(); o.data.materials.append(m); o.data.polygons.foreach_set('material_index',np.zeros(len(o.data.polygons),int)); log('baked',tname,res)
def tri(o): only(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.quads_convert_to_tris(); bpy.ops.object.mode_set(mode='OBJECT')
def export(o): 
    tri(o); only(o); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(42)); 
    try: 
        for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
    except Exception as e: print(e)
    bpy.ops.export_scene.fbx(filepath=OUT+'/'+o.name+'.fbx',use_selection=True,object_types={'MESH'},mesh_smooth_type='FACE',colors_type='LINEAR',add_leaf_bones=False,bake_anim=False,use_tspace=False)
    v=verts(o); log('EXPORT',o.name,'tris',ntri(o),'size',np.ptp(v,0).round(3).tolist(),'min',v.min(0).round(3).tolist())
def preview(objs,name,views=((35,20),(150,15),(-70,45)),res=420,zoom=1.,sm=20,ev=.3,lens=60):
    for o in SC.objects: o.hide_render=o not in objs
    v=np.concatenate([verts(o) for o in objs]); c=(v.min(0)+v.max(0))/2; R=np.linalg.norm(np.ptp(v,0))/2
    def lt(l,e,s,col): d=bpy.data.lights.new('l','AREA'); d.energy=e*R*R; d.size=s*R; d.color=col; o=bpy.data.objects.new('l',d); SC.collection.objects.link(o); o.location=c+np.array(l)*R; o.rotation_euler=(Vector(c)-o.location).to_track_quat('-Z','Y').to_euler(); return o
    L=[lt((2.2,-2.4,2.2),130,1.2,(1,.88,.74)),lt((-2.6,1.2,1.4),45,2.,(.72,.82,1)),lt((0,2.6,2.6),45,1.,(1,1,1))]
    if not SC.world: SC.world=bpy.data.worlds.new('w')
    cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); SC.collection.objects.link(cam); cd.lens=lens; cd.clip_start=.005; SC.camera=cam; SC.view_settings.view_transform='AgX'; SC.view_settings.exposure=ev; SC.cycles.samples=sm; SC.cycles.use_denoising=True; SC.render.resolution_x=SC.render.resolution_y=res; ims=[]
    for a,e in views:
        a,e=math.radians(a),math.radians(e); cam.location=c+np.array([math.cos(a)*math.cos(e),-math.sin(a)*math.cos(e),math.sin(e)])*R*(lens/18.)*1.02/zoom; cam.rotation_euler=(Vector(c)-cam.location).to_track_quat('-Z','Y').to_euler(); SC.render.filepath=OUT+'/_v.png'; bpy.ops.render.render(write_still=True); i=bpy.data.images.load(OUT+'/_v.png',check_existing=False); q=np.zeros(res*res*4,np.float32); i.pixels.foreach_get(q); ims.append(q.reshape(res,res,4)); bpy.data.images.remove(i)
    S_=np.concatenate(ims,1); i=bpy.data.images.new('sheet',res*len(ims),res); i.pixels.foreach_set(S_.ravel()); i.filepath_raw=OUT+'/preview_'+name+'.jpg'; i.file_format='JPEG'; i.save(); os.remove(OUT+'/_v.png')
    for o in L+[cam]: bpy.data.objects.remove(o)
    log('preview',name)
def finish(name,parts,res=1024,tris=None,margin=.004,pv=True,**kw):
    o=join(parts,'SM_FR_'+name)
    if tris: dec(o,tris)
    tri(o); unwrap(o,margin); bake(o,name,res//2 if QUICK else res)
    if pv: preview([o],name,**kw)
    export(o); return o
def done(name):
    for i in list(bpy.data.images):
        if not i.filepath_raw or 'preview' in i.filepath_raw: bpy.data.images.remove(i)
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=OUT+'/SM_FR_'+name+'.blend',compress=True); log('DONE')
