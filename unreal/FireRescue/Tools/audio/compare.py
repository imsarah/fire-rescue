"""compare.py <dir>... : level table (peak, loudest 100 ms, duration, end samples, loop seam)"""
import sys,os,wave,numpy as np
for d in sys.argv[1:]:
    print(d)
    for f in sorted(os.listdir(d)):
        w=wave.open(d+'/'+f); x=np.frombuffer(w.readframes(w.getnframes()),'<i2')/32768; h=4800; q=np.array([x[i:i+h].std() for i in range(0,max(1,len(x)-h),h//4)]); db=lambda v:20*np.log10(v+1e-9)
        lp=f in('S_FR_Rumble.wav','S_FR_Breath.wav'); st=np.abs(np.diff(x)); X=np.abs(np.fft.rfft(x))**2; fr=np.fft.rfftfreq(len(x),1/48000)
        print('%-20s %5.2fs %dHz/%d peak %.2f loud100ms %5.1f dB rms %5.1f dB centroid %5.0f ends %.4f %.4f %s'%(f[5:-4],len(x)/48000,w.getframerate(),w.getnchannels(),abs(x).max(),db(q.max()),db(x.std()),(X*fr).sum()/X.sum(),x[0],x[-1],'seam step %.4f vs typical max %.4f'%(abs(x[0]-x[-1]),np.percentile(st,99.9)) if lp else ''))
