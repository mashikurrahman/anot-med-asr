# technical checks on a finished file: python check.py <file>
import subprocess as sp, sys, json, numpy as np
f=sys.argv[1]; j=json.loads(sp.run(['ffprobe','-v','error','-count_packets','-show_streams','-show_format','-of','json',f],capture_output=True,text=True).stdout)
v,a=j['streams'][0],j['streams'][1]; print(f.split('/')[-1],v['width'],v['height'],v['r_frame_rate'],'frames',v['nb_read_packets'],v['pix_fmt'],v.get('color_space'),'|',a['codec_name'],a['sample_rate'],'| %.3f s'%float(j['format']['duration']),'| %.1f MB'%(int(j['format']['size'])/1e6))
e=sp.run(['ffmpeg','-v','error','-i',f,'-f','null','-'],capture_output=True,text=True).stderr; W,H=map(int,sys.argv[2].split('x')); print('SIZE OK' if (v['width'],v['height'])==(W,H) else 'WRONG SIZE','|','FRAMES OK' if int(v['nb_read_packets'])==2952 else 'WRONG FRAME COUNT'); print('decode errors:',e.strip() or 'none')
w,h=(320,180) if v['width']>v['height'] else (180,320); raw=np.frombuffer(sp.run(['ffmpeg','-v','error','-i',f,'-vf',f'scale={w}:{h}:flags=area+accurate_rnd+full_chroma_int:in_color_matrix=bt709:in_range=tv,format=rgb24','-f','rawvideo','-'],capture_output=True).stdout,np.uint8).reshape(-1,h,w,3).astype(np.int16)
print('blue, frames 100 / 1000 / 2310:',[tuple(int(c) for c in raw[i,h-2,w-6]) for i in (100,1000,2310)],'target (0,109,253) | white, frame 600:',tuple(int(c) for c in raw[600,h-4,w-6]))
d=np.abs(np.diff(raw,axis=0)).max(axis=(1,2,3)); z=d<=2; r=m=0; at=0
for i,k in enumerate(z): r=r+1 if k else 0; (r>m) and (m:=r, at:=i-r+1)
print('longest still stretch %d frames from frame %d'%(m,at),'| darkest frame mean %d'%raw.mean(axis=(1,2,3)).min()); lum=raw@np.array([.2126,.7152,.0722]); b=lum.mean(axis=(1,2)); D=np.abs(np.diff(b)); cut=np.where(D>40)[0]+1; print('big brightness flips:',len(cut),'| most in any one second:',max(((cut>=i)&(cut<i+60)).sum() for i in range(len(b))))
