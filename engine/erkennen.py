"""Alles, was im Bild von selbst erkannt wird: Cam, Fullcam, Kacheln eines Calls, wer spricht, eingebrannte Untertitel, Chat, Leerlauf oder Action.

Wird von vorbereiten.py benutzt. Zum Ausprobieren einzeln:   python erkennen.py <video>     (druckt, was gefunden wird)
"""
import json, os, subprocess, sys
import basis      # als Erstes: nimmt das richtige Python, findet ffmpeg, stellt Umlaute ein
import cv2
import numpy as np

B, H = 1080, 1920


# ---------- Grundlagen ----------
def probe(q):
    r = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,avg_frame_rate', '-show_entries', 'format=duration', '-of', 'json', q], capture_output=True, text=True, encoding='utf-8', errors='replace', check=True).stdout)
    s = r['streams'][0]; z, n = map(int, s['avg_frame_rate'].split('/')); return s['width'], s['height'], z / max(n, 1), float(r['format']['duration'])


def stichproben(q, W, HQ, von, bis, n=24):
    schnell = ['-skip_frame', 'nokey'] if bis - von > n * .55 else []              # nur Schluesselbilder dekodieren, die stehen alle 0,5 s
    r = subprocess.run(['ffmpeg', '-v', 'error', *schnell, '-ss', f'{von:.3f}', '-t', f'{bis - von:.3f}', '-i', q, '-vf', f'fps={n / max(bis - von, .5):.4f}', '-frames:v', str(n), '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.uint8).reshape(-1, HQ, W, 3)


def kanten(f):
    """Kanten, die ueber den ganzen Clip stillstehen. Gameplay bewegt sich, der Rand der Cam nicht."""
    f = f[::max(1, len(f) // 10)]; g = f[..., 1].astype(np.int16); gy = np.median(np.abs(np.diff(g, axis=1)), axis=0) > 15; gx = np.median(np.abs(np.diff(g, axis=2)), axis=0) > 15
    gy = gy | np.r_[gy[1:], gy[-1:] * 0] | np.r_[gy[:1] * 0, gy[:-1]]; gx = gx | np.c_[gx[:, 1:], gx[:, -1:] * 0] | np.c_[gx[:, :1] * 0, gx[:, :-1]]; return gy, gx


def _lauf(zeile, mindest, luecke=3):
    i = np.flatnonzero(zeile)
    if not len(i): return False
    br = np.flatnonzero(np.diff(i) > luecke); return bool((np.r_[i[br], i[-1]] + 1 - np.r_[i[0], i[br + 1]] >= mindest).any())


def finde_cam(gy, gx, W, HQ, schwelle=0.7):
    """Facecam = Rechteck aus stillstehenden Kanten, 3,5 bis 40 % der Flaeche."""
    ze = np.array([0] + [y + 1 for y in range(HQ - 1) if _lauf(gy[y], W * .08)] + [HQ]); sp = np.array([0] + [x + 1 for x in range(W - 1) if _lauf(gx[:, x], HQ * .08)] + [W])
    cy = np.c_[np.zeros((HQ - 1, 1)), np.cumsum(gy, 1)]; cx = np.r_[np.zeros((1, W - 1)), np.cumsum(gx, 0)]; k = []
    li, re = [v.ravel() for v in np.meshgrid(np.arange(len(sp)), np.arange(len(sp)), indexing='ij')]; br = sp[re] - sp[li]; g = br >= .1 * W; li, re, br = li[g], re[g], br[g]      # alle Spaltenpaare auf einmal
    waag = np.array([np.ones(len(li)) if y in (0, HQ) else (cy[y - 1, sp[re]] - cy[y - 1, sp[li]]) / br for y in ze])
    for i, o in enumerate(ze):
        for j in range(i + 1, len(ze)):
            u = ze[j]; ho = u - o
            if not HQ * .12 <= ho <= HQ * .75: continue
            senk = np.array([1.0 if x in (0, W) else (cx[u, x - 1] - cx[o, x - 1]) / ho for x in sp]) if ho else None
            d = np.minimum.reduce([waag[i], waag[j], senk[li], senk[re]]); fl = br * ho / (W * HQ); rand = int(o != 0) + int(u != HQ) + (li > 0) + (re < len(sp) - 1)
            for q in np.flatnonzero((d >= schwelle) & (fl >= .035) & (fl <= .4) & (br / ho >= .9) & (br / ho <= 2.6) & (rand >= 2)): k.append((int(br[q] * ho), float(d[q]), int(sp[li[q]]), int(o), int(br[q]), int(ho)))
    if not k: return None
    _, _, l, t, w, h = max(k, key=lambda v: v[:2])
    innen = [v for v in k if l <= v[2] <= l + 25 and t <= v[3] <= t + 25 and l + w - 25 <= v[2] + v[4] <= l + w and t + h - 25 <= v[3] + v[5] <= t + h]      # Zierrahmen: das innere Rechteck zaehlt
    _, _, l, t, w, h = min(innen, key=lambda v: v[0]); return [l + (l > 0), t + (t > 0), w - (l > 0) - (l + w < W), h - (t > 0) - (t + h < HQ)]


def finde_kante(gy, W, HQ):
    """Hochkant-Export von Twitch: durchgehende waagerechte Kante zwischen Cam oben und Spiel unten."""
    a = gy.mean(1); lo, hi = int(HQ * .15), int(HQ * .75); y = lo + int(np.argmax(a[lo:hi])); return y + 1 if a[y] >= .5 else None


# ---------- Gesichter ----------
def yunet(gr, grenze=.6): return cv2.FaceDetectorYN.create('onnx', np.fromfile(basis.YUNET, np.uint8), np.zeros(0, np.uint8), gr, grenze)      # aus dem Speicher, sonst scheitern Umlaute im Weg


def gesichter(q, rect=None, schritt=0.1, von=0.0, bis=1e9, merke=None):
    """Alle 0,1 s. rect = nur dort suchen (vergroessert, damit kleine Gesichter gefunden werden). -> [[t, cx, cy, hoehe, sicherheit]]
    merke: Liste, in die alle 0,2 s das Gesicht als kleines Bild kommt (t, cx, cy, hoehe, bild). Spart mund.jpg einen eigenen Durchgang durch das grosse Video."""
    c = cv2.VideoCapture(q); fps = c.get(cv2.CAP_PROP_FPS); W, HQ = int(c.get(3)), int(c.get(4)); x, y, b, h = rect or (0, 0, W, HQ)
    k = min(3.0, 640 / b) if rect else 960 / W; gr = (int(b * k), int(h * k)); d = yunet(gr); aus, n, alle = [], int(von * fps), max(1, round(fps * schritt)); c.set(cv2.CAP_PROP_POS_FRAMES, n)
    while n / fps < bis and c.grab():
        if n % alle == 0:
            _, f = c.retrieve(); _, g = d.detect(cv2.resize(f[y:y + h, x:x + b], gr))
            if g is not None:
                for v in sorted(g, key=lambda v: -v[2] * v[3])[:4]:
                    cx, cy, gh = x + (v[0] + v[2] / 2) / k, y + (v[1] + v[3] / 2) / k, v[3] / k; aus.append([round(n / fps, 3), cx, cy, gh, float(v[-1])])
                    if merke is not None and n % (2 * alle) == 0:
                        r = gh * 1.1; s = f[int(max(0, cy - r)):int(cy + r), int(max(0, cx - r)):int(cx + r)]
                        if s.size: merke.append((n / fps, cx, cy, gh, cv2.resize(s, (120, 120), interpolation=cv2.INTER_AREA)))
        n += 1
    return aus


def treu(ges):
    """Bei mehreren Gesichtern dem zuletzt verfolgten treu bleiben: je Bild ein Gesicht."""
    if not ges: return []
    t0 = ges[0][0]; letzt = max((v for v in ges if v[0] < t0 + 1.5), key=lambda v: v[3]); o = []
    for t in sorted({v[0] for v in ges}): letzt = min((v for v in ges if v[0] == t), key=lambda v: abs(v[1] - letzt[1]) + abs(v[2] - letzt[2])); o.append([round(float(x), 2) for x in letzt[:4]])
    return o


def echte_gesichter(f, rect=None):
    """Nur lebendige Gesichter in den Stichproben: gezeichnete Figuren im Spielmenue stehen still. -> [[bild, cx, cy, hoehe]]"""
    x, y, b, h = rect or (0, 0, f.shape[2], f.shape[1]); k = min(3.0, 640 / b) if rect else 960 / f.shape[2]; gr = (int(b * k), int(h * k)); d = yunet(gr); o = []
    for i, bi in enumerate(f):
        _, g = d.detect(cv2.resize(cv2.cvtColor(bi[y:y + h, x:x + b], cv2.COLOR_RGB2BGR), gr))
        if g is not None: o += [[i, x + (v[0] + v[2] / 2) / k, y + (v[1] + v[3] / 2) / k, v[3] / k] for v in g]
    lebt = []
    for v in o:
        r = v[3] * .6; x0, x1, y0, y1 = int(max(0, v[1] - r)), int(v[1] + r), int(max(0, v[2] - r)), int(v[2] + r); s = f[:, y0:y1, x0:x1].astype(np.int16)
        nah = [w for w in o if abs(w[1] - v[1]) + abs(w[2] - v[2]) < v[3] * 1.6]
        if np.median(np.abs(np.diff(s, axis=0)).mean((1, 2, 3))) > 2.5 and len({w[0] for w in nah}) >= len(f) * .25: lebt.append(v)
    return np.array(lebt or np.zeros((0, 4)))


def cam_um_gesicht(f, m, W, HQ):
    """Rand der Cam rund um ein bekanntes Gesicht, auch schwache Kanten (dunkles Zimmer auf dunkler Oberflaeche). -> Rechteck oder None"""
    f = f[::max(1, len(f) // 10)]; g = f[..., 1].astype(np.int16); cx, cy, h = m; ky, kx = [np.median(np.abs(np.diff(g, axis=a)), axis=0) > 3 for a in (1, 2)]
    def linien(k, a0, a1, von1, bis1, von2, bis2):
        d = k[:, int(max(0, a0)):int(a1)].mean(1); n = np.minimum(np.roll(d, 2), np.roll(d, -2)); i = np.flatnonzero((d > .5) & (d - n > .25)) + 1
        return i[(i > von1) & (i < bis1)], i[(i > von2) & (i < bis2)]
    o, u = linien(ky, cx - 1.2 * h, cx + 1.2 * h, cy - 5 * h, cy - .6 * h, cy + .8 * h, cy + 5 * h); l, r = linien(kx.T, cy - 1.2 * h, cy + 1.2 * h, cx - 6 * h, cx - .8 * h, cx + .8 * h, cx + 6 * h)
    t, b, a, e = [v.ravel() for v in np.meshgrid(np.r_[0, o], np.r_[u, HQ], np.r_[0, l], np.r_[r, W], indexing='ij')]; w, ho = e - a, b - t
    sy = np.c_[np.zeros(HQ - 1), np.cumsum(ky, 1)]; sx = np.r_[np.zeros((1, W - 1)), np.cumsum(kx, 0)]; z, s = lambda y: np.clip(y - 1, 0, HQ - 2), lambda x: np.clip(x - 1, 0, W - 2)
    d = np.minimum.reduce([np.where(t == 0, 1, (sy[z(t), e] - sy[z(t), a]) / w), np.where(b == HQ, 1, (sy[z(b), e] - sy[z(b), a]) / w), np.where(a == 0, 1, (sx[b - (b == HQ), s(a)] - sx[t, s(a)]) / ho), np.where(e == W, 1, (sx[b - (b == HQ), s(e)] - sx[t, s(e)]) / ho)])
    gut = (w / ho >= 1.1) & (w / ho <= 2.3) & (ho > 2 * h) & (ho < 7 * h) & ((t > 0).astype(int) + (b < HQ) + (a > 0) + (e < W) >= 2) & (d >= .55)
    if not gut.any(): return None
    i = np.flatnonzero(gut)[np.argmax(d[gut])]; return [int(v) for v in (a[i] + (a[i] > 0), t[i] + (t[i] > 0), w[i] - (a[i] > 0) - (e[i] < W), ho[i] - (t[i] > 0) - (b[i] < HQ))]


# ---------- Call: mehrere Personen in Kacheln (Discord, Zoom, Teams, TikTok-Live) ----------
def _baender(voll, mindest):
    """Zusammenhaengende True-Laeufe mit Mindestlaenge -> [(von, bis)]"""
    d = np.diff(np.r_[0, voll.astype(int), 0]); return [(int(a), int(b)) for a, b in zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)) if b - a >= mindest]


def raster(f):
    """Kacheln eines Calls: gleich grosse Rechtecke, getrennt durch einfarbige Fugen. -> [[x, y, b, h]] mit lebendigem Gesicht, sonst []
    Gerechnet wird auf dem Median ueber die Zeit, darum stoeren weder Bewegung noch eingebrannte Untertitel."""
    m = np.median(f[:: max(1, len(f) // 12)], 0).astype(np.int16); HQ, W = m.shape[:2]; ecken = np.concatenate([m[:6, :].reshape(-1, 3), m[-6:, :].reshape(-1, 3), m[:, :6].reshape(-1, 3), m[:, -6:].reshape(-1, 3)])
    grund = np.median(ecken, 0); fremd = (np.abs(m - grund) > 9).any(2); o = []
    for y0, y1 in _baender(fremd.mean(1) > .12, HQ * .12):
        for x0, x1 in _baender(fremd[y0:y1].mean(0) > .30, W * .08): o.append([x0, y0, x1 - x0, y1 - y0])
    if len(o) < 2: return []
    g = np.median([v[2] * v[3] for v in o]); o = [v for v in o if .5 * g < v[2] * v[3] < 2 * g and .4 < v[2] / v[3] < 2.6]
    o = [v for v in o if len(echte_gesichter(f[::3], v))]; return o if len(o) >= 2 else []


def innenbild(f, r):
    """Steht in der Kachel ein schmales Hochkantbild mit leeren Seiten (Handy)? Dann nur das Bild nehmen."""
    x, y, b, h = r; s = f[:, y + 6:y + h - 6, x + 6:x + b - 6].astype(np.int16); m = np.median(s, 0); rand = np.median(m[:, :8].reshape(-1, 3), 0); voll = (np.abs(m - rand) > 9).any(2).mean(0) > .5
    k = _baender(voll, b * .2)
    if len(k) == 1 and k[0][1] - k[0][0] < b * .75: return [x + 6 + k[0][0] + 1, y + 3, k[0][1] - k[0][0] - 2, h - 6]
    return [x + 4, y + 4, b - 8, h - 8]


def namensschild(f, r):
    """Blendet das Programm unten links in der Kachel den Namen ein (Discord, Zoom)? -> Sperrzone oder None"""
    x, y, b, h = r; n = 0; g = f[::max(1, len(f) // 14), y + h - 36:y + h - 6, x + 8:x + int(b * .45)]
    for s in g: n += ((s.min(2) > 185) & (cv2.blur((s.max(2) < 95).astype(np.float32), (15, 9)) > .35)).mean() > .0028       # kleine helle Schrift auf dunkler Pille
    return [x, y + h - 40, int(b * .45), 40] if n >= len(g) * .2 else None


def beobachten(q, kacheln, cams, schritt=0.1):
    """Ein Durchlauf fuer alle Personen: Gesicht, Mundbewegung, leuchtender Sprecherrahmen, Bewegung. -> {name: {'t','gesicht','mund','rahmen','bewegung'}}"""
    c = cv2.VideoCapture(q); fps = c.get(5); alle = max(1, round(fps * schritt)); n = 0; D = {k: {'t': [], 'gesicht': [], 'mund': [], 'rahmen': [], 'bewegung': []} for k in cams}; letzt, det = {}, {}
    while c.grab():
        if n % alle: n += 1; continue
        _, f = c.retrieve(); t = round(n / fps, 3); n += 1
        for k, r in cams.items():
            x, y, b, h = r; z = min(3.0, 352 / b); gr = (int(b * z), int(h * z)); det.setdefault(k, yunet(gr, .5)); s = f[y:y + h, x:x + b]; d = D[k]; g = det[k].detect(cv2.resize(s, gr))[1] if len(d['t']) % 2 == 0 else None; d['t'].append(t); a = letzt.setdefault(k, {}); mu = d['mund'][-1] if d['mund'] and g is None else 0.0
            if g is not None:
                v = max(g, key=lambda v: v[-1] + .1 * min(1, v[3] / gr[1] * 3)); d['gesicht'].append([t, x + (v[0] + v[2] / 2) / z, y + (v[1] + v[3] / 2) / z, v[3] / z, float(v[-1])]); mx, my, w = (v[10] + v[12]) / 2 / z, (v[11] + v[13]) / 2 / z, v[2] / z * .32      # Mundwinkel
                m = s[int(max(0, my - w)):int(my + w), int(max(0, mx - w)):int(mx + w)]
                if m.size:
                    m = cv2.resize(cv2.cvtColor(m, cv2.COLOR_BGR2GRAY), (24, 24), interpolation=cv2.INTER_AREA).astype(np.float32); m = (m - m.mean()) / (m.std() + 8)
                    if 'mund' in a: mu = float(np.abs(m - a['mund']).mean())
                    a['mund'] = m
            d['mund'].append(mu); kl = cv2.resize(s, (48, 27), interpolation=cv2.INTER_AREA).astype(np.int16); d['bewegung'].append(float(np.abs(kl - a['bild']).mean()) if 'bild' in a else 0.0); a['bild'] = kl
            X, Y, BB, _ = kacheln.get(k, r); ra = 0.0; innen = np.median(f[Y + 8:Y + 12, X + 20:X + BB - 20].reshape(-1, 3), 0)      # eine helle Wand ist kein Rahmen: die Linie muss sich vom Bild darunter abheben
            for z0 in f[max(0, Y - 1):Y + 4, X + 20:X + BB - 20].astype(np.int16):                          # die leuchtende Linie ist nur 1 bis 3 Pixel dick, die beste Zeile zaehlt
                li = np.median(z0, 0)
                if li.max() - li.min() > 28 and np.abs(li - innen).max() > 24: ra = max(ra, float((np.abs(z0 - li) < 26).all(1).mean()))
            d['rahmen'].append(ra)
    return D


def sprecher(D, worte):
    """Wer sagt welchen Satz? Entschieden wird je Satz, nicht je Wort: der leuchtende Rahmen zaehlt doppelt, dazu die Mundbewegung.
    Traegt 'wer' und 'sicher' (0 bis 1) in die Woerter ein. Wer nur lacht, dessen Rahmen leuchtet auch, darum immer mit personen.jpg pruefen."""
    ra = any(max(d['rahmen'] or [0]) > .6 for d in D.values()); i = 0
    while i < len(worte):
        j = i + 1
        while j < len(worte) and worte[j]['s'] - worte[j - 1]['s'] < .75 and not worte[j - 1]['w'].endswith(('.', '!', '?')): j += 1
        von, bis = worte[i]['s'], min(worte[j - 1]['e'], worte[j - 1]['s'] + .6); p = {}
        for k, d in D.items():
            t = np.array(d['t']); z = (t >= von - .05) & (t <= bis + .05); z[np.abs(t - von).argmin()] = True; mu = np.array(d['mund']); r = np.array(d['rahmen']) > .6
            p[k] = (2.0 * r[z].mean() + .4 * (r[z].mean() - r.mean()) if ra else 0) + min(1.2, float(mu[z].mean() / (np.percentile(mu, 75) + .15)))
        o = sorted(p.items(), key=lambda v: -v[1])
        for w in worte[i:j]: w['wer'], w['sicher'] = o[0][0], round(float(min(1, (o[0][1] - (o[1][1] if len(o) > 1 else 0)) / 1.2)), 2)
        i = j


# ---------- Einblendungen, die nicht ins Video sollen ----------
def _schrift(f):
    """Helle oder bunte Striche mit dunkler Kontur oder auf dunklem Grund: so sieht eingeblendete Schrift aus."""
    o = np.zeros(f.shape[:3], bool); w = np.zeros(f.shape[:3], bool); kv, kh = np.ones((6, 1), np.uint8), np.ones((1, 6), np.uint8)
    for i, b in enumerate(f):
        r, g, bl = cv2.split(b); mn, mx = cv2.min(cv2.min(r, g), bl), cv2.max(cv2.max(r, g), bl); du = (mx < 85).astype(np.uint8); hell = (mn > 200) | ((mx > 190) & (cv2.subtract(mx, mn) > 90))
        ob, un, li, re = cv2.dilate(du, kv, anchor=(0, 5)), cv2.dilate(du, kv, anchor=(0, 0)), cv2.dilate(du, kh, anchor=(5, 0)), cv2.dilate(du, kh, anchor=(0, 0))      # dunkel innerhalb von 5 Pixeln darueber, darunter, links, rechts
        o[i] = hell & ((ob & un) | (li & re)).astype(bool); w[i] = o[i] & (mn > 215)
    return o, w


def einblendungen(f):
    """Eingebrannte Twitch-Untertitel und Chat-Fenster. -> [{'art': 'untertitel'|'chat', 'rect': [x, y, b, h]}]"""
    f = f[::max(1, len(f) // 14)]; HQ, W = f.shape[1:3]; tx, weiss = _schrift(f); o = []
    # Untertitel: mittig, untere Haelfte, dieselben Zeilen, wechselnder Inhalt, nicht in jedem Bild
    x0, x1 = int(W * .1), int(W * .9); t = weiss[:, :, x0:x1]; cnt = t.sum(2); mi = np.where(cnt > 0, (t * np.arange(x0, x1)).sum(2) / np.maximum(cnt, 1), 0)
    tr = (cnt > W * .01) & (np.abs(mi - W / 2) < W * .15); ze = np.flatnonzero(tr.sum(0) >= 2); px = weiss.mean(0)
    if len(ze):
        br = np.flatnonzero(np.diff(ze) > 20)
        for a, e in zip(np.r_[ze[0], ze[br + 1]], np.r_[ze[br], ze[-1]]):
            p = px[a:e + 1]
            if ((p > .05).any() and p[p > .05].mean() > .5) or (a + e) / 2 < HQ * .45 or not HQ * .012 < e - a < HQ * .16: continue
            s = np.flatnonzero(weiss[:, a:e + 1, x0:x1].any((0, 1))) + x0; o.append({'art': 'untertitel', 'rect': [int(max(0, s.min() - 14)), int(max(0, a - 14)), int(min(W, s.max() + 14) - max(0, s.min() - 14)), int(min(HQ, e + 15) - max(0, a - 14))]})
    # Chat: viele Schriftzeilen uebereinander, am selben linken Rand, in fast jedem Bild
    k = 20; hz, bz = HQ // k, W // k; z = tx[:, :hz * k, :bz * k].reshape(len(f), hz, k, bz, k).mean((2, 4)); an = ((z > .05) & (z < .55)).mean(0) > .55; je = (z > .05).any(0)
    an = cv2.morphologyEx(an.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 5), np.uint8)); n, _, st, _ = cv2.connectedComponentsWithStats(an)
    for x, y, b, h, fl in st[1:]:
        if b * k > W * .07 and h * k > HQ * .12 and fl > b * h * .35 and b * k < W * .45:
            while x + b < bz and je[y:y + h, x + b].mean() > .3 and b * k < W * .4: b += 1      # lange Zeilen reichen weiter nach rechts als der Durchschnitt
            o.append({'art': 'chat', 'rect': [int(max(0, x * k - k)), int(max(0, y * k - k)), int(min(W, (b + 2) * k)), int(min(HQ, (h + 2) * k))]})
    return o


def freischneiden(rect, sperren, gesicht=None, mindest=.5):
    """Rechteck so verkleinern, dass keine Sperrzone mehr darin liegt, das Gesicht aber ganz bleibt. Geht es nicht, bleibt es wie es ist (mit Meldung)."""
    x, y, b, h = rect; art = []
    for s in sperren:
        sx, sy, sb, sh = s
        if sx >= x + b or sy >= y + h or sx + sb <= x or sy + sh <= y: continue
        k = [[x, y, sx - x, h], [sx + sb, y, x + b - sx - sb, h], [x, y, b, sy - y], [x, sy + sh, b, y + h - sy - sh]]; gut = []
        for v in k:
            if v[2] < b * mindest * .8 or v[3] < h * mindest: continue
            if gesicht is not None and not (v[0] <= gesicht[0] - gesicht[2] * .6 and gesicht[0] + gesicht[2] * .6 <= v[0] + v[2] and v[1] <= gesicht[1] - gesicht[2] * .6 and gesicht[1] + gesicht[2] * .55 <= v[1] + v[3]): continue
            gut.append(v)
        if gut: x, y, b, h = max(gut, key=lambda v: min(v[2], v[3] * 1.2) * min(v[3], v[2] * 1.2)); art.append('weg')
        else: art.append('BLEIBT')
    return [int(x), int(y), int(b), int(h)], art


# ---------- Umschalten und Aufbau ----------
def wechsel(q, W, HQ, dauer, klein=None, mindest=1.6):
    """Schaltet der Streamer mitten im Clip um (Fullcam <-> Bildschirm mit kleiner Cam)? -> Zeiten der Umschaltung"""
    if W < HQ: return []
    s = .4; g = [[v[0], v[1], v[2], v[3] * f_, v[4]] for f_ in [W / (640 if klein else W)] for v in gesichter(klein or q, None, s)]; n = int(dauer / s) + 1; gross = np.zeros(n)
    for v in g: i = min(n - 1, int(round(v[0] / s))); gross[i] = max(gross[i], v[3] / HQ > .15)
    k = max(1, int(mindest / s / 2)); p = np.pad(gross, k, 'edge'); glatt = np.array([np.median(p[i:i + 2 * k + 1]) for i in range(n)]) > .5; o = []
    for i in np.flatnonzero(np.diff(glatt.astype(int))):
        a, b = max(0, (i - k) * s), min(dauer, (i + 1 + k) * s); c = cv2.VideoCapture(q); fps = c.get(5); c.set(cv2.CAP_PROP_POS_FRAMES, int(a * fps)); alt, best = None, (0, (a + b) / 2)
        for j in range(int(a * fps), int(b * fps)):
            ok, f = c.read()
            if not ok: break
            f = cv2.resize(f, (96, 54), interpolation=cv2.INTER_AREA).astype(np.int16)
            if alt is not None: best = max(best, (float(np.abs(f - alt).mean()), j / fps))
            alt = f
        def mitte(t0): c.set(cv2.CAP_PROP_POS_FRAMES, int(max(0, min(dauer - .1, t0)) * fps)); ok, x = c.read(); return cv2.resize(x, (96, 54), interpolation=cv2.INTER_AREA).astype(np.int16)
        if np.abs(mitte(best[1] - .6) - mitte(best[1] + .6)).mean() > 22: o.append(round(best[1], 3))         # sonst hat sich nur jemand weggedreht
    return [t for t in o if mindest / 2 < t < dauer - mindest / 2]


def aufbau(f, W, HQ, cam=None, modus=None):
    """Was ist in diesem Abschnitt zu sehen? f = Stichproben. -> modus, cam-Rechteck, Spielbereich, Begruendung"""
    if W < HQ:
        k = finde_kante(kanten(f)[0], W, HQ)
        if k: return 'gameplay', cam or [0, 0, W, k - 1], [0, k + 1, W, HQ - k - 1], f'Hochkant-Export, Kante bei y {k}'
        return modus or 'fullcam', cam or [0, 0, W, HQ], None, 'Hochkant ohne Kante, als Fullcam behandelt'
    if cam: return modus or 'gameplay', cam, [0, 0, W, HQ], 'Cam von Hand gesetzt'
    g = echte_gesichter(f)
    if len(g):
        m = np.median(g[g[:, 3] > np.median(g[:, 3]) * .6][:, 1:4], 0)
        if m[2] > HQ * .16: return modus or 'fullcam', [0, 0, W, HQ], None, f'grosses Gesicht ({m[2] / HQ:.0%} der Hoehe): Fullcam'
    gy, gx = kanten(f)
    for s in (.7, .5):
        r = finde_cam(gy, gx, W, HQ, s)
        if r and len(echte_gesichter(f, r)): return modus or 'gameplay', r, [0, 0, W, HQ], f'Cam-Rahmen mit lebendigem Gesicht (Schwelle {s})'
    if len(g):
        r = cam_um_gesicht(f, m, W, HQ)
        if r: return modus or 'gameplay', r, [0, 0, W, HQ], 'Cam-Rand rund um das Gesicht gefunden'
        b, h = min(W, m[2] * 4.6), min(HQ, m[2] * 3.3); x = min(max(0, m[0] - b / 2), W - b); y = min(max(0, m[1] - h * .42), HQ - h)
        return modus or 'gameplay', [int(v) for v in (x, y, b, h)], [0, 0, W, HQ], 'Gesicht ohne Rahmen (Greenscreen oder randlose Cam), Kasten im Bild pruefen'
    return modus or 'ohne_cam', None, [0, 0, W, HQ], 'KEIN GESICHT gefunden: Bild ansehen, --cam setzen'


def spielausschnitt(region, cam, W, HQ, zh, sperren=()):
    """Groesster Ausschnitt im Seitenverhaeltnis des unteren Felds, ohne Cam, ohne Chat und Untertitel, moeglichst mittig."""
    x, y, b, h = region; a = B / zh; best = None; zonen = ([(cam, 12)] if cam and b == W and h == HQ else []) + [(s, 5) for s in sperren]
    for anteil in (1.0, .96, .92, .88, .84, .8, .74, .68):
        gh = h * anteil; gb = gh * a
        if gb > b: gb = b; gh = gb / a
        for gy in np.linspace(y, y + h - gh, 7):
            for gx in np.linspace(x, x + b - gb, 41):
                p = abs(gx + gb / 2 - x - b / 2) / b * 1.2 + abs(gy + gh / 2 - y - h / 2) / h * .4 + (1 - anteil) * 1.1
                for c, w in zonen: p += w * max(0, min(gx + gb, c[0] + c[2] + 4) - max(gx, c[0] - 4)) * max(0, min(gy + gh, c[1] + c[3] + 4) - max(gy, c[1] - 4)) / (gb * gh)
                if best is None or p < best[0]: best = (p, [round(gx), round(gy), round(gb), round(gh)])
    return best[1]


# ---------- Stille Stellen: Leerlauf oder passiert etwas? ----------
def bewegung(q, felder, W, schritt=0.2):
    """Bewegung in den Feldern (Rechtecke), je Zeitschritt die staerkste Stelle, nicht der Durchschnitt: ein Mann, der hinten tanzt, ist klein im Bild. -> t, wert"""
    c = cv2.VideoCapture(q); fps = c.get(5); alle = max(1, round(fps * schritt)); n = 0; alt, T, V = None, [], []; felder = [[int(v * c.get(3) / W) for v in r] for r in felder]
    while c.grab():
        if n % alle == 0:
            _, f = c.retrieve(); g = [cv2.GaussianBlur(cv2.resize(cv2.cvtColor(f[y:y + h, x:x + b], cv2.COLOR_BGR2GRAY), (64, 36), interpolation=cv2.INTER_AREA), (0, 0), .8).astype(np.int16) for x, y, b, h in felder]
            if alt: d = [cv2.resize(np.abs(a - b).astype(np.float32), (8, 6), interpolation=cv2.INTER_AREA) for a, b in zip(g, alt)]; T.append(n / fps); V.append(float(np.mean([np.sort(x.ravel())[-5:].mean() for x in d])))
            alt = g
        n += 1
    return np.array(T), np.array(V)


if __name__ == '__main__':
    q = sys.argv[1]; W, HQ, fps, dauer = probe(q); f = stichproben(q, W, HQ, 0, dauer); print(f'{W}x{HQ}, {fps:.0f} fps, {dauer:.1f} s'); print('Kacheln:', raster(f)); print('Einblendungen:', einblendungen(f)); print('Wechsel:', wechsel(q, W, HQ, dauer)); print('Aufbau:', aufbau(f, W, HQ))
