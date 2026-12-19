import sys, re, numpy as np, soundfile as sf, sherpa_onnx, subprocess, os
sys.path.insert(0,'/tmp/vo'); from lines import REELS
from num2words import num2words
D='/tmp/dl/kokoro/kokoro-multi-lang-v1_0'; K='/tmp/work/k'
c=sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(
  model=K+'/model.onnx',voices=K+'/voices.bin',tokens=D+'/tokens.txt',data_dir=D+'/espeak-ng-data',lexicon=K+'/lexicon-us-en.txt',lang='en'),num_threads=4))
tts=sherpa_onnx.OfflineTts(c)
def numfix(t): return re.sub(r'\d[\d,]*', lambda m: num2words(int(m.group().replace(',',''))).replace('-',' ').replace(',',''), t)
def gen(txt,sp):
    a=tts.generate(re.sub(r"(?<![A-Za-z])'|'(?![A-Za-z])",'',numfix(txt).replace('"','')),sid=16,speed=sp); x=np.array(a.samples,np.float32)
    nz=np.where(np.abs(x)>.01)[0]; return x[max(0,nz[0]-120):nz[-1]+500], a.sample_rate
OUT='/tmp/vo/out'; os.makedirs(OUT,exist_ok=True)
for name in sys.argv[1:]:
    vid,ls=REELS[name]
    if ls=='GOLD': ls=[(float(t),x) for t,x in (l.split('|',1) for l in open('/mnt/project-files/video-variations/engine/vo_lines_gold.txt').read().strip().split('\n'))]
    dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',vid]))
    out=np.zeros(int((dur+2)*24000),np.float32); end=0; worst=0
    for i,(t,txt) in enumerate(ls):
        avail=(ls[i+1][0] if i+1<len(ls) else dur-0.3)-t-0.1
        x,sr=gen(txt,1.0)
        if len(x)/sr>avail: x,sr=gen(txt,min(1.3,len(x)/sr/avail))
        st=max(int(t*sr),end+int(.08*sr)); out[st:st+len(x)]+=x; end=st+len(x); worst=max(worst,st/sr-t)
    out=out[:int(dur*sr)]
    if end>len(out): print('WARN overflow',name)
    sf.write(f'{OUT}/{name}_raw.wav',out,sr)
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'{OUT}/{name}_raw.wav','-af',"aresample=48000,rubberband=pitch=0.9439,highpass=f=70,equalizer=f=120:t=q:w=1:g=3,equalizer=f=3500:t=q:w=1.5:g=2.5,acompressor=threshold=-20dB:ratio=4:attack=5:release=80:makeup=4,alimiter=limit=0.89,loudnorm=I=-14:TP=-1.5:LRA=7",'-ar','48000',f'{OUT}/{name}_vo.wav'],check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',vid,'-i',f'{OUT}/{name}_vo.wav','-filter_complex',"[0:a]aresample=48000,volume=0.5[m];[1:a]apad,asplit[v1][v2];[m][v1]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=300[d];[d][v2]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]",'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',f'{OUT}/{name}_voiced.mp4'],check=True)
    print(name,'drift %.2fs'%worst,flush=True)
