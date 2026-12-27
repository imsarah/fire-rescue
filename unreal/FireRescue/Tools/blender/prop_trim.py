"""Door frame for a 1.00 x 2.15 m opening in a 10 cm wall: jambs, stops, moulded casing on both sides, hinges, strike plate, worn threshold. Pivot on the floor, centre of the opening, wall runs along Y."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit_common import *
MT,MM=slot('Trim',(.2,.18,.15)),slot('Metal',(.2,.2,.19)); L=[]; N=Noise(5)
prof=[(0,0),(.0,.016),(.004,.020),(.020,.021),(.026,.017),(.045,.015),(.050,.019),(.062,.019),(.066,.014),(.066,0)]
def casing(path,side):
    # path: (y,z) points of the inner edge with outward direction, mitred corners
    V=[];n=len(path); k=len(prof)
    for i,(y,z,oy,oz) in enumerate(path):
        for a,b in prof: w=(N(np.array([y*1.,z*1.,side+3.]),5,3)-.5)*.0030; V.append((side*(.050+b+w*.6),y+oy*a+w,z+oz*a))
    F=[(i*k+j,(i+1)*k+j,(i+1)*k+(j+1)%k,i*k+(j+1)%k) for i in range(n-1) for j in range(k)]; o=obj('cas',V,F,MT); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
for side in (-1,1):
    e=.505; zs=np.linspace(0,2.155,44); L.append(casing([(-e,z,-1,0) for z in zs[:-1]]+[(-e,2.155,-1,1)],side)); L.append(casing([(e,z,1,0) for z in zs[:-1]]+[(e,2.155,1,1)],side)); ys=np.linspace(-e,e,24); L.append(casing([(y,2.156,(-1 if i==0 else 1 if i==23 else 0),1) for i,y in enumerate(ys)],side))
for s in (-1,1):
    j=box((0,s*.5125,1.08),(.112,.025,2.16),MT,.002,None,2,cuts=50); warp(j,4+s,4,.0015); L.append(j); L.append(warp(box((.030,s*.4945,1.075),(.034,.011,2.13),MT,.002,None,2,cuts=40),9,5,.0008))
L+= [warp(box((0,0,2.1625),(.112,1.0,.025),MT,.002,None,2,cuts=30),2,4,.0012),box((.030,0,2.1445),(.034,.98,.011),MT,.002)]
t=box((0,0,.006),(.118,.998,.014),MM,.004,None,3,cuts=40); v=verts(t); v[:,2]-=.0035*np.exp(-(v[:,1]/.25)**2)*(v[:,2]>.004); setv(t,v); L.append(t)
for z in (.24,1.06,1.88):
    L.append(box((-.012,-.4985,z),(.034,.0025,.090),MM,.0008)); L.append(lathe([(0,-.047),(.0045,-.047),(.0062,-.044),(.0062,.044),(.0045,.047),(0,.047)],MM,14,Matrix.Translation((-.033,-.494,z))))
    for q in (-.03,0,.03): L.append(lathe([(0,.0022),(.003,.002),(.0042,0)],MM,10,Matrix.Translation((-.012+.006*(q!=0),-.4972,z+q))@Matrix.Rotation(-math.pi/2,4,'X')))
L.append(box((-.012,.4988,1.0),(.030,.0022,.130),MM,.0008))
ship('DoorFrame',L,views=((160,10),(200,20),(180,-15)),res=360,lens=50); done('DoorFrame')
