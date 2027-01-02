# puts every spoken word on the 120 bpm grid and tells the picture where the words fall
import json,os,sys,numpy as np,soundfile as sf
import vo; from vo import say,trim,hear; from scipy.signal import resample_poly
O=vo.O; B=.5
def rd(n): return sf.read(O+n+'.wav')[0]
def rec(n,t,sp,v='af_heart'):
    if not os.path.exists(O+n+'.wav'): a,_=say(t,'ˈænˌoʊt',sp,v); a=resample_poly(trim(a),2,1); sf.write(O+n+'.wav',a.astype(np.float32),48000)
    return rd(n)
rec('v6b',"One tap copies the note, and opens the next patient.",1.16); rec('v7b',"Copy and Next keeps it going.",1.05)
def words(n):
    a=rd(n); t,_=hear(a[::2]); return [float(x.split('@')[1]) for x in _.split()],_
# "Next," and "please." are cut apart at the comma so each can land on its own beat
def split(n):
    a=rd(n); w=960; e=np.array([np.sqrt((a[i:i+w]**2).mean()) for i in range(0,len(a)-w,240)]); lo,hi=int(len(e)*.22),int(len(e)*.62); k=lo+int(np.argmin(e[lo:hi])); c=k*240+w//2
    f=240; x,y=a[:c].copy(),a[c:].copy(); x[-f:]*=np.linspace(1,0,f); y[:f]*=np.linspace(0,1,f); on=np.flatnonzero(np.abs(y)>.02)[0]; y=y[max(0,on-480):]; sf.write(O+n+'_a.wav',x.astype(np.float32),48000); sf.write(O+n+'_b.wav',y.astype(np.float32),48000); return round(c/48000,3),round(len(x)/48000,3),round(len(y)/48000,3),float(e[k])
for n in ('nx_af_kore','nx2_af_kore','nx2_af_bella','nx2_am_puck','nx2_bm_george','nx2_am_fenrir','nx_bf_isabella'): print(n,split(n))
for n in ('v1','v2','v3','v4','v5','v6b','v7b','hb_af_kore','an_af_bella','e1','e2'): a=rd(n); print(n,round(len(a)/48000,3),'beats',round(len(a)/24000,2),words(n)[1])
