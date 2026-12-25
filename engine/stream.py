"""Findet einen Twitch-Clip im ganzen Stream wieder. Damit stimmt der Chat auf die Sekunde, und ein Clip laesst sich vorn und hinten verlaengern.

  python stream.py <clip-link>                                     zeigt, wo der Clip im Stream liegt
  python stream.py <clip-link> --davor 20 --danach 30 --nach stueck.mp4     laedt den Clip mit 20 s davor und 30 s danach in voller Qualitaet

Warum: Clips enden oft mitten im Satz, oder der Satz davor fehlt, ohne den niemand den Witz versteht. Geht nur, solange der Stream als Aufzeichnung
online ist (meist 7 bis 60 Tage). Twitch nennt nur ungefaehr das ENDE des Clips, die genaue Stelle wird am Ton gesucht (Kreuzkorrelation).
"""
import math, os, subprocess, sys, tempfile
import basis      # als Erstes: nimmt das richtige Python, findet ffmpeg, stellt Umlaute ein
import numpy as np
import kontext


def _ton(q, sr=4000):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', q, '-vn', '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(r, np.float32), sr


def _stueck(vod, von, bis, ziel, art):
    for _ in range(3):
        r = subprocess.run([*basis.E['ytdlp'], '-q', '--no-warnings', '--no-part', '-f', art, '--download-sections', f'*{math.floor(max(0, von))}-{math.ceil(bis)}', '-o', ziel, f'https://www.twitch.tv/videos/{vod}'], capture_output=True, text=True, encoding='utf-8', errors='replace')
        if r.returncode == 0 and os.path.exists(ziel): return True
    print('Stream nicht abrufbar:', (r.stderr or '').strip()[-160:]); return False


def lage(clip_ton, stueck):
    """Sekunde, an der der Clip im Stueck beginnt, und wie sicher (1 = identisch). Unter 0,5 liegt er gar nicht darin, dann ist die Sekunde geraten."""
    (v, sr), (c, _) = _ton(stueck), _ton(clip_ton); n = 1 << int(np.ceil(np.log2(len(v) + len(c)))); r = np.fft.irfft(np.fft.rfft(v, n) * np.conj(np.fft.rfft(c, n)), n)[:max(1, len(v) - len(c) // 2)]
    i = int(np.argmax(r)); return i / sr, float(r[i] / (np.sqrt((c ** 2).sum() * (v[i:i + len(c)] ** 2).sum()) + 1e-9))


def ort(link, clip_datei):
    """-> {'vod', 'start', 'dauer', 'guete'} oder None. Laedt dafuer nur die Tonspur rund um die angegebene Stelle (wenige MB)."""
    c = kontext.clip_info(link)
    if not c or not c.get('video') or c.get('videoOffsetSeconds') is None: return None
    a, d = c['videoOffsetSeconds'], c['durationSeconds']
    with tempfile.TemporaryDirectory() as t:
        z = os.path.join(t, 'ton.mp4'); von = max(0, a - d - 75)
        if not _stueck(c['video']['id'], von, a + d + 25, z, 'Audio_Only/bestaudio/worst'): return None
        # das Stueck beginnt nicht genau auf der gewuenschten Sekunde (Segmente), deshalb zaehlt das Ende: es wird bildgenau abgeschnitten
        s, g = lage(clip_datei, z)
        d = round(len(_ton(clip_datei)[0]) / 4000, 2) or d                       # Twitch nennt nur ganze Sekunden
    return {'vod': c['video']['id'], 'start': round(von + s, 1), 'dauer': d, 'guete': round(g, 2)} if g > .5 else None


def verlaengert(o, davor, danach, ziel):
    """Clip samt Umgebung laden -> Sekunden, die davor liegen, oder None. Immer auf die volle Sekunde davor abrunden: Beginnt das Stueck auch nur eine halbe Sekunde nach dem Clip, findet lage() ihn nicht."""
    von = math.floor(max(0, o['start'] - davor)); return o['start'] - von if _stueck(o['vod'], von, o['start'] + o['dauer'] + danach, ziel, '1080p60/best[height<=1080]/best') else None


def main():
    a = sys.argv[1:]; w = lambda k, s: a[a.index(k) + 1] if k in a else s
    with tempfile.TemporaryDirectory() as t:
        z = os.path.join(t, 'clip.mp4'); subprocess.run([*basis.E['ytdlp'], '-q', '--no-warnings', '-f', 'worst', '-o', z, a[0]], check=True); o = ort(a[0], z)
        print(o or 'Der Stream ist nicht mehr da oder passt nicht zum Clip.')
        if o and '--nach' in a:
            q = w('--nach', 'stueck.mp4'); v = verlaengert(o, float(w('--davor', 0)), float(w('--danach', 0)), q)
            if v is not None: s, g = lage(z, q); print(f'{q}: der Clip beginnt darin bei {s:.2f} s (Guete {g:.2f})')


if __name__ == '__main__': main()
