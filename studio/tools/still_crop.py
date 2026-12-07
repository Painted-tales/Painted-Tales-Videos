import subprocess, numpy as np
from PIL import Image
U='/mnt/user-data/uploads/'
B=[0.0,10.39,13.60,20.15,25.11,32.51,35.71,38.83,45.46,51.63,55.06,61.11,66.97,73.22,77.59,82.39,85.66,94.31]
names=['S01','S02','S03','S04','S05','S06','S07','S08','S09','S10','S11','S12','S13','S14','S15','S16','S17']
src={
'S01':('clip',U+'bae95d97-Girl_holding_glowing_silver_bell_8f126329.mp4',7.04),
'S02':('still',U+'5362b325-image.jpg',None),
'S03':('still',U+'4c2321a9-image.jpg',None),
'S04':('clip',U+'82caafe1-Mira_holds_glowing_bell_4c39956f.mp4',5.03),
'S05':('clip',U+'acd1c047-Goose_follows_walking_woman_86cd2915.mp4',6.04),
'S06':('still',U+'9d417507-image.jpg',None),
'S07':('still',U+'c0522c3d-image.jpg',None),
'S08':('still',U+'316927d9-image.jpg',None),
'S09':('still',U+'7da3a7b6-image.jpg',None),
'S10':('clip',U+'699af892-Hands_resting_on_dough_4a9f5d83.mp4',4.03),
'S11':('still',U+'e29b36c9-image.jpg',None),
'S12':('clip',U+'1d2fd725-Man_ringing_silver_bell_2f443083.mp4',6.04),
'S13':('still',U+'62eda59c-image.jpg',None),
'S14':('clip',U+'69b616e9-Snow_falling_over_farmhouse_73afe8f0.mp4',6.04),
'S15':('still',U+'807e6601-image.jpg',None),
'S16':('clip',U+'23bf0400-Child_brushing_snow_off_glove_aaeb2528.mp4',3.03),
'S17':('clip','/home/claude/out/S17_cropped.mp4',5.03),
}
def content_h(path):
    a=np.asarray(Image.open(path).convert('L')).astype(float); H=a.shape[0]; y=H
    while y>H*0.5:
        band=a[y-40:y]
        if band.std(axis=1).mean()<5 and band.mean()>200: y-=40
        else: break
    return y
def still_crop(path):
    W,_=Image.open(path).size; h=content_h(path); want=9/16
    if W/h>want:
        cw=int(h*want); return f"crop={cw}:{h}:{(W-cw)//2}:0"
    ch=int(W/want); return f"crop={W}:{ch}:0:0"
def run(args): subprocess.run(['ffmpeg','-v','error']+args+['-y'],check=True)
def _main():
    parts=[]
    for i,n in enumerate(names):
        slot=round(B[i+1]-B[i],3); kind,p,cd=src[n]; out=f'seg_{n}.mp4'
        enc=['-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-an']
        if kind=='still':
            nf=int(round(slot*24))
            vf=f"{still_crop(p)},scale=2160:3840:flags=lanczos,setsar=1,zoompan=z='min(zoom+0.0004,1.10)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={nf}:s=720x1280:fps=24"
            run(['-loop','1','-i',p,'-vf',vf,'-t',f'{slot:.3f}']+enc+[out])
        else:
            base=f"fps=24,scale=720:1280:flags=lanczos,setsar=1"
            if slot<=cd:
                run(['-i',p,'-vf',base,'-t',f'{slot:.3f}']+enc+[out])
            elif slot/cd<=1.25:
                run(['-i',p,'-vf',base+f",setpts={slot/cd:.4f}*PTS"]+enc+[out])
            else:
                pad=slot-cd
                run(['-i',p,'-vf',base+f",tpad=stop_mode=clone:stop_duration={pad:.3f}",'-t',f'{slot:.3f}']+enc+[out])
        parts.append(out)
    open('list2.txt','w').write(''.join(f"file '{q}'\n" for q in parts))
    run(['-f','concat','-safe','0','-i','list2.txt','-c','copy','visual2.mp4'])
    run(['-i','visual2.mp4','-i','/mnt/user-data/uploads/bcee71ff-Audio_Ep2_2.m4a','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-shortest','ep2_cut_v4.mp4'])
    print('ok')
if __name__=="__main__": _main()
