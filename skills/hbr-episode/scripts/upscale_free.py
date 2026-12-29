"""Free local upscale on the CPU, for when there is no fal credit: close to SeedVR on the ink drawings, ~12 s a drawing.

  python3 upscale_free.py plates imgs_alt/01b.png imgs/16.png ...     (writes plates/NN/plate.jpg at 2560x1440)

realesr-general-x4v3 blended 30/70 with its light-denoise twin (full denoise flattens the paper), then a little of the
original and fine grain on top so these sit next to SeedVR plates. First run makes its own venv in ~/.cache/hbr-upscale.
"""
import os, subprocess, sys
from pathlib import Path
C = Path.home() / '.cache/hbr-upscale'; PY = C / 'v/bin/python'; C.mkdir(parents=True, exist_ok=True)
U = 'https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/'; N = ['realesr-general-x4v3.pth', 'realesr-general-wdn-x4v3.pth']
if Path(sys.prefix).resolve() != (C / 'v').resolve():
    if not (C / 'ready').exists():
        subprocess.run([sys.executable, '-m', 'venv', str(C / 'v')], check=True)
        subprocess.run([str(PY), '-m', 'pip', 'install', '-q', 'torch', '--index-url', 'https://download.pytorch.org/whl/cpu'], check=True)
        subprocess.run([str(PY), '-m', 'pip', 'install', '-q', 'numpy', 'opencv-python-headless'], check=True)
        for n in N: subprocess.run(['curl', '-sfL', '-o', str(C / n), U + n], check=True)
        (C / 'ready').touch()
    os.execv(str(PY), [str(PY), *sys.argv])
import cv2, numpy as np, torch, torch.nn as nn, torch.nn.functional as F
class Net(nn.Module):
    def __init__(s, nf=64, nc=32, up=4):
        super().__init__(); b = [nn.Conv2d(3, nf, 3, 1, 1), nn.PReLU(nf)]
        for _ in range(nc): b += [nn.Conv2d(nf, nf, 3, 1, 1), nn.PReLU(nf)]
        s.body = nn.ModuleList(b + [nn.Conv2d(nf, 3 * up * up, 3, 1, 1)]); s.ps = nn.PixelShuffle(up); s.up = up
    def forward(s, x):
        o = x
        for m in s.body: o = m(o)
        return s.ps(o) + F.interpolate(x, scale_factor=s.up, mode='nearest')
torch.set_num_threads(max(1, (os.cpu_count() or 4) - 1))
a, b = (torch.load(C / n, weights_only=True, map_location='cpu')['params'] for n in N)
net = Net(); net.load_state_dict({k: .3 * a[k] + .7 * b[k] for k in a}); net.eval()
for p in map(Path, sys.argv[2:]):
    im = cv2.imread(str(p)); H, W = im.shape[:2]; size = (2560, 1440) if W >= H else (1440, 2560); T = []
    x = torch.from_numpy(im[..., ::-1].copy()).permute(2, 0, 1)[None].float() / 255
    with torch.inference_mode():
        for y in range(0, H, 152):                      # strips with overlap: low memory, no seams
            t, e = max(0, y - 40), min(H, y + 192); o = net(x[:, :, t:e]); T.append(o[:, :, (y - t) * 4:(y - t + min(152, H - y)) * 4])
    o = (torch.cat(T, 2)[0].clamp(0, 1).permute(1, 2, 0).numpy()[..., ::-1] * 255).astype(np.uint8)
    o = cv2.resize(o, size, interpolation=cv2.INTER_AREA).astype(np.float32) * .85 + cv2.resize(im, size, interpolation=cv2.INTER_LANCZOS4) * .15
    g = cv2.GaussianBlur(np.random.default_rng(1).normal(0, 1, o.shape[:2]).astype(np.float32), (0, 0), .8)
    o += (g * 5 * np.clip(o.mean(-1) / 90, .25, 1))[..., None]
    q = Path(sys.argv[1]) / p.stem / 'plate.jpg'; q.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(q), np.clip(o, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95]); print('ok', p.name, flush=True)
