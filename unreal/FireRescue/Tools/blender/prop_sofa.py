"""Two-seat sofa, 1.70 x .86 x .90 m, burnt open at one end (+X, where the fire stands). Back towards -Y; front faces +Y in Blender (Unreal -Y). Pivot on the floor, centre.
Wooden frame and turned legs > foam > loose covers. Every cover is a cloth simulation lying on its own foam, cut a little too large, so slack and creases are real.
'tex' reuses the saved simulations; redo_<tag> repeats one of them."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from fr_bl import *; from fr_bl import _nd,_m; from kit_common import drop_islands
N=Noise(4); REUSE='tex' in A
C0=np.array((.74,.08,.50)); K0=np.array((1.,.8,.55)); RB=.57
def burn(P): return 1.-np.linalg.norm((P-C0)*K0,axis=-1)/RB+(N(P,4.5,4)-.5)*.80        # >0 cover gone, -.7 clean
T0_=np.array((-.725,.300,.650))                                                          # worn-through front corner of the good arm
def tear(P): return 1.-np.linalg.norm((P-T0_)*np.array((1.5,.50,1.)),axis=-1)/.034+(N(P+7,30,3)-.5)*2.8
def attr(k): return S(_nd('Attribute',attribute_name=k).outputs['Fac'])
def rest(): return S(_nd('Attribute',attribute_name='rest').outputs['Vector'])
def thread(P,s,k=0.): return noise(s,2,.5,(1,.06,1),k,P)*.5+noise(s,2,.5,(.06,1,1),k+3.,P)*.5
def heat(): return attr('brn')+(noise(26,5,.68,off=2.)-.5)*.30+(noise(7,5,.65,off=13.)-.5)*.26
def grime(c,k=1.):
    """What the fire did, from far to near: smoke film, yellowing, brown scorch, black char, ash."""
    b=heat(); u=ss(.15,.85,upz())
    c=cmul(c,1.0-k*(ss(.34,.68,noise(2.6,5,.62,off=11.))*.42+u*ss(-2.4,-.5,b)*.40)); c=mix(c,(.038,.029,.020),(ss(.42,.70,noise(5.5,6,.66,off=23.))*.50+u*.10)*k)
    c=mix(c,(.020,.017,.015),u*ss(.55,.68,noise(42,4,.65,off=17.))*ss(-1.5,-.5,b)*.55*k)                       # soot flakes on what faces up
    c=mix(c,cmul(c,.30),ss(.78,.25,cav(.07))*.75)                                                               # dirt and shade in seams and under things
    c=mix(c,cmul(c,.45),ss(-1.25,-.50,b)*.85); c=mix(c,(.024,.0145,.009),ss(-.80,-.42,b)*.88); c=mix(c,(.006,.0045,.004),ss(-.52,-.26,b)*.97); c=mix(c,(.0035,.0033,.0032),ss(-.36,-.12,b))
    return mix(c,mix((.115,.108,.100),(.042,.039,.037),noise(60,5,.7,off=5.)),ss(-.16,.10,b)*ss(.54,.74,noise(30,6,.72,off=8.))*(.12+u*.60)),b
def f_cover():
    R=rest(); u,v,_=sep(R); w=thread(R,210.); n=noise(3.2,4,off=1.); c=mix((.050,.060,.042),(.031,.038,.028),n); q=u+(noise(4,3,.5,off=61.)-.5)*.022; t=ab(frac(q/.124)-.5)*.124      # 12.4 cm repeat: wide cream band, thin rust line each side, hairline between
    c=mix(c,(.160,.130,.084),ss(.0135,.0115,t)*.92); c=mix(c,(.075,.030,.019),ss(.0045,.0032,ab(t-.0215))*.9); 
    c=cmul(c,.70+w*.60)
    wear=(edge(.02)*.40+ss(.46,.66,noise(8,5,.66,off=3.))*.55).sat(); c=mix(c,(.110,.098,.070),wear*.70)          # nap rubbed off where people sit and lean
    st=noise(3.6,5,.6,off=31.); c=mix(c,cmul(c,.50),(ss(.555,.57,st)*ss(.66,.57,st)*.65+ss(.57,.68,st)*.42))                    # old spills with a darker rim
    tr=attr('tr'); c=mix(c,(.27,.245,.18),ss(-.55,-.05,tr)*ss(.42,.52,noise(150,2,.5,(1,.2,1)))*.8)                            # frayed warp round the tear
    c,b=grime(c); ch=ss(-.2,.0,b); sm=attr('sm'); ga=noise(1,3,.55,(62.,62.,20.),70.)*ss(.075,.0,sm); cr=ss(.045,.0,ab(noise(5.5,3,.5,(1,.45,1),33.)-.5))*ss(.42,.60,noise(4,3,off=44.)); c=cmul(c,1.0-cr*.30-ss(.35,.62,ga)*.20-ss(.016,.004,sm)*.45)
    return c,.97,ss(-.62,-.28,b)*.85,(w-.5)*.0011*(1.0-ch)+noise(75,3)*.0007+noise(24,3,.6,(1,.5,1),off=9.)*.0022+ch*noise(85,4)*.0025+ga*.0060-cr*.0030
def f_pipe():
    x,y,z=sep(pos()); c=mix((.085,.052,.032),(.055,.036,.025),noise(30,4)); c=mix(c,(.20,.165,.115),ss(.52,.66,noise(38,4,off=5.))*.55); c,b=grime(c); return c,.95,ss(-.62,-.28,b)*.85,sin((x+y+z)*1500.)*.0002
def f_foam():
    b=heat(); n=noise(40,5,.65); h=vor(26,'DISTANCE_TO_EDGE',off=2.); c=mix((.150,.095,.038),(.060,.036,.017),noise(28,5,.7)); c=mix(c,(.020,.011,.006),ss(-.75,-.45,b)); c=mix(c,mix((.0028,.0026,.0025),(.008,.0074,.007),n),ss(-.50,-.20,b))      # yellow, brown, then a black melted crust
    c=mix(c,cmul(c,.35),ss(.75,.3,cav(.05))*.7); c=mix(c,(.105,.099,.092),ss(.60,.74,noise(24,6,.7,off=4.))*ss(.4,.95,upz())*ss(.10,.32,b)*.45); k=ss(.02,.16,b); return c,.97,ss(-.45,-.10,b)*.88,noise(330,2)*.0007+n*.004+k*(ss(0.,.06,h)*.0016+noise(19,6,.7)*.008)
def f_wood():
    b=heat(); g=noise(26,5,.6,st=(.12,1,1)); a=vor(34,'DISTANCE_TO_EDGE',(.45,1,1),off=3.); c=mix((.155,.092,.044),(.080,.046,.024),g); k=ss(-.45,-.12,b); c=mix(c,(.030,.017,.010),ss(-.75,-.35,b)*.85); c=mix(c,mix((.0065,.006,.0058),(.024,.021,.019),ss(0.,.16,a)*.55+g*.35),k)
    c=mix(c,(.125,.118,.110),(edge(.006)*.45+ss(.62,.76,noise(38,5,.7,off=6.))*ss(.2,.9,upz())*.8).sat()*ss(.0,.35,b)); c=mix(c,cmul(c,.4),ss(.7,.25,cav(.05))*.7*(1.0-k)); return c,.62+k*.35,k*.88,k*ss(0.,.13,a)*.0042+g*.0008
def f_leg(): n=noise(30,4,.6,st=(1,1,.12)); c=mix((.085,.040,.018),(.045,.021,.011),n); c=mix(c,(.20,.135,.075),(edge(.005)*ss(.42,.55,noise(45,4))).sat()*.8); c,b=grime(c,.7); return c,.40+n*.2+ss(-.4,0.,b)*.4,0.,n*.0004
def f_steel(): n=noise(70,4); return mix(mix((.030,.018,.013),(.012,.010,.009),n),(.05,.045,.04),ss(.58,.72,noise(50,3,off=3.))*.5),.72,.35,n*.0004
def f_web(): x,y,z=sep(pos()); n=noise(20,4); c=mix((.150,.110,.062),(.085,.060,.034),n); c,b=grime(c); return c,.95,ss(-.62,-.28,b)*.85,(sin(x*900.)*sin(y*900.)+sin(z*900.))*.0003+n*.002
def f_dark(): return mix((.012,.011,.010),(.020,.018,.016),noise(9,3)),.97,0.,None
MC,MP,MF,MW,ML,MS,MB,MD=[mat(a,b) for a,b in (('cv',f_cover),('pp',f_pipe),('fm',f_foam),('wd',f_wood),('lg',f_leg),('st',f_steel),('wb',f_web),('dk',f_dark))]
# ---------------- tools
def setrest(o,r): a=o.data.attributes.get('rest') or o.data.attributes.new('rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.asarray(r,np.float32).ravel())
def getrest(o): v=np.zeros(len(o.data.vertices)*3,np.float32); o.data.attributes['rest'].data.foreach_get('vector',v); return v.reshape(-1,3)
def thin(o,t):
    """Fewer triangles; the pattern coordinates are carried over from the full mesh."""
    v0,r0=verts(o),getrest(o); dec(o,t); from_=verts(o); from mathutils.kdtree import KDTree; k=KDTree(len(v0)); [k.insert(p,i) for i,p in enumerate(v0)]; k.balance(); R=[]
    for p in from_: q=k.find_n(p,3); w=np.array([1/(d+1e-5) for _,_,d in q]); R.append((r0[[i for _,i,_ in q]]*w[:,None]).sum(0)/w.sum())
    setrest(o,R); return o
def keep(o,fn):
    bm=bmesh.new(); bm.from_mesh(o.data); C=np.array([f.calc_center_median() for f in bm.faces]); M=np.array([f.normal for f in bm.faces]); k=fn(C,M); bmesh.ops.delete(bm,geom=[f for f,q in zip(list(bm.faces),k) if not q],context='FACES'); bm.to_mesh(o.data); bm.free(); return o
def normals(o): return np.array([q.normal[:] for q in o.data.polygons]),np.array([q.center[:] for q in o.data.polygons])
def eat(o,at,am=.12,curl=.016,torn=False):
    bm=bmesh.new(); bm.from_mesh(o.data); C=np.array([f.calc_center_median() for f in bm.faces])
    if not len(C): bm.free(); return o
    k=burn(C)+(N(C+3,14,3)-.5)*am*1.3+(N(C+8,40,2)-.5)*am*.5>at
    if torn: k|=tear(C)>0
    old={v for v in bm.verts if v.is_boundary}; bmesh.ops.delete(bm,geom=[f for f,q in zip(list(bm.faces),k) if q],context='FACES'); drop_islands(bm); J=Noise(77); B=[v for v in bm.verts if v.is_boundary and v not in old]
    for it in range(4):
        q={v:[e.other_vert(v).co.copy() for e in v.link_edges if e.is_boundary] for v in B}
        for v,l in q.items():
            if len(l)==2: v.co=v.co*.4+(l[0]+l[1])*.3
    for v in B: p=np.array(v.co); v.co+=Vector([J(p+z,45,2)-.5 for z in (0,5.1,9.7)])*curl+v.normal*curl*.35
    bm.to_mesh(o.data); bm.free(); return o
def drape(o,core,n,tag,pin=None,grow=.03,bend=.3,press=0.,mass=.010,ten=18.):
    f=OUT+'/sim_%s.npy'%tag
    if REUSE and 'redo_'+tag not in A and os.path.exists(f):
        v=np.load(f)
        if len(v)==len(o.data.vertices): return setv(o,v)
    c=core.modifiers.new('Collision','COLLISION'); core.collision.thickness_outer=.003; core.collision.cloth_friction=8.
    m=o.modifiers.new('Cloth','CLOTH'); q=m.settings; q.quality=7; q.mass=mass; q.tension_stiffness=q.compression_stiffness=ten; q.shear_stiffness=ten*.35; q.bending_stiffness=bend; q.tension_damping=q.compression_damping=8; q.air_damping=2.5; q.shrink_min=-grow
    if press: q.use_pressure=True; q.uniform_pressure_force=press
    if pin is not None: g=o.vertex_groups.new(name='pin'); g.add([int(i) for i in pin],1.,'REPLACE'); q.vertex_group_mass='pin'; q.pin_stiffness=.6
    s=m.collision_settings; s.collision_quality=3; s.distance_min=.003; s.use_self_collision=True; s.self_distance_min=.004; m.point_cache.frame_start=1; m.point_cache.frame_end=n; SC.frame_start,SC.frame_end=1,n
    for k in range(1,n+1): SC.frame_set(k)
    d=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=d.to_mesh(); v=np.zeros(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); d.to_mesh_clear(); o.modifiers.clear(); core.modifiers.clear(); SC.frame_set(1); v=v.reshape(-1,3); np.save(f,v); log('sim',tag,v.min(0).round(3),v.max(0).round(3)); return setv(o,v)
def arcl(P,n):
    P=np.array(P,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; t=np.linspace(0,d[-1],n); return np.stack([np.interp(t,d,P[:,i]) for i in range(P.shape[1])],-1),t
def grid(V,R,m,name):
    nu,nv=V.shape[:2]; F=[(i*nv+j,(i+1)*nv+j,(i+1)*nv+j+1,i*nv+j+1) for i in range(nu-1) for j in range(nv-1)]; o=obj(name,V.reshape(-1,3),F,m); setrest(o,R.reshape(-1,3)); return o
def ring(ids,o,r=.0056,close=True,m=5):
    v=verts(o); SEAMS.append(v[ids]); c=v.mean(0); p=v[ids]+(v[ids]-c)*.010
    for _ in range(2):
        q=(np.roll(p,1,0)+2*p+np.roll(p,-1,0))/4; p=q if close else np.vstack([p[:1],q[1:-1],p[-1:]])
    p=p[::3]; return eat(tube(list(p)+([p[0]] if close else []),r,MP,m,1),.0,.12,.004)
SEAMS=[]
def seam(P):
    from mathutils.kdtree import KDTree
    A_=np.concatenate(SEAMS); k=KDTree(len(A_)); [k.insert(p,i) for i,p in enumerate(A_)]; k.balance(); return np.array([k.find(p)[2] for p in P])
L=[]; Q=20 if QUICK else 40
# ---------------- loose cushions
def cushion(c,s,R,k,shape,tag,tris,hide):
    c,s,R=np.array(c,float),np.array(s,float),np.array(R); hz=s[2]/2; hx,hy=s[0]/2,s[1]/2; J=Noise(k+90)
    def stuffed(v,d):
        """Box to stuffed cushion: the crown rises from the seam, the sides belly out, corners pull in."""
        v=v.copy(); x,y,z=v.T; a,b=np.clip(np.abs(x)/hx,0,1),np.clip(np.abs(y)/hy,0,1); q=(1-a**3.2)*(1-b**3.2); t=np.clip(z/hz,-1,1); m=np.sqrt(np.clip(1-t*t,0,1)); o=v.copy()
        o[:,2]=z*(1-.10*(a*b)**6)+np.sign(z)*(np.abs(t)>.8)*np.sqrt(np.clip(q,0,1))*shape.crown; o[:,0]+=np.sign(x)*(a>.93)*m*.020*(1-b**6); o[:,1]+=np.sign(y)*(b>.93)*m*.020*(1-a**6)
        cr=(a*b)**10; o[:,0]-=np.sign(x)*cr*.020; o[:,1]-=np.sign(y)*cr*.020; o=shape(o); n=o/np.linalg.norm(o/np.array((hx,hy,hz)),axis=1)[:,None]*0; return o*(1-d/np.array((hx,hy,hz)))
    core=box((0,0,0),tuple(s),MF,.012,None,2,cuts=26); hc=hide(*normals(core)); setv(core,stuffed(verts(core),.0045)); place(core,tuple(c),Matrix(R.tolist()))
    o=box((0,0,0),tuple(s),MC,.010,None,1,cuts=Q); ho=hide(*normals(o)); v=verts(o); setrest(o,np.stack([v[:,0]+.031+.02*k,v[:,1]+np.sign(v[:,1])*np.abs(v[:,2]),v[:,2]],-1)); v0=v.copy(); rs=[]
    for sg in (1,-1):                                            # the two sewn edges
        P=[]
        for a,b in (((hx,-hy),(hx,hy)),((hx,hy),(-hx,hy)),((-hx,hy),(-hx,-hy)),((-hx,-hy),(hx,-hy))):
            m=int(max(abs(a[0]-b[0]),abs(a[1]-b[1]))/.014); P+=[(a[0]+(b[0]-a[0])*i/m,a[1]+(b[1]-a[1])*i/m,sg*hz) for i in range(m)]
        I=[int(np.argmin(np.linalg.norm(v-p,axis=1))) for p in P]; rs.append([a for i,a in enumerate(I) if a!=I[i-1]])
    setv(o,(R@stuffed(v,0.).T).T+c); pin=sorted({i for q in rs for i in q}); drape(o,core,34,tag,pin,grow=.022,bend=.30,press=.35)
    # broad soft folds only (wider than the mesh is fine); the small creases are in the maps
    d=np.min(np.stack([hx-np.abs(v0[:,0]),hy-np.abs(v0[:,1])]),0); e=sst(.0,.07,d); w=J(v0,3.5,2)-.5; a=np.arctan2(v0[:,1]-shape.dy,v0[:,0]-shape.dx); l=np.hypot(v0[:,0]-shape.dx,v0[:,1]-shape.dy); f=.0065*np.sin(a*5+w*10+k)*sst(.07,.17,l)*sst(.34,.22,l)*J(v0+5,4,2)*2+(J(v0+11,8,2)-.5)*.010; v=verts(o); setv(o,v+norms(o)*(f*e*(v0[:,2]>hz*.6))[:,None]); mod(o,'SMOOTH',factor=.5,iterations=2)
    pip=[ring(q,o) for q in rs]; keep(o,lambda C,M:~ho); thin(o,tris); eat(o,.0,.16)
    bpy.data.objects.remove(core); out=[o]+pip
    if c[0]>0:
        e=np.abs(R)@(s/2)+.05; F=Field(c-e,c+e,.0085); P=F.P; q=(P-c)@R; b=burn(P); n1,n2=N(P+31,13,3)-.5,N(P+47,38,2)-.5; h=shape(np.stack([q[...,0].ravel(),q[...,1].ravel(),np.full(q[...,0].size,.05)],-1))[:,2].reshape(b.shape)-.05
        F.d=F.box(c,tuple(s/2-np.array((.012,.012,.006))),.03,R); F.d=np.maximum(F.d,q[...,2]-(hz+.008+h)); melt=sst(-.10,.35,b)
        F.d=np.maximum(F.d,(b-.27+n1*.62+n2*.16)*.30); F.d=np.maximum(F.d,np.abs(q[...,2]+.02*melt)-(hz+.02)*(1-.30*melt)-n1*.02); F.d=np.maximum(F.d,(-.42-b)*.4); F.d+=n2*.009+n1*.014*melt
        out.append(eat(F.mesh('fo',MF,1300),9.,0.))
    return out
class seat:
    def __init__(s,dx,dy,sag,crown=.030): s.dx,s.dy,s.sag,s.crown=dx,dy,sag,crown
    def __call__(s,v):
        v=v.copy(); x,y,z=v.T; up_=(z>.03); v[:,2]-=up_*(s.sag*np.exp(-((x-s.dx)/.19)**2-((y-s.dy)/.17)**2)+.014*np.exp(-((x-s.dx)/.22)**2-((y-.31)/.08)**2)); v[:,1]+=(y>.2)*np.exp(-(z/.05)**2)*.010; return v
class back:
    dx=.03
    def __init__(s,lean,cr,dy=.03,crown=.050): s.lean,s.cr,s.dy,s.crown=lean,cr,dy,crown
    def __call__(s,v):
        v=v.copy(); x,y,z=v.T; h=y/.44+.5; v[:,2]*=1.16-.34*h; v[:,2]-=(z>.03)*s.cr*np.exp(-((x-s.dx)/.17)**2-((y-s.dy)/.10)**2); v[:,1]-=.022*sst(.5,1.,h)*np.exp(-((x-.04)/.2)**2); v[:,0]+=s.lean*h; return v      # filling slid down, a head's hollow
R1=lambda x,z=0,y=0: np.array(rotm('X',x)@rotm('Y',y)@rotm('Z',z))
hs=lambda M,C:(M[:,2]<-.8)|(M[:,1]<-.8)
hb=lambda M,C:(M[:,2]<-.8)&(C[:,1]<.12)|(M[:,1]<-.8)
L+=cushion((-.346,.085,.383),(.688,.680,.135),R1(-1.5,-1.2,-.6),0,seat(.02,.03,.036),'seat0',4200,hs)
L+=cushion((.342,.080,.381),(.688,.675,.135),R1(-1.5,1.,.8),1,seat(.0,.0,.026),'seat1',3700,hs)
L+=cushion((-.340,-.205,.655),(.668,.430,.135),R1(-73,181.,2.2),2,back(-.018,.026),'back0',3700,hb)
L+=cushion((.338,-.195,.645),(.668,.425,.130),R1(-71,179.,-2.6),3,back(.012,.018),'back1',3400,hb)
# ---------------- the good arm: foam roll, cover pulled over it, gathered front panel
def aprof(o=0.):
    cx,cz,r=.762,.578,.088+o; P=[(cx-r,.29),(cx-r,.45)]+[(cx+r*math.cos(math.radians(a)),cz+r*math.sin(math.radians(a))) for a in np.linspace(180,-48,30)]+[(.800+o,.475),(.808+o,.42),(.806+o,.13)]; return P
F=Field((-.90,-.46,.08),(-.62,.46,.72),.010); F.d=F.box((-.744,0,.335),(.064,.405,.225),.03); F.add(F.cap((-.762,-.330,.578),(-.762,.318,.572),.082,.082),.02); y_=F.P[...,1]; F.d+=(.016*np.exp(-((y_-.12)/.15)**2)+.010*np.exp(-((y_+.18)/.09)**2))*sst(.56,.62,F.P[...,2])+(N(F.P,7,2)-.5)*.010      # leaned flat
acore=F.mesh('ac',MF,5200)
nu,nv=(30,30) if QUICK else (62,56); p,t=arcl(aprof(.006),nu); yy=np.linspace(-.40,.412,nv); V=np.zeros((nu,nv,3)); Rr=np.zeros((nu,nv,3))
for i in range(nu): V[i,:,0]=-p[i,0]; V[i,:,1]=yy; V[i,:,2]=p[i,1]; Rr[i,:,0]=yy+.02; Rr[i,:,1]=t[i]
arm=grid(V,Rr,MC,'arm'); I=np.arange(nu*nv).reshape(nu,nv); drape(arm,acore,44,'arm',np.unique(np.r_[I[:2].ravel(),I[-2:].ravel(),I[:,-1],I[:,0]]),.038,.16)
fr_=verts(arm)[I[:,-1]]; SEAMS.append(fr_); L.append(eat(tube(fr_[::2]+np.array((0,.004,0)),.0060,MP,6,1),.0,.12,.004))
ax_=np.array([(-.744 if q[2]<.47 else -.744-.018*sst(.47,.56,q[2]),0,min(q[2],.578)) for q in fr_]); V=np.zeros((nu,7,3)); Rr=V.copy()
for j,k in enumerate(np.linspace(1,0,7)): V[:,j]=ax_*(1-k)+fr_*k; V[:,j,1]=.412+.014*(1-k**3)+(N(V[:,j]*[1,0,1]+j*.0,16,2)-.5)*.010*(1-k)+.0035*np.sin(t*150)*sst(.45,.52,V[:,j,2])*k*(1-k)*4
Rr[...,0]=-V[...,0]+.045; Rr[...,1]=V[...,2]; L+=[eat(thin(arm,2700),.0,.16,.012,True),eat(grid(V,Rr,MC,'afr'),.0,.1)]
keep(acore,lambda C,M:np.linalg.norm((C-T0_)*[1,.7,1],axis=1)<.13); L.append(acore)
# ---------------- back: foam, cover over the top roll
F=Field((-.76,-.50,.26),(.76,-.18,.93),.0115); F.d=F.box((0,-.335,.58),(.695,.050,.27),.03,rotm('X',9)); F.add(F.cap((-.68,-.392,.835),(.68,-.398,.828),.054),.03); F.d+=(N(F.P,5,3)-.5)*.018+.012*np.exp(-((F.P[...,0]+.25)/.16)**2)*sst(.82,.87,F.P[...,2]); bcore=F.mesh('bc',MF,5200)
q=[(-.262,.36),(-.325,.77)]+[(-.392+.063*math.cos(math.radians(a)),.832+.063*math.sin(math.radians(a))) for a in np.linspace(5,180,14)]+[(-.452,.74),(-.440,.60)]
nu,nv=(16,50) if QUICK else (40,100); p,t=arcl(q,nu); xx=np.linspace(-.70,.70,nv); V=np.zeros((nu,nv,3)); Rr=np.zeros((nu,nv,3)); bul=sst(.72,.66,np.abs(xx))
for i in range(nu): V[i,:,0]=xx; V[i,:,1]=p[i,0]; V[i,:,2]=p[i,1]; Rr[i,:,0]=xx+.031; Rr[i,:,1]=t[i]
bk=grid(V,Rr,MC,'bk'); I=np.arange(nu*nv).reshape(nu,nv); drape(bk,bcore,40,'bk',np.unique(np.r_[I[0],I[-1],I[:,0],I[:,-1]]),.034,.16)
for j,s in ((0,-1),(-1,1)):                                      # closed ends of the top roll
    e=verts(bk)[I[:,j]]; c=np.array((e[0,0]-s*.0,-.385,.80)); W=np.zeros((nu,4,3)); 
    for a,k in enumerate((1,.7,.35,0)): W[:,a]=c*(1-k)+e*k; W[:,a,0]+=s*.012*(1-k)
    L.append(eat(grid(W,W[...,[1,2,0]],MC,'be'),.0,.1))
L.append(eat(thin(keep(bk,lambda C,M:(C[:,2]>.52)),2000),.0,.18)); L.append(eat(keep(bcore,lambda C,M:(burn(C)>-.24)&(M[:,1]>-.8)),.26,.3,.02))
# ---------------- front border under the seat, deck
nv,nu=(40,8) if QUICK else (84,13); xx=np.linspace(-.712,.690,nv); zz=np.linspace(.318,.128,nu); V=np.zeros((nu,nv,3)); Rr=V.copy()
for i in range(nu): V[i,:,0]=xx; V[i,:,2]=zz[i]-.007*np.cos(xx*2.2)*(zz[i]<.2); V[i,:,1]=.398+.010*math.sin(math.pi*i/(nu-1)); Rr[i,:,0]=xx+.031; Rr[i,:,1]=zz[i]
g=V.copy(); V[...,1]+=(N(g*[1,0,.35]+3,9,3)-.5)*.018+.005*np.sin(g[...,0]*38+N(g,4,2)*9+g[...,2]*24)*sst(.42,.6,N(g+9,3,2)); bd=grid(V,Rr,MC,'bd'); L.append(eat(thin(bd,1100),-.02,.16))
for z0,k in ((.318,0),(.128,1)): e=V[0 if k==0 else -1,::2]; L.append(eat(tube(e+np.array((0,.005,0)),.0058,MP,6,1),-.02,.12,.004))
dk=sheet(40,22,lambda u,v:((u-.5)*1.37,-.30+v*.70,.312-.02*np.sin(u*np.pi)*np.sin(v*np.pi)),MB,name='dk'); warp(dk,5,8,.012); L.append(keep(eat(dk,.10,.35,.03),lambda C,M:C[:,0]>-.05))
L.append(sheet(8,6,lambda u,v:((u-.5)*1.45-.05,-.36+v*.72,.133+u*0),MD,name='du'))
# ---------------- frame, burnt bare at the fire's end; legs
def beam(c,sz,r=(0,0,0),k=0,cuts=9,m=MW,w=.005):
    b=box((0,0,0),sz,m,.0035,None,1,cuts=cuts); warp(b,k,9,w); place(b,c,euler(*r)); v=verts(b); e=sst(.05,.55,burn(v))[:,None]; a=np.array(c); d=v-a; ax=(euler(*r).to_4x4()@Vector([1. if s==max(sz) else 0. for s in sz])); ax=np.array(ax); l=(d@ax)[:,None]*ax; return setv(b,a+l+(d-l)*(1-.38*e*(.4+N(v,14,2)[:,None])))      # thinner the longer it burnt
L+=[beam((.0,.378,.172),(1.60,.026,.085),k=1,cuts=16),beam((.10,-.40,.172),(1.42,.028,.085),k=2),beam((.785,0,.175),(.028,.74,.085),k=3),beam((.782,.372,.375),(.046,.036,.44),(-2,1.5,0),5),beam((.775,-.385,.46),(.046,.040,.66),(5,0,0),4),beam((.775,-.03,.560),(.075,.72,.024),(-3,5,1),8),beam((.795,-.02,.36),(.012,.70,.075),(1.5,-3,0),9),beam((.36,-.425,.800),(.86,.026,.070),(8,2.5,-.5),6),beam((.36,-.400,.415),(.84,.026,.055),(4,-.5,0),7),beam((.235,-.415,.60),(.040,.024,.40),(6,-2,0),11,8),beam((.30,.0,.165),(.036,.74,.05),k=12,cuts=10),beam((.56,.20,.285),(.022,.34,.034),(24,12,38),13,10)]
prof=[(.0,0),(.0125,0),(.0145,.006),(.0150,.012),(.0200,.045),(.0255,.075),(.0285,.088),(.0240,.096),(.0300,.103),(.0315,.128),(.0,.130)]
for x in (-.735,.735):
    for y in (-.345,.350): L.append(lathe(prof,ML,12,Matrix.Translation((x,y,0))@Matrix.Rotation(math.radians(3 if x>0 else -2),4,'Y')))
G=np.random.default_rng(5)
for i in range(4):                                               # coil springs of the seat, tired and leaning, some pressed flat
    for j in range(4):
        cx,cy=.27+i*.125,-.22+j*.155; h=G.uniform(.07,.155); tl=G.normal(0,.030,2); n=28; t=np.linspace(0,1,n); r=.034+.020*np.abs(t-.5)*2; L.append(tube([(cx+a_*math.cos(a)+tl[0]*u,cy+a_*math.sin(a)+tl[1]*u,.165+u*h) for u,a_,a in zip(t,r,t*4.3*2*math.pi)],.0022,MS,3,1))
for i,y in enumerate((-.20,.02,.22)): w=sheet(26,3,lambda u,v,y=y:(.05+u*.73,y+(v-.5)*.050+.01*np.sin(u*9),.150-.022*np.sin(u*np.pi)),MB,name='wb'); warp(w,20+i,12,.006); L.append(eat(w,.45,.5,.02))
for o in L:
    if len(o.data.polygons): pass
L=[o for o in L if len(o.data.polygons)]; cnt={}
for o in L: cnt[o.name.split('.')[0]]=cnt.get(o.name.split('.')[0],0)+ntri(o)
log('tris by part',cnt)
for o in L:
    if 'rest' not in o.data.attributes: setrest(o,verts(o))
o=join(L,'SM_FR_Sofa'); v=verts(o)
for k,f in (('brn',burn),('tr',tear),('sm',seam)): a=o.data.attributes.new(k,'FLOAT','POINT'); a.data.foreach_set('value',f(v).astype(np.float32))
bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.dissolve_degenerate(bm,edges=bm.edges,dist=1e-5); bm.to_mesh(o.data); bm.free(); tri(o); unwrap(o,.002,66); fl=box((0,0,-.01),(3,2,.02),MD,0); log('unwrapped',ntri(o)); bake(o,'Sofa',1024 if QUICK else 2048); bpy.data.objects.remove(fl)
VW=((-124,24),(-90,20),(-50,24),(-100,44)); preview([o],'Sofa',views=VW,res=640,zoom=1.35,sm=24,ev=.9)
for k in ('rest','brn','tr','sm'):
    if k in o.data.attributes: o.data.attributes.remove(o.data.attributes[k])
export(o); done('Sofa')
