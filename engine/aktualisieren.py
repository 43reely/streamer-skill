"""Haelt den Skill auf dem neuesten Stand, ohne Git und ohne eigene Aenderungen zu ueberschreiben. Nur Standardbibliothek.

  python aktualisieren.py                 Gibt es eine neue Fassung? Sagt auch, was darin neu ist
  python aktualisieren.py --holen         neue Fassung laden. Die alte wird vorher ganz gesichert
  python aktualisieren.py --zurueck       die gesicherte Fassung von vorher wieder einsetzen
  python aktualisieren.py --geaendert     zeigt, welche Dateien des Skills hier von Hand geaendert wurden

vorbereiten.py sieht einmal am Tag selbst nach (dauert unter einer Sekunde, ohne Internet passiert nichts). Was dann geschieht, steht in den Einstellungen:
  python einrichten.py --aktualisieren fragen     Bescheid sagen, der Nutzer entscheidet (Standard)
  python einrichten.py --aktualisieren selbst     gleich laden, ausser hier wurde etwas von Hand geaendert
  python einrichten.py --aktualisieren nie        nie nachsehen

Geladen wird nur von der Adresse, die in version.json der installierten Fassung steht. Nie angefasst werden der eigene Stil (mein-stil.json),
eigene Sounds, eigene Musik, die Clips und die Einstellungen: Die liegen alle ausserhalb dieses Ordners.
"""
import glob, hashlib, io, json, os, re, shutil, subprocess, sys, time, urllib.request, zipfile
import basis

SKILL = os.path.dirname(basis.HIER)
SICHERUNG = f'{basis.WURZEL}/alte-fassungen'
MERK = f'{basis.WURZEL}/modelle/aktualisiert.json'
TEXT = ('.md', '.py', '.json', '.txt', '.cfg', '')


def hier(): return json.load(open(f'{SKILL}/version.json', encoding='utf-8'))


def zahl(v): return tuple(int(x) for x in re.findall(r'\d+', str(v)))


def tag(d): return '.'.join(reversed(d['datum'].split('-')))


def holen(url, hoechstens, warten):
    if not url.startswith('https://'): raise ValueError('nur https erlaubt')
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'streamer-edit'}), timeout=warten) as r:
        b = r.read(hoechstens + 1)
    if len(b) > hoechstens: raise ValueError('Datei ist groesser als erwartet')
    return b


def adressen(quelle):
    """https://github.com/<konto>/<name> -> Adresse von version.json und vom ZIP des Hauptzweigs"""
    m = re.fullmatch(r'https://github\.com/([\w.-]+)/([\w.-]+?)(?:\.git)?/?', quelle or '')
    return (f'https://raw.githubusercontent.com/{m[1]}/{m[2]}/main/version.json', f'https://codeload.github.com/{m[1]}/{m[2]}/zip/refs/heads/main') if m else (None, None)


def abdruck(b, name):
    """Pruefsumme, bei Textdateien unabhaengig von der Art der Zeilenenden (Windows und GitHub schreiben sie verschieden)."""
    return hashlib.sha256(b.replace(b'\r\n', b'\n') if os.path.splitext(name)[1].lower() in TEXT else b).hexdigest()


def geaendert():
    """Dateien, die seit der Installation hier von Hand geaendert wurden. None, wenn es keine Liste gibt."""
    q = f'{SKILL}/engine/dateien.json'
    if not os.path.exists(q): return None
    return [n for n, s in json.load(open(q, encoding='utf-8')).items() if os.path.exists(f'{SKILL}/{n}') and abdruck(open(f'{SKILL}/{n}', 'rb').read(), n) != s]


def in_git():
    """Gehoert der Ordner zu einem Git-Projekt, das ihn verwaltet? Dann hat dieses Skript hier nichts zu ersetzen."""
    try: return subprocess.run(['git', '-C', SKILL, 'ls-files', '--error-unmatch', 'SKILL.md'], capture_output=True, timeout=10).returncode == 0
    except (OSError, subprocess.TimeoutExpired): return os.path.isdir(f'{SKILL}/.git')


def neueste(warten=20):
    """Angaben zur neuesten Fassung oder None, wenn diese hier schon aktuell ist."""
    a, _ = adressen(hier().get('quelle'))
    if not a: return None
    d = json.loads(holen(a, 200_000, warten)); return d if zahl(d['version']) > zahl(hier()['version']) else None


def neues(d):
    """Was seit der installierten Fassung dazugekommen ist."""
    return [f"  {f['version']} ({f['datum']}): {x}" for f in d.get('verlauf', []) if zahl(f['version']) > zahl(hier()['version']) for x in f['neu']]


def nachsehen():
    """Von vorbereiten.py aufgerufen: hoechstens einmal am Tag, kurz, und nie ein Grund, dass ein Schnitt scheitert."""
    art = basis.E['aktualisieren']
    if art == 'nie' or os.environ.get('SE_TEST') or not adressen(hier().get('quelle'))[0]: return
    try:
        if os.path.exists(MERK) and time.time() - os.path.getmtime(MERK) < 86400: return
        os.makedirs(os.path.dirname(MERK), exist_ok=True); open(MERK, 'w', encoding='utf-8').write(time.strftime('%Y-%m-%d')); d = neueste(4)
        if not d: return
        if art == 'selbst' and not in_git() and not geaendert():
            einsetzen(d); print('Der Skill hat sich aktualisiert. SKILL.md bitte neu lesen, dann denselben Befehl noch einmal.'); sys.exit(0)
        print(f"NEUE FASSUNG {d['version']} vom {tag(d)} (hier: {hier()['version']}). Dem Nutzer sagen, was neu ist, und fragen, ob sie geladen werden soll:\n" + '\n'.join(neues(d)) + '\n  laden: python aktualisieren.py --holen')
    except Exception as x: print(f'(Nach Updates sehen ging gerade nicht: {type(x).__name__})')


def auspacken(b):
    """ZIP pruefen und als {Name: Inhalt} zurueckgeben. Kein Eintrag darf aus dem Ordner herausfuehren."""
    z = zipfile.ZipFile(io.BytesIO(b)); L = [i for i in z.infolist() if not i.is_dir()]
    if sum(i.file_size for i in L) > 400e6: raise ValueError('ausgepackt ueber 400 MB')
    wurzel = min((i.filename[:-len('SKILL.md')] for i in L if i.filename.endswith('SKILL.md')), key=len, default=None)
    if wurzel is None: raise ValueError('SKILL.md fehlt im Paket')
    o = {}
    for i in L:
        n = i.filename
        if not n.startswith(wurzel): continue
        n = n[len(wurzel):]
        if '\\' in n or ':' in n or n.startswith('/') or '..' in n.split('/'): raise ValueError(f'unzulaessiger Name im Paket: {n}')
        o[n] = z.read(i)
    if 'version.json' not in o or 'engine/dateien.json' not in o: raise ValueError('Paket ist unvollstaendig')
    falsch = [n for n, s in json.loads(o['engine/dateien.json']).items() if n not in o or abdruck(o[n], n) != s]
    if falsch: raise ValueError(f'{len(falsch)} Dateien im Paket stimmen nicht mit ihrer Pruefsumme ueberein, zuerst {falsch[0]}')
    return o


def einsetzen(d):
    alt = hier()['version']; _, zipq = adressen(hier()['quelle']); neu = auspacken(holen(zipq, 300_000_000, 120)); v = json.loads(neu['version.json'])
    if zahl(v['version']) <= zahl(alt): raise ValueError('Das Paket ist nicht neuer als die Fassung hier')
    ziel = f"{SICHERUNG}/{alt}_{time.strftime('%Y-%m-%d_%H-%M-%S')}"
    while os.path.exists(ziel): ziel += '-2'
    shutil.copytree(SKILL, ziel, ignore=shutil.ignore_patterns('__pycache__'))
    q = f'{SKILL}/engine/dateien.json'; vorher = set(json.load(open(q, encoding='utf-8'))) if os.path.exists(q) else set()
    for n, b in neu.items():
        w = f'{SKILL}/{n}'; os.makedirs(os.path.dirname(w), exist_ok=True)
        with open(w + '.neu', 'wb') as f: f.write(b)
        os.replace(w + '.neu', w)
    for n in vorher - set(neu):                                                  # gibt es in der neuen Fassung nicht mehr, liegt in der Sicherung
        if os.path.exists(f'{SKILL}/{n}'): os.remove(f'{SKILL}/{n}')
    print(f"Fassung {v['version']} vom {tag(v)} ist da (vorher {alt}).\n" + '\n'.join(f"  {x}" for f in v.get('verlauf', []) if zahl(f['version']) > zahl(alt) for x in f['neu']) + f'\nDie alte liegt in {ziel}, zurueck geht es mit: python aktualisieren.py --zurueck')


def zurueck():
    L = sorted(glob.glob(f'{glob.escape(SICHERUNG)}/*/SKILL.md'), key=os.path.getmtime)
    L = sorted((os.path.dirname(x) for x in L), key=lambda x: os.path.basename(x).split('_', 1)[-1])
    if not L: sys.exit(f'Keine gesicherte Fassung in {SICHERUNG}')
    if in_git(): sys.exit('Dieser Ordner gehoert zu einem Git-Projekt, hier geht es mit Git zurueck')
    q = f'{SKILL}/engine/dateien.json'
    for n in json.load(open(q, encoding='utf-8')) if os.path.exists(q) else []:      # was erst mit der neuen Fassung kam, faellt wieder weg
        if not os.path.exists(f'{L[-1]}/{n}') and os.path.exists(f'{SKILL}/{n}'): os.remove(f'{SKILL}/{n}')
    for d, _, F in os.walk(L[-1]):
        for f in F: z = os.path.join(SKILL, os.path.relpath(os.path.join(d, f), L[-1])); os.makedirs(os.path.dirname(z), exist_ok=True); shutil.copy2(os.path.join(d, f), z)
    print(f"Wieder eingesetzt: Fassung {hier()['version']} aus {L[-1]}\nDamit sie nicht gleich wieder ersetzt wird: python einrichten.py --aktualisieren fragen")


def main():
    a, h = sys.argv[1:], hier()
    if '-h' in a or '--help' in a: return print(__doc__)
    if '--zurueck' in a: return zurueck()
    G = geaendert(); liste = '\n'.join(f'  {n}' for n in G or [])
    if '--geaendert' in a: return print('Von Hand geaendert:\n' + liste if G else 'Keine Datei des Skills wurde von Hand geaendert' if G is not None else 'Diese Fassung hat keine Pruefliste (Arbeitsfassung)')
    print(f"Installiert: Fassung {h['version']} vom {tag(h)}")
    if not adressen(h.get('quelle'))[0]: return print('Diese Fassung hat noch keine Adresse fuer Updates.')
    try: d = neueste()
    except Exception as x: sys.exit(f'Nachsehen ging nicht: {x}')
    if not d: return print('Das ist die neueste.')
    if '--holen' not in a: return print(f"Neu: Fassung {d['version']} vom {tag(d)}\n" + '\n'.join(neues(d)) + '\nLaden: python aktualisieren.py --holen')
    if in_git(): sys.exit('Dieser Ordner gehoert zu einem Git-Projekt, hier wird mit git pull aktualisiert')
    if G and '--auch-geaenderte' not in a:
        sys.exit(f"Hier wurden Dateien des Skills von Hand geaendert:\n{liste}\nDas Update wuerde sie ersetzen. Erst den Nutzer fragen. Danach: python aktualisieren.py --holen --auch-geaenderte\nDie alte Fassung bleibt gesichert, die Aenderungen von dort danach in die neue uebertragen oder besser in mein-stil.json eintragen (stil.py), die fasst kein Update an.")
    try: einsetzen(d)
    except Exception as x: sys.exit(f'Update abgebrochen, es bleibt bei Fassung {h["version"]}: {x}')


if __name__ == '__main__': main()
