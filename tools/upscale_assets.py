# x4 Real-ESRGAN (anime 6B) upscale of tools/art/*.jpg -> assets/<name>.jpg (1440 wide, centre-cropped to 2560 tall)
import os, sys, glob, urllib.request, numpy as np, torch
from PIL import Image
from spandrel import ModelLoader
M = 'tools/RealESRGAN_x4plus_anime_6B.pth'
if not os.path.exists(M):
    urllib.request.urlretrieve('https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.2.4/RealESRGAN_x4plus_anime_6B.pth', M)
m = ModelLoader().load_from_file(M).model.eval(); torch.set_num_threads(os.cpu_count())
def up(path, tile=384, pad=16):
    im = np.asarray(Image.open(path).convert('RGB')).astype(np.float32)/255; H, W, _ = im.shape; S = 4
    res = np.zeros((H*S, W*S, 3), np.float32); x = torch.from_numpy(im).permute(2,0,1)[None]
    with torch.no_grad():
        for y0 in range(0, H, tile):
            for x0 in range(0, W, tile):
                ya, xa = max(0,y0-pad), max(0,x0-pad); yb, xb = min(H,y0+tile+pad), min(W,x0+tile+pad)
                o = m(x[:,:,ya:yb,xa:xb])[0].permute(1,2,0).numpy(); ty, tx = (y0-ya)*S, (x0-xa)*S
                h, w = (min(H,y0+tile)-y0)*S, (min(W,x0+tile)-x0)*S
                res[y0*S:y0*S+h, x0*S:x0*S+w] = o[ty:ty+h, tx:tx+w]
    return Image.fromarray((res.clip(0,1)*255+.5).astype(np.uint8))
for f in sorted(glob.glob('tools/art/*.jpg')):
    name = os.path.basename(f); b = up(f); w = 1440; h = round(b.height*w/b.width); b = b.resize((w, h), Image.LANCZOS)
    if h > 2560: b = b.crop((0, (h-2560)//2, w, (h-2560)//2+2560))
    b.save(f'assets/{name}', quality=92); print('upscaled', name, flush=True)
