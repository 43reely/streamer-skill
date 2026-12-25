"""Macht ruckelige Facecams fluessig (Zwischenbilder wie bei Twixtor). Nach schaerfer.py, vor dem Bauen.

  python fluessig.py <ordner>            alles, was weniger als 50 echte Bilder je Sekunde hat -> arbeit/fluss.json, arbeit/fluss_*.mp4
  python fluessig.py <ordner> --plan     nur messen: wie viele echte Bilder hat jede Cam?

Der Stream laeuft mit 60 Bildern, aber Cams aus Discord-Calls und Videos im Spielbild haben oft nur 15 bis 30 echte Bilder und stehen dazwischen
still. Hier werden die echten Bilder gesucht, ihre Zeitpunkte geglaettet (Discord liefert ungleichmaessig) und alles dazwischen mit RIFE gerechnet.
Ton und Laenge bleiben gleich. Harte Schnitte in der Quelle und Schnitte im Plan werden nie verschmolzen. Scharf gerechnete Bilder werden benutzt,
wenn es sie gibt. bauen.py nimmt die fluessigen Bilder von selbst. Aendert sich der Schnittplan oder die Schaerfe, einfach noch einmal ausfuehren.
"""
import hashlib, json, os, subprocess, sys, time
import basis      # als Erstes: nimmt das richtige Python, findet ffmpeg, stellt Umlaute ein
import cv2
import numpy as np
import bauen as b

GENUG = 1.5         # liegen die echten Bilder im Mittel dichter als so viele Quellbilder, laeuft es schon mit 60 und bleibt, wie es ist
HOECHSTENS = 6      # so viele Bilder lang darf ein Uebergang dauern. Steht jemand laenger still, bleibt das Bild stehen und bewegt sich erst kurz vor dem naechsten


def gruppen(p):
    """-> je Szene, Feld und Bildquelle (Eintrag in scharf.json oder None) die gebrauchten Quellbilder und ihre Ausschnitte."""
    b.zeiten(p); G = {}
    for k in range(p.n):
        fq, _ = p.quellbild(k); tq = fq / p.fps; sz = p.szene(tq); i = p.szenen.index(sz); t = k / p.fps
        felder = [('oben', sz['oben'] if sz['modus'] == 'call' else 'cam', b.cam_rechteck(p, tq, sz, 'oben')[:4])]
        if not any(e['a0'] + .3 <= t < e['a1'] - .3 for e in p.d.get('unten', [])):
            if sz['modus'] == 'call': felder.append(('unten', sz['unten'], b.cam_rechteck(p, tq, sz, 'unten')[:4]))
            elif sz['naht'] < b.H and sz.get('spiel'): felder.append(('unten', 'spiel', b.spielrechteck(p, sz, t)))
        for feld, key, r in felder:
            e = next((j for j, e in enumerate(p.scharf) if b.passt(e, key, fq, *r)), None); g = G.setdefault((i, key, e), {'n': [], 'r': []}); g['n'].append(fq); g['r'].append(r)
    L = []
    for (i, key, e), g in G.items():
        if e is not None: rect = p.scharf[e]['rect']
        else:
            R = np.array(g['r']); x0, y0 = np.floor(R[:, :2].min(0)) - 2; x1, y1 = np.ceil((R[:, :2] + R[:, 2:]).max(0)) + 2
            x0, y0, x1, y1 = [int(v) for v in (max(0, x0), max(0, y0), min(p.W, x1), min(p.HQ, y1))]; rect = [x0, y0, x1 - x0 - (x1 - x0) % 2, y1 - y0 - (y1 - y0) % 2]
        L.append({'szene': i, 'key': key, 'quelle': e, 'rect': rect, 'n': sorted(set(g['n']))})
    return L


def echte(p, e):
    """Sucht die echten Bilder: ein Bild zaehlt, wenn sich gegenueber dem letzten echten sichtbar etwas bewegt hat. -> je zusammenhaengendem Stueck [(Bild, harter Schnitt davor)]"""
    c = cv2.VideoCapture(p.quelle); x, y, w, h = e['rect']; pos = -1; S = []; vor = None; f = min(1, 480 / max(w, h)); vorn = -9
    for n in e['n']:
        if n > pos + 60: c.set(cv2.CAP_PROP_POS_FRAMES, n); pos = n - 1
        while pos < n and c.grab(): pos += 1
        ok, src = c.retrieve()
        if not ok: break
        g = cv2.cvtColor(src[y:y + h, x:x + w], cv2.COLOR_BGR2GRAY); g = cv2.resize(g, None, fx=f, fy=f, interpolation=cv2.INTER_AREA) if f < 1 else g; g = cv2.GaussianBlur(g, (0, 0), 1).astype(np.int16)
        if n != vorn + 1: S.append([(n, False, 99.0)]); vor = g
        else:
            d = np.abs(g - vor); st = float(np.percentile(d, 99.5))
            if st > 3.5 or d.mean() > .8: S[-1].append((n, d.mean() > 24, st)); vor = g
        vorn = n
    A = [z[0] - y[0] for s in S for y, z in zip(s, s[1:])]; A = [a for a in A if a <= HOECHSTENS]; takt = float(np.median(A)) if A else 1.0; e['takt'] = takt
    if takt >= GENUG:                                                            # winzige Nachbesserungen des Encoders gleich nach einem echten Bild sind keine Bewegung
        gross = np.median([x[2] for s in S for x in s[1:]] or [0]); S = [[x for j, x in enumerate(s) if j == 0 or x[1] or x[0] - s[j - 1][0] > 1 or x[2] > .45 * gross] for s in S]
    return S


def zeitpunkte(I):
    """Discord filmt gleichmaessig, zeigt die Bilder aber ungleichmaessig an (3, 1, 2, 3, 1, 2 Bilder Abstand). Ueber sieben Bilder geglaettet und auf ganze
    Bilder gerundet entsteht wieder der gleichmaessige Takt. Verschoben wird dabei hoechstens um 1 bis 2 Bilder, das hoert und sieht niemand."""
    z = np.array(I, float); o = z.copy(); a = 0
    for k in range(1, len(z) + 1):                                              # laengere Pausen trennen, darueber wird nicht geglaettet
        if k < len(z) and z[k] - z[k - 1] <= HOECHSTENS: continue
        s = z[a:k]
        if len(s) > 4: s = np.r_[2 * s[0] - s[3:0:-1], s, 2 * s[-1] - s[-2:-5:-1]]; o[a:k] = np.convolve(s, np.array([1, 2, 3, 4, 3, 2, 1]) / 16, 'valid')
        a = k
    o = np.round(o + 1e-6)
    for k in range(1, len(o)): o[k] = max(o[k], o[k - 1] + 1)
    return o


def main():
    if '--plan' not in sys.argv and not basis.nvidia(): print('Keine NVIDIA-Grafikkarte: Fluessigrechnen faellt weg, das Video wird trotzdem gebaut'); return      # vor dem Messen, das dauert sonst eine Minute fuer nichts
    o = basis.ordner(sys.argv[1]); p = b.Plan(o); t0 = time.time(); modell = basis.E['rife'] or f'{basis.WURZEL}/modelle/flownet_v4.25.pkl'; q = os.path.join(o, 'arbeit', 'fluss.json'); L = gruppen(p); offen, fertig = [], []; st = os.stat(p.quelle)
    mq = os.path.join(o, 'arbeit', 'fluss_mass.json'); mass = json.load(open(mq, encoding='utf-8')) if os.path.exists(mq) else {}; neu = {}                   # gemessen wird jeder Ausschnitt nur einmal, das spart beim zweiten Lauf fast alles
    for e in L:
        k = hashlib.md5(json.dumps([e['rect'], e['n'], GENUG, HOECHSTENS, st.st_size, round(st.st_mtime), 1]).encode()).hexdigest()
        if k in mass: S, e['takt'] = mass[k]
        else: S = [[(int(n), bool(h), float(v)) for n, h, v in s] for s in echte(p, e)]
        neu[k] = [S, e['takt']]; ec = sum(len(s) for s in S); e['fps'] = round(ec / max(1, len(e['n'])) * p.fps); sch = p.scharf[e['quelle']]['datei'] if e['quelle'] is not None else ''
        e['datei'] = f"arbeit/fluss_{e['key']}_" + hashlib.md5(json.dumps([e['rect'], e['n'], sch, HOECHSTENS, st.st_size, 3]).encode()).hexdigest()[:10] + '.mp4'; tun = e['takt'] >= GENUG and len(e['n']) > 6
        print(f"  {e['key']:10s} Szene {e['szene'] + 1}: {e['fps']:3d} echte Bilder je Sekunde" + (', wird fluessig gerechnet' if tun else ', schon fluessig' if len(e['n']) > 6 else ', zu kurz'), flush=True)
        if tun: e['S'] = S; offen.append(e)
    json.dump(neu, open(mq, 'w', encoding='utf-8'))
    if '--plan' in sys.argv: return
    if not offen: json.dump([], open(q, 'w')); print('Alles schon fluessig, nichts zu tun.'); return
    if not os.path.exists(modell): sys.exit(f'Modell fehlt: {modell}\n  python einrichten.py --laden holt es (das Video wird auch ohne gebaut, nur ruckeliger)')
    netz = None; karte = basis.Grafikkarte(); arbeit = 0.0; pause = basis.E['schaerfer_pause']
    for e in offen:
        ziel = os.path.join(o, e['datei']); idx = [[n, k] for k, n in enumerate(e['n'])]; x, y, w, h = e['rect']; eintrag = {'key': e['key'], 'rect': e['rect'], 'datei': e['datei'], 'idx': idx, 'schaerfe': p.scharf[e['quelle']].get('schaerfe', .12) if e['quelle'] is not None else .48}
        if os.path.exists(ziel): fertig.append(eintrag); continue
        if netz is None: karte.__enter__(); netz = subprocess.Popen([basis.E['python_ton'], os.path.join(basis.HIER, 'fluss_netz.py'), modell], stdin=subprocess.PIPE, stdout=subprocess.PIPE, creationflags=b.LEISE)
        quelle = p.scharf[e['quelle']] if e['quelle'] is not None else None; caps = {}; t1 = time.time(); enc = None

        def hole(n, bis):                                                        # das scharfe Bild braucht nach einer Bewegung ein, zwei Bilder, bis es fertig ist: das letzte vor dem naechsten echten nehmen
            s = b.videobild(caps, os.path.join(o, quelle['datei']), quelle['idx'].get(bis - 1, quelle['idx'][n])) if quelle else b.videobild(caps, p.quelle, n)[y:y + h, x:x + w]; return np.ascontiguousarray(s)
        for s in e['S']:
            I = [v[0] for v in s]; hart = [v[1] for v in s]; Z = zeitpunkte(I); stueck = [n for n in e['n'] if n >= I[0]]; stueck = [n for j, n in enumerate(stueck) if n == I[0] + j]; geschickt = None; nach = [*I[1:], min(I[-1] + 2, stueck[-1] + 1)]
            plan = []                                                                    # je Quellbild: (k, Anteil) = zwischen echtem Bild k und k+1
            for n in stueck:
                k = int(np.clip(np.searchsorted(Z, n + 1e-6, 'right') - 1, 0, len(I) - 1)); t = 0.0
                if k + 1 < len(I):
                    a, z = max(Z[k], Z[k + 1] - HOECHSTENS), Z[k + 1]; t = float(np.clip((n - a) / (z - a), 0, 1))
                    if hart[k + 1]: k, t = (k, 0.0) if n < I[k + 1] else (k + 1, 0.0)
                plan.append((k, 0.0 if t < .04 else t) if t < .96 else (k + 1, 0.0))
            j = 0
            while j < len(plan):
                k = plan[j][0]; m = j
                while m < len(plan) and plan[m][0] == k: m += 1
                T = [t for _, t in plan[j:m] if t > 0]; A = hole(I[k], nach[k]); t2 = time.time()
                if enc is None: hh, bb = A.shape[:2]; enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{bb}x{hh}', '-r', '60', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '11', '-g', '30', '-pix_fmt', 'yuv420p', '-threads', '3', ziel + '.teil.mp4'], stdin=subprocess.PIPE, creationflags=b.LEISE)
                Y = []
                if T:
                    B = hole(I[k + 1], nach[k + 1]); netz.stdin.write(np.array([hh, bb, len(T), geschickt != k], np.uint32).tobytes() + (A.tobytes() if geschickt != k else b'') + B.tobytes() + np.array(T, np.float32).tobytes()); netz.stdin.flush(); geschickt = k + 1
                    for _ in T:
                        r = netz.stdout.read(hh * bb * 3)
                        if len(r) < hh * bb * 3: sys.exit('Zwischenbilder abgebrochen (Grafikkarte oder Speicher). Noch einmal ausfuehren, Fertiges bleibt.')
                        Y.append(r)
                for _, t in plan[j:m]: enc.stdin.write(Y.pop(0) if t > 0 else A.tobytes())
                arbeit += time.time() - t2; j = m
                if arbeit > pause[0]: karte.__exit__(); time.sleep(pause[1]); karte.__enter__(); arbeit = 0.0
        enc.stdin.close(); enc.wait(); os.replace(ziel + '.teil.mp4', ziel); fertig.append(eintrag); print(f"  {e['key']} Szene {e['szene'] + 1} fertig: aus {e['fps']} werden 60 Bilder je Sekunde, {len(idx)} Bilder in {time.time() - t1:.0f} s", flush=True)
    if netz: netz.stdin.write(np.zeros(4, np.uint32).tobytes()); netz.stdin.close(); netz.wait(); karte.__exit__()
    json.dump(fertig, open(q, 'w', encoding='utf-8')); print(f'fertig in {time.time() - t0:.0f} s')


if __name__ == '__main__': main()
