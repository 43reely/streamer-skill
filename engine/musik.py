"""Hintergrundmusik: welcher Sound laeuft, ab welcher Stelle, und wie leise.

  python musik.py liste                                  alle Sounds: da oder fehlt, Stimmung, Titel, Link, Dateiname
  python musik.py waehlen <ordner>                       reihum: Zufall, aber nie einer, der gerade erst dran war (macht vorbereiten.py von selbst)
  python musik.py waehlen <ordner> --stimmung ruhig      dasselbe, aber nur aus denen, die zum Ton des Clips passen
  python musik.py waehlen <ordner> --track kairi_crystal --teil beat --ab 42.685 --grund "er rastet aus"
  python musik.py waehlen <ordner> --keine               dieses Video ohne Musik
  python musik.py dazu <datei> --name mein_sound --titel "Titel" --von-wem "Kuenstler" --stimmung cool,chaos
                                                         eigenen Sound aufnehmen: misst Pausen, Gesang und gute Einstiege selbst

Stimmungen: cool, drama, albern, ruhig, nachdenklich, chaos (Bedeutung in SKILL.md, Abschnitt 7).
Danach  python fertig.py <ordner>  wie immer. War das Video schon gebaut, wird nur der Ton neu gemischt, das Bild bleibt.

So bleibt die Musik im Hintergrund: Erst werden laute und leise Stellen des Stuecks angeglichen, dann weicht sie der Stimme etwas aus,
und am Ende wird sie auf einen festen Abstand zur Stimme gestellt ("abstand", Standard 25). Gemessen wird die empfundene Lautheit, zur
Haelfte wie ueber Kopfhoerer und zur Haelfte wie ueber einen Handy-Lautsprecher, der keinen Bass kann. Darum ist jeder Sound gleich leise,
egal wie laut die Datei ist. Lauter Spielton kann sie dann immer noch ganz zudecken. Dafuer wird der Spielton im Entwurf etwas leiser gestellt
("spielton"), und die Musik kommt bis zu 6 naeher, gerade so weit, dass man sie wieder leise hoert.
"""
import json, os, random, shutil, subprocess, sys, time
import basis      # als Erstes: nimmt das richtige Python, findet ffmpeg, stellt Umlaute ein
import numpy as np
import stil

SR = 48000
ORT = f'{basis.MAT}/musik'; EIGENE, VERLAUF = f'{ORT}/eigene.json', f'{ORT}/verlauf.json'
STIMMUNGEN = ('cool', 'drama', 'albern', 'ruhig', 'nachdenklich', 'chaos')
ENDUNGEN = ('.wav', '.mp3', '.m4a', '.flac', '.ogg', '.opus', '.webm', '.aac', '.mp4')


def lesen(q, sonst): return json.load(open(q, encoding='utf-8')) if os.path.exists(q) else sonst


def schreiben(q, d): os.makedirs(os.path.dirname(q), exist_ok=True); json.dump(d, open(q, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def katalog():
    """Die mitgelieferte Liste, darueber die eigenen Sounds des Nutzers (gleicher Name ersetzt)."""
    K = lesen(os.path.join(basis.HIER, 'musik.json'), {}); K.update(lesen(EIGENE, {})); return {k: v for k, v in K.items() if k[0] != '_'}


def datei(name, e=None):
    """Weg zur Datei oder None. Die Endung ist egal, nur der Name muss stimmen."""
    q = (e or {}).get('datei') or name; q = q if os.path.isabs(q) else f'{ORT}/{q}'
    return q if os.path.isfile(q) else next((os.path.splitext(q)[0] + x for x in ENDUNGEN if os.path.isfile(os.path.splitext(q)[0] + x)), None)


# ---------- Auswahl ----------
def ziehen(video, stimmung=None, track=None, teil=None, ab=None, grund=None):
    """Ein Sound fuer dieses Video. Ohne Vorgabe Zufall aus denen, die laenger nicht dran waren: Die zuletzt benutzten setzen aus."""
    K, S = katalog(), stil.S; V = [v for v in lesen(VERLAUF, []) if v['video'] != video]
    L = [(n, t) for n, e in K.items() if datei(n, e) and (track or n not in S['musik_nie']) and (track or not S['musik_nur'] or n in S['musik_nur']) for t in e['teile']
         if (not track or n == track) and (not teil or t['name'] == teil) and (not stimmung or stimmung in t['stimmung'])]
    if not L: return None
    namen = sorted({n for n, _ in L}); alter = {n: next((i for i, v in enumerate(reversed(V)) if v['track'] == n), 10 ** 6) for n in namen}      # 0 = lief im letzten Video
    frei = sorted(namen, key=lambda n: alter[n])[(len(namen)) // 2:]                # von fuenf setzen die zwei zuletzt benutzten aus, aus den drei anderen wird gelost
    n = random.choice(frei); t = random.choice([t for m, t in L if m == n]); alt = next((v.get('von') for v in reversed(V) if v['track'] == n and v.get('teil') == t['name']), None)
    von = float(ab) if ab is not None else random.choice([x for x in t['starts'] if x != alt] or t['starts'])
    return {'track': n, 'teil': t['name'], 'von': von, 'abstand': S['musik_abstand'], 'grund': grund or (f'passt zur Stimmung {stimmung}' if stimmung else 'fest gewaehlt' if track else 'reihum gezogen')}


def merken(video, m):
    if video[0] == '_': return                                                  # Selbsttest zaehlt nicht mit
    V = [v for v in lesen(VERLAUF, []) if v['video'] != video]
    if m and m.get('track'): V.append({'video': video, 'track': m['track'], 'teil': m.get('teil'), 'von': m.get('von'), 'tag': time.strftime('%Y-%m-%d')})
    schreiben(VERLAUF, V[-200:])


def fuer(video, arbeit=None):
    """Was in den Entwurf kommt. Einstellung "musik": "wechsel" (Standard), ein fester Eintrag {"track": ...} oder null = keine Musik."""
    M = basis.E['musik']
    if not M: return None
    if arbeit and os.path.exists(f'{arbeit}/quelle_cfr.rest.wav'):
        anteil, db = im_clip(f'{arbeit}/quelle_cfr.rest.wav', f'{arbeit}/quelle_cfr.stimme.wav')
        if anteil > .3 and db > -30: print(f'Im Clip selbst laeuft schon Musik ({anteil:.0%} der Zeit, {-db:.0f} dB unter der Stimme). Zwei Stuecke uebereinander klingen falsch, darum kein eigener Sound. Trotzdem gewuenscht: python musik.py waehlen {video}'); merken(video, None); return None
    m = ziehen(video, track=M.get('track'), teil=M.get('teil'), ab=M.get('von')) if isinstance(M, dict) and M.get('track') else dict(M) if isinstance(M, dict) else ziehen(video)
    merken(video, m); return m


def spielton(arbeit, reden, dauer, mit_musik=True):
    """Wie viel leiser soll das Spiel werden (0 bis -6 dB)? Gemessen dort, wo jemand redet. Die Hintergrundmusik liegt 25 unter der Stimme: Ein Spiel, das lauter ist, deckt sie zu. Ohne Musik zaehlt nur, dass man den Streamer versteht."""
    r, s = (f'{arbeit}/quelle_cfr.{x}.wav' for x in ('rest', 'stimme'))
    if not (os.path.exists(r) and os.path.exists(s)) or sum(b - a for a, b in reden) < .35 * dauer: return 0      # kaum Sprache: dann steckt der Witz im Bild oder im Geraeusch
    x, v = laden(r).mean(1), laden(s).mean(1); k = min(len(x), len(v)); w = np.zeros(k, bool)
    for a, b in reden: w[int(a * SR):int(b * SR)] = True
    ab = 10 * np.log10(((v[:k][w] ** 2).mean() + 1e-12) / ((x[:k][w] ** 2).mean() + 1e-12)); leiser = int(round(min(0, max(-6, ab - (26 if mit_musik else 14)))))
    if leiser > -2 or im_clip(r, s)[0] > .3: return 0                            # leise genug, oder es laeuft Musik, die zum Clip gehoert
    print(f'Das Spiel liegt {ab:.0f} dB unter der Stimme' + (' und wuerde die Hintergrundmusik zudecken' if mit_musik else ' und macht ihn schwer verstaendlich') + f'. Im Entwurf steht darum "spielton": {leiser}, die Stimme bleibt gleich. Gehoert ein Geraeusch aus dem Spiel zum Witz: auf 0 stellen.'); return leiser


def im_clip(rest, stimme):
    """Laeuft im Clip selbst schon Musik? Gemessen am Rest ohne Stimme: Musik hat gehaltene Toene, Spielgeraeusche haben keine. -> (Anteil der Zeit, dB gegen die Stimme)"""
    x, v = laden(rest).mean(1), laden(stimme).mean(1); N, h, k = 8192, 2048, SR // 10; p = lambda a: 10 * np.log10((np.resize(a, (len(a) // k, k)) ** 2).mean() + 1e-12)
    if len(x) < N * 4: return 0.0, -99.0
    f = np.fft.rfftfreq(N, 1 / SR); b = (f > 90) & (f < 3000); fe = np.hanning(N).astype(np.float32); P = 20 * np.log10(np.array([np.abs(np.fft.rfft(x[i:i + N] * fe))[b] for i in range(0, len(x) - N, h)]) + 1e-6)
    grund = np.array([np.convolve(np.pad(z, 25, 'edge'), np.ones(51) / 51, 'valid') for z in P]); sp = (P > grund + 12) & (P >= np.roll(P, 1, 1)) & (P >= np.roll(P, -1, 1)); halt = sp.copy()
    for d in (1, 2, 3, 4): s = np.pad(sp, ((0, d), (0, 0)))[d:]; halt &= s | np.roll(s, 1, 1) | np.roll(s, -1, 1)       # derselbe Ton rund 0,2 s spaeter noch da
    m = P.max(1); return float(np.mean(halt.sum(1)[m > np.percentile(m, 90) - 25] >= 3)), p(x) - p(v)


# ---------- Klang ----------
def laden(q, von=0.0, dauer=None):
    r = subprocess.run(['ffmpeg', '-v', 'error', *(['-ss', f'{von:.4f}'] if von else []), '-i', q, *(['-t', f'{dauer:.4f}'] if dauer else []), '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32).reshape(-1, 2).copy()


def _gewichten(x, handy=False):
    """Hoerkurve nach BS.1770, wahlweise dazu der fehlende Bass eines Handy-Lautsprechers (Hochpass bei 250 Hz)."""
    n = 1 << int(np.ceil(np.log2(max(len(x), 1024)))); f = np.fft.rfftfreq(n, 1 / SR); z = np.exp(-2j * np.pi * f / SR)
    h = lambda b, a: (b[0] + b[1] * z + b[2] * z ** 2) / (a[0] + a[1] * z + a[2] * z ** 2)
    H = np.abs(h([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585]) * h([1, -2, 1], [1, -1.99004745483398, .99007225036621]))
    if handy: r = (f / 250) ** 2; H = H * r / np.sqrt(1 + r * r)
    return np.fft.irfft(np.fft.rfft(x, n, axis=0) * H[:, None].astype(np.float32), n, axis=0)[:len(x)]


def _bloecke(x, handy=False):
    """Leistung je 0,1 s nach der Hoerkurve."""
    w = SR // 10; k = _gewichten(x, handy); n = max(1, len(k) // w); return (np.resize(k, (n * w, 2)).reshape(n, w, 2) ** 2).mean(1).sum(1)


def _lufs(x, handy=False):
    b = np.convolve(_bloecke(x, handy), np.ones(4) / 4, 'valid') if len(x) >= SR * .4 else _bloecke(x, handy); L = -.691 + 10 * np.log10(b + 1e-12); g = b[L > -70]
    if not len(g): return -99.0
    g = b[(L > -70) & (L > -.691 + 10 * np.log10(g.mean()) - 10)]; return float(-.691 + 10 * np.log10(g.mean()))


def laut(x):
    """Empfundene Lautheit: Mittel aus Kopfhoerer und Handy-Lautsprecher."""
    return (_lufs(x) + _lufs(x, True)) / 2


def gleichmaessig(x):
    """Laute Passagen herunter, leise hoch (hoechstens 10 dB, weich): Unter der Stimme soll das Stueck ueberall gleich leise liegen."""
    b = _bloecke(x); n = len(b)
    if n < 20: return x
    k = np.ones(7) / 7; L = 10 * np.log10(np.convolve(np.pad(b, 3, 'edge'), k, 'valid') + 1e-12); m = np.median(L); da = L > m - 20
    if da.sum() < 5: return x
    i = np.arange(n); g = np.interp(i, i[da], np.clip((m - L[da]) * .75, -9, 10)); w = np.exp(-.5 * (np.arange(-9, 10) / 3) ** 2); g = np.convolve(np.pad(g, 9, 'edge'), w / w.sum(), 'valid')
    return x * (10 ** (np.interp(np.arange(len(x)) / (SR // 10) - .5, i, g) / 20))[:, None].astype(np.float32)


def aufloesen(M):
    """Eintrag aus schnitt.json -> Datei, Startstelle, Strecken, Abstand. None, wenn keine Musik laufen soll oder die Datei fehlt."""
    if not M: return None
    if M.get('track'):
        e = katalog().get(M['track'])
        if not e: print(f"Hintergrundmusik: '{M['track']}' steht nicht in der Liste (python musik.py liste), Video wird ohne gebaut"); return None
        t = next((t for t in e['teile'] if t['name'] == M.get('teil')), e['teile'][0]); q = datei(M['track'], e); name = f"{e['von_wem']}, {e['titel']}"
        if not q: print(f"Hintergrundmusik fehlt: {name}, {e.get('link', '')}\n   speichern als {ORT}/{os.path.splitext(e.get('datei', M['track']))[0]}.mp3 (Video wird ohne gebaut)"); return None
        von = M.get('von', t['starts'][0]); L = t['strecken']; blende = t.get('blende', .3)
    else:                                                                       # einfacher Eintrag {"datei": ..., "von": ...}: laeuft ab "von" bis zum Ende und dann wieder ab "von"
        q = datei(M.get('datei', '')); name = M.get('datei'); von = M.get('von', 0.0); blende = .3
        if not q: print(f'Hintergrundmusik fehlt: {name} (Video wird ohne gebaut)'); return None
        L = [[von, max(von + 1, basis.laenge(q) - .5)]]
    return {'q': q, 'name': name, 'von': von, 'strecken': L, 'blende': blende, 'abstand': M['abstand'] if 'abstand' in M else 5 - M['db'] if 'db' in M else stil.S['musik_abstand']}      # db = alte Schreibweise


def spur(m, n):
    """Genau n Abtastwerte ab der Startstelle. Ist eine Strecke zu Ende, klingt sie weich aus, und auf demselben Schlag beginnt die naechste: Die Musik setzt nie aus."""
    L = m['strecken']; i = next((i for i, (a, b) in enumerate(L) if a - .05 <= m['von'] < b - 2), None); ab, bis = (m['von'], L[i][1]) if i is not None else (m['von'], max(basis.laenge(m['q']) - .5, m['von'] + 1)); i = -1 if i is None else i
    aus, r = int(m['blende'] * SR), int(.006 * SR); o = np.zeros((n + aus + SR, 2), np.float32); p = 0
    while p < n:
        d = int(round((bis - ab) * SR)); x = laden(m['q'], ab, bis - ab + m['blende'] + .05)[:d + aus]
        if len(x) < SR // 2: raise SystemExit(f"Musik {m['q']}: ab Sekunde {ab} kommt nichts mehr, 'von' pruefen")
        d = min(d, len(x)); k = len(x) - d; x[:r] *= np.linspace(0, 1, r)[:, None].astype(np.float32)
        if k: x[d:] *= np.cos(np.linspace(0, np.pi / 2, k))[:, None].astype(np.float32)
        z = min(len(x), len(o) - p); o[p:p + z] += x[:z]; p += d; i = (i + 1) % len(L); ab, bis = L[i]
    return gleichmaessig(o[:n])


MEHR = 6                                                                        # so viel naeher darf sie hoechstens kommen, wenn der Spielton sie zudeckt


def unter(mu, stimme, abstand, sounds=0):
    """Musik auf den festen Abstand unter die Stimme stellen. Hoert man sie dort fast nie, weil der Spielton sie zudeckt, kommt sie bis zu 6 dB naeher.
    Wer "abstand" ueber 25 stellt, will sie leiser haben: Dann bleibt es dabei."""
    s = laut(stimme); s = s if s > -60 else -22.0                                # Clip ganz ohne Stimme: so tun, als laege sie auf ueblicher Hoehe
    mu = mu * np.float32(10 ** ((s - abstand - laut(mu)) / 20))
    if abstand > 25: return mu
    m, c = _toene(mu), _toene(stimme + sounds); mehr = next((x for x in range(MEHR + 1) if _anteil(m + x, c) >= .15), MEHR)
    if mehr: print(f'Der Spielton deckt die Musik zu, sie kommt {mehr} dB naeher')
    return mu * np.float32(10 ** (mehr / 20))


def _toene(x):
    """Staerke je Zehntelsekunde in 24 Tonhoehen von 80 Hz bis 12 kHz, in dB."""
    N = 8192; x = x.mean(1); x = np.pad(x, (0, max(0, N - len(x)))); f = np.fft.rfftfreq(N, 1 / SR); g = np.geomspace(80, 12000, 25); w = np.hanning(N).astype(np.float32)
    I = [np.flatnonzero((f >= a) & (f < b)) for a, b in zip(g, g[1:])]; P = (np.abs(np.fft.rfft(x[a:a + N] * w)) ** 2 for a in range(0, max(1, len(x) - N), SR // 10)); return 10 * np.log10(np.array([[p[i].sum() for i in I] for p in P]) + 1e-9)


def _anteil(m, c): return float((((m - c > -6) & (m > -45)).sum(1) >= 3).mean())


def hoerbar(mu, clip):
    """In welchem Teil der Zeit ist die Musik ueberhaupt zu hoeren? Jede Tonhoehe zaehlt fuer sich: In mindestens dreien muss sie bis auf 6 dB an den Clip herankommen.
    In den Referenzvideos sind es 25 bis 74 %, unter 8 % hoert sie niemand mehr."""
    return _anteil(_toene(mu), _toene(clip))


# ---------- Eigener Sound ----------
def dazu(q, name, titel, von_wem, stimmung):
    """Misst einen eigenen Sound aus und traegt ihn ein: Pausen und Gesang aussparen, gute Einstiege finden."""
    if not os.path.isfile(q): sys.exit(f'Datei nicht gefunden: {q}')
    falsch = [s for s in stimmung if s not in STIMMUNGEN]
    if falsch: sys.exit(f"Unbekannte Stimmung {falsch}, moeglich: {', '.join(STIMMUNGEN)}")
    os.makedirs(ORT, exist_ok=True); z = f'{ORT}/{name}{os.path.splitext(q)[1].lower()}'
    if os.path.abspath(q) != os.path.abspath(z): shutil.copy(q, z)
    x = laden(z); b = _bloecke(x); T = len(b) / 10; L = 10 * np.log10(np.convolve(b, np.ones(3) / 3, 'same') + 1e-12); schlecht = L < np.median(L) - 14; gesang = gesangsstellen(z, len(b))
    if gesang is not None:
        if gesang.mean() > .6: print(f'ACHTUNG: Auf {gesang.mean():.0%} der Laenge wird gesungen. Gesang kaempft mit dem Streamer um die Ohren, besser eine Instrumental-Fassung nehmen.')
        elif gesang.any(): print(f'Gesang auf {gesang.mean():.0%} der Laenge gefunden, diese Stellen werden ausgelassen'); schlecht |= gesang
    lauf, S = 0, []
    for i, s in enumerate(np.r_[~schlecht, False]):
        if s: lauf += 1; continue
        if lauf >= 80: S.append([round((i - lauf) / 10, 2), round(i / 10 - .2, 2)])
        lauf = 0
    if not S: S = [[0.0, round(T - .5, 2)]]; print('Keine laengere Stelle ohne Pause gefunden, es wird das ganze Stueck benutzt. Bitte anhoeren.')
    S = sorted(S, key=lambda s: s[0] - s[1])[:4]; e = einsaetze(x); starts = []
    for a, c in S:                                                              # Einstiege: kraeftige Anschlaege, mindestens 8 s auseinander, nie im letzten Stueck der Strecke
        for t, _ in sorted([k for k in e if a - .1 <= k[0] <= max(a + .5, c - 12)], key=lambda k: -k[1]):
            if len(starts) < 5 and all(abs(t - s) > 8 for s in starts): starts.append(round(t, 3))
    if not starts: starts = [S[0][0]]
    for s in S:
        if all(not s[0] - .1 <= t < s[1] for t in starts): starts.append(s[0])
    D = lesen(EIGENE, {}); D[name] = {'titel': titel, 'von_wem': von_wem, 'datei': os.path.basename(z), 'link': '', 'klang': '', 'passt': '', 'nicht': '', 'teile': [{'name': 'haupt', 'stimmung': stimmung, 'starts': starts, 'strecken': S, 'blende': .4}]}; schreiben(EIGENE, D)
    print(f"Aufgenommen: {name} ({T:.0f} s), Einstiege {starts}, Strecken {S}\nEingetragen in {EIGENE}. Dort kannst du 'passt' und 'nicht' in Worten ergaenzen.")


def gesangsstellen(q, n):
    """Je 0,1 s: Wird hier gesungen? Trennt die Stimme heraus. None, wenn die Trennung nicht laeuft."""
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        t = f'{d}/m.wav'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', q, '-vn', '-ac', '2', '-ar', '44100', t], check=True); r = subprocess.run([basis.E['python_ton'], f'{basis.HIER}/trennen.py', t], capture_output=True, text=True, encoding='utf-8', errors='replace')
        if r.returncode or not os.path.exists(f'{d}/m.stimme.wav'): print('Gesang konnte nicht geprueft werden, bitte selbst hinhoeren'); return None
        v, a = _bloecke(laden(f'{d}/m.stimme.wav')), _bloecke(laden(t))
    k = np.ones(30) / 30; v, a = [np.convolve(np.pad(y, 15, 'edge'), k, 'same')[15:15 + len(y)] for y in (v, a)]; m = min(len(v), len(a), n); o = np.zeros(n, bool); o[:m] = 10 * np.log10((v[:m] + 1e-12) / (a[:m] + 1e-12)) > -11; return o


def einsaetze(x):
    """Anschlaege im Stueck: [(Sekunde, Staerke)], in Bloecken gerechnet, damit auch lange Stuecke wenig Speicher brauchen."""
    m = x.mean(1).astype(np.float32); h, f = 240, 1024; fe = np.hanning(f).astype(np.float32); alt, D = None, []
    for i in range(0, len(m) - f, h * 2000):
        r = np.lib.stride_tricks.sliding_window_view(m[i:i + h * 2000 + f - h], f)[::h]; s = np.log1p(np.abs(np.fft.rfft(r * fe, axis=1)) * 40); D.append(np.maximum(0, np.diff(np.vstack([s[:1] if alt is None else alt, s]), axis=0)).mean(1)); alt = s[-1:]
    d = np.concatenate(D); b = np.convolve(d, np.ones(61) / 61, 'same') + 1e-6; s = d - b
    return [((i * h + f / 2) / SR - .006, float(s[i])) for i in range(2, len(s) - 2) if s[i] > 1.2 * b[i] and s[i] == s[max(0, i - 8):i + 9].max()]


# ---------- Ablauf ----------
def liste():
    V = lesen(VERLAUF, []); fehlt = 0
    for n, e in katalog().items():
        q = datei(n, e); fehlt += not q; zahl = sum(v['track'] == n for v in V)
        print(f"{'da    ' if q else 'FEHLT '} {n:18s} {e['von_wem']}, {e['titel']}" + (f'  (schon {zahl} mal benutzt)' if zahl else ''))
        for t in e['teile']: print(f"         {t['name']:10s} {', '.join(t['stimmung']):38s} Einstiege {t['starts']}")
        if e.get('passt'): print(f"         passt: {e['passt']}\n         nicht: {e['nicht']}")
        if not q: print(f"         Link:  {e.get('link', '')}\n         speichern als {ORT}/{os.path.splitext(e.get('datei', n))[0]}.mp3 (oder .wav, .m4a, .webm)")
    if fehlt: print(f'\n{fehlt} fehlen. Ohne Datei wird das Video ohne Musik gebaut, oder es laufen nur die vorhandenen im Wechsel.')


def main():
    a = sys.argv[1:]; w = lambda k, s=None: a[a.index(k) + 1] if k in a else s
    if not a or a[0] == 'liste': return liste()
    if a[0] == 'dazu': return dazu(a[1], w('--name') or os.path.splitext(os.path.basename(a[1]))[0].lower().replace(' ', '_'), w('--titel', os.path.basename(a[1])), w('--von-wem', 'unbekannt'), [s.strip() for s in w('--stimmung', 'cool').split(',')])
    if a[0] != 'waehlen': sys.exit(__doc__)
    q = os.path.join(basis.ordner(a[1]), 'schnitt.json'); d = json.load(open(q, encoding='utf-8')); video = os.path.basename(os.path.dirname(q)); s = w('--stimmung')
    if s and s not in STIMMUNGEN: sys.exit(f"Stimmung '{s}' gibt es nicht, moeglich: {', '.join(STIMMUNGEN)}")
    m = None if '--keine' in a else ziehen(video, s, w('--track'), w('--teil'), w('--ab'), w('--grund'))
    if m is None and '--keine' not in a: liste(); sys.exit('Kein passender Sound da, nichts geaendert')
    d['musik'] = m; basis.speichern(q, d); merken(video, m)
    print('Ohne Musik' if m is None else f"{katalog()[m['track']]['von_wem']}, {katalog()[m['track']]['titel']}, Teil {m['teil']}, ab {m['von']} s ({m['grund']})")
    o = os.path.dirname(q); kurz = os.path.basename(o); kurz = kurz if os.path.normcase(os.path.abspath(f'{basis.PROD}/{kurz}')) == os.path.normcase(os.path.abspath(o)) else f'"{o}"'
    if os.path.exists(f'{o}/arbeit/bild/stand.json'): print(f'Neu mischen: python fertig.py {kurz}  (das Bild bleibt, nur der Ton wird neu)')


if __name__ == '__main__': main()
