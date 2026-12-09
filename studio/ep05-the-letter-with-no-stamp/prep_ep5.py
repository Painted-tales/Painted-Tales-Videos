import json, subprocess
def run(a): subprocess.run(['ffmpeg','-v','error','-y']+a,check=True)
NARR='audio/narration.m4a'
al=json.load(open('/home/claude/ep5/align_ep5.json'))
T={}
for o in al:
    T.setdefault(o['shot'],[o['s'],o['e']]); T[o['shot']][1]=o['e']
text={
'S01':"That afternoon, the girls took the willow letter up to the loft.",
'S02':"Mira opened the apple box and lifted out the old bundle of letters.",
'S03':"Hettie had followed them up the ladder. She grabbed the string and pulled.",
'S04':"Letters flew everywhere.",
'S05':"And every single one was sealed with the same red wax apple tree.",
'S06':"“That's Gran's writing,” Wren breathed. “She wrote to your grandpa. For years.”",
'S07':"The old letters had all come by post.",
'S08':"But the willow letter had no stamp. It had never been posted, and never been opened.",
'S09':"Downstairs, the red door creaked. Grandpa was home.",
'S10':"He climbed into the loft, saw the letters on the floor, and stopped.",
'S11':"Without a word, Mira held out the letter from the willow.",
'S12':"Grandpa went very still. He touched the apple-tree seal, but he didn't open it.",
'S13':"“Not yet,” he said softly. “On midwinter night, when the whole village walks up to the Old Tree.”",
'S14':"That night, Wren ran home to the old mill, where she lived with her gran, and asked for the key.",
'S15':"Gran handed it over without a single question. By candlelight, the girls laid the two keys side by side.",
'S16':"Click. They fitted together, as if they had always been one key.",
'S17':"Then, through the round window, Mira saw a lantern moving up the hill to the Old Tree. Who is out there? Follow for part six.",
}
media={'S01':'clips/S01.mp4','S02':'clips/S02.mp4','S03':'clips/S03.mp4','S04':'clips/S03.mp4','S06':'clips/S06.mp4',
'S09':'clips/S09.mp4','S10':'clips/S10.mp4','S12':'clips/S12.mp4','S14':'clips/S14.mp4','S15':'clips/S15.mp4',
'S16':'clips/S16.mp4','S17':'clips/S17.mp4'}
trim={'S01':[0,5.4],'S03':[0,4.2],'S04':[4.2,7.4],'S06':[0,6.4],'S15':[1.5,9.0],'S16':[0,6.0]}
fx={'S05':'dust','S07':'dust','S08':'dust','S11':'dust','S13':'dust'}
move={'S05':'push_in','S07':'push_in','S08':'push_in','S11':'push_in','S13':'push_in'}
focus={'S05':[0.5,0.5],'S07':[0.45,0.55],'S08':[0.5,0.5],'S11':[0.55,0.55],'S13':[0.55,0.55]}
keep={'S03','S04','S09','S14','S16'}
tail={'S03':0.9,'S09':1.0,'S10':0.8,'S16':0.9}
shots=[{'id':'FF','media':'clips/S16.mp4','trim':[0.6,2.4],
        'title':{'text':'What do two keys open?','sub':'Willow Hill · Part 5','at':0.05,'dur':1.75,'y':0.22}}]
for n in sorted(T):
    a,b=T[n]
    run(['-ss',f'{a-0.12:.3f}','-to',f'{b+0.25:.3f}','-i',NARR,'-ac','1','-ar','48000',f'audio/lines/{n}.wav'])
    s={'id':n,'line':text[n],'audio':f'audio/lines/{n}.wav','media':media.get(n,f'shots/{n}.jpg')}
    if n in trim: s['trim']=trim[n]
    if n in keep: s['keep_audio']=True
    if n in fx: s['fx']=fx[n]
    if n in move: s['move']=move[n]
    if n in focus: s['focus']=focus[n]
    if n in tail: s['tail']=tail[n]
    shots.append(s)
shots[-1]['tail']=1.0
ep={'title':'The Letter with No Stamp','formats':['vertical'],'fps':30,'voice':{'engine':'none'},
    'music':{'generate':'wistful','seed':7,'volume_db':0},'transition':'dissolve','subtitles':True,
    'finish':{'vignette':0.22,'warmth':0.04,'grain':4.0},'thumbnail':{'shot':'S16','text':'The Letter with No Stamp'},
    'end_card':{'text':'Part 6 · Friday','sub':"Follow so you don't miss it",'duration':2.0},'shots':shots}
json.dump(ep,open('episode.json','w'),indent=1,ensure_ascii=False)
print('ok', {k:[round(v[0],2),round(v[1],2)] for k,v in T.items()})
