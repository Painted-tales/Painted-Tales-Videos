import os, re, wave, json
from pocketsphinx import Decoder, Config, get_model_path
shots=[
"Under the Old Tree, Mira picked up the little red glove. And in the fresh snow, tiny footprints led away from it.",
"Someone was here today, Mira whispered, and lost it.",
"So Mira became a detective. Clue one: the footprints were small. Clue two: Hettie had walked all over them.",
"Down through the frosty orchard they followed the trail.",
"But at the frozen stream, the footprints stopped.",
"Hettie marched onto the ice to help, and slid across on her tummy.",
"And there, caught on the old willow, hung a tiny red thread.",
"It led them to the old mill, empty for years.",
"Yet tonight, smoke curled from its chimney.",
"Mira knocked three times. Nobody answered. But a curtain moved.",
"Then the door opened a crack, and one dark eye peeked out.",
"A girl stood there in a patched coat, one hand red with cold.",
"Mira held up the glove. I lost it at the big tree, the girl gasped.",
"Her name was Wren. She had moved in yesterday, and knew nobody.",
"The glove fitted perfectly. Then Wren noticed the key around Mira's neck.",
"Her smile vanished.",
"My grandmother had a key just like that, she whispered. Who is Wren? Follow for part four."]
mp=get_model_path(); dic=os.path.join(mp,'en-us/cmudict-en-us.dict')
known=set(l.split()[0] for l in open(dic))
fix=[("Mira's","Mira")]
words=[];starts=[]
for s in shots:
    for a,b in fix: s=s.replace(a,b)
    starts.append(len(words)); words+=[w.lower() for w in re.findall(r"[A-Za-z]+",s)]
print('unknown:',sorted(set(w for w in words if w not in known)))
d=Decoder(Config(hmm=os.path.join(mp,'en-us/en-us'),dict=dic,loglevel='FATAL',beam=1e-100,wbeam=1e-80,pbeam=1e-100))
d.set_align_text(' '.join(words)); d.start_utt()
w=wave.open('narr16.wav')
while True:
    b=w.readframes(4000)
    if not b: break
    d.process_raw(b,False,False)
d.end_utt()
segs=[(s.word,s.start_frame,s.end_frame) for s in d.seg() if not s.word.startswith('<') and s.word!='sil']
print(len(segs),'aligned of',len(words))
for i,st in enumerate(starts):
    e=(starts[i+1] if i+1<len(starts) else len(words))-1
    print(f"S{i+1:02d} {segs[st][1]/100:6.2f}-{segs[e][2]/100:6.2f}  {segs[st][0]} … {segs[e][0]}")
json.dump({'segs':segs,'starts':starts},open('align_ep3.json','w'))
