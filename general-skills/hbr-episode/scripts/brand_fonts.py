"""The owner's default typeface for everything (since 2026-12-30): Thmanyah, one family per job.

  SCREEN  Thmanyah Sans            captions and on-screen text (graphics, name tags, stamps, numbers)
  TITLE   Thmanyah Serif Display   titles and headlines (thumbnail, short title, chapter and card titles)
  TEXT    Thmanyah Serif Text      long text (quotes, paragraphs)

The font files are free to use in videos but not to upload or share, so they are never committed anywhere: they live only in
output/channel/fonts/thmanyah/ (gitignored, skipped by backup_assets.sh). In a new container the owner sends the zip again.
HBR_FONT=amiri keeps the old look for a fix inside an episode delivered before that date (163, Blue Diamond and earlier).
"""
import os
from pathlib import Path
SKILL = Path(__file__).resolve().parents[1]
OLD = os.environ.get('HBR_FONT', '').lower() == 'amiri'
def _dir():
    if OLD: return SKILL / 'assets' / 'fonts'
    for d in (os.environ.get('HBR_FONT_DIR'), SKILL.parents[1] / 'output/channel/fonts/thmanyah', Path.cwd().parent / 'channel/fonts/thmanyah'):
        if d and (Path(d) / 'thmanyahsans-Bold.otf').exists(): return Path(d)
    raise SystemExit('Thmanyah fonts missing: put the 15 .otf files in output/channel/fonts/thmanyah/ (ask the owner for the zip, or '
                     'https://font.thmanyah.com), or set HBR_FONT_DIR. Do not switch to another font silently.')
DIR = _dir()
f = lambda n: DIR / ('Amiri-Bold.ttf' if OLD else n)
SCREEN, SCREEN_BLACK = f('thmanyahsans-Bold.otf'), f('thmanyahsans-Black.otf')
TITLE, TEXT = f('thmanyahserifdisplay-Black.otf'), f('thmanyahseriftext-Bold.otf')
