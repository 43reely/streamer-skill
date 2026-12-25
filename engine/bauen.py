"""Baut aus schnitt.json den fertigen Streamer-Edit (1080x1920, Ton, Soundeffekte, Musik).

fertig.py ruft das von selbst auf. Von Hand:
  python bauen.py <ordner>                         -> ausgabe/<name>.mp4 und eine Kopie in 04_Fertig
  python bauen.py <ordner> --alles                 wirklich jedes Bild neu rechnen
  python bauen.py <ordner> --bilder 0.05,1.2,3.4   nur Einzelbilder (Zeiten im FERTIGEN Video) -> ausgabe/bilder.jpg

Das Bild liegt in Stuecken von einer Sekunde in arbeit/bild/. Bei jedem Lauf werden nur die Sekunden neu gerechnet, in denen sich etwas
geaendert hat: ein anderes Wort = eine Sekunde, andere Musik = kein Bild, nur der Ton. Das merkt das Skript selbst, man muss nichts angeben.

Alle Zeiten in schnitt.json sind QUELLZEITEN (Sekunden im Originalclip). Das Skript rechnet sie nach dem Herausschneiden der
Stillen selbst um. Darum bleiben Cam oben, Spiel unten, Untertitel und Effekte immer aufeinander, egal was rausfliegt.
<ordner> ist der ganze Weg oder einfach der Name aus 03_Produktion. Der fertige Clip liegt danach auch in 04_Fertig.
Alle Felder der schnitt.json: referenzen/SCHNITT-JSON.md. Schrift, Farben und Lautstaerken des Nutzers: mein-stil.json (stil.py).
"""
import hashlib, json, math, os, re, shutil, subprocess, sys, time
import basis      # als Erstes: nimmt das richtige Python, findet ffmpeg, stellt Umlaute ein
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import musik, stil

B, H = 1080, 1920
MAT, S = basis.MAT, stil.S
TON = {'rot': stil.farbton(S['blitz_rot']), 'gruen': stil.farbton(S['blitz_gruen']), 'weiss': (255, 255, 255)}      # RGB der Blitze
SFX = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sfx.json'), encoding='utf-8'))
SFX['_standard'] = {**SFX['_standard'], 'rot': S['sound_rot'], 'gruen': S['sound_gruen']}
LEISE = getattr(subprocess, 'BELOW_NORMAL_PRIORITY_CLASS', 0)


def ffprobe(q):
    r = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,avg_frame_rate',
                                   '-show_entries', 'format=duration', '-of', 'json', q], capture_output=True, text=True, encoding='utf-8', errors='replace', check=True).stdout)
    s = r['streams'][0]; z, n = map(int, s['avg_frame_rate'].split('/'))
    return s['width'], s['height'], z / max(n, 1), float(r['format']['duration'])


def weich(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)


def kurve(punkte, t):
    """Stuetzstellen [(t, wert), ...] linear, ausserhalb der Randwert."""
    return float(np.interp(t, [p[0] for p in punkte], [p[1] for p in punkte]))


class Plan:
    def __init__(s, ordner):
        s.ordner = ordner
        d = s.d = json.load(open(os.path.join(ordner, 'schnitt.json'), encoding='utf-8'))
        s.quelle = os.path.join(ordner, 'arbeit', 'quelle_cfr.mp4')
        s.W, s.HQ, s.fps, _ = ffprobe(s.quelle); s.fps = round(s.fps)
        s.teile = [tuple(t) for t in d['teile']]
        # auf ganze Bilder runden, damit Bild und Ton exakt gleich lang sind
        s.bt = [(int(round(a * s.fps)), int(round(b * s.fps))) for a, b in s.teile]
        s.start = np.r_[0, np.cumsum([b - a for a, b in s.bt])]
        s.n = int(s.start[-1]); s.dauer = s.n / s.fps
        g = d.get('gesicht_datei') and json.load(open(os.path.join(ordner, d['gesicht_datei']), encoding='utf-8')); s.szenen = d['szenen']
        ruhe = d.get('tracking_ruhe', 0.30); s.wege = {k: s._glaetten(np.array(v, float), ruhe) for k, v in g.items() if len(v) > 1} if isinstance(g, dict) else {}      # Call: je Person ein eigener Weg
        for z in s.szenen:                                                      # je Szene eigene Naht und eigene Verfolgung, damit nichts ueber einen Umschaltpunkt schwimmt
            z['naht'] = H if z['modus'] == 'voll' else int(z.get('naht') or {'fullcam': 1000, 'call': 960}.get(z['modus'], 780)); e = [v for v in g if z['von'] <= v[0] < z['bis']] if isinstance(g, list) else []
            z['_g'] = s._glaetten(np.array(e, float), ruhe) if len(e) > 1 else None
        s.sprites = {}; s.fq, s.caps = 0, {}; q = os.path.join(ordner, 'arbeit', 'scharf.json')                # scharf gerechnete Cams von schaerfer.py
        s.scharf = [{**e, 'idx': dict(map(tuple, e['idx']))} for e in json.load(open(q, encoding='utf-8')) if os.path.exists(os.path.join(ordner, e['datei']))] if os.path.exists(q) and d.get('schaerfer', True) else []
        q = os.path.join(ordner, 'arbeit', 'fluss.json')                                                      # auf 60 Bilder je Sekunde gerechnete Cams von fluessig.py
        s.fluss = [{**e, 'idx': dict(map(tuple, e['idx']))} for e in json.load(open(q, encoding='utf-8')) if os.path.exists(os.path.join(ordner, e['datei']))] if os.path.exists(q) and d.get('fluessig', True) else []

    def _glaetten(s, g, ruhe):
        t = np.arange(g[0, 0], g[-1, 0] + 0.02, 0.02); o = [t]
        for k in (1, 2, 3):
            v = np.interp(t, g[:, 0], g[:, k]); sig = (ruhe if k < 3 else 1.5) / 0.02; r = int(sig * 3) + 1
            w = np.exp(-0.5 * (np.arange(-r, r + 1) / sig) ** 2); w /= w.sum()
            o.append(np.convolve(np.pad(v, r, 'edge'), w, 'valid'))
        return np.array(o)

    def quellbild(s, n):
        k = int(np.searchsorted(s.start, n, 'right') - 1); k = min(k, len(s.bt) - 1)
        return s.bt[k][0] + n - int(s.start[k]), k

    def aus(s, t, streng=False):
        """Quellzeit -> Zeit im fertigen Video. Liegt t in einer weggeschnittenen Stelle: naechster Schnitt (streng: None)."""
        for (a, b), st in zip(s.bt, s.start):
            if t < a / s.fps: return None if streng else st / s.fps
            if t <= b / s.fps: return st / s.fps + t - a / s.fps
        return None if streng else s.dauer

    def szene(s, tq): return next((z for z in s.szenen if tq < z['bis'] - .5 / s.fps), s.szenen[-1])

    def spanne(s, e): return s.aus(e['von']), s.aus(e['bis'])


# ---------- Bausteine ----------
def text_sprite(p, text, farbe, px=None, breite=960):
    """Impact (oder die eigene Schrift), weiss oder farbig, dicke schwarze Kontur, weicher Schatten. Rueckgabe RGBA als float (vormultipliziert)."""
    px = px or S['schriftgroesse']
    key = ('t', text, farbe, px)
    if key in p.sprites: return p.sprites[key]
    text = text.replace('ß', 'SS').upper() if S['gross'] else text
    while True:
        f = stil.schrift(px); ko = max(6, round(px * S['kontur'])) if S['kontur'] else 0
        x0, y0, x1, y1 = f.getbbox(text, stroke_width=ko)
        if x1 - x0 <= breite or px < 60: break
        px -= 4
    rand = 34; bw, bh = x1 - x0 + 2 * rand, y1 - y0 + 2 * rand
    sch = Image.new('L', (bw, bh), 0)
    ImageDraw.Draw(sch).text((rand - x0, rand - y0 + 5), text, font=f, fill=255, stroke_width=ko + 3, stroke_fill=255)
    sch = sch.filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * 0.75))
    im = Image.new('RGBA', (bw, bh), (0, 0, 0, 0)); im.putalpha(sch)
    v = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    ImageDraw.Draw(v).text((rand - x0, rand - y0), text, font=f, fill=stil.farbton(farbe) + (255,), stroke_width=ko, stroke_fill=stil.farbton(S['kontur_farbe']) + (255,))
    p.sprites[key] = vor(Image.alpha_composite(im, v)); return p.sprites[key]


def titel_sprite(p, text, px=58, breite=900):
    """Ueberschrift der ersten Sekunden: weisser Kasten mit runden Ecken, schwarze fette Schrift, hoechstens zwei Zeilen."""
    key = ('ti', text, px)
    if key in p.sprites: return p.sprites[key]
    f = ImageFont.truetype(basis.TITEL, px); w = text.split(); Z = [text]
    if f.getlength(text) > breite: k = min(range(1, len(w)), key=lambda i: max(f.getlength(' '.join(w[:i])), f.getlength(' '.join(w[i:])))) if len(w) > 1 else 1; Z = [' '.join(w[:k]), ' '.join(w[k:])]
    if max(f.getlength(z) for z in Z) > breite and px > 40: return titel_sprite(p, text, px - 4, breite)
    zh = round(px * 1.28); bw, bh, rand = int(max(f.getlength(z) for z in Z)) + 64, zh * len(Z) + 34, 40
    im = Image.new('RGBA', (bw + 2 * rand, bh + 2 * rand), (0, 0, 0, 0)); sch = Image.new('L', im.size, 0); ImageDraw.Draw(sch).rounded_rectangle((rand, rand + 8, rand + bw, rand + bh + 8), 26, fill=150); im.putalpha(sch.filter(ImageFilter.GaussianBlur(14)))
    v = Image.new('RGBA', im.size, (0, 0, 0, 0)); z = ImageDraw.Draw(v); z.rounded_rectangle((rand, rand, rand + bw, rand + bh), 26, fill=(255, 255, 255, 255))
    for i, s in enumerate(Z): z.text((rand + bw / 2, rand + 17 + zh * (i + .5)), s, font=f, fill=(12, 12, 14, 255), anchor='mm')
    p.sprites[key] = vor(Image.alpha_composite(im, v)); return p.sprites[key]


def vor(im):
    a = np.asarray(im.convert('RGBA')).astype(np.float32)[:, :, [2, 1, 0, 3]]
    a[:, :, :3] *= a[:, :, 3:] / 255; return a


def bild_sprite(p, datei, b, rund=False, rahmen=None):
    key = ('b', datei, b, rund, rahmen)
    if key in p.sprites: return p.sprites[key]
    q = datei if os.path.isabs(datei) else os.path.join(p.ordner, datei)
    im = Image.open(q).convert('RGBA'); im = im.resize((b, max(1, round(b * im.height / im.width))), Image.LANCZOS)
    if rund:
        k = min(im.size); im = im.crop(((im.width - k) // 2, (im.height - k) // 2, (im.width + k) // 2, (im.height + k) // 2))
        m = Image.new('L', (k * 4, k * 4), 0); ImageDraw.Draw(m).ellipse((0, 0, k * 4 - 1, k * 4 - 1), fill=255); im.putalpha(m.resize((k, k), Image.LANCZOS))
        if rahmen: ImageDraw.Draw(im).ellipse((3, 3, k - 4, k - 4), outline=stil.farbton(rahmen) + (255,), width=8)
    rand = 40; g = Image.new('RGBA', (im.width + 2 * rand, im.height + 2 * rand), (0, 0, 0, 0))
    sch = Image.new('L', g.size, 0); sch.paste(im.getchannel('A'), (rand, rand + 10)); sch = sch.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.55))
    g.putalpha(sch); v = Image.new('RGBA', g.size, (0, 0, 0, 0)); v.paste(im, (rand, rand)); p.sprites[key] = vor(Image.alpha_composite(g, v)); return p.sprites[key]


def chat_sprite(p, name, text, farbe):
    """Chat-Kaertchen wie im Vorbild: fast schwarze Pille, leuchtender Rand und Name in der Nutzerfarbe."""
    key = ('c', name, text, farbe)
    if key in p.sprites: return p.sprites[key]
    rgb = tuple(int(farbe[i:i + 2], 16) for i in (1, 3, 5)); f1 = ImageFont.truetype(basis.CHATFETT, 46); f2 = ImageFont.truetype(basis.CHATNORMAL, 46)
    n = name + ': '; b1 = f1.getlength(n); zeilen, x = [''], b1                                          # lange Nachrichten auf mehrere Zeilen, wie im echten Chat
    for wort in text.split():
        l = f2.getlength(wort + ' ')
        if zeilen[-1] and x + l > 860: zeilen.append(''); x = 0
        zeilen[-1] += wort + ' '; x += l
    bw = int(max(f2.getlength(z) + (b1 if k == 0 else 0) for k, z in enumerate(zeilen))) + 46; bh = 28 + 60 * len(zeilen); rand = 40
    im = Image.new('RGBA', (bw + 2 * rand, bh + 2 * rand), (0, 0, 0, 0)); r = (rand, rand, rand + bw, rand + bh)
    gl = Image.new('RGBA', im.size, rgb + (0,)); m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle([r[0] - 6, r[1] - 6, r[2] + 6, r[3] + 6], 20, fill=255); gl.putalpha(m.filter(ImageFilter.GaussianBlur(13)))
    im = Image.alpha_composite(im, gl); z = ImageDraw.Draw(im); z.rounded_rectangle(r, 16, fill=(18, 18, 22, 255), outline=rgb + (255,), width=5); z.text((rand + 28, rand + 12), n, font=f1, fill=rgb + (255,))
    for k, s in enumerate(zeilen): z.text((rand + 28 + (b1 if k == 0 else 0), rand + 12 + 60 * k), s, font=f2, fill=(240, 240, 240, 255))
    p.sprites[key] = vor(im); return p.sprites[key]


def kleben(bild, spr, cx, cy, s=1.0, deck=1.0, unscharf=0.0):
    if abs(s - 1) > 0.004: spr = cv2.resize(spr, None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR)
    if unscharf > 0.3: spr = cv2.GaussianBlur(spr, (0, 0), unscharf)
    h, w = spr.shape[:2]; x, y = int(round(cx - w / 2)), int(round(cy - h / 2))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(bild.shape[1], x + w), min(bild.shape[0], y + h)
    if x1 <= x0 or y1 <= y0: return
    t = spr[y0 - y:y1 - y, x0 - x:x1 - x]; z = bild[y0:y1, x0:x1].astype(np.float32)
    bild[y0:y1, x0:x1] = np.clip(z * (1 - t[:, :, 3:] * (deck / 255)) + t[:, :, :3] * deck, 0, 255).astype(np.uint8)


def ausschnitt(src, x, y, b, h, zb, zh, art=cv2.INTER_CUBIC):
    """Rechteck (auch mit Kommastellen) auf zb x zh ziehen."""
    M = np.array([[zb / b, 0, -x * zb / b], [0, zh / h, -y * zh / h]], np.float32)
    return cv2.warpAffine(src, M, (zb, zh), flags=art, borderMode=cv2.BORDER_REPLICATE)


def schaerfen(b, k=0.45): return cv2.addWeighted(b, 1 + k, cv2.GaussianBlur(b, (0, 0), 2.2), -k, 0)


def fuellen(im, zb, zh, zoom=1.0, dx=0.0):
    """Bild deckend in zb x zh (Mitte, optional Zoom und seitliche Fahrt -1 bis 1)."""
    h, w = im.shape[:2]; k = min(w / zb, h / zh) / zoom; b, ho = zb * k, zh * k; f = (w - b) / 2
    return ausschnitt(im, f + dx * f, (h - ho) / 2, b, ho, zb, zh, cv2.INTER_LINEAR if k < 1.6 else cv2.INTER_AREA)


def pop(t, ende, rein=0.055, nach=0.13):
    """Skalierung und Unschaerfe eines aufpoppenden Elements (t seit Start, ende = Restzeit)."""
    if t < rein: return 0.35 + 0.78 * weich(t / rein), 5 * (1 - t / rein)
    if t < nach: return 1.13 - 0.13 * weich((t - rein) / (nach - rein)), 0
    if ende < 0.09: return max(0.05, weich(ende / 0.09)), 0
    return 1.0, 0


# ---------- ein Bild ----------
def weg(p, namen):
    """Verfolgung einer Person, bei mehreren Namen die Mitte zwischen ihnen."""
    L = [p.wege[n] for n in (namen if isinstance(namen, list) else [namen]) if n in p.wege]
    if len(L) < 2: return L[0] if L else None
    k = ('weg', *namen)
    if k not in p.sprites: t = np.arange(min(g[0][0] for g in L), max(g[0][-1] for g in L), .02); p.sprites[k] = np.array([t, *[np.mean([np.interp(t, g[0], g[i]) for g in L], 0) for i in (1, 2, 3)]])
    return p.sprites[k]


def cam_rechteck(p, tq, sz, feld='oben'):
    """Ausschnitt der Cam in Quellpixeln (x, y, Breite, Hoehe) und die Zielgroesse."""
    d = p.d; zb, zh = B, sz['naht'] if feld == 'oben' else H - sz['naht']; a = zb / zh
    if sz['modus'] == 'voll' and sz.get('wer'):                             # eine Kamera, mehrere Leute: Ausschnitt folgt der Person, bei zweien der Mitte
        L = sz['wer'] if isinstance(sz['wer'], list) else [sz['wer']]; k = d['cams'][L[0]]; (x, y, b, h), zoom = k['rect'], sz.get('zoom') or (k.get('zoom', 1.0) if len(L) == 1 else 1.0); G = weg(p, L if len(L) > 1 else k.get('weg', L[0]))
    elif sz['modus'] == 'call': k = d['cams'][sz[feld]]; (x, y, b, h), zoom, G = k['rect'], sz.get('zoom_' + feld) or k.get('zoom', 1.0), weg(p, k.get('weg', sz[feld]))
    else: (x, y, b, h), zoom, G = sz['cam'], sz.get('cam_zoom', 1.0), sz['_g']
    ch = min(h, b / a) / max(zoom, 1.0); cb = ch * a
    if G is not None: gx, gy = np.interp(tq, G[0], G[1]), np.interp(tq, G[0], G[2])
    else: gx, gy = x + b / 2, y + h / 2
    cx = min(max(gx, x + cb / 2), x + b - cb / 2); cy = min(max(gy + ch * sz.get('tiefer', .12 if sz['modus'] == 'voll' else d.get('gesicht_tiefer', 0.06)), y + ch / 2), y + h - ch / 2)
    return cx - cb / 2, cy - ch / 2, cb, ch, zb, zh


def cam_bild(p, src, tq, sz, feld='oben'):
    o = cam_roh(p, src, tq, sz, feld); h = sz.get('hell_' + feld) or sz.get('hell') or 1.0             # hell: dunkle Szenen aufhellen, 1.3 bis 2.0
    w = sz.get('weisspunkt', 1.0)                                                  # hellster Ton der dunklen Szene, 0.3 bis 0.6: kraeftig statt grau verschleiert
    if h == 1 and w == 1: return o
    k = ('hell', h, w)
    if k not in p.sprites and w < 1: x = np.arange(256) / 255 / w; x = np.where(x > .8, 1 - .2 * np.exp(-(x - .8) / .2), x) ** (1 / h); p.sprites[k] = np.clip((x * .65 + .35 * (3 * x * x - 2 * x ** 3)) * 255, 0, 255).astype(np.uint8)
    if k not in p.sprites: x = np.arange(256) / 255; p.sprites[k] = np.clip((x ** (1 / h) * .94 + x * .06 - .012) * 255, 0, 255).astype(np.uint8)
    return cv2.LUT(cv2.fastNlMeansDenoisingColored(o, None, 3, 3, 3, 7) if h > 2.4 else o, p.sprites[k])


def cam_roh(p, src, tq, sz, feld='oben'):
    x, y, b, h, zb, zh = cam_rechteck(p, tq, sz, feld); key = sz[feld] if sz['modus'] == 'call' else 'cam'
    s, k = vorrat(p, key, x, y, b, h, zb, zh)
    if s is not None: return schaerfen(s, p.d.get('cam_schaerfe', k))
    return schaerfen(ausschnitt(src, x, y, b, h, zb, zh), p.d.get('cam_schaerfe', .48))      # kubisch: sieht aus wie Lanczos und rechnet fuenfmal so schnell


def passt(e, key, fq, x, y, b, h):
    rx, ry, rb, rh = e['rect']; return e['key'] == key and fq in e['idx'] and x >= rx - 1 and y >= ry - 1 and x + b <= rx + rb + 1 and y + h <= ry + rh + 1


def vorrat(p, key, x, y, b, h, zb, zh):
    """Vorgerechnetes Bild (fluessig vor scharf), passend ausgeschnitten, oder None. Dazu, wie stark noch nachgeschaerft wird."""
    for e in p.fluss + p.scharf:
        if passt(e, key, p.fq, x, y, b, h):
            s = videobild(p.caps, os.path.join(p.ordner, e['datei']), e['idx'][p.fq]); rx, ry, rb, rh = e['rect']; k = e.get('schaerfe') or (.12 if e.get('scharf', True) else .48)
            if s is not None: fx, fy = s.shape[1] / rb, s.shape[0] / rh; return ausschnitt(s, (x - rx) * fx, (y - ry) * fy, b * fx, h * fy, zb, zh), k
    return None, 0


def videobild(caps, q, z):
    """Bild Nummer z aus einem Video, vorwaerts gelesen (schnell). Merkt sich je Datei die Stelle."""
    if q not in caps: caps[q] = [cv2.VideoCapture(q), -1, None]
    c = caps[q]
    if z < c[1] or z > c[1] + 90: c[0].set(cv2.CAP_PROP_POS_FRAMES, z); c[1] = z - 1; c[2] = None
    while c[1] < z and c[0].grab(): c[1] += 1; c[2] = None
    if c[2] is None: ok, bi = c[0].retrieve(); c[2] = bi if ok else None
    return c[2]


def spielrechteck(p, sz, t):
    """Spielausschnitt, wahlweise mit weichen Fahrten auf das, worum es gerade geht (spielfahrt)."""
    r = np.array(sz['spiel'], float)
    for f in p.d.get('spielfahrt', []):
        if f['a0'] <= t < f['a1'] + .3:
            k = weich((t - f['a0']) / .3) if t < f['a1'] else 1 - weich((t - f['a1']) / .3); r = r * (1 - k) + np.array(f['rect'], float) * k
    return r


def material(p, e, t, zh, caps):
    """Bild oder Video fuer das untere Feld, langsam in Bewegung."""
    q = e['datei'] if os.path.isabs(e['datei']) else os.path.join(p.ordner, e['datei'])
    if q.lower().endswith(('.mp4', '.mov', '.webm', '.mkv')):
        if q not in caps: caps[q] = [cv2.VideoCapture(q), -1, None, None]
        c = caps[q]; f = c[0].get(cv2.CAP_PROP_FPS); z = int((e.get('start', 0) + t - e['a0']) * f)
        if z < c[1] or z > c[1] + 90: c[0].set(cv2.CAP_PROP_POS_FRAMES, z); c[1] = z - 1; c[2] = None
        while c[1] < z and c[0].grab(): c[1] += 1; c[2] = None
        if c[2] is None: ok, bi = c[0].retrieve(); c[2] = c[3] = bi if ok else c[3] if c[3] is not None else np.zeros((zh, B, 3), np.uint8)
        im = c[2]
    else:
        if q not in caps:
            a = Image.open(q).convert('RGB'); k = max(B / a.width, zh / a.height) * 1.35
            if k < 1: a = a.resize((round(a.width * k), round(a.height * k)), Image.LANCZOS)
            caps[q] = np.asarray(a)[:, :, ::-1].copy()
        im = caps[q]
    u = (t - e['a0']) / max(e['a1'] - e['a0'], 0.1); fa = e.get('fahrt', 'rein')
    return fuellen(im, B, zh, 1.02 + (0.08 * u if fa == 'rein' else 0.10 * (1 - u) if fa == 'raus' else 0.10), {'links': 0.8 - 1.6 * u, 'rechts': -0.8 + 1.6 * u}.get(fa, 0))


def unten_bild(p, src, tq, t, caps, sz):
    d = p.d; zh = H - sz['naht']; L = d.get('unten', []); i = next((i for i, e in enumerate(L) if e['a0'] <= t < e['a1']), None); e = L[i] if i is not None else None
    def grund():
        if sz['modus'] == 'call': return cam_bild(p, src, tq, sz, 'unten')
        if sz.get('spiel'): x, y, b, h = spielrechteck(p, sz, t); s = vorrat(p, 'spiel', x, y, b, h, B, zh)[0]; return s if s is not None else ausschnitt(src, x, y, b, h, B, zh, cv2.INTER_CUBIC)
        kl = cv2.resize(src, (480, int(480 * src.shape[0] / src.shape[1])), interpolation=cv2.INTER_AREA); return cv2.convertScaleAbs(fuellen(cv2.GaussianBlur(kl, (0, 0), 7), B, zh, 1.05), alpha=.6)      # Fullcam ohne Bild: Szene unscharf und dunkel
    if e is None: o = grund()
    else:
        o = material(p, e, t, zh, caps); r, rest = t - e['a0'], e['a1'] - t; vorher = i and L[i - 1]['a1'] >= e['a0'] - .02; nachher = i + 1 < len(L) and L[i + 1]['a0'] <= e['a1'] + .02
        if e.get('rein', 'schub') == 'schub' and r < .22 and e['a0'] > .05: v = 1 - (1 - r / .22) ** 3; dahinter = material(p, L[i - 1], L[i - 1]['a1'], zh, caps) if vorher else grund(); y = int(round((1 - v) * zh))      # schiebt weich von unten herein
        elif e.get('rein', 'schub') == 'schub' and rest < .16 and not nachher and e['a1'] < p.dauer - .05: v = (1 - rest / .16) ** 2; dahinter = grund(); y = int(round(v * zh))
        else: y = 0
        if y: o = np.vstack([dahinter[:y], o[:zh - y]])
    # Aufkleber oder Chat aktiv: Hintergrund unscharf und dunkler, wie im Vorbild
    st = 0.0
    for k in d.get('kleber', []) + d.get('chat', []) + d.get('unscharf', []):
        if k.get('scharf') or k.get('feld') == 'oben': continue
        st = max(st, weich(min((t - k['a0']) / 0.10, (k['a1'] - t) / 0.12)) if k['a0'] <= t < k['a1'] else 0)
    if st > 0.02:
        kl = cv2.resize(o, (B // 4, zh // 4), interpolation=cv2.INTER_AREA); u = cv2.resize(cv2.GaussianBlur(kl, (0, 0), 0.4 + 4.6 * st), (B, zh)); o = cv2.convertScaleAbs(cv2.addWeighted(o, 1 - min(1, st * 1.6), u, min(1, st * 1.6), 0), alpha=1 - 0.22 * st)
    return o


def kleber_malen(p, o, t, naht):
    """Aufkleber und Chat-Kaertchen. Kommen nach dem Schwarzweiss drauf und bleiben darum farbig, das zieht den Blick."""
    d = p.d
    for k in d.get('kleber', []) + d.get('chat', []):
        if k['a0'] <= t < k['a1']:
            if 'text' in k: sp = chat_sprite(p, k['name'], k['text'], k.get('farbe', '#33ff66'))
            else: sp = bild_sprite(p, k['datei'], int(k.get('b', 0.34) * B), k.get('rund', False), k.get('rahmen'))
            s, bl = pop(t - k['a0'], k['a1'] - t); w = math.sin(t * 2.1 + k.get('x', 0.5) * 9) * 5
            y0, zh = (0, naht) if k.get('feld') == 'oben' else (naht, H - naht); kleben(o, sp, k.get('x', 0.5) * B, y0 + k.get('y', 0.45) * zh + w, s, 1, bl)


def grau(b, k): g = cv2.cvtColor(cv2.cvtColor(b, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR); return cv2.addWeighted(b, 1 - k, cv2.convertScaleAbs(g, alpha=1.05), k, 0)


def zoomen(b, s, cx, cy, dy=0.0, blur=0.0, n=22):
    """Ganzes Bild um (cx, cy) skalieren, verschieben, wahlweise radial verwischen. Raender werden gespiegelt."""
    def einmal(z):
        M = np.array([[z, 0, cx - z * cx], [0, z, cy - z * cy + dy]], np.float32)
        return cv2.warpAffine(b, M, (B, H), flags=cv2.INTER_LINEAR if z >= 0.9 else cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT_101)
    if blur < 0.01: return einmal(s)
    su = np.zeros((H, B, 3), np.float32)
    for i in range(n): cv2.accumulate(einmal(s * (1 + blur * (i / (n - 1) - 0.35))), su)
    return (su / n).astype(np.uint8)


INTRO_S = [(0, .40), (.033, .62), (.067, .82), (.10, .99), (.133, 1.12), (.167, 1.06), (.30, 1.0)]      # am Vorbild Bild fuer Bild abgelesen
INTRO_Y = [(0, 0), (.067, 40), (.10, 125), (.133, 90), (.167, -75), (.20, -70), (.30, 0)]
INTRO_B = [(0, .60), (.033, .34), (.067, .24), (.10, .03), (.133, .16), (.167, .02), (.20, 0)]


def bild(p, n, src, caps):
    d = p.d; t = n / p.fps; fq, _ = p.quellbild(n); tq = fq / p.fps; p.fq, p.caps = fq, caps
    sz = p.szene(tq); naht = sz['naht']; o = cam_bild(p, src, tq, sz); u = unten_bild(p, src, tq, t, caps, sz) if naht < H else None
    for g in d.get('grau', []):
        if g['a0'] <= t < g['a1']:
            k = weich(min((t - g['a0']) / 0.12, (g['a1'] - t) / 0.10, 1)); w = g.get('teil', 'alles')
            if w in ('alles', 'oben'): o = grau(o, k)
            if w in ('alles', 'unten') and u is not None: u = grau(u, k)
    b = o.copy() if u is None else np.vstack([o, u]); ty = int(sz.get('text_y') or (naht if u is not None else 1290)); kleber_malen(p, b, t, naht)
    for w in d['worte']:
        if w['a0'] <= t < w['a1']:
            sp = text_sprite(p, w['text'], w.get('farbe') or d.get('cams', {}).get(w.get('wer'), {}).get('farbe') or S['farbe'], w.get('px')); r = t - w['a0']
            s = .84 + .27 * weich(r / .05) if r < .05 else 1.11 - .11 * weich((r - .05) / .08) if r < .13 else 1.0
            kleben(b, sp, B / 2, ty, s, 1, 2.2 * (1 - r / .03) if r < .03 else 0)
    # Kamera ueber das ganze Bild: ein einziges, sehr langsames Atmen (14 s hin und zurueck), dazu wenige weiche Zooms. Nichts zuckt am Schnitt.
    s = 1.0 + .014 * d.get('atmen', 1.0) * (1 - math.cos(2 * math.pi * t / 14)); dy = 0.0; blur = 0.0
    for z in d.get('zoom', []):
        if z['a0'] <= t < z['a1'] + .6:
            l = max(z['a1'] - z['a0'], .1); an = min(max(z.get('rein', l * .8), .7), l)                    # nie schneller als 0,7 s heran, 0,6 s zurueck
            v = weich((t - z['a0']) / an) if t < z['a1'] else 0.0 if z.get('hart') else 1 - weich((t - z['a1']) / .6)
            s += (min(z['auf'], 1.18) - 1) * v * S['zoom']
    ton = None
    for f in d.get('blitze', []):
        r = t - f['a0']
        if 0 <= r < .62:
            puls = kurve([(0, .15), (.05, 1), (.075, 1), (.15, 0)], r); st = f.get('staerke', 1.0) * S['blitz_staerke']
            s += .016 * puls * st; ton = (f['art'], r, puls, st)
    if t < INTRO_S[-1][0] and d.get('intro', S['intro']):
        s *= kurve(INTRO_S, t); dy += kurve(INTRO_Y, t); blur = kurve(INTRO_B, t)
    if abs(s - 1) > .001 or abs(dy) > .3 or blur: b = zoomen(b, s, B / 2, naht * .52, dy, blur)
    ti = d.get('titel')                                                     # Ueberschrift liegt ueber allem und zoomt nicht mit
    if ti and t < ti.get('bis', 3.5): ende = ti.get('bis', 3.5) - t; kleben(b, titel_sprite(p, ti['text'], ti.get('px', 58)), B / 2, ti.get('y', 236), 1.0, weich(min(1, t / .1 + .25)) * weich(ende / .2))
    if ton:
        art, r, puls, st = ton; f = np.array(TON[art][::-1], np.float32)
        if puls > .05: b = cv2.GaussianBlur(b, (0, 0), .5 + 7 * puls * st)
        x = b.astype(np.float32); hell = .75 * puls * st
        if art != 'weiss' and hell > .01:                                       # auf hellen Flaechen (weisse Wand) kaum aufhellen, sonst bleibt der Blitz dort weiss statt rot
            g = cv2.resize(cv2.GaussianBlur(cv2.resize(cv2.cvtColor(b, cv2.COLOR_BGR2GRAY), (27, 48), interpolation=cv2.INTER_AREA).astype(np.float32), (0, 0), 5), (b.shape[1], b.shape[0])); hell = hell * np.clip((185 - g) / 85, .04, 1)[:, :, None]
        x *= 1 + hell
        k = (.60 if art != 'weiss' else .72) * st * (1 - weich(r / (.58 if art != 'weiss' else .24)))
        if k > .005: x = x * (1 - k * .62) + (x * .45 + f * .78) * (k * .62) + f * (k * .16)
        b = np.clip(x, 0, 255).astype(np.uint8)
    return b


# ---------- Ablauf ----------
def zeiten(p):
    """Quellzeiten aller Eintraege in Videozeiten a0/a1 umrechnen, Blitze auf den Einsatz legen."""
    d = p.d
    for k in ('worte', 'grau', 'unten', 'kleber', 'chat', 'zoom', 'unscharf', 'spielfahrt'):
        for e in d.get(k, []): e['a0'], e['a1'] = p.spanne(e)
    for e in d.get('blitze', []) + d.get('sfx', []): e['a0'] = p.aus(e['t'])
    u = d['unten'] = sorted(d.get('unten', []), key=lambda e: e['a0'])         # Rundungsluecken unter 0,1 s schliessen, sonst blitzt fuer ein Bild der Ersatz durch
    for a, b in zip([None] + u, u + [None]):
        v, n = a['a1'] if a else 0.0, b['a0'] if b else p.dauer
        if 0 < n - v < .1:
            if a: a['a1'] = n
            else: b['a0'] = 0.0
    w = d['worte'] = sorted(d['worte'], key=lambda e: e['a0'])
    if w and d.get('intro', S['intro']) and w[0]['a0'] < .3: w[0]['a0'] = 0.0      # beim Intro-Zoom steht schon Text
    for a, b in zip(w, w[1:]): a['a1'] = min(a['a1'], b['a0']) if b['a0'] - a['a1'] < .28 and b['a0'] - a['a0'] > .05 else a['a1']
    for a, b in zip(w, w[1:]):
        if 0 < b['a0'] - a['a1'] < .28: a['a1'] = b['a0']                    # kein Flackern zwischen zwei Woertern


# Das Bild liegt in Stuecken von einer Sekunde. Zu jedem gehoert ein Abdruck von allem, was darin zu sehen ist: gleicher Abdruck, gleiches Bild.
ZEITLICH = {'worte': (0, 0), 'grau': (0, 0), 'unten': (.25, .25), 'kleber': (0, 0), 'chat': (0, 0), 'zoom': (0, .6), 'unscharf': (0, 0), 'spielfahrt': (0, .3), 'blitze': (0, .62)}      # so viele Sekunden wirkt ein Eintrag vor seinem Anfang und nach seinem Ende noch ins Bild. Aendert sich etwas in bild(), hier nachziehen
OHNE_BILD = ('name', 'link', 'witz', 'kontext', 'teile', 'szenen', 'stille', 'stumm', 'musik', 'spielton', 'sfx', 'lufs', 'angleichen', 'sperren')      # aendert sich nur das, bleibt jedes Bild gleich


def stueck(ordner, i): return os.path.join(ordner, 'arbeit', 'bild', f'{i:04d}.mp4')


def gemerkt(ordner, i):
    """Der Abdruck, mit dem dieses Stueck zuletzt fertig wurde."""
    q = stueck(ordner, i); return open(q + '.txt', encoding='utf-8').read() if os.path.exists(q) and os.path.exists(q + '.txt') else None


def stand(q):
    try: s = os.stat(q); return [s.st_size, round(s.st_mtime, 2)]
    except OSError: return None


def abdruecke(p):
    """Je Stueck ein Abdruck: Programm, Stil, Quellbilder, Aufbau und alle Eintraege, die in dieser Sekunde wirken. Unbekannte Felder zaehlen immer mit: lieber einmal zu viel gerechnet."""
    d, f = p.d, p.fps; kurz = lambda x: hashlib.md5(json.dumps(x, sort_keys=True, default=str).encode()).hexdigest(); ohne = lambda e, weg: {k: v for k, v in e.items() if k not in weg}; im = lambda q: q if os.path.isabs(q) else os.path.join(p.ordner, q)
    immer = kurz([*(open(os.path.join(basis.HIER, x), encoding='utf-8').read() for x in ('bauen.py', 'stil.py')), {k: v for k, v in S.items() if not k.startswith(('sound', 'musik', 'regeln', 'blitze_auf'))}, stil.schriftweg(), stand(stil.schriftweg()), stand(p.quelle), stand(im(d['gesicht_datei'])) if d.get('gesicht_datei') else 0, ohne(d, (*ZEITLICH, *OHNE_BILD))]); A = []
    for i in range(math.ceil(p.n / f)):
        n = range(i * f, min(p.n, (i + 1) * f)); fq = [p.quellbild(k)[0] for k in n]; a, b = i - .05, i + 1.05; sz = {id(z): z for z in (p.szene(q / f) for q in fq)}
        ende = lambda k, e: e if k in ('zoom', 'unten') or 'a1' not in e else {**e, 'a1': min(e['a1'], i + 1.25)}      # wann etwas aufhoert, sieht man erst kurz vorher. Nur Zoom und Bild haengen an der ganzen Laenge
        nah = {k: [ohne(ende(k, e), ('von', 'bis', 't', 'sound', 'db', 'grund')) for e in d.get(k, []) if e['a0'] - v < b and e.get('a1', e['a0']) + z > a] for k, (v, z) in ZEITLICH.items()}
        vorab = [[ohne(e, ('idx',)), stand(im(e['datei'])), [e['idx'].get(q) for q in fq]] for e in p.fluss + p.scharf if any(q in e['idx'] for q in fq)]
        A.append(kurz([immer, i, fq, [ohne(z, ('_g',)) for z in sz.values()], nah, [e['a1'] < p.dauer - .05 for e in nah['unten']], [stand(im(e['datei'])) for e in nah['unten'] + nah['kleber'] if e.get('datei')], vorab]))
    return A


def arbeiter(p, nummern):
    """Rechnet diese Stuecke der Reihe nach. Jedes fertige zaehlt sofort: Wird der Bau unterbrochen, geht es beim naechsten Mal dort weiter."""
    cv2.setNumThreads(2); caps = {}; c = cv2.VideoCapture(p.quelle); pos, src, E, A = -1, None, [], abdruecke(p)

    def fertig(enc, i):
        q = stueck(p.ordner, i)
        if enc.wait(): sys.exit(f'ffmpeg konnte {q} nicht schreiben. Ist die Platte voll?')
        if os.path.exists(q + '.txt'): os.remove(q + '.txt')
        os.replace(q + '.teil.mp4', q); open(q + '.txt', 'w', encoding='utf-8').write(A[i])
    for i in nummern:
        enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{B}x{H}', '-r', str(p.fps), '-i', '-',
                                '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '8', '-threads', '3', '-pix_fmt', 'yuv420p', stueck(p.ordner, i) + '.teil.mp4'], stdin=subprocess.PIPE, creationflags=LEISE); E.append((enc, i))
        for n in range(i * p.fps, min(p.n, (i + 1) * p.fps)):
            fq, _ = p.quellbild(n)
            if fq < pos or fq > pos + 40: c.set(cv2.CAP_PROP_POS_FRAMES, fq); pos = fq - 1
            while pos < fq:
                if not c.grab(): break
                pos += 1; src = None
            if src is None:
                ok, neu = c.retrieve(); src = neu if ok else src
            enc.stdin.write(bild(p, n, src, caps).tobytes())
        enc.stdin.close()
        while len(E) > 1: fertig(*E.pop(0))
    for x in E: fertig(*x)


def einzelbilder(ordner, zeitliste):
    p = Plan(ordner); zeiten(p); caps = {}; c = cv2.VideoCapture(p.quelle); out = []
    for t in zeitliste:
        n = min(int(t * p.fps), p.n - 1); fq, _ = p.quellbild(n); c.set(cv2.CAP_PROP_POS_FRAMES, fq); ok, src = c.read()
        b = cv2.resize(bild(p, n, src, caps), (432, 768), interpolation=cv2.INTER_AREA); cv2.putText(b, f'{t:.2f}', (6, 22), 0, .7, (0, 255, 255), 2); out.append(b)
    while len(out) % 5: out.append(np.zeros_like(out[0]))
    z = os.path.join(ordner, 'ausgabe', 'bilder.jpg'); os.makedirs(os.path.dirname(z), exist_ok=True)
    basis.bild(z, np.vstack([np.hstack(out[i:i + 5]) for i in range(0, len(out), 5)]), 88); print('Bilder:', z)


SR = 48000


def laden(q, von=0.0, dauer=None):
    r = subprocess.run(['ffmpeg', '-v', 'error', *(['-ss', f'{von:.4f}'] if von else []), '-i', q, *(['-t', f'{dauer:.4f}'] if dauer else []),
                        '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32).reshape(-1, 2).copy()


def pegel(x, fenster=0.05):
    """Lautheit der hoerbaren Stellen in dB (obere Haelfte der Fenster), fuer Verhaeltnisse zwischen Stimme, SFX und Musik."""
    k = int(fenster * SR); m = x.mean(1); e = np.array([np.sqrt((m[i:i + k] ** 2).mean()) for i in range(0, max(1, len(m) - k), k)])
    e = e[e > max(e.max() * .1, 1e-5)]; return 20 * np.log10(np.sqrt((e ** 2).mean()) + 1e-9) if len(e) else -99


def angleichen(st):
    """Schreit jemand und redet danach leise, liegen 20 dB dazwischen: Am Handy hoert man dann nur das Schreien. Laute Stellen runter, leise hoch, weich und nur bei grossen Unterschieden. Der Schrei bleibt der lauteste Moment."""
    w = int(.05 * SR); n = len(st) // w
    if n < 20: return st
    e = np.sqrt(np.convolve((st[:n * w].mean(1).reshape(n, w) ** 2).mean(1), np.ones(7) / 7, 'same') + 1e-10); db = 20 * np.log10(e); an = db > max(-46, db.max() - 42)
    if an.sum() < 10: return st
    m = np.median(db[an]); spanne = np.percentile(db[an], 95) - np.percentile(db[an], 20)
    if spanne < 17: return st
    g = np.where(an, np.clip((m - db) * .6, -12, 7), np.nan); i = np.arange(n); g = np.interp(i, i[an], g[an]); k = np.exp(-.5 * (np.arange(-9, 10) / 3) ** 2); g = np.convolve(np.pad(g, 9, 'edge'), k / k.sum(), 'valid')
    print(f'Lautstaerke angeglichen: {spanne:.0f} dB zwischen leise und laut, Aenderung {g.min():+.0f} bis {g.max():+.0f} dB'); return st * (10 ** (np.interp(np.arange(len(st)) / w - .5, i, g) / 20))[:, None].astype(np.float32)


def quellton(p):
    """Ton des Originalclips. Beim ersten Mal aus dem grossen Video geholt, danach aus einer kleinen Datei."""
    import soundfile as sf
    q = os.path.join(p.ordner, 'arbeit', 'quelle_ton.wav')
    if not os.path.exists(q) or os.path.getmtime(q) < os.path.getmtime(p.quelle): schreib(q, laden(p.quelle))
    roh, db, r = sf.read(q, dtype='float32', always_2d=True)[0], p.d.get('spielton'), os.path.join(p.ordner, 'arbeit', 'quelle_cfr.rest.wav')
    if db and os.path.exists(r): x = laden(r)[:len(roh)]; roh[:len(x)] += (10 ** (db / 20) - 1) * x      # Stimme und Rest ergeben zusammen genau das Original, gedreht wird nur am Rest
    elif db: print(f'"spielton" bleibt ohne Wirkung, {r} fehlt (python trennen.py {os.path.join(p.ordner, "arbeit", "quelle_cfr.mp4")})')
    return roh


def klang(name, art=None):
    """Welcher Sound klingt wirklich? Fehlt seine Datei oder ist er verboten, nimmt ein Blitz den Standardsound seiner Farbe: lieber der Vine Boom als ein stummer Blitz.
    -> (Name, Angaben aus sfx.json, Weg oder None, gemessen?)"""
    for k in dict.fromkeys([name, SFX['_standard'].get(art)]):
        if k and k not in S['sounds_nie']:
            s = SFX.get(k) or {'db': -6, 'laenge': 1.2}; q, gemessen = basis.sound(k, s)      # eigener Sound, den sfx.json nicht kennt: einfach <name>.mp3 in den Soundordner legen
            if q: return k, s, q, gemessen
    return name, {}, None, False


def ton(p):
    d = p.d; roh = quellton(p); n = int(round(p.dauer * SR)); st = np.zeros((n, 2), np.float32); r = int(.008 * SR)
    for (a, b), s in zip(p.bt, p.start):
        x = roh[int(a / p.fps * SR):int(b / p.fps * SR)].copy(); k = min(r, len(x) // 2)
        x[:k] *= np.linspace(0, 1, k)[:, None]; x[-k:] *= np.linspace(1, 0, k)[:, None]; i = int(s / p.fps * SR); m = min(len(x), n - i); st[i:i + m] = x[:m]
    for e in d.get('stumm', []):                                            # Fluch ausblenden (Quellzeiten)
        i, j = int(p.aus(e[0]) * SR), int(p.aus(e[1]) * SR); st[i:j] *= .02
    # Stimme verdichten, damit leise Mitspieler neben dem Streamer verstaendlich bleiben
    if d.get('angleichen', True): st = angleichen(st)
    q = os.path.join(p.ordner, 'arbeit', 'stimme_roh.wav'); schreib(q, st); r2 = subprocess.run(['ffmpeg', '-v', 'error', '-i', q, '-af',
        'highpass=f=70,acompressor=threshold=0.09:ratio=3.2:attack=6:release=140:makeup=1.6', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    st = np.frombuffer(r2, np.float32).reshape(-1, 2)[:n].copy(); st = np.vstack([st, np.zeros((n - len(st), 2), np.float32)]); ps = pegel(st)
    fx = np.zeros((n, 2), np.float32); liste = []
    ev = [(0.0, {'sound': 'intro'})] if d.get('intro', S['intro']) else []
    ev += [(e['a0'], {'sound': e.get('sound') or SFX['_standard'][e['art']], 'db': e.get('db', 0), 'art': e['art']}) for e in d.get('blitze', []) if e.get('sound') != 'keiner']
    ev += [(e['a0'], e) for e in d.get('sfx', [])]
    ev += [(e['a0'], {'sound': e.get('sound', 'pop'), 'db': e.get('db', 0)}) for e in d.get('kleber', []) + d.get('chat', []) if e.get('sound') != 'keiner']
    for t, e in sorted(ev, key=lambda z: z[0]):
        name, s, q, gemessen = klang(e['sound'], e.get('art')); warum = 'ist in mein-stil.json verboten' if e['sound'] in S['sounds_nie'] else 'fehlt'
        if not q: print(f"Sound '{e['sound']}' {warum}, uebersprungen" + (f" (welche Datei wohin gehoert: {MAT}/sfx/LIES MICH.txt)" if warum == 'fehlt' else '')); continue
        if name != e['sound']: print(f"Sound '{e['sound']}' {warum}, stattdessen '{name}'" + (f" (welche Datei wohin gehoert: {MAT}/sfx/LIES MICH.txt)" if warum == 'fehlt' else ''))
        if gemessen: x = laden(q, s.get('von', 0), e.get('laenge') or s.get('laenge'))
        else:                                                                # eigene Datei: Stille am Anfang und den Anschlag selbst finden
            x = laden(q); w = int(.005 * SR); hk = np.array([np.abs(x[i:i + w]).max() for i in range(0, max(1, len(x) - w), w)]); a = int(np.argmax(hk > hk.max() * .04)); s = {**s, 'vor': min(.3, float(np.argmax(hk[a:] > hk.max() * .5)) * .005)}
            x = x[a * w:a * w + int((e.get('laenge') or s.get('laenge', 1)) * SR)].copy()
        k = min(int(.03 * SR), len(x) // 3); x[-k:] *= np.linspace(1, 0, k)[:, None]
        soll = ps + s.get('db', -6) + SFX.get('_pegel', 0) + S['sounds_db'] + e.get('db', 0); x *= 10 ** ((soll - pegel(x)) / 20)
        i = max(0, int((t - s.get('vor', 0)) * SR)); m = min(len(x), n - i)
        if m > 0: fx[i:i + m] += x[:m]; liste.append(f'{t:.2f}s {name}')
    mu = np.zeros((n, 2), np.float32); M = musik.aufloesen(d.get('musik'))      # None: ohne Musik, oder die Datei fehlt (dann steht da, welche)
    if M:
        mu = musik.spur(M, n); h = np.convolve(np.abs(st + fx).mean(1), np.ones(int(.2 * SR)) / int(.2 * SR), 'same'); mu *= (1 - .35 * np.clip(h / (10 ** (ps / 20)), 0, 1))[:, None]      # weicht der Stimme etwas aus, setzt aber nie aus
        mu = musik.unter(mu, st, M['abstand'], fx); k = int(.25 * SR); mu[-k:] *= np.linspace(1, .0, k)[:, None]; print(f"Musik: {M['name']}, ab {M['von']} s, Ziel {M['abstand']} unter der Stimme")
    k = int(.09 * SR); st[-k:] *= np.linspace(1, 0, k)[:, None]; fx[-k:] *= np.linspace(1, 0, k)[:, None]      # weicher Schluss, kein Knacken
    schreib(os.path.join(p.ordner, 'arbeit', 'mix_roh.wav'), st + fx + mu); schreib(os.path.join(p.ordner, 'arbeit', 'spur_sfx.wav'), fx); schreib(os.path.join(p.ordner, 'arbeit', 'spur_stimme.wav'), st); schreib(os.path.join(p.ordner, 'arbeit', 'spur_musik.wav'), mu)
    q, z = os.path.join(p.ordner, 'arbeit', 'mix_roh.wav'), os.path.join(p.ordner, 'arbeit', 'mix.wav'); lufs = d.get('lufs', -12); gain = 0.0
    for _ in range(3):                                                      # Verstaerkung plus Limiter, nachmessen, nachstellen
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', q, '-af', f'volume={gain:.2f}dB,alimiter=limit=0.79:attack=3:release=60:level=false', '-ar', str(SR), z], check=True); l, tp = lautheit(z)
        if abs(l - lufs) < .4: break
        gain += lufs - l
    if pegel(fx) > -98: print(f'Sounds gegen die Stimme {pegel(fx) - ps:+.1f} dB')
    print(f'Ton: {l:.1f} LUFS, Spitze {tp:.1f} dBTP, Stimme {ps:.1f} dB, SFX: ' + ', '.join(liste)); return z


def schreib(q, x): import soundfile as sf; sf.write(q, x, SR, subtype='FLOAT')


def lautheit(q):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', q, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='replace').stderr; z = r[r.rindex('Summary'):]
    return float(z.split('I:')[1].split('LUFS')[0]), float(z.split('Peak:')[1].split('dBFS')[0])


def ablegen(von, nach):
    """Kopiert das fertige Video. Ist die alte Fassung noch in einem Player offen, sperrt Windows sie: Dann kommt die neue daneben."""
    for k in range(2, 50):
        try: shutil.copy2(von, nach); return nach
        except PermissionError: print(f'{nach} ist noch in einem Player offen, die neue Fassung kommt daneben'); nach = re.sub(r'(-neu\d+)?\.mp4$', f'-neu{k}.mp4', nach)


def main():
    ordner = os.path.abspath(sys.argv[1]) if '--stuecke' in sys.argv else basis.ordner(sys.argv[1]); t0 = time.time()
    if '--bilder' in sys.argv: return einzelbilder(ordner, [float(x) for x in sys.argv[sys.argv.index('--bilder') + 1].split(',')])
    p = Plan(ordner); zeiten(p); name = p.d.get('name') or os.path.basename(ordner); aus = os.path.join(ordner, 'ausgabe', name + '.mp4'); merk = os.path.join(ordner, 'arbeit', 'bild', 'stand.json')
    if '--stuecke' in sys.argv: return arbeiter(p, [int(x) for x in sys.argv[sys.argv.index('--stuecke') + 1].split(',')])
    for q in (aus, merk): os.makedirs(os.path.dirname(q), exist_ok=True)
    merken = lambda x: json.dump(x, open(merk, 'w', encoding='utf-8')); alt = json.load(open(merk, encoding='utf-8')) if os.path.exists(merk) else {}
    mix = ton(p); neu = abdruecke(p); offen = [i for i, x in enumerate(neu) if '--alles' in sys.argv or gemerkt(ordner, i) != x]
    if offen:
        merken({})                                                               # das alte Video passt nicht mehr zu den Stuecken
        k = min(int(os.environ.get('SE_KERNE') or basis.E['kerne']), max(1, len(offen) // 3))
        if len(offen) < 4: arbeiter(p, offen)
        else:
            pr = [subprocess.Popen([sys.executable, os.path.abspath(__file__), ordner, '--stuecke', ','.join(str(x) for x in offen[round(i * len(offen) / k):round((i + 1) * len(offen) / k)])], creationflags=LEISE) for i in range(k)]
            if any([q.wait() for q in pr]): sys.exit('Fehler beim Rendern')
    for x in os.listdir(os.path.dirname(merk)):                                  # Reste, wenn das Video kuerzer geworden ist
        if x[:4].isdigit() and (int(x[:4]) >= len(neu) or '.teil.' in x): os.remove(os.path.join(os.path.dirname(merk), x))
    print(f'Bild: {len(offen)} von {len(neu)} Sekunden neu gerechnet' if offen else 'Bild: unveraendert, nur der Ton ist neu')
    if not offen and alt.get('stuecke') == neu and alt.get('video') and alt['video'] == stand(aus): ein, wie = ['-i', aus], ['-c:v', 'copy']      # das Bild ist schon fertig kodiert
    else:
        l = os.path.join(os.path.dirname(merk), 'liste.txt'); open(l, 'w', encoding='utf-8').write(''.join(f"file '{i:04d}.mp4'\n" for i in range(len(neu)))); bit = int(min(16e6, 47e6 * 8 / p.dauer - 2e5))
        ein, wie = ['-f', 'concat', '-safe', '0', '-i', l], [*basis.encoder(bit), '-g', str(2 * p.fps), '-pix_fmt', 'yuv420p']
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ein, '-i', mix, '-map', '0:v', '-map', '1:a', *wie, '-c:a', 'aac', '-b:a', '256k', '-t', f'{p.dauer:.4f}', '-movflags', '+faststart', aus + '.teil.mp4'], check=True)
    try: os.replace(aus + '.teil.mp4', aus)
    except PermissionError: sys.exit(f'{aus} ist noch in einem Player offen. Dort schliessen und denselben Befehl noch einmal starten, gerechnet ist schon alles')
    merken({'stuecke': neu, 'video': stand(aus)}); os.makedirs(f'{basis.WURZEL}/04_Fertig', exist_ok=True); fertig = ablegen(aus, f'{basis.WURZEL}/04_Fertig/{name}.mp4')
    print(f'{fertig}\n{p.dauer:.1f} s, {p.fps} fps, {os.path.getsize(aus) / 1e6:.1f} MB, gebaut in {time.time() - t0:.0f} s')


if __name__ == '__main__':
    main()
