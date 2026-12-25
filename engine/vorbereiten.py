"""Macht aus einem Clip-Link oder einer Datei ein Arbeitsverzeichnis mit Entwurf (schnitt.json) und allem, was man zum Verstehen braucht.

  python vorbereiten.py <name> <twitch-link oder datei> [--von S] [--bis S] [--sprache german] [--cam x,y,b,h] [--modus gameplay|fullcam|call]
                        [--wechsel S,S] [--namen anna,ben,...] [--sperre x,y,b,h[;x,y,b,h]] [--davor S] [--danach S]

Quelle: Twitch-Clip, oder eine Stelle aus einem ganzen Stream, einem YouTube-Video, einer eigenen Aufnahme. Ist sie laenger als 3 Minuten, dazu --von und --bis (Sekunden oder 1:02:03).
--davor und --danach holen mehr aus dem Stream (Twitch, solange die Aufzeichnung online ist): wenn die Vorgeschichte fehlt oder der Clip mitten im Satz endet.

Schritte: laden, Titel und Chat holen, feste Bildrate, Aufbau erkennen (eine Cam, Fullcam, Call mit mehreren), Gesichter verfolgen,
Einblendungen (Twitch-Untertitel, Chat) sperren, Stimme trennen, Worte hoeren, stille Stellen beurteilen: Leerlauf oder passiert etwas?
Ergebnis in <arbeitsordner>/03_Produktion/<name>/:
  schnitt.json             Entwurf. Danach verstehen, pruefen, Effekte setzen (SKILL.md)
  arbeit/kontext.txt       ZUERST LESEN: eigene Regeln, Titel, Aufbau, Mitschrift mit Zeiten, stille Stellen, Chat, Musik
  arbeit/chat.txt          der ganze Chat zur Stelle, nur wenn die Auswahl in kontext.txt nicht reicht
  arbeit/uebersicht.jpg    1 Bild je Sekunde: Cam rot, Spielausschnitt gelb, Sperrzonen blau
  arbeit/raster.jpg        nur wenn Cam oder Ausschnitt falsch sind: grosses Bild mit Linien alle 100 Pixel zum Ablesen der Werte
  arbeit/personen.jpg      nur bei Calls: jede Person als Zeile, gruen umrandet, wenn sie spricht
  arbeit/mund.jpg          sonst: Gesicht alle 0,25 s. Wer redet gerade, der Streamer oder ein Mitspieler?
  arbeit/stille.jpg        jede stille Stelle als Bilderreihe. IMMER ansehen, bevor sie rausfliegt
"""
import contextlib, difflib, io, json, os, re, shutil, subprocess, sys, time
import basis      # als Erstes: nimmt das richtige Python, findet ffmpeg, stellt Umlaute ein
import start
if __name__ == '__main__': start.vor_dem_clip()      # neueste Fassung? Alles eingerichtet? Erst danach die Pakete laden, sie koennten ja fehlen
import cv2
import numpy as np
import soundfile as sf
import einrichten, erkennen as e, kontext, musik, stil, stream

HIER = os.path.dirname(os.path.abspath(__file__)); B, H = 1080, 1920
FARBFOLGE = ['weiss', 'gelb', 'orange', 'rosa', 'gruen']


LAENGSTENS = 180                              # Sekunden: Laengeres nur mit --von und --bis


def sek(x):
    """'754.5', '12:34' oder '1:02:03' -> Sekunden"""
    s = 0.0
    for t in str(x).split(':'): s = s * 60 + float(t)
    return s


def zulaessig(q, von, bis):
    """Vor dem Laden: Kanal-Links, Livestreams und ganze Streams abfangen. Sonst laedt es stundenlang, oder ein Livestream wird endlos aufgenommen."""
    if re.search(r'/clip/|clips\.twitch', q): return
    if not re.match(r'https?://', q):
        if not os.path.exists(q): sys.exit(f'Die Datei gibt es nicht: {q}')
        lang = e.probe(q)[3]
    else:
        m = re.search(r'twitch\.tv/(?!videos/)(\w+)', q)
        if m: sys.exit(f'Das ist der Link zu einem Kanal, nicht zu einem Clip. Auf Twitch den Clip oeffnen, auf Teilen gehen, Link kopieren. Oder gute Clips suchen:  python finden.py {m[1].lower()} --zeit woche')
        frage = lambda: subprocess.run([*basis.E['ytdlp'], '--no-warnings', '--playlist-items', '1', '--print', '%(is_live)s %(duration)s', q], capture_output=True, text=True, encoding='utf-8', errors='replace'); r = frage()
        if r.returncode and einrichten.ytdlp_neu(): r = frage()
        t = r.stdout.split()
        if r.returncode or len(t) < 2: sys.exit('Download gescheitert: ' + (r.stderr.strip().splitlines() or [q])[-1])
        if t[0] == 'True' and not (von and bis): sys.exit('Das ist ein laufender Livestream. Dort erst einen Clip erstellen und dessen Link nehmen')
        lang = float(t[1]) if re.fullmatch(r'[\d.]+', t[1]) else 0
    if lang > LAENGSTENS and not (von and bis):
        m = re.search(r'[?&]t=(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s?)?', q); a = int(m[1] or 0) * 3600 + int(m[2] or 0) * 60 + int(m[3] or 0) if m else 0
        sys.exit(f'Das Video ist {lang / 60:.0f} Minuten lang, geschnitten wird nur ein Stueck davon (bis rund {LAENGSTENS} s). Die Stelle dazuschreiben, in Sekunden oder als Uhrzeit' + (f', im Link steht schon der Anfang:  --von {a} --bis {a + 45}' if a else ':  --von 12:34 --bis 13:15'))


def holen(q, ziel, von=None, bis=None):
    """Datei kopieren oder Link laden. Mit von/bis wird aus langen Streams nur der Bereich geholt. -> True, wenn schon zugeschnitten"""
    if os.path.exists(q) and von and bis and os.path.getsize(q) > 1.5e9:            # grosse eigene Aufnahme: nur das Stueck herausholen statt alles zu kopieren
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(sek(von)), '-i', q, '-t', str(sek(bis) - sek(von)), '-map', '0:v:0', '-map', '0:a?', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '12', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '320k', ziel], check=True); return True
    if os.path.exists(q): shutil.copy(q, ziel); return False
    lang = (von or bis) and not re.search(r'/clip/|clips\.twitch', q); teil = ['--download-sections', f"*{von or 0}-{bis or 'inf'}", '--force-keyframes-at-cuts'] if lang else []
    for n in range(3):
        if n == 1: einrichten.ytdlp_neu()                                        # meistens liegt es daran
        if subprocess.run([*basis.E['ytdlp'], '-q', '--no-warnings', '-f', 'bv*[height<=1080]+ba/b', '--merge-output-format', 'mp4', *teil, '-o', ziel, q]).returncode == 0 and os.path.exists(ziel): return bool(lang)
    sys.exit('Download gescheitert: ' + q)


# ---------- Ton ----------
def sprechstellen(q, dauer, luecke=0.32, vor=0.07, nach=0.12):
    """Wo geredet oder gelacht wird, nur an der STIMME gemessen. Spielgeraeusche zaehlen nicht."""
    a, sr = sf.read(q); a = a.mean(1); k = int(.02 * sr); en = np.array([np.sqrt((a[i:i + k] ** 2).mean()) for i in range(0, len(a) - k, k)]); db = 20 * np.log10(en + 1e-7)
    grenze = max(np.percentile(db, 95) - 21, -46); an = np.convolve(db > grenze, np.ones(5), 'same') >= 3; teile = []
    for i in np.flatnonzero(an):
        t = i * .02
        if teile and t - teile[-1][1] <= luecke: teile[-1][1] = t + .02
        else: teile.append([t, t + .02])
    teile = [[max(0, x - vor), min(dauer, y + nach)] for x, y in teile if y - x >= .14]; o = []
    for t in teile:
        if o and t[0] <= o[-1][1]: o[-1][1] = t[1]
        else: o.append(t)
    return [[round(float(x), 2), round(float(y), 2)] for x, y in o]


def anruecken(worte, reden, stimme):
    """Die Spracherkennung laesst ein Wort manchmal lange vorher in der Stille beginnen ("Digger" zweieinhalb Sekunden zu frueh), dann steht der Untertitel im Leeren.
    Berichtigt wird das nur, wenn vor dem Wort seit mindestens 0,5 s Ruhe ist und die Stimme erst mitten in seiner Zeit einsetzt.
    Umgekehrt beginnt das letzte Wort vor einer Pause oft 0,1 bis 0,3 s zu spaet, wenn die Stimme schon fast verstummt ist. Dann rueckt es so weit vor, wie man zum Sprechen braucht.
    Und das erste Wort nach einer Pause steht oft 0,1 bis 0,4 s zu spaet: Ein "Oh" war schon vorbei, als der Untertitel kam. Es beginnt da, wo die Stimme einsetzt."""
    a, sr = sf.read(stimme); a = a.mean(1); k = int(.06 * sr); laut = lambda x, y: max((20 * np.log10(np.sqrt((a[i:i + k] ** 2).mean()) + 1e-7) for i in range(int(max(0, x) * sr), int(y * sr) - k, k)), default=-99.0)
    for i, w in enumerate(worte):
        vorher = max((y - .12 for x, y in reden if x + .07 <= w['s']), default=-9); naechst = next((x + .07 for x, _ in reden if x + .07 > w['s']), None)      # ohne die Raender aus sprechstellen()
        if naechst is None or w['s'] - vorher < .5 or naechst - w['s'] < .25 or w['e'] - naechst < .1 or i + 1 < len(worte) and worte[i + 1]['s'] < naechst: continue
        if laut(w['s'], naechst - .05) > laut(naechst - .05, naechst + .3) - 8: continue      # leise, aber doch etwas zu hoeren: die Spracherkennung wird recht haben
        w['s'] = round(naechst, 2); w['e'] = round(max(w['e'], w['s'] + .2), 2)
    n = int(.02 * sr); L = 20 * np.log10(np.sqrt((a[:len(a) // n * n].reshape(-1, n) ** 2).mean(1)) + 1e-6); ruhig = L < (np.percentile(L[L > -55], 75) if (L > -55).any() else -30) - 22
    for i, w in enumerate(worte):
        danach = worte[i + 1]['s'] if i + 1 < len(worte) else len(L) * .02; j = int(w['s'] / .02); soll = min(.45, max(.18, .055 * len(w['w'].strip('.,!?'))))
        still = next((x * .02 for x in range(max(0, j - 2), min(len(L) - 13, int(danach / .02))) if ruhig[x:x + 13].all()), None) if danach - w['s'] >= .45 else None      # ab hier 0,26 s Ruhe
        if still is None or still - w['s'] >= .6 * soll: continue
        neu = max(still - soll, w['s'] - .35, worte[i - 1]['s'] + max(.1, .0275 * len(worte[i - 1]['w'])) if i else 0); davor = ruhig[int(neu / .02):j]
        if neu < w['s'] and len(davor) and davor.mean() < .4:      # in der Zeit davor ist wirklich eine Stimme zu hoeren
            w['s'] = round(neu, 2)
            if i: worte[i - 1]['e'] = min(worte[i - 1]['e'], w['s'])
    for i, w in enumerate(worte):
        j = x = min(len(ruhig), round(w['s'] / .02))
        while x and j - x < 21 and not ruhig[x - 1]: x -= 1      # zurueck, solange die Stimme klingt
        if not 3 <= j - x <= 20 or x < 15 or not ruhig[x - 15:x].all() or i and worte[i - 1]['s'] > (x - 15) * .02: continue      # davor muessen 0,3 s Ruhe sein, sonst redet da noch jemand
        w['s'] = round(x * .02, 2)
        if i: worte[i - 1]['e'] = min(worte[i - 1]['e'], w['s'])
    return worte


def stille_beurteilen(q, klein, W, teile, felder, dauer, modus, ziel):
    """Jede Stelle ohne Stimme: passiert trotzdem etwas? Verglichen wird mit der ueblichen Bewegung im Clip. Legt stille.jpg an.
    -> [{'von','bis','bewegung','bleibt'}]. Nur ein Vorschlag, entschieden wird mit den Augen."""
    gr = [0.0] + [x for t in teile for x in t] + [dauer]; L = [(a, b) for a, b in zip(gr[::2], gr[1::2]) if b - a > .33]
    if not L: return []
    T, V = e.bewegung(klein, felder, W); rede = np.zeros(len(T), bool)
    for a, b in teile: rede |= (T >= a) & (T <= b)
    norm = float(np.median(V[rede])) if rede.sum() > 4 else float(np.median(V)); hs = 135; o, reihen = [], []; c = cv2.VideoCapture(klein); fps = c.get(5)
    anteil = sum(b - a for a, b in teile) / dauer; stumm = anteil < .35                 # kaum Sprache: der Witz steckt im BILD, dann wird nichts von selbst weggeworfen
    if stumm: print(f'ACHTUNG: nur {anteil:.0%} des Clips sind Sprache. Der Witz ist sehr wahrscheinlich zu SEHEN. Alles bleibt drin, von Hand nach stille.jpg und Chat kuerzen.')
    L2 = []
    for a, b in L:                                                              # lange Stellen in Stuecke um 2 s teilen, sonst geht ein kurzer Moment im Durchschnitt unter
        k = max(1, round((b - a) / 2)); L2 += [(a + (b - a) * j / k, a + (b - a) * (j + 1) / k) for j in range(k)]
    for a, b in L2:
        i = (T >= a) & (T <= b); w = float(np.percentile(V[i], 70)) if i.any() else 0.0; stark = w / max(norm, 1.2)
        bleibt = stumm or (b - a > .5 and stark > (1.25 if modus == 'gameplay' else .85) and w > 2.5); o.append({'von': round(a, 2), 'bis': round(b, 2), 'bewegung': round(stark, 2), 'bleibt': bool(bleibt)})
        if b - a < .5: continue
        r = []
        for t in np.linspace(a + .05, b - .05, 5):
            c.set(cv2.CAP_PROP_POS_FRAMES, int(round(t * fps))); ok, f = c.read(); f = cv2.resize(f, (240, hs), interpolation=cv2.INTER_AREA) if ok else np.zeros((hs, 240, 3), np.uint8); cv2.putText(f, f'{t:.1f}', (5, 18), 0, .55, (0, 255, 255), 2); r.append(f)
        kopf = np.zeros((28, 1200, 3), np.uint8); cv2.putText(kopf, f"{a:.2f} bis {b:.2f} s | Bewegung {stark:.1f}x | Vorschlag: {'BLEIBT, Witz im Bild?' if stumm else 'BLEIBT, da passiert etwas' if bleibt else 'geht raus'}", (6, 20), 0, .58, (120, 255, 120) if bleibt else (170, 170, 255), 2); reihen.append(np.vstack([kopf, np.hstack(r)]))
    if len(reihen) > 6:
        if len(reihen) % 2: reihen.append(np.zeros_like(reihen[0]))
        k = len(reihen) // 2; luft = np.zeros((reihen[0].shape[0], 20, 3), np.uint8); reihen = [np.hstack([reihen[i], luft, reihen[i + k]]) for i in range(k)]      # links die erste Haelfte, rechts die zweite
    if reihen: basis.bild(ziel, np.vstack(reihen), 84)
    return o


def zusammenlegen(teile, stille):
    """Sprechstellen plus die stillen Stellen, in denen etwas passiert."""
    a = sorted([list(t) for t in teile] + [[s['von'], s['bis']] for s in stille if s['bleibt']]); o = []
    for t in a:
        if o and t[0] <= o[-1][1] + .02: o[-1][1] = max(o[-1][1], t[1])
        else: o.append(t)
    return o


# ---------- Text ----------
def untertitel(worte):
    """Kurze Haeppchen: 1 bis 3 Woerter, hoechstens 13 Zeichen, Satzende und Sprecherwechsel trennen."""
    o = []
    for w in worte:
        t = re.sub(r'[.,;:"„“]', '', w['w']); v = o[-1] if o else None
        if not t: continue
        if v and not v['ende'] and v.get('wer') == w.get('wer') and len(v['text'] + ' ' + t) <= 13 and w['s'] - v['bis'] < .18 and v['n'] < 3: v['text'] += ' ' + t.upper(); v['bis'] = w['e']; v['n'] += 1
        else: o.append({'von': w['s'], 'bis': w['e'], 'text': t.upper(), 'wer': w.get('wer'), 'n': 1, 'ende': False})
        o[-1]['ende'] = bool(re.search(r'[.!?,]$', w['w']))
    return [{'von': v['von'], 'bis': round(min(max(v['bis'], v['von'] + .2), v['von'] + 1.2), 2), 'text': v['text'], **({'wer': v['wer']} if v.get('wer') else {})} for v in o]


def schluesse(reden, dauer, geholt=False, stimme=None):
    """Stellen, an denen das Video enden darf: in einer Pause von mindestens 0,35 s, sobald die Stimme verklungen ist. Gemessen wie in pruefen.py, sonst nennt die eine, was die andere beanstandet."""
    L = [(b, n) for (_, b), n in zip(reden, [a for a, _ in reden[1:]] + [dauer]) if n - b >= .35]; ende = reden and dauer - reden[-1][1] < .3; ruhig = lambda t: True
    if stimme and reden:
        a, sr = sf.read(stimme); a = a.mean(1); k = int(.02 * sr); db = 20 * np.log10(np.array([np.sqrt((a[i:i + k] ** 2).mean()) for i in range(0, len(a) - k, k)]) + 1e-7)
        grenze = np.percentile(np.concatenate([db[int(x / .02):int(y / .02)] for x, y in reden]), 90) - 21; ruhig = lambda t: db[max(0, int(t / .02) - 9):max(1, int(t / .02))].max() <= grenze
    O = [next((t for t in np.arange(b + min(.3, (n - b) * .6), n - .02, .02) if ruhig(t)), None) for b, n in L]
    return 'Moegliche Schluesse, an der Stimme gemessen, nur hier aufhoeren (in Klammern die Ruhe danach. Wortenden stehen oft etwas zu spaet, das hier zaehlt): ' + (', '.join(f'{t:.2f} ({n - t:.1f})' for t, (_, n) in zip(O, L) if t) or 'keiner') + ('' if not ende else '  | Am Ende wird noch geredet, wie immer im Stream: an einer dieser Stellen aufhoeren' if geholt else '  | ACHTUNG: Am Ende des Clips wird noch geredet. Sind Pointe und Reaktion schon drin, an einer dieser Stellen aufhoeren. Bricht der Clip mitten darin ab, mit --danach 15 mehr aus dem Stream holen')


def mitschrift(worte):
    """Saetze mit Anfang und Ende, bei Calls mit Sprecher (Fragezeichen am Namen = unsicher, wer es war)."""
    o, z = [], None
    for w in worte:
        if z is None or z['wer'] != w.get('wer') or w['s'] - z['bis'] > .7 or z['satz']: z = {'von': w['s'], 'wer': w.get('wer'), 'w': [], 'wackelt': False}; o.append(z)
        z['w'].append(w['w']); z['bis'] = w['e']; z['satz'] = bool(re.search(r'[.!?]$', w['w'])); z['wackelt'] |= w.get('sicher', 1) < .25
    return [f"  {z['von']:6.2f} bis {z['bis']:6.2f}  " + (f"{z['wer']}{'?' if z['wackelt'] else ''}: " if z['wer'] else '') + ' '.join(z['w']) for z in o]


def abweichungen(fass, worte):
    """Nur die Stellen, an denen die Spracherkennung beim zweiten Hinhoeren etwas anderes verstanden hat. Genau die muss man pruefen."""
    kern = lambda x: re.sub(r'\W', '', x.lower()); o, da = [], set()
    for x in fass:
        if x['gewaehlt']: continue
        bis = min([y['ab'] for y in fass if y['ab'] > x['ab']] or [1e9]); G = [w for w in worte if x['ab'] - .05 <= w['s'] < bis - .05]; A = x['text'].split()
        for art, i1, i2, j1, j2 in difflib.SequenceMatcher(None, [kern(w['w']) for w in G], [kern(a) for a in A], autojunk=False).get_opcodes():
            a, b = ' '.join(w['w'] for w in G[i1:i2]), ' '.join(A[j1:j2])
            if art == 'equal' or kern(a) == kern(b) or (i1, b) in da: continue
            da.add((i1, b)); t = G[min(i1, len(G) - 1)]['s'] if G else x['ab']; o.append((t, f'  {t:6.2f}  "{a or "(nichts)"}" oder "{b or "(nichts)"}"'))
    return [z for _, z in sorted(o)][:30]


def fangen(f, *a):
    """Ruft f auf. -> (Ergebnis, gedruckte Zeilen), damit jede Meldung in kontext.txt am richtigen Platz steht."""
    s = io.StringIO()
    with contextlib.redirect_stdout(s): r = f(*a)
    return r, [z for z in s.getvalue().splitlines() if z.strip()]


# ---------- Regie fuer Calls ----------
def regie(worte, D, teile, dauer, mindest=1.4):
    """Entwurf: oben der, der redet, unten der, mit dem er redet. In Pausen die zwei mit der staerksten Reaktion, alle 1,6 s andere."""
    bl = []
    for w in worte:
        if bl and (bl[-1]['wer'] == w['wer'] or w['s'] - bl[-1]['von'] < mindest * .5): bl[-1]['bis'] = w['e']
        else: bl.append({'von': w['s'], 'bis': w['e'], 'wer': w['wer']})
    st = []
    for i, b in enumerate(bl):
        a = next((x['wer'] for x in bl[:i][::-1] if x['wer'] != b['wer']), None) or next((x['wer'] for x in bl[i + 1:] if x['wer'] != b['wer']), None) or next(k for k in D if k != b['wer']); st.append([b['von'], b['bis'], b['wer'], a])
    def stark(a, b): r = {k: float(np.mean([v for t, v in zip(d['t'], d['bewegung']) if a <= t <= b] or [0]) / (np.median(d['bewegung']) + .8)) for k, d in D.items()}; return sorted(r, key=lambda k: -r[k])
    o, t = [], 0.0
    for a, b, x, y in st + [[dauer, dauer, None, None]]:
        while a - t > 1.2:                                                        # niemand redet: Reaktionen zeigen
            n = min(a, t + 1.6) if a - t > 2.6 else a; r = [k for k in stark(t, n) if not o or k not in (o[-1]['oben'], o[-1]['unten'])] or stark(t, n); r += [k for k in D if k not in r]; o.append({'von': round(t, 2), 'bis': round(n, 2), 'modus': 'call', 'naht': 960, 'oben': r[0], 'unten': r[1]}); t = n
        if x is None: break
        if o and (o[-1]['oben'], o[-1]['unten']) == (x, y): o[-1]['bis'] = round(b, 2)
        else:
            if o: o[-1]['bis'] = round(a, 2)
            o.append({'von': round(a if o else 0.0, 2), 'bis': round(b, 2), 'modus': 'call', 'naht': 960, 'oben': x, 'unten': y})
        t = b
    for a, b in zip(o, o[1:]): a['bis'] = b['von']
    o[-1]['bis'] = round(dauer, 3); return o


# ---------- Boegen zum Ansehen ----------
def boegen(klein, z, szenen, ges, koepfe, sperren, W, worte):
    """uebersicht.jpg: jede Sekunde ein Bild. mund.jpg: das Gesicht alle 0,25 s, aber nur, solange jemand redet. Beide breit statt hoch, sonst erkennt man beim Ansehen nichts mehr."""
    c = cv2.VideoCapture(klein); n, u, m = 0, [], []; k = c.get(3) / W; sp = int(np.clip(round((c.get(7) / 10 * 1.5 * c.get(4) / c.get(3)) ** .5), 4, 9)); bb = 1920 // sp
    while c.grab():
        n += 1
        if (n - 1) % 10: continue
        _, f = c.retrieve(); t = (n - 1) / 10; sz = next((s for s in szenen if t < s['bis']), szenen[-1])
        for r, fa in [(sz.get('cam'), (0, 0, 255)), (sz.get('spiel'), (0, 255, 255))] + [(s, (255, 90, 0)) for s in sperren]:
            if r: x, y, b, h = [int(v * k) for v in r]; cv2.rectangle(f, (x, y), (x + b, y + h), fa, 2)
        f = cv2.resize(f, (bb, int(bb * f.shape[0] / f.shape[1])), interpolation=cv2.INTER_AREA); cv2.putText(f, f'{t:.0f} {sz["modus"]}', (5, 20), 0, .55, (0, 255, 255), 2); u.append(f)
    if koepfe and isinstance(ges, list) and ges:
        g = np.array(ges)
        for t in np.arange(0, koepfe[-1][0] + .01, .25):
            L = [x for x in koepfe if abs(x[0] - t) < .13]
            if not L or worte and not any(w['s'] - .12 <= t <= w['e'] + .12 for w in worte): continue
            i = int(np.abs(g[:, 0] - t).argmin()); s = min(L, key=lambda x: abs(x[1] - g[i, 1]) + abs(x[2] - g[i, 2]))[4].copy(); cv2.putText(s, f'{t:.2f}', (3, 13), 0, .45, (0, 255, 255), 1); m.append(s)
    for L, sp, name in ((u, sp, 'uebersicht'), (m, 16, 'mund')):
        if not L: continue
        while len(L) % sp: L.append(np.zeros_like(L[0]))
        basis.bild(os.path.join(z, name + '.jpg'), np.vstack([np.hstack(L[i:i + sp]) for i in range(0, len(L), sp)]), 84)


def rasterbild(q, ziel, szenen, W, HQ):
    """Je Szene ein grosses Bild mit Linien alle 100 Pixel, beschriftet in Pixeln des Originals. Zum Ablesen von cam, spiel und sperren."""
    c = cv2.VideoCapture(q); fps = c.get(5); o = []
    for sz in szenen[:2]:
        c.set(cv2.CAP_PROP_POS_FRAMES, int((sz['von'] + sz['bis']) / 2 * fps)); ok, f = c.read()
        if not ok: continue
        o.append(gitter(f, W, HQ))
    if o: basis.bild(ziel, np.vstack(o), 84)


def gitter(f, W, HQ):
    k = 1280 / W; f = cv2.resize(f, (1280, int(HQ * k)), interpolation=cv2.INTER_AREA); n = f.copy()
    for v in range(100, W, 100): cv2.line(n, (int(v * k), 0), (int(v * k), n.shape[0]), (255, 255, 0), 1)
    for v in range(100, HQ, 100): cv2.line(n, (0, int(v * k)), (1280, int(v * k)), (255, 255, 0), 1)
    f = cv2.addWeighted(f, .6, n, .4, 0)
    for v in range(100, W, 100): zahl(f, str(v), int(v * k) + 3, 14)
    for v in range(100, HQ, 100): zahl(f, str(v), 3, int(v * k) - 4)
    return f


def zahl(f, s, x, y): cv2.putText(f, s, (x, y), 0, .45, (0, 0, 0), 3, cv2.LINE_AA); cv2.putText(f, s, (x, y), 0, .45, (0, 255, 255), 1, cv2.LINE_AA)


def personenbogen(q, z, cams, D, dauer):
    """Jede Person eine Zeile, jede Spalte rund eine Sekunde. Gruen = spricht laut Rahmen."""
    ts = np.arange(.2, dauer - .1, max(1.0, dauer / 22)); c = cv2.VideoCapture(q); fps = c.get(5); R = {k: [] for k in cams}
    for t in ts:
        c.set(cv2.CAP_PROP_POS_FRAMES, int(t * fps)); ok, f = c.read()
        for k, (x, y, b, h) in cams.items():
            s = f[y:y + h, x:x + b]; w = min(200, int(112 * b / h)); s = cv2.resize(s, (w, 112), interpolation=cv2.INTER_AREA); s = cv2.copyMakeBorder(s, 0, 0, (200 - w) // 2, 200 - w - (200 - w) // 2, cv2.BORDER_CONSTANT); d = D[k]; i = int(np.abs(np.array(d['t']) - t).argmin())
            if d['rahmen'][i] > .6: cv2.rectangle(s, (2, 2), (197, 109), (60, 230, 60), 4)
            cv2.putText(s, f'{t:.1f}' if R[k] else k, (6, 18), 0, .5, (0, 255, 255), 1); R[k].append(s)
    basis.bild(os.path.join(z, 'personen.jpg'), np.vstack([np.hstack(v) for v in R.values()]), 84)


# ---------- Ablauf ----------
def main():
    a = sys.argv[1:]; opt = {}; t0 = time.time(); N = []                          # N: Notizen zum Aufbau, landen in kontext.txt
    for k in ('--von', '--bis', '--sprache', '--cam', '--modus', '--wechsel', '--namen', '--sperre', '--davor', '--danach'):
        if k in a: i = a.index(k); opt[k] = a[i + 1]; del a[i:i + 2]
    if len(a) != 2: sys.exit(__doc__)
    name, link = re.sub(r'[^\w.-]+', '-', a[0]).strip('-.') or 'clip', a[1]; ordner = f'{basis.PROD}/{name}'; arb = f'{ordner}/arbeit'; orig = f'{arb}/quelle.mp4'
    if not os.path.exists(orig): zulaessig(link, opt.get('--von'), opt.get('--bis'))
    os.makedirs(arb, exist_ok=True)
    fertig = f'{arb}/quelle.bereich'                                             # merkt sich, dass der Bereich schon beim Laden zugeschnitten wurde
    if not os.path.exists(orig) and holen(link, orig, opt.get('--von'), opt.get('--bis')): open(fertig, 'w').write(f"{opt.get('--von', 0)} {opt.get('--bis', '')}")
    vod, stelle = re.search(r'twitch\.tv/videos/(\d+)', link), open(fertig).read().split() if os.path.exists(fertig) else []
    wo, dv, dn = None, float(opt.get('--davor', 0)), float(opt.get('--danach', 0)); merk = f'{arb}/stream.json'                              # genaue Stelle im Stream
    if os.path.exists(merk):
        wo = json.load(open(merk))
        if (dv or dn) and ('davor' not in wo or [wo.get('mehr_davor', dv), wo.get('mehr_danach', dn)] != [dv, dn]): sys.exit(f'{name} ist schon geladen, --davor und --danach wirken nur beim ersten Mal. Denselben Befehl mit einem neuen Namen geben, zum Beispiel {name}-lang')
    elif re.search(r'/clip/|clips\.twitch', link) and not {'--von', '--bis'} & set(opt):
        try: wo = stream.ort(link, orig)
        except Exception as x: print('Stelle im Stream nicht gefunden:', x)
        if wo and (dv or dn):
            v = stream.verlaengert(wo, dv, dn, f'{arb}/lang.mp4'); s, g = stream.lage(orig, f'{arb}/lang.mp4') if v is not None else (0, 0)
            if g < .5: N.append('ACHTUNG: Mehr aus dem Stream zu holen hat nicht geklappt' + (', der Ton ist dort ein anderer (oft stumm geschaltet, wenn Musik lief)' if v is not None else '') + '. Es bleibt beim Clip'); os.path.exists(f'{arb}/lang.mp4') and os.remove(f'{arb}/lang.mp4')
            else: wo.update(mehr_davor=dv, mehr_danach=dn, davor=round(s, 2)); os.replace(orig, f'{arb}/clip.mp4'); os.replace(f'{arb}/lang.mp4', orig); N.append(f"Aus dem Stream geholt: der eigentliche Clip liegt bei {wo['davor']:.1f} bis {wo['davor'] + wo['dauer']:.1f} s")
        elif dv or dn: N.append('ACHTUNG: Verlaengern geht nicht, die Aufzeichnung ist nicht mehr da')
        if wo: json.dump(wo, open(merk, 'w'))
    if os.path.exists(fertig): opt.pop('--von', 0), opt.pop('--bis', 0)
    try: kon = kontext.strom(vod[1], sek(stelle[0]), sek(stelle[1])) if vod and len(stelle) == 2 else kontext.kontext(link, (wo or {}).get('start'), (wo or {}).get('davor', 0), e.probe(orig)[3] if (wo or {}).get('davor') is not None else None) if link.startswith('http') else {'hinweis': 'lokale Datei, kein Titel und kein Chat'}
    except Exception as x: kon = {'hinweis': f'Titel und Chat nicht erreichbar ({x})'}
    W, HQ, fps, _ = e.probe(orig); ziel_fps = 60 if fps > 45 else 30; q = f'{arb}/quelle_cfr.mp4'; zeit = (['-ss', opt['--von']] if '--von' in opt else []) + (['-to', opt['--bis']] if '--bis' in opt else [])
    klein, zehn, stand = f'{arb}/klein.mp4', f'{arb}/zehn.mp4', f'{arb}/quelle_cfr.stand'; uhr = lambda x: print(f'  [{time.time() - t0:.0f} s] {x}', flush=True); neu = json.dumps([os.path.getsize(orig), zeit, ziel_fps])
    if not (all(map(os.path.exists, (q, klein, zehn, stand))) and open(stand).read() == neu):      # beim zweiten Anlauf nicht noch einmal umrechnen
        ruhig = {'check': True, 'creationflags': getattr(subprocess, 'BELOW_NORMAL_PRIORITY_CLASS', 0)}; kerne = str(max(2, 2 * int(basis.E['kerne'])))
        subprocess.run(['ffmpeg', '-v', 'error', '-y', *zeit, '-i', orig, '-filter_complex', f'[0:v]fps={ziel_fps},split[a][b];[b]framestep={ziel_fps // 10},split[d][e];[e]scale=640:-2:flags=area[c]',      # drei Fassungen in einem Durchgang: alle Bilder zum Schneiden, zehn je Sekunde zum Erkennen (gross) und zum Durchsehen (klein)
                        '-map', '[a]', '-map', '0:a?', '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '12', '-g', '30', '-bf', '0', '-pix_fmt', 'yuv420p', '-threads', kerne,
                        '-af', 'aresample=async=1:first_pts=0', '-ar', '48000', '-c:a', 'pcm_s16le', q.replace('.mp4', '.mov'),
                        '-map', '[c]', '-an', '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '16', '-g', '10', '-bf', '0', '-pix_fmt', 'yuv420p', '-threads', '1', klein,
                        '-map', '[d]', '-an', '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '14', '-g', '5', '-bf', '0', '-pix_fmt', 'yuv420p', '-threads', '2', zehn], **ruhig); os.replace(q.replace('.mp4', '.mov'), q); open(stand, 'w').write(neu)
    uhr('geladen und umgerechnet')
    W, HQ, fps, dauer = e.probe(q); wdat = f'{arb}/quelle_cfr.stimme.worte.json'
    luft = basis.speicher()[1]
    if luft and not os.path.exists(wdat) and luft < basis.speicher_noetig(): print(f'  ACHTUNG: nur {luft:.1f} GB Arbeitsspeicher frei, die Spracherkennung braucht rund {basis.speicher_noetig():g} GB. Browser und Spiele schliessen, sonst dauert es sehr lange', flush=True)
    hoeren = None if os.path.exists(wdat) else subprocess.Popen([basis.E['python_ton'], f'{HIER}/hoeren.py', opt.get('--sprache') or basis.E['sprache'], '--trennen', q], stdout=open(f'{arb}/hoeren.txt', 'w'), stderr=open(f'{arb}/hoeren.log', 'w'), env={**os.environ, 'PYTHONIOENCODING': 'utf-8'})
    f = e.stichproben(zehn, W, HQ, 0, dauer); suche = lambda g: [v for v in e.einblendungen(g) if not (v['art'] == 'untertitel' and 'mehr_danach' in (wo or {}))]; ein = suche(f);      # Untertitel brennt Twitch nur in Clips, nie in den Stream
    sperren = [v['rect'] for v in ein] + [[int(x) for x in s.split(',')] for s in opt.get('--sperre', '').split(';') if s]
    N += [f"Einblendung gefunden: {v['art']} {v['rect']}, wird ausgespart" for v in ein]
    uhr('Einblendungen'); ka = e.raster(f) if opt.get('--modus') in (None, 'call') and not '--cam' in opt else []; cams, D, szenen, alle, st, koepfe = {}, {}, [], [], [], []
    if ka:                                                                        # ---- Call mit mehreren Personen
        namen = opt.get('--namen', '').split(',') if '--namen' in opt else [f'person{i + 1}' for i in range(len(ka))]
        if len(namen) != len(ka): sys.exit(f'{len(ka)} Kacheln gefunden (Leserichtung), aber {len(namen)} Namen: {ka}')
        roh = {n: e.innenbild(f, r) for n, r in zip(namen, ka)}; D = e.beobachten(zehn, dict(zip(namen, ka)), roh); alle = {k: e.treu(d['gesicht']) for k, d in D.items()}
        for k, r in roh.items():
            g = np.median(np.array(alle[k])[:, 1:4], 0) if alle[k] else None; schild = e.namensschild(f, dict(zip(namen, ka))[k]); r2, art = e.freischneiden(r, sperren, g)
            if schild:                                                            # Namensschild: lieber unten einen Streifen weg als die halbe Kachel
                hu = schild[1] - r2[1]
                if g is None or g[1] + g[2] * .6 < schild[1]: r2 = [r2[0], r2[1], r2[2], int(min(r2[3], hu))]
                else: r2, a2 = e.freischneiden(r2, [schild], g); art += a2
            ch = min(r2[3], r2[2] / (B / 960)); z = float(np.clip(.34 * ch / g[2], 1.0, 1.5)) if g is not None else 1.0
            cams[k] = {'rect': r2, 'zoom': round(z, 2)}; N.append(f"Person {k}: {r2}, Zoom {z:.2f}, Gesicht {g[2] if g is not None else 0:.0f} px" + (f' | Einblendung {art[0]}' if art else ''))
    else:                                                                         # ---- eine Cam, mit oder ohne Spiel, auch mit Umschalten
        st = [float(x) for x in opt['--wechsel'].split(',')] if '--wechsel' in opt else e.wechsel(q, W, HQ, dauer, klein); gr = [0.0, *st, round(dauer, 3)]
        for von, bis in zip(gr, gr[1:]):
            fs = e.stichproben(zehn, W, HQ, von, bis) if st else f; sp = [v['rect'] for v in suche(fs)] + sperren[len(ein):] if st else sperren
            modus, cam, region, grund = e.aufbau(fs, W, HQ, [int(v) for v in opt['--cam'].split(',')] if '--cam' in opt else None, opt.get('--modus')); naht = 1000 if modus == 'fullcam' else 780
            ges = e.treu(e.gesichter(zehn, cam, .1, von, bis, koepfe)) if cam else []; gm = np.median(np.array(ges)[:, 1:4], 0) if ges else None; gh = float(gm[2]) if ges else 0; zoom, art = 1.0, []
            if cam and modus == 'fullcam' and sp: cam, art = e.freischneiden(cam, sp, gm, .45)
            spiel = e.spielausschnitt(region, cam, W, HQ, H - naht, sp) if modus != 'fullcam' and region else None
            if gh: ch = min(cam[3], cam[2] / (B / naht)); zoom = round(float(np.clip((.40 if modus == 'fullcam' else .36) * ch / gh, 1.0, 2.2 if modus == 'fullcam' else 1.35)), 2)
            szenen.append({'von': von, 'bis': bis, 'modus': modus, 'naht': naht, 'cam': cam, 'cam_zoom': zoom, 'spiel': spiel}); alle += ges
            N.append(f'Szene {von:.2f} bis {bis:.2f} s: {modus} | {grund} | Cam {cam}, Zoom {zoom}, Gesicht {gh:.0f} px | Spiel {spiel}' + (f' | Einblendung {art}' if art else '')); uhr(f'Szene ab {von:.1f} s: {modus}')
    json.dump(alle, open(f'{arb}/gesicht.json', 'w')); uhr('Bild erkannt')
    if hoeren and hoeren.poll() is None: print('  Jetzt fehlt nur noch die Spracherkennung. Sie laedt je nach Festplatte 1 bis 5 Minuten', flush=True)
    gesagt = ''
    while hoeren and hoeren.poll() is None:                # wartet sie auf die Grafikkarte, soll man das sehen, sonst sieht es aus wie haengen geblieben
        z = ([''] + [x.strip() for x in open(f'{arb}/hoeren.txt', encoding='utf-8', errors='replace') if 'Grafikkarte' in x])[-1]
        if z != gesagt and (gesagt or 'Warte' in z): print('  ' + z, flush=True); gesagt = z
        time.sleep(.5)
    if hoeren and hoeren.returncode:
        z = [x.strip() for x in open(f'{arb}/hoeren.log', encoding='utf-8', errors='replace') if x.strip()]; sys.exit('Die Spracherkennung ist gescheitert, ohne sie geht es nicht weiter. Letzte Meldung:\n  ' + (z[-1] if z else 'keine') + '\nAbhilfe steht in EINRICHTUNG.md unter Fehlermeldungen. Danach denselben Befehl noch einmal: Clip und Umrechnung bleiben liegen')
    uhr('Worte gehoert'); worte = json.load(open(wdat, encoding='utf-8')) if os.path.exists(wdat) else []; reden = sprechstellen(f'{arb}/quelle_cfr.stimme.wav', dauer); anruecken(worte, reden, f'{arb}/quelle_cfr.stimme.wav')
    if worte: json.dump(worte, open(wdat, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    if ka:
        e.sprecher(D, worte)
        felder = [c['rect'] for c in cams.values()]; modus = 'call'; anz = {k: sum(len(w['w']) for w in worte if w['wer'] == k) for k in cams}
        for k, fa in zip(sorted(anz, key=lambda k: -anz[k]), FARBFOLGE): cams[k]['farbe'] = fa
        personenbogen(zehn, arb, {k: c['rect'] for k, c in cams.items()}, D, dauer)
    else: modus = szenen[0]['modus'] if len(szenen) == 1 else 'fullcam' if any(s['modus'] == 'fullcam' for s in szenen) else 'gameplay'; felder = [s['cam'] for s in szenen[:1] if s['cam']] if modus == 'gameplay' else [[0, 0, W, HQ]]
    stille, zs = fangen(stille_beurteilen, q, klein, W, reden, felder or [[0, 0, W, HQ]], dauer, modus, f'{arb}/stille.jpg'); teile = zusammenlegen(reden, stille)
    if ka: szenen = regie(worte, D, teile, dauer) if worte else [{'von': 0.0, 'bis': dauer, 'modus': 'call', 'naht': 960, 'oben': list(cams)[0], 'unten': list(cams)[1]}]
    boegen(klein, arb, szenen, alle, koepfe, sperren, W, worte); rasterbild(zehn, f'{arb}/raster.jpg', szenen, W, HQ); uhr('Boegen'); mus, zm = fangen(musik.fuer, name, arb); leiser, zl = fangen(musik.spielton, arb, reden, dauer, bool(mus))
    d = {'name': name, 'link': link, 'kontext': {k: v for k, v in kon.items() if k not in ('chat', 'tempo')}, 'witz': '', **({'cams': cams} if cams else {}), 'szenen': szenen, 'gesicht_datei': 'arbeit/gesicht.json' if alle else None, 'teile': teile, 'stille': stille, 'sperren': sperren, 'worte': untertitel(worte),
         'blitze': [{'t': t, 'art': 'weiss'} for t in st], 'zoom': [], 'grau': [], 'unten': [], 'kleber': [], 'chat': [], 'spielfahrt': [], 'sfx': [], 'stumm': [], 'musik': mus, 'spielton': leiser, 'lufs': -12}
    z = f'{ordner}/schnitt.json'
    if os.path.exists(z): z = f'{ordner}/schnitt.entwurf.json'; N.append('schnitt.json gab es schon und bleibt, der neue Entwurf heisst schnitt.entwurf.json')
    basis.speichern(z, d); fd = f'{arb}/quelle_cfr.stimme.fassungen.json'; fass = json.load(open(fd, encoding='utf-8')) if os.path.exists(fd) else []; anders = abweichungen(fass, worte)
    raet = fass and min(x['sicher'] - 2 * x['luecke'] for x in fass if x['gewaehlt']) < -2.6; eigen = [f'  {k} = {v}' for k, v in stil.EIGEN.items() if k in stil.FELDER] + [f'  Regel {i + 1}: {r}' for i, r in enumerate(stil.S['regeln'])]
    if mus and mus.get('track'): zm.append(f"{mus['track']}, Teil {mus['teil']}, ab {mus['von']} s ({mus['grund']}). Passt sie nicht zum Ton des Clips: python musik.py waehlen {name} --stimmung ...")
    elif not zm: zm = ['keine' if not basis.E['musik'] else 'keine Datei da, das Video wird ohne gebaut (python musik.py liste zeigt, was fehlt)' if not any(musik.datei(n, x) for n, x in musik.katalog().items()) else 'fest eingestellt: ' + str(mus)]
    _, uhrzeit = fangen(kontext.abgleich, kon, worte); SFX = {k: v for k, v in json.load(open(f'{HIER}/sfx.json', encoding='utf-8')).items() if k[0] != '_'}; weg = [k for k in SFX if not basis.sound(k, SFX[k])[0]]
    B_ = [('EIGENER STIL DES NUTZERS, geht vor allem anderen', eigen), ('CLIP', kontext.kurz(kon, worte)[:1] + [f'Laenge {dauer:.1f} s, alle Zeiten hier sind Sekunden in diesem Clip']), ('AUFBAU, so erkannt (uebersicht.jpg ansehen)', N),
          ('GESPROCHEN', (['ACHTUNG: Die Spracherkennung raet. Fassungen vergleichen, jeden Untertitel einzeln pruefen'] if raet else []) + (mitschrift(worte) or ['  niemand'])), ('UNSICHERE STELLEN: beim zweiten Hinhoeren anders verstanden, mit Titel, Chat und Bild klaeren oder wortprobe.py fragen', anders),
          ('OHNE WORTE (stille.jpg ansehen)', zs + [f"  {s['von']:6.2f} bis {s['bis']:6.2f}  Bewegung {s['bewegung']:.1f}x  Vorschlag: {'BLEIBT' if s['bleibt'] else 'raus'}" for s in stille]),
          ('ENTWURF', [f'behaelt {sum(b - a for a, b in teile):.1f} von {dauer:.1f} s, teile = {teile}', schluesse(reden, dauer, bool((wo or {}).get('mehr_danach')), f'{arb}/quelle_cfr.stimme.wav')]), ('CHAT', kontext.kurz(kon, worte)[1:] + uhrzeit), ('SPIELTON', zl), ('MUSIK', zm),
          ('SOUNDS', [f"Diese Dateien fehlen noch: {', '.join(weg)}.", 'Trotzdem den passenden in den Plan schreiben: Blitze nehmen so lange den Standardsound ihrer Farbe, alles andere bleibt still. Links in 02_Material/sfx/LIES MICH.txt'] if weg else [])]
    with open(f'{arb}/kontext.txt', 'w', encoding='utf-8') as k: k.write('\n\n'.join(f'== {t} ==\n' + '\n'.join(L) for t, L in B_ if L) + '\n')
    if kon.get('chat'): open(f'{arb}/chat.txt', 'w', encoding='utf-8').write('\n'.join(f'{int(s):5d}  {n}: {t}' for s, n, t in kon['chat']) + '\n')
    print('\n'.join(x for x in N + zs if 'ACHTUNG' in x or 'gab es schon' in x)); print(f"Fertig in {time.time() - t0:.0f} s. Alles liegt in {ordner}/\n  lesen:    arbeit/kontext.txt\n  ansehen:  arbeit/uebersicht.jpg, {'arbeit/stille.jpg, ' if os.path.exists(f'{arb}/stille.jpg') else ''}arbeit/{'personen.jpg' if ka else 'mund.jpg'}\n  aendern:  {os.path.basename(z)}")

if __name__ == '__main__':
    main()
