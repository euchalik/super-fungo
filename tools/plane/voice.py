# voice.py : (v1255, Eric: "Improve the female voice when jumping on toes. Hey! Rude! What?!") Kokoro's voice "af_sarah" (Apache 2.0) says the words, then the tune of each is redrawn: higher, wider, with bite. Two takes, the second angrier. Run in work/voice with its venv -> <word><take>.mp3
import numpy as np,soundfile as sf,sherpa_onnx,pyworld as pw,subprocess
from scipy.signal import resample_poly,butter,sosfilt
from scipy.ndimage import gaussian_filter1d as g1
d='sherpa-onnx-whisper-base.en/base.en-'; r=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d+'encoder.int8.onnx',decoder=d+'decoder.int8.onnx',tokens=d+'tokens.txt')
TUNE=dict(hey=([0,.22,.5,1],[330,505,450,300],1.05),rude=([0,.18,.42,.75,1],[330,470,430,300,235],1.22),what=([0,.3,.6,1],[300,350,470,610],1.08))
for n,(tx,ty,ln) in TUNE.items():
    x,sr=sf.read(f'af_sarah_{n}.wav'); x=x.astype(np.float64); f,t=pw.harvest(x,sr,f0_floor=90,f0_ceil=500); f=pw.stonemask(x,f,t,sr); sp=pw.cheaptrick(x,f,t,sr); ap=pw.d4c(x,f,t,sr); v=np.where(f>0)[0]; a,b=v[0],v[-1]
    for take in (1,2):
        L=ln*(1.0 if take==1 else 1.18); m=int(len(f)*L); ix=np.linspace(0,len(f)-1,m); i0=np.round(ix).astype(int); u=np.clip((ix-a)/(b-a),0,1); own=np.interp(ix,v,f[v])/np.median(f[v]); T=np.interp(u,tx,ty)*(own**.35)*(1 if take==1 else 1.13); vib=1+(.012 if take==1 else .03)*np.sin(np.arange(m)*.005*2*np.pi*(6.5 if take==1 else 24)); F=np.where(f[i0]>0,g1(T,4)*vib,0)
        S=sp[i0].copy(); fr=np.linspace(0,sr/2,S.shape[1]); w=1.05; S=np.array([np.interp(fr/w,fr,s) for s in S]); S*=(10**((np.clip(fr/1000,0,4)*2.4-2)/10))[None]      # a shout is brighter, and the mouth is open
        A=np.clip(ap[i0]*(.92 if take==1 else 1.05),0,1); y=pw.synthesize(F,S,A,sr); y/=np.abs(y).max(); e=np.sqrt(g1(y*y,sr*.012))+.05; y=y/e**.45; y/=np.abs(y).max(); y=np.tanh(y*(1.8 if take==1 else 2.6)); y=sosfilt(butter(2,170,'hp',fs=sr,output='sos'),y)
        z=np.r_[y,np.zeros(int(sr*.30))]; rng=np.random.default_rng(1); ir=rng.normal(0,1,int(sr*.26))*np.exp(-np.arange(int(sr*.26))/sr*17); ir=sosfilt(butter(2,3800,'lp',fs=sr,output='sos'),ir); w_=np.convolve(z,ir)[:len(z)]; z=z+w_/np.abs(w_).max()*.16; k=int(sr*.004); z[:k]*=np.linspace(0,1,k); q=int(sr*.12); z[-q:]*=np.linspace(1,0,q); z*=.92/np.abs(z).max()      # a cabin round it
        nm=f'{n}{take}'; sf.write(nm+'.wav',z,sr); subprocess.run(['ffmpeg','-y','-loglevel','error','-i',nm+'.wav','-ac','1','-b:a','64k',nm+'.mp3'],check=True)
        s=r.create_stream(); q=resample_poly(np.r_[np.zeros(sr//2),z,np.zeros(sr//2)],2,3); s.accept_waveform(16000,q.astype(np.float32)); r.decode_stream(s); g,_=pw.harvest(z,sr,f0_floor=90,f0_ceil=900); g=g[g>0]; print(nm,round(len(z)/sr,2),'s heard as:',s.result.text.strip(),'| pitch %d-%d'%(np.percentile(g,8),np.percentile(g,94)))
