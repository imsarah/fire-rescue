"""Stage 7: builds every game sound from CC0 recordings (tools/audio/source, listed in CREDITS.md) plus a few sounds synthesised here.
Run:  python build_sounds.py <outdir>      needs numpy + scipy
Rules: 48 kHz mono 16 bit; one-shots start and end at zero; loops are cross-faded over their own seam; peaks leave room for several sounds at once."""
import sys,os,wave
import numpy as np
from scipy.signal import butter,sosfiltfilt,sosfilt,fftconvolve,resample_poly
from scipy.ndimage import maximum_filter1d,uniform_filter1d
SR=48000; H=os.path.dirname(os.path.abspath(__file__)); OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True); R=np.random.default_rng(7)
def src(n,a=0.,b=None):
    w=wave.open(os.path.join(H,'source',n+'.wav')); x=np.frombuffer(w.readframes(w.getnframes()),'<i2')/32768.; return x[int(a*SR):None if b is None else int(b*SR)].copy()
def bp(x,lo=None,hi=None,o=2):
    if lo: x=sosfiltfilt(butter(o,lo,'high',fs=SR,output='sos'),x)
    if hi: x=sosfiltfilt(butter(o,hi,'low',fs=SR,output='sos'),x)
    return x
def res(x,f,q,g): return x+g*sosfilt(butter(1,[f*(1-.5/q),f*(1+.5/q)],'band',fs=SR,output='sos'),x)  # a resonance on top
def fade(x,a=.002,z=.03):
    x=x.copy(); a=max(1,int(a*SR)); z=min(len(x)//2,int(z*SR)); x[:a]*=np.linspace(0,1,a); x[-z:]*=.5+.5*np.cos(np.linspace(0,np.pi,z)); return x
def pitch(x,r):
    """r<1 = lower and longer"""
    return resample_poly(x,100,int(round(100*r)))
def nrm(x): return x/np.abs(x).max()
def rms(x): return np.sqrt((x**2).mean())
def env(x,s): return np.sqrt(np.maximum(uniform_filter1d(x**2,int(s*SR)),1e-14))
def limit(x,t,s=.004):
    """smooth look-ahead limiter: peaks above t are turned down, not cut off"""
    g=np.minimum(1,t/np.maximum(maximum_filter1d(np.abs(x),int(2*s*SR)),1e-9)); return x*uniform_filter1d(g,int(s*SR))
def soft(x,d): return np.tanh(x*d)/np.tanh(d)  # x must be within -1..1
def room(x,sec,wet,hi=1800):
    n=int(sec*SR); ir=bp(R.normal(size=n),120,hi)*np.exp(-np.arange(n)/SR/(sec/5)); ir[:int(.006*SR)]=0; ir/=np.sqrt((ir**2).sum()); return np.r_[x,np.zeros(n-1)]+wet*fftconvolve(x,ir)
def put(b,x,t,g=1.): i=int(t*SR); k=min(len(x),len(b)-i); b[i:i+k]+=g*x[:k]
buf=lambda s:np.zeros(int(s*SR))
def loop(x,L,f):
    """length L seconds, with the f seconds after it faded over the start (equal power)"""
    n,k=int(L*SR),int(f*SR); y=x[:n].copy(); t=np.linspace(0,np.pi/2,k); y[:k]=y[:k]*np.sin(t)+x[n:n+k]*np.cos(t); return y
def write(n,x,peak,lp=False):
    x=np.asarray(x,float); x=x if lp else fade(x); x=x*peak/np.abs(x).max()
    w=wave.open(os.path.join(OUT,n+'.wav'),'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.round(x*32767).astype('<i2').tobytes()); w.close()

# knocking: a real hand on a light door, moved behind a second door (dull, a little of the room around it). Tired and uneven
K=[src('knock',t-.02,t+.30) for t in (.15,.89,1.52,2.17,2.85,3.84)]
def knock(plan):
    b=buf(1.7)
    for i,t,g in plan: put(b,fade(K[i],.002,.08)/np.abs(K[i]).max(),t,g)
    b=res(bp(b,55,620),135,2.5,1.1); return soft(nrm(room(b,.45,.35,500)),1.5)
write('S_FR_Knock',knock([(0,.02,.85),(1,.36,1.),(2,.72,.8)]),.44)
write('S_FR_Knock2',knock([(5,.02,1.),(3,.29,.8),(4,.57,.95),(0,.88,.6)]),.44)
write('S_FR_Knock3',knock([(2,.02,.7),(4,.55,.5)]),.34)

# breathing in a mask: four real breaths. In = thin, through the regulator; out = low and boxed in. Between breaths it is silent, so the seam is silence
x=bp(src('breath'),90,7000); e=env(x,.05); pk=np.percentile(e,97); x=x*np.clip((e/(pk*.16))**2-.12,0,1)
on=np.r_[False,env(x,.12)>pk*.10,False].astype(int); d=np.diff(on); S=[(a,z) for a,z in zip(np.flatnonzero(d==1),np.flatnonzero(d==-1)-1) if z-a>.35*SR]
BR=S; b=np.zeros(len(x)); m=int(.05*SR)
for i,(a,z) in enumerate(S):
    a,z=max(0,a-m),min(len(x),z+m); s=fade(x[a:z],.03,.06); ev=env(s,.06); ev/=ev.max()
    if i%2==0:  # in
        s=res(res(bp(s,320,3600),720,3,.9),1900,4,.6); s=.8*s/rms(s)+.42*(lambda q:q/rms(q))(bp(R.normal(size=len(s)),1700,5200))*ev**1.3
        v=bp(R.normal(size=int(.02*SR)),500,2500)*np.exp(-np.arange(int(.02*SR))/SR/.004); s=.75*s/np.abs(s).max(); put(s,fade(v/np.abs(v).max(),.001,.004),.03,.10)
    else: s=res(res(bp(s,130,1250),270,2.5,1.3),640,3,.8); s=s/np.abs(s).max()
    b[a:z]+=fade(s,.03,.06)
first=max(0,S[0][0]-int(.12*SR)); last=S[8][0]-int(.12*SR) if len(S)>8 else S[7][1]+int(.7*SR); br=limit(nrm(b[first:last]),.7); write('S_FR_Breath',br,.23,True)

# fire: steady roar of burning fuel + draught of a wood boiler for the weight + real crackles. 24 s
bz=src('blaze',14.5,28.4); f=int(1.5*SR); t=np.linspace(0,np.pi/2,f); n=len(bz); body=np.zeros(2*n-f); body[:n]+=np.r_[bz[:-f],bz[-f:]*np.cos(t)]; body[n-f:]+=np.r_[bz[:f]*np.sin(t),bz[f:]]
bo=src('boiler'); bo=np.r_[bo[:-f],bo[-f:]*np.cos(t)+bo[:f]*np.sin(t),bo[f:]]; L=int(25.6*SR); unit=lambda q:q/rms(q)
cr=bp(src('crackle'),700,9500)[:L]; cr=cr*np.clip((env(cr,.006)/np.percentile(env(cr,.006),90))-.25,0,1)
roar=.75*unit(bp(body,60,900))[:L]+.62*unit(bp(bo,38,190))[:L]; roar=roar/env(roar,.5)**.5; roar=unit(roar); cr=limit(cr/np.percentile(np.abs(cr),99.8),1.)
write('S_FR_Rumble',loop(limit(roar*.30+cr*.62,1.05),24.,1.5),.29,True)

# axe: three real chops, each with the slab's thud under it; the later ones split more wood
A=[src('axe',t-.012,t+.5) for t in (2.41,9.07,17.61)]; w=lambda n:nrm(src('wood_'+n))
def chop(a,parts,dur):
    b=buf(dur); put(b,nrm(a),0,1.); put(b,nrm(bp(pitch(w('hit_02'),.72),45,420)),.004,.75)
    for n,t,g,r in parts: put(b,nrm(pitch(w(n),r)),t,g)
    return soft(nrm(room(bp(b,45,9000),.4,.16,2600)),2.2)
write('S_FR_AxeHit',chop(A[0],[('breaking_01',.03,.16,.8)],.8),.60)
write('S_FR_AxeHit2',chop(A[1],[('breaking_03',.02,.42,.75),('falling_02',.28,.14,.8)],1.0),.62)
write('S_FR_AxeHit3',chop(A[2],[('breaking_04',.01,.55,.7),('breaking_03',.09,.35,.65)],1.0),.62)
# the door gives way: groan, tearing wood, slab down, pieces settling
b=buf(2.6); put(b,nrm(pitch(src('floor_a',.99,1.8),.55)),0,.30); put(b,nrm(bp(pitch(w('hit_01'),.45),35,300)),.05,1.)
for n,t,g,r in (('breaking_04',.02,.8,.6),('breaking_03',.10,.9,.55),('breaking_01',.22,.35,.7),('breaking_03',.31,.55,.75),('falling_01',.42,.55,.6),('hit_02',.55,.75,.6),('falling_02',.72,.40,.7),('hit_01',.83,.40,.8),('falling_01',1.05,.24,.85),('hit_02',1.24,.18,1.),('falling_02',1.42,.13,.95)): put(b,nrm(pitch(w(n),r)),t,g)
write('S_FR_DoorBreak',soft(nrm(room(bp(b,38,9000),.6,.22,2400)),2.0),.64)

# flare: real fuel catching, slowed down for size. The warning is air being drawn in: the same ignition backwards under a rising roar; exactly 2.2 s, loudest at the end
ig=src('ignite',0,1.25); i2=src('blaze',.0,1.2)
b=buf(2.8); put(b,fade(nrm(bp(pitch(ig,.62),38,3500)),.01,.5),0,1.); put(b,fade(nrm(bp(pitch(i2,.80),50,5000)),.01,.5),.03,.6); tl=unit(bp(body[:int(2.7*SR)],60,1400)); put(b,tl*np.exp(-np.arange(len(tl))/SR/.75)*np.minimum(1,np.arange(len(tl))/SR/.15),.1,.16)
write('S_FR_Flare',soft(nrm(fade(b,.01,.6)),1.8),.55)
n=int(2.2*SR); k=np.linspace(0,1,n); r1,r2=unit(bp(body[:n],70,420)),unit(bp(body[n:2*n],300,2400)); rv=nrm(bp(pitch(ig,.70),60,2600))[::-1]; b=.20*r1*k**1.3+.13*r2*k**2.6; j=min(len(rv),n); b[n-j:]+=.62*rv[-j:]*np.linspace(0,1,j)**.7
write('S_FR_FlareWarn',limit(b,.8)*np.minimum(1,(1-k)/.04),.42)

# hinge, axe through the air, mask going on
c=nrm(bp(pitch(src('creak',.1,1.95),.86),120,4200)); write('S_FR_Creak',fade(limit(c/env(c,.12)**.6,3*rms(c/env(c,.12)**.6)),.02,.25),.24)
write('S_FR_Swing',fade(bp(src('whoosh',.04,.5),260,5000,1),.03,.08),.25)
b=buf(1.25); c=bp(src('coat',1.36,2.0),200,6500); put(b,fade(nrm(c),.03,.15),.0,.45); s=x[S[2][0]:S[2][1]]; s=res(bp(s,320,3600),720,3,.9); s=s/np.abs(s).max()
v=bp(R.normal(size=int(.06*SR)),250,1800)*np.exp(-np.arange(int(.06*SR))/SR/.010); put(b,fade(nrm(v),.001,.01),.44,.75); put(b,fade(s,.02,.06),.50,.8); write('S_FR_Mask',b,.38)

# boots on worn vinyl: single real steps, more weight, less slap. Two of the takes also carry the coat
P=[2.04,4.89,5.76,8.65,11.45,12.24,14.17,15.08]
for i,t0 in enumerate(P[:6]):
    s=src('steps',t0-.01,t0+.42); s=nrm(bp(s,45,3800)); b=buf(.5); put(b,fade(s,.004,.12),0,1.); put(b,nrm(bp(pitch(w('hit_01'),.42+.02*i),35,170)),max(0,np.argmax(env(s,.01))/SR-.01),.50); put(b,fade(nrm(bp(src('coat',[.24,3.51,4.54][i%3],[.6,3.72,4.85][i%3]),900,7000)),.05,.1),.10,.07)
    write('S_FR_Step%d'%(i+1),soft(nrm(b),1.4),.22)

# the survivor coughs into wet cloth
for i,(a,z) in enumerate(((.55,1.65),(2.5,3.62),(4.42,5.6))): write('S_FR_Cough%d'%(i+1),room(fade(res(bp(src('cough',a,z),150,1500),420,2.5,.7),.01,.08),.35,.10,1200),.42)
# the building: floorboards slowed down until they are beams
for i,(n,a,z,r) in enumerate((('floor_a',0,.95,.42),('floor_c',1.6,2.4,.45),('floor_b',.2,1.0,.30),('floor_c',7.35,8.7,.50))): write('S_FR_Beam%d'%(i+1),room(fade(bp(pitch(src(n,a,z),r),70,1900),.03,.3),.7,.35,1200),.30)

# made here: the mask's electronics and the two endings
def tone(f,s,h=(1.,)): t=np.arange(int(s*SR))/SR; return sum(a*np.sin(2*np.pi*f*(i+1)*t) for i,a in enumerate(h))*np.sin(np.pi*np.linspace(0,1,len(t)))**.35
b=buf(.2); put(b,tone(1500,.07),.005); put(b,tone(2100,.07),.09); write('S_FR_ThermalOn',b,.16)
b=buf(.2); put(b,tone(2100,.06),.005,.8); put(b,tone(1400,.08),.085,.8); write('S_FR_ThermalOff',b,.13)
b=buf(.62)  # low air: a small bell hammer buzzing against the mask, twice
for t0 in (.0,.30):
    q=tone(1240,.22,(1.,.0,.35,.12)); q*=.55+.45*np.sign(np.sin(2*np.pi*27*np.arange(len(q))/SR)); put(b,bp(q,300,5200),t0)
write('S_FR_LowAir',b,.17)
b=buf(3.2); put(b,fade(nrm(c),.03,.15),.0,.30); a=bp(R.normal(size=int(.9*SR)),900,5200)*np.exp(-np.arange(int(.9*SR))/SR/.18); put(b,fade(nrm(a),.004,.2),.30,.34); a=bp(R.normal(size=int(2.7*SR)),90,520); a=nrm(a)*np.sin(np.pi*np.linspace(0,1,len(a)))**1.2; put(b,a,.4,.32); write('S_FR_Win',b,.28)  # mask off: strap, last hiss, open night air
b=buf(2.6); s=x[S[1][0]:S[1][1]]; put(b,fade(nrm(res(bp(pitch(s,.75),120,900),270,2.5,1.3)),.03,.3),.0,.55); put(b,nrm(bp(pitch(w('hit_02'),.35),30,200)),1.25,.9); put(b,fade(nrm(c),.02,.2),1.30,.22); write('S_FR_Fail',b,.42)  # last breath out, then down
print('breaths found',[(round(a/SR,2),round(z/SR,2)) for a,z in BR],'files',len(os.listdir(OUT)))
