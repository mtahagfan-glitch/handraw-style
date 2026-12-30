"""Evidence-board thumbnail, drawn from the episode's own drawings (no paid generation)."""
import json, math, sys, numpy as np, cv2, skia
from PIL import ImageFont
W, H = 2560, 1440
rng = np.random.default_rng(7)
I = '../imgs/'; FONT = '/home/user/handraw-style/output/channel/fonts/thmanyah/thmanyahserifdisplay-Black.otf'   # published thumbnail: Amiri Bold at 345
OUT = sys.argv[1] if len(sys.argv) > 1 else 'thumb_board_v3.jpg'
LINES = ['وين', 'الماسة', 'الزرقاء؟']

def noise(s, seed):
    r = np.random.default_rng(seed).normal(size=(max(2, int(H/s)), max(2, int(W/s)))).astype(np.float32)
    n = cv2.resize(r, (W, H), interpolation=cv2.INTER_CUBIC); return n/n.std()

def cork():
    base = np.array([74, 121, 176], np.float32)          # BGR
    g = 1 + .05*noise(260, 1) + .035*noise(40, 2) + .04*noise(9, 3) + .06*noise(4, 4) + .05*noise(2, 5)
    img = base*g[..., None]
    chip = noise(6, 6); img[chip > 2.5] *= .66; img[chip < -2.3] *= 1.16
    crack = np.abs(noise(46, 8)) + .35*np.abs(noise(9, 9)); m = (crack < .05) & (noise(170, 10) > .9)
    m = cv2.GaussianBlur(cv2.dilate(m.astype(np.float32), np.ones((3, 3))), (0, 0), 1.6)
    img *= (1 - .75*np.clip(m, 0, 1))[..., None]
    return img

def light(img):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.hypot((x - 900)/1500, (y - 560)/1050); l = np.clip(1.22 - .72*d**1.7, .12, 1.25)
    r = np.clip((x - 1560)/620, 0, 1); r = r*r*(3-2*r); l *= 1 - .93*r        # dark side for the headline
    return img*l[..., None]*np.array([.86, .97, 1.06], np.float32)

def sk(bgr, a=None):
    b = np.clip(bgr, 0, 255).astype(np.uint8); al = np.full(b.shape[:2], 255, np.uint8) if a is None else a
    rgba = np.dstack([b[..., 2], b[..., 1], b[..., 0], al]).copy()
    return skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType, copy=True)

def crop(f, x, y, w, h, W2, gain=1.0, gam=1.0, tone=(.93, .99, 1.04), keep_blue=True):
    im = cv2.imread(I+f)[y:y+h, x:x+w].astype(np.float32)
    im = cv2.resize(im, (W2, int(W2*h/w)), interpolation=cv2.INTER_LANCZOS4)
    im = im + .3*(im - cv2.GaussianBlur(im, (0, 0), 3.2))
    im = 255*np.clip(im/255*gain, 0, 1)**gam
    if not keep_blue: im = np.repeat(im.mean(2, keepdims=True), 3, 2)
    im = im*np.array(tone, np.float32) + np.random.default_rng(3).normal(0, 5, im.shape[:2])[..., None]
    return im

surf = skia.Surface(W, H); c = surf.getCanvas()
c.drawImage(sk(cork()), 0, 0)
P = lambda **k: skia.Paint(AntiAlias=True, **k)

def shadow(path, dx=14, dy=20, blur=16, a=.62):
    p = P(Color=skia.Color(18, 8, 2, int(255*a)), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    c.save(); c.translate(dx, dy); c.drawPath(path, p); c.restore()

def photo(im, cx, cy, ang, b=16, paper=(236, 230, 216)):
    h, w = im.shape[:2]; c.save(); c.translate(cx, cy); c.rotate(ang)
    r = skia.Rect.MakeXYWH(-w/2-b, -h/2-b, w+2*b, h+2*b); pa = skia.Path(); pa.addRect(r)
    shadow(pa); c.drawRect(r, P(Color=skia.Color(*paper)))
    c.drawImage(sk(im), -w/2, -h/2, skia.SamplingOptions(skia.CubicResampler.Mitchell()))
    g = skia.GradientShader.MakeLinear([skia.Point(-w/2, -h/2), skia.Point(w/2, h/2)], [skia.Color(255, 244, 220, 42), skia.Color(0, 0, 0, 0), skia.Color(0, 0, 0, 60)])
    c.drawRect(r, P(Shader=g)); c.restore()

from skia import textlayout as tl
_tf = skia.Typeface.MakeFromFile(FONT); _pv = tl.TypefaceFontProvider(); _pv.registerTypeface(_tf, 'A')
_fc = tl.FontCollection(); _fc.setDefaultFontManager(_pv)
def text(t, x, y, size, color, align='right'):
    """Shaped Arabic, baseline at y; x is the right edge or the centre."""
    st = tl.TextStyle(); st.setFontSize(size); st.setColor(color); st.setFontFamilies(['A']); st.setFontStyle(_tf.fontStyle())
    b = tl.ParagraphBuilder(tl.ParagraphStyle(), _fc, skia.Unicodes.ICU.Make()); b.pushStyle(st); b.addText('\u202B'+t+'\u202C')
    q = b.Build(); q.layout(1e6); w = q.LongestLine
    q.paint(c, x-w if align == 'right' else x-w/2, y-q.AlphabeticBaseline); return w

def torn_map(cx, cy, ang, w=700, h=520):
    """Riyadh to Bangkok, from Natural Earth outlines."""
    tj = json.load(open('map.json')); tr = tj['transform']; s, t = tr['scale'], tr['translate']
    arcs = []
    for a in tj['arcs']:
        q = np.cumsum(np.array(a), 0).astype(float); arcs.append(q*s + t)
    lon0, lon1 = 36, 112; k = w/(lon1-lon0); lat_c = 19.5
    f = lambda q: np.c_[(q[:, 0]-(lon0+lon1)/2)*k, -(q[:, 1]-lat_c)*k*1.06]
    c.save(); c.translate(cx, cy); c.rotate(ang)
    pts = []; r2 = np.random.default_rng(11)
    for (x0, y0), (x1, y1) in [((-w/2, -h/2), (w/2, -h/2)), ((w/2, -h/2), (w/2, h/2)), ((w/2, h/2), (-w/2, h/2)), ((-w/2, h/2), (-w/2, -h/2))]:
        n = 34; j = np.cumsum(r2.normal(0, 4, n)); j -= np.linspace(0, j[-1], n)
        for i in range(n): u = i/n; o = j[i] + r2.normal(0, 3); pts.append((x0+(x1-x0)*u + (o if x0 == x1 else 0), y0+(y1-y0)*u + (o if y0 == y1 else 0)))
    path = skia.Path(); path.addPoly([skia.Point(*p) for p in pts], True)
    shadow(path); c.drawPath(path, P(Color=skia.Color(244, 238, 222)))
    c.save(); c.scale(.975, .97); c.clipPath(path, True); c.drawPaint(P(Color=skia.Color(196, 205, 192)))
    pal = [(222, 205, 160), (214, 176, 150), (190, 197, 150), (226, 214, 180), (205, 186, 170)]
    for gi, g in enumerate(tj['objects']['countries']['geometries']):
        if not g.get('arcs'): continue
        polys = g['arcs'] if g['type'] == 'MultiPolygon' else [g['arcs']]; pa = skia.Path()
        for poly in polys:
            for ring in poly:
                q = np.vstack([arcs[i] if i >= 0 else arcs[~i][::-1] for i in ring])
                if q[:, 0].max() < lon0-3 or q[:, 0].min() > lon1+3: continue
                pa.addPoly([skia.Point(*p) for p in f(q)], True)
        nm = g['properties']['name']; col = (201, 120, 96) if nm in ('Saudi Arabia', 'Thailand') else pal[gi % 5]
        c.drawPath(pa, P(Color=skia.Color(*col))); c.drawPath(pa, P(Color=skia.Color(90, 70, 50, 170), Style=skia.Paint.kStroke_Style, StrokeWidth=1.6))
    for i in (-.17, .17): c.drawLine(w*i, -h, w*i, h, P(Color=skia.Color(70, 50, 30, 60), StrokeWidth=4))
    c.restore(); m = c.getTotalMatrix(); c.restore()
    return [m.mapXY(*(f(np.array([p]))[0]*[.975, .97])) for p in ((46.7, 24.7), (100.5, 13.75))]

def note(t, cx, cy, ang, w=500, h=290):
    c.save(); c.translate(cx, cy); c.rotate(ang); r = skia.Rect.MakeXYWH(-w/2, -h/2, w, h); pa = skia.Path(); pa.addRect(r); shadow(pa)
    c.drawRect(r, P(Color=skia.Color(243, 238, 225)))
    for i in range(1, 8):
        y = -h/2 + 30 + i*32
        if y < h/2-6: c.drawLine(-w/2, y, w/2, y, P(Color=skia.Color(120, 150, 180, 110), StrokeWidth=2))
    c.drawLine(-w/2, -h/2+34, w/2, -h/2+34, P(Color=skia.Color(200, 70, 60, 170), StrokeWidth=3))
    text(t, 0, 62, 165, skia.Color(22, 18, 16), 'center'); c.restore()

def ring(cx, cy, rx, ry):
    r = np.random.default_rng(5)
    for k, (a0, w) in enumerate([(-2.0, 15), (-1.6, 11)]):
        n = 160; th = a0 + np.linspace(0, 2*math.pi*1.06, n); e = 1 + .035*np.sin(th*2+k*1.4) + .03*k + np.linspace(-.02, .03, n)
        x = cx + rx*e*np.cos(th); y = cy + ry*e*np.sin(th); 
        for i in range(n-1):
            c.drawLine(x[i], y[i], x[i+1], y[i+1], P(Color=skia.Color(214, 26, 30, 225), StrokeWidth=w*(.8+.35*math.sin(i*.09+k)), StrokeCap=skia.Paint.kRound_Cap))

def string(a, b):
    n = skia.Path(); n.moveTo(*a); n.quadTo((a[0]+b[0])/2, (a[1]+b[1])/2+12, *b); S = dict(Style=skia.Paint.kStroke_Style, StrokeCap=skia.Paint.kRound_Cap)
    c.save(); c.translate(9, 14); c.drawPath(n, P(Color=skia.Color(20, 5, 0, 130), StrokeWidth=9, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 5), **S)); c.restore()
    c.drawPath(n, P(Color=skia.Color(150, 14, 18), StrokeWidth=9, **S)); c.drawPath(n, P(Color=skia.Color(226, 44, 44), StrokeWidth=5, **S))

def pin(x, y, r=23):
    c.drawCircle(x+12, y+18, r, P(Color=skia.Color(15, 5, 0, 170), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9)))
    c.drawCircle(x, y, r, P(Shader=skia.GradientShader.MakeRadial(skia.Point(x-7, y-9), r*1.5, [skia.Color(255, 120, 105), skia.Color(214, 24, 26), skia.Color(110, 6, 10)], [0, .4, 1])))
    c.drawCircle(x-7, y-9, 5, P(Color=skia.Color(255, 235, 225, 210)))

# ---- the board
photo(crop('49.png', 130, 0, 420, 330, 470, 1.9, .85), 285, 350, -4)
riyadh, bangkok = [(p.x(), p.y()) for p in torn_map(405, 1080, 3)]
photo(crop('27.png', 60, 110, 560, 420, 430, 1.7, .85), 1500, 1105, 4)
note('91 كيلو', 1480, 640, 6, 480, 280)
hero = crop('../thumb/04_x3.png', 494*3, 26*3, 212*3, 262*3, 690, 1.42, .9, keep_blue=False)      # SeedVR 3x of imgs/04.png
photo(hero, 880, 520, 4.5, 14)
gem = crop('01.png', 585, 262, 270, 206, 520, 1.55, .85, tone=(1.18, .95, .82))
photo(gem, 990, 1165, -6)
c.save(); c.translate(1185, 1330); c.rotate(-8); text('؟', 0, 0, 300, skia.Color(214, 26, 30), 'center'); c.restore()
ring(872, 430, 262, 300)
top, vac, nt, car, dia = (905, 95), (300, 170), (1470, 545), (1510, 930), (985, 965)
for p, q in ((vac, top), (top, nt), (vac, riyadh), (riyadh, bangkok), (bangkok, dia), (dia, car), ((560, 28), top), (top, (1500, 40))): string(p, q)
for q in (vac, riyadh, bangkok, dia, nt, car, (560, 28), (1500, 40), top): pin(*q)

img = surf.makeImageSnapshot().toarray(colorType=skia.kBGRA_8888_ColorType)[..., :3].astype(np.float32)
img = light(img)
surf = skia.Surface(W, H); c = surf.getCanvas(); c.drawImage(sk(img), 0, 0)
def brush(cx, cy, w, h, ang=-3, rgb=(242, 98, 22)):
    """The channel intro's own brush stroke in the intro's orange: the channel's mark on every thumbnail."""
    b = cv2.imread('/home/user/handraw-style/skills/hbr-episode/assets/brand/brush_yellow.png', cv2.IMREAD_UNCHANGED)
    ys, xs = np.where(b[..., 3] > 40); b = cv2.resize(b[ys.min():ys.max()+1, xs.min():xs.max()+1], (w, h), interpolation=cv2.INTER_CUBIC)
    lum = b[..., :3].astype(np.float32).mean(-1, keepdims=True); col = np.array(rgb[::-1], np.float32)*np.clip(lum/155, .8, 1.06)
    c.save(); c.translate(cx, cy); c.rotate(ang); c.drawImage(sk(col, b[..., 3].copy()), -w/2, -h/2); c.restore()

y = 430
brush(W-110-301, 735, 860, 330)      # behind the middle word
for t in LINES:
    z = min(300, 705/ImageFont.truetype(FONT, 1000).getlength(t)*1000)   # a long word gets smaller so it stays off the pictures
    text(t, W-101, y+10, z, skia.Color(0, 0, 0)); text(t, W-110, y, z, skia.Color(255, 255, 255)); y += 392
o = surf.makeImageSnapshot().toarray(colorType=skia.kBGRA_8888_ColorType)[..., :3]
cv2.imwrite(OUT, o, [cv2.IMWRITE_JPEG_QUALITY, 90]); cv2.imwrite('/tmp/claude-0/s/559041436204/scratchpad/prev.jpg', cv2.resize(o, (1280, 720), interpolation=cv2.INTER_AREA))
