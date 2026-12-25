"""Mehrere Leute in EINER Kamera (IRL, Event, Besuch, Podcast): wer ist wo, wer redet? Danach kann das Bild von Person zu Person springen.

  python personen.py <ordner>                              findet alle Gesichter und legt arbeit/spuren.jpg an: jede Zeile eine Person (Vorschlag), an jedem Bild die Spurnummer
  python personen.py <ordner> max=1,4,7 rewi=2,3 [--rect x,y,b,h]      benennt sie, traegt cams, Wege, Sprecher und einen Szenenentwurf in schnitt.json ein

Eine Spur reisst ab, wenn sich jemand wegdreht oder die Kamera schwenkt, darum hat eine Person mehrere Nummern. Passt der Vorschlag nicht, Nummern umsortieren.
Danach in schnitt.json:  "voll" = eine Person (oder "wer": ["max", "rewi"]) auf dem ganzen Bild,  "call" = zwei Personen uebereinander, auch aus derselben Kamera.
"""
import json, os, sys
import basis      # als Erstes: nimmt das richtige Python, findet ffmpeg, stellt Umlaute ein
import cv2
import numpy as np
import erkennen as e, vorbereiten as v


def finden(q, W, HQ, schritt=.1):
    """-> Spuren: [{'id','p': [[t, x, y, hoehe, sicherheit, mund]], 'farbe': Histogramm der Kleidung}]"""
    c = cv2.VideoCapture(q); fps = c.get(5); alle = max(1, round(fps * schritt)); k = 1120 / W; det = e.yunet((1120, int(HQ * k)), .6); S, n = [], -1
    while c.grab():
        n += 1
        if n % alle: continue
        _, f = c.retrieve(); t = round(n / fps, 3); g = det.detect(cv2.resize(f, (1120, int(HQ * k)), interpolation=cv2.INTER_AREA))[1]; frei = [s for s in S if t - s['p'][-1][0] < .55]; paare = []
        for i, w in enumerate(g if g is not None else []):
            x, y, h = (w[0] + w[2] / 2) / k, (w[1] + w[3] / 2) / k, w[3] / k
            for s in frei:
                l = s['p'][-1]; ab = np.hypot(x - l[1], y - l[2]) / h
                if ab < .9 + 1.2 * (t - l[0]) and .6 < h / l[3] < 1.7: paare.append((ab, i, s))
        nimm, weg = {}, set()
        for ab, i, s in sorted(paare, key=lambda z: z[0]):
            if i not in nimm and id(s) not in weg: nimm[i] = s; weg.add(id(s))
        for i, w in enumerate(g if g is not None else []):
            x, y, h = (w[0] + w[2] / 2) / k, (w[1] + w[3] / 2) / k, w[3] / k; s = nimm.get(i)
            if s is None: s = {'p': [], 'h': [], 'm': None}; S.append(s)
            mx, my, r = (w[10] + w[12]) / 2 / k, (w[11] + w[13]) / 2 / k, w[2] / k * .32; m = f[int(max(0, my - r)):int(my + r), int(max(0, mx - r)):int(mx + r)]; mu = 0.0
            if m.size:
                m = cv2.resize(cv2.cvtColor(m, cv2.COLOR_BGR2GRAY), (24, 24), interpolation=cv2.INTER_AREA).astype(np.float32); m = (m - m.mean()) / (m.std() + 8)
                if s['m'] is not None: mu = float(np.abs(m - s['m']).mean())
                s['m'] = m
            s['p'].append([t, float(x), float(y), float(h), float(w[-1]), mu])
            if len(s['p']) % 6 == 1:
                a = f[int(min(HQ - 2, y + h * .8)):int(y + h * 2), int(max(0, x - h * .7)):int(x + h * .7)]; b = f[int(max(0, y - h * .75)):int(y), int(max(0, x - h * .4)):int(x + h * .4)]; H = []
                for z in (a, b): H.append(cv2.calcHist([cv2.cvtColor(z, cv2.COLOR_BGR2Lab)], [0, 1, 2], None, [5, 8, 8], [0, 256, 90, 170, 90, 170]).ravel() if z.size > 60 else np.zeros(320, np.float32))
                s['h'].append(np.concatenate([x / max(1, x.sum()) for x in H]))
    S = [s for s in S if len(s['p']) >= 6 and np.mean([x[4] for x in s['p']]) > .66]
    return [{'id': i + 1, 'p': s['p'], 'farbe': np.mean(s['h'], 0)} for i, s in enumerate(S)]


def gruppieren(S):
    """Spuren zu Personen: gleiche Kleidung und Haare, nie zwei Spuren zur selben Zeit."""
    G = [[s] for s in S]; zeit = lambda s: {round(x[0], 1) for x in s['p']}
    def nah(a, b):
        if any(len(zeit(x) & zeit(y)) > 2 for x in a for y in b): return -1
        return float(np.mean([np.sqrt(x['farbe'] * y['farbe']).sum() / 2 for x in a for y in b]))
    while len(G) > 1:
        w, i, j = max((nah(G[i], G[j]), i, j) for i in range(len(G)) for j in range(i + 1, len(G)))
        if w < .62: break
        G[i] += G.pop(j)
    return sorted(G, key=lambda g: -sum(len(s['p']) for s in g))


def bogen(q, G, ziel, spalten=14):
    c = cv2.VideoCapture(q); fps = c.get(5); R = []
    for g in G[:9]:
        P = [(x, s['id']) for s in g for x in s['p']]; zeile = []; P.sort(key=lambda z: z[0][0]); wahl = {}
        for x, i in P: wahl.setdefault(i, x)
        nimm = sorted([(x, i) for i, x in wahl.items()] + [P[int(k)] for k in np.linspace(0, len(P) - 1, max(2, spalten - len(wahl)))], key=lambda z: z[0][0])[:spalten]
        for x, i in nimm:
            c.set(cv2.CAP_PROP_POS_FRAMES, int(x[0] * fps + .5)); ok, f = c.read(); r = x[3] * 1.15; s = f[int(max(0, x[2] - r)):int(x[2] + r), int(max(0, x[1] - r)):int(x[1] + r)]; s = cv2.resize(s, (140, 140)) if s.size else np.zeros((140, 140, 3), np.uint8)
            cv2.putText(s, f'#{i}', (4, 20), 0, .65, (0, 0, 0), 4); cv2.putText(s, f'#{i}', (4, 20), 0, .65, (0, 255, 255), 2); cv2.putText(s, f'{x[0]:.1f}', (4, 134), 0, .45, (255, 255, 255), 1); zeile.append(s)
        R.append(np.hstack(zeile + [np.zeros((140, 140, 3), np.uint8)] * (spalten - len(zeile))))
    basis.bild(ziel, np.vstack(R))


def frei(sperren, W, HQ):
    """Groesster Streifen in voller Hoehe, in dem kein eingeblendeter Chat und kein Logo liegt. Zu schmal (unter 0,6 x Hoehe)? Dann das ganze Bild, und pruefen.py meldet, wo es stoert."""
    belegt = sorted((x, x + b) for x, y, b, h in sperren if h * b > .004 * W * HQ); kandidaten, l = [], 0
    for x0, x1 in belegt: kandidaten.append((x0 - l, l)); l = max(l, x1)
    b, x = max(kandidaten + [(W - l, l)]); return [int(x), 0, int(b), HQ] if b > .6 * HQ else [0, 0, W, HQ]


def main():
    a = sys.argv[1:]; o = basis.ordner(a.pop(0)); arb = f'{o}/arbeit'; q = f'{arb}/quelle_cfr.mp4'; W, HQ, fps, dauer = e.probe(q); z = f'{arb}/spuren.json'; rect = frei(json.load(open(f'{o}/schnitt.json', encoding='utf-8')).get('sperren', []), W, HQ)
    if '--rect' in a: i = a.index('--rect'); rect = [int(x) for x in a[i + 1].split(',')]; del a[i:i + 2]
    if not os.path.exists(z):
        q = f'{arb}/zehn.mp4' if os.path.exists(f'{arb}/zehn.mp4') else q; S = finden(q, W, HQ); G = gruppieren(S); bogen(q, G, f'{arb}/spuren.jpg'); json.dump([{'id': s['id'], 'p': s['p']} for s in S], open(z, 'w')); print(f'{len(S)} Spuren, Vorschlag {len(G)} Personen, siehe arbeit/spuren.jpg:')
        for i, g in enumerate(G): m = np.median([x[1:4] for s in g for x in s['p']], 0); print(f"  person{i + 1}={','.join(str(s['id']) for s in g)}   {sum(len(s['p']) for s in g) / 10:.1f} s zu sehen, Mitte {m[0]:.0f},{m[1]:.0f}, Gesicht {m[2]:.0f} px")
    if not a: return
    S = {s['id']: s['p'] for s in json.load(open(z))}; N = {x.split('=')[0]: sorted(p for i in x.split('=')[1].split(',') for p in S[int(i)]) for x in a}; q2 = f'{o}/schnitt.json'; d = json.load(open(q2, encoding='utf-8')); T = np.arange(0, dauer, .1); D = {}
    for k, P in N.items():
        t = np.array([x[0] for x in P]); mu = np.array([x[5] for x in P]); D[k] = {'t': list(T), 'mund': [float(mu[np.abs(t - x).argmin()]) if np.abs(t - x).min() < .12 else 0.0 for x in T], 'rahmen': [0.0] * len(T), 'bewegung': [0.0] * len(T)}
    w = f'{arb}/quelle_cfr.stimme.worte.json'; worte = json.load(open(w, encoding='utf-8')) if os.path.exists(w) else []
    e.sprecher(D, worte); anz = {k: sum(len(x['w']) for x in worte if x['wer'] == k) for k in N}; d['cams'] = {}
    for k, fa in zip(sorted(N, key=lambda k: -anz[k]), v.FARBFOLGE + ['tuerkis'] * 9): d['cams'][k] = {'rect': rect, 'zoom': round(float(np.clip(.27 * rect[3] / np.median([x[3] for x in N[k]]), 1, 1.6)), 2), 'farbe': fa}
    json.dump({k: [x[:4] for x in P] for k, P in N.items()}, open(f'{arb}/gesicht.json', 'w')); d['gesicht_datei'] = 'arbeit/gesicht.json'; d['tracking_ruhe'] = .5; d['worte'] = v.untertitel(worte); sz = []
    for x in worte:                                                                # Entwurf: das Bild folgt dem, der redet
        if sz and (sz[-1]['wer'] == x['wer'] or x['s'] - sz[-1]['von'] < 1.4): sz[-1]['bis'] = x['e']
        else:
            if sz: sz[-1]['bis'] = round(x['s'] - .1, 2)
            sz.append({'von': round(x['s'] - .1, 2) if sz else 0.0, 'bis': x['e'], 'modus': 'voll', 'wer': x['wer']})
    if sz: sz[-1]['bis'] = round(dauer, 3); d['szenen'] = sz
    basis.speichern(q2, d); zeile, wer = [], None
    for x in worte + [{'w': '', 's': 0, 'wer': '#'}]:
        if zeile and x['wer'] != wer: print(f'  {wer}: ' + ' '.join(zeile)); zeile = []
        wer = x['wer']; zeile.append(f"{x['w']}@{x['s']:.2f}" + ('?' if x.get('sicher', 1) < .25 else ''))
    print('Eingetragen. Sprecher mit Fragezeichen am Bild pruefen, dann Szenen von Hand schneiden: Pointe auf den, der sie sagt, danach sofort das Gesicht dessen, den sie trifft.')


if __name__ == '__main__': main()
