"""Render every graphic listed in episode.json "graphics" into mg/ (the names compose.py expects), skipping done ones.

  [SIZE=1080x1920] python3 mg_all.py [--force]          (run from the episode folder)

Each entry: {"scene": 12, "tpl": "kinetic", "word": "تكفي" | "at": 1.5, "dur": 2.6, ...template params...}
Params are everything except scene/tpl/at/word/nth/lead/dur. "dur": "scene" = the whole scene (cctv).
Runs 3 renders at a time.
"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
FPS = 25; SK = Path(__file__).resolve().parent
SIZE = os.environ.get('SIZE', '1920x1080'); W = Path(os.environ.get('WORK', 'parallax_real'))
FULL = {'stat', 'dots', 'timeline', 'quote', 'kinetic', 'board', 'chart'}
G = json.load(open('episode.json')).get('graphics', []); Path('mg').mkdir(exist_ok=True)
cuts = json.load(open(W / 'align.json'))['cuts'] if (W / 'align.json').exists() else None
def one(kg):
    k, g = kg; ext = 'mp4' if g['tpl'] in FULL else 'webm'; out = Path(f"mg/{g['scene']:02d}_{g['tpl']}_{k}.{ext}")
    if out.exists() and '--force' not in sys.argv: return
    d = g.get('dur', 2.6)
    if d == 'scene': d = (cuts[g['scene']] - cuts[g['scene'] - 1]) / FPS if cuts else 8
    par = {x: v for x, v in g.items() if x not in ('scene', 'tpl', 'at', 'word', 'nth', 'lead', 'dur')}
    r = subprocess.run(['python3', str(SK / 'mg.py'), g['tpl'], json.dumps(par, ensure_ascii=False), str(out), '--size', SIZE,
                        '--dur', f'{float(d):.2f}'], capture_output=True, text=True)
    print(('ok ' if r.returncode == 0 else 'FAILED ') + str(out), r.stderr[-300:] if r.returncode else '', flush=True)
with ThreadPoolExecutor(3) as ex: list(ex.map(one, enumerate(G)))
