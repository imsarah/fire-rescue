"""Closet fittings for a 150 cm wide closet: rail with hanging clothes to either side (gap in the middle), top shelf with boxes, a suitcase. Pivot on the floor at the middle of the back wall; room towards -X, width along Y."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from fr_bl import *
def cloth(a,b,k,kind=0,sc=700.):
    def f():
        p=pos(); x,y,z=sep(p); n=noise(5,5,off=k); wv=sin(z*sc)*sin(y*sc+x*sc); d=ss(.45,.72,noise(4,5,off=k+3.)); c=mix(a,b,n); c=mix(c,tuple(min(1.,q*1.9+.02) for q in a),ss(.55,.75,noise(17,5,off=k+9.))*.35)
        if kind==1: c=mix(c,(.17,.15,.12),ss(.80,.93,sin(x*210.))*.75)                                              # shirt stripes
        if kind==2: c=mix(mix(c,(.020,.018,.018),ss(.1,.5,sin(x*95.))*.6),(.020,.018,.018),ss(.1,.5,sin(z*95.))*.6)   # checked flannel
        if kind==3: wv=wv+sin(x*620.)*3.0; c=mix(c,(.015,.013,.012),ss(-.2,-.9,sin(x*620.))*.5)                         # ribbed knit
        c=mix(c,(.03,.026,.022),(d*.6+ss(.8,.35,cav(.05))*.6+ss(1.5,1.9,z)*.5).sat()); return c,.93,0.,wv*.0002+n*.002
    return f
def wood(): z=noise(24,5,.6,(1,.06,1)); return mix((.21,.145,.085),(.12,.075,.042),z),.6,0.,z*.0003
def met(): n=noise(60,4); return mix((.33,.32,.30),(.10,.075,.05),ss(.5,.68,n)),.38+n*.2,.8,n*.0002
def card(): x,y,z=sep(pos()); n=noise(8,5); t=ss(.026,.025,ab(y-.30))+ss(.026,.025,ab(y+.33)); return mix(mix((.205,.135,.075),(.12,.075,.042),n),(.30,.21,.10),t*.7),.88,0.,n*.001
def case(): n=noise(14,5); z=sep(pos())[2]; return mix(mix((.045,.030,.022),(.022,.016,.013),n),(.12,.09,.06),edge(.006)*.6),.6+n*.2,0.,vor(130)*.0012
def fibre(): p=pos(); x,y,z=sep(p); n=noise(9,6); sc=ss(.60,.66,noise(38,5,.6,(1,1,.25),off=5.)); c=mix((.105,.052,.030),(.050,.026,.017),n); c=mix(c,(.21,.155,.105),sc*.6); return mix(c,(.26,.20,.14),edge(.010)*.7),.66+n*.2,0.,vor(160)*.0010-sc*.0006
MV2=mat('fb',fibre)
MWD,MM,MC,MS=mat('wd',wood),mat('mt',met),mat('cd',card),mat('sc',case); CL=[mat('c%d'%i,cloth(a,b,i*3.1,(3,2,1,0,3)[i])) for i,(a,b) in enumerate([((.060,.070,.095),(.030,.035,.050)),((.145,.060,.045),(.085,.034,.028)),((.150,.135,.105),(.095,.082,.060)),((.040,.055,.042),(.022,.030,.024)),((.075,.065,.060),(.035,.030,.028))])]
R=np.random.default_rng(3); RX,RZ=-.34,1.86; L=[tube([(RX,-.745,RZ),(RX,0,RZ-.012),(RX,.745,RZ)],.0145,MM,18,8)]
L.append(warp(box((-.24,0,2.0),(.46,1.49,.018),MWD,.002,None,1,cuts=30),3,2,.004)); 
for s in (-1,1): L.append(box((-.24,s*.738,1.965),(.44,.018,.05),MWD,.002))
def garment(y,k,m,ln,wd,tw):
    N=Noise(k+20); n=46; g=70; V=[]
    for i in range(n):
        t=i/(n-1); z=RZ-.075-ln*t; hw=wd*np.interp(t,[0,.03,.10,.3,1],[.10,.62,.96,.92,1.06])/2; th=np.interp(t,[0,.05,.2,1],[.018,.035,.045,.060])
        for a in np.arange(g)*2*math.pi/g:
            c,s=math.cos(a),math.sin(a); f=1+.0; X=hw*np.sign(c)*abs(c)**.75; Y=th*np.sign(s)*abs(s)**.8; fold=.022*t**.6*(math.sin(X*46+k*2+2.5*(N(np.array([t*1.3,k*1.,.0]),2,2)))+.5*math.sin(X*83+k))*(1-.4*abs(c)); Y+=fold+(N(np.array([X*4,s,t*4+k]),1.,3)-.5)*.02; V.append((RX+X*math.cos(tw)-Y*math.sin(tw),y+X*math.sin(tw)+Y*math.cos(tw),z-.05*abs(X)/hw*wd*(t<.12)*(1-t*8)+.012*math.sin(X*12+k)*t))
    F=[(i*g+j,i*g+(j+1)%g,(i+1)*g+(j+1)%g,(i+1)*g+j) for i in range(n-1) for j in range(g)]; o=obj('g',V,F,m); mod(o,'SOLIDIFY',thickness=.0025); L.append(o)
    for s in (-1,1): # sleeves
        c0=(RX+s*(wd*.45)*math.cos(tw),y+s*wd*.45*math.sin(tw)); q=tube([(c0[0],c0[1],RZ-.115),(c0[0]+s*.035,c0[1]+.012,RZ-.30),(c0[0]+s*.030,c0[1]+.02,RZ-.52),(c0[0]+s*.022,c0[1]+.024,RZ-.115-min(.6,ln*.75))],[.044,.052,.046,.040],m,22,26,oval=.62); warp(q,k,9,.012); warp(q,k+3,24,.009); L.append(q)
        e=(c0[0]+s*.022,c0[1]+.024,RZ-.115-min(.6,ln*.75)); cu=tube([(e[0]+.043*math.cos(t),e[1]+.028*math.sin(t),e[2]+.020) for t in np.linspace(0,2*math.pi,19)],.0075,m,6,2,oval=1.); warp(cu,k+5,20,.004); L.append(cu); L.append(box((e[0],e[1],e[2]-.003),(.060,.034,.008),MS,.003,None,1))
    co=tube([(RX+(.070*math.cos(t))*math.cos(tw)-.034*math.sin(t)*math.sin(tw),y+(.070*math.cos(t))*math.sin(tw)+.034*math.sin(t)*math.cos(tw),RZ-.082-.016*math.cos(t)) for t in np.linspace(0,2*math.pi,25)],.0135,m,8,2); warp(co,k+7,18,.006); L.append(co)
    h=RZ+.0165; L.append(tube([(RX-.012,y,h+.004),(RX,y,h+.018),(RX+.018,y,h),(RX+.010,y,h-.030),(RX,y,h-.045),(RX,y,RZ-.075)],.0018,MM,8,6))
for k,(y,m,ln,wd,tw) in enumerate([(-.68,0,.98,.46,.05),(-.61,2,.74,.44,-.10),(-.53,1,.82,.45,.12),(-.44,4,1.12,.50,.02),(.70,3,1.05,.48,-.06),(.62,0,.70,.42,.10),(.55,2,.90,.46,-.04)]): garment(y,k,CL[m],ln,wd,tw)
for y,k in ((.42,1),(.35,2)): h=RZ+.0165; L.append(tube([(RX-.012,y,h+.004),(RX,y,h+.018),(RX+.018,y,h),(RX+.010,y,h-.03),(RX,y,h-.05)],.0018,MM,8,6)); L.append(tube([(RX,y,RZ-.034),(RX+.10,y+.004*k,RZ-.062),(RX+.21,y+.01,RZ-.11),(RX+.19,y+.01,RZ-.122),(RX,y,RZ-.122),(RX-.19,y-.01,RZ-.122),(RX-.21,y-.01,RZ-.11),(RX-.10,y,RZ-.062),(RX,y,RZ-.034)],.0022,MM,8,4))
for y,s,a in ((.30,(.34,.44,.24),4),(-.33,(.32,.38,.19),-6),(-.31,(.25,.30,.14),9)): z=2.01+s[2]/2+(.195 if s[0]==.25 else 0); L.append(warp(box((-.23,y,z),s,MC,.003,euler(0,0,a),1,cuts=10),int(y*50)+40,6,.008))
P=[warp(box((0,0,0),(.24,.40,.50),MV2,.020,None,4,cuts=10),31,5,.010)]                           # an old fibre suitcase standing on its side: sat-in body, metal lip, corner caps, two latches, a strap
P+=[box((-.01,0,0),(.007,.408,.508),MM,.002,None,1)]
P+=[box((sx*(.12-.016),sy*(.20-.018),sz*(.25-.018)),(.044,.046,.046),MS,.013,None,3) for sx in (-1,1) for sy in (-1,1) for sz in (-1,1)]
P+=[box((-.012,sy*.115,.256),(.040,.034,.012),MM,.003,None,2) for sy in (-1,1)]+[box((-.034,sy*.115,.252),(.012,.022,.016),MM,.003,None,1) for sy in (-1,1)]
P+=[warp(box((0,.02,0),(.252,.032,.512),MS,.003,None,1,cuts=8),33,6,.005),box((-.129,.02,.06),(.007,.046,.040),MM,.002,None,1)]
P+=[tube([(-.01,-.075,.255),(-.01,-.066,.285),(-.01,0,.293),(-.01,.066,.285),(-.01,.075,.255)],.0095,MS,12,5)]
for o in P: place(o,(-.17,.52,.262),euler(0,-6,3))
L+=P
# two old travel cases lying flat on top of each other: the survivor's seat (top at 41 cm)
def canvas(): n=noise(16,5); z=noise(900,2); return mix(mix((.085,.078,.052),(.040,.037,.027),n),(.020,.017,.014),ss(.48,.70,noise(6,5,off=9.))*.8),.88,0.,z*.0003+n*.0008
MV=mat('cv',canvas)
for zc,dx,wy,hz,a,ma,sd in ((.113,.42,.70,.220,2,MS,8),(.317,.385,.59,.182,-5,MV,15)):
    P=[warp(box((0,0,0),(dx,wy,hz),ma,.026,None,4,cuts=8),sd,4,.007)]                       # body, slightly sat in
    P+=[box((0,0,hz*.16),(dx+.007,wy+.007,.007),MM,.002,None,1)]                              # metal lip where lid meets case
    for s_ in (-1,1):
        P+=[warp(box((0,s_*wy*.29,0),(dx+.010,.034,hz+.010),MS,.003,None,1,cuts=6),sd+s_,5,.003),box((-dx/2-.006,s_*wy*.29,hz*.13),(.008,.046,.040),MM,.002,None,1)]
        P+=[box((-dx/2+.016,s_*(wy/2-.016),q*(hz/2-.016)),(.042,.042,.042),MS,.012,None,3) for q in (-1,1)]
        P+=[box((-dx/2-.004,s_*.085,-hz*.05),(.012,.020,.026),MM,.003,None,1)]
    P+=[tube([(-dx/2-.004,-.085,-hz*.05),(-dx/2-.020,-.070,-hz*.16),(-dx/2-.022,0,-hz*.20),(-dx/2-.020,.070,-hz*.16),(-dx/2-.004,.085,-hz*.05)],.0085,MS,10,6)]
    for o in P: place(o,(-.222,0,zc),euler(0,0,a))
    L+=P
finish('Closet',L,2048,tris=30000,views=((180,8),(150,12),(215,20)),zoom=1.1); done('Closet')
