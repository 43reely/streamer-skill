"""Vom Schnittplan zum fertigen Video in einem Rutsch. Die zwei Befehle, die man bei jedem Clip braucht:

  python fertig.py <name> --vorschau     10 bis 30 s: prueft den Plan und legt ausgabe/bilder.jpg mit den wichtigen Stellen an
                                         (Anfang, jeder Aufbau, jeder Blitz, jeder Zoom, jedes Bild, Schluss). Erst ansehen, dann bauen
  python fertig.py <name>                alles: Cams scharf rechnen, fluessig rechnen, Video bauen, pruefen. Fertig liegt es in 04_Fertig

  python fertig.py <name> --entwurf      wie oben, aber ohne Scharf- und Fluessigrechnen (viel schneller, fuer einen ersten Blick)

Etwas geaendert? Denselben Befehl noch einmal. Er merkt selbst, was neu ist: ein anderes Wort = eine Sekunde Bild, andere Musik = nur der Ton.
Unterbrochen? Auch dann derselbe Befehl: Jede Sekunde Bild, die schon fertig war, bleibt.
Bricht nicht ab, wenn die Grafikkarte fehlt: Dann ist das Bild etwas weicher, der Rest ist gleich.

  python fertig.py <name> --aufraeumen   Ein Clip braucht 0,2 bis 1,5 GB. Das hier loescht die grossen Zwischendateien, sobald das Video abgenommen ist.
                                         Original, Plan und fertiges Video bleiben. Spaeter doch etwas aendern: vorbereiten.py mit demselben Namen und Link
"""
import os, re, subprocess, sys, time
import basis      # als Erstes: nimmt das richtige Python, findet ffmpeg, stellt Umlaute ein

UNWICHTIG = re.compile(r'^\s*(Bogen|Tonbild|Bilder):|fertig in \d|^\S+\.json$|^\s*$')


def stellen(p, hoechstens=20):
    """Die Zeiten im fertigen Video, an denen etwas schiefgehen kann. Dazwischen gleichmaessig aufgefuellt."""
    d, T = p.d, [(0.06, 0), (p.dauer - .12, 0)]
    T += [(p.aus(z['von']) + .35, 1) for z in d['szenen'] if p.aus(z['bis']) - p.aus(z['von']) > .4]
    T += [(e['a0'] + .06, 0) for e in d.get('blitze', []) if e['art'] != 'weiss'] + [(e['a1'] - .05, 1) for e in d.get('zoom', [])]
    T += [(e['a0'] + .45, 1) for e in d.get('unten', [])] + [((e['a0'] + e['a1']) / 2, 1) for e in d.get('kleber', []) + d.get('chat', []) + d.get('spielfahrt', [])]
    T += [((w['a0'] + w['a1']) / 2, 2) for w in sorted(d['worte'], key=lambda w: -len(w['text']))[:3]]      # die laengsten Untertitel: passen sie?
    o = []
    for t, _ in sorted(T, key=lambda x: x[1]):
        t = min(max(t, 0), p.dauer - .05)
        if len(o) < hoechstens and all(abs(t - x) > .25 for x in o): o.append(t)
    while len(o) < min(15, hoechstens, int(p.dauer * 2)):                       # groesste Luecke halbieren
        o.sort(); g = [0.0, *o, p.dauer]; i = max(range(len(g) - 1), key=lambda i: g[i + 1] - g[i]); o.append((g[i] + g[i + 1]) / 2)
    return sorted(round(t, 2) for t in o)


def lauf(skript, *arg, still=True):
    """Startet ein Skript und zeigt nur, was man wissen muss. -> (gelungen, Ausgabezeilen)"""
    r = subprocess.Popen([sys.executable, os.path.join(basis.HIER, skript), *arg], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace'); Z = []
    for z in r.stdout:
        Z.append(z.rstrip())
        if not still or 'Warte auf die Grafikkarte' in z or 'Die Grafikkarte ist frei' in z: print(z.rstrip(), flush=True)
    return r.wait() == 0, Z


ZWISCHEN = re.compile(r'^(quelle_cfr\.(mp4|stand)|klein\.mp4|zehn\.mp4|clip\.mp4|lang\.mp4|bild\.mp4|quelle_ton\.wav|mix\w*\.wav|spur_\w+\.wav|stimme_roh\.wav|(scharf|fluss)\w*\.(mp4|mkv|json)(\.teil\.mp4)?)$')


def aufraeumen(o):
    """Loescht nur, was sich aus Original und Plan wieder berechnen laesst, und nur, wenn beides und das fertige Video da sind."""
    fehlt = [x for x in ('schnitt.json', 'arbeit/quelle.mp4', f'ausgabe/{os.path.basename(o)}.mp4') if not os.path.exists(os.path.join(o, x))]
    if fehlt: sys.exit(f"Nichts geloescht, es fehlt: {', '.join(fehlt)}")
    w = os.path.join(o, 'arbeit'); L = [x for x in os.listdir(w) if ZWISCHEN.match(x)]; mb = sum(os.path.getsize(os.path.join(w, x)) for x in L) / 1e6
    if os.path.isdir(f'{w}/bild'): B = os.listdir(f'{w}/bild'); mb += sum(os.path.getsize(f'{w}/bild/{x}') for x in B) / 1e6; L += [f'bild/{x}' for x in B]
    for x in L: os.remove(os.path.join(w, x))
    if os.path.isdir(f'{w}/bild'): os.rmdir(f'{w}/bild')
    print(f'{len(L)} Zwischendateien geloescht, {mb:.0f} MB frei. Original, Plan und Video sind noch da')


def main():
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    if len(a) != 1: sys.exit(__doc__)
    if '--aufraeumen' in sys.argv: return aufraeumen(basis.ordner(a[0]))
    o = basis.ordner(a[0]); t0 = time.time(); uhr = lambda s: print(f'[{time.time() - t0:4.0f} s] {s}', flush=True)
    if '--vorschau' in sys.argv:
        import bauen as b
        ok, Z = lauf('pruefen.py', o, '--plan'); print('\n'.join(z for z in Z if z)); p = b.Plan(o); b.zeiten(p); b.einzelbilder(o, stellen(p)); Z = lauf('schaerfer.py', o, '--plan')[1] if basis.nvidia() else []; print(f"Scharfrechnen: {next((z for z in Z if z.startswith('Hoechstens')), 'nichts zu tun' if basis.nvidia() else 'faellt weg, keine NVIDIA-Grafikkarte')}"); uhr('Vorschau fertig. bilder.jpg ansehen, Meldungen klaeren, dann  python fertig.py ' + a[0]); return
    if '--entwurf' not in sys.argv:
        for s, was in (('schaerfer.py', 'Cams scharf gerechnet'), ('fluessig.py', 'Cams fluessig gerechnet')):
            ok, Z = lauf(s, o); wenig = [z for z in Z if re.search(r'nichts zu tun|faellt weg', z)]
            if ok: uhr(wenig[-1].strip() if wenig else f"{was}: {sum(' fertig: ' in z for z in Z)} Abschnitte neu, der Rest war schon da")
            else: uhr(f"{s} ging nicht, das Video wird trotzdem gebaut: {' '.join(Z[-2:])[:300]}")
    ok, Z = lauf('bauen.py', o)
    if not ok: print('\n'.join(Z[-15:])); sys.exit('Bauen gescheitert')
    print('\n'.join('  ' + z for z in Z if not UNWICHTIG.search(z))); uhr('Video gebaut'); ok, Z = lauf('pruefen.py', o); print('\n'.join(z for z in Z if z)); uhr('fertig')


if __name__ == '__main__': main()
