import os, re, wave, json
from pocketsphinx import Decoder, Config, get_model_path
shots=[
"The next morning, Wren was at the red door before breakfast, both red gloves on.",
"Gran never says what her key opened, she whispered. Can I see yours?",
"Grandpa was at market, so Mira opened the apple box to show her.",
"Among the odd little things lay a brass button, winking in the light.",
"But somebody else had seen it wink.",
"Snap! Hettie grabbed the button and ran.",
"Out of the kitchen, round the woodpile and through the hen house went the goose, with two girls behind her.",
"Wren dived. Mira slipped. Hettie didn't even slow down.",
"They followed her goose prints all the way down to the old willow.",
"And in a hollow in its trunk, they found Hettie's secret treasure.",
"A teaspoon. A thimble. Three bottle tops. And the brass button.",
"But underneath it all lay an old letter, yellow with age.",
"On the front, in curly writing, was one name: Elias.",
"That's Grandpa, Mira breathed. How long has this been here?",
"But Wren wasn't looking at the name. She was staring at the red wax seal: a tiny apple tree.",
"Her hands began to shake.",
"That seal is on Gran's old box, she whispered. What does the letter say? Follow for part five."]
mp=get_model_path(); dic=os.path.join(mp,'en-us/cmudict-en-us.dict')
known=set(l.split()[0] for l in open(dic))
fix=[("didn't","did not"),("Hettie's","Hettie"),("That's","that is"),("wasn't","was not"),("Gran's","gran"),("woodpile","wood pile"),("teaspoon","tea spoon")]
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
json.dump({'segs':segs,'starts':starts},open('align_ep4.json','w'))
