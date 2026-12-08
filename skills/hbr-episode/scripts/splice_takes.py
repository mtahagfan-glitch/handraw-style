"""Stitch a pickup recording (missing scenes) into the main take, in script order.

  python3 splice_takes.py plan.json        (run from the episode folder)

plan.json:
{
  "main":   {"audio": "real/raw.m4a", "stt": "real/stt.json", "scenes": "scenes_v1.json"},   # what the main take reads
  "pickup": {"audio": "real/add.m4a", "stt": "real/stt_add.json", "scenes": "scenes.json"},  # says "مشهد ..." before each
  "order": [["main", 1], ["main", 2], ["main", 3], ["pickup", 4], ...]                   # final order of pieces
}
Main pieces are numbered by the main take's own scenes; pickup pieces by the number the owner said.
Writes real/raw.m4a.orig (backup, once) and replaces real/raw.m4a + real/stt.json with the stitched take,
so align_real.py runs unchanged afterwards. Cuts fall in the middle of the silence between scenes.
"""
import json, re, difflib, subprocess, sys, shutil, os
from pathlib import Path

P = json.load(open(sys.argv[1]))
_NUM = {'واحد': 1, 'اثنين': 2, 'ثلاثة': 3, 'ثلاث': 3, 'أربعة': 4, 'اربعة': 4, 'أربع': 4, 'خمسة': 5, 'خمس': 5, 'ستة': 6, 'ست': 6,
       'سبعة': 7, 'سبع': 7, 'ثمانية': 8, 'ثمان': 8, 'تسعة': 9, 'تسع': 9, 'عشرة': 10, 'عشر': 10}

def norm(t):
    t = re.sub(r'[ً-ْـ]', '', t); t = re.sub(r'[^\w؀-ۿ]', '', t)
    return t.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه')


def words(p):
    # Whisper sometimes prints its own sentence numbers ("4.", "13.") as words: drop them
    return [w for w in json.load(open(p))['words'] if w.get('type', 'word') == 'word' and not re.fullmatch(r'\d+\.', w['text'].strip())]

def cuts(ws, scenes, dur):
    """scenes: [(number, text)] in the order they were read -> {number: (t0, t1)} cut in the silences between them"""
    sw = [(norm(x), n) for n, t in scenes for x in t.split() if norm(x)]
    sm = difflib.SequenceMatcher(None, [x[0] for x in sw], [norm(w['text']) for w in ws], autojunk=False)
    span = {}
    for a, b, k in sm.get_matching_blocks():
        for i in range(k):
            n, w = sw[a + i][1], ws[b + i]
            s0, s1 = span.get(n, (w['start'], w['end'])); span[n] = (min(s0, w['start']), max(s1, w['end']))
    ks = [n for n, _ in scenes if n in span]
    missing = [n for n, _ in scenes if n not in span]
    if missing: print('  not found in take:', missing)
    out = {}
    for j, n in enumerate(ks):
        lo = max(0.0, span[n][0] - 0.25) if j == 0 else (span[ks[j - 1]][1] + span[n][0]) / 2
        hi = min(dur, span[n][1] + 0.4) if j == len(ks) - 1 else (span[n][1] + span[ks[j + 1]][0]) / 2
        out[n] = (lo, hi)
    return out

def dur(p): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))

mw = words(P['main']['stt']); msc = json.load(open(P['main']['scenes']))
mcut = cuts(mw, [(i, s['ar']) for i, s in enumerate(msc, 1)], dur(P['main']['audio']))
pw = words(P['pickup']['stt']); full = json.load(open(P['pickup']['scenes']))
pick = [n for src, n in P['order'] if src == 'pickup']        # read in this order
pcut = cuts(pw, [(n, full[n - 1]['ar']) for n in pick], dur(P['pickup']['audio']))
for n in pick:
    if n in pcut: print(f'  pickup scene {n}: {pcut[n][0]:.1f}-{pcut[n][1]:.1f}s')
skip_idx = set()

# stitch
def lufs(p):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])
# two sessions are rarely recorded at the same level (black-stone: pickup was 6 dB louder): match the pickup to the main take
GAIN = {'main': 0.0, 'pickup': round(lufs(P['main']['audio']) - lufs(P['pickup']['audio']), 2)}
print('pickup gain', GAIN['pickup'], 'dB')
tmp = Path('real/splice_tmp'); tmp.mkdir(exist_ok=True)
parts, out_words, t = [], [], 0.0
for k, (src, n) in enumerate(P['order']):
    if src == 'main': a, (lo, hi), ws = P['main']['audio'], mcut[n], mw
    else:
        if n not in pcut: sys.exit(f'pickup scene {n} not found (markers {sorted(pcut)})')
        a, (lo, hi), ws = P['pickup']['audio'], pcut[n], pw
    f = tmp / f'{k:03d}.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{lo:.3f}', '-to', f'{hi:.3f}', '-i', a, '-ar', '48000', '-ac', '1',
                    '-af', f'volume={GAIN[src]}dB,afade=t=in:d=0.02,areverse,afade=t=in:d=0.04,areverse', str(f)], check=True)
    for w in ws:
        if lo <= w['start'] < hi and not (src == 'pickup' and ws.index(w) in skip_idx):
            out_words.append({'type': 'word', 'text': w['text'], 'start': round(t + w['start'] - lo, 3), 'end': round(t + w['end'] - lo, 3)})
    parts.append(f); t += hi - lo
lst = tmp / 'list.txt'; lst.write_text(''.join(f"file '{p.resolve()}'\n" for p in parts))
if not Path('real/raw.m4a.orig').exists(): shutil.copy('real/raw.m4a', 'real/raw.m4a.orig')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(lst), '-c:a', 'aac', '-b:a', '192k', 'real/stitched.m4a'], check=True)
shutil.copy('real/stitched.m4a', 'real/raw.m4a')
if not Path('real/stt_main.json').exists(): shutil.copy(P['main']['stt'], 'real/stt_main.json')
json.dump({'words': out_words}, open('real/stt.json', 'w'), ensure_ascii=False)
print(f'stitched {len(parts)} pieces, {t:.1f} s -> real/raw.m4a, real/stt.json')
