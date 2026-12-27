"""Placeholder sounds, synthesised here (our own work, no third-party audio). REPLACED in stage 7 by build_sounds.py; kept for reference.
Needs numpy. Run:  python make_sounds.py <outdir>   or   blender -b --factory-startup --python make_sounds.py -- <outdir>
Rules that keep them glitch-free: 48 kHz (the mixer's rate), every one-shot starts and ends at exactly zero,
loops are periodic by construction, no single-sample onsets, and peaks leave room for several sounds at once."""
import sys, os, wave
import numpy as np
SR=48000; R=np.random.default_rng(7); OUT=sys.argv[-1]; os.makedirs(OUT,exist_ok=True)
def shaped(sec,lo,hi,slope=0.):
    """Noise limited to lo..hi Hz with soft edges. Built in the frequency domain, so its end meets its start."""
    n=int(sec*SR); f=np.fft.rfftfreq(n,1/SR); f1=np.maximum(f,1.)
    a=1/(1+(lo/f1)**4)/(1+(f1/hi)**4)*(f1/100.)**slope; a[0]=0
    x=np.fft.irfft(a*np.exp(2j*np.pi*R.random(len(f))),n); return x/np.abs(x).max()
def env(n,att,dec):
    """Smooth attack (seconds), exponential decay (time constant, seconds)."""
    t=np.arange(n)/SR; return np.where(t<att,.5-.5*np.cos(np.pi*np.minimum(t/att,1)),np.exp(-(np.maximum(t-att,0))/dec))
def bell(n,peak=.5,p=1.5):
    t=np.linspace(0,1,n); w=np.where(t<peak,t/peak*.5,.5+(t-peak)/(1-peak)*.5); return np.sin(np.pi*w)**p
def thud(f,dec,sec,att=.0015):
    n=int(sec*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*np.cumsum(f*(1+.5*np.exp(-t*60)))/SR)*env(n,att,dec)
def add(b,x,t,g=1.,wrap=False):
    i=int(t*SR)
    if wrap: np.add.at(b,(i+np.arange(len(x)))%len(b),x*g)
    else: k=min(len(x),len(b)-i); b[i:i+k]+=x[:k]*g
def snap(lo,hi,dec,att=.0012): n=int(max(.03,dec*7)*SR); return shaped(max(.03,dec*7),lo,hi)[:n]*env(n,att,dec)
def write(n,x,peak,loop=False):
    x=np.asarray(x,float); x=x-x.mean() if loop else x
    if not loop: a=int(.0008*SR); z=int(min(.05,len(x)/SR*.25)*SR); x[:a]*=np.linspace(0,1,a); x[-z:]*=.5+.5*np.cos(np.linspace(0,np.pi,z))
    x=x*peak/np.abs(x).max(); w=wave.open(os.path.join(OUT,n+'.wav'),'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.round(x*32767).astype('<i2').tobytes()); w.close()
buf=lambda s:np.zeros(int(s*SR))
# three dull knocks on wood, heard through a door
b=buf(1.6)
for t,g in ((.03,.8),(.37,1),(.69,.85)): add(b,thud(92,.05,.4,.003),t,g); add(b,snap(90,420,.022,.002),t,.7*g)
write('S_FR_Knock',b,.60)
# mask breathing: in through the regulator, a soft valve, out lower and longer. Silent at both ends of the loop
b=buf(4.0)
add(b,shaped(1.25,500,2600,-.25)*bell(int(1.25*SR),.45),.15,.55); add(b,thud(190,.014,.12,.004),1.45,.12); add(b,shaped(1.6,180,900,-.3)*bell(int(1.6*SR),.3),1.75,.8); add(b,thud(150,.014,.12,.004),3.42,.10)
write('S_FR_Breath',b,.30)
# fire: low roar with slow swells and soft-edged crackles; periodic, so there is no seam
L=12.; n=int(L*SR); t=np.arange(n)/SR; sw=1+.22*np.sin(2*np.pi*3*t/L+1)+.15*np.sin(2*np.pi*7*t/L)+.10*np.sin(2*np.pi*17*t/L+2)
x=shaped(L,45,170,-.4)*sw+.22*shaped(L,200,1100,-.5)*sw**2
for _ in range(110): add(x,snap(R.uniform(500,1200),R.uniform(2200,5200),R.uniform(.004,.012)),R.uniform(0,L),.05+.38*R.random()**3,wrap=True)
write('S_FR_Rumble',x,.38,loop=True)
b=buf(.9); add(b,thud(140,.05,.5),0,1); add(b,snap(150,2400,.03),0,.8)
for t in (.05,.09,.16,.27): add(b,snap(900,5000,.009),t,.28)
write('S_FR_AxeHit',b,.60)
b=buf(2.1); add(b,thud(70,.16,1.2,.003),0,1.2)
for _ in range(26): add(b,snap(450,4200,R.uniform(.008,.022)),R.random()**1.7*1.4,R.uniform(.15,.55))
write('S_FR_DoorBreak',b,.62)
# warning swell: exactly 2.2 s, so a shorter warning can start part-way in and still peak as the flare lands
n=int(2.2*SR); k=np.linspace(0,1,n); write('S_FR_FlareWarn',shaped(2.2,120,850,-.2)*k**1.6*np.minimum(1,(1-k)/.05),.40)
n=int(2.6*SR); e=env(n,.045,.5); write('S_FR_Flare',(shaped(2.6,40,240,-.3)+.4*shaped(2.6,200,1500,-.3))*e,.62)
# hinge: a slow stick-slip groan, band-limited (no aliasing sawtooth)
n=int(1.0*SR); t=np.arange(n)/SR; f=150+60*np.sin(t*5)+18*shaped(1.0,2,14); ph=2*np.pi*np.cumsum(f)/SR; x=sum(np.sin(h*ph)/h**1.3 for h in range(1,9))*(.6+.4*shaped(1.0,8,40)); write('S_FR_Creak',x*bell(n,.35,1.),.28)
n=int(.42*SR); write('S_FR_Swing',shaped(.42,250,1500,-.2)*bell(n,.55,2.),.25)
b=buf(1.1); add(b,shaped(.55,700,3000,-.3)*bell(int(.55*SR),.6),.02,.7); add(b,thud(230,.02,.15,.003),.56,.6); add(b,shaped(.45,250,1000,-.3)*bell(int(.45*SR),.3),.62,.6); write('S_FR_Mask',b,.38)
n=int(.075*SR); b=buf(.2)
for t0,f in ((.005,1500),(.09,2100)): add(b,np.sin(2*np.pi*f*np.arange(n)/SR)*bell(n,.25,2.),t0)
write('S_FR_ThermalOn',b,.16)
