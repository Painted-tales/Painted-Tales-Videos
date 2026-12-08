import json, sys, subprocess
S='/root/.claude/skills/synced/d053fb95-97b5-4d71-917c-054e06c4d271_7db0e581-27e6-44bf-9086-71684ae83ce7/storybook-anime-studio/scripts'
sys.path.insert(0,S); import assemble as A
ep=A.load_episode('episode.json'); A.build_timeline(ep)
raw=json.load(open('episode.json'))
for s,r in zip(ep['shots'],raw['shots']):
    line=f"{s['id']} {s['kind']:5} start {s['_start']:6.2f} dur {s['_dur']:5.2f}"
    if s['kind']=='clip':
        cl=s['_cliplen']; line+=f" clip {cl:5.2f}"
        if s['_dur']>cl+0.05 and '--apply' in sys.argv:
            f=s['_dur']/cl*1.01; out=f"media/{s['id']}_slow.mp4"
            subprocess.run(['ffmpeg','-v','error','-y','-i',s['_path'],'-filter_complex',
              f"[0:v]setpts={f:.4f}*PTS,minterpolate=fps=30:mi_mode=blend[v];[0:a]atempo={max(0.5,1/f):.4f}[a]",
              '-map','[v]','-map','[a]','-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-c:a','aac',out],check=True)
            r['media']=out; line+=f"  -> slowed x{f:.2f}"
    print(line)
print('total',round(ep['_total'],2))
if '--apply' in sys.argv: json.dump(raw,open('episode.json','w'),indent=1,ensure_ascii=False)
