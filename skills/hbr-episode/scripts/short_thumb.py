"""Vertical thumbnail (1080x1920) for a short / «سالفة في دقيقة», from one of the story's own drawings.

python3 short_thumb.py <img.png> <out.jpg> "<white line>" "<red punch>" ["<small yellow line>"] [--top]
Headline in Lalezar with a thick black outline, over a dark gradient at the bottom (or top with --top).
"""
import sys, skia
from skia import textlayout as tl
from pathlib import Path

W, H = 1080, 1920
FONT = Path(__file__).resolve().parents[3] / 'output/channel/fonts/Lalezar.ttf'
args = [a for a in sys.argv[1:] if not a.startswith('--')]
top = '--top' in sys.argv
src, out, lines = args[0], args[1], args[2:]
COL = [0xFFFFFFFF, 0xFFE02424, 0xFFFFD23F]
SIZE = [175, 225, 105]

tf = skia.Typeface.MakeFromFile(str(FONT))
prov = tl.TypefaceFontProvider(); prov.registerTypeface(tf, 'Lalezar')
fc = tl.FontCollection(); fc.setDefaultFontManager(prov)

def para(text, size, paint):
    ts = tl.TextStyle(); ts.setFontSize(size); ts.setFontFamilies(['Lalezar']); ts.setForegroundPaint(paint)
    ps = tl.ParagraphStyle(); ps.setTextAlign(tl.TextAlign.kCenter)
    b = tl.ParagraphBuilder(ps, fc, skia.Unicodes.ICU.Make()); b.pushStyle(ts); b.addText('‫' + text + '‬')
    p = b.Build(); p.layout(W - 80); return p

surf = skia.Surface(W, H); c = surf.getCanvas()
img = skia.Image.open(src)
s = max(W / img.width(), H / img.height()); dw, dh = img.width() * s, img.height() * s
c.drawImageRect(img, skia.Rect.MakeXYWH((W - dw) / 2, (H - dh) / 2, dw, dh), skia.SamplingOptions(skia.FilterMode.kLinear))
# dark gradient where the headline sits
g0, g1 = (0, H * 0.48) if top else (H, H * 0.50)
sh = skia.GradientShader.MakeLinear([skia.Point(0, g0), skia.Point(0, g1)], [0xF0000000, 0x00000000])
c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=sh))

items = [(t, SIZE[i], COL[i]) for i, t in enumerate(lines) if t]
ps = [(para(t, sz, skia.Paint(Color=0xFF000000, Style=skia.Paint.kStroke_Style, StrokeWidth=sz * 0.16, StrokeJoin=skia.Paint.kRound_Join, AntiAlias=True)),
       para(t, sz, skia.Paint(Color=col, AntiAlias=True))) for t, sz, col in items]
gap = 10
total = sum(p[1].Height for p in ps) + gap * (len(ps) - 1)
y = 230 if top else H - 260 - total   # keep clear of the Shorts UI at the very bottom
for stroke, fill in ps:
    stroke.paint(c, 40, y); fill.paint(c, 40, y); y += fill.Height + gap

surf.makeImageSnapshot().save(out, skia.kJPEG, 92)
print(out)
