"""Things people leave in a hallway. SM_FR_Mail: spilled envelopes, leaflets, a rolled newspaper, a small parcel (all print is meaningless marks). SM_FR_Doormat: worn coir mat."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from fr_bl import *
R=np.random.default_rng(12)
def loc(c,a):
    x,y,z=sep(pos()); x=x-c[0]; y=y-c[1]; q=math.radians(a); return x*math.cos(q)+y*math.sin(q),y*math.cos(q)-x*math.sin(q)
def words(u,v,row,off,ln=.10): return ss(.48,.56,noise(330,1,.5,(1,.02,1),off,comb(u,flo(v/row)*.37,0.)))*ss(.62,.55,frac(v/row))*ss(.18,.25,frac(v/row))
def env(c,a,col,k):
    def f():
        u,v=loc(c,a); n=noise(12,4,off=k); b=mix(col,tuple(q*.78 for q in col),n); w=ss(.047,.0465,ab(u+.03))*ss(.017,.0165,ab(v+.012)); b=mix(b,(.30,.32,.33),w*(k%2)); t=words(u,v,.0062,k*3.1)*mx(w,ss(.02,.021,v)*ss(.038,.037,v)*ss(-.02,-.03,u)); b=mix(b,(.05,.05,.06),t*.85); st=ss(.012,.0115,ab(u-.088))*ss(.0145,.014,ab(v-.032)); b=mix(b,mix((.24,.07,.05),(.07,.12,.22),ss(.4,.6,noise(90,2,off=k))),st)
        b=mix(b,(.10,.075,.05),ss(.52,.72,noise(9,5,off=k+5.))*.75); foot=ss(.55,.6,noise(55,2,.5,(1,1,1),k+2.))*ss(.55,.65,noise(8,2,off=k+9.)); return mix(b,(.06,.05,.04),foot*.6),.78,0.,n*.0006
    return f
def leaf(c,a,k):
    def f():
        u,v=loc(c,a); p=cells(16,(1,1,.01),k*1.7); b=mix((.42,.41,.38),mix((.25,.08,.04),(.06,.13,.19),p[0]),ss(.03,.032,v)*ss(.5,.45,p[1])+ss(.45,.5,p[2])*ss(-.02,-.022,v)*.8); b=mix(b,(.04,.04,.045),words(u,v,.0052,k*2.3)*ss(.028,.026,v)*ss(-.018,-.016,v)); return mix(b,(.09,.07,.05),ss(.5,.7,noise(10,5,off=k))*.7),.45,0.,noise(14,3)*.0006
    return f
L=[]; N=Noise(4)
for k in range(9):
    c=(R.normal(0,.17),R.normal(0,.13)); a=R.uniform(0,360); w,h=[(.22,.11),(.24,.125),(.162,.114)][k%3]; col=[(.44,.42,.37),(.34,.27,.17),(.46,.45,.43),(.40,.38,.35)][k%4]; m=mat('e%d'%k,env(c,a,col,k) if k%4!=3 else leaf(c,a,k)); q=math.radians(a); cu=R.uniform(.002,.012); z0=.0015+k*.0016
    def f(u,v,c=c,q=q,w=w,h=h,cu=cu,z0=z0,k=k): X=(u-.5)*w; Y=(v-.5)*h; return c[0]+X*math.cos(q)-Y*math.sin(q),c[1]+X*math.sin(q)+Y*math.cos(q),z0+cu*(np.abs(u-.5)*2)**3+cu*.8*(np.clip(v-.5,0,1)*2)**4*(k%2)+.0012*np.sin(u*7+k)
    L.append(sheet(18,12,f,m,.0011))
def news(): x,y,z=sep(pos()); n=noise(10,4); t=words(y,x+z,.0046,1.); return mix(mix((.36,.34,.29),(.27,.24,.18),n),(.05,.05,.05),(t*.8+ss(.55,.58,noise(18,2,off=3.))*.55).sat()),.88,0.,n*.0006
MN=mat('nw',news); V=[(.012*(1+t*.16)*math.cos(t)+.0,0,.012*(1+t*.16)*math.sin(t)) for t in np.linspace(0,18,150)]; nr=sheet(150,14,lambda u,v:(np.interp(u,np.linspace(0,1,150),[q[0] for q in V])*(1+.10*np.sin(v*5)),(v-.5)*.31,np.interp(u,np.linspace(0,1,150),[q[2] for q in V])*(.86+.05*np.sin(v*7))),MN,.0007); place(nr,(-.26,.10,.047),euler(0,0,24)); L.append(nr)
def card():
    x,y,z=sep(pos()); n=noise(11,5); c=mix((.235,.150,.080),(.165,.100,.052),n); u,v=loc((.27,-.10),-17); tp=ss(.0245,.024,ab(v)); c=mix(c,(.33,.22,.10),tp*.8); lb=ss(.045,.0445,ab(u+.035))*ss(.030,.0295,ab(v-.045))*ss(.5,.9,upz()); c=mix(c,mix((.44,.43,.40),(.05,.05,.05),words(u,v,.0066,7.)),lb); c=mix(c,(.36,.25,.15),edge(.004)*.5); return mix(c,(.05,.036,.024),ss(.48,.7,noise(8,5,off=4.))*.7),.85-tp*.45,0.,sin(u*900.)*.00010+n*.0008
b=box((.27,-.10,.056),(.235,.165,.112),mat('cd',card),.003,euler(0,0,-17),2,cuts=14); warp(b,5,9,.005); L.append(b); v=verts(b); v[:,2]=np.maximum(v[:,2],.0005); setv(b,v)
for s in (-1,1): f_=sheet(12,8,lambda u,v,s=s:(.27+((u-.5)*.232)*.956-(s*(.0825-v*.074))*-.292*-1,-.10-(u-.5)*.232*.292+(s*(.0825-v*.074))*.956,.1135+.030*v*(1+.4*(s>0))-.004*np.sin(u*3)),bpy.data.materials['cd'],.003); L.append(f_)
finish('Mail',L,1024,views=((40,40),(200,35),(90,75)),zoom=1.25)
def coir():
    x,y,z=sep(pos()); n=noise(9,5); f=noise(420,3,.7); bd=ss(.255,.262,ab(x))+ss(.165,.172,ab(y)); c=mix((.135,.088,.046),(.070,.045,.025),f*.7+n*.3); c=mix(c,(.030,.024,.019),(bd.sat()*.8+ss(.45,.65,noise(6,4,off=3.))*.7).sat()); w=ss(.16,.02,ab(x))*ss(.12,.02,ab(y)); return mix(c,(.17,.12,.07),w*.35),.97,0.,f*.0045*(1.0-w*.5)
def ed(u,v): x,y=(u-.5)*.60,(v-.5)*.40; return x+(N(np.stack([u,v,u*0],-1),7,2)-.5)*.012,y+(N(np.stack([u,v,u*0+3],-1),7,2)-.5)*.012,.008+(N(np.stack([u,v,u*0+5],-1),40,2)-.5)*.004+.016*np.clip((u-.86)/.14,0,1)**2*(v>.4)*sst(.4,.9,v)
finish('Doormat',[sheet(90,60,ed,mat('co',coir),.013)],1024,views=((40,30),(200,30),(90,75)),zoom=1.2); done('Mail')
