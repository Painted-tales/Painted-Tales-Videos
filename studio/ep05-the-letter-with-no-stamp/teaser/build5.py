import subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
E3="/home/claude/painted-tales-videos/studio/ep03-the-footprints-in-the-snow/shots/"
FPS=30; W,H=1080,1920
SLOW=1.5
# same cut lengths as the Episode 2 teaser, so its sound design (audio2L.wav) fits
E3="/home/claude/painted-tales-videos/studio/ep03-the-footprints-in-the-snow/shots/"
E4="/home/claude/painted-tales/painted-tales-videos/studio/ep04-hettie-and-the-shiny-thing/"
E5="/home/claude/ep5studio/"
segs=[
 ("a1", E4+"clips/S15.mp4", 1.0, 0.70, 1.15, 1.30, 0.50, 0.45),  # recap: Wren stares at the seal
 ("a2", E4+"shots/S13.jpg", 0,   0.70, 1.10, 1.25, 0.50, 0.45),  # the letter to Elias
 ("a3", E4+"shots/S17.jpg", 0,   0.90, 1.15, 1.45, 0.50, 0.40),  # "That seal is on Gran's old box"
 ("b", None,0,0.08),
 ("c", E5+"clips/S03.mp4", 1.2, 0.60, 1.10, 1.20, 0.50, 0.55),  # Hettie yanks the string
 ("d", E5+"clips/S03.mp4", 2.4, 0.55, 1.05, 1.15, 0.45, 0.45),  # letters burst
 ("e", E5+"shots/S05.jpg", 0,   0.55, 1.05, 1.20, 0.50, 0.50),  # every seal the same
 ("f", None,0,0.10),
 ("g", E5+"clips/S12.mp4", 3.0, 0.72, 1.05, 1.15, 0.50, 0.40),  # Grandpa's glistening eyes
 ("h", None,0,0.08),
 ("i", E5+"clips/S16.mp4", 0.6, 0.55, 1.10, 1.25, 0.50, 0.45),  # click: the keys lock
 ("j", E5+"shots/S17.jpg", 0,   1.10, 1.15, 1.70, 0.62, 0.42),  # a lantern on the hill
 ("k", None,0,0.27),
]
files=[]
for s in segs:
    n=s[0]; out=f"seg/{n}.mp4"; files.append(out)
    if s[1] is None:
        subprocess.run(["ffmpeg","-v","error","-y","-f","lavfi","-i",f"color=black:s={W}x{H}:r={FPS}","-t",str(s[3]*SLOW),"-pix_fmt","yuv420p","-c:v","libx264","-crf","14",out],check=True); continue
    _,src,st,d,z0,z1,fx,fy=s; d=d*SLOW; nfr=round(d*FPS)
    z=f"{z0}+({z1}-{z0})*on/{max(1,nfr-1)}"
    zp=f"zoompan=z='{z}':x='(iw-iw/zoom)*{fx}':y='(ih-ih/zoom)*{fy}':d=1:s={W}x{H}:fps={FPS}"
    pre=f"scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W*2}:{H*2},setsar=1"
    if src.endswith((".jpg",".png")):
        cmd=["ffmpeg","-v","error","-y","-loop","1","-framerate",str(FPS),"-t",str(d),"-i",src,"-vf",f"{pre},{zp}","-frames:v",str(nfr)]
    else:
        cmd=["ffmpeg","-v","error","-y","-ss",str(st),"-i",src,"-an","-vf",f"fps={FPS},{pre},{zp}","-frames:v",str(nfr)]
    subprocess.run(cmd+["-pix_fmt","yuv420p","-c:v","libx264","-crf","14",out],check=True)
# title card, like Episode 2's: dark blue glow, Baskerville, gold "COMING SOON"
yy,xx=np.mgrid[0:H,0:W]; r=np.sqrt(((xx-W/2)/(W*0.55))**2+((yy-H*0.49)/(H*0.30))**2)
g=np.clip(1-r,0,1)**1.6
bg=np.stack([3+26*g,4+30*g,8+40*g],-1).astype(np.uint8); bg=Image.fromarray(bg)
B="/usr/share/fonts/truetype/freefont/FreeSerif.ttf"
f1=ImageFont.truetype(B,46); f2=ImageFont.truetype(B,104); f3=ImageFont.truetype(B,58)
def sp(t,n): return (" "*n).join(t)
def layer(draw_fn):
    im=Image.new("RGBA",(W,H),(0,0,0,0)); draw_fn(ImageDraw.Draw(im)); return im
def ctext(d,y,t,f,fill):
    w=d.textlength(t,font=f); d.text(((W-w)/2,y),t,font=f,fill=fill)
title=layer(lambda d:(ctext(d,700,"WILLOW HILL · PART 5".replace(""," ").strip(),f1,(205,208,215,255)),
                      ctext(d,770,"THE LETTER WITH",f2,(238,234,226,255)),ctext(d,890,"NO STAMP",f2,(238,234,226,255))))
sub=layer(lambda d:(d.line([(450,1040),(630,1040)],fill=(196,170,112,255),width=2),
                    ctext(d,1075,sp("COMING",1)+"   "+sp("SOON",1),f3,(214,192,138,255))))
n=round(1.7*FPS)
for i in range(n):
    t=i/FPS; im=bg.copy().convert("RGBA")
    a=min(1,t/0.35); b=min(1,max(0,(t-0.60)/0.3))
    im=Image.alpha_composite(im,Image.blend(Image.new("RGBA",(W,H),(0,0,0,0)),title,a))
    im=Image.alpha_composite(im,Image.blend(Image.new("RGBA",(W,H),(0,0,0,0)),sub,b))
    im.convert("RGB").save(f"card/{i:03d}.png")
subprocess.run(["ffmpeg","-v","error","-y","-framerate",str(FPS),"-i","card/%03d.png","-pix_fmt","yuv420p","-c:v","libx264","-crf","14","seg/z.mp4"],check=True)
files.append("seg/z.mp4")
open("list.txt","w").write("".join(f"file '{f}'\n" for f in files))
subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i","list.txt","-c","copy","body_raw.mp4"],check=True)
gr="eq=contrast=1.12:brightness=-0.035:saturation=1.05,colorbalance=bs=0.04:bm=0.02,vignette=PI/4.2,noise=alls=7:allf=t"
# grade only the picture part, not the card
body=sum(s[3] for s in segs)*SLOW
subprocess.run(["ffmpeg","-v","error","-y","-i","body_raw.mp4","-i","mix.wav",
 "-filter_complex",f"[0:v]split[a][b];[a]trim=0:{body},setpts=PTS-STARTPTS,{gr}[p];[b]trim=start={body},setpts=PTS-STARTPTS[c];[p][c]concat=n=2:v=1:a=0[v]",
 "-map","[v]","-map","1:a","-shortest","-c:v","libx264","-preset","slow","-crf","22","-maxrate","6M","-bufsize","12M","-pix_fmt","yuv420p","-r","30","-c:a","aac","-b:a","192k","-ar","48000","-movflags","+faststart","teaser-ep05-the-letter-with-no-stamp.mp4"],check=True)
print("ok", body, n)
