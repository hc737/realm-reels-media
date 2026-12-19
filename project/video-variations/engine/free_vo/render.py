import sys, numpy as np, soundfile as sf, sherpa_onnx, os, shutil
D='/tmp/dl/kokoro/kokoro-multi-lang-v1_0'
NAMES="af_alloy,af_aoede,af_bella,af_heart,af_jessica,af_kore,af_nicole,af_nova,af_river,af_sarah,af_sky,am_adam,am_echo,am_eric,am_fenrir,am_liam,am_michael,am_onyx,am_puck,am_santa,bf_alice,bf_emma,bf_isabella,bf_lily,bm_daniel,bm_fable,bm_george,bm_lewis".split(',')
# custom blends written into a copy of voices.bin (slot 53 = em_santa, slots 52.. unused for English)
vb=np.fromfile(f'{D}/voices.bin',dtype=np.float32).reshape(54,510,256)
idx={n:i for i,n in enumerate(NAMES)}
blends={52:{'am_fenrir':.5,'am_michael':.3,'am_onyx':.2}, 51:{'bm_george':.5,'am_fenrir':.5}, 50:{'am_michael':.6,'am_puck':.4}}
for slot,mix in blends.items(): vb[slot]=sum(w*vb[idx[n]] for n,w in mix.items())
os.makedirs('/tmp/work/k',exist_ok=True)
for f in os.listdir(D):
    p=f'{D}/{f}'; q=f'/tmp/work/k/{f}'
    if f!='voices.bin' and not os.path.exists(q): os.symlink(p,q)
vb.tofile('/tmp/work/k/voices.bin')
def mk(lex):
    c=sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(
        model='/tmp/work/k/model.onnx',voices='/tmp/work/k/voices.bin',tokens=f'{D}/tokens.txt',data_dir=f'{D}/espeak-ng-data',
        lexicon=f'/tmp/work/k/{lex}',lang='en'),num_threads=4))
    return sherpa_onnx.OfflineTts(c)
tts={'us':mk('lexicon-us-en.txt'),'gb':mk('lexicon-gb-en.txt')}
lines=[l.split('|',1) for l in open('/mnt/project-files/video-variations/engine/vo_lines_gold.txt').read().strip().split('\n')]
want=sys.argv[1].split(',') ; speed=float(sys.argv[2]) if len(sys.argv)>2 else 1.0
extra={'blendTitan':(52,'us'),'blendBrit':(51,'gb'),'blendWarm':(50,'us')}
for n in want:
    sid,lx=extra[n] if n in extra else (idx[n],'gb' if n[0]=='b' else 'us')
    od=f'/tmp/work/raw/{n}'; os.makedirs(od,exist_ok=True)
    for i,(t,txt) in enumerate(lines):
        a=tts[lx].generate(txt.replace('"',''),sid=sid,speed=speed)
        sf.write(f'{od}/{i:02d}.wav',np.array(a.samples),a.sample_rate,subtype='PCM_16')
    print(n,flush=True)
