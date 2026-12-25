"""Schaut nach, was auf TikTok gerade laeuft, bevor geschnitten wird. Nur ansehen, nichts wird hochgeladen, keine Anmeldung.

  python recherche.py kanal peak.twitch.de eliasn97clips [--anzahl 25] [--suche rohat] [--tage 60]     neueste Videos der Kanaele, nach Aufrufen sortiert
  python recherche.py ansehen <tiktok-link> [<link> ...]      laedt sie nach 01_Referenzen/recherche und legt je Video einen Bilderbogen an
  python recherche.py ansehen <datei.mp4> --von 2.0 --bis 2.6        Ausschnitt eines Videos vom Rechner, hier Bild fuer Bild (zum Studieren von Blitz, Zoom, Untertitel)

Kanaele findet man ueber die Hashtag-Seite des Streamers im Browser (tiktok.com/tag/xrohat). Startliste: referenzen/DEUTSCHE-CLIPS.md.
Kommt bei TikTok ein Bilderraetsel, nicht loesen: Hashtag-Seiten und dieses Skript gehen meistens trotzdem.
"""
import glob, json, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
import basis      # als Erstes: nimmt das richtige Python, findet ffmpeg, stellt Umlaute ein
import cv2
import numpy as np

ZIEL = f'{basis.WURZEL}/01_Referenzen/recherche'


def kanal(name, anzahl):
    r = subprocess.run([*basis.E['ytdlp'], '--flat-playlist', '--playlist-end', str(anzahl), '-q', '--no-warnings', '--encoding', 'utf-8', '--print', '%(view_count)s|%(like_count)s|%(duration)s|%(timestamp)s|%(id)s|%(title).110s', f'https://www.tiktok.com/@{name}'], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=90)
    L = [z.split('|', 5) for z in r.stdout.splitlines() if z.count('|') >= 5]; z = lambda x: int(float(x)) if x.replace('.', '').isdigit() else 0
    return [{'kanal': name, 'aufrufe': z(a), 'likes': z(b), 'dauer': z(c), 'zeit': z(d), 'tag': time.strftime('%d.%m.%y', time.localtime(z(d))), 'link': f'https://www.tiktok.com/@{name}/video/{i}', 'titel': t} for a, b, c, d, i, t in L]


def bogen(q, ziel, spalten=12, von=None, bis=None):
    c = cv2.VideoCapture(q); f = c.get(5) or 30; D = c.get(7) / f; teil = von is not None or bis is not None; von, bis = von or 0.0, min(bis or D, D); ab = max(1 / f if teil else .5, (bis - von) / 36); L, k, t = [], 0, von
    if von > 2: k = int((von - 1) * f); c.set(cv2.CAP_PROP_POS_FRAMES, k)
    while k / f <= bis and c.grab():
        if k / f >= t - .001:
            _, b = c.retrieve(); h, w = b.shape[:2]; b = cv2.resize(b, (int(300 * w / h), 300) if h > w else (330, int(330 * h / w)), interpolation=cv2.INTER_AREA); n = f'{k / f:.2f}' if teil else f'{t:.1f}'; cv2.putText(b, n, (4, 16), 0, .5, (0, 0, 0), 3); cv2.putText(b, n, (4, 16), 0, .5, (0, 255, 255), 1); L.append(b); t += ab
        k += 1
    if not L: return
    while len(L) % spalten: L.append(L[0] * 0)
    basis.bild(ziel, np.vstack([np.hstack(L[i:i + spalten]) for i in range(0, len(L), spalten)]), 82); print(f'{ziel}  ({D:.0f} s)')


def main():
    a = sys.argv[1:]; w = lambda k, s: a[a.index(k) + 1] if k in a else s; werte = {a[i + 1] for i, x in enumerate(a) if x.startswith('--')}; L = [x for x in a[1:] if not x.startswith('--') and x not in werte]
    if a[0] == 'kanal':
        with ThreadPoolExecutor(6) as p: E = list(p.map(lambda n: kanal(n.lstrip('@'), int(w('--anzahl', 25))), L))
        for n, e in zip(L, E): print(f"@{n}: {len(e)} Videos, Median {int(np.median([x['aufrufe'] for x in e])) if e else 0} Aufrufe")
        s, seit = w('--suche', '').lower(), time.time() - float(w('--tage', 90)) * 86400              # nur, was gerade laeuft, alte Hits zeigen den Stil von frueher
        for x in sorted((x for e in E for x in e if s in x['titel'].lower() and x['zeit'] > seit), key=lambda x: -x['aufrufe'])[:30]: print(f"{x['aufrufe']:9d} | {x['likes']:7d} Likes | {x['dauer']:3d} s | {x['tag']} | {x['titel'][:80]:80s} | {x['link']}")
    elif a[0] == 'ansehen':
        os.makedirs(ZIEL, exist_ok=True)
        zahl = lambda x: float(x) if x else None
        for u in L:
            if os.path.isfile(u): bogen(u, f"{ZIEL}/{os.path.basename(os.path.dirname(os.path.abspath(u)))}_{os.path.splitext(os.path.basename(u))[0]}{'_' + w('--von', '0') + '-' + w('--bis', 'ende') if '--von' in a or '--bis' in a else ''}.jpg", 12, zahl(w('--von', None)), zahl(w('--bis', None))); continue
            r = subprocess.run([*basis.E['ytdlp'], '-q', '--no-warnings', '--no-overwrites', '--write-info-json', '-f', 'b[vcodec^=h264]/bv*[vcodec^=h264]+ba/b', '-o', f'{ZIEL}/%(uploader)s_%(id)s.%(ext)s', u], capture_output=True, text=True, encoding='utf-8', errors='replace'); i = u.rstrip('/').split('/')[-1].split('?')[0]
            q = next(iter(glob.glob(f'{glob.escape(ZIEL)}/*{i}.mp4')), None)
            if not q: print('Nicht ladbar:', u, r.stderr.strip()[-120:]); continue
            d = json.load(open(q[:-4] + '.info.json', encoding='utf-8')); print(f"\n{d.get('uploader')} | {d.get('view_count')} Aufrufe, {d.get('like_count')} Likes, {d.get('repost_count')} geteilt | {(d.get('description') or '')[:160]}"); bogen(q, q[:-4] + '.jpg')


if __name__ == '__main__': main()
