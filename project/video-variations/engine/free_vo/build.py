import sys, numpy as np, soundfile as sf
lines=[l.split('|',1) for l in open('/mnt/project-files/video-variations/engine/vo_lines_gold.txt').read().strip().split('\n')]
for spec in sys.argv[1:]:
    d,out=spec.split('=')
    segs=[]
    for i in range(len(lines)):
        a,SR=sf.read(f'{d}/{i:02d}.wav'); nz=np.where(np.abs(a)>.01)[0]; segs.append(a[max(0,nz[0]-200):nz[-1]+1200])
    o=np.zeros(int(26.4*SR)); end=0; late=0
    for (t,_),s in zip(lines,segs):
        st=max(int(float(t)*SR), end+int(.08*SR)); late=max(late,(st-int(float(t)*SR))/SR); e=min(len(o),st+len(s)); o[st:e]+=s[:e-st]; end=e
    print(out,'max drift %.2fs'%late, 'clipped' if end>=len(o) else 'fits')
    sf.write(out,np.clip(o,-1,1),SR,subtype='PCM_16')
