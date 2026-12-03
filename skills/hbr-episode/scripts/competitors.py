"""Study what works for other channels in our niche: their best videos, titles, hooks and pace, from YouTube's own
subtitles. No login, no API key, no credits: yt-dlp only.

python3 competitors.py --search "قصص حقيقية غامضة" [--search "..."] [--top 12] [--out research/competitors]
python3 competitors.py --channel https://www.youtube.com/@SomeChannel [--top 10]
python3 competitors.py --video URL [--video URL ...]

Writes <out>/report.md (table + the first ~35 s of each video as said, words a minute, questions asked, title shape)
and <out>/subs/<id>.txt (the full transcript with times). Read the report, then write the lessons for the owner:
which hooks open the strongest videos, what the titles promise, how long and how fast they run, what they never do.
Shorts are kept apart from long videos (they behave differently).
"""
import argparse, json, re, subprocess, sys, datetime, time
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument('--search', action='append', default=[]); ap.add_argument('--channel', action='append', default=[])
ap.add_argument('--video', action='append', default=[]); ap.add_argument('--top', type=int, default=12)
ap.add_argument('--per-search', type=int, default=30); ap.add_argument('--out', default='research/competitors')
ap.add_argument('--lang', default='ar')
a = ap.parse_args()
out = Path(a.out); (out / 'subs').mkdir(parents=True, exist_ok=True)

def ytj(args):
    r = subprocess.run(['yt-dlp', '--no-warnings', '-J', *args], capture_output=True, text=True, timeout=600)
    return json.loads(r.stdout) if r.returncode == 0 and r.stdout.strip() else None

# 1. candidates
cands = {}
for q in a.search:
    j = ytj(['--flat-playlist', f'ytsearch{a.per_search}:{q}'])
    for e in (j or {}).get('entries', []) or []:
        cands[e['id']] = e
for ch in a.channel:
    for tab in ('/videos', '/shorts'):
        j = ytj(['--flat-playlist', '--playlist-end', '60', ch.rstrip('/') + tab])
        for e in (j or {}).get('entries', []) or []:
            cands[e['id']] = e
for v in a.video:
    m = re.search(r'(?:v=|youtu\.be/|shorts/)([\w-]{11})', v)
    if m: cands[m.group(1)] = {'id': m.group(1)}
if not cands: sys.exit('nothing found')

# 2. full metadata for the candidates (views, date, duration, channel), keep the best by views a day
# From cloud servers YouTube's default web client often answers "Sign in to confirm you're not a bot".
# The embedded-player client still returns metadata and captions without a login (tested Dec 2026).
CLIENTS = ('web_embedded', 'mweb')
def meta(i):
    for c in CLIENTS:
        time.sleep(1.5)
        j = ytj(['--skip-download', '--ignore-no-formats-error', '--extractor-args', f'youtube:player_client={c}', f'https://www.youtube.com/watch?v={i}'])
        if j: return j
rows = []
pre = sorted(cands.values(), key=lambda e: -(e.get('view_count') or 0))[: max(a.top * 2, a.top)]
today = datetime.date.today()
for e in pre:
    m = meta(e['id'])
    if not m: continue
    d = m.get('upload_date'); age = max(1, (today - datetime.datetime.strptime(d, '%Y%m%d').date()).days) if d else None
    rows.append({'id': m['id'], 'title': m.get('title', ''), 'channel': m.get('channel', ''), 'views': m.get('view_count') or 0,
                 'likes': m.get('like_count') or 0, 'comments': m.get('comment_count') or 0, 'dur': m.get('duration') or 0,
                 'date': d or '', 'vpd': (m.get('view_count') or 0) / age if age else 0,
                 'short': (m.get('duration') or 0) <= 180 and (m.get('height') or 0) >= (m.get('width') or 1),
                 'url': m.get('webpage_url'), 'thumb': m.get('thumbnail', ''), 'tags': (m.get('tags') or [])[:12]})
rows.sort(key=lambda r: -r['vpd']); rows = rows[: a.top]

# 3. subtitles (manual first, then YouTube's automatic ones) -> timed text
def subs(i):
    for flag in ('--write-subs', '--write-auto-subs'):
      for c in CLIENTS:
        time.sleep(1.5)
        subprocess.run(['yt-dlp', '--no-warnings', '--skip-download', '--ignore-no-formats-error', '--extractor-args',
                        f'youtube:player_client={c}', flag, '--sub-langs', f'{a.lang}.*,{a.lang}', '--sub-format', 'json3',
                        '-o', str(out / 'subs' / '%(id)s.%(ext)s'), f'https://www.youtube.com/watch?v={i}'],
                       capture_output=True, text=True, timeout=300)
        fs = sorted((out / 'subs').glob(f'{i}*.json3'))
        if fs:
            ev = json.load(open(fs[0])).get('events', [])
            for f in fs: f.unlink()
            seg = [(e.get('tStartMs', 0) / 1000, ''.join(s.get('utf8', '') for s in e.get('segs', [])).strip()) for e in ev if e.get('segs')]
            return [(t, x) for t, x in seg if x], flag == '--write-subs'
    return [], False

def shape(t):
    s = []
    if '؟' in t or '?' in t: s.append('سؤال')
    if re.search(r'\d', t): s.append('رقم')
    if re.search(r'\.\.|…', t): s.append('تعليق')
    if '|' in t or ' - ' in t or ':' in t: s.append('فاصل')
    return '، '.join(s) or '—'

lines = ['# تحليل المنافسين', '', f'المصدر: {", ".join(a.search + a.channel) or "روابط"} — {today}', '',
         '| # | النوع | العنوان | القناة | مشاهدات | مشاهدات/يوم | المدة | تعليقات/ألف | شكل العنوان |', '|---|---|---|---|---|---|---|---|---|']
for k, r in enumerate(rows, 1):
    cpk = 1000 * r['comments'] / r['views'] if r['views'] else 0
    lines.append(f"| {k} | {'شورت' if r['short'] else 'طويل'} | [{r['title']}]({r['url']}) | {r['channel']} | {r['views']:,} | {r['vpd']:,.0f} | "
                 f"{r['dur'] // 60}:{r['dur'] % 60:02d} | {cpk:.1f} | {shape(r['title'])} |")
lines += ['', '## الافتتاحيات كما قيلت (أول ~35 ثانية) والإيقاع', '']
for k, r in enumerate(rows, 1):
    seg, manual = subs(r['id'])
    if seg:
        (out / 'subs' / f"{r['id']}.txt").write_text('\n'.join(f'{t:7.1f}  {x}' for t, x in seg), encoding='utf-8')
    full = ' '.join(x for _, x in seg); words = len(full.split())
    wpm = words / (r['dur'] / 60) if r['dur'] else 0
    hook = ' '.join(x for t, x in seg if t < 35)
    q = full.count('؟') + full.count('?')
    lines += [f"### {k}. {r['title']}", f"- {r['views']:,} مشاهدة · {r['dur'] // 60}:{r['dur'] % 60:02d} · "
              f"{'ترجمة يدوية' if manual else 'ترجمة تلقائية' if seg else 'بدون ترجمة'} · {wpm:.0f} كلمة/دقيقة · أسئلة: {q}",
              f"- الوسوم: {', '.join(r['tags']) or '—'}", f"- الصورة المصغرة: {r['thumb']}", '',
              f"> {hook or '(لا توجد ترجمة)'}", '']
(out / 'report.md').write_text('\n'.join(lines), encoding='utf-8')
print(f"{len(rows)} videos -> {out / 'report.md'}")
