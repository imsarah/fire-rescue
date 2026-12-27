"""Structural fire glove gripping a handle along Z at the origin, with cuff and turnout-coat sleeve running back towards -X. Right hand; mirror in Y for the left."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from fr_bl import *
# Blender +Y is Unreal -Y, so the right-hand (outer) side is -Y here
def leather():
    import fr_bl
    p=pos(); x,y,z=sep(p); n=noise(45,5); g=vor(520); fine=noise(300,3,off=8.); w=ss(.40,.64,noise(13,6,off=6.)); grip=ss(.30,.62,noise(34,4,off=11.))*ss(-.004,.030,x); cr=noise(150,4,.6,(1,1,.35),3.)
    # sewn seams along both sides of every finger, a double row of thread beside them
    a=fr_bl._m('ARCTAN2',y,x); fz=ab(frac((z+.0515+(n-.5)*.0016)/.026)-.5)*.026; fing=ss(-.026,-.016,x)*ss(.062,.056,ab(z)); seam=ss(.0011,.0003,ab(fz-.0088))*fing; dash=ss(.30,.36,frac(a*11.5))*ss(.98,.92,frac(a*11.5)); flat=ss(.80,.55,ab(upz())); seam=seam*(.25+.75*flat); st=ss(.00055,.00028,ab(fz-.0068))*fing*dash*flat
    # suede patch over the back of the hand and knuckles, with its own hem
    d=mx(mx(ab(z+.002)-.044,(-.074)-x),x-(-.016))+(n-.5)*.002; outer=ss(-.026,-.034,y); patch=ss(.0004,-.0004,d)*outer; hem=ss(.0010,.0003,ab(d+.0002))*outer; st2=ss(.00065,.00035,ab(d+.0034))*outer*ss(.32,.38,frac((x+z)*230.))
    tp=x-.006+(n-.5)*.003; tips=ss(-.0004,.0004,tp); hem2=ss(.0011,.0003,ab(tp)); st3=ss(.00065,.00035,ab(ab(tp+.0040)-.0011))*ss(.30,.36,frac((z+y*.7)*210.)); st=mx(mx(st,st2),st3); sp=(z-.018)+(x+.05)*.45+(n-.5)*.005; inn=ss(.004,-.004,x)*ss(-.040,-.032,y); hem3=ss(.0011,.0003,ab(sp))*inn; st=mx(st,ss(.00065,.00035,ab(ab(sp)-.0030))*inn*ss(.30,.36,frac((x-y*.6)*210.))); lines=mx(mx(mx(seam,hem),hem2),hem3); hq=x+.040+(z+.01)*.25+(n-.5)*.003; heel=ss(.0004,-.0004,hq); hem4=ss(.0012,.0003,ab(hq)); st=mx(st,ss(.00065,.00035,ab(ab(hq+.0040)-.0011))*ss(.30,.36,frac((z+y*.7)*210.))); lines=mx(lines,hem4); sq=z-.028+(n-.5)*.003; sad=ss(-.0004,.0004,sq)*ss(.007,.0062,x); hem5=ss(.0012,.0003,ab(sq))*ss(.007,.006,x); mid=ab(x+.021+(y+.03)*.35+(n-.5)*.003); st=mx(st,ss(.00070,.00035,ab(mid-.0016))*ss(.030,.034,z)*ss(.30,.36,frac((y+z*.4)*210.))); lines=mx(mx(lines,hem5),ss(.0011,.0003,mid)*ss(.030,.034,z)); blk=mx(mx(mx(patch,tips),heel),sad)      # the heel of the hand and the wrist are black reinforced suede
    c=mix((.066,.031,.0115),(.026,.0125,.0050),noise(28,5,.62,off=17.)); c=mix(c,mix((.0135,.0125,.0120),(.0070,.0065,.0062),n),blk*.95); c=mix(c,(.013,.0095,.0070),(w*.62+grip*.35+ss(.70,.25,cav(.012))*.32+lines*.85).sat()); c=mix(c,(.150,.088,.042),(edge(.005)*.45*ss(.42,.6,fine)).sat()); c=mix(c,(.150,.128,.085),st*(1.0-w*.6)*.75)
    return c,(.80+(n-.5)*.16+blk*.12-w*.06-edge(.006)*.08).sat(),0.,g*.00062+ss(.53,.49,cr)*.0008+n*.0006-lines*.0011+st*.0009+blk*.0009+fine*(.0002+blk*.0004)+ss(.55,.42,noise(70,4,.6,(1,1,.6),19.))*blk*.0007

def knit():
    x,y,z=sep(pos()); a=noise(60,3); return mix((.030,.029,.028),(.055,.050,.045),a),.95,0.,sin(vor(300)*30.)*.0004+a*.0005
def axis_(p,v,c):
    import fr_bl; n=fr_bl._nd('VectorMath',operation='DOT_PRODUCT'); fr_bl._in(n,0,p); n.inputs[1].default_value=tuple(float(q) for q in v); return S(n.outputs['Value'])-float(c)
def cloth():
    # turnout-coat canvas: ripstop weave, two felled seams with double stitching, a leather forearm patch, soot rubbed on the folds and wet dark blotches
    import fr_bl
    p=pos(); x,y,z=sep(p); wv=sin(x*3200.+z*1500.)*sin(z*3200.-x*1200.+y*1800.); n=noise(20,5); s=axis_(p,D,W0@D); a=fr_bl._m('ARCTAN2',axis_(p,Vv,W0@Vv),axis_(p,Uu,W0@Uu))
    st=ss(.40,.66,noise(8,6,.62,off=5.)); blot=ss(.54,.60,noise(15,5,.6,off=31.)); lines=0.; thr=0.
    for a0 in (SEAM1,SEAM2):
        d=ab(sin((a-a0)*.5))*2.*.070+(n-.5)*.002; front=ss(.3,.2,d); lines=mx(lines,ss(.0042,.0030,d)*front); thr=mx(thr,ss(.0009,.0005,ab(ab(d-.0050)-.0016))*ss(.28,.36,frac(s*230.)))
    pt=mx(ab(s-.335)-.075,ab(sin((a-SEAM1-1.55-3.1416)*.5))*.14-.040)+(n-.5)*.003; patch=ss(.0005,-.0005,pt); hem=ss(.0014,.0003,ab(pt)); thr=mx(thr*(1.0-patch),ss(.0008,.0004,ab(pt+.0050))*ss(.28,.36,frac((s+a*.07)*230.)))
    lines=mx(lines*(1.0-patch),hem)
    c=mix((.050,.038,.024),(.030,.023,.016),n); big=ss(.44,.60,noise(6.5,4,.6,off=51.)); c=mix(c,(.013,.0115,.010),(big*.80+ss(.24,.46,s)*.30).sat()); c=mix(c,(.020,.018,.016),patch*.9); c=mix(c,(.030,.024,.017),blot*.65*(1.0-patch)); c=mix(c,(.011,.010,.009),(st*.80+ss(.70,.30,cav(.035))*.95+lines*.9).sat()); c=mix(c,(.105,.084,.055),(edge(.009)*.85*(1.0-st*.6)).sat()); c=mix(c,(.17,.15,.10),thr*(1.0-st*.6)*.7)
    cr=noise(70,4,.6,(1,1,1),8.); cr2=noise(38,5,.6,(1,1,1),13.)
    return c,(.90-patch*.14-blot*.12).sat(),0.,wv*.00012+n*.0008+ss(.030,.0,ab(cr-.5))*-.0008+ss(.025,.0,ab(cr2-.5))*-.0013-lines*.0014+thr*.0007+patch*.0010
def trim():
    p=pos(); d=trimd(p); n=noise(26,5,off=2.); sil=ss(.0125,.0115,ab(d)); g=vor(700); dirt=ss(.38,.66,n)
    c=mix((.30,.33,.03),(.42,.42,.40),sil); c=mix(c,(.035,.030,.025),dirt*.85); return c,mix(.7,.38,sil*(1.0-dirt)),0.,g*.00012+ss(.0010,0.,ab(ab(d)-.012))*-.0004
D=np.array([-.80,-.30,-.52]); D/=np.linalg.norm(D); W0=np.array([-.062,-.052,-.012])
TR=.155; Uu=np.cross(D,[0,0,1]); Uu/=np.linalg.norm(Uu); Vv=np.cross(D,Uu); SEAM1,SEAM2=-2.2,.75
def trimd(p):
    import fr_bl; n=fr_bl._nd('VectorMath',operation='DOT_PRODUCT'); fr_bl._in(n,0,p); n.inputs[1].default_value=tuple(D); return S(n.outputs['Value'])-(float(W0@D)+TR)
def cuffm():
    p=pos(); n=noise(24,4,off=2.); rb=sin(trimd(p)*1500.); c=mix((.040,.038,.036),(.020,.019,.018),n); c=mix(c,(.012,.011,.010),ss(.2,-.8,rb)*.7); return c,.94,0.,rb*.0007+noise(400,2)*.0003
MF_=mat('cuffm',cuffm); ML,MK,MC,MR=mat('leather',leather),mat('knit',knit),mat('cloth',cloth),mat('trim',trim)
F=Field((-.135,-.115,-.095),(.086,.072,.100),.0014); P=F.P; N=Noise(3)
pol=lambda th,r,z:(r*math.cos(math.radians(th)),-r*math.sin(math.radians(th)),z)
palm=F.box((-.022,-.049,-.001),(.051,.0195,.050),.0175,rotm('Z',-14)); F.d=palm
F.add(F.ell((-.030,-.046,.030),(.036,.021,.022)),.012); F.add(F.ell((-.050,-.050,-.022),(.034,.021,.024)),.012)
for i,(z,l) in enumerate([(.0395,1.),(.0135,1.03),(-.0125,1.0),(-.0375,.90)]):
    r=[.0166,.0170,.0166,.0152][i]; dz=[.002,.0,-.001,-.002][i]
    j=[(5,.0035,.0015),(-4,.0005,-.0010),(3,.0042,.0012),(-6,.0010,-.0022)][i]; r*=1.09; p=[pol(78,.055,z),pol(38+j[0],.0540+j[1],z+dz+j[2]),pol(-6+j[0],.0480+j[1],z+dz*1.4+j[2]),pol(-58*l+j[0],.0430+j[1]*.6,z+dz*1.2-j[2]),pol(-104*l,.0385,z+dz-j[2]),pol(-141*l,.0375,z+dz)]; f=F.chain(p,[r*1.08,r*1.12,r*.96,r*1.07,r*.98,r*.98],.006)
    F.add(f,.0052 if i else .008)
F.d=smin(F.d,palm,.010)
F.add(F.chain([(-.052,-.034,.026),(-.047,-.006,.044),(-.030,.022,.052),(-.002,.0365,.053),(.016,.036,.052)],[.0215,.0200,.0185,.0172,.0145],.004),.006)
w=W0; F.add(F.chain([tuple(w-D*.022),tuple(w+D*.02),tuple(w+D*.055)],[.034,.0325,.036],.01),.014)
# leather creases and soft dents, then the slot for the handle
F.d+=(N(P,21,2)-.5)*.0125+(N(P,48,1)-.5)*.0016
# slack: ridged folds running round the fingers and across the back of the hand, uneven in depth, as in a stiff glove two sizes too big
th_=np.arctan2(-P[...,1],P[...,0]); w1,w2=N(P,19,1),N(P+.37,23,1)
f1=np.clip(np.sin(th_*5.5+w1*13+P[...,2]*22),0,1)**2; f2=np.clip(np.sin((P[...,0]*.55+P[...,2]*.9-P[...,1]*.3)*150+w2*12),0,1)**2
F.d-=f1*(.0003+.0021*sst(.35,.75,w2))*sst(-.050,-.012,P[...,0]); F.d-=f2*(.0004+.0026*sst(.35,.75,w1))*sst(-.008,-.038,P[...,0])
# leather bunches on the inside of each finger bend and folds across the joints
th=np.degrees(np.arctan2(-P[...,1],P[...,0])); fm=sst(-.022,-.008,P[...,0])
for t0,dp,wd in((38,.0030,5.),(-6,.0034,5.4),(-18,.0016,3.6),(-56,.0028,5.),(-100,.0018,4.4)): F.d+=fm*dp*.62*(.35+1.1*sst(.35,.65,N(P+t0*.01,40,1)))*np.exp(-((th-t0-(N(P,24,2)-.5)*30)/(wd*2.1))**2)
tm=sst(.030,.038,P[...,2])*sst(-.034,-.018,P[...,1]); tq=P[...,1]+.35*P[...,0]+(N(P,60,2)-.5)*.008
for t0,dp,wd in((-.020,.0020,.0022),(-.012,.0014,.0016),(.010,.0024,.0022),(.017,.0014,.0016),(.034,.0016,.0020)): F.d+=tm*dp*.6*np.exp(-((tq-t0)/(wd*2.0))**2)
F.d+=tm*.0009*np.exp(-((P[...,2]-.0535)/.0016)**2)
hd=np.sqrt((P[...,0]/1.28)**2+P[...,1]**2)-.0145; F.cut(hd,.003)
H=F.mesh('hand',ML,40000)
def ring(fr,to,r0,r1,ma,th,seg=72,n=26,fold=.0,sd=1,flare=0):
    u=np.cross(D,[0,0,1]); u/=np.linalg.norm(u); v=np.cross(D,u); Nn=Noise(sd); V=[]
    for t in np.linspace(0,1,n):
        c=W0+D*(fr+(to-fr)*t); r=r0+(r1-r0)*t+flare*(1-t)**6
        for a in np.arange(seg)*2*math.pi/seg:
            q=u*math.cos(a)+v*math.sin(a)*.90; p=c+q*r; f=(Nn(np.array([math.cos(a)*1.1,math.sin(a)*1.1,(fr+(to-fr)*t)*16+math.cos(a+1)*.8]),1.0,3)-.5)*2; f2=math.sin((fr+(to-fr)*t)*95+2.5*math.cos(a-.6)+f*3)*(.5+.5*math.cos(a+2.2)); V.append(p+q*(fold*(f+.55*f2)))
    F_=[(i*seg+k,i*seg+(k+1)%seg,(i+1)*seg+(k+1)%seg,(i+1)*seg+k) for i in range(n-1) for k in range(seg)]; o=obj('r',V,F_,ma); return mod(o,'SOLIDIFY',thickness=th,offset=-1)
def sleeve(fr,to,out,ma,seg,n):
    """Loose canvas buckles into sharp crossing ridges with slack hollows between them; bunched at the cuff, longer folds towards the elbow. The arm inside bends a little."""
    A,B=Noise(9),Noise(23); V=[]; tri=lambda q:1-abs((q%2.)-1)
    for s_ in np.linspace(fr,to,n):
        calm=1-.72*math.exp(-((s_-TR)/.034)**4); r0=.0580+.0070*min(1,max(0,(s_-.088)/.432))+.004*max(0,1-(s_-.0865)/.02)**2; ph=9.5*(max(s_,.0)/.52)**.78
        c=W0+D*s_+Vv*(-.016*math.sin((s_-.088)/.432*math.pi))
        for a in np.arange(seg)*2*math.pi/seg:
            q=Uu*math.cos(a)+Vv*math.sin(a)*.88; P0=np.array([math.cos(a),math.sin(a),s_*9.]); w=(A(P0,1.1,2)-.5)*2; w2=(B(P0+5.,1.1,2)-.5)*2; am=float(sst(.32,.66,A(P0+9.,1.4,2))); bm=float(sst(.36,.68,B(P0+17.,1.4,2)))
            h1=tri(ph*2.0+.85*math.sin(a+.6)+w*1.3)**1.7*(.25+.95*am); h2=tri(ph*1.45-1.25*math.sin(a+1.9)+w2*1.5+.4)**2.1*(.15+1.05*bm); h=max(h1,h2)+.30*min(h1,h2)
            V.append(c+q*(r0+out+calm*(.0195*(h-.40)+.0035*w)))
    F_=[(i*seg+k,i*seg+(k+1)%seg,(i+1)*seg+(k+1)%seg,(i+1)*seg+k) for i in range(n-1) for k in range(seg)]; o=obj('r',V,F_,ma); return mod(o,'SOLIDIFY',thickness=.0014,offset=-1) if out else o
parts=[H,ring(.004,.100,.0425,.0520,MF_,.0030,seg=84,n=22,fold=.0062,sd=5,flare=.005),ring(.02,.12,.0365,.040,MK,.002,n=12,fold=.001,sd=7),
sleeve(.088,.52,0.,MC,116,90),sleeve(TR-.025,TR+.025,.0013,MR,116,10),sleeve(.0865,.106,.0021,MC,116,5)]
finish('Glove',parts,2048,views=((-10,18),(110,12),(200,30)),zoom=1.25)
done('Glove')
