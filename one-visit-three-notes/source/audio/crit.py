import subprocess as sp,numpy as np,soundfile as sf
w,h=320,180; raw=np.frombuffer(sp.run(['ffmpeg','-v','error','-i','film/pw.mkv','-vf',f'scale={w}:{h}:flags=area,format=gray','-f','rawvideo','-'],capture_output=True).stdout,np.uint8).reshape(-1,h,w).astype(np.int16); n=len(raw); print('frames',n)
d=np.abs(np.diff(raw,axis=0)); mv=(d>12).mean((1,2))*100; z=d.max((1,2))<=3
runs=[]; i=0
while i<len(z):
    if z[i]:
        j=i
        while j<len(z) and z[j]: j+=1
        if j-i>=24: runs.append((round(i/36,1),round((j-i)/60,2)))
        i=j
    else: i+=1
print('still stretches (beat, seconds):',runs)
b=raw.mean((1,2)); cut=np.where(np.abs(np.diff(b))>30)[0]+1; print('big flips at beats',[round(c/36,2) for c in cut])
lo=[(k,mv[k*36:(k+1)*36].mean()) for k in range(n//36)]; print('motion per beat (% of picture changing per frame):'); print(' '.join('%d:%.1f'%x for x in lo))
a,sr=sf.read('three.wav'); m=a.mean(1); hop=sr//120; e=np.array([np.sqrt((m[i*hop:i*hop+hop*2]**2).mean()) for i in range(len(m)//hop-2)]); L=20*np.log10(e+1e-6)
import pyloudnorm as p; mt=p.Meter(sr,block_size=.4)
print('loudness per 2 beats:',' '.join('%d:%.0f'%(k,mt.integrated_loudness(a[int(k*.6*sr):int((k+2)*.6*sr)])) for k in range(0,80,2)))
