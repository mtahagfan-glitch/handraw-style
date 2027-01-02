"""Contact sheets of every planned shot (start and end crop), no render needed: python3 preview_shots.py <work>"""
import json,sys,functools; from PIL import Image,ImageDraw
S=json.load(open(sys.argv[1]+'/shots.json'))
@functools.lru_cache(70)
def im(p): return Image.open(f'plates/{p}/plate.jpg').convert('RGB').resize((1280,720))
cells=[]
for s in S:
    for k in (0,1):
        q=s['params'];z=q['zoom'][k];w,h=1280/z,720/z;x=q['cx'][k]*1280-w/2;y=q['cy'][k]*720-h/2
        c=im(s['plate']).crop((int(x),int(y),int(x+w),int(y+h))).resize((320,180)); d=ImageDraw.Draw(c); d.rectangle((0,0,75,12),fill='black'); d.text((2,0),f"{s['id']} {s['plate']}",fill='white'); cells.append(c)
n=72
for j in range(0,len(cells),n):
    g=cells[j:j+n]; W=Image.new('RGB',(6*324,-(-len(g)//6)*184)); [W.paste(c,(i%6*324,i//6*184)) for i,c in enumerate(g)]; __import__("os").makedirs("qa_img",exist_ok=True); W.save(f'qa_img/shots{j//n+1}.jpg',quality=82)
