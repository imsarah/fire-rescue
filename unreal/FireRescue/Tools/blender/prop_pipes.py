"""Service run, 4 m: two painted pipes with couplings, one conduit, sagging cable bundle, clips, a junction box. Plus SM_FR_CableDrop: a melted cable hanging from the ceiling. Runs along +X, z=0 is the ceiling, wall at y=0 (room towards -Y)."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit_common import *
MM,MC,MT=slot('Metal',(.2,.195,.19)),slot('Cable',(.02,.02,.02)),slot('Trim',(.2,.18,.15)); R=np.random.default_rng(3); L=[]
def run(y,z,r,sg,mt): return tube([(x,y+.004*math.sin(x*2.3+y*90)*min(1,x*5,(4-x)*5),z-sg*math.sin(math.pi*x)**2) for x in np.linspace(0,4,33)],r,mt,20,2)
P=[(-.115,-.115,.045),(-.225,-.085,.027),(-.290,-.075,.013)]
for (y,z,r),m in zip(P,(MT,MT,MM)): L.append(run(y,z,r,.004,m))
for x,(y,z,r) in [(.62,P[0]),(2.9,P[0]),(1.7,P[1]),(3.3,P[1]),(.9,P[2]),(2.4,P[2])]:
    w=r*1.5; L.append(lathe([(r*.98,-w),(r*1.16,-w),(r*1.20,-w*.8),(r*1.20,-w*.45),(r*1.10,-w*.4),(r*1.10,w*.4),(r*1.20,w*.45),(r*1.20,w*.8),(r*1.16,w),(r*.98,w)],MT if r>.02 else MM,24,Matrix.Translation((x,y,z))@Matrix.Rotation(math.pi/2,4,'Y')))
for x in (.35,1.35,2.35,3.5):
    for y,z,r in P[:2]:
        a=np.linspace(-.2,math.pi+.2,18); L.append(tube([(x,y+(r+.003)*math.cos(q),z-(r+.003)*math.sin(q)) for q in a],.0024,MM,8,1,oval=4.5,up=[1,0,0])); L.append(tube([(x,y,z+r),(x+R.normal(0,.004),y,0)],.004,MM,8,1))
    L.append(box((x+.03,-.29,-.040),(.020,.034,.080),MM,.002))
L.append(warp(box((2.02,-.30,-.075),(.110,.085,.050),MM,.006,euler(0,3,2),3,cuts=10),2,12,.0012)); 
for sx in (-1,1): L.append(lathe([(0,.003),(.004,.0025),(.005,0)],MM,10,Matrix.Translation((2.02+sx*.04,-.30,-.101))@Matrix.Rotation(math.pi,4,'X')))
cl=[0,.35,1.35,2.02,2.7,3.5,4]
for k in range(7):
    pts=[]
    for a,b in zip(cl[:-1],cl[1:]):
        sg=R.uniform(.012,.060)*(b-a)*(1.7 if k>4 else 1)
        for t in np.linspace(0,1,6,endpoint=False): pts.append((a+(b-a)*t,-.335-.0075*(k%3)+R.normal(0,.002)*(0<t<1),-.030-.007*(k//3)-sg*4*t*(1-t)))
    pts.append((4,-.335-.0075*(k%3),-.030-.007*(k//3))); pts[0]=(0,)+pts[-1][1:]; L.append(tube(pts,R.choice([.0032,.0042,.0055]),MC,8,3))
for x in cl[1:-1]: L.append(box((x,-.342,-.036),(.016,.040,.030),MM,.002))
ship('Pipes',L,views=((60,-15),(110,-30),(20,-12)),res=360,zoom=1.8)
L=[]
for k in range(3):
    n=26; x=0;y=0;pts=[]
    for i in range(n): t=i/(n-1); pts.append((.03*k-.02+.10*math.sin(t*4+k)*t+.02*math.sin(t*11+k),.045*math.sin(t*3.1+k*2)*t,-t*[1.32,1.05,.62][k])); 
    L.append(tube(pts,[.0055+.0022*math.sin(i*1.9+k)*(i>9)*.6 for i in range(n)],MC,10,3))
    e=np.array(pts[-1]); 
    for q in range(3): L.append(tube([e+(0,0,.01),e+(R.normal(0,.006),R.normal(0,.006),-.02),e+(R.normal(0,.016),R.normal(0,.016),-.045)],.0011,MM,6,3))
L.append(warp(box((0,0,-.012),(.10,.10,.028),MM,.004,None,2,cuts=8),1,14,.003))
ship('CableDrop',L,views=((30,5),(120,5),(75,-20)),res=360); done('Pipes')
