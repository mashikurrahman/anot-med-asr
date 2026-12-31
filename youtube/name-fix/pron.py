# audition the corrected name in the Kokoro voice
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
import asr
D='/tmp/claude-0/s/051638110813/scratchpad/kok/dl/'; k=Kokoro(D+'kokoro-v1.0.onnx',D+'voices-v1.0.bin'); X=k.tokenizer.phonemize('Xanot','en-us').strip()
def say(t,ipa,sp=1.0,v='af_heart'):
    ph=k.tokenizer.phonemize(t.replace('@ANOT','Xanot'),'en-us').replace(X,ipa); a,_=k.create(ph,voice=v,speed=sp,is_phonemes=True); return np.asarray(a,np.float32),ph
if __name__=='__main__':
    for ipa in ("ˈænɑt","ˈænˌoʊt","ˈænoʊt","ænˈoʊt","ˈænOt","ˈænˌOt","ˈæn.oʊt","ˈænnˌoʊt","ˈæˌnoʊt"):
        o=[]
        for t in ("Meet @ANOT Health.","@ANOT Health. Book a demo today.","With @ANOT Health, it's already drafted."):
            a,ph=say(t,ipa); p=np.r_[np.zeros(7200),a,np.zeros(9600)].astype(np.float32)
            q=asr.run(np.repeat(p,2),48000); o.append(q.text.strip()+' (%.2fs)'%(len(a)/24000))
            sf.write('p_%s_%d.wav'%(''.join(c for c in ipa if c.isalnum()),len(o)),a,24000)
        print(ipa,'|',' | '.join(o),flush=True)
