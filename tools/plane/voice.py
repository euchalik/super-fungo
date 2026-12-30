# voice.py : (v1256, Eric: "The voice is terrible. Any more natural voice?") no pitch redrawing any more. Models say the word inside an angry sentence, the word is cut out and used as it is. In the game: Supertonic (MIT), speaker 1.
import numpy as np,soundfile as sf,sherpa_onnx as so,pyworld as pw,os,re,json
from scipy.signal import resample_poly
os.makedirs('t',exist_ok=True); d='sherpa-onnx-whisper-base.en/base.en-'
r=so.OfflineRecognizer.from_whisper(encoder=d+'encoder.int8.onnx',decoder=d+'decoder.int8.onnx',tokens=d+'tokens.txt')
def hear(x,sr):
    y=np.r_[np.zeros(sr//2),x,np.zeros(sr//2)]; g=np.gcd(16000,sr); y=resample_poly(y,16000//g,sr//g).astype(np.float32); s=r.create_stream(); s.accept_waveform(16000,y); r.decode_stream(s); return s.result.text.strip()
P='sherpa-onnx-pocket-tts-int8-2026-01-26/'; S='sherpa-onnx-supertonic-tts-int8-2026-03-06/'
pk=so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(pocket=so.OfflineTtsPocketModelConfig(lm_flow=P+'lm_flow.int8.onnx',lm_main=P+'lm_main.int8.onnx',encoder=P+'encoder.onnx',decoder=P+'decoder.int8.onnx',text_conditioner=P+'text_conditioner.onnx',vocab_json=P+'vocab.json',token_scores_json=P+'token_scores.json'),num_threads=2)))
st=so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(supertonic=so.OfflineTtsSupertonicModelConfig(duration_predictor=S+'duration_predictor.int8.onnx',text_encoder=S+'text_encoder.int8.onnx',vector_estimator=S+'vector_estimator.int8.onnx',vocoder=S+'vocoder.int8.onnx',tts_json=S+'tts.json',unicode_indexer=S+'unicode_indexer.bin',voice_style=S+'voice.bin'),num_threads=2)))
print('supertonic speakers',st.num_speakers)
TX=dict(hey=['Hey! Get off my foot!','Hey! What are you doing?!'],rude=['Rude! That was so rude!','Rude! Who does that?!'],what=['What?! Are you serious?!','What?! No way!'])
def first(x,sr):     # the first word: up to the first real pause
    h=sr//100; e=np.array([np.sqrt(np.mean(x[i:i+h]**2)) for i in range(0,len(x)-h,h)]); th=e.max()*.05; on=np.where(e>th)[0]
    if len(on)==0: return None
    a=on[0]; i=a; q=0
    while i<len(e):
        q=q+1 if e[i]<th else 0
        if q>=9 and i-a>18: break
        i+=1
    else: return None
    b=i-q; return x[max(0,a*h-int(.02*sr)):min(len(x),b*h+int(.07*sr))]
out=[]
def take(vo,w,k,x,sr):
    x=np.array(x,np.float64); c=first(x,sr)
    if c is None or not .22<len(c)/sr<1.1: return
    t=hear(c,sr); ok=re.sub('[^a-z]','',t.lower())==w; f,_=pw.harvest(c,sr,f0_floor=80,f0_ceil=700); f=f[f>0]
    if len(f)<8: return
    m=int(sr*.012); c=c.copy(); c[:int(sr*.005)]*=np.linspace(0,1,int(sr*.005)); c[-int(sr*.05):]*=np.linspace(1,0,int(sr*.05))**2; n=f'{vo}_{w}_{k}'; sf.write(f't/{n}.wav',c/np.abs(c).max()*.9,sr)
    out.append(dict(n=n,vo=vo,w=w,ok=ok,heard=t,sec=round(len(c)/sr,2),lo=int(np.percentile(f,10)),hi=int(np.percentile(f,92))))
for vo in ('bria','loona'):
    ra,rs=sf.read(P+f'test_wavs/{vo}.wav',dtype='float32'); ra=ra if ra.ndim==1 else ra[:,0]; ra=np.ascontiguousarray(ra[:rs*12]); print(vo,len(ra)/rs,hear(ra,rs)[:120])
    for w in TX:
        for i,t in enumerate(TX[w]):
            for q in range(5):
                g=so.GenerationConfig(); g.reference_audio=ra; g.reference_sample_rate=rs; g.num_steps=8; g.extra={'temperature':str(round(.7+.1*q,1)),'seed':str(11*q+i)} ; 
                try: a=pk.generate(t,g)
                except TypeError: g.extra={}; a=pk.generate(t,g)
                take(vo,w,f'{i}{q}',a.samples,a.sample_rate)
for sid in range(st.num_speakers):
    for w in TX:
        for i,t in enumerate(TX[w]):
            g=so.GenerationConfig(); g.sid=sid; g.num_steps=12; g.speed=1.0; g.extra={'lang':'en'}; a=st.generate(t,g); take(f'st{sid}',w,f'{i}0',a.samples,a.sample_rate)
from kokoro_onnx import Kokoro
k=Kokoro('kokoro-v1.0.onnx','voices-v1.0.bin')
for vo in ('af_heart','af_bella','af_nicole','bf_emma','af_sarah'):
    for w in TX:
        for i,t in enumerate(TX[w]): x,sr=k.create(t,voice=vo,speed=1.0,lang='en-us'); take(vo,w,f'{i}0',x,sr)
json.dump(out,open('t/out.json','w'))
for o in out: print(o['n'],'OK' if o['ok'] else '--',o['heard'],o['sec'],o['lo'],o['hi'])
