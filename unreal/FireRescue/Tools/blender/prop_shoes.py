"""A pair of worn canvas trainers, left as they were kicked off. Toe towards +X, pivot on the floor between them."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from fr_bl import *
def canvas():
    p=pos(); x,y,z=sep(p); n=noise(20,5); wv=sin(x*2600.)*sin(y*2600.+z*2600.); d=ss(.38,.66,noise(14,5,off=4.)); c=mix((.105,.115,.135),(.070,.078,.095),n); c=mix(c,(.045,.036,.027),(d*.6+ss(.045,.028,z)*.5+ss(.8,.4,cav(.02))*.5).sat()); c=mix(c,(.19,.19,.19),edge(.004)*.4); return c,.90,0.,wv*.00010+n*.0010+ss(.55,.5,noise(70,3,off=8.))*.0006
def rubber():
    x,y,z=sep(pos()); n=noise(24,5); c=mix((.36,.34,.29),(.20,.17,.13),n); st=ss(.0012,.0006,ab(z-.021)); c=mix(c,(.12,.02,.018),st); c=mix(c,(.05,.04,.03),(ss(.40,.66,noise(35,5,off=3.))*.7+ss(.010,.0,z)*.5).sat()); return c,.62+n*.2,0.,ss(.0010,.0,ab(z-.013))*-.0006+vor(520)*.0003*ss(.012,.004,z)
def lace(): x=sep(pos())[0]; n=noise(60,3); return mix((.38,.36,.31),(.16,.13,.10),n),.92,0.,noise(700,1)*.0004
def inn(): n=noise(40,4); return mix((.10,.09,.075),(.05,.042,.034),n),.95,0.,n*.0008
MC,MR,ML,MI=mat('cv',canvas),mat('rb',rubber),mat('lc',lace),mat('in',inn)
def shoe(seed,tie):
    N=Noise(seed); F=Field((-.155,-.062,-.004),(.158,.062,.128),.0021); P=F.P; x,y,z=P[...,0],P[...,1],P[...,2]
    cy=.010*np.sin((x+.02)*14)*(x>-.1); hw=np.interp(x,[-.145,-.13,-.10,-.03,.04,.09,.125,.142],[.008,.026,.034,.031,.041,.045,.032,.008]); out_=(np.abs(y-cy)-hw)*.8; ex=np.maximum(np.abs(x+.002)-.142,out_)
    top=np.interp(x,[-.145,-.13,-.09,-.05,-.02,.02,.06,.10,.135,.145],[.040,.080,.088,.078,.082,.078,.060,.048,.040,.02]); th=.0+top-z; t=np.clip(z/np.maximum(top,.02),0,1); up=np.maximum((np.abs(y-cy)-hw*(1.0-.52*t**2.4))*.8,(z-top)*.75); up=np.maximum(up,np.abs(x+.002)-.143); up=np.maximum(up,.016-z)
    up+=(N(P,24,3)-.5)*.006*sst(.02,.05,z); inner=np.maximum(np.maximum((np.abs(y-cy)-hw*(1-.52*t**2.4)+.0045)*.8,.026-z),x-.012-(z-.05)*.9); F.d=np.maximum(up,-inner); u=F.mesh('up',MC,8000)
    G=Field((-.155,-.062,-.004),(.158,.062,.040),.0021); x,y,z=G.P[...,0],G.P[...,1],G.P[...,2]; hw=np.interp(x,[-.145,-.13,-.10,-.03,.04,.09,.125,.142],[.012,.028,.036,.033,.043,.047,.034,.010]); cy=.010*np.sin((x+.02)*14)*(x>-.1); tp=np.interp(x,[-.14,0,.09,.12,.145],[.026,.023,.024,.034,.036]); G.d=smin(np.maximum(np.maximum((np.abs(y-cy)-hw)*.85,z-tp),np.maximum(.0+.010*sst(.07,.145,x)-z,np.abs(x+.002)-.145)),np.float32(1),.001); s=G.mesh('so',MR,5000)
    L=[u,s]; zt=lambda a:np.interp(a,[-.02,.02,.06,.10],[.083,.080,.062,.050])
    for i,a in enumerate(np.linspace(.004,.070,6)):
        w=.022+.002*i; c=.010*math.sin((a+.02)*14); sg=1 if i%2 else -1; L.append(tube([(a-.004*sg,c-w,zt(a)-.012),(a,c-w*.5,zt(a)+.0008),(a+.002*sg,c+w*.5,zt(a)+.0012),(a+.005*sg,c+w,zt(a)-.012)],.0024,ML,8,4,oval=.6))
    if tie: 
        R=np.random.default_rng(seed); 
        for sg in (-1,1): L.append(tube([(.002,.004+sg*.010,.084),(-.004,sg*.045,.082),(.012,sg*.060,.046),(.030,sg*.066,.010),(.055,sg*(.075+R.uniform(0,.02)),.004),(.085,sg*.070,.0035)],.0021,ML,7,5))
    return join(L,'s')
a=shoe(3,True); place(a,(.02,-.075,.001),euler(0,0,9)); b=shoe(8,True); v=verts(b); v[:,1]*=-1; setv(b,v); b.data.flip_normals(); place(b,(-.045,.092,.047),euler(83,4,-31))
v=verts(b); v[:,2]-=v[:,2].min(); setv(b,v); finish('Shoes',[a,b],1024,views=((40,28),(160,22),(-60,50)),zoom=1.15); done('Shoes')
