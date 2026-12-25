"""Der eigene Stil des Nutzers: Schrift, Farben, Blitze, Lautstaerken und Regeln in Worten. Alles in EINER Datei, die ein Update nie anfasst.

  python stil.py                                zeigt, was gerade gilt (geaendertes mit *), und die eigenen Regeln. VOR JEDEM EDIT LESEN
  python stil.py schrift "Luckiest Guy"         neue Schrift: Name (auf dem Rechner oder bei Google Fonts) oder eine .ttf/.otf-Datei
  python stil.py setzen farbe=#ffd400 sounds_db=-3 blitze_auf_30s=1
  python stil.py regel "Nie den Vine Boom benutzen"          Regel in Worten merken, fuer alles, wofuer es kein Feld gibt
  python stil.py zurueck farbe                  ein Feld zuruecksetzen   |   zurueck regel 1   |   zurueck alles
  python stil.py bild                           Musterbild mein-stil.jpg: Untertitel und Blitze, wie sie jetzt aussehen

Die Datei heisst mein-stil.json und liegt direkt im Arbeitsordner. Sagt der Nutzer "merk dir das", "ab jetzt immer" oder "nie wieder",
gehoert es HIER hinein und nicht in die Dateien des Skills: Die werden beim naechsten Update ersetzt.
"""
import json, os, re, shutil, sys, urllib.parse, urllib.request
import basis      # als Erstes: nimmt das richtige Python, findet ffmpeg, stellt Umlaute ein
from PIL import Image, ImageFont

DATEI = f'{basis.WURZEL}/mein-stil.json'
FELDER = {                                                                      # Feld: (Standard, was es bewirkt)
    'schrift': ('', 'Schriftdatei der Untertitel, leer = Impact'),
    'schrift_schnitt': ('', 'nur bei Schriften mit mehreren Staerken in einer Datei: Bold, ExtraBold, Black'),
    'schriftgroesse': (132, 'Groesse der Untertitel in Pixeln (Bild ist 1080 breit)'),
    'kontur': (0.105, 'Dicke der Kontur als Anteil der Schriftgroesse, 0 = ohne'),
    'kontur_farbe': ('#000000', 'Farbe der Kontur'),
    'gross': (True, 'alles in Grossbuchstaben'),
    'farbe': ('weiss', 'Farbe der Untertitel: weiss, gelb, tuerkis, rot, gruen, orange, rosa oder #rrggbb'),
    'farben': ({}, 'andere Toene fuer diese Namen, zum Beispiel {"gelb": "#ffcc00"}'),
    'blitz_rot': ('#d61a22', 'Farbe des roten Blitzes'),
    'blitz_gruen': ('#1ecd32', 'Farbe des gruenen Blitzes'),
    'blitz_staerke': (1.0, 'Staerke der Blitze, 0.5 = halb so kraeftig'),
    'blitze_auf_30s': (3, 'so viele farbige Blitze hoechstens auf 30 Sekunden'),
    'zoom': (1.0, 'Staerke der langsamen Zooms, 0 = keine'),
    'intro': (True, 'Zoom-Knall auf dem ersten Bild'),
    'sound_rot': ('vineboom', 'Sound beim roten Blitz, wenn in schnitt.json keiner steht'),
    'sound_gruen': ('wink', 'Sound beim gruenen Blitz, wenn in schnitt.json keiner steht'),
    'sounds_db': (0, 'alle Soundeffekte lauter oder leiser, -3 = hoerbar leiser'),
    'sounds_nie': ([], 'diese Soundeffekte nie benutzen, Namen aus sfx.json'),
    'musik_abstand': (25, 'so weit liegt die Hintergrundmusik unter der Stimme, 28 = leiser, 22 = lauter'),
    'musik_nur': ([], 'nur diese Hintergrundsounds im Wechsel, Namen aus python musik.py liste'),
    'musik_nie': ([], 'diese Hintergrundsounds nie'),
}
FARBEN = {'weiss': (255, 255, 255), 'gelb': (255, 232, 20), 'tuerkis': (20, 232, 240), 'rot': (255, 28, 28), 'gruen': (60, 235, 70), 'orange': (255, 158, 40), 'rosa': (255, 130, 200)}
EIGEN = json.load(open(DATEI, encoding='utf-8')) if os.path.exists(DATEI) else {}
S = {**{k: v[0] for k, v in FELDER.items()}, 'regeln': [], **{k: v for k, v in EIGEN.items() if k in FELDER or k == 'regeln'}}


def farbton(x):
    """Farbname oder #rrggbb -> (r, g, b)"""
    x = S['farben'].get(x, x)
    if x in FARBEN: return FARBEN[x]
    if re.fullmatch(r'#[0-9a-fA-F]{6}', str(x)): return tuple(int(x[i:i + 2], 16) for i in (1, 3, 5))
    sys.exit(f"Farbe '{x}' gibt es nicht. Moeglich: {', '.join(FARBEN)} oder #rrggbb")


def schriftweg():
    q = S['schrift']
    if not q: return basis.SCHRIFT
    q = q if os.path.isabs(q) else f'{basis.WURZEL}/{q}'
    if not os.path.exists(q): print(f'Eigene Schrift fehlt ({q}), es wird die Standardschrift benutzt'); S['schrift'] = ''; return basis.SCHRIFT
    return q


def schrift(px, q=None, schnitt=None):
    """Untertitel-Schrift in dieser Groesse, bei variablen Schriften im gewaehlten Schnitt."""
    f = ImageFont.truetype(q or schriftweg(), px); s = S['schrift_schnitt'] if schnitt is None else schnitt
    if s and (q or S['schrift']):
        try: f.set_variation_by_name(s)
        except (OSError, ValueError): pass
    return f


# ---------- Schrift besorgen ----------
def _einfach(s): return re.sub(r'[^a-z0-9]', '', s.lower())


def suchen(name):
    """Schrift auf dem Rechner finden: erst nach Familie und Schnitt, dann nach Dateiname."""
    w = _einfach(name); h = os.path.expanduser('~'); orte = [f'{basis.MAT}/schriften', 'C:/Windows/Fonts', f'{h}/AppData/Local/Microsoft/Windows/Fonts', '/System/Library/Fonts', '/Library/Fonts', f'{h}/Library/Fonts', '/usr/share/fonts', f'{h}/.local/share/fonts']; L = []
    for o in orte:
        for d, _, F in os.walk(o):
            for f in F:
                if not f.lower().endswith(('.ttf', '.otf')): continue
                try: fam, art = ImageFont.truetype(f'{d}/{f}', 20).getname()
                except Exception: continue
                if w == _einfach(f'{fam}{art or ""}'): return f'{d}/{f}'
                if w in (_einfach(fam or ''), _einfach(os.path.splitext(f)[0])): L.append((('black', 'extrabold', 'bold', 'regular').index(_einfach(art or '')) if _einfach(art or '') in ('black', 'extrabold', 'bold', 'regular') else 9, f'{d}/{f}'))
    return min(L)[1] if L else None


def google(name):
    """Freie Schrift aus der offenen Sammlung von Google Fonts holen (Lizenz OFL oder Apache, auch fuer bezahlte Videos erlaubt)."""
    hol = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'streamer-edit'}), timeout=20).read(); schnitte = ('Black', 'ExtraBold', 'Bold', 'SemiBold', 'Medium', 'Regular'); g = next((s for s in schnitte if name.lower().replace(' ', '').endswith(s.lower())), '')
    fam = re.sub(rf'\s*{re.sub("(?<!^)(?=[A-Z])", " ?", g)}$', '', name, flags=re.I) if g else name
    for ordner in ('ofl', 'apache', 'ufl'):
        try: L = json.loads(hol(f'https://api.github.com/repos/google/fonts/contents/{ordner}/{urllib.parse.quote(_einfach(fam))}'))
        except Exception: continue
        T = {x['name']: x['download_url'] for x in L if x['name'].lower().endswith('.ttf') and 'italic' not in x['name'].lower()}
        n = next((n for s in ([g] if g else []) + list(schnitte) for n in T if n.endswith(f'-{s}.ttf')), None) or next(iter(T), None)
        if not n: continue
        z = f'{basis.MAT}/schriften/{n}'; os.makedirs(os.path.dirname(z), exist_ok=True); open(z, 'wb').write(hol(T[n])); print(f'Geladen von Google Fonts: {n}'); return z, g
    return None, ''


def fehlende(q, schnitt=''):
    """Zeichen, die diese Schrift nicht kann (dann stuenden im Video leere Kaestchen)."""
    f = schrift(60, q, schnitt); bild = lambda c: (f.getmask(c).size, bytes(f.getmask(c))); leer = bild('\u0378')
    return ''.join(c for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÜabcdefghijklmnopqrstuvwxyzäöü0123456789!?€%*\'-' if bild(c) == leer)


def schrift_setzen(wunsch, schnitt=''):
    q = wunsch if os.path.isfile(wunsch) else suchen(wunsch)
    if not q: q, schnitt = google(wunsch) if not schnitt else (google(wunsch)[0], schnitt)
    if not q: sys.exit(f"Schrift '{wunsch}' nicht gefunden, weder auf dem Rechner noch bei Google Fonts. Den genauen Namen nehmen oder die .ttf-Datei angeben.")
    z = f'{basis.MAT}/schriften/{os.path.basename(q)}'; os.makedirs(os.path.dirname(z), exist_ok=True)
    if os.path.abspath(q) != os.path.abspath(z): shutil.copy(q, z)                 # Kopie im Arbeitsordner: geht nicht verloren, wenn die Schrift auf dem Rechner geloescht wird
    try: namen = [n.decode() if isinstance(n, bytes) else n for n in ImageFont.truetype(z, 40).get_variation_names()]
    except Exception: namen = []
    if namen: schnitt = next((n for n in namen if _einfach(n) == _einfach(schnitt)), None) or next((n for w in ('Black', 'ExtraBold', 'Extra Bold', 'Bold') for n in namen if _einfach(n) == _einfach(w)), namen[-1])
    weg = fehlende(z, schnitt)
    if weg.strip('abcdefghijklmnopqrstuvwxyzäöü'): print(f"ACHTUNG: Diese Schrift kann {weg.strip('abcdefghijklmnopqrstuvwxyzäöü')} nicht, dort stehen im Video Kaestchen. Besser eine andere nehmen.")
    speichern({'schrift': f'02_Material/schriften/{os.path.basename(z)}', 'schrift_schnitt': schnitt if namen else ''}); print(f"Untertitel ab jetzt in {ImageFont.truetype(z, 40).getname()[0]}{' ' + schnitt if namen else ''}")


# ---------- Datei ----------
def speichern(neu):
    d = {'_hinweis': 'Dein eigener Stil. Nur was hier steht, weicht vom Skill ab, ein Update fasst diese Datei nie an. Alle Felder: python stil.py', **{k: v for k, v in EIGEN.items() if k != '_hinweis'}, **neu}
    for k in [k for k, v in d.items() if v is None or (k in FELDER and v == FELDER[k][0]) or (k == 'regeln' and not v)]: del d[k]
    json.dump(d, open(DATEI, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); EIGEN.clear(); EIGEN.update(d); S.update({**{k: v[0] for k, v in FELDER.items()}, 'regeln': [], **{k: v for k, v in d.items() if k in FELDER or k == 'regeln'}})


def wert(k, t):
    s = FELDER[k][0]
    if isinstance(s, bool): return t.lower() in ('ja', 'true', '1', 'an')
    if isinstance(s, (int, float)): x = float(t.replace(',', '.')); return int(x) if x == int(x) and isinstance(s, int) else x
    if isinstance(s, list): return [x.strip() for x in t.strip('[]').replace('"', '').split(',') if x.strip()]
    if isinstance(s, dict): return json.loads(t)
    return t


def zeigen():
    print(f'Stil aus {DATEI}' if os.path.exists(DATEI) else f'Noch kein eigener Stil, es gilt der Standard. Eigene Wuensche landen in {DATEI}')
    for k, (s, t) in FELDER.items(): print(f"{'*' if S[k] != s else ' '} {k:16s} {json.dumps(S[k], ensure_ascii=False):24s} {t}")
    print('\nEigene Regeln (gehen vor allem, was im Skill steht):' if S['regeln'] else '\nKeine eigenen Regeln in Worten.'); [print(f'  {i + 1}. {r}') for i, r in enumerate(S['regeln'])]


def bild():
    """Musterbild: Untertitel in allen Rollen und die zwei Blitze, gezeichnet mit derselben Funktion wie im Video."""
    import cv2, numpy as np, bauen
    class P: sprites = {}
    o = np.zeros((1080, 1080, 3), np.uint8); y = np.linspace(0, 1, 1080)[:, None]; o[:] = np.stack([96 - 40 * y, 84 - 36 * y, 78 - 34 * y], 2)
    for i, (t, f) in enumerate((('SO SIEHT DAS AUS', None), ('ZWEITE PERSON', 'gelb'), ('*LACHT*', 'tuerkis'))): bauen.kleben(o, bauen.text_sprite(P, t, f or S['farbe']), 540, 170 + 215 * i)
    for i, k in enumerate(('blitz_rot', 'blitz_gruen')): o[760:1040, 40 + 510 * i:530 + 510 * i] = farbton(S[k])[::-1]
    for i, t in enumerate(('BLITZ', 'BLITZ')): bauen.kleben(o, bauen.text_sprite(P, t, S['farbe']), 285 + 510 * i, 900, .8)
    q = f'{basis.WURZEL}/mein-stil.jpg'; cv2.imencode('.jpg', o, [1, 92])[1].tofile(q); print('Musterbild:', q)


def main():
    a = sys.argv[1:]
    if not a: return zeigen()
    if a[0] == 'schrift': schrift_setzen(a[1], a[2] if len(a) > 2 else ''); return bild()
    if a[0] == 'setzen':
        neu = {}
        for x in a[1:]:
            k, _, t = x.partition('=')
            if k not in FELDER: sys.exit(f"Feld '{k}' gibt es nicht. Moeglich: {', '.join(FELDER)}. Fuer alles andere: python stil.py regel \"...\"")
            neu[k] = wert(k, t); farbton(neu[k]) if k in ('farbe', 'kontur_farbe', 'blitz_rot', 'blitz_gruen') else None
        speichern(neu); [print(f'{k} = {json.dumps(v, ensure_ascii=False)}') for k, v in neu.items()]; return bild()
    if a[0] == 'regel': speichern({'regeln': S['regeln'] + [a[1]]}); return print(f"Gemerkt als Regel {len(S['regeln'])}: {a[1]}")
    if a[0] == 'zurueck' and len(a) > 1:
        if a[1] == 'regel': speichern({'regeln': [r for i, r in enumerate(S['regeln']) if i != int(a[2]) - 1]})
        elif a[1] == 'alles': speichern({k: None for k in EIGEN})
        elif a[1] in FELDER: speichern({a[1]: None, **({'schrift_schnitt': None} if a[1] == 'schrift' else {})})
        else: sys.exit(f"Feld '{a[1]}' gibt es nicht")
        return zeigen()
    if a[0] == 'bild': return bild()
    sys.exit(__doc__)


if __name__ == '__main__': main()
