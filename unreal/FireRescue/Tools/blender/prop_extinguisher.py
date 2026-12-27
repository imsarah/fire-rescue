"""Fire extinguisher on its wall bracket: dented red cylinder, pressure gauge, squeeze handle, hose, plain made-up label. Wall at x=0 behind it, room towards +X, pivot at the base centre of the wall side."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from fr_bl import *
CX=.095
def red():
    x,y,z=sep(pos()); n=noise(18,5); e=edge(.004); ch=ss(.60,.63,noise(55,5,off=3.)*.8+e*.22); c=mix((.235,.016,.012),(.140,.014,.012),n)
    lab=ss(.054,.052,ab(y))*ss(.066,.064,ab(z-.27))*ss(CX,CX+.01,x); ln=ss(.5,.53,frac(z*95.))*ss(.47,.52,noise(260,1,.5,(1,1,.05),4.))*ss(.046,.044,ab(y))*ss(.315,.31,z); hd=ss(.334,.332,z)*ss(.316,.318,z); lc=mix((.40,.385,.33),(.05,.05,.05),ln); lc=mix(lc,(.16,.02,.015),hd); lc=mix(lc,(.10,.07,.04),ss(.5,.7,noise(26,5,off=8.))*.7)
    c=mix(c,lc,lab*ss(.36,.40,noise(42,4,off=2.)+ss(.0,.03,.052-ab(y))*.3)); c=mix(c,(.17,.15,.13),ch); dust=ss(.35,.65,noise(9,5,off=5.)); return mix(c,(.05,.042,.034),dust*.5),.30+dust*.3+ch*.3+lab*.2,0.,-1.0*ch*.0003+n*.0002
def dark(): n=noise(80,4); return mix((.022,.021,.020),(.06,.052,.045),n),.62,0.,n*.0002
def met(): n=noise(60,5); w=ss(.45,.65,n); return mix((.42,.41,.38),(.12,.09,.065),w),.32+w*.4,1.0-w*.7,n*.0002
def dial(): y,z=sep(pos())[1:]; r=((y-.0)*(y-.0)+(z-.478)*(z-.478))**.5; return mix(mix((.5,.5,.46),(.05,.18,.05),ss(.0,.002,z-.478)*ss(.007,.009,r)),(.02,.02,.02),ss(.0010,.0004,ab(y*.8-(z-.478)*.6))*ss(.010,.008,r)),.12,0.,None
MR,MD,MM,MG=mat('red',red),mat('dk',dark),mat('mt',met),mat('dl',dial); C=Matrix.Translation((CX,0,0))
b=lathe([(0,.012),(.052,.012),(.062,.004),(.070,.004),(.074,.010),(.075,.022),(.075,.18),(.0752,.20),(.075,.345),(.072,.372),(.062,.396),(.046,.412),(.030,.420),(.021,.424),(.021,.436),(0,.436)],MR,64,C); mod(b,'SUBSURF',levels=1); v=verts(b)
for a,z0,r,d in ((-.4,.12,.03,.006),(1.1,.31,.022,.004),(-1.2,.23,.018,.003)): p=np.array([CX+.075*math.cos(a),.075*math.sin(a),z0]); w=np.exp(-((v-p)**2).sum(1)/r**2)*d; v[:,0]-=w*math.cos(a); v[:,1]-=w*math.sin(a)
setv(b,v); L=[b,lathe([(.0,.434),(.024,.434),(.0245,.450),(.018,.454),(.015,.470),(.015,.492),(0,.494)],MM,32,C)]
L+=[lathe([(0,0),(.0145,0),(.0150,.002),(.0150,.010),(.0130,.0115),(.0128,.0095)],MM,30,Matrix.Translation((CX+.014,0,.478))@Matrix.Rotation(math.pi/2,4,'Y')),lathe([(0,.0100),(.0129,.0100)],MG,30,Matrix.Translation((CX+.014,0,.478))@Matrix.Rotation(math.pi/2,4,'Y'))]
def lever(pts,w): 
    o=tube([(CX,y,z) for y,z in pts],.0022,MD if w<.02 else MM,10,5,oval=1.,up=[1,0,0]); v=verts(o); v[:,0]=CX+(v[:,0]-CX)*w/.0044; return setv(o,v)
L+=[lever([(.020,.492),(-.02,.498),(-.065,.514),(-.115,.520),(-.128,.512)],.024),lever([(.022,.470),(-.02,.466),(-.065,.456),(-.105,.440),(-.118,.426)],.021)]
L.append(tube([(CX+.0,.012,.485),(CX+.001,.040,.500),(CX+.002,.052,.492),(CX,.050,.478)],.0016,MM,8,5))
L.append(tube([(CX,.016,.462),(CX+.004,.050,.462),(CX+.010,.092,.420),(CX+.014,.100,.33),(CX+.014,.094,.23),(CX+.012,.092,.17)],.0085,MD,16,7)); L.append(lathe([(0,0),(.0095,0),(.0105,.004),(.0135,.055),(.0135,.075),(.012,.077),(0,.070)][::-1],MD,24,Matrix.Translation((CX+.012,.092,.11))))
for z in (.13,.335): L.append(tube([(CX+.0775*math.cos(a),.0775*math.sin(a),z) for a in np.linspace(-2.6,2.6,40)],.0014,MM,8,1,oval=7,up=[0,0,1]))
L+=[box((.006,0,.24),(.004,.040,.34),MM,.0012),box((.012,0,.008),(.05,.045,.004),MM,.001)]
finish('Extinguisher',L,1024,views=((15,12),(-50,15),(60,35)),zoom=1.1); done('Extinguisher')
