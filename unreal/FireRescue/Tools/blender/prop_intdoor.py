"""Ordinary two-panel interior door, 98 x 213 x 4 cm, brass-plated knob and hinges. Pivot at the hinge edge on the floor; the leaf runs towards -Y (Unreal +Y)."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from fr_bl import *
def paint():
    # decades of repainting: chips through to an older cream coat and bare wood, hand grime round the knob, kick marks low down, sooty water runs from the top
    x,y,z=sep(pos()); n=noise(7,5); g=noise(60,3,.5,(1,1,.05)); u=-1.0*y; k=ss(.34,.03,_len(u-.90,(z-1.02)*.8)); e=edge(.004); fr=mx(ss(.12,.0,u),mx(ss(.86,.98,u),ss(.30,.0,z)))
    f=noise(13,6,.62,off=3.)*.55+noise(4,3,.6,off=14.)*.34+e*.16+fr*.075+k*.02; coat=ss(.575,.583,f); wood_=ss(.592,.602,f); rim=(ss(.566,.575,f)-coat).sat()
    c=mix((.300,.290,.250),(.185,.180,.145),ss(.3,.7,n)); c=mix(c,(.36,.345,.30),ss(.56,.72,noise(3.5,4,off=22.))*.45); c=mix(c,(.50,.46,.37),coat); c=mix(c,(.13,.092,.055),wood_); c=mix(c,(.075,.068,.055),rim*.35)
    run=ss(.53,.68,noise(30,4,.6,(1,1,.035),17.))*ss(.55,1.75,z)*ss(.35,.6,noise(5,3,off=27.)); top=ss(1.55,2.10,z+(n-.5)*.35); low=ss(.42,.02,z+(noise(9,4,off=6.)-.5)*.30)
    scf=ss(.60,.66,noise(46,4,.6,(1,.10,1),9.))*ss(.62,.10,z)*ss(.45,.6,noise(6,3,off=33.)); hand=k*ss(.28,.60,noise(13,5,off=36.))
    d=(hand*.78+low*.62+run*.62+top*.55+ss(.85,.4,cav(.03))*.55).sat(); c=mix(c,(.030,.025,.020),d); c=mix(c,(.022,.020,.019),scf*.85)
    blis=ss(.50,.62,noise(34,4,.6,off=51.))*top*(1.0-coat)
    return c,(.52+n*.16+coat*.30+d*.18-hand*.20).sat(),0.,g*.00022-coat*.00045-wood_*.00035+n*.0004+rim*.0005+blis*.0016+(noise(11,4,off=61.)-.5)*.0007
def _len(a,b): return (a*a+b*b)**.5
def brass(): n=noise(70,5); w=ss(.42,.62,n); return mix((.46,.33,.15),(.10,.075,.045),w),.30+w*.4,1.0-w*.6,n*.0002
MP,MB=mat('pt',paint),mat('br',brass); W,H,T=.98,2.13,.040; N=Noise(6)
def ax(e,L,st): 
    o=[0,.0015,.004,L-.004,L-.0015,L]
    for a,s in e: o+=[a+s*q for q in (0,.004,.008,.013,.022,.030)]
    o=np.unique(np.round(o,5)); r=[o[0]]
    for a in o[1:]: r+=list(np.linspace(r[-1],a,int(np.ceil((a-r[-1])/st))+1)[1:])
    return np.array(r)
PN=[(.13,.85,1.16,2.0),(.13,.85,.20,.94)]; us=ax([(.13,1),(.85,-1)],W,.05); zs=ax([(1.16,1),(2.0,-1),(.20,1),(.94,-1)],H,.05); u,z=np.meshgrid(us,zs,indexing='ij'); t=np.full(u.shape,-9.)
for a,b,c,d in PN: t=np.maximum(t,np.minimum(np.minimum(u-a,b-u),np.minimum(z-c,d-z)))
dep=np.interp(t,[0,.004,.008,.013,.022,.030],[0,-.002,.001,-.009,-.010,-.0085])*(t>0); e=np.minimum(np.minimum(u,W-u),np.minimum(z,H-z)); dep-=.002*np.clip(1-e/.004,0,1)**2; dep+=(N(np.stack([u,z,u*0],-1),6,2)-.5)*.0012
wp=.002*np.sin(z*1.7+.4); V=np.concatenate([np.stack([s*(T/2+dep)+wp,-u,z],-1).reshape(-1,3) for s in (-1,1)]); nu,nz=u.shape; q=lambda i,j,s:s*nu*nz+i*nz+j; F=[]
for i in range(nu-1):
    for j in range(nz-1): F+=[(q(i,j,0),q(i,j+1,0),q(i+1,j+1,0),q(i+1,j,0)),(q(i,j,1),q(i+1,j,1),q(i+1,j+1,1),q(i,j+1,1))]
for i in range(nu-1): F+=[(q(i,j,0),q(i+1,j,0),q(i+1,j,1),q(i,j,1)) for j in (0,nz-1)]
for j in range(nz-1): F+=[(q(i,j,0),q(i,j+1,0),q(i,j+1,1),q(i,j,1)) for i in (0,nu-1)]
s=obj('slab',V,F,MP); bm=bmesh.new(); bm.from_mesh(s.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(s.data); bm.free(); L=[s]
for sd in (-1,1):
    M=Matrix.Translation((sd*T/2,-.915,1.0))@Matrix.Rotation(sd*math.pi/2,4,'Y'); L.append(lathe([(0,0),(.031,0),(.031,.003),(.026,.007),(.012,.010),(.0105,.030),(.014,.036),(.0245,.043),(.0275,.053),(.0255,.062),(.017,.068),(0,.070)],MB,36,M))
L.append(box((0,-.981,1.0),(.024,.002,.055),MB,.0006))
for zz in (.24,1.06,1.88): L.append(box((0,.0005,zz),(.034,.002,.09),MB,.0006))
finish('IntDoor',L,1024,views=((160,8),(120,12),(20,8)),zoom=1.0); done('IntDoor')
