# do the sounds land on the picture? compare audio onsets with the beat grid, and check the track itself
import numpy as np
from scipy.io import wavfile
r,x=wavfile.read('dot.wav'); x=x.astype(float)/2**31; m=x.mean(1); B=35/60; h=48; e=np.sqrt(np.convolve(m**2,np.ones(240)/240,'same')[::h]+1e-12); d=np.maximum(0,np.diff(20*np.log10(e),prepend=-120))
off=[]
for b in list(range(8,30))+list(range(40,63)):
    c=int(b*B*1000); w=d[c-40:c+60]; k=np.argmax(np.convolve(w,np.ones(6),'same')); off.append((b,k-40))
print('onset offset per beat, ms:',' '.join('%d:%+d'%o for o in off)); o=np.array([v for _,v in off]); print('median %+.0f ms, worst %+d'%(np.median(o),o[np.argmax(abs(o))]))
print('clipped samples',int((abs(x)>=.999).sum()),'| mono sum loss %.1f dB'%(10*np.log10((m**2).mean()/((x**2).mean()))),'| end level %.0f dB'%(20*np.log10(abs(x[-480:]).max()+1e-9)),'| nan',int(np.isnan(x).sum()))
g=[(b,20*np.log10(np.sqrt((m[int(b*B*r):int((b+1)*B*r)]**2).mean())+1e-9)) for b in range(68)]; print('level per beat:',' '.join('%d:%.0f'%v for v in g))
