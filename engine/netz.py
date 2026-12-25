"""Rechnet Bilder mit Real-ESRGAN auf der Grafikkarte scharf. Wird von schaerfer.py gestartet, nicht von Hand.

Laeuft mit dem Python, das torch hat (python_ton in den Einstellungen), und spricht nur ueber stdin/stdout:
  rein:  8 Zahlen uint32 (Hoehe, Breite, Zielhoehe, Zielbreite, Rechenhoehe, Rechenbreite, 1 = Maske kommt mit, Anteil des Netzes in Promille),
         dann das Bild als BGR-Bytes, dann die Maske (ein Byte je Bildpunkt: wie viel vom neuen Bild, der Rest ist das vorige). Hoehe 0 = Schluss
  raus:  das Bild in Zielgroesse als BGR-Bytes, schon mit dem Original und dem vorigen Bild gemischt
Zwei Netze, welches es ist, sagt die Pruefsumme der Datei (beide BSD-3-Lizenz, github.com/xinntao/Real-ESRGAN):
  realesr-general-x4v3.pth   5 MB, Standard: rund 15-mal so schnell, sieht im fertigen Video fast gleich aus
  RealESRGAN_x4plus.pth     64 MB, mit --fein: zeichnet Augen und Haare noch etwas genauer
Die Gewichte werden nur als Zahlen geladen (weights_only), die Netze selbst stehen hier unten.
"""
import hashlib, sys
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

SHA256 = {'8dc7edb9ac80ccdc30c3a5dca6616509367f05fbc184ad95b731f05bece96292': 'schnell', '4fa0d38905f75ac06eb49a7951b426670021be3018265fd191d2125df9d682f1': 'fein'}


class Kompakt(nn.Module):
    """realesr-general-x4v3: 32 einfache Schichten, 64 Kanaele. Namen wie in der Gewichtsdatei."""
    def __init__(s, nf=64, schichten=32):
        super().__init__(); L = [nn.Conv2d(3, nf, 3, 1, 1), nn.PReLU(nf)]
        for _ in range(schichten): L += [nn.Conv2d(nf, nf, 3, 1, 1), nn.PReLU(nf)]
        s.body = nn.ModuleList(L + [nn.Conv2d(nf, 48, 3, 1, 1)])

    def forward(s, x):
        o = x
        for b in s.body: o = b(o)
        return F.pixel_shuffle(o, 4) + F.interpolate(x, scale_factor=4, mode='nearest')


class Dichteblock(nn.Module):
    def __init__(s, nf=64, gc=32):
        super().__init__()
        for i in range(5): setattr(s, f'conv{i + 1}', nn.Conv2d(nf + i * gc, gc if i < 4 else nf, 3, 1, 1))
        s.lrelu = nn.LeakyReLU(0.2, inplace=True)

    def forward(s, x):
        L = [x]
        for i in range(4): L.append(s.lrelu(getattr(s, f'conv{i + 1}')(torch.cat(L, 1))))
        return s.conv5(torch.cat(L, 1)) * 0.2 + x


class RRDB(nn.Module):
    def __init__(s): super().__init__(); s.rdb1, s.rdb2, s.rdb3 = Dichteblock(), Dichteblock(), Dichteblock()

    def forward(s, x): return s.rdb3(s.rdb2(s.rdb1(x))) * 0.2 + x


class Netz(nn.Module):
    """Real-ESRGAN x4plus: 23 Bloecke, 64 Kanaele, Namen wie in der Gewichtsdatei."""
    def __init__(s):
        super().__init__(); c = lambda a, b: nn.Conv2d(a, b, 3, 1, 1)
        s.conv_first, s.body, s.conv_body = c(3, 64), nn.Sequential(*[RRDB() for _ in range(23)]), c(64, 64)
        s.conv_up1, s.conv_up2, s.conv_hr, s.conv_last = c(64, 64), c(64, 64), c(64, 64), c(64, 3); s.lrelu = nn.LeakyReLU(0.2, inplace=True)

    def forward(s, x):
        f = s.conv_first(x); f = f + s.conv_body(s.body(f))
        for k in (s.conv_up1, s.conv_up2): f = s.lrelu(k(F.interpolate(f, scale_factor=2, mode='nearest')))
        return s.conv_last(s.lrelu(s.conv_hr(f)))


def lies(ein, n):
    b = ein.read(n)
    return b if len(b) == n else None


def groesse(x, hb): return x if tuple(x.shape[2:]) == hb else F.interpolate(x, size=hb, mode='bicubic', antialias=True, align_corners=False)


def main():
    q = sys.argv[1]; h = hashlib.sha256()
    with open(q, 'rb') as f:
        for t in iter(lambda: f.read(1 << 20), b''): h.update(t)
    art = SHA256.get(h.hexdigest())
    if not art: sys.exit('Die Modelldatei hat nicht die erwartete Pruefsumme und wird nicht geladen.')
    if not torch.cuda.is_available(): sys.exit('Keine NVIDIA-Grafikkarte gefunden.')
    d = torch.load(q, map_location='cpu', weights_only=True); n = Kompakt() if art == 'schnell' else Netz(); n.load_state_dict(d.get('params_ema', d.get('params', d)), strict=True)
    n = n.eval().half().cuda().to(memory_format=torch.channels_last); print('Modell bereit', file=sys.stderr, flush=True); ein, aus = sys.stdin.buffer, sys.stdout.buffer; vor = None
    while True:
        k = lies(ein, 32)
        if k is None: break
        ho, br, zh, zb, rh, rb, maske, promille = [int(v) for v in np.frombuffer(k, np.uint32)]
        if ho == 0: break
        a = np.frombuffer(lies(ein, ho * br * 3), np.uint8).reshape(ho, br, 3); m = np.frombuffer(lies(ein, ho * br), np.uint8).reshape(ho, br) if maske else None
        with torch.inference_mode():
            x = torch.from_numpy(a[:, :, ::-1].copy()).cuda().permute(2, 0, 1)[None].float().div(255); y = n(groesse(x, (rh, rb)).clamp(0, 1).half().to(memory_format=torch.channels_last)).float()
            y = groesse(y, (zh, zb)) * (promille / 1000) + groesse(x, (zh, zb)) * (1 - promille / 1000)
            if m is not None and vor is not None and vor.shape == y.shape: y = vor + (y - vor) * F.interpolate(torch.from_numpy(m.copy()).cuda()[None, None].float().div(255), size=(zh, zb), mode='bilinear', align_corners=False)
            vor = y = y.clamp(0, 1); r = y[0].mul(255).round().byte().permute(1, 2, 0).flip(2).contiguous().cpu().numpy()
        aus.write(r.tobytes()); aus.flush()


if __name__ == '__main__': main()
