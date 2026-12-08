import subprocess, os
E="/home/claude/painted-tales-videos/studio/ep02-the-silver-bell/shots/"
FPS=30; W,H=1080,1920
# (name, src, start, dur, z0, z1, fx, fy)
E1="/home/claude/painted-tales-videos/studio/ep01-the-apple-box/shots/"
segs=[
 ("a1", E1+"S14.mp4", 3.30, 0.70, 1.15, 1.30, 0.45, 0.45),  # the key turns, the lock clicks open
 ("a2", E1+"S17.mp4", 1.60, 0.70, 1.10, 1.25, 0.50, 0.45),  # she lifts the lid, light on her face
 ("a3", E1+"S16.mp4", 3.30, 0.90, 1.15, 1.40, 0.55, 0.45),  # the bell rings by itself
 ("b", None,        0,   0.08),
 ("c", E+"S04.mp4", 3.6, 0.60, 1.10, 1.20, 0.70, 0.45),
 ("d", E+"S05.mp4", 4.6, 0.55, 1.25, 1.33, 0.60, 0.55),
 ("e", E+"S08.jpg", 0,   0.55, 1.05, 1.17, 0.45, 0.45),
 ("f", None,        0,   0.10),
 ("g", E+"S10.mp4", 1.0, 0.72, 1.10, 1.22, 0.45, 0.45),
 ("h", None,        0,   0.08),
 ("i", E+"S14.mp4", 2.2, 0.55, 1.10, 1.16, 0.45, 0.45),
 ("j", E+"S15.jpg", 0,   1.10, 1.2, 1.9, 0.50, 0.92),
 ("k", None,        0,   0.27),
]
files=[]
for s in segs:
    n=s[0]; out=f"seg2/{n}.mp4"; files.append(out)
    if s[1] is None:
        subprocess.run(["ffmpeg","-v","error","-y","-f","lavfi","-i",f"color=black:s={W}x{H}:r={FPS}","-t",str(s[3]),"-pix_fmt","yuv420p","-c:v","libx264","-crf","14",out],check=True); continue
    _,src,st,d,z0,z1,fx,fy=s
    nfr=round(d*FPS)
    z=f"{z0}+({z1}-{z0})*on/{max(1,nfr-1)}"
    zp=f"zoompan=z='{z}':x='(iw-iw/zoom)*{fx}':y='(ih-ih/zoom)*{fy}':d=1:s={W}x{H}:fps={FPS}"
    pre=f"scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W*2}:{H*2},setsar=1"
    if src.endswith(".jpg"):
        cmd=["ffmpeg","-v","error","-y","-loop","1","-framerate",str(FPS),"-t",str(d),"-i",src,"-vf",f"{pre},{zp}","-frames:v",str(nfr)]
    else:
        cmd=["ffmpeg","-v","error","-y","-ss",str(st),"-i",src,"-an","-vf",f"fps={FPS},{pre},{zp}","-frames:v",str(nfr)]
    subprocess.run(cmd+["-pix_fmt","yuv420p","-c:v","libx264","-crf","14",out],check=True)
open("list2.txt","w").write("".join(f"file '{f}'\n" for f in files))
subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i","list2.txt","-c","copy","body2_raw.mp4"],check=True)
# trailer grade: a little darker and cooler, more contrast, vignette, grain
g="eq=contrast=1.12:brightness=-0.035:saturation=1.05,colorbalance=bs=0.04:bm=0.02,vignette=PI/4.2,noise=alls=7:allf=t"
subprocess.run(["ffmpeg","-v","error","-y","-i","body2_raw.mp4","-vf",g,"-pix_fmt","yuv420p","-c:v","libx264","-crf","14","body2.mp4"],check=True)
t=sum(s[3] for s in segs); print("body",round(t,2))
# cut times for the sound design
c=0;cuts=[]
for s in segs: cuts.append((s[0],round(c,3))); c+=s[3]
print(cuts)
