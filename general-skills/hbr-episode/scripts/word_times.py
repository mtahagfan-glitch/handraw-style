"""Accurate word times for a recording: Whisper on short windows cut at the speaker's own pauses, with DTW timing.

  python3 word_times.py [real/voice16k.wav] [real/stt.json]        (run from the episode folder; resumable, ~1/2 real time)

Whisper over a long file squeezes or drifts words by up to a second (episode 14: 70 words), and cuts, captions and
picture changes all land on these times. Windows of 12-26 s that start and end in silence keep it honest.
Uses the whisper.cpp that `npx hyperframes transcribe` installs (run that once first).
"""
import json, re, subprocess, sys, numpy as np
from pathlib import Path
SRC = sys.argv[1] if len(sys.argv) > 1 else 'real/voice16k.wav'; OUT = sys.argv[2] if len(sys.argv) > 2 else 'real/stt.json'
H = Path.home() / '.cache/hyperframes/whisper'; T = Path(OUT).with_suffix('.parts'); T.mkdir(exist_ok=True)
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', SRC, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout, '<i2')
r = 20 * np.log10(np.sqrt(((x[:len(x) // 160 * 160].reshape(-1, 160) / 32768) ** 2).mean(1)) + 1e-9); q = r < np.percentile(r, 50) - 12
runs, s = [], None
for i, v in enumerate(np.append(q, False)):
    if v: s = i if s is None else s
    elif s is not None: runs.append((s / 100, i / 100)); s = None
total = len(x) / 16000; cut = [0.0]
while total - cut[-1] > 26:
    c = [(b - a, (a + b) / 2) for a, b in runs if cut[-1] + 12 < (a + b) / 2 < cut[-1] + 26]
    cut.append(max(c)[1])                                  # the longest pause inside the window
cut.append(total); W = []
for k, (a, b) in enumerate(zip(cut, cut[1:])):
    p = T / f'{k:03d}'; js = Path(f'{p}.json')
    if not js.exists():
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{a:.2f}', '-t', f'{b - a:.2f}', '-i', SRC, '-ac', '1', '-ar', '16000', f'{p}.wav'], check=True)
        subprocess.run([str(H / 'whisper.cpp/build/bin/whisper-cli'), '-m', str(H / 'models/ggml-medium.bin'), '-l', 'ar', '-t', '4', '--dtw', 'medium',
                        '-nfa', '-ojf', '-of', str(p) + '.tmp', '-f', f'{p}.wav'], capture_output=True, check=True)
        Path(f'{p}.tmp.json').rename(js)
    seg = []
    for g in json.loads(js.read_bytes().decode('utf8', 'replace'))['transcription']:
        for t in g['tokens']:
            if t['text'].startswith('[_'): continue
            s = a + (t['t_dtw'] / 100 if t.get('t_dtw', -1) >= 0 else t['offsets']['from'] / 1000)
            if t['text'].startswith(' ') or not seg: seg.append([t['text'].strip(), s])
            else: seg[-1][0] += t['text']
    out, pre = [], None                                     # Whisper writes a lone «و» before some words: join it to its word
    for t, s in seg:
        if t == 'و': pre = s; continue
        out.append([('و' + t, pre) if pre is not None else (t, s)][0]); pre = None
    W += out; print(f'{k:03d} {a:.1f}-{b:.1f}', ' '.join(t for t, _ in out), flush=True)
words = []
for k, (t, s) in enumerate(W):
    if re.match(r'^\d+\.$', t) or not t: continue
    s = min(s, total); e = W[k + 1][1] if k + 1 < len(W) else total
    hit = next((a for a, b in runs if b - a > .15 and a > s + .08 and a < e), None)   # the word ends where the sound does
    words.append({'type': 'word', 'text': t, 'start': round(s, 2), 'end': round(max(s + .05, min(e, hit or e, s + 1.6)), 2)})
json.dump({'words': words}, open(OUT, 'w'), ensure_ascii=False); print(len(words), 'words')
