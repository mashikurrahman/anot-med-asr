import numpy as np,soundfile as sf,pyloudnorm as p,vo
a,sr=sf.read('next.wav'); mt=p.Meter(sr,block_size=.4); B=.5; print('loudness per 2 beats:',' '.join('%d:%.0f'%(k,mt.integrated_loudness(a[int(k*B*sr):int((k+2)*B*sr)])) for k in range(0,64,2)))
m=a.mean(1)
for x,y in ((0,4),(4,8),(10,14),(16,20),(20,24),(24,30),(30,34),(35,40),(40,44),(48,53),(53,56),(56,62)):
    s=np.abs(np.fft.rfft(m[int(x*B*sr):int(y*B*sr)]))**2; fr=np.fft.rfftfreq(int(y*B*sr)-int(x*B*sr),1/sr); tot=s[(fr>30)&(fr<16000)].sum(); print('%d-%d'%(x,y),'  '.join('%s %.0f%%'%(n,100*s[(fr>=l)&(fr<h)].sum()/tot) for n,l,h in (('low',30,120),('bass',120,300),('mid',300,1200),('high-mid',1200,4000),('air',4000,16000))))
for x,y in ((0,8),(8,16),(18,20.5),(24.5,34.2),(34,40),(40,46),(46,48.3),(49,54),(54,61),(61,64)): print('heard %s-%s:'%(x,y),vo.hear(a[int(x*B*sr):int(y*B*sr):2,0]/2+a[int(x*B*sr):int(y*B*sr):2,1]/2)[0])
