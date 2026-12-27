"""Pick-head fire axe: forged head with worn red paint and a ground edge, hickory handle with tape. Handle runs along Z, blade towards +X, pivot mid-handle."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from fr_bl import *
HZ=.345
def steel():
    x,y,z=sep(pos()); n=noise(38,6); fine=noise(260,4,.65,off=3.); grind=noise(520,3,.6,(.05,1,1),3.); long_=noise(300,2,.6,(.10,1,1),6.)
    head=ss(.3915,.3905,z)  # the little steel wedge in the handle's end is never painted
    # paint stops in a worn, uneven line well behind the ground bevel; chips cluster on edges and near the cutting end
    paint=ss(.140,.131,x+(n-.5)*.022+(fine-.5)*.006)*ss(-.160,-.146,x+(noise(60,4,off=2.)-.5)*.02)*head; e=edge(.0035); near=ss(.02,.13,x)
    big=noise(17,5,.62,off=31.); wear=noise(8,3,.5,off=52.); chip=ss(.418,.452,n*.20+big*.30+fine*.09+(wear-.5)*.42+.085+e*.42+near*.05+ss(.034,.014,ab(x))*.05); scr=ss(.62,.66,long_)*ss(.44,.56,noise(24,3,off=12.))
    p=(paint*(1.0-chip)*(1.0-scr*.75)).sat(); bevel=ss(.147,.153,x+(n-.5)*.007); keen=ss(.1655,.1695,x+(fine-.5)*.002)
    red=mix((.026,.0072,.0060),(.013,.0054,.0048),ss(.35,.70,noise(20,5,off=4.))); red=mix(red,(.040,.017,.013),ss(.55,.75,noise(9,4,off=15.))*.45)
    soot=(ss(.36,.66,noise(11,6,.62,off=7.))*.95+ss(.8,.35,cav(.02))*.6).sat(); red=mix(red,(.0095,.0085,.0078),soot)
    pit=ss(.60,.72,noise(120,4,.6,off=41.))*ss(.50,.66,noise(19,3,off=43.)); st=mix((.058,.054,.050),(.022,.020,.019),ss(.35,.65,n)); st=mix(st,(.046,.022,.011),ss(.47,.66,noise(42,6,.62,off=9.))*.85); st=mix(st,(.022,.016,.012),pit*.8); st=mix(st,(.300,.294,.284),bevel); st=mix(st,(.120,.116,.110),bevel*ss(.42,.60,grind)*.40); st=mix(st,(.090,.060,.040),ss(.56,.70,noise(48,5,off=19.))*bevel*.6); st=mix(st,(.42,.415,.405),keen*ss(.30,.5,noise(70,3,off=23.))*.8); st=mix(st,(.030,.026,.022),soot*(1.0-bevel*.35)*.7)
    ro=mix(.56-bevel*.13-keen*.05+(grind-.5)*(.25-bevel*.13)+soot*.2+pit*.12,.80+(fine-.5)*.22+soot*.10,p); return mix(st,red,p),ro,(1.0-p)*(.78-bevel*.20)*(1.0-soot*(1.0-bevel)*.45)*(1.0-pit*.5),p*.00011+(grind-.5)*.00008*(1.0-p)+((noise(75,4,.6,off=77.)-.5)*.00016+n*.00012+(fine-.5)*.00006)*(1.0-bevel*.88)-chip*.00005-pit*.00016*(1.0-p)*(1.0-bevel)
def wood():
    x,y,z=sep(pos()); g=noise(130,5,.6,(1,1,.035)); r=sin(noise(26,3,.5,(1,1,.05),2.)*70.)*.5+.5; w=noise(14,4,off=3.)
    c=mix((.092,.062,.036),(.042,.025,.014),(g*.7+r*.45-.1).sat()); hand=mx(ss(.16,.02,ab(z-.08)),ss(.16,.02,ab(z+.24))); c=mix(c,(.055,.036,.022),(hand*.45+ss(.45,.72,w)*.55).sat()); c=mix(c,(.14,.10,.062),edge(.003)*.25)
    c=mix(c,(.082,.074,.063),ss(.50,.70,noise(26,5,.6,(1,1,.12),61.))*.55); c=mix(c,(.018,.014,.011),ss(.60,.68,noise(150,3,.5,(1,1,.03),8.))*.8); c=mix(c,(.020,.017,.014),(ss(.02,.33,z+(w-.5)*.22)*.80+ss(.46,.68,noise(30,5,.6,(1,1,.25),21.))*.55).sat()); return c,.76-hand*.14+(g-.5)*.2,0.,g*.00060+r*.00025-ss(.60,.68,noise(150,3,.5,(1,1,.03),8.))*.0007-ss(.62,.76,noise(38,4,off=51.))*.00018
def tape():
    x,y,z=sep(pos()); a=S(_nd2('ARCTAN2',y,x)); t=frac(z/.021+a/6.2832); w=noise(900,2); return mix((.022,.021,.020),(.060,.055,.050),ss(.45,.7,noise(40,4))*.8+edge(.003)*.3),.82,0.,ss(0.,.10,t)*.0007+w*.00012+ss(.55,.7,noise(60,3))*.0003
def _nd2(op,a,b): 
    import fr_bl; n=fr_bl._nd('Math',operation=op); fr_bl._in(n,0,a); fr_bl._in(n,1,b); return n.outputs[0]
MS,MW,MT=mat('steel',steel),mat('wood',wood),mat('tape',tape)
# head: rounded cross-sections swept from pick tip to cutting edge
N=Noise(4); X=np.concatenate([np.linspace(-.185,-.032,34),np.linspace(-.029,.029,14),np.linspace(.033,.150,30),np.linspace(.153,.1735,10)]); X=np.unique(np.round(np.concatenate([X[(abs(abs(X)-.030)>.0065)&(abs(X-.143)>.003)],[-.0365,-.0350,-.0335,-.0268,-.0258,-.0245,.0245,.0258,.0268,.0345,.0360,.0375,.1405,.1424,.1436,.1455]]),5)); seg=48; V=[]
for x in X:
    up=1.12*np.interp(x,[-.185,-.12,-.032,0,.032,.08,.13,.1735],[.004,.014,.024,.027,.026,.033,.049,.058])+.005*math.exp(-(x/.026)**8); dn=1.12*np.interp(x,[-.185,-.12,-.032,0,.032,.08,.13,.1735],[.0035,.015,.025,.028,.029,.043,.068,.080])+.007*math.exp(-(x/.026)**8)
    hy=np.interp(x,[-.185,-.12,-.034,-.026,.026,.036,.09,.143,.1735],[.0042,.0150,.0205,.0285,.0285,.0215,.0155,.0112,.0008]); droop=-.030*max(0,(-x-.03)/.155)**1.7; pw=.17
    for a in np.arange(seg)*2*math.pi/seg:
        c,s=math.cos(a),math.sin(a); z=np.sign(s)*abs(s)**pw*(up if s>0 else dn); y=np.sign(c)*abs(c)**(.30 if x<.135 else .45)*hy; bow=-.016*(z/.07)**2*sst(.09,.1735,x); V.append((x+bow,y,HZ+z+droop))
n=len(X); F=[(i*seg+k,i*seg+(k+1)%seg,(i+1)*seg+(k+1)%seg,(i+1)*seg+k) for i in range(n-1) for k in range(seg)]+[tuple(range(seg))[::-1],tuple((n-1)*seg+k for k in range(seg))]
h=obj('head',V,F,MS); v=verts(h); nk=N(v*[0,0,1]+.3,55,2); v[:,0]-=sst(.166,.1735,v[:,0])*np.maximum(nk-.63,0)*.020; setv(h,v); mod(h,'SUBSURF',levels=1); warp(h,8,16,.0003,1); warp(h,9,120,.00030,2)
v=verts(h); d_=N(v,70,2); setv(h,v-norms(h)*(np.maximum(d_-.70,0)*.004)[:,None]*sst(.170,.150,v[:,0])[:,None]); v=verts(h); print('head',v.min(0),v.max(0),flush=True)
# handle: oval, swelling at the grip, curved toe
zz=np.linspace(-.445,.400,150); seg=32; V=[]
for z in zz:
    rx=1.27*np.interp(z,[-.445,-.436,-.41,-.37,-.25,0,.25,.32,.392],[.012,.0225,.0235,.0195,.0172,.0178,.0200,.0215,.0205]); ry=1.27*np.interp(z,[-.445,-.436,-.41,-.37,-.25,0,.25,.32,.392],[.008,.0140,.0148,.0128,.0122,.0130,.0142,.0155,.0150]); bx=.016*sst(-.25,-.445,z)-.006*math.sin((z+.1)*5)
    V+=[(bx+rx*math.cos(a),ry*math.sin(a),z) for a in np.arange(seg)*2*math.pi/seg]
n=len(zz); F=[(i*seg+k,i*seg+(k+1)%seg,(i+1)*seg+(k+1)%seg,(i+1)*seg+k) for i in range(n-1) for k in range(seg)]+[tuple(range(seg))[::-1],tuple((n-1)*seg+k for k in range(seg))]
H=obj('handle',V,F,MW); warp(H,3,14,.0024,3); v=verts(H); q_=N(v*[1,1,.35],60,3); setv(H,v-norms(H)*(np.maximum(q_-.66,0)*.010)[:,None]); wedge=box((0,0,.4015),(.038,.0055,.007),MS,.0006,euler(0,0,4))
idx=[i for i,z in enumerate(zz) if -.335<z<-.165]; vv=verts(H); V=[]
for q,i in enumerate(idx):
    ring=vv[i*seg:(i+1)*seg]; c=ring.mean(0); V+=[tuple(c+(p-c)*(1+(.0013+.0006*((zz[i]/.021+k/seg)%1))/.0195)) for k,p in enumerate(ring)]
n=len(idx); F=[(i*seg+k,i*seg+(k+1)%seg,(i+1)*seg+(k+1)%seg,(i+1)*seg+k) for i in range(n-1) for k in range(seg)]; T=obj('tape',V,F,MT); mod(T,'SOLIDIFY',thickness=.0012,offset=-1)
finish('Axe',[h,H,wedge,T],2048,views=((80,12),(20,30),(100,-10)),zoom=1.0)
done('Axe')
