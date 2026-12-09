import json, re, sys, wave
from pocketsphinx import Decoder
lines = [
 ("S01","That afternoon, the girls took the willow letter up to the loft."),
 ("S02","Mira opened the apple box and lifted out the old bundle of letters."),
 ("S03","Hettie had followed them up the ladder. She grabbed the string and pulled."),
 ("S04","Letters flew everywhere."),
 ("S05","And every single one was sealed with the same red wax apple tree."),
 ("S06","\"That's Gran's writing,\" Wren breathed. \"She wrote to your grandpa. For years.\""),
 ("S07","The old letters had all come by post."),
 ("S08","But the willow letter had no stamp. It had never been posted, and never been opened."),
 ("S09","Downstairs, the red door creaked. Grandpa was home."),
 ("S10","He climbed into the loft, saw the letters on the floor, and stopped."),
 ("S11","Without a word, Mira held out the letter from the willow."),
 ("S12","Grandpa went very still. He touched the apple-tree seal, but he didn't open it."),
 ("S13","\"Not yet,\" he said softly. \"On midwinter night, when the whole village walks up to the Old Tree.\""),
 ("S14","That night, Wren ran home to the old mill, where she lived with her gran, and asked for the key."),
 ("S15","Gran handed it over without a single question. By candlelight, the girls laid the two keys side by side."),
 ("S16","Click. They fitted together, as if they had always been one key."),
 ("S17","Then, through the round window, Mira saw a lantern moving up the hill to the Old Tree. Who is out there? Follow for part six."),
]
fix = {"that's":"that is","gran's":"gran","didn't":"did not","apple-tree":"apple tree","midwinter":"mid winter","candlelight":"candle light","downstairs":"down stairs"}
def norm(t):
    t=t.lower().replace("’","'")
    for k,v in fix.items(): t=t.replace(k,v)
    t=re.sub(r"[^a-z' ]"," ",t.replace("-"," "))
    return t.split()
words=[]; owner=[]
for sid,l in lines:
    w=norm(l); words+=w; owner+=[sid]*len(w)
d=Decoder(lm=None)
# add unknown words via dictionary check
miss=[w for w in set(words) if d.lookup_word(w) is None]
print("unknown:",miss)
d=Decoder(lm=None)
text=" ".join(words)
d.set_align_text(text)
d.start_utt()
with wave.open("../audio/ep5_16k.wav","rb") as f: d.process_raw(f.readframes(f.getnframes()),full_utt=True)
d.end_utt()
segs=[(s.word,s.start_frame/100,(s.end_frame)/100) for s in d.seg() if not s.word.startswith("<") and s.word!="sil"]
print("aligned",len(segs),"script",len(words))
out=[]
for i,(w,a,b) in enumerate(segs):
    out.append({"w":w,"s":a,"e":b,"shot":owner[i]})
json.dump(out,open("align_ep5.json","w"),indent=0)
shots={}
for o in out:
    shots.setdefault(o["shot"],[o["s"],o["e"]]); shots[o["shot"]][1]=o["e"]
for k,v in shots.items(): print(k,round(v[0],2),round(v[1],2),round(v[1]-v[0],2))
