# the mix as a phone speaker plays it: mono, nothing under 350 Hz. Are the words still there, and the silence, and no clicks or clipping?
import soundfile as sf,numpy as np,vo,subprocess as sp
from scipy.signal import butter,sosfilt
a,sr=sf.read('next.wav'); m=sosfilt(butter(4,[350/(sr/2),7000/(sr/2)],'band',output='sos'),a.mean(1)); m=m/np.abs(m).max()*.8; B=.5
for x,y in ((1.8,8.2),(24.5,34.2),(34,40),(40,46),(49,53.5),(56,61)): print('%4.1f-%4.1f'%(x,y),vo.hear(m[int(x*B*sr):int(y*B*sr):2])[0])
db=lambda x,y:20*np.log10(np.sqrt((a[int(x*B*sr):int(y*B*sr)]**2).mean())+1e-9); print('level before the silence %.1f, in it %.1f, the drop: before the tap %.1f, after %.1f'%(db(23,24),db(24.25,24.45),db(39.86,39.98),db(40,41)))
print(sp.run("ffmpeg -hide_banner -nostats -i next.wav -af ebur128=peak=true -f null - 2>&1 | tail -12 | grep -E 'I:|LRA:|Peak:' | grep -v Parsed",shell=True,capture_output=True,text=True).stdout); print('longest run of full-scale samples',int((np.abs(a)>.99).sum()),'| dc %.5f'%a.mean(),'| corr L/R %.2f'%np.corrcoef(a.T)[0,1],'| last 5 ms peak %.4f'%np.abs(a[-240:]).max(),'| seconds %.3f'%(len(a)/sr))
