"""Hallway wall panel 2.00 x 2.70 m with skirting: hand-trowelled plaster, dents, cracks, blown patches. SM_FR_WallHole is the same panel burnt through to lath and studs.
Wall face at y=0 looking towards -Y (Blender), pivot at the bottom left."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit_common import *
MW,MT,MR,ML=slot('Wall',(.36,.32,.25)),slot('Trim',(.2,.18,.15)),slot('Plaster',(.4,.38,.34)),slot('Char',(.03,.025,.02)); MD=slot('Void',(.002,.002,.002)); MB=slot('Lath',(.15,.10,.058))      # MD: unlit dark behind the laths
def lath(R,a,b,zz,ja,jb,ma,rot):
    """One split-wood lath with real thickness, uneven width and, where it snapped, a jagged fibrous end. ja/jb: that end is broken."""
    h,t=R.uniform(.026,.036),R.uniform(.0085,.0125); n=max(5,int((b-a)/.05)); x=np.linspace(a,b,n); wt,wb=np.cumsum(R.normal(0,.0011,n)),np.cumsum(R.normal(0,.0011,n))
    def jag(x0,sg):
        k=7; zq=np.linspace(h/2,-h/2,k+2)[1:-1]+R.normal(0,.0012,k); sl=R.uniform(-1,1)*1.3; return [(x0+sg*(sl*z_+R.exponential(.020)*(j%2)+R.uniform(-.004,.004)),z_) for j,z_ in enumerate(zq)]
    top=[(x[i],h/2+wt[i]) for i in range(n)]; bot=[(x[i],-h/2+wb[i]) for i in range(n)][::-1]
    out=top+(jag(b,1) if jb else [])+bot+(jag(a,-1)[::-1] if ja else []); m=len(out); xm=(a+b)/2; c,s_=math.cos(rot),math.sin(rot); bow=R.normal(0,.007); tw=R.normal(0,.16); V=[]
    for f in (0,1):
        for px,pz in out: k=(px-xm)/max(.2,(b-a)); V.append((xm+(px-xm)*c-pz*s_,.021+f*t+bow*(1-4*k*k)*.6+tw*pz*k*2+(R.normal(0,.0009)),zz+(px-xm)*s_+pz*c))
    F=[tuple(range(m)),tuple(range(2*m-1,m-1,-1))]+[(i,m+i,m+(i+1)%m,(i+1)%m) for i in range(m)]; o=obj('l',V,F,ma,False); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def undercoat(o,R,N):
    """The coarse first coat of plaster sticks out past the broken finish coat: a crumbling step round the hole, so the rim shows its full thickness."""
    bm=bmesh.new(); bm.from_mesh(o.data); V=[];F=[]; ix={}; k=6
    def sec(v):
        if v.index in ix: return ix[v.index]
        p=np.array(v.co); d=np.array([1.02-p[0],0,1.52-p[2]]); d/=max(1e-6,np.linalg.norm(d)); n1=float(N(p*1.0+40,9,3)); n2=float(N(p+70,38,2)); w=.004+.050*float(sst(.40,.72,n1))+.014*(n2-.4); w=max(.003,w); ix[v.index]=len(V)
        for f,y in ((-.004,.0045),(w*.45,.0065+.004*(n2-.5)),(w*.86,.0095+.005*(n2-.5)),(w,.0135),(w*.90,.0195),(-.006,.0215)): V.append(tuple(p+d*(f+R.normal(0,.0009))+np.array([0,y+R.normal(0,.0006),0])))
        return ix[v.index]
    bm.verts.index_update()
    for e in bm.edges:
        if e.is_boundary and all(.05<v.co.x<1.95 and .1<v.co.z<2.65 for v in e.verts):
            a,b=sec(e.verts[0]),sec(e.verts[1]); F+=[(a+i,b+i,b+i+1,a+i+1) for i in range(k-1)]
    bm.free(); q=obj('uc',V,F,MR,False); bm=bmesh.new(); bm.from_mesh(q.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(q.data); bm.free()
    if sum(f.normal.y*f.area for f in q.data.polygons)>0: q.data.flip_normals()
    return q
def panel(name,hole,seed):
    N=Noise(seed); R=np.random.default_rng(seed); nx,nz=(201,271); x,z=np.meshgrid(np.linspace(0,2,nx),np.linspace(0,2.7,nz),indexing='ij'); P=np.stack([x,z,x*0],-1); win=np.minimum(sst(0,.12,x),sst(2,1.88,x))
    y=((N(P,1.3,3)-.5)*.016+(N(P+3,6,3)-.5)*.0045)*win
    for _ in range(16): cx,cz,r=R.uniform(.1,1.9),R.uniform(.15,1.3),R.uniform(.012,.035); y+=.0022*R.uniform(.5,1.6)*np.exp(-((x-cx)**2+(z-cz)**2)/r**2)
    # blown plaster edges: raised lips and shallow losses
    c=N(P+9,3.1,4)+.10*np.exp(-z/.10); loss=sst(.665,.672,c)*win; y+=loss*.0007-.0002*np.exp(-((c-.660)/.006)**2)*win
    crack=np.exp(-((N(P+21,1.1,4)-.5)/.0035)**2)*win*sst(.42,.5,N(P+31,1.2,2)); y+=crack*.0006
    V=np.stack([x,y,z],-1).reshape(-1,3); id_=lambda i,j:i*nz+j; keep=np.ones((nx-1,nz-1),bool); L=[]
    if hole:
        q=((x-1.02)/.52)**2+((z-1.52)/.74)**2+(N(P+5,3.4,4)-.5)*1.7; m=q<.62; keep=~(m[:-1,:-1]|m[1:,1:]|m[1:,:-1]|m[:-1,1:]); ragged_rim(V,[0,2],nx,nz,keep,lambda p:((p[:,0]-1.02)/.52)**2+((p[:,1]-1.52)/.74)**2+(N(np.stack([p[:,0],p[:,1],p[:,0]*0],-1)+5,3.4,4)-.5)*1.7+(N(np.stack([p[:,0],p[:,1],p[:,0]*0],-1)+17,26,3)-.5)*.16,.62,win); V[:,1]+=np.where((q<.95).ravel(),-(.95-q.ravel())*.020,0)
    F=[(id_(i,j),id_(i+1,j),id_(i+1,j+1),id_(i,j+1)) for i in range(nx-1) for j in range(nz-1) if keep[i,j]]; o=obj('w',V,F,MW); 
    if hole:
        bm=bmesh.new(); bm.from_mesh(o.data); drop_islands(bm); bm.to_mesh(o.data); bm.free(); L.append(undercoat(o,np.random.default_rng(77),N)); o.data.materials.append(MR); mod(o,'SOLIDIFY',thickness=.021,offset=-1,material_offset_rim=1)
        for k in range(38):
            zz=.62+k*.048+R.normal(0,.0055); 
            if R.random()<.30: continue
            ma=MB if k%7 else ML; rot=R.normal(0,.030); u=R.random()
            if u<.42: L.append(lath(R,.36,1.68,zz,False,False,ma,rot*.5))
            elif u<.60: L.append(lath(R,.36,R.uniform(.72,1.20),zz,False,True,ma,rot))
            elif u<.78: L.append(lath(R,R.uniform(.85,1.32),1.68,zz,True,False,ma,rot))
            else: g_=R.uniform(.75,1.2); L.append(lath(R,.36,g_,zz,False,True,ma,rot)); L.append(lath(R,g_+R.uniform(.10,.35),1.68,zz,True,False,ma,-rot))
        for sx in (.42,1.02,1.62): s=box((sx,.075,1.35),(.045,.085,2.6),ML,.004,None,1,cuts=60); warp(s,int(sx*100),14,.006,3); L.append(s)
        L.append(box((1,.165,1.35),(1.98,.006,2.68),MD,0)); 
        ang=np.linspace(0,2*np.pi,30)
        for t in ang:  L.append(flake(R,(1.02+.40*math.cos(t)+R.normal(0,.03),-.012,1.52+.56*math.sin(t)+R.normal(0,.03)),R.uniform(.03,.07),MR,1.2)) if False else None
        L=[l for l in L if l]
    # skirting: moulded profile, wavering, small gap at the floor, knocked corners
    pr=[(0,.002),(-.0165,.002),(-.018,.006),(-.018,.082),(-.0165,.090),(-.012,.096),(-.0085,.099),(-.007,.108),(-.003,.112),(0,.112)]; n=60; V=[]
    for i in range(n):
        xx=2*i/(n-1); w=math.sin(math.pi*min(1,min(xx,2-xx)/.2)/2)
        for a,b in pr: d=(N(np.array([xx*1.,b*9,3.]),9,3)-.5)*.004*w; V.append((xx,a-(a!=0)*(.002*w*math.sin(xx*5+seed))+d*(a!=0),b+(.0025*math.sin(xx*3.1+seed)*w if b>.003 else 0)))
    k=len(pr); F=[(i*k+j,(i+1)*k+j,(i+1)*k+j+1,i*k+j+1) for i in range(n-1) for j in range(k-1)]; sk=obj('sk',V,F,MT); bm=bmesh.new(); bm.from_mesh(sk.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(sk.data); bm.free()
    if sum(p.normal.y*p.area for p in sk.data.polygons)>0: only(sk); sk.data.flip_normals()
    for q in [o]: 
        if sum(p.normal.y*p.area for p in q.data.polygons)>0 and not hole: q.data.flip_normals()
    if not hole: L.append(box((1,.098,1.35),(2.0,.004,2.7),ML,0))
    ship(name,[o,sk]+L,tris=30000 if hole else 15000,views=((90,8),(60,10),(130,25)),res=360,lens=50)
panel('Wall',False,3); panel('WallHole',True,12); done('Wall')
