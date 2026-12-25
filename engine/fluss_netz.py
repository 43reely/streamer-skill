"""Rechnet Zwischenbilder mit RIFE 4.25 auf der Grafikkarte. Wird von fluessig.py gestartet, nicht von Hand.

Laeuft mit dem Python, das torch hat (python_ton in den Einstellungen), und spricht nur ueber stdin/stdout:
  rein:  4 Zahlen uint32 (Hoehe, Breite, Anzahl Stellen, 1 = Bild A kommt mit / 0 = A ist das B von eben), dann A und B als BGR-Bytes, dann die Stellen 0..1 als float32. Hoehe 0 = Schluss
  raus:  je Stelle ein Bild als BGR-Bytes
Netz: RIFE 4.25 (MIT-Lizenz, github.com/hzwer/Practical-RIFE), Gewichte flownet_v4.25.pkl (24 MB) aus github.com/HolyWu/vs-rife
Die Gewichte werden nur als Zahlen geladen (weights_only), das Netz selbst steht hier unten. Die Bewegung wird bei grossen Bildern auf halber
Groesse bestimmt und auf das volle Bild angewendet: rund dreimal so schnell, und das Bild bleibt voll scharf.
"""
import hashlib, sys
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

SHA256 = '6615790efd627772917205db291f51cd392528a157ecbb2ecaeec3bff8eb6de2'


def _c(a, b, s=1): return nn.Sequential(nn.Conv2d(a, b, 3, s, 1), nn.LeakyReLU(.2, True))


class Kopf(nn.Module):
    def __init__(s): super().__init__(); s.cnn0, s.cnn1, s.cnn2, s.cnn3 = nn.Conv2d(3, 16, 3, 2, 1), nn.Conv2d(16, 16, 3, 1, 1), nn.Conv2d(16, 16, 3, 1, 1), nn.ConvTranspose2d(16, 4, 4, 2, 1); s.relu = nn.LeakyReLU(.2, True)

    def forward(s, x): return s.cnn3(s.relu(s.cnn2(s.relu(s.cnn1(s.relu(s.cnn0(x)))))))


class Rest(nn.Module):
    def __init__(s, c): super().__init__(); s.conv = nn.Conv2d(c, c, 3, 1, 1); s.beta = nn.Parameter(torch.ones((1, c, 1, 1))); s.relu = nn.LeakyReLU(.2, True)

    def forward(s, x): return s.relu(s.conv(x) * s.beta + x)


class Block(nn.Module):
    def __init__(s, a, c):
        super().__init__(); s.conv0 = nn.Sequential(_c(a, c // 2, 2), _c(c // 2, c, 2)); s.convblock = nn.Sequential(*[Rest(c) for _ in range(8)])
        s.lastconv = nn.Sequential(nn.ConvTranspose2d(c, 52, 4, 2, 1), nn.PixelShuffle(2))

    def forward(s, x, fl, k):
        x = F.interpolate(x, scale_factor=1 / k, mode='bilinear')
        if fl is not None: x = torch.cat((x, F.interpolate(fl, scale_factor=1 / k, mode='bilinear') / k), 1)
        t = F.interpolate(s.lastconv(s.convblock(s.conv0(x))), scale_factor=k, mode='bilinear'); return t[:, :4] * k, t[:, 4:5], t[:, 5:]


class Rife(nn.Module):
    def __init__(s): super().__init__(); s.block0, s.block1, s.block2, s.block3, s.block4 = Block(15, 192), Block(28, 128), Block(28, 96), Block(28, 64), Block(28, 32); s.encode = Kopf()

    def forward(s, a, b, t, w, fa, fb):
        fl = None; A, C = a, b
        for i, k in enumerate((16, 8, 4, 2, 1)):
            blk = getattr(s, f'block{i}')
            if fl is None: fl, m, q = blk(torch.cat((a, b, fa, fb, t), 1), None, k)
            else: d, m, q = blk(torch.cat((A, C, w(fa, fl[:, :2]), w(fb, fl[:, 2:4]), t, m, q), 1), fl, k); fl = fl + d
            A, C = w(a, fl[:, :2]), w(b, fl[:, 2:4])
        return fl, torch.sigmoid(m)


_g = {}
def warp(x, fl):
    h, b = x.shape[2:]
    if (h, b) not in _g:
        if len(_g) > 6: _g.clear()
        y, z = torch.meshgrid(torch.linspace(-1, 1, h, device='cuda'), torch.linspace(-1, 1, b, device='cuda'), indexing='ij'); _g[(h, b)] = torch.stack((z, y), -1)[None]
    f = fl.float(); g = _g[(h, b)] + torch.stack((f[:, 0] * 2 / (b - 1), f[:, 1] * 2 / (h - 1)), -1)
    return F.grid_sample(x.float(), g, mode='bilinear', padding_mode='border', align_corners=True).to(x.dtype)


@torch.inference_mode()
def main():
    q = sys.argv[1]
    if hashlib.sha256(open(q, 'rb').read()).hexdigest() != SHA256: sys.exit('Die Modelldatei hat nicht die erwartete Pruefsumme und wird nicht geladen.')
    if not torch.cuda.is_available(): sys.exit('Keine NVIDIA-Grafikkarte gefunden.')
    d = {k.replace('module.', ''): v for k, v in torch.load(q, map_location='cpu', weights_only=True).items()}; n = Rife(); r = n.load_state_dict(d, strict=False)
    if r.missing_keys: sys.exit('Die Gewichte passen nicht zum Netz.')
    n = n.eval().half().cuda(); print('Modell bereit', file=sys.stderr, flush=True); ein, aus = sys.stdin.buffer, sys.stdout.buffer; alt = None

    def lesen(h, b):
        x = torch.from_numpy(np.frombuffer(ein.read(h * b * 3), np.uint8).reshape(h, b, 3)[:, :, ::-1].copy()).cuda().permute(2, 0, 1)[None].half().div(255)
        x = F.pad(x, (0, -b % 128, 0, -h % 128), mode='replicate'); klein = F.interpolate(x, scale_factor=.5, mode='area') if h * b > 400_000 else x; return x, klein, n.encode(klein)
    while True:
        k = ein.read(16)
        if len(k) < 16: break
        h, b, z, neu = np.frombuffer(k, np.uint32).astype(int)
        if h == 0: break
        A = lesen(h, b) if neu else alt; B = alt = lesen(h, b); T = np.frombuffer(ein.read(4 * z), np.float32)
        for t in T:
            fl, m = n(A[1], B[1], torch.full_like(A[1][:, :1], float(t)), warp, A[2], B[2]); fl, m = fl.float(), m.float()
            if A[1] is not A[0]: fl = F.interpolate(fl, scale_factor=2, mode='bilinear') * 2; m = F.interpolate(m, scale_factor=2, mode='bilinear')
            y = (warp(A[0].float(), fl[:, :2]) * m + warp(B[0].float(), fl[:, 2:4]) * (1 - m))[0, :, :h, :b]
            aus.write(y.clamp(0, 1).mul(255).round().byte().permute(1, 2, 0).cpu().numpy()[:, :, ::-1].tobytes())
        aus.flush()


if __name__ == '__main__': main()
