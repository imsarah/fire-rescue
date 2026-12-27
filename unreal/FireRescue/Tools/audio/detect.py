"""detect.py <builtdir> <recording>... : finds which built sounds are really in a recording of the game (normalised cross-correlation).
Sounds the game plays at a random pitch (steps, beams) are searched at several speeds."""
import sys,os,wave,numpy as np
from scipy.signal import fftconvolve,resample_poly,butter,sosfiltfilt
def rd(f): w=wave.open(f); x=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,w.getnchannels()).mean(1)/32768; return resample_poly(x,1,4) if w.getframerate()==48000 else None
D=sys.argv[1]; sos=butter(2,60,'high',fs=12000,output='sos')
T={f[5:-4]:rd(D+'/'+f) for f in sorted(os.listdir(D)) if 'Rumble' not in f and 'Breath' not in f}
for f in sys.argv[2:]:
    x=sosfiltfilt(sos,rd(f)); cs=np.r_[0,np.cumsum(x**2)]; out=[]
    for n,t in T.items():
        best=(0,0); sp=[1.] if not n.startswith(('Step','Beam')) else (np.linspace(.93,1.06,40) if n[0]=='S' else np.linspace(.85,1.1,60))
        for s in sp:
            q=t if s==1. else np.interp(np.arange(0,len(t)-1,s),np.arange(len(t)),t); q=sosfiltfilt(sos,q); k=min(len(q),int(1.2*12000)); q=q[:k]
            if len(x)<=k: continue
            c=np.abs(fftconvolve(x,q[::-1],'valid'))/np.sqrt((q**2).sum()*np.maximum(cs[k:]-cs[:-k],1e-7)); i=int(c.argmax())
            if c[i]>best[0]: best=(c[i],i/12000)
        out.append((best[0],n,best[1]))
    print(os.path.basename(f),' '.join('%s@%.1fs=%.2f'%(n,a,c) for c,n,a in sorted(out,reverse=True) if c>.25),'| noise level of the rest: %.2f'%max([c for c,_,_ in out if c<=.25] or [0]))
