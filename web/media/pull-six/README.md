# Pull for six

A 17-second 3D clip: a fast bowler runs in, seen from the high TV camera behind the bowler's arm, and the batter pulls a short ball into the crowd. Nothing in the game uses it yet.

- `pull-six.mp4` is the finished video, 1920×1080 with sound. Use this one on the phone.
- `index.html` is the live 3D version with pause, scrub and sound. It loads three.js 0.170 from jsDelivr, so it needs a connection.
- `audio.mp3` is the soundtrack. `make_audio.py` synthesises it, so there are no samples to license.

## Change the match

Teams, colours, names, shirt numbers and score sit in `MATCH` at the top of the script in `index.html`. The same names work in the URL: `index.html?batter=K.%20SMITH&batRuns=12`. The "FIFTY" strap only shows when the six takes the batter past 50.

## Render a new video

Needs Google Chrome and ffmpeg. A full render took about two minutes on an M3 Mac.

```sh
npm install --no-save playwright-core@1.58.0
MATCH='batter=K. SMITH&batRuns=12' node render.mjs video 60
node render.mjs stills 0,4.7,6.9,13    # single frames, for checking
```

If you change the timing in `index.html`, `render.mjs stills` prints the new cue times. Copy them into `make_audio.py` and run it (needs numpy).
