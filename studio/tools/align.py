import os, re, wave, json
from pocketsphinx import Decoder, Config, get_model_path
exec(open('align.py').read().split('# script has')[0].split('lines = ')[0])  # imports only
src=open('align.py').read()
lines=eval(src.split('lines = ')[1].split(']\n')[0]+']')
fix=[("couldn't","could not"),("hadn't","had not"),("Mira's","Mira"),("Mossbridge","moss bridge"),("It's","It is")]
L=[]
for ln in lines:
    for a,b in fix: ln=ln.replace(a,b)
    L.append(ln)
words=[]; starts=[]
for ln in L:
    starts.append(len(words))
    words += [w.lower() for w in re.findall(r"[A-Za-z]+", ln)]
text=' '.join(words)
mp=get_model_path()
cfg=Config(hmm=os.path.join(mp,'en-us/en-us'), dict=os.path.join(mp,'en-us/cmudict-en-us.dict'), loglevel='FATAL')
d=Decoder(cfg)
d.set_align_text(text)
d.start_utt()
w=wave.open('ep2_v2.wav')
while True:
    b=w.readframes(4000)
    if not b: break
    d.process_raw(b,False,False)
d.end_utt()
segs=[(s.word, s.start_frame, s.end_frame) for s in d.seg()]
fps=100.0
print(len(segs), 'words aligned of', len(words))
print(segs[:12])
json.dump({'segs':segs,'starts':starts,'nwords':len(words)}, open('align_out_v2.json','w'))
