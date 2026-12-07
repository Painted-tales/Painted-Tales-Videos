# Episode tools (used for Episode 2; copy and adjust paths for each episode)

Setup in a new chat: `pip install --break-system-packages soundfile pyloudnorm pocketsphinx`,
clone this repo, and use the storybook-anime-studio skill's scripts (assemble.py, music.py).

1. `align.py` — forced alignment of the narration against the script (pocketsphinx). Writes word times; check the word count matches.
2. `prep_episode.py` — cuts the narration into one WAV per shot (from each shot's first word), crops stills to 9:16
   (uses `still_crop` from still_crop.py), writes episode.json (hook title, end card, fx, keep_audio).
   Edit the `first` word indices, `text`, `media`, `fx`, `keep` and the hook/end card for each episode.
3. `stretch_clips.py` — dry-runs the timeline; with `--apply` slows any clip shorter than its shot (no frozen frames).
4. `python assemble.py episode.json` — renders. Then add extra sounds to mix.wav if needed and encode:
   `ffmpeg -i out/<slug>_vertical.mp4 -i mix.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 22 -maxrate 4.5M -bufsize 9M -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -movflags +faststart epNN-<slug>.mp4`
Full method: the Project doc "Episode editing method".
