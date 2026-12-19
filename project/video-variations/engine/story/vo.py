import sys, json, re, numpy as np, soundfile as sf, sherpa_onnx, subprocess, os
sys.path.insert(0,'/tmp/story'); from scripts import R
D='/tmp/dl/kokoro/kokoro-multi-lang-v1_0'; K='/tmp/work/k'
c=sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(
  model=K+'/model.onnx',voices=K+'/voices.bin',tokens=D+'/tokens.txt',data_dir=D+'/espeak-ng-data',lexicon=K+'/lexicon-us-en.txt',lang='en'),num_threads=4))
tts=sherpa_onnx.OfflineTts(c); SID=16  # am_michael
OUT='/tmp/story/vo'; os.makedirs(OUT,exist_ok=True)
for key in sys.argv[1:]:
    r=R[key]; segs=[]; meta=[]
    for disp,spk,tag in r['lines']:
        txt=(spk or disp.replace('*','')).replace('"','')
        a=tts.generate(txt,sid=SID,speed=1.0); x=np.array(a.samples,dtype=np.float32); sr=a.sample_rate
        nz=np.where(np.abs(x)>.01)[0]; x=x[max(0,nz[0]-120):nz[-1]+600]; segs.append(x)
    t=0.25; out=np.zeros(int(90*sr),np.float32); prev=None
    for (disp,spk,tag),x in zip(r['lines'],segs):
        if prev is not None: t+= 0.55 if tag!=prev else 0.32
        i=int(t*sr); out[i:i+len(x)]+=x
        meta.append(dict(text=disp,tag=tag,start=round(t,3),end=round(t+len(x)/sr,3))); t+=len(x)/sr; prev=tag
    out=out[:int((t+1.6)*sr)]
    sf.write(f'{OUT}/{key}_raw.wav',out,sr)
    json.dump(dict(dur=round(t+1.6,2),lines=meta),open(f'{OUT}/{key}.json','w'),indent=1)
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'{OUT}/{key}_raw.wav','-af',"aresample=48000,rubberband=pitch=0.9439,highpass=f=70,equalizer=f=120:t=q:w=1:g=3,equalizer=f=3500:t=q:w=1.5:g=2.5,acompressor=threshold=-20dB:ratio=4:attack=5:release=80:makeup=4,alimiter=limit=0.89,loudnorm=I=-14:TP=-1.5:LRA=7",'-ar','48000',f'{OUT}/{key}.wav'],check=True)
    print(key,'dur',round(t+1.6,1),flush=True)
