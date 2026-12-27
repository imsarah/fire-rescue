"""Cheap chipboard bookshelf 75 x 27 x 188 cm, sagging, half emptied: books, boxes, a jar, papers. Back at -Y; front faces +Y in Blender. Pivot on the floor, centre."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from fr_bl import *
def lam():
    x,y,z=sep(pos()); g=noise(26,5,.6,(1,1,.05)); n=noise(5,5,off=2.); e=edge(.003); c=mix((.180,.115,.062),(.105,.062,.032),g); c=mix(c,(.27,.21,.13),ss(.5,.62,noise(30,4,off=5.)*.6+e*.5)); so=ss(.9,1.9,z+(n-.5)*.7); return mix(c,(.016,.014,.012),so*.92),.45+so*.45,0.,g*.0002
def books():
    x,y,z=sep(pos()); q=cells(1,(33,.01,2.6)); n=noise(20,5); h=q[0]; c=mix(mix((.115,.028,.022),(.030,.050,.085),ss(.3,.32,h)),mix((.150,.125,.075),(.040,.060,.038),ss(.75,.77,h)),ss(.5,.52,h)); ti=ss(.5,.56,noise(210,1,.5,(1,1,.3),3.))*ss(.10,.09,ab(frac(z*2.9)-.55)); c=mix(c,(.30,.26,.17),ti*.6*ss(.5,.52,q[1])); so=ss(.8,1.8,z+(n-.5)*.5); return mix(mix(c,(.05,.042,.034),ss(.4,.7,n)*.6),(.013,.012,.011),so*.9),.8,0.,n*.0006
def page(): n=noise(12,4); so=ss(.9,1.9,sep(pos())[2]); return mix(mix((.33,.30,.23),(.19,.15,.10),n),(.03,.025,.02),so*.85),.9,0.,noise(300,1,.5,(1,.03,1))*.0008
def card(): n=noise(9,5); return mix((.19,.125,.068),(.075,.05,.03),n),.88,0.,n*.0008
ML,MB,MP,MC=mat('l',lam),mat('b',books),mat('pg',page),mat('cd',card); R=np.random.default_rng(8); W,D,H=.75,.27,1.88; L=[]
for s in (-1,1): L.append(warp(box((s*(W/2-.009),0,H/2),(.018,D,H),ML,.0012,None,1,cuts=30),3+s,2,.004))
zs=[.075,.42,.775,1.125,1.475,1.862]
for i,z in enumerate(zs):
    b=box((0,0,z),(W-.036,D-.012,.018),ML,.0012,None,1,cuts=24); v=verts(b); v[:,2]-=[0,.010,.019,.013,.016,.001][i]*(1-(v[:,0]/(W/2))**2); setv(b,v); L.append(b)
L.append(box((0,-D/2+.004,H/2),(W-.02,.005,H-.06),ML,0)); L.append(box((0,D/2-.02,.035),(W-.036,.016,.07),ML,.001))
def book(x,z,t,h,d,lean=0,lay=False,y0=.0):
    g=[box((0,0,h/2),(t,d,h),MB,.0015,None,1)]; pg=box((0,-.003 if not lay else 0,h/2),(t-.005,d+.001,h-.007),MP,0); v=verts(pg); g.append(pg); o=join(g,'bk'); R_=euler(0,lean,R.normal(0,2)) if not lay else euler(0,90,R.normal(90,14)); return place(o,(x,y0+R.normal(.0,.012),z),R_)
def sagz(i,x): return zs[i]+.0095-[0,.010,.019,.013,.016,.001][i]*(1-(x/(W/2))**2)
for i,(a,b,fill) in enumerate([(-.33,.20,.95),(-.34,.33,.9),(-.10,.33,.8),(-.33,.05,.75),(-.2,.3,.5)]):
    x=a; ln=0
    while x<b:
        t=R.uniform(.014,.045); 
        if R.random()<fill: L.append(book(x+t/2,sagz(i,x),t,R.uniform(.17,.255),R.uniform(.12,.19),R.normal(0,1.2)+(9 if x+t*2>b else 0)))
        x+=t+.0012+(R.uniform(.02,.06) if R.random()<.06 else 0)
for k in range(4): L.append(book(-.24,sagz(2,-.24)+.004+.030*k,.027,.215,.15,0,True))
L.append(warp(box((.27,.0,sagz(0,.27)+.085),(.17,.19,.165),MC,.003,euler(0,0,5),1,cuts=8),4,9,.006)); L.append(warp(box((.22,.0,sagz(3,.22)+.06),(.22,.17,.115),MC,.003,euler(0,0,-8),1,cuts=8),7,9,.006))
L.append(place(lathe([(0,0),(.036,0),(.040,.006),(.041,.09),(.034,.104),(.034,.112),(.037,.113),(.037,.126),(0,.127)],MC,28),(.10,.03,sagz(3,.1))))
finish('Shelf',L,1024,tris=15000,views=((-90,8),(-55,12),(-125,20)),zoom=1.05); done('Shelf')
