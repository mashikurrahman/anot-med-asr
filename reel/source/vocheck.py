"""checks the voice mix: level over the music line by line, and what a speech recogniser makes of each line in the finished mix"""
import json, os, sys, numpy as np
from scipy.signal import butter, sosfiltfilt, resample_poly
from scipy.io import wavfile
H=os.path.dirname(os.path.abspath(__file__)); SR=48000; Z=np.load(H+'/bed.npz'); bed,vo=Z['bed'].astype(float),Z['voice'].astype(float); I=json.load(open(H+'/voice.json')); mix=wavfile.read(H+'/dot-voice.wav')[1]/2**31
sos=butter(3,[500,4000],'band',fs=SR,output='sos'); bb,vb=sosfiltfilt(sos,bed,axis=0),sosfiltfilt(sos,vo,axis=0); L=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
ref=wavfile.read(H+'/dot.wav')[1]/2**31
for k,p in enumerate(I):
    a,b=int(p['start']*SR),int(p['end']*SR); print('%-32s voice over music %4.1f dB (speech band) %4.1f dB (all) | mix vs music-only %+.1f dB'%(p['text'],L(vb[a:b])-L(bb[a:b]),L(vo[a:b])-L(bed[a:b]),L(mix[a:b])-L(ref[a:b])))
