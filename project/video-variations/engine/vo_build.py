import sys, subprocess, wave, numpy as np
lines=[l.split('|') for l in open('lines.txt').read().strip().split('\n')]
SR=None
def rd(p):
    global SR
    w=wave.open(p); SR=w.getframerate(); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    nz=np.where(np.abs(a)>0.01)[0]; return a[max(0,nz[0]-200):nz[-1]+800] if len(nz) else a
for n in sys.argv[1:]:
    segs=[rd(f'{n}/{i:02d}.wav') for i in range(len(lines))]
    out=np.zeros(int(26.4*SR)); end=0
    for (t,_),s in zip(lines,segs):
        st=max(int(float(t)*SR), end+int(0.08*SR)); e=min(len(out),st+len(s)); out[st:e]+=s[:e-st]; end=e
    out=np.clip(out,-1,1)
    w=wave.open(f'{n}_track.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
