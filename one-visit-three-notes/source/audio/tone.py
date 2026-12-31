import sys,numpy as np,soundfile as sf,subprocess as sp
from scipy.signal import welch
def L(f):
    r=np.frombuffer(sp.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','2','-ar','48000','-'],capture_output=True).stdout,np.float32).reshape(-1,2); return r
B=[(30,60),(60,120),(120,250),(250,500),(500,1000),(1000,2000),(2000,4000),(4000,8000),(8000,16000)]
for f in sys.argv[1:]:
    x=L(f); F,P=welch(x.mean(1),48000,nperseg=8192); t=P.sum(); m=x.mean(1); s=(x[:,0]-x[:,1])/2; print(f.split('/')[-1].ljust(34),' '.join('%5.1f'%(10*np.log10(P[(F>=a)&(F<b)].sum()/t)) for a,b in B),'| width %.1f dB'%(10*np.log10((s**2).mean()/(m**2).mean())),'corr %.2f'%np.corrcoef(x.T)[0,1])
st=np.load('stems.npz')
for a,b,n in ((5,17,'visit'),(26,34,'doctor 1'),(34,46,'doctor 2'),(46,54,'doctor 3'),(54,64,'templates'),(64,68,'you'),(68,73,'sign'),(73,82,'end')): print(n.ljust(10),' '.join('%s %5.1f'%(k,20*np.log10(np.sqrt((st[k][int(a*.6*48000):int(b*.6*48000)]**2).mean())+1e-9)) for k in st.files))
