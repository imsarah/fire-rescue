"""check_wav.py <wav>... : level, clipping, sudden jumps and drop-outs in recorded game audio"""
import sys,wave,numpy as np
for f in sys.argv[1:]:
    w=wave.open(f); n=w.getnchannels(); sr=w.getframerate(); assert w.getsampwidth()==2
    x=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,n)/32768.; m=np.abs(x).max(1)
    pk=m.max(); fs=int((m>=.999).sum()); h=sr//100
    fr=x[:len(x)//h*h].reshape(-1,h,n); rms=np.sqrt((fr**2).mean((1,2)))
    d=np.abs(np.diff(x,axis=0)).max(1); k=sr//200
    # a click: a sample step far larger than the typical step in the 5 ms around it
    loc=np.sqrt(np.convolve(d**2,np.ones(2*k+1)/(2*k+1),'same')); c=np.where((d>.04)&(d>9*loc))[0]
    ev=[c[0]] if len(c) else []
    for i in c:
        if i-ev[-1]>sr//50: ev.append(i)
    nz=np.where(m>1e-5)[0]; body=m[nz[0]:nz[-1]+1] if len(nz) else m; z=body<1e-5; run=best=0
    for v in z: run=run+1 if v else 0; best=max(best,run)
    print('%s %.1fs %dHz peak %.3f (%.1f dBFS) full-scale samples %d rms %.3f max step %.3f clicks %d %s longest digital gap %.0f ms'%(f.split('/')[-1],len(x)/sr,sr,pk,20*np.log10(pk+1e-9),fs,rms.mean(),d.max(),len(ev),['%.2fs'%(i/sr) for i in ev[:8]],best/sr*1000))
