"""Rechnet die Facecams scharf (Real-ESRGAN), damit nah herangeholte Gesichter nicht verpixelt sind. Nach dem Schnittplan, vor dem Bauen.
fertig.py ruft das von selbst auf, von Hand braucht man es selten:

  python schaerfer.py <ordner>            alles, was im fertigen Video zu stark vergroessert waere -> arbeit/scharf.json, arbeit/scharf_*.mp4
  python schaerfer.py <ordner> --plan     nur zeigen, was gerechnet wuerde und wie lange es dauert
  python schaerfer.py <ordner> --fein     mit dem grossen Netz: Augen und Haare etwas genauer, dauert rund zehnmal so lange. Lohnt sich bei sehr
                                          kleinen Cams (Call mit vier Leuten). Fuer immer: "schaerfer_art": "fein" in ~/.streamer-edit.json

Gerechnet wird nur, was man sieht: je Szene und Cam der Bereich, den der Ausschnitt ueberstreicht, und jedes Bild nur einmal (Cams in
einem Call haben oft nur 30 oder 25 echte Bilder je Sekunde). Ruhige Flaechen uebernehmen das vorige Bild, darum flimmert nichts.
Was schon fertig ist, wird beim naechsten Aufruf wiederverwendet. Zwischendurch macht die Grafikkarte Pause (schaerfer_pause in den Einstellungen).
bauen.py nimmt die scharfen Bilder von selbst. Aendert sich danach der Schnittplan (andere Szene, Zoom, Cam), einfach noch einmal ausfuehren.
"""
import hashlib, json, os, queue, subprocess, sys, threading, time
import basis      # als Erstes: nimmt das richtige Python, findet ffmpeg, stellt Umlaute ein
import cv2
import numpy as np
import bauen as b

AB = float(sys.argv[sys.argv.index('--ab') + 1]) if '--ab' in sys.argv else 1.6      # erst ab dieser Vergroesserung lohnt es sich
FEIN = '--fein' in sys.argv or basis.E['schaerfer_art'] == 'fein'
#        Datei, groesster Bereich fuer das Netz, kleinste Verkleinerung davor, Anteil des Netzes am Bild (der Rest ist das normal vergroesserte Original: haelt
#        die Haut natuerlich), Nachschaerfen beim Bauen, Sekunden je Bildpunkt im Netz auf einer RTX 3060
NETZ = (basis.E['realesrgan'] or f'{basis.WURZEL}/modelle/RealESRGAN_x4plus.pth', 170_000, .6, .85, .12, 3.6e-6) if FEIN else (basis.E['realesrgan_schnell'] or f'{basis.WURZEL}/modelle/realesr-general-x4v3.pth', 260_000, .8, .72, .30, 2.5e-7)
MODELL, PIXEL, KLEINER, ANTEIL, NACH, TEMPO = NETZ


def plan(p, alt=()):
    """-> Liste von {key, rect, f, n: [Quellbilder]} fuer alles, was zu stark vergroessert wuerde und noch nicht in alt (frueher gerechnet) steckt."""
    b.zeiten(p); L = []; bild_unten = p.d.get('unten', [])
    for i, sz in enumerate(p.szenen):
        for feld in (('oben', 'unten') if sz['modus'] == 'call' else ('oben',)):
            n = []; R = []
            for k in range(p.n):
                fq, _ = p.quellbild(k); tq = fq / p.fps
                if p.szene(tq) is not sz: continue
                if feld == 'unten' and any(e['a0'] + .3 <= k / p.fps < e['a1'] - .3 for e in bild_unten): continue
                n.append(fq); R.append(b.cam_rechteck(p, tq, sz, feld)[:4])
            key = sz[feld] if sz['modus'] == 'call' else 'cam'; da = [(e, {v[0] for v in e['idx']}) for e in alt if e['key'] == key]
            fehlt = [not any(q in I and r[0] >= e['rect'][0] - 1 and r[1] >= e['rect'][1] - 1 and r[0] + r[2] <= e['rect'][0] + e['rect'][2] + 1 and r[1] + r[3] <= e['rect'][1] + e['rect'][3] + 1 for e, I in da) for q, r in zip(n, R)]
            n, R = [x for x, z in zip(n, fehlt) if z], [x for x, z in zip(R, fehlt) if z]                 # nach einer Aenderung am Schnitt wird nur das Neue gerechnet
            if not n: continue
            R = np.array(R); f = (b.B / R[:, 2]).max(); x0, y0 = np.floor(R[:, :2].min(0)) - 2; x1, y1 = np.ceil((R[:, :2] + R[:, 2:]).max(0)) + 2
            x0, y0, x1, y1 = [int(v) for v in (max(0, x0), max(0, y0), min(p.W, x1), min(p.HQ, y1))]; x1 -= (x1 - x0) % 2; y1 -= (y1 - y0) % 2
            if f >= AB: L.append({'key': key, 'szene': i, 'rect': [x0, y0, x1 - x0, y1 - y0], 'f': round(float(min(4, f * 1.06)), 3), 'n': sorted(set(n))})
    return L


def rechnen(w, h, f): return min(1, (PIXEL / (w * h)) ** .5, max(KLEINER, f / 4 * 1.12))      # so weit wird vor dem Netz verkleinert: Es vergroessert immer vierfach, mehr als gebraucht wird nicht gerechnet


def bilder(p, e):
    """Liest die Quellbilder eines Abschnitts der Reihe nach. -> (Nummer, None) = dasselbe Bild wie eben, sonst (Nummer, Bild, Maske oder None)"""
    x, y, w, h = e['rect']; c = cv2.VideoCapture(p.quelle); pos, vor = -1, None
    for n in e['n']:
        if n > pos + 60: c.set(cv2.CAP_PROP_POS_FRAMES, n); pos = n - 1
        while pos < n and c.grab(): pos += 1
        ok, src = c.retrieve()
        if not ok: return
        src = np.ascontiguousarray(src[y:y + h, x:x + w]); kl = cv2.GaussianBlur(src, (0, 0), 1.2).astype(np.int16); m = None
        if vor is not None:
            df = np.abs(kl - vor).max(2)
            if df.mean() < .55 and np.percentile(df, 99.5) < 5: yield n, None, None; continue
            if df.mean() <= 30: m = (np.clip((cv2.GaussianBlur(cv2.dilate(df.astype(np.float32), np.ones((5, 5))), (0, 0), 3) - 2.5) / 7, .22, 1) * 255).astype(np.uint8)      # bei einem harten Schnitt nichts vom vorigen Bild
        vor = kl; yield n, src, m


def voraus(gen, n=4):
    """Laesst einen Generator in einem eigenen Faden vorarbeiten: Prozessor und Grafikkarte rechnen dann gleichzeitig."""
    q, ende = queue.Queue(n), object()
    def lauf():
        try:
            for x in gen: q.put(x)
        except Exception as x: q.put(x)
        q.put(ende)
    threading.Thread(target=lauf, daemon=True).start()
    while (x := q.get()) is not ende:
        if isinstance(x, Exception): raise x
        yield x


def main():
    o = basis.ordner(next(x for x in sys.argv[1:] if not x.startswith('--'))); p = b.Plan(o); t0 = time.time()
    q = os.path.join(o, 'arbeit', 'scharf.json'); alt = [e for e in json.load(open(q, encoding='utf-8')) if os.path.exists(os.path.join(o, e['datei'])) and not (FEIN and e.get('art') == 'schnell')] if os.path.exists(q) and '--neu' not in sys.argv else []; L = plan(p, alt); st = os.stat(p.quelle)
    for e in L: e['art'], e['schaerfe'] = 'fein' if FEIN else 'schnell', NACH; e['id'] = hashlib.md5(json.dumps([e['rect'], e['f'], e['n'], ANTEIL, st.st_size, 2]).encode()).hexdigest()[:10]; e['datei'] = f"arbeit/scharf_{e['key']}_{e['id']}.mp4"
    for e in L: print(f"  {e['key']:10s} Szene {e['szene'] + 1}: {e['rect'][2]}x{e['rect'][3]} auf das {e['f']:.1f}-fache, {len(e['n'])} Bilder")
    if alt: print(f'  {len(alt)} Abschnitte sind schon da und werden weiter benutzt (--neu rechnet alles neu)')
    if not L: print('Alles schon scharf genug, nichts zu tun.')
    s = sum(len(e['n']) * (.03 + e['rect'][2] * e['rect'][3] * rechnen(*e['rect'][2:], e['f']) ** 2 * TEMPO) for e in L); m = max(1, round(s / 60)); print(f"Hoechstens {m} Minute{'n' * (m > 1)} auf einer RTX 3060, bei 30er Cams die Haelfte")
    if '--plan' in sys.argv or not L: return
    if not basis.nvidia(): print('Keine NVIDIA-Grafikkarte: Scharfrechnen faellt weg, das Video wird trotzdem gebaut'); return
    if not os.path.exists(MODELL): sys.exit(f'Modell fehlt: {MODELL}\n  python einrichten.py --laden holt es (das Video wird auch ohne gebaut, nur weicher)')
    fertig = []; sichern = lambda: json.dump(alt + fertig, open(q, 'w', encoding='utf-8')); arbeit = 0.0; pause = basis.E['schaerfer_pause']; karte = basis.Grafikkarte(); karte.__enter__()
    netz = subprocess.Popen([basis.E['python_ton'], os.path.join(basis.HIER, 'netz.py'), MODELL], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, creationflags=b.LEISE)
    for e in L:
        _, _, w, h = e['rect']; zb, zh = [int(round(v * e['f'] / 2)) * 2 for v in (w, h)]; g = rechnen(w, h, e['f']); rh, rb = round(h * g), round(w * g); idx, k, t1, ziel = {}, -1, time.time(), os.path.join(o, e['datei'])
        enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{zb}x{zh}', '-r', '60', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '11', '-g', '30', '-pix_fmt', 'yuv420p', '-threads', '3', ziel + '.teil.mp4'], stdin=subprocess.PIPE, creationflags=b.LEISE)
        raus = queue.Queue(4); schreiber = threading.Thread(target=lambda: [enc.stdin.write(x) for x in iter(raus.get, None)], daemon=True); schreiber.start()
        for n, src, m in voraus(bilder(p, e)):
            if src is None: idx[n] = k; continue
            t = time.time(); netz.stdin.write(np.array([h, w, zh, zb, rh, rb, m is not None, round(ANTEIL * 1000)], np.uint32).tobytes() + src.tobytes() + (m.tobytes() if m is not None else b'')); netz.stdin.flush(); r = netz.stdout.read(zh * zb * 3)
            if len(r) < zh * zb * 3: sys.exit('Hochrechnen abgebrochen (Grafikkarte oder Speicher). Noch einmal ausfuehren, Fertiges bleibt.')
            raus.put(r); k += 1; idx[n] = k; arbeit += time.time() - t
            if arbeit > pause[0]: karte.__exit__(); time.sleep(pause[1]); karte.__enter__(); arbeit = 0.0       # Pause, andere Laeufe duerfen dazwischen
        raus.put(None); schreiber.join(); enc.stdin.close(); enc.wait(); os.replace(ziel + '.teil.mp4', ziel); e['idx'] = [[n, v] for n, v in idx.items()]; e.pop('n'); fertig.append(e); sichern(); print(f"  {e['key']} Szene {e['szene'] + 1} fertig: {k + 1} echte Bilder in {time.time() - t1:.0f} s", flush=True)
    netz.stdin.write(np.zeros(8, np.uint32).tobytes()); netz.stdin.close(); netz.wait(); karte.__exit__(); print(f'fertig in {time.time() - t0:.0f} s')


if __name__ == '__main__': main()
