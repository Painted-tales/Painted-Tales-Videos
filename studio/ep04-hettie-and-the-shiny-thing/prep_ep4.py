import json, subprocess
def run(a): subprocess.run(['ffmpeg','-v','error','-y']+a,check=True)
NARR='audio/narration.m4a'
# speech start/end of each shot, from the recording's pauses (checked against the alignment)
T={'S01':(0.95,6.86),'S02':(7.57,12.10),'S03':(13.05,16.77),'S04':(17.23,21.43),'S05':(21.80,23.45),'S06':(23.73,26.08),
'S07':(26.76,32.20),'S08':(32.85,36.26),'S09':(36.90,40.42),'S10':(41.25,45.24),'S11':(45.87,51.28),'S12':(51.88,56.24),
'S13':(57.04,62.18),'S14':(62.86,67.00),'S15':(67.92,74.22),'S16':(75.05,76.44),'S17':(76.95,86.61)}
text={
'S01':"The next morning, Wren was at the red door before breakfast, both red gloves on.",
'S02':"“Gran never says what her key opened,” she whispered. “Can I see yours?”",
'S03':"Grandpa was at market, so Mira opened the apple box to show her.",
'S04':"Among the odd little things lay a brass button, winking in the light.",
'S05':"But somebody else had seen it wink.",
'S06':"Snap! Hettie grabbed the button and ran.",
'S07':"Out of the kitchen, round the woodpile and through the hen house went the goose, with two girls behind her.",
'S08':"Wren dived. Mira slipped. Hettie didn't even slow down.",
'S09':"They followed her goose prints all the way down to the old willow.",
'S10':"And in a hollow in its trunk, they found Hettie's secret treasure.",
'S11':"A teaspoon. A thimble. Three bottle tops. And the brass button.",
'S12':"But underneath it all lay an old letter, yellow with age.",
'S13':"On the front, in curly writing, was one name: Elias.",
'S14':"“That's Grandpa,” Mira breathed. “How long has this been here?”",
'S15':"But Wren wasn't looking at the name. She was staring at the red wax seal: a tiny apple tree.",
'S16':"Her hands began to shake.",
'S17':"“That seal is on Gran's old box,” she whispered. What does the letter say? Follow for part five.",
}
media={'S01':'media/S01_5s.mp4','S03':'clips/S03.mp4','S04':'clips/S04.mp4','S06':'clips/S06.mp4','S07':'clips/S07.mp4',
'S08':'clips/S08.mp4','S10':'clips/S10.mp4','S15':'clips/S15.mp4','S16':'media/S16_shake.mp4'}
fx={'S02':'dust','S05':'dust','S11':'dust','S12':'dust','S09':'snow','S13':'snow','S14':'snow','S17':'snow'}
move={'S09':'push_in','S12':'push_in','S11':'push_in','S14':'push_in','S17':'push_in','S13':'hold','S02':'hold','S05':'push_in'}
focus={'S09':[0.6,0.45],'S12':[0.5,0.62],'S11':[0.5,0.65],'S05':[0.4,0.62]}
keep={'S03','S06','S07','S08'}
# S01: only the first 5 s (after that both girls face the camera)
run(['-i','clips/S01.mp4','-t','5.0','-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-c:a','aac','media/S01_5s.mp4'])
# S16: the still with a small trembling camera, so her hands seem to shake
run(['-loop','1','-i','shots/S16.jpg','-t','4','-vf',"scale=1188:2112,crop=1080:1920:54+5*sin(t*31):96+4*sin(t*23+1),fps=30",
     '-c:v','libx264','-crf','16','-pix_fmt','yuv420p','media/S16_shake.mp4'])
run(['-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-i','media/S16_shake.mp4','-t','4','-c:v','copy','-c:a','aac','-shortest','media/S16_shake_a.mp4'])
media['S16']='media/S16_shake_a.mp4'
shots=[{'id':'FF','media':'clips/S10.mp4','trim':[3.6,5.4],
        'title':{'text':'What is hiding in the willow?','sub':'Willow Hill · Part 4','at':0.05,'dur':1.75,'y':0.22}}]
for n in sorted(T):
    a,b=T[n]
    run(['-ss',f'{a-0.12:.3f}','-to',f'{b+0.25:.3f}','-i',NARR,'-ac','1','-ar','48000',f'audio/lines/{n}.wav'])
    s={'id':n,'line':text[n],'audio':f'audio/lines/{n}.wav','media':media.get(n,f'shots/{n}.jpg')}
    if n in keep: s['keep_audio']=True
    if n in fx: s['fx']=fx[n]
    if n in move: s['move']=move[n]
    if n in focus: s['focus']=focus[n]
    shots.append(s)
shots[-1]['tail']=1.0
ep={'title':'Hettie and the Shiny Thing','formats':['vertical'],'fps':30,'voice':{'engine':'none'},
    'music':{'generate':'wistful','seed':7,'volume_db':0},'transition':'dissolve','subtitles':True,
    'finish':{'vignette':0.22,'warmth':0.04,'grain':4.0},'thumbnail':{'shot':'S07','text':'Hettie and the Shiny Thing'},
    'end_card':{'text':'Part 5 · Wednesday','sub':"Follow so you don't miss it",'duration':2.0},'shots':shots}
json.dump(ep,open('episode.json','w'),indent=1,ensure_ascii=False)
print('ok')
