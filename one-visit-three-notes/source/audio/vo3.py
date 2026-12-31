from vo2 import *
C=k.tokenizer.phonemize('cetirizine','en-us').strip(); print('espeak cetirizine:',C)
for ip in (C,'sɛtˈɪɹɪzˌiːn','sətˈɪɹəzˌiːn','sɛtˈɪɹəzˌin'):
    for sp in (1.1,1.2):
        for j,t in enumerate(("Seasonal allergies.","Cetirizine, ten milligrams, once a day.")):
            ph=k.tokenizer.phonemize(t,'en-us').replace(C,ip)
            if j==0 and ip!=C: continue
            a,_=k.create(ph,voice='am_michael',speed=sp,is_phonemes=True); a=trim(np.asarray(a,np.float32)); n='d%d_%s_%.1f'%(3+j,''.join(c for c in ip if c.isalnum()),sp); sf.write(O+n+'.wav',resample_poly(a,2,1).astype(np.float32),48000); print(n,round(len(a)/24000,2),hear(a))
