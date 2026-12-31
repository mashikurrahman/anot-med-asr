import sys,re,json,numpy as np,soundfile as sf
import gen; from gen import para,whisper,T
from pron import say
T['name3']=T['name2']; T['bname']=T['name1']
SP={'meet':.92,'bmeet':1.,'name1':.9,'name2':.9,'name3':.93,'bname':1.,'with':.98,'summ':.99,'enc':.98,'upd':.92,'mac':.985,'prt':.92,'drf':.97}
def part(a,pre,post):
    e=gen.env(a); on=np.flatnonzero(e>-30); lo=on[0]; hi=len(a)-1; g=[(on[i],on[i+1]) for i in np.flatnonzero(np.diff(on)>1400)]
    if pre: lo=max([q for q in g if q[0]>1.2*24000 and q[0]<1.9/.9*24000],key=lambda q:q[1]-q[0])[1]
    if post: c=[q for q in g if q[0]-lo>12000*1.0]; hi=max(c[:2],key=lambda q:q[1]-q[0])[1]-600
    else:
        while e[hi]<-55 and hi>lo: hi-=1
    return a[max(0,lo-240):hi]
def body(q):  # audible length
    e=gen.env(q); on=np.flatnonzero(e>-45); return (on[-1]-on[0])/24000
if __name__=='__main__':
    for key in sys.argv[1:]:
        pre,t,post=T[key]; s0=SP[key]; a,_=say(pre+t+post,"ˈænɑt",s0); L=body(part(a,pre,post)); res=[]; seen=set()
        for ipa in ("ˈænˌoʊt","ˈænoʊt","ˈænˌoʊtt","ˈænOt"):
            for m in (.97,1.,1.03,1.06,1.1):
                a,_=say(pre+t+post,ipa,s0*m); q=part(a,pre,post); d=body(q)
                if (ipa,round(d,3)) in seen: continue
                seen.add((ipa,round(d,3))); x,w=para(q),whisper(q)
                ok=sum(bool(re.search(r"\b(an+ ?(n?ote?|oat)|a note)\b",z,re.I)) for z in(x,w)); f='take/%s_%d_%.2f.wav'%(key,("ˈænˌoʊt","ˈænoʊt","ˈænˌoʊtt","ˈænOt").index(ipa),m); sf.write(f,q,24000); res.append((ok,round(d-L,3),f,x,w))
        res.sort(key=lambda z:(-z[0],abs(z[1]-.01))); print('==',key,'old length %.3f'%L); [print('  ',*z) for z in res[:5]]; sys.stdout.flush()
