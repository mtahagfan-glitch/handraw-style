"""Put the moving shots and the motion graphics into the rendered parallax scenes.

  WORK=$PWD/parallax_real python3 compose.py [first last]       (run from the episode folder)

Reads  : <WORK>/video/NN.mp4 (parallax renders, exact frame counts), episode.json
         "motion":   [{"scene": 2, "file": "flow/02.mp4", "at": 0, "len": 4.0}]           seconds inside the scene
                     or {"scene": 2, "file": ..., "word": "تحط", "lead": 0.5, "len": 7.85}: clip starts on that word
         "graphics": [{"scene": 18, "at": 1.5, "tpl": "dots", "dur": 4.5, ...}]          files in mg/ (from mg_all.py),
                     or {"scene": 25, "word": "تكفي", "tpl": "kinetic", ...}: lands on that spoken word
                     named mg/<NN>_<tpl>_<index in the list>.(mp4|webm)
Writes : <WORK>/video_comp/NN.mp4, same frame count as the parallax scene, then assemble with
         VDIR=video_comp python3 pipeline.py assemble <audio>
Moving shots and full-card graphics dissolve in and out (0.3 s); transparent overlays sit on top;
scenes with a cctv overlay are also graded (desaturated, grain) so they read as surveillance footage.
"""
import json, os, subprocess, sys

import difflib, re as _re
def _n(t):
    t = _re.sub('[\u064B-\u0652\u0640«».,،؟?!:]', '', t)
    return t.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ة', 'ه').replace('ى', 'ي').replace('غ', 'ج')
def same_word(a, b):
    """script word vs Whisper word: tolerant of spelling (تشونغ/تشونج, الطبقة/الطبق)"""
    a, b = _n(a), _n(b)
    return a == b or (min(len(a), len(b)) >= 3 and (a in b or b in a)) or difflib.SequenceMatcher(None, a, b).ratio() >= 0.75
from pathlib import Path

FPS = 25; WORK = Path(os.environ.get('WORK', 'parallax_real')); OUT = WORK / 'video_comp'; OUT.mkdir(exist_ok=True)
ep = json.load(open('episode.json')); G = ep.get('graphics', []); M = ep.get('motion', [])
FULL = {'stat', 'dots', 'timeline', 'quote', 'kinetic', 'board', 'chart'}
n_sc = len(json.load(open('scenes.json')))
AL = json.load(open(WORK / 'align.json'))

def anchor(g):
    """seconds into the scene: "at" as given, or "word" (+ optional "nth" occurrence inside the scene, "lead"
    seconds before it, default 0.15) so a beat lands on the spoken word without timing it by hand"""
    if 'word' not in g: return float(g.get('at', 0))
    s0 = AL['cuts'][g['scene'] - 1] / FPS; s1 = AL['cuts'][g['scene']] / FPS
    hits = [w['start'] for w in AL['words'] if s0 - 0.1 <= w['start'] < s1 and same_word(g['word'], w['text'])]
    if not hits: print('word not found', g['word'], 'in scene', g['scene']); return float(g.get('at', 0))
    return max(0.0, hits[min(g.get('nth', 1), len(hits)) - 1] - s0 - g.get('lead', 0.15))
first, last = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (1, n_sc)

def frames(p):
    return int(subprocess.check_output(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0', '-show_entries',
                                        'stream=nb_read_packets', '-of', 'csv=p=0', str(p)]).decode().strip().strip(','))
PLACED = []   # what landed where, for qa_frames.py
for s in range(first, last + 1):
    base = WORK / 'video' / f'{s:02d}.mp4'; out = OUT / f'{s:02d}.mp4'
    n = frames(base); dur = n / FPS
    VW, VH = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                                      '-of', 'csv=p=0', str(base)]).decode().strip().split(',')[:2]   # vertical shorts are 1080x1920
    mot = [m for m in M if m['scene'] == s and Path(m['file']).exists()]
    gr = [(k, g) for k, g in enumerate(G) if g['scene'] == s]
    out.unlink(missing_ok=True)   # may be a hard link to the render from an earlier run: writing into it would destroy the render
    if not mot and not gr:
        os.link(base, out); continue
    inp = ['-i', str(base)]; f = '[0:v]setpts=PTS-STARTPTS,format=yuv420p'
    if any(g['tpl'] == 'cctv' for _, g in gr): f += ',hue=s=0.35,noise=alls=10:allf=t'
    f += '[v0];'; cur = 'v0'; i = 1
    for m in mot:
        at = min(anchor(m), max(0.0, dur - float(m['len'])))   # "word" works here too; keep the whole clip inside
        ln = min(float(m['len']), dur - at)
        hold = f",tpad=stop_mode=clone:stop_duration={dur - at - ln:.2f}" if m.get('hold') and at + ln < dur - 0.05 else ''
        if hold: ln = dur - at   # "hold": true keeps the clip's last frame to the scene's end (no jump back to the still)
        PLACED.append({'scene': s, 'kind': 'flow', 'what': Path(m['file']).name, 'at': round(at, 2), 'len': round(ln, 2)})
        fo = f",fade=t=out:st={ln-0.3:.2f}:d=0.3:alpha=1" if at + ln < dur - 0.05 else ''
        fi = ",fade=t=in:st=0:d=0.3:alpha=1" if at > 0.05 else ''
        inp += ['-i', m['file']]
        f += (f"[{i}:v]scale={VW}:{VH}:force_original_aspect_ratio=increase:flags=lanczos,crop={VW}:{VH},fps={FPS},trim=0:{float(m['len']):.2f},setpts=PTS-STARTPTS{hold},format=yuva420p{fi}{fo},"
              f"setpts=PTS+{at:.2f}/TB[m{i}];[{cur}][m{i}]overlay=eof_action=pass:format=auto[c{i}];"); cur = f'c{i}'; i += 1
    for k, g in gr:
        ext = 'mp4' if g['tpl'] in FULL else 'webm'; p = Path(f"mg/{s:02d}_{g['tpl']}_{k}.{ext}")
        if not p.exists(): print('missing', p); continue
        at = anchor(g); d = float(g.get('dur', 2.6)) if g.get('dur') != 'scene' else dur
        PLACED.append({'scene': s, 'kind': g['tpl'], 'what': g.get('word', ''), 'at': round(at, 2), 'len': round(min(d, dur - at), 2)})
        if ext == 'webm':
            inp += ['-c:v', 'libvpx-vp9', '-i', str(p)]; pre = f"[{i}:v]format=yuva420p,"
        else:
            inp += ['-i', str(p)]; pre = f"[{i}:v]format=yuva420p,fade=t=in:st=0:d=0.25:alpha=1,fade=t=out:st={d-0.3:.2f}:d=0.3:alpha=1,"
        f += f"{pre}setpts=PTS-STARTPTS+{at:.2f}/TB[g{i}];[{cur}][g{i}]overlay=eof_action=pass:format=auto[c{i}];"; cur = f'c{i}'; i += 1
    f += f"[{cur}]tpad=stop_mode=clone:stop=-1,trim=end_frame={n},setpts=PTS-STARTPTS,format=yuv420p[v]"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *inp, '-filter_complex', f, '-map', '[v]', '-r', str(FPS), '-an',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', str(out)], check=True)
    assert frames(out) == n, (s, frames(out), n)
    print(f'scene {s:02d}: {len(mot)} moving, {len(gr)} graphics', flush=True)

pf = OUT / 'placements.json'
old = [x for x in (json.load(open(pf)) if pf.exists() else []) if not first <= x['scene'] <= last]
json.dump(sorted(old + PLACED, key=lambda x: (x['scene'], x['at'])), open(pf, 'w'), ensure_ascii=False, indent=1)
