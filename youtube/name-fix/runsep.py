import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import sys,numpy as np,soundfile as sf
from sep import model,sep,D
from spots import P,F
m=sys.argv[1]; M=model(m,2); vi={'UVR-MDX-NET-Inst_HQ_5':1,'UVR_MDXNET_KARA_2':1,'UVR-MDX-NET-Voc_FT':0}[m]
for n,(f,a,b,t) in enumerate(P):
    s=max(0,a-3.5); x,_=sf.read(D+'au/'+F[f]+'.wav',start=int(s*48000),stop=int((b+3.5)*48000)); S=sep(M,x); v=S[vi]; v=np.pad(v,((0,len(x)-len(v)),(0,0))); np.save(D+'w/seg/%s_%02d.npy'%(m,n),np.float32(v)); print(m[-6:],n,flush=True)
