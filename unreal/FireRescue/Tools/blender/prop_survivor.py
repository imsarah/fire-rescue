"""Survivor: clothed adult coughing into a raised sleeve, hair fallen forward, one fist holding the blanket shut, under a real wool blanket (cloth simulation), on our own 10-bone skeleton.
Rest pose = standing, right forearm across the mouth, left fist at the chest. Morph targets Rise0 (sitting, sheltering) .. Rise5 lead up to standing.
Faces +X, stands on z=0. Exports SK_FR_Survivor.fbx, A_FR_Survivor_Idle.fbx and A_FR_Survivor_Walk.fbx."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from fr_bl import *
def uvs(): n=_ndx('UVMap',uv_map='UVMap'); q=sep(S(n.outputs[0])); return q
import fr_bl
_ndx=lambda t,**k: fr_bl._nd(t,**k)
BU,BV=1.78,1.58      # blanket size in metres (across, front to back)
def wool():
    u,v,_=uvs(); x=u*(BU/.62); y=v*BV; P=comb(x,y,0.); n=noise(5,5,P=P); wv=sin(x*1400.+n*6.)*sin(y*1400.); wet=ss(.40,.62,noise(2.6,5,off=4.,P=P))
    c=mix((.150,.138,.115),(.098,.089,.073),n); e=mn(x,BU-x); st=(ss(.020,.017,ab(e-.17))+ss(.045,.042,ab(e-.26))+ss(.020,.017,ab(e-.35))).sat(); c=mix(c,(.110,.026,.020),st*.85); c=cmul(c,1.0-wet*.42)
    so=ss(.46,.74,noise(2.3,3,off=9.,P=P)); c=mix(c,(.045,.040,.035),so*.55); hem=ss(.030,.026,mn(mn(x,BU-x),mn(y,BV-y))); c=cmul(c,1.0-hem*.28); fz=noise(210,3,P=P); return cmul(c,.86+fz*.28),.94-wet*.17,0.,wv*.00016+fz*.00045+noise(38,4,P=P)*.0011+hem*.002
def knit(): x,y,z=sep(pos()); n=noise(5,3); rb=sin((y+x*.6)*620.); c=mix((.060,.085,.100),(.032,.046,.056),n); c=mix(c,(.022,.020,.018),ss(.5,.72,noise(6,5,off=5.))*.7); return cmul(c,.85+(rb*.5+.5)*.2),.93,0.,rb*.00028+noise(170,3)*.0004+n*.002
def towel(): n=noise(10,5); w=ss(.35,.65,noise(5,4,off=3.)); return mix(mix((.255,.245,.215),(.150,.142,.122),w),(.040,.035,.030),(ss(.42,.72,noise(7,4,off=6.))*.8+ss(.85,.35,cav(.03))*.5).sat()),.90-w*.12,0.,noise(330,2)*.0004+n*.001
def denim(): x,y,z=sep(pos()); n=noise(12,5); w=ss(.12,.02,ab(z-.47))*.5; c=mix((.055,.075,.120),(.028,.038,.062),n); c=mix(c,(.115,.135,.175),w*.6*noise(20,4)); c=mix(c,(.050,.045,.040),ss(.5,.7,noise(7,5,off=2.))*.7); return c,.9,0.,sin((z+y)*1500.)*.0002+n*.0025
def shoe(): z=sep(pos())[2]; n=noise(30,5); return mix(mix((.085,.078,.070),(.030,.027,.024),ss(.35,.65,n)),(.19,.180,.160),ss(.026,.020,z)*.8),.82,0.,n*.0008+ss(.030,.026,z)*.002
def skin(): n=noise(26,5); return mix(mix((.34,.205,.145),(.25,.135,.092),n),(.040,.032,.027),ss(.44,.70,noise(14,6,off=8.))*.75),.62,0.,noise(240,3)*.0004+n*.0006
def hair(): n=noise(60,4,st=(1,1,.12)); return mix((.016,.012,.010),(.060,.042,.030),ss(.35,.7,n)),.62,0.,n*.0022
MB,MK_,MT,MD,MS,MH,MR=[mat(a,f) for a,f in (('wl',wool),('kn',knit),('tw',towel),('dn',denim),('sh',shoe),('sk',skin),('hr',hair))]; N=Noise(6)
# ---------------- body in the rest pose
parts=[]
F=Field((-.22,-.36,.76),(.34,.36,1.63),.0075); P=F.P
tor=F.ell((-.005,0,.93),(.135,.178,.17)); tor=smin(tor,F.ell((.0,0,1.17),(.122,.172,.24)),.08); tor=smin(tor,F.cap((.0,-.150,1.325),(.0,.150,1.325),.070),.07); tor=smin(tor,F.cap((.02,0,1.34),(.06,0,1.44),.062),.05); F.d=tor
ARM={'l':((.01,.182,1.325),(.075,.262,1.070),(.212,.085,1.190)),'r':((.01,-.182,1.325),(.205,-.165,1.452),(.210,.098,1.512))}
for a,b,c in ARM.values(): F.add(smin(F.cap(a,b,.068,.058),F.cap(b,c,.060,.045),.03),.025)
fold=np.zeros_like(F.d)
for a,b,c in ARM.values():      # sleeve wrinkles bunch up at the inside of each elbow
    e=np.linalg.norm(P-np.array(b,np.float32),axis=-1); fold+=.0095*np.exp(-(e/.11)**2)*np.sin(np.linalg.norm(P-np.array(a,np.float32),axis=-1)*150+N(P,8,2)*8)
F.d+=fold+(N(P,7,3)-.5)*.030+.005*np.sin(P[...,2]*85+N(P,5,3)*12)*sst(1.15,.9,P[...,2]); body=F.mesh('body',MK_,9000); parts.append((body,'torso'))
# head: bowed, seen as hair that falls forward onto the sleeve; no face is modelled
G=Field((-.06,-.135,1.36),(.255,.135,1.70),.0034); x,y,z=G.P[...,0],G.P[...,1],G.P[...,2]; q=smin(G.ell((.082,0,1.550),(.108,.083,.106)),G.cap((.05,0,1.42),(.07,0,1.50),.056),.03)
cx,cz=.055,1.640; an=np.arctan2(y,x-cx); rr=np.hypot(x-cx,y); lock=an*13+N(G.P,9,3)*7; strand=np.sin(lock)*.6+np.sin(lock*2.7+N(G.P,14,2)*5)*.4
front=sst(.10,.17,x)*sst(1.44,1.50,z)*sst(1.640,1.60,z); G.d=q-strand*.0065*sst(.01,.06,rr)-front*(.010+.010*np.sin(an*9+2))+(N(G.P,30,2)-.5)*.004; hd_=G.mesh('head',MR,9000); parts.append((hd_,'head'))
# hands: four curled fingers, thumb, palm
def hand(o,fd,wd,cu,mir,name,bone,curl=(22,42,40)):
    o,fd,wd,cu=[np.array(q,float) for q in (o,fd,wd,cu)]; fd/=np.linalg.norm(fd); wd-=fd*(wd@fd); wd/=np.linalg.norm(wd); cu=np.cross(fd,wd)*np.sign(np.cross(fd,wd)@cu); f=Field(o-.13,o+.13,.0032)
    f.d=f.cap(o-fd*.075,o-fd*.045,.027,.029)
    for i,ln in enumerate((.90,1.0,.95,.76)):
        k=o+wd*(i-1.5)*.0195-fd*.006*abs(i-1.2); f.add(f.cap(o-fd*.055+wd*(i-1.5)*.012,k,.0150,.0118),.010); p=k; an_=0
        for j,(l,r0,r1) in enumerate(((.040,.0108,.0098),(.025,.0098,.0090),(.021,.0090,.0076))):
            an_+=math.radians(curl[j]+3*i); q=p+(fd*math.cos(an_)+cu*math.sin(an_))*l*ln; f.add(f.cap(p,q,r0,r1),.0035); p=q
    t0=o-fd*.045-wd*.026*mir; t1=t0+fd*.034-wd*.020*mir+cu*.012; t2=t1+fd*.030-wd*.002*mir+cu*.010; f.add(f.cap(t0,t1,.0145,.0115),.012); f.add(f.cap(t1,t2,.0112,.0090),.005)
    parts.append((f.mesh(name,MH,3000),bone))
hand((.176,.158,1.545),(-.42,.84,.34),(.25,-.25,.93),(-1,-.3,0),-1,'handr','head',(44,66,46)); hand((.243,.010,1.222),(.10,-.93,.32),(.10,.32,.94),(-1,0,0),1,'handl','spine',(58,88,62))
for s,sd in ((-1,'R'),(1,'L')):
    y=s*.092; lg=tube([(-.005,y,.90),(.004,y,.74),(.012,y,.60),(.014,y,.52),(.012,y,.44),(.0,y,.34),(-.008,y,.20),(-.014,y,.085)],[.090,.086,.076,.070,.067,.066,.062,.066],MD,40,10); v=verts(lg); n_=norms(lg); q=v*np.array([1,1,1]); amp=.0062*(np.exp(-((v[:,2]-.48)/.10)**2)+1.25*sst(.28,.10,v[:,2])+.9*sst(.66,.84,v[:,2])+.25); setv(lg,v+n_*(amp*(1-np.abs(np.sin(v[:,2]*42+(v[:,1]-y)*26*s+v[:,0]*14+N(q+s,6,2)*13))*1.6)*sst(.30,.62,N(q+s*5,9,2))+(N(q+s*3,7,3)-.5)*.030)[:,None]); parts.append((lg,'leg'+sd))
    S_=Field((-.12,y-.07,-.004),(.20,y+.07,.12),.004); x,yy,z=S_.P[...,0],S_.P[...,1]-y,S_.P[...,2]; hw=np.interp(x,[-.10,-.07,0,.08,.14,.175],[.012,.034,.036,.046,.036,.008]); tp=np.interp(x,[-.1,-.03,.02,.08,.15,.18],[.105,.10,.085,.058,.045,.02]); S_.d=np.maximum(np.maximum((np.abs(yy)-hw*(1-.35*np.clip(z/tp,0,1)**2))*.8,(z-tp)*.8),np.maximum(-z,np.abs(x-.035)-.138)); parts.append((S_.mesh('shoe'+sd,MS,1800),'foot'+sd))
# ---------------- skeleton (names and order kept, so the game Blueprint does not change)
ad=bpy.data.armatures.new('Root'); ar=bpy.data.objects.new('Armature',ad); SC.collection.objects.link(ar); only(ar); bpy.ops.object.mode_set(mode='EDIT')
B={'root':((0,0,0),(0,0,.12),None),'pelvis':((0,0,.88),(0,0,1.0),'root'),'spine':((.0,0,1.0),(.05,0,1.40),'pelvis'),'head':((.05,0,1.40),(.10,0,1.62),'spine')}
for s,sd in ((-1,'_r'),(1,'_l')): y=s*.092; B.update({'thigh'+sd:((0,y,.88),(.014,y,.48),'pelvis'),'shin'+sd:((.014,y,.48),(-.014,y,.085),'thigh'+sd),'foot'+sd:((-.014,y,.085),(.15,y,.02),'shin'+sd)})
for k,(h,t,p) in B.items():
    e=ad.edit_bones.new(k); e.head=h; e.tail=t; e.roll=0
    if p: e.parent=ad.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT')
def weigh(o,W):
    T_=sum(W.values()); 
    for k in B:
        g=o.vertex_groups.new(name=k); w=W.get(k); 
        if w is None: continue
        w=w/np.maximum(T_,1e-6)
        for lv in np.unique(np.round(w[w>.004],2)):
            if lv>0: g.add([int(i) for i in np.where(np.round(w,2)==lv)[0]],float(lv),'REPLACE')
    m=o.modifiers.new('Armature','ARMATURE'); m.object=ar; o.parent=ar
for o,k in parts:
    z=verts(o)[:,2]; one=np.ones(len(z)); sd='_r' if k.endswith('R') else '_l'
    if k=='torso': h=sst(1.38,1.46,z); s_=sst(.94,1.12,z)*(1-h); weigh(o,{'head':h,'spine':s_,'pelvis':1-h-s_})
    elif k.startswith('leg'): t=sst(.96,.80,z); kn=sst(.55,.41,z); an=sst(.11,.075,z); weigh(o,{'pelvis':(1-t),'thigh'+sd:t*(1-kn),'shin'+sd:t*kn*(1-an),'foot'+sd:an})
    elif k.startswith('foot'): weigh(o,{'foot'+sd:one})
    else: weigh(o,{k:one})
SC.render.fps=30; pb=ar.pose.bones
for b_ in pb: b_.rotation_mode='XYZ'
def pose(fr,D,root=(0,0,0)):
    """D: bone -> (pitch about Y, roll about X, yaw about Z) in degrees, armature axes."""
    for k in pb.keys():
        M=ad.bones[k].matrix_local.to_3x3(); a=D.get(k,(0,0,0)); R_=Matrix.Rotation(math.radians(a[2]),3,'Z')@Matrix.Rotation(math.radians(a[1]),3,'X')@Matrix.Rotation(math.radians(a[0]),3,'Y'); pb[k].rotation_euler=(M.inverted()@R_@M).to_euler('XYZ'); pb[k].keyframe_insert('rotation_euler',frame=fr)
        if k=='pelvis': pb[k].location=M.inverted()@Vector(root); pb[k].keyframe_insert('location',frame=fr)
SIT=({'pelvis':(2,0,0),'spine':(11,-4,3),'head':(-2,5,-6),'thigh_l':(-96,5,3),'shin_l':(100,0,0),'foot_l':(-6,0,3),'thigh_r':(-91,-6,-5),'shin_r':(84,0,0),'foot_r':(5,0,-4)},(-.235,0,-.415))
F0,F1,F2=(100,165,235); ad_act=bpy.data.actions.new('sim'); ar.animation_data_create(); ar.animation_data.action=ad_act
def sitpose(fr,t): pose(fr,{k:tuple(q*t for q in a) for k,a in SIT[0].items()},(SIT[1][0]*t,0,SIT[1][2]*(t*.75+.25*t*t)))
def frac_(f): return float(sst(F0,F1,f))
for f in range(1,F2+1): sitpose(f,frac_(f))
# ---------------- blanket: flat sheet dropped on head and shoulders, front edge pulled together into the left hand
h=.026 if QUICK else .0142; nu,nv=int(BU/h)+1,int(BV/h)+1; uu,vv=np.meshgrid(np.linspace(-.5,.5,nu),np.linspace(0,1,nv),indexing='ij'); X0=.236; ZT=1.672
V=np.stack([X0-vv*BV,uu*BU,np.full_like(uu,ZT)+(Noise(9)(np.stack([uu*BU,vv*BV,uu*0],-1),4,2)-.5)*.012],-1).reshape(-1,3); FQ=[(i*nv+j,(i+1)*nv+j,(i+1)*nv+j+1,i*nv+j+1) for i in range(nu-1) for j in range(nv-1)]
c=obj('cloth',V,FQ,MB); 
def tgt(p,f):
    """Where a point fixed to a bone (given in the rest pose) is at frame f."""
    k,q=p; SC.frame_set(f); return np.array((ar.matrix_world@pb[k].matrix@ad.bones[k].matrix_local.inverted())@Vector(q))
PINS=[('crown',(0,.188),.030,('head',(.055,0,1.668)),30),('left',(.430,.012),.026,('spine',(.232,.036,1.236)),72),('right',(-.455,.012),.026,('spine',(.226,-.048,1.222)),72)]
g=c.vertex_groups.new(name='pin'); S2=np.stack([uu*BU,vv*BV],-1).reshape(-1,2)
for n_,(pu,pv_),r,tg,fe in PINS:
    ids=[int(i) for i in np.where(np.hypot(S2[:,0]-pu,S2[:,1]-pv_)<max(r,h*1.1))[0]]; g.add(ids,1.,'REPLACE'); gg=c.vertex_groups.new(name=n_); gg.add(ids,1.,'REPLACE'); st=np.array((X0-pv_,pu,ZT)); e=bpy.data.objects.new(n_,None); SC.collection.objects.link(e)
    for f in range(1,F2+1):
        t=float(sst(4,fe,f)); q=tgt(tg,f); w=st*(1-t)+q*t; 
        if n_!='crown': w=w+np.array((.06,(.16 if n_=='left' else -.16),0))*math.sin(math.pi*t)     # swing round the face, not through it
        e.location=w; e.keyframe_insert('location',frame=f)
        if n_!='crown': e.rotation_euler=(0,math.radians(70)*t,0); e.keyframe_insert('rotation_euler',frame=f)
    SC.frame_set(1); m=c.modifiers.new(n_,'HOOK'); m.object=e; m.vertex_group=n_; m.strength=1; bpy.context.view_layer.update(); m.matrix_inverse=e.matrix_world.inverted()@c.matrix_world
def collider(o,th=.008):
    m=o.modifiers.new('Collision','COLLISION'); o.collision.thickness_outer=th; o.collision.thickness_inner=.02; o.collision.cloth_friction=25; o.collision.damping=.6; o.collision.use_culling=False
for o,k in parts:
    if k!='footL' and k!='footR' and not o.name.startswith('handl'): collider(o,.017 if o.name.startswith('body') else .008)
fl=box((0,0,-.05),(5,5,.1),MD,0); collider(fl); 
cm=c.modifiers.new('Cloth','CLOTH'); q=cm.settings; q.quality=7; q.mass=.30*(h/.03)**2*3.0; q.air_damping=1.0; q.tension_stiffness=24; q.compression_stiffness=14; q.shear_stiffness=3.5; q.bending_model='ANGULAR'; q.bending_stiffness=.12; q.tension_damping=q.compression_damping=8; q.shear_damping=6; q.bending_damping=.4; q.vertex_group_mass='pin'; q.pin_stiffness=1.
k=cm.collision_settings; k.collision_quality=3; k.distance_min=.005; k.use_self_collision=True; k.self_distance_min=.0045; k.self_friction=8; cm.point_cache.frame_start=1; cm.point_cache.frame_end=F2
SC.frame_start,SC.frame_end=1,F2
def ev(o): d=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=d.to_mesh(); v=np.zeros(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); d.to_mesh_clear(); return v.reshape(-1,3)
def fr_at(t): return int(min(range(F0,F1+1),key=lambda f:abs(frac_(f)-t)))
KEYS={'STAND':F0-1,'Rise0':F2,'Rise1':fr_at(.86),'Rise2':fr_at(.68),'Rise3':fr_at(.50),'Rise4':fr_at(.32),'Rise5':fr_at(.15)}; want={}
for k,f in KEYS.items(): want.setdefault(f,[]).append(k)
CO={}; BO={}
for f in range(1,F2+1):
    SC.frame_set(f)
    if f%20==0: log('sim',f,ev(c).min(0).round(2).tolist(),ev(c).max(0).round(2).tolist())
    for k in want.get(f,()): CO[k]=ev(c).copy(); BO[k]={o.name:ev(o).copy() for o,_ in parts}
# ---------------- final blanket: thickness added the same way to every pose, so all poses share one topology
FA=np.array(FQ); nn=len(V); rim=[i*nv for i in range(nu)]+[(nu-1)*nv+j for j in range(1,nv)]+[i*nv+nv-1 for i in range(nu-2,-1,-1)]+[j for j in range(nv-2,0,-1)]
def thick(v,th=.0048):
    g_=v.reshape(nu,nv,3).copy()
    for _ in range(1): g_[1:-1,1:-1]=g_[1:-1,1:-1]*.6+.1*(g_[:-2,1:-1]+g_[2:,1:-1]+g_[1:-1,:-2]+g_[1:-1,2:])
    a=np.gradient(g_,axis=0); b=np.gradient(g_,axis=1); n=np.cross(a,b); n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9; n=-n if n[nu//2,int(.215/BV*nv),2]<0 else n; return np.concatenate([(g_+n*th*.5).reshape(-1,3),(g_-n*th*.5).reshape(-1,3)])
R_=[(rim[i],rim[(i+1)%len(rim)],rim[(i+1)%len(rim)]+nn,rim[i]+nn) for i in range(len(rim))]; bl=obj('blanket',thick(CO['STAND']),FQ+[tuple(k+nn for k in f[::-1]) for f in FQ]+R_,MB)
bm=bmesh.new(); bm.from_mesh(bl.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(bl.data); bm.free(); bpy.data.objects.remove(c)
uvb=np.concatenate([np.stack([(uu+.5)*.62,vv],-1).reshape(-1,2)]*2)
z=verts(bl)[:,2]; yb=verts(bl)[:,1]; hdw=sst(1.36,1.46,z); sp=sst(.88,1.12,z)*(1-hdw); rest=1-hdw-sp; sw=sst(.98,.45,z)*.60; side=sst(-.10,.10,yb); kn=sst(.55,.38,z); weigh(bl,{'head':hdw,'spine':sp,'pelvis':rest*(1-sw),'thigh_l':rest*sw*side*(1-.5*kn),'shin_l':rest*sw*side*.5*kn,'thigh_r':rest*sw*(1-side)*(1-.5*kn),'shin_r':rest*sw*(1-side)*.5*kn})
# ---- morph targets on every piece, then join
def keys(o,base,shapes):
    for m in [m for m in o.modifiers if m.type in('COLLISION','ARMATURE')]: o.modifiers.remove(m)
    setv(o,base); o.shape_key_add(name='Basis',from_mix=False)
    for k,v in shapes.items(): s=o.shape_key_add(name=k,from_mix=False); s.data.foreach_set('co',np.asarray(v,np.float32).ravel()); s.value=0
RK=['Rise%d'%i for i in range(6)]; keys(bl,thick(CO['STAND']),{k:thick(CO[k]) for k in RK})
for o,_ in parts: keys(o,BO['STAND'][o.name],{k:BO[k][o.name] for k in RK})
SC.frame_set(1); ar.animation_data_clear()
for p_ in pb: p_.rotation_euler=(0,0,0); p_.location=(0,0,0)
rest_=[o for o,_ in parts]
for o in rest_: o.parent=None
bl.parent=None; body=join(rest_,'bodyall'); unwrap(body,.006); ul=body.data.uv_layers.active; ul.name='UVMap'; a=np.zeros(len(body.data.loops)*2,np.float32); ul.data.foreach_get('uv',a); a=a.reshape(-1,2); a[:,0]=.630+a[:,0]*.37; ul.data.foreach_set('uv',a.ravel())
ul=bl.data.uv_layers.new(name='UVMap'); li=np.zeros(len(bl.data.loops),int); bl.data.loops.foreach_get('vertex_index',li); q=uvb[li]
ul.data.foreach_set('uv',q.astype(np.float32).ravel())
o=join([bl,body],'SM_FR_Survivor'); tri(o); log('tris',ntri(o),'keys',[k.name for k in o.data.shape_keys.key_blocks])
# bake on a stand-in: blanket laid out flat (its folds move, so none may be baked in), inside layer's UVs parked in a corner
tmp=dup(o); only(tmp); tmp.shape_key_clear(); v=verts(tmp); fv=V.copy(); fv[:,0]+=4.; fv[:,2]=1.; v[:nn]=fv; v[nn:2*nn]=fv+np.array((0,0,-.3)); setv(tmp,v)
a=np.zeros(len(tmp.data.loops)*2,np.float32); tmp.data.uv_layers['UVMap'].data.foreach_get('uv',a); li=np.zeros(len(tmp.data.loops),int); tmp.data.loops.foreach_get('vertex_index',li); a=a.reshape(-1,2); a[(li>=nn)&(li<2*nn)]=(.0002,.0002); tmp.data.uv_layers['UVMap'].data.foreach_set('uv',a.ravel())
bake(tmp,'Survivor',1024 if QUICK else 2048); mt=tmp.data.materials[0]; o.data.materials.clear(); o.data.materials.append(mt); o.data.polygons.foreach_set('material_index',np.zeros(len(o.data.polygons),int)); bpy.data.objects.remove(tmp)
def posed(key,name,views):
    kb=o.data.shape_keys.key_blocks[key]; v=np.zeros(len(o.data.vertices)*3,np.float32); kb.data.foreach_get('co',v); d=o.data.copy(); w=bpy.data.objects.new('p',d); SC.collection.objects.link(w); only(w); w.shape_key_clear(); setv(w,v.reshape(-1,3)); d.polygons.foreach_set('use_smooth',np.ones(len(d.polygons),bool)); preview([w],name,views=views,res=520,zoom=1.12); bpy.data.objects.remove(w)
posed('Rise0','Survivor_sit',((-8,14),(-55,10),(40,18))); posed('Basis','Survivor_stand',((-8,8),(-60,8),(150,12))); 
if QUICK: posed('Rise3','Survivor_mid',((-8,8),(-60,8),(150,12)))
# ---------------- export
o.name='SK_FR_Survivor'; o.parent=ar; m=o.modifiers.new('Armature','ARMATURE'); m.object=ar
def clip(name,length,fn):
    ar.animation_data_clear(); a=bpy.data.actions.new(name); ar.animation_data_create(); ar.animation_data.action=a; SC.frame_start=0; SC.frame_end=length
    for f in range(0,length+1): D,r=fn(2*math.pi*f/length); pose(f,D,r)
    only(ar); o.select_set(True); bpy.ops.export_scene.fbx(filepath=OUT+'/'+name+'.fbx',use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=True,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_simplify_factor=0,mesh_smooth_type='FACE'); log('EXPORT',name)
def idle(p): cough=max(0,math.sin(p-1.2))**10; return {'spine':(1.3*math.sin(2*p)+3.0*cough,.8*math.sin(p),0),'head':(1.0*math.sin(2*p+.8)+3.0*cough,-.9*math.sin(p),2*math.sin(p+.5)),'pelvis':(0,.4*math.sin(p),0)},(0,.004*math.sin(p),-.002-.004*cough)
def walk(p):
    D={}
    for sd,ph in (('_l',0.),('_r',math.pi)):
        q=p+ph; th=-17*math.sin(q)-4; kn=8+30*max(0,math.cos(q))**1.6; D['thigh'+sd]=(th,0,0); D['shin'+sd]=(kn,0,0); D['foot'+sd]=(-(th+kn)*.72+7*math.sin(q),0,0)
    D['pelvis']=(2,2.4*math.sin(p),4*math.sin(p)); D['spine']=(11+1.5*math.sin(2*p),-3.2*math.sin(p),-4*math.sin(p)); D['head']=(3+1.5*math.sin(2*p+1),1.6*math.sin(p+.4),1.5*math.sin(p)); return D,(0,.022*math.sin(p),-.020+.013*math.sin(2*p+.6))
only(ar); o.select_set(True); bpy.ops.export_scene.fbx(filepath=OUT+'/SK_FR_Survivor.fbx',use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=False,mesh_smooth_type='FACE'); log('EXPORT mesh tris',ntri(o))
clip('A_FR_Survivor_Idle',120,idle); clip('A_FR_Survivor_Walk',30,walk); done('Survivor')
