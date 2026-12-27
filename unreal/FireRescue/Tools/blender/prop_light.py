"""Dead fluorescent ceiling light 1.24 m: dented steel tray, one tube left, heat-sagged and torn plastic diffuser. Along X, z=0 is the ceiling."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from fr_bl import *
def enamel():
    n=noise(14,5); z=sep(pos())[2]; c=mix((.38,.37,.33),(.27,.245,.19),n); r=ss(.55,.68,noise(30,5,off=4.)*.75+edge(.005)*.35); c=mix(c,(.10,.045,.022),r); return mix(c,(.035,.03,.026),ss(.4,.68,noise(7,5,off=8.))*.7),.45+r*.4,0.,n*.0004-r*.0003
def plastic():
    x,y,z=sep(pos()); n=noise(9,5); c=mix((.42,.37,.26),(.20,.135,.07),ss(.4,.65,n)); c=mix(c,(.025,.02,.017),ss(.56,.72,noise(12,5,off=5.))); return c,.42+n*.3,0.,sin(y*900.)*.0004+vor(60)*.0012*ss(.5,.7,n)
def glass(): x=sep(pos())[0]; return mix((.55,.55,.52),(.06,.055,.05),ss(.47,.60,ab(x))),.18+noise(20,4)*.3,0.,None
def alu(): return (.45,.44,.42),.4,1.,noise(80,3)*.0003
ME,MP,MG,MA=mat('en',enamel),mat('pl',plastic),mat('gl',glass),mat('al',alu); N=Noise(2)
tr=[(-.070,0),(-.070,-.010),(-.052,-.046),(-.030,-.050),(.030,-.050),(.052,-.046),(.070,-.010),(.070,0)]
def tray(u,v): i=v*(len(tr)-1); return (u-.5)*1.24,np.interp(i,range(8),[a for a,b in tr]),np.interp(i,range(8),[b for a,b in tr])
L=[warp(sheet(70,43,tray,ME,.0012),3,7,.0025)]
for s in (-1,1): L.append(box((s*.622,0,-.028),(.006,.146,.060),ME,.002)); 
for y in (-.036,.036):
    for s in (-1,1): L.append(warp(box((s*.592,y,-.066),(.022,.024,.036),MP,.003),4,30,.001))
for s in (-1,1): L.append(lathe([(0,-.012),(.0128,-.012),(.0128,.010),(.0120,.012),(.0125,.014)],MA,24,Matrix.Translation((s*.569,-.036,-.072))@Matrix.Rotation(s*-math.pi/2,4,'Y')))
L.append(lathe([(.0125,-.556),(.0125,.556)],MG,24,Matrix.Translation((0,-.036,-.072))@Matrix.Rotation(math.pi/2,4,'Y')))
def dif(u,v):
    a=(v-.5)*2; x=(u-.5)*1.22; P=np.stack([x,a,x*0],-1); sag=.075*np.exp(-((x-.18)/.22)**2)*(1-a**2*.8)+.10*sst(.33,.61,x)*(1-.5*a); return x,a*.082*(1-.18*sst(.3,.6,x)),-.022-.075*(1-np.abs(a)**2.6)-sag-(N(P,5,3)-.5)*.018
d=sheet(150,40,dif,MP,.0014); bm=bmesh.new(); bm.from_mesh(d.data); K=[f for f in bm.faces if (lambda c:((c.x+.33)/.12)**2+((c.y-.02)/.055)**2+(float(N(np.array(c),22,3))-.5)*1.7<.6)(f.calc_center_median())]; bmesh.ops.delete(bm,geom=K,context='FACES'); bm.to_mesh(d.data); bm.free(); L.append(d)
finish('Light',L,1024,views=((40,-28),(110,-14),(75,-60)),zoom=1.35); done('Light')
