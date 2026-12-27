"""Single bed 205 x 100 cm with a bent-tube steel frame, slept in and left in a hurry. Head at +X, room side (and the fire's side) at -Y, wall at +Y. Pivot on the floor, centre.
Mattress with sag > loose sheet > lumpy pillow > wool blanket thrown back: sheet, pillow and blanket are cloth simulations lying on each other. 'tex' reuses the saved simulations."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from fr_bl import *; from fr_bl import _nd,_m; from kit_common import drop_islands
N=Noise(7); REUSE='tex' in A
C0=np.array((-1.0,-.56,.44))                                    # the corner that caught fire: foot end, room side
def burn(P): d=(P-C0)*np.array((1.,1.25,.75)); return 1.-np.linalg.norm(d,axis=-1)/.50+(N(P,6,4)-.5)*.95      # >0 burnt, about -.6 clean
def burn_node():
    x,y,z=sep(pos()); d=_m('SQRT',(x-C0[0])**2.+((y-C0[1])*1.25)**2.+((z-C0[2])*.75)**2.); return 1.0-d/.50+(noise(6,6,.66,off=2.)-.5)*.95
def rest():
    n=_nd('Attribute',attribute_name='rest'); return S(n.outputs['Vector'])
def grime(c,k,top=1.):
    """Smoke dirt, scorch, char and ash shared by everything on the bed. k = how easily it stains."""
    b=burn_node(); u=ss(.15,.85,upz())
    c=cmul(c,1.0-k*(ss(.35,.72,noise(2.4,5,.6,off=11.))*.34+u*top*.18))                                         # smoke settled from above, in clouds
    c=mix(c,(.022,.019,.017),u*ss(.56,.70,noise(38,4,.65,off=17.))*.45*k)                                        # soot flakes
    c=mix(c,cmul(c,.33),ss(.75,.25,cav(.07))*.75)                                                                # dirt and shade where layers touch
    c=mix(c,cmul(c,.55),ss(-.75,-.25,b)*.8); c=mix(c,(.052,.033,.019),ss(-.42,-.16,b)*.80); c=mix(c,(.026,.017,.011),ss(-.22,-.05,b)*.95); c=mix(c,(.0085,.0078,.0072),ss(-.10,.06,b))      # yellowed, brown, black
    return mix(c,mix((.105,.100,.093),(.040,.038,.036),noise(60,5,.7,off=5.)),ss(.0,.35,b)*ss(.50,.72,noise(34,6,.72,off=8.))*(.15+u*.6)),b
def thread(P,s,k=0.): return noise(s,2,.5,(1,.05,1),k,P)*.5+noise(s,2,.5,(.05,1,1),k+3.,P)*.5
def f_sheet():
    R=rest(); u,v,_=sep(R); n=noise(3,4,off=2.); w=thread(R,260.); c=mix((.41,.385,.335),(.33,.30,.25),n)
    st=noise(3.4,5,.6,off=31.); c=mix(c,(.235,.185,.105),ss(.56,.60,st)*ss(.70,.60,st)*.40+ss(.60,.74,st)*.16)      # old tide marks
    h=ab(ab(v)-.592); c=mix(c,cmul(c,.62),ss(.0035,.0012,h)*.7); c=cmul(c,.86+w*.28); c,b=grime(c,.85); return c,.93,0.,w*.0006+noise(60,3)*.0004+ss(.006,.0,h)*-.0007+ss(-.1,.1,b)*noise(80,3)*.003
def f_pillow():
    R=rest(); u,v,_=sep(R); w=thread(R,260.,7.); s=ss(.25,.55,sin(v*165.)); c=mix((.36,.335,.30),(.27,.25,.22),noise(4,4,off=6.)); c=mix(c,(.135,.165,.185),s*.62)      # washed-out blue stripe, does not match the sheet
    d=noise(5,4,off=44.); c=mix(c,(.215,.155,.075),ss(.30,.05,_m('SQRT',(u-.02)**2.+(v*1.2)**2.)+(d-.5)*.22)*.42); e=mx(ab(u)-.335,ab(v)-.215); c=mix(c,cmul(c,.6),ss(.004,.0,ab(e+.012))*.6)
    c=cmul(c,.86+w*.28); c,b=grime(c,.80); return c,.92,0.,w*.0006+noise(55,3)*.0005-ss(.005,.0,ab(e+.012))*.0008
def f_blanket():
    R=rest(); u,v,_=sep(R); w=thread(R,150.,2.); fz=noise(420,2,off=9.); n=noise(3,5,off=14.); c=mix((.078,.090,.096),(.050,.059,.064),n)
    for a,q,t in ((.60,.030,(.27,.235,.170)),(.525,.012,(.120,.042,.027)),(.48,.007,(.27,.235,.170)),(-.60,.030,(.27,.235,.170)),(-.525,.012,(.120,.042,.027))): c=mix(c,t,ss(q+.0025,q-.0025,ab(u-a)+(w-.5)*.004)*.88)
    ed=mx(ab(u)-.805,ab(v)-.675); wh=ss(-.013,-.010,ed); c=mix(c,(.23,.20,.15),wh*(.35+.4*ss(.3,.6,sin((u+v)*420.))))                # whipped edge
    c=cmul(c,.62+w*.55+fz*.22); pl=ss(.60,.72,noise(75,3,off=19.)); c=mix(c,(.17,.18,.18),pl*.22)                                      # pilling, felted wear
    c,b=grime(c,.75); return c,.97,0.,w*.0016+fz*.0005+pl*.0008+wh*.0012+ss(-.1,.1,b)*noise(70,3)*.004
def f_mat():
    x,y,z=sep(pos()); t=ss(.55,.75,sin(y*230.+x*2.))*ss(.42,.46,z)+ss(.55,.75,sin(x*230.))*ss(.46,.42,z); c=mix((.34,.30,.225),(.27,.225,.155),noise(4,5)); c=mix(c,(.095,.115,.150),t.sat()*.7); c=mix(c,(.17,.115,.055),ss(.55,.70,noise(3.3,5,off=9.))*.6); c,b=grime(c,1.); return c,.95,0.,noise(380,2)*.0005+n0()*.003
def n0(): return noise(7,4,off=3.)
def f_steel():
    n=noise(9,5,off=1.); q=noise(46,5,.65,off=4.); ch=(ss(.60,.64,q)*.9+ss(.12,.45,edge(.006))*ss(.40,.55,q)).sat(); c=mix((.205,.235,.190),(.150,.168,.132),n); c=mix(c,(.10,.040,.017),ss(.54,.61,q)*.75); c=mix(c,mix((.060,.030,.017),(.030,.021,.017),noise(120,3)),ch)      # cream-green enamel, chipped, rust round the chips
    c,b=grime(c,.9); bl=ss(-.55,-.1,b); return c,.46+n*.18+ch*.35+bl*.3,ch*.25,ch*-.0006+bl*ss(0.,.12,vor(85,'DISTANCE_TO_EDGE'))*.0010+noise(90,2)*.0002
def f_rub(): return mix((.020,.019,.018),(.05,.046,.04),noise(20,4)),.85,0.,None
MS,MP,MB,MM,MF,MR=mat('sh',f_sheet),mat('pl',f_pillow),mat('bl',f_blanket),mat('mt',f_mat),mat('st',f_steel),mat('rb',f_rub)
def gs(x,y,cx,cy,rx,ry): return np.exp(-((x-cx)/rx)**2-((y-cy)/ry)**2)
def dip(x,y): return .058*gs(x,y,-.08,.02,.60,.27)+.026*gs(x,y,-.10,-.40,.24,.17)+.020*gs(x,y,.70,.03,.30,.22)      # where the body lay, where people sit down, under the pillow
# ---------------- mattress on the frame
def mattress():
    o=box((0,0,.42),(1.94,.92,.165),MM,.034,None,3,cuts=22,name='mt'); v=verts(o); x,y,z=v.T; t=np.clip((z-.34)/.16,0,1); z=z-dip(x,y)*t-.018*np.cos(x*1.55)*(1-t)*1.; p=np.stack([x,y,z],-1)
    side=1-t*0; p[:,1]+=np.sign(y)*sst(.42,.46,np.abs(y))*(np.exp(-((t-.45)/.3)**2)*.016+(N(p,5,2)-.5)*.016); p[:,0]+=np.sign(x)*sst(.92,.97,np.abs(x))*np.exp(-((t-.45)/.3)**2)*.012; p[:,2]+=(N(p,6,3)-.5)*.014*t; return setv(o,p)
MT=mattress(); V_=verts(MT)
def topz(x,y): return .502-dip(x,y)
def ring(z0,r):
    P=[]
    for cx,cy,a0 in ((.93,.42,0),(-.93,.42,90),(-.93,-.42,180),(.93,-.42,270)):
        for a in np.linspace(a0,a0+90,5): P.append((cx+.036*math.cos(math.radians(a)),cy+.036*math.sin(math.radians(a))))
    P=P+P[:1]; Q=[]
    for a,b in zip(P[:-1],P[1:]):
        m=max(1,int(math.dist(a,b)/.09)); Q+=[(a[0]+(b[0]-a[0])*i/m,a[1]+(b[1]-a[1])*i/m) for i in range(m)]
    return tube([(x,y,topz(x,y)-z0+(N(np.array((x,y,3.)),6,2)-.5)*.012) for x,y in Q+Q[:1]],r,MM,5,1)
# ---------------- frame: bent tube ends, angle rails, brackets, spring strips
def arc(cy,cz,r,a0,a1,n=6): return [(cy+r*math.cos(math.radians(a)),cz+r*math.sin(math.radians(a))) for a in np.linspace(a0,a1,n)]
def end(x,h,lean,k,bars):
    R=np.random.default_rng(k); r=.0165; w=.475; q=.085; o=[]; X=lambda z: x+lean*z
    p=[(-w,.03),(-w,.33),(-w-.002,h*.62),(-w+.001,h-q)]+arc(-w+q,h-q,q,180,90)[1:]+[(-.17,h+.003),(.12,h-.004)]+arc(w-q,h-q,q,90,0)+[(w+.002,h*.6),(w,.33),(w,.03)]
    o.append(tube([(X(z)+R.normal(0,.0012),y,z) for y,z in p],r,MF,10,1))
    zs=[.37]+([h*.70] if bars>5 else []); 
    for z in zs: o.append(tube([(X(z),-w,z),(X(z)+.004,0,z-.004),(X(z),w,z)],.0115,MF,8,2))
    for i in range(bars):
        y=-w+2*w*(i+1)/(bars+1)+R.normal(0,.004); z1=h-.004; a=R.normal(0,.004); o.append(tube([(X(.37),y,.37),(X((h+.37)/2)+a,y+a,(h+.37)/2),(X(z1),y+R.normal(0,.003),z1)],.0062,MF,6,2)); o.append(lathe([(.0,-.007),(.0105,-.004),(.0105,.004),(.0,.007)],MF,7,Matrix.Translation((X(.37),y,.383))))
    for s in (-1,1): o.append(lathe([(.0,0),(.023,.002),(.024,.012),(.0215,.045),(.017,.050)],MR,12,Matrix.Translation((X(0),s*w,0)))); o.append(lathe([(.0165,-.006),(.0205,-.004),(.0205,.004),(.0165,.006)],MF,10,Matrix.Translation((X(.37),s*w,.345))))
    return o
FR=end(1.0,.93,.012,1,7)+end(-1.0,.63,-.015,2,5)
for s in (-1,1):
    b=[box((0,s*.478,.322),(1.94,.0045,.044),MF,.0015,None,1,cuts=10),box((0,s*.462,.302),(1.94,.034,.0045),MF,.0015,None,1,cuts=10)]
    for o in b: v=verts(o); v[:,2]-=.007*np.cos(v[:,0]*1.5); v[:,1]+=s*.004*np.sin(v[:,0]*4); setv(o,v)
    FR+=b
    for e in (-1,1):
        FR.append(box((e*.965,s*.4815,.325),(.075,.006,.062),MF,.002,euler(0,0,e*s*1.),1))
        for q in (-.018,.018): FR.append(lathe([(.0,0),(.0085,0),(.0085,.004),(.005,.0065),(.0,.007)],MF,6,Matrix.Translation((e*.965+q,s*.4845,.326+q*.4))@Matrix.Rotation(-s*math.pi/2,4,'X')))
for i in range(9):
    x=-.86+i*.215; o=box((x,0,.312),(.030,.93,.003),MF,0,None,1,cuts=8); v=verts(o); v[:,2]-=(.020+.012*math.exp(-(x/.5)**2))*np.cos(v[:,1]*3.2); FR.append(setv(o,v))
# ---------------- cloth
def coll(o,th=.004,fr=12.): m=o.modifiers.new('Collision','COLLISION'); c=o.collision; c.thickness_outer=th; c.cloth_friction=fr; c.damping=.5
def drape(o,n,tag,mass=.004,ten=18.,bend=.25,press=0.,shrink=0.,selfd=.006):
    f=OUT+'/sim_%s.npy'%tag
    if REUSE and 'redo_'+tag not in A and os.path.exists(f):
        v=np.load(f)
        if len(v)==len(o.data.vertices): return setv(o,v)
    m=o.modifiers.new('Cloth','CLOTH'); q=m.settings; q.quality=8; q.mass=mass; q.tension_stiffness=q.compression_stiffness=ten; q.shear_stiffness=ten*.4; q.bending_stiffness=bend; q.tension_damping=q.compression_damping=8; q.air_damping=2.5; q.shrink_min=shrink
    if press: q.use_pressure=True; q.uniform_pressure_force=press
    c=m.collision_settings; c.collision_quality=4; c.distance_min=.005; c.use_self_collision=selfd>0; c.self_distance_min=max(selfd,.001); m.point_cache.frame_start=1; m.point_cache.frame_end=n; SC.frame_start,SC.frame_end=1,n
    for k in range(1,n+1): SC.frame_set(k)
    d=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=d.to_mesh(); v=np.zeros(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); d.to_mesh_clear(); o.modifiers.remove(m); SC.frame_set(1); v=v.reshape(-1,3); np.save(f,v); log('sim',tag,v.min(0).round(3),v.max(0).round(3)); return setv(o,v)
def setrest(o,r): a=o.data.attributes.new('rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.asarray(r,np.float32).ravel())
def getrest(o): v=np.zeros(len(o.data.vertices)*3,np.float32); o.data.attributes['rest'].data.foreach_get('vector',v); return v.reshape(-1,3)
def cloth(L_,W_,nu,nv,put,m,name):
    keep={}
    def f(u,v): a=(u-.5)*L_; b=(v-.5)*W_; keep['r']=np.stack([a,b,a*0],-1).reshape(-1,3); return put(a,b)
    o=sheet(nu,nv,f,m,name=name); setrest(o,keep['r']); return o
FLOOR=box((0,0,-.02),(4,3,.04),MF,0); FOOT=box((-1.02,0,.32),(.03,1.0,.62),MF,0); HEAD=box((1.035,0,.45),(.03,1.0,.9),MF,0); WALL=box((0,.60,.6),(3,.06,1.2),MF,0); TMP=[FLOOR,FOOT,HEAD,WALL]
SIDE=[box((0,s*.475,.31),(1.95,.02,.05),MF,0) for s in (-1,1)]; TMP+=SIDE
for o in [MT]+TMP: coll(o)
def r2(x,y,d): d=math.radians(d); return x*math.cos(d)-y*math.sin(d),x*math.sin(d)+y*math.cos(d)
def p_sheet(a,b):
    q=np.stack([a,b,a*0],-1); x,y=r2(a*.955,b*.965,3.2); x=x-.045; y=y-.075; k=.018*np.sin(np.arctan2(y-.02,x-.72)*13+N(q,3,2)*5)*sst(.15,.4,np.hypot(x-.72,y)); return x,y,.535+(N(q,5,3)-.5)*.045+k      # pulled askew, creases running out from the pillow
SH=drape(cloth(1.98,1.24,72,46,p_sheet,MS,'sh'),60,'sheet',mass=.008,bend=.02); coll(SH,.003,60.)
def pillow():
    nu,nv=38,26; V=[];F=[];Rr=[];idx={}
    for sd in (0,1):
        for i in range(nu):
            for j in range(nv):
                e=i in(0,nu-1) or j in(0,nv-1)
                if sd and e: idx[1,i,j]=idx[0,i,j]; continue
                u,v=i/(nu-1)*2-1,j/(nv-1)*2-1; idx[sd,i,j]=len(V); h=.055*((1-u**4)*(1-v**4))**.6; V.append((u*.335,v*.225,h*(1-2*sd))); Rr.append((u*.345,v*.235,sd*1.))
    for sd in (0,1):
        for i in range(nu-1):
            for j in range(nv-1): f=(idx[sd,i,j],idx[sd,i+1,j],idx[sd,i+1,j+1],idx[sd,i,j+1]); F.append(f if not sd else f[::-1])
    V=np.array(V); V+=np.stack([N(V+k,9,2)-.5 for k in (0,4,8)],-1)*.02; M=np.array(euler(0,-7,-11)); o=obj('pl',(M@V.T).T+(.70,.02,.60),F,MP); setrest(o,Rr)
    o=drape(o,44,'pillow',mass=.006,bend=.12,press=1.5,shrink=-.03,selfd=0); v=verts(o); u,w=np.array(Rr)[:,0],np.array(Rr)[:,1]; top=np.array(Rr)[:,2]<.5
    if not (REUSE and False): v[:,2]-=top*(.040*gs(u,w,.02,-.03,.17,.12)+(N(np.stack([u,w,u*0],-1),11,3)-.5)*.022*(1-np.maximum(np.abs(u/.345),np.abs(w/.235))**6))      # head print, clumped filling
    return setv(o,v)
PL=pillow(); coll(PL,.004,15.)
def p_blanket(a,b):
    q=np.stack([a,b,a*0],-1); x,y=r2(a*.80,b*.955,-9.); x=x-.30; y=y-.235; g=np.stack([x,y,x*0],-1)
    return x,y,.60+(N(g+5,2.6,2)-.5)*.10+.034*np.sin(x*25+y*7+N(g,2.2,2)*9)*sst(-.80,-.3,x)      # shoved down towards the foot: long rolls across the bed, the rest hangs over the room side
BL=drape(cloth(1.62,1.36,80,66,p_blanket,MB,'bl'),70,'blanket',mass=.014,ten=16.,bend=.55,selfd=.006)
# ---------------- burn holes, thickness, uv in metres
def eat(o,at,am):
    bm=bmesh.new(); bm.from_mesh(o.data); C=np.array([f.calc_center_median() for f in bm.faces]); k=burn(C)+(N(C+3,17,3)-.5)*am>at; bmesh.ops.delete(bm,geom=[f for f,q in zip(list(bm.faces),k) if q],context='FACES'); drop_islands(bm); J=Noise(77); B=[v for v in bm.verts if v.is_boundary]
    for it in range(4):
        q={v:[e.other_vert(v).co.copy() for e in v.link_edges if e.is_boundary] for v in B}
        for v,l in q.items():
            if len(l)==2: v.co=v.co*.4+(l[0]+l[1])*.3
    for v in [q for q in B if burn(np.array(q.co))>at-.35]: p=np.array(v.co); v.co+=Vector([J(p+z,45,2)-.5 for z in (0,5.1,9.7)])*.020+Vector((0,0,.006))      # shrunk, curled rim
    bm.to_mesh(o.data); bm.free(); return o
def lay(o,uv): l=o.data.uv_layers.get('UVMap') or o.data.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',np.asarray(uv,np.float32).ravel())
def lv(o): v=np.zeros(len(o.data.loops),int); o.data.loops.foreach_get('vertex_index',v); return v
def smart(o):
    unwrap(o,.002); u=np.zeros(len(o.data.loops)*2,np.float32); l=o.data.uv_layers.active; l.name='UVMap'; l.data.foreach_get('uv',u); u=u.reshape(-1,2); T=o.data; T.calc_loop_triangles(); t=np.array([q.loops[:] for q in T.loop_triangles]); e1,e2=u[t[:,1]]-u[t[:,0]],u[t[:,2]]-u[t[:,0]]; au=np.abs(e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0]).sum()/2; a3=sum(q.area for q in T.loop_triangles); lay(o,u*math.sqrt(a3/max(au,1e-9))); return o
def thicken(o,th,band):
    """Give the cloth a back, but only where it can be seen: near an edge or where the cloth is folded over."""
    o.data.update(); nf=len(o.data.polygons); nv=len(o.data.vertices); E=o.data; bm=bmesh.new(); bm.from_mesh(E); bv=np.array([v.is_boundary for v in bm.verts]); bm.free(); r=getrest(o); br=r[bv][:,:2]; dist=np.array([np.min(np.hypot(*(br-q[:2]).T)) for q in r]); mod(o,'SOLIDIFY',thickness=th,offset=-1,use_even_offset=False)
    me=o.data; bm=bmesh.new(); bm.from_mesh(me); L_=bm.faces.layers.int.new('kind'); bm.faces.ensure_lookup_table(); kill=[]; kind=[]; seen_=[]
    for i,f in enumerate(bm.faces):
        if i<nf: kind.append(0); continue
        if i<2*nf:
            vs=[v.index%nv for v in f.verts]; kind.append(1)
            seen_.append(min(dist[k] for k in vs)<=band or f.normal.z>=.0)
        else: kind.append(2)
    bs=list(bm.faces)[nf:2*nf]
    for _ in range(2):
        vk={v for f,q in zip(bs,seen_) if q for v in f.verts}; seen_=[q or any(v in vk for v in f.verts) for f,q in zip(bs,seen_)]
    kill=[f for f,q in zip(bs,seen_) if not q]
    for f,k in zip(bm.faces,kind): f[L_]=k
    bmesh.ops.delete(bm,geom=kill,context='FACES'); bm.to_mesh(me); bm.free(); smart(o); u=np.zeros(len(me.loops)*2,np.float32); me.uv_layers['UVMap'].data.foreach_get('uv',u); u=u.reshape(-1,2); r=getrest(o)[lv(o)][:,:2]; k=np.repeat(np.array([a.value for a in me.attributes['kind'].data]),[p.loop_total for p in me.polygons]); u=u+(20,0); u[k==0]=r[k==0]; u[k==1]=r[k==1]*.7+(5,0); lay(o,u); return o
def frontuv(o): lay(o,getrest(o)[lv(o)][:,:2]); return o
eat(SH,.02,.30); eat(BL,-.10,.34); eat(PL,.9,.1)
for o in (SH,PL,BL,MT):
    for m in list(o.modifiers): o.modifiers.remove(m)
for o in TMP: bpy.data.objects.remove(o)
frontuv(SH); r=getrest(PL)[lv(PL)]; pz=np.array([np.mean([getrest(PL)[v][2] for v in p.vertices]) for p in PL.data.polygons]); pk=np.repeat(pz>.5,[p.loop_total for p in PL.data.polygons]); lay(PL,np.where(pk[:,None],r[:,:2]*.45+(9,0),r[:,:2])); thicken(BL,.007,.05); smart(MT)
RG=smart(ring(.012,.0062)); fr=smart(join(FR,'fr')); parts=[MT,RG,SH,PL,BL,fr]
for o in parts: log('part',o.name,ntri(o))
o=join(parts,'SM_FR_Bed'); tri(o); o.data.uv_layers.active=o.data.uv_layers['UVMap']; o.data.uv_layers['UVMap'].active_render=True
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True,scale=True,margin=.0015); bpy.ops.object.mode_set(mode='OBJECT'); log('packed')
bake(o,'Bed',1024 if QUICK else 2048); preview([o],'Bed',views=((118,28),(70,34),(150,22),(95,55)),res=640,zoom=1.35,sm=32,ev=.9)
_sm=bpy.ops.object.shade_smooth_by_angle
only(o); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(66))
for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
for k in ('rest','kind'):
    if k in o.data.attributes: o.data.attributes.remove(o.data.attributes[k])
bpy.ops.export_scene.fbx(filepath=OUT+'/SM_FR_Bed.fbx',use_selection=True,object_types={'MESH'},mesh_smooth_type='FACE',add_leaf_bones=False,bake_anim=False,use_tspace=False)
v=verts(o); log('EXPORT',o.name,'tris',ntri(o),'size',np.ptp(v,0).round(3).tolist(),'min',v.min(0).round(3).tolist()); done('Bed')
