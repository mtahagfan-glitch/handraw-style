"""Pre-delivery look: frames from the places a film breaks, on labelled contact sheets.

python3 qa_frames.py <work dir> <video> [out dir]      e.g.  qa_frames.py parallax_real parallax_real_25d.mp4 qa

Looks at: the first and last frame, both sides of every scene join, the first and last frames of every Flow clip
(and just after it ends), and every graphic as it lands, at its middle and just before it leaves. Times come from
<work>/video_comp/placements.json (written by compose.py) and the scene lengths, so run it on the body video that
starts at scene 1 (parallax_real_25d.mp4), not on a file with the intro or a short's title card in front.
Then LOOK at every sheet: text cut at a frame edge, text over the captions, a half-frame clip, a frozen or black
frame at a join, a wrong face. Fix, re-render, run again.
"""
import json, subprocess, sys
from pathlib import Path

W = Path(sys.argv[1]); video = sys.argv[2]; out = Path(sys.argv[3] if len(sys.argv) > 3 else 'qa'); out.mkdir(exist_ok=True)
FPS = 25

def nframes(p):
    return int(subprocess.check_output(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0', '-show_entries',
                                        'stream=nb_read_packets', '-of', 'csv=p=0', str(p)]).decode().strip().strip(','))

vdir = W / 'video_comp' if (W / 'video_comp').exists() else W / 'video'
scenes = sorted(vdir.glob('[0-9][0-9].mp4'))
start, t = {}, 0.0
for p in scenes:
    start[int(p.stem)] = t; t += nframes(p) / FPS
total = float(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=duration', '-of', 'csv=p=0', video]).decode().strip().strip(','))   # the sound can run a little longer than the picture

pts = [(0.04, 'first frame'), (total - 0.08, 'last frame')]
for s, t0 in start.items():
    if t0 > 0:
        pts += [(t0 - 0.12, f'join {s - 1:02d}|{s:02d} before'), (t0 + 0.12, f'join {s - 1:02d}|{s:02d} after')]
pf = vdir / 'placements.json'
for x in (json.load(open(pf)) if pf.exists() else []):
    t0 = start.get(x['scene'], 0) + x['at']; L = x['len']; tag = f"s{x['scene']:02d} {x['kind']}"   # drawtext can't shape Arabic, so no anchor word in the label
    if x['kind'] == 'flow':
        pts += [(t0 + 0.1, tag + ' start'), (t0 + L / 2, tag + ' mid'), (t0 + L - 0.15, tag + ' end'), (t0 + L + 0.3, tag + ' after')]
    else:
        pts += [(t0 + 0.45, tag + ' in'), (t0 + L / 2, tag + ' mid'), (t0 + L - 0.4, tag + ' out')]
pts = sorted((min(max(0.0, a), total - 0.05), b) for a, b in pts)

tiles = []
for k, (ts, label) in enumerate(pts):
    f = out / f'f{k:03d}.jpg'
    txt = f"{ts:6.2f}s  {label}".replace(':', r'\:').replace("'", '')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{ts:.2f}', '-i', video, '-frames:v', '1', '-vf',
                    f"scale=-2:480,pad=iw:ih+26:0:26:black,drawtext=text='{txt}':x=4:y=6:fontsize=14:fontcolor=white", str(f)], check=True)
    tiles.append(f)
vw, vh = map(int, subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', video]).decode().strip().split(',')[:2])
per = 10 if vh > vw else 4
for i in range(0, len(tiles), per):
    grp = tiles[i:i + per]; n = len(grp)
    args = sum((['-i', str(g)] for g in grp), [])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *args, '-filter_complex',
                    ''.join(f'[{j}]' for j in range(n)) + f'hstack={n}' if n > 1 else 'null', str(out / f'sheet_{i // per + 1:02d}.jpg')], check=True)
for f in tiles: f.unlink()
print(f'{len(pts)} frames on {(len(pts) + per - 1) // per} sheets in {out}/  — look at every one before delivery')
