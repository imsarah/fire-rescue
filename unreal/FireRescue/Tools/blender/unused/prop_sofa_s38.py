"""Two-seat sofa, 1.70 m, burnt down to frame and springs at one end (+X). Back towards -Y; front faces +Y in Blender (Unreal -Y). Pivot on the floor, centre.
Cushions are cloth covers blown up over foam (simulated), with piping sewn along their real edges. The cover burns back first, then the foam, then the wood."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from fr_bl import *
N=Noise(4)
def burn_node():
    x,y,z=sep(pos()); return x*1.0+(noise(3.2,5,off=2.)-.5)*.85+(z-.4)*.18
def burn(P): return P[...,0]+(N(P,3.2,4)-.5)*.85+(P[...,2]-.4)*.18
def cover(pip=False):
    def f():
        x,y,z=sep(pos()); n=noise(4,4); wv=sin(x*1300.)*sin((z+y)*1300.); st=ss(.55,.95,sin(x*105.)*.5+.5); s2=ss(.86,.98,sin(x*52.5+1.2)*.5+.5)
        c=mix((.092,.122,.098),(.062,.086,.070),n); c=mix(c,(.300,.262,.185),st*.72); c=mix(c,(.135,.050,.032),s2*.75)      # faded green with cream and rust stripes: cloth, scorch and char must not all be brown
        c=cmul(c,.90+noise(300,2)*.2)
        if pip: c=mix((.090,.066,.042),(.060,.046,.032),n)
        c=mix(c,(.215,.190,.145),(edge(.03)*.55+ss(.60,.78,noise(9,5,off=3.))*.25).sat())                                   # threadbare edges
        c=mix(c,(.045,.034,.024),(ss(.44,.70,noise(3.1,5,off=7.))*.38+ss(.54,.62,noise(6.5,5,off=11.))*.22+ss(.85,.35,cav(.05))*.7).sat())                       # spills, dirt in the seams
        b=burn_node(); g=ss(-1.25,-.12,b+(noise(5,5,off=21.)-.5)*.75); g=mx(g,(.34+ss(.35,.65,noise(4,5,.6,off=51.))*.36+ss(.2,.8,upz())*.18).sat())                       # smoke and heat reach much further than the flames: the whole seat is stained, worst near the burnt end
        c=mix(c,cmul(c,.42),g*.85); c=mix(c,(.024,.0195,.0155),(g*g*.78+ss(.52,.68,noise(7,6,.62,off=25.))*g*.45).sat())
        em=noise(15,3,.5,off=33.); hr=ss(.625,.665,em)*ss(-1.1,-.45,b); c=mix(c,(.060,.030,.013),hr*.85); c=mix(c,(.009,.008,.0075),ss(.665,.685,em)*ss(-1.1,-.45,b))      # holes burnt by falling embers, brown rim
        c=mix(c,(.150,.143,.134),ss(.35,.85,upz())*ss(.53,.70,noise(26,6,.65,off=41.))*(.25+g*.45))                                                                     # ash settled on top
        sc=ss(-.36,.02,b); c=mix(c,(.050,.029,.015),sc*.92); ch=ss(-.02,.10,b); c=mix(c,(.010,.009,.0085),ch); return c,.95,0.,(wv*.00012+noise(300,2)*.0003)*(1.0-ch)+n*.002-ss(.655,.685,em)*ss(-1.1,-.45,b)*.004+ch*noise(70,3)*.003
    return f
def foam():
    b=burn_node(); n=noise(45,4); cell=vor(42,'DISTANCE_TO_EDGE'); c=mix((.20,.135,.055),(.075,.045,.022),n); c=mix(c,mix((.008,.0075,.007),(.032,.029,.027),ss(.0,.12,cell)*.6+n*.4),ss(-.08,.08,b)); c=mix(c,(.17,.165,.158),ss(.60,.74,noise(17,5,off=4.))*ss(.2,.8,upz())*ss(.02,.14,b)*.75); return c,.95,0.,ss(.0,.10,cell)*.005+n*.004
def frame(): n=noise(30,5,st=(.2,1,1)); b=burn_node(); return mix(mix((.17,.115,.065),(.095,.062,.036),n),mix((.012,.011,.010),(.045,.036,.028),n),ss(-.3,.0,b)),.85,0.,ss(0.,.12,vor(50,'DISTANCE_TO_EDGE',(.4,1,1)))*ss(-.1,.1,b)*.004+n*.001
def steel(): n=noise(90,4); return mix((.10,.075,.055),(.045,.028,.02),n),.6,.55,n*.0003
MC,MP,MF,MW,MS=mat('cv',cover()),mat('pp',cover(True)),mat('fm',foam),mat('fr',frame),mat('st',steel); L=[]
def eat(o,at,am=.09,fill=False):
    """Burn back: drop faces past a ragged line."""
    bm=bmesh.new(); bm.from_mesh(o.data); C=np.array([f.calc_center_median() for f in bm.faces]); k=burn(C)+(N(C+3,14,3)-.5)*am*2>at; bmesh.ops.delete(bm,geom=[f for f,q in zip(list(bm.faces),k) if q],context='FACES')
    B=[v for v in bm.verts if v.is_boundary]; J=Noise(77)
    for it in range(5):                                             # turn the stepped cut into a ragged, soft line
        q={v:[e.other_vert(v).co.copy() for e in v.link_edges if e.is_boundary] for v in B}
        for v,l in q.items():
            if len(l)==2: v.co=v.co*.4+(l[0]+l[1])*.3
    if B:
        C=np.array([v.co for v in B]); D=np.stack([J(C+k,38,2)-.5 for k in (0,5.1,9.7)],-1)*.022
        for v,d in zip(B,D): v.co+=Vector(d)
    if fill: bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
    bm.to_mesh(o.data); bm.free(); return o
def sim(o,press,n,pin=None,grow=.028,bend=.9):
    m=o.modifiers.new('Cloth','CLOTH'); q=m.settings; q.quality=6; q.mass=.02; q.tension_stiffness=q.compression_stiffness=14; q.shear_stiffness=5; q.bending_stiffness=bend; q.use_pressure=True; q.uniform_pressure_force=press; q.shrink_min=-grow; q.air_damping=2.
    if pin: q.vertex_group_mass=pin; q.pin_stiffness=.35
    m.collision_settings.distance_min=.004; m.point_cache.frame_start=1; m.point_cache.frame_end=n; SC.frame_start,SC.frame_end=1,n
    for f in range(1,n+1): SC.frame_set(f)
    d=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=d.to_mesh(); v=np.zeros(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); d.to_mesh_clear(); o.modifiers.clear(); SC.frame_set(1); return setv(o,v.reshape(-1,3))
def cushion(c,s,R,k,sag=0.,press=2.2,cuts=40):
    """Cover with two piped seams. c centre, s full size, R tilt."""
    c,s=np.array(c,float),np.array(s,float); R=np.array(R)
    o=box((0,0,0),tuple(s),MC,.022,None,2,cuts=20 if QUICK else cuts); v=verts(o); hz=s[2]/2; ri=[]
    for sg in (1,-1):
        hx,hy,r=s[0]/2-.004,s[1]/2-.004,.045; P=[]
        for cx,cy,a0 in ((hx-r,hy-r,0),(-hx+r,hy-r,90),(-hx+r,-hy+r,180),(hx-r,-hy+r,270)):
            for a in np.linspace(a0,a0+90,6): P.append((cx+r*math.cos(math.radians(a)),cy+r*math.sin(math.radians(a)),sg*(hz-.006)))
        P=np.array(P+P[:1]); Q=[]
        for a,b in zip(P[:-1],P[1:]):
            m=max(1,int(np.linalg.norm(b-a)/.025)); Q+=[a+(b-a)*i/m for i in range(m)]
        ids=[int(np.argmin(np.linalg.norm(v-q,axis=1))) for q in Q]; ri.append([a for i,a in enumerate(ids) if a!=ids[i-1]])
    g=o.vertex_groups.new(name='pin'); g.add(sorted({i for r in ri for i in r}),1.,'REPLACE')
    v[:,2]+=-sag*np.exp(-((v[:,0]-.02)/.17)**2-((v[:,1]-.03)/.16)**2)*(v[:,2]>0)+(Noise(k+30)(v,6,2)-.5)*.012; v=(R@v.T).T+c; setv(o,v)
    sim(o,press,26,'pin'); v=verts(o); pip=[]
    for r in ri:
        p=v[r]+(v[r]-v.mean(0))*.012
        for _ in range(2): p=(np.roll(p,1,0)+2*p+np.roll(p,-1,0))/4
        pip.append(eat(tube(list(p)+[p[0]],.0058,MP,6,1),.07,.05))
    core=warp(box(tuple(c-R@np.array((0,0,sag*.75))),tuple(s-np.array((.05,.05,.075))),MF,.03,Matrix(R.tolist()),2,cuts=26),k+60,9,.016)
    return [eat(o,.07,.06),eat(core,.36,.12,True)]+pip
# carcass: upholstered base, back and rolled arms as one stuffed shape; run twice, cover and foam under it
def carcass(m,grow,at,am,tris):
    F=Field((-.92,-.50,.02),(.92,.50,.94),.0125); P=F.P; F.d=F.box((0,-.02,.20),(.79,.40,.105),.03); F.add(F.box((0,-.345,.53),(.79,.085,.355),.055,rotm('X',9)),.012)
    for s in (-1,1):
        F.add(F.box((s*.775,.005,.335),(.072,.415,.245),.045),.010); F.add(F.cap((s*.785,-.36,.575),(s*.785,.385,.560),.082,.080),.016)
    F.add(F.cap((-.72,-.405,.875),(.72,-.405,.865),.050),.02)
    x,y,z=P[...,0],P[...,1],P[...,2]; F.d+=.0045*np.sin(x*46+N(P,5,2)*6)*np.exp(-((z-.56)/.10)**2)*sst(.60,.70,np.abs(x))+(N(P,4,3)-.5)*.022+(N(P,13,2)-.5)*.007-grow
    # arms: stuffing pushed flat where people leaned, cover gone slack: creases run round the roll, a torn dip at the front, bulges below it
    ar=sst(.655,.73,np.abs(x))*sst(.40,.50,z); w1=N(P*[1,1,1]+13,5,3)-.5; w2=N(P+29,9,2); up_=sst(.52,.62,z)
    F.d+=ar*(.016*(.5+.5*np.sin(y*58+w1*16+z*9))**2.2*sst(.42,.62,w2)+.022*up_*np.exp(-((y-.10)/.17)**2)+.013*up_*np.exp(-((y-.33)/.05)**2)-.010*(N(P+41,6,2)-.5)*2-.010*np.exp(-((z-.47)/.035)**2)*sst(.35,.6,w2))
    return eat(F.mesh('car',m,tris*2),at,am)
L+=[carcass(MC,0.,.07,.07,7000),carcass(MF,-.018,.36,.12,3500)]
for s in (-1,1):                                    # piping round the arm fronts
    a=np.linspace(-.35*math.pi,1.35*math.pi,22); q=[(s*.785+.076*math.cos(t),.408,.560+.076*math.sin(t)) for t in a]; q=[(q[0][0],.420,.12)]+q+[(q[-1][0],.420,.12)]; L.append(eat(tube(q,.0062,MP,6,2),.07,.05))
L.append(eat(tube([(-.70,.392,.302),(0,.394,.297),(.70,.392,.302)],.0060,MP,6,10),.07,.05))
R1=lambda x,z=0,y=0: np.array(rotm('X',x)@rotm('Y',y)@rotm('Z',z))
for i,s in enumerate((-1,1)):
    L+=cushion((s*.347,.085,.390),(.685,.690,.155),R1(-2.5,s*1.6,-1.5*s),i,.078 if s<0 else .060,1.15)
    L+=cushion((s*.340,-.185,.655),(.655,.420,.165),R1(76-3*i,s*1.2,s*2.4),i+5,.030,1.35)
def beam(c,sz,r=(0,0,0),k=0): b=box((0,0,0),sz,MW,.004,None,1,cuts=16); warp(b,k,9,.006); return place(b,c,euler(*r))
L+=[beam((.10,.35,.17),(1.50,.04,.09),k=1),beam((.10,-.37,.17),(1.50,.04,.09),k=2),beam((.79,0,.17),(.04,.74,.09),k=3),beam((.78,-.33,.42),(.045,.045,.62),(4,6,0),4),beam((.78,.33,.34),(.045,.045,.44),(-3,-5,0),5),beam((.55,-.38,.74),(.62,.035,.06),(0,14,3),6),beam((.35,.0,.15),(.04,.72,.06),k=7),beam((.76,.02,.55),(.05,.60,.04),(3,4,0),8)]
R=np.random.default_rng(5)
for i in range(4):
    for j in range(4):
        cx,cy=.34+i*.125,-.24+j*.155; h=R.uniform(.08,.17); tl=R.normal(0,.035,2); n=54; t=np.linspace(0,1,n); r=.036+.016*np.abs(t-.5)*2; L.append(tube([(cx+q*math.cos(a)+tl[0]*u,cy+q*math.sin(a)+tl[1]*u,.18+u*h) for u,q,a in zip(t,r,t*5.5*2*math.pi)],.0021,MS,5,1))
for s_ in (-1,1):
    for q in (-1,1): L.append(lathe([(.0,0),(.020,0),(.026,.05),(.030,.10),(.0,.10)],MW,14,Matrix.Translation((s_*.70,q*.33,0))))
finish('Sofa',L,2048,tris=42000,margin=.003,views=((-90,20),(-50,25),(-140,30)),zoom=1.15,ev=.9); done('Sofa')
