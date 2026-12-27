"""Burnt structure. SM_FR_DebrisPile: collapsed joists, lath, plasterboard and ash that block the side branch. SM_FR_DebrisScatter: thin fall-out for floors. Pivot on the floor."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit_common import *
MC,MP,MA=slot('Char',(.02,.018,.016)),slot('Rubble',(.25,.23,.20)),slot('Ash',(.07,.065,.06))
def cracks(P,sc):
    """Alligator pattern: distance to cell borders."""
    q=P*sc; i=np.floor(q); f1=np.full(len(P),9.); f2=f1.copy()
    for a in np.ndindex(3,3,3):
        o=i+np.array(a)-1; h=np.sin(o@np.array([127.1,311.7,74.7]))*43758.5; r=np.stack([h%1,(h*1.7)%1,(h*2.3)%1],-1); d=((o+r-q)**2).sum(1); f2=np.minimum(f2,np.maximum(d,f1)); f1=np.minimum(f1,d)
    return np.sqrt(f2)-np.sqrt(f1)
def beam(c,s,rot,seed,cuts=70):
    b=box((0,0,0),s,MC,.006,None,2,cuts=cuts); v=verts(b); n=norms(b); N=Noise(seed); L=int(np.argmax(s)); t=np.abs(v[:,L])/(s[L]/2); th=1-.55*sst(.55,1.0,t)*(N(v+7,3,2)>.35); 
    for k in range(3):
        if k!=L: v[:,k]*=th*(1-.22*(N(v+k,5,3)))
    v[:,L]-=np.sign(v[:,L])*sst(.8,1,t)*N(v+3,16,2)*.10; v-=n*(.007*(1-sst(.0,.16,cracks(v*(np.where(np.arange(3)==L,.55,1.)),17))))[:,None]; setv(b,v); return place(b,c,rot)
def slab(R,c,s,rot,seed):
    """Broken plaster: an angular shard with a crumbly rim."""
    N=Noise(seed); Q=np.random.default_rng(seed); g=int(max(s[0],s[1])*40)+7; k=np.array(s); m=int(Q.integers(5,9)); an=np.sort((np.arange(m)+Q.uniform(-.36,.36,m))/m*2*np.pi); rr=Q.uniform(.55,1.05,m); X,Y=np.cos(an)*rr,np.sin(an)*rr
    def rad(t):
        t=np.mod(t-an[0],2*np.pi)+an[0]; i=np.clip(np.searchsorted(an,t,side='right')-1,0,m-1); j=(i+1)%m; dx,dy=np.cos(t),np.sin(t); ex,ey=X[j]-X[i],Y[j]-Y[i]; return (X[i]*ey-Y[i]*ex)/(dx*ey-dy*ex+1e-9)
    def f(u,v): x,y=(u-.5)*2,(v-.5)*2; t=np.arctan2(y,x); q=np.maximum(np.abs(x),np.abs(y)); r=np.clip(rad(t),.3,1.2)*(1+.10*(N(np.stack([np.cos(t)*3,np.sin(t)*3,x*0+seed],-1),2.,3)-.5)*q); return np.cos(t)*q*r*k[0]/2,np.sin(t)*q*r*k[1]/2,(N(np.stack([x,y,x*0],-1),1.6,3)-.5)*.010
    o=sheet(g,g,f,MP,0); mod(o,'SOLIDIFY',thickness=k[2],offset=0); return place(o,c,rot)
R=np.random.default_rng(21); N=Noise(9); L=[]
def mound(w,d,h,sc=1.): return lambda u,v:((u-.5)*w,(v-.5)*d,np.maximum(h*np.exp(-(((u-.5)*3.0)**2+((v-.5)*2.6)**2))*(.45+1.1*N(np.stack([u*w,v*d,u*0],-1),3.2*sc,4))+(N(np.stack([u*w,v*d,u*0+4],-1),22,2)-.5)*.02*h**.3-.022,-.02))
L.append(sheet(90,100,mound(1.60,1.95,.62),MA))
for i,(c,s,r) in enumerate([((-.42,.10,.55),(.07,1.9,.17),(24,8,-14)),((.30,-.12,.92),(.06,2.05,.16),(-31,4,22)),((.05,.35,1.28),(1.5,.065,.16),(10,-14,6)),((-.15,-.45,.42),(1.35,.06,.15),(-14,17,-31)),((.50,.42,.55),(.07,1.35,.15),(38,-6,8)),((-.55,-.30,1.15),(.055,.055,1.75),(12,17,0)),((.62,-.38,.95),(.055,.075,1.7),(-9,-13,20))]): L.append(beam(c,s,euler(*r),i+3))
for i in range(12): L.append(slab(R,(R.uniform(-.62,.62),R.uniform(-.8,.7),R.uniform(.16,.75)),(R.uniform(.22,.62),R.uniform(.2,.5),R.uniform(.010,.016)),euler(R.normal(0,26),R.normal(0,26),R.uniform(0,360)),i+40))
for i in range(34): l=box((0,0,0),(R.uniform(.3,1.1),.032,.007),MC,.001,None,1,cuts=10); warp(l,i,6,.008); L.append(place(l,(R.uniform(-.6,.6),R.uniform(-.8,.8),R.uniform(.12,1.0)),euler(R.normal(0,24),R.normal(0,24),R.uniform(0,360))))
for i in range(3): L.append(tube([(R.uniform(-.6,.6),R.uniform(-.8,.8),R.uniform(.2,1.4)) for _ in range(6)],.005,MC,6,6))
ship('DebrisPile',L,tris=60000,views=((90,15),(60,30),(120,10)),res=400,zoom=1.15)
L=[]; 
def drift(w,d,h,k):      # crushed plaster: low, lumpy, with a broken edge that thins out in tongues, never a smooth dune
    def f(u,v):
        P=np.stack([u*w,v*d,u*0+k*3.1],-1); r=np.hypot((u-.5)*2,(v-.5)*2)+(N(P,5,3)-.5)*.95; e=sst(.95,.25,r); lump=sst(.40,.72,N(P+5,26,2)); fine=N(P+9,70,2)
        return (u-.5)*w,(v-.5)*d,h*e*(.30+.55*N(P+2,9,3))+e**.5*(lump*.0028+(fine-.5)*.0045)-.004-.006*(1-sst(0.,.10,e))
    return f
DC=[]
for k in range(5): a,b=R.uniform(-.42,.42),R.uniform(-.30,.30); w_,d_,h_=R.uniform(.30,.62),R.uniform(.24,.5),R.uniform(.020,.036); DC.append((a,b)); L.append(place(sheet(46,46,drift(w_,d_,h_*.50,k),MA),(a,b,.0),euler(0,0,R.uniform(0,360))))
SP=[]
for i in range(46): s=min(R.exponential(.040)+.012,.15); SP.append(s); L.append(slab(R,(R.normal(0,.36),R.normal(0,.27),.006+s*.10),(s*1.5,s*R.uniform(.8,1.5),R.uniform(.004,.013)),euler(R.normal(0,9),R.normal(0,9),R.uniform(0,360)),i+90))
for i in range(15): 
    q=R.uniform(.10,.46); l=box((0,0,0),(q,R.uniform(.014,.034),.007),MC,.001,None,1,cuts=8); warp(l,i+50,9,.006); L.append(place(l,(R.normal(0,.36),R.normal(0,.27),.012+R.uniform(0,.018)),euler(R.normal(0,5),R.normal(0,5),R.uniform(0,360))))
for i in range(26): s=R.uniform(.008,.028); c=box((0,0,0),(s*1.5,s,s*.8),MC,s*.2,None,1); warp(c,i,30,s*.25); L.append(place(c,(R.normal(0,.4),R.normal(0,.3),s*.35),euler(*R.uniform(0,360,3))))
for i in range(230):      # crumbs, thickest round the larger pieces
    s=R.uniform(.003,.011)*(1+(R.random()<.12)*1.2); c=box((0,0,0),(s*R.uniform(1,1.7),s,s*R.uniform(.5,.9)),MP if R.random()<.72 else MC,0,None,1); v=verts(c); setv(c,v*(1+.35*(np.random.default_rng(i).random(v.shape)-.5))); u=L[5+int(R.integers(0,46))]; q=verts(u).mean(0) if R.random()<.7 else np.array((R.normal(0,.42),R.normal(0,.32),0)); L.append(place(c,(q[0]+R.normal(0,.045),q[1]+R.normal(0,.045),s*.3+.002),euler(*R.uniform(0,360,3))))
def shard(s,seed):      # a sharp plaster chip: uneven polygon with a flat painted side and a broken, slanting edge
    Q=np.random.default_rng(seed); m=int(Q.integers(3,7)); a=np.sort((np.arange(m)+Q.uniform(-.4,.4,m))/m*2*np.pi); rr=s*Q.uniform(.45,1.,m); t=min(.013,s*Q.uniform(.18,.5)); sl=Q.uniform(.70,1.12,m); V=[(np.cos(q)*r_,np.sin(q)*r_*.8,t/2) for q,r_ in zip(a,rr)]+[(np.cos(q)*r_*l_,np.sin(q)*r_*l_*.8,-t/2) for q,r_,l_ in zip(a,rr,sl)]
    return obj('sh',V,[tuple(range(m)),tuple(range(2*m-1,m-1,-1))]+[(i,m+i,m+(i+1)%m,(i+1)%m) for i in range(m)],MP if Q.random()<.86 else MC,False),t
for i in range(420):      # many small chips, few large ones, thickest on and round the powder
    s=min(.005*(1-R.random())**-.62,.045); o,t=shard(s,i+900); c=DC[int(R.integers(0,len(DC)))] if R.random()<.78 else (0,0); q=R.normal(0,.13 if c!=(0,0) else .42,2); tilt=R.normal(0,16,2); L.append(place(o,(c[0]+q[0],c[1]+q[1]*.8,.004+t*.5+s*.16*abs(tilt[0])/16+.008*math.exp(-float(q@q)/.02)),euler(tilt[0],tilt[1],R.uniform(0,360))))
L.append(beam((.12,.10,.05),(.62,.055,.075),euler(3,4,28),77,30))
ship('DebrisScatter',L,tris=34000,views=((60,30),(150,25),(90,75)),res=400,zoom=1.2); done('Debris')
