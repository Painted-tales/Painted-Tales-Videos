import json, subprocess, sys, numpy as np
from PIL import Image
sys.path.insert(0,'/home/claude/cut')
U='/mnt/user-data/uploads/'
NARR=U+'bcee71ff-Audio_Ep2_2.m4a'
d=json.load(open('/home/claude/align_out_v2.json'))
segs=[s for s in d['segs'] if not s[0].startswith('<')]
# word ranges per shot (first word index of each shot)
first=[0,21,33,50,62,77,85,92,102,115,122,136,151,166,177,191,196]
text={
'S01':"Mira hardly slept. Whenever she held the little silver bell, it rang softly. When she put it down, it went quiet.",
'S02':"In the morning, Grandpa looked at the bell for a long time.",
'S03':"“It's ready to go home,” he said, and he gently put it back in Mira's hand.",
'S04':"Towards the valley, the bell rang. Towards the hill, it went quiet.",
'S05':"So down the hill Mira went. And Hettie, who never missed anything shiny, came too.",
'S06':"Over the old stone bridge, into Mossbridge.",
'S07':"The bell rang louder with every step...",
'S08':"...until, outside the little bakery on the corner, it stopped.",
'S09':"Inside, old Mr Pell was shaping bread, as he had for sixty years.",
'S10':"Then he heard it. His hands stopped.",
'S11':"“I lost this,” he whispered, “when I was seven. Under the old apple tree.”",
'S12':"He rang it once, and for a moment he looked like a little boy again.",
'S13':"Mira walked home with a warm loaf, and a feeling she couldn't quite name.",
'S14':"At the top of the hill, the first snow was falling.",
'S15':"And under the Old Tree lay something that hadn't been there that morning.",
'S16':"A glove. Small, and red...",
'S17':"...exactly like the one in the box. Whose is it? Follow for part three.",
}
media={
'S01':('clip',U+'bae95d97-Girl_holding_glowing_silver_bell_8f126329.mp4'),
'S02':('still',U+'5362b325-image.jpg'),'S03':('still',U+'4c2321a9-image.jpg'),
'S04':('clip',U+'82caafe1-Mira_holds_glowing_bell_4c39956f.mp4'),
'S05':('clip',U+'acd1c047-Goose_follows_walking_woman_86cd2915.mp4'),
'S06':('still',U+'9d417507-image.jpg'),'S07':('still',U+'c0522c3d-image.jpg'),
'S08':('still',U+'316927d9-image.jpg'),'S09':('still',U+'7da3a7b6-image.jpg'),
'S10':('clip',U+'699af892-Hands_resting_on_dough_4a9f5d83.mp4'),
'S11':('still',U+'e29b36c9-image.jpg'),
'S12':('clip',U+'1d2fd725-Man_ringing_silver_bell_2f443083.mp4'),
'S13':('still',U+'62eda59c-image.jpg'),
'S14':('clip',U+'69b616e9-Snow_falling_over_farmhouse_73afe8f0.mp4'),
'S15':('still',U+'807e6601-image.jpg'),
'S16':('clip',U+'23bf0400-Child_brushing_snow_off_glove_aaeb2528.mp4'),
'S17':('clip','/home/claude/out/S17_cropped.mp4'),
}
fx={'S02':'dust','S03':'dust','S09':'dust','S11':'dust','S13':{'type':'dust','amount':0.5},'S15':'snow'}
keep={'S04','S05','S10','S12'}   # scene sounds from the clips (bell, goose, bakery)
import build4
def run(a): subprocess.run(['ffmpeg','-v','error','-y']+a,check=True)
shots=[]
names=sorted(media)
for k,n in enumerate(names):
    a=segs[first[k]][1]/100; last=(first[k+1]-1) if k+1<len(first) else len(segs)-1
    b=segs[last][2]/100
    nxt=segs[first[k+1]][1]/100 if k+1<len(first) else b+1.0
    prv=segs[first[k]-1][2]/100 if k else 0
    a0=max(prv+0.02,a-0.12); b0=min(nxt-0.03,b+0.25)
    run(['-ss',f'{a0:.3f}','-to',f'{b0:.3f}','-i',NARR,'-ac','1','-ar','48000',f'media/{n}_voice.wav'])
    kind,p=media[n]; s={'id':n,'line':text[n],'audio':f'media/{n}_voice.wav'}
    if kind=='still':
        crop=build4.still_crop(p)
        run(['-i',p,'-vf',crop,'-q:v','2',f'media/{n}.jpg']); s['media']=f'media/{n}.jpg'
    else:
        s['media']=p
        if n in keep: s['keep_audio']=True
    if n in fx: s['fx']=fx[n]
    shots.append(s)
shots[0]['title']={'text':'Who is the bell ringing for?','sub':'Willow Hill · Part 2','at':0.3,'dur':3.2,'y':0.27}
shots[0]['lead']=1.0
shots[-1]['tail']=2.2
ep={'title':'The Silver Bell','formats':['vertical'],'fps':30,'voice':{'engine':'none'},
    'music':{'generate':'wistful','seed':7,'volume_db':0},'transition':'dissolve','subtitles':True,
    'finish':{'vignette':0.22,'warmth':0.04,'grain':4.0},'thumbnail':{'shot':'S13','text':'The Silver Bell'},'shots':shots}
json.dump(ep,open('episode.json','w'),indent=1,ensure_ascii=False)
print('ok')
