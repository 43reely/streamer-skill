"""Richtet den Skill auf diesem Rechner ein und prueft ihn. Braucht selbst nur ein Python ab 3.11, keine Pakete, kein Git, keine Rechte als Administrator.

  python einrichten.py --alles                       richtet alles in einem Rutsch ein: Ordner anlegen, laden, was fehlt, Selbsttest. Was schon da ist, bleibt.
                                                     Abgebrochen? Einfach noch einmal, es geht dort weiter. Dauert beim ersten Mal 20 bis 40 Minuten, also im Hintergrund
  python einrichten.py --alles --arbeitsordner "C:/Clips"      dasselbe in einem anderen Ordner als dem der Sitzung
  python einrichten.py                               nur pruefen, nichts aendern

Einzeln: --arbeitsordner <ordner> (nur anlegen)   --laden (nur laden)   --test (nur der Selbsttest: baut aus einem Referenzvideo ein paar Sekunden neu)
Weitere Angaben: --aktualisieren selbst|fragen|nie   --kerne 2   --sprache german|english|turkish
Nur wer schon eigene Umgebungen oder Modelle hat: --python <weg> --python-ton <weg> --yunet <datei> --hf-home <ordner> --demucs-ordner <ordner>

Alles landet im Arbeitsordner (programme/ und modelle/). Den Ordner loeschen heisst: alles wieder weg. Ausserhalb liegt nur die kleine Datei
mit den Einstellungen, ~/.streamer-edit.json. Jede geladene Datei wird mit ihrer Pruefsumme verglichen.
"""
import functools, hashlib, io, json, os, platform, shutil, subprocess, sys, time, urllib.request, zipfile
import basis

TORCH = '2.10.0'                                                                # erprobte Fassungen. Neuere gehen meistens auch, diese sind sicher
PYTHON = (3, 11), (3, 14)                                                       # fuer diese Python-Fassungen gibt es torch fertig zum Laden, fuer die allerneueste meistens noch nicht
PY_HOLEN = 'winget install -e --id Python.Python.3.12 --scope user --accept-source-agreements --accept-package-agreements'
PAKETE = ['opencv-python-headless==5.1.0.95', 'numpy>=2,<3', 'pillow>=11', 'soundfile>=0.13', 'transformers==5.15.1', 'demucs==4.1.0', 'yt-dlp[default,deno]']
PROBE = {'cv2': 'Bildverarbeitung', 'numpy': 'Rechnen', 'PIL': 'Schrift und Bilder', 'soundfile': 'Tondateien'}
PROBE_TON = {'torch': 'Rechenkern', 'transformers': 'Spracherkennung', 'demucs': 'Stimme vom Rest trennen', 'soundfile': 'Tondateien'}
GROESSE = {'cv2': 45, 'numpy': 15, 'PIL': 8, 'soundfile': 2, 'transformers': 60, 'demucs': 60, 'yt_dlp': 5, 'deno': 43}      # MB. deno braucht yt-dlp fuer YouTube
FFMPEG = 'https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip'     # die Windows-Fassung, auf die ffmpeg.org verweist
ANTON = ('https://github.com/google/fonts/raw/main/ofl/anton/Anton-Regular.ttf', 'Schrift Anton (frei, Lizenz OFL), Ersatz fuer Impact')
MODELLE = {                                                                     # Einstellung: (Datei, Link, Pruefsumme, MB, wozu, braucht NVIDIA)
    'yunet': ('yunet.onnx', 'https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx', '8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4', .23, 'Gesichter finden (YuNet, MIT-Lizenz)', False),
    'realesrgan_schnell': ('realesr-general-x4v3.pth', 'https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-general-x4v3.pth', '8dc7edb9ac80ccdc30c3a5dca6616509367f05fbc184ad95b731f05bece96292', 5, 'nah herangeholte Facecams scharf rechnen (Real-ESRGAN, BSD-3-Lizenz)', True),
    'realesrgan': ('RealESRGAN_x4plus.pth', 'https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth', '4fa0d38905f75ac06eb49a7951b426670021be3018265fd191d2125df9d682f1', 64, 'dasselbe noch genauer, fuer schaerfer.py --fein (Real-ESRGAN, BSD-3-Lizenz)', True),
    'rife': ('flownet_v4.25.pkl', 'https://github.com/HolyWu/vs-rife/releases/download/model/flownet_v4.25.pkl', '6615790efd627772917205db291f51cd392528a157ecbb2ecaeec3bff8eb6de2', 24, 'ruckelige Facecams fluessig rechnen (RIFE 4.25, MIT-Lizenz)', True)}
ORDNER = {'00_Eingang': 'Clips, die du selbst herunterlaedst', '02_Material/sfx': 'Soundeffekte', '02_Material/musik': 'Hintergrundmusik', '02_Material/bilder': 'eigene Bilder',
          '03_Produktion': 'Arbeitsdateien, ein Ordner je Clip', '04_Fertig': 'HIER liegen die fertigen Videos', 'modelle': 'Gesichts- und Sprachmodelle', 'programme': 'Python und ffmpeg'}
WIN = os.name == 'nt'
sag = lambda *x: print(*x, flush=True)
nvidia = functools.lru_cache(basis.nvidia)


# ---------- kleine Helfer ----------
def einstellungen(neu=None):
    d = json.load(open(basis.DATEI, encoding='utf-8')) if os.path.exists(basis.DATEI) else {}
    if neu: d.update(neu); json.dump(d, open(basis.DATEI, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); basis.E.update({k: v for k, v in d.items() if v not in ('', None) or k == 'musik'})
    return d


def zu_lang(weg):
    """Windows kann Dateien mit mehr als 259 Zeichen im Weg oft nicht anlegen, und die Pakete brauchen davon bis zu 165. -> Meldung oder ''"""
    if not WIN or len(os.path.abspath(weg)) <= 90: return ''
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r'SYSTEM\CurrentControlSet\Control\FileSystem') as k:
            if winreg.QueryValueEx(k, 'LongPathsEnabled')[0]: return ''              # dieser Rechner darf lange Wege
    except OSError: pass
    return f'{weg} liegt zu tief ({len(os.path.abspath(weg))} Zeichen, hoechstens 90). Windows kann dort nicht alle Dateien anlegen. Einen Ordner weiter oben nehmen, zum Beispiel C:/Clips'


def wolke(weg): return any(x in weg.lower().replace(' ', '') for x in ('onedrive', 'icloud', 'dropbox', 'googledrive'))


def angelegt(): return os.path.isdir(f'{basis.WURZEL}/03_Produktion')


def unmoeglich():
    """Rechner, fuer die es den Rechenkern nicht gibt. -> ein Satz fuer den Nutzer oder ''"""
    return 'Auf Macs mit Intel-Prozessor laeuft der Skill leider nicht, den Rechenkern torch gibt es dafuer nicht mehr. Es geht auf Macs mit M-Prozessor und auf Windows' if sys.platform == 'darwin' and platform.machine() == 'x86_64' else ''


@functools.lru_cache
def passendes_python():
    """Ein Python, fuer das es alle Pakete gibt: dieses hier oder ein anderes auf dem Rechner. -> Weg oder ''"""
    arm = WIN and platform.machine() == 'ARM64'                                    # Windows auf ARM: torch gibt es nur fuer x64, das laeuft dort auch
    if PYTHON[0] <= sys.version_info[:2] <= PYTHON[1] and not arm: return sys.executable
    F = ['3.12', '3.13', '3.14', '3.11']; l = os.environ.get('LOCALAPPDATA', '')
    B = [x for v in F for x in (['py', f'-{v}'], [f"{l}/Programs/Python/Python{v.replace('.', '')}/python.exe"])] if WIN else [[f'{o}python{v}'] for v in F for o in ('', '/opt/homebrew/bin/')]
    for b in B:
        try: r = subprocess.run([*b, '-c', 'import sys, platform; print(sys.executable, platform.machine(), "%d.%d" % sys.version_info[:2], sep="|")'], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=30).stdout.strip().split('|')
        except (OSError, subprocess.TimeoutExpired): continue
        if len(r) == 3 and r[2] in F and not (WIN and r[1] == 'ARM64'): return r[0]
    return ''


def erst_noch():
    """Was es fuer die Einrichtung schon vorher braucht und was einrichten.py nicht selbst laden kann. -> [(was, Befehl)]"""
    L = [] if basis.E['python'] or passendes_python() else [(f'Python 3.12 (hier ist {sys.version.split()[0]}, dafuer gibt es den Rechenkern nicht. Beide vertragen sich)', PY_HOLEN + (' --architecture x64' if platform.machine() == 'ARM64' else '') if WIN else 'brew install python@3.12' if sys.platform == 'darwin' else 'sudo apt install python3.12 python3.12-venv')]
    return L + ([] if WIN or basis.da('ffmpeg') and basis.da('ffprobe') else [('ffmpeg', 'brew install ffmpeg' if sys.platform == 'darwin' else 'sudo apt install ffmpeg')])


def umgebung(): return f'{basis.WURZEL}/programme/python/' + ('Scripts/python.exe' if WIN else 'bin/python')


def vorschlag():
    """Liegt der Skill in <ordner>/.claude/skills/, ist <ordner> der Arbeitsordner: Dort sucht der Nutzer seine Videos."""
    t = basis.HIER.replace('\\', '/').split('/.claude/skills/')
    return t[0] if len(t) > 1 and os.path.normcase(os.path.abspath(t[0])) != os.path.normcase(os.path.expanduser('~')) else ''


def laden(url, ziel, summe=None, was=''):
    """Datei holen, Pruefsumme vergleichen, erst dann an ihren Platz legen."""
    os.makedirs(os.path.dirname(ziel), exist_ok=True); h, n, t, naechste = hashlib.sha256(), 0, time.time(), 25
    for versuch in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'streamer-edit'}), timeout=60) as r, open(ziel + '.teil', 'wb') as f:
                ganz = int(r.headers.get('Content-Length') or 0); h, n, naechste = hashlib.sha256(), 0, 25
                while True:
                    b = r.read(1 << 20)
                    if not b: break
                    f.write(b); h.update(b); n += len(b)
                    if ganz > 2e7 and n / ganz * 100 >= naechste: sag(f'      {was or os.path.basename(ziel)}: {naechste} %'); naechste += 25
            if ganz and n < ganz: raise OSError(f'nur {n} von {ganz} Bytes angekommen')
            break
        except OSError as x:
            if versuch == 2: return sag(f'      ging nicht: {url} ({x})')
            time.sleep(2)
    if summe and h.hexdigest() != summe: os.remove(ziel + '.teil'); return sag(f'      {os.path.basename(ziel)} hat nicht die erwartete Pruefsumme und wurde NICHT uebernommen. Link: {url}')
    os.replace(ziel + '.teil', ziel); sag(f'      geladen: {ziel} ({n / 1e6:.0f} MB in {time.time() - t:.0f} s)'); return True


def fehlende(python, liste):
    """Welche Pakete kennt dieses Python nicht? None, wenn es sich gar nicht starten laesst."""
    r = fragen(python, liste); return r and r['fehlt']


FRAGE = """import sys, json, re, os, importlib.util as u, importlib.metadata as m
ordner, liste = json.loads(sys.argv[1])
if ordner: sys.path.append(ordner)
da = {p: u.find_spec(p) for p in liste}; cuda = fassung = None
if da.get('torch') and da['torch'].origin:
    try: cuda = re.search(r"^cuda[^=]*= '([^']+)'", open(os.path.join(os.path.dirname(da['torch'].origin), 'version.py'), encoding='utf-8').read(), re.M)
    except OSError: pass
if da.get('yt_dlp'):
    try: fassung = m.version('yt-dlp')
    except m.PackageNotFoundError: fassung = ''
print(json.dumps({'fehlt': [p for p in liste if da[p] is None], 'cuda': cuda and cuda[1], 'ytdlp': fassung}))"""


def fragen(python, liste):
    """Fragt ein Python, welche Pakete es kennt, ohne eines zu laden (torch braucht dafuer auf einem vollen Rechner Minuten). -> {'fehlt', 'cuda', 'ytdlp'}, None, wenn es nicht startet"""
    if not python or not os.path.exists(python): return None
    try: r = subprocess.run([python, '-c', FRAGE, json.dumps([basis.E['demucs_ordner'], list(liste)])], capture_output=True, text=True, encoding='utf-8', errors='replace'); return json.loads(r.stdout)
    except (OSError, ValueError): return None


def laufzeit():
    """Ohne die Visual-C++-Laufzeit von Microsoft starten torch und OpenCV nicht. Meistens hat sie laengst ein anderes Programm mitgebracht."""
    return not WIN or any(os.path.exists(q) for q in (os.path.join(os.environ.get('SYSTEMROOT', 'C:/Windows'), 'System32', 'msvcp140.dll'), os.path.join(os.path.dirname(umgebung()), 'msvcp140.dll')))


def fehlt():
    """Der schnelle Blick vor jedem Clip: Was braucht der Skill, und was davon ist nicht da? Schaut nur nach Dateien und fragt einmal Python. -> [(was, MB, geht es ohne nicht?)]"""
    E, L, y, p = basis.E, [], basis.E['ytdlp'], umgebung(); gross = lambda: 3000 if nvidia() else 200
    if not laufzeit(): L.append(('Laufzeit von Microsoft (Visual C++)', 2, True))
    if not (basis.da('ffmpeg') and basis.da('ffprobe')): L.append(('ffmpeg', 120, True))
    if not E['python']: L.append(('Python-Umgebung mit Rechenkern und Paketen', gross() + sum(GROESSE.values()), True))
    else:
        G = {}                                                                   # welches Python muss welche Pakete kennen? Meistens ist es dreimal dasselbe
        for q, P in ((E['python'], PROBE), (E['python_ton'], PROBE_TON), (y[0] if '-m' in y else None, ['yt_dlp', 'deno'] if y[0] == p else ['yt_dlp'])):
            if q: G.setdefault(q, []).extend(P)
        for q, P in G.items():
            f = fehlende(q, dict.fromkeys(P))
            if f is None: L.append(('Python-Umgebung (die alte startet nicht mehr)', gross() + sum(GROESSE.values()), True)); break
            L += [(f'Paket {x}', GROESSE.get(x) or gross(), x != 'deno') for x in f]
    fehl = [k for k in MODELLE if not os.path.exists(modell(k))]
    L += [(f'Modell {MODELLE[k][0]}', MODELLE[k][3], not MODELLE[k][5]) for k in fehl if not MODELLE[k][5] or nvidia()]
    if not sprachmodell_da(): L.append(('Spracherkennung Whisper', 1600, True))
    if not trennmodell_da(): L.append(('Modell fuer die Stimmtrennung', 80, False))
    if not basis.SCHRIFT and not os.path.exists(f'{basis.WURZEL}/modelle/Anton-Regular.ttf'): L.append(('Schrift Anton', 1, True))
    return L


def karte():
    """Fassung von torch, die zur Grafikkarte passt. Aeltere Karten (GTX 900, GTX 10) brauchen eine andere als neue."""
    if sys.platform == 'darwin': return None, 'Mac, rechnet auf dem Prozessor'
    try: r = subprocess.run(['nvidia-smi', '--query-gpu=compute_cap,name', '--format=csv,noheader'], capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.TimeoutExpired): r = None
    if not r or r.returncode or not r.stdout.strip(): return 'cpu', 'keine NVIDIA-Karte, rechnet auf dem Prozessor'
    cap, name = [x.strip() for x in r.stdout.strip().splitlines()[0].split(',', 1)]; return 'cu126' if float(cap) < 7.5 else 'cu128', name


def treiber_alt():
    """Der Rechenkern braucht unter Windows einen NVIDIA-Treiber ab 528 (Linux 525). -> die zu alte Nummer oder ''"""
    try: v = subprocess.run(['nvidia-smi', '--query-gpu=driver_version', '--format=csv,noheader'], capture_output=True, text=True, timeout=20).stdout.split()[0]; return v if float(v.split('.')[0]) < (528 if WIN else 525) else ''
    except (OSError, IndexError, ValueError, subprocess.TimeoutExpired): return ''


def sprachmodell_da():
    h = basis.E['hf_home'] or os.path.join(os.path.expanduser('~'), '.cache', 'huggingface'); o = f"{h}/hub/models--{basis.E['whisper'].replace('/', '--')}/snapshots"
    return os.path.isdir(o) and any('model.safetensors' in f for _, _, f in os.walk(o))


def trennmodell_da():
    h = basis.E['hf_home'] or os.path.join(os.path.expanduser('~'), '.cache', 'huggingface'); o = f'{h}/hub/models--adefossez--HTDemucs/snapshots'
    return bool(basis.E['demucs_ordner']) or os.path.isdir(o) and any(x.endswith(('.safetensors', '.th')) for _, _, f in os.walk(o) for x in f)


# ---------- 1. Ordner ----------
def anlegen(weg):
    weg = os.path.abspath(os.path.expanduser(weg)).replace('\\', '/').rstrip('/')
    if zu_lang(weg): sys.exit(zu_lang(weg))
    if wolke(weg): sag(f'ACHTUNG: {weg} wird mit der Cloud abgeglichen. Dort wuerden rund 8 GB Programme und Modelle hochgeladen. Besser einen Ordner ausserhalb nehmen, zum Beispiel C:/Clips')
    einstellungen({'arbeitsordner': weg}); basis.WURZEL = weg; basis.MAT, basis.PROD = f'{weg}/02_Material', f'{weg}/03_Produktion'
    for o in ORDNER: os.makedirs(f'{weg}/{o}', exist_ok=True)
    listen(); sag(f'Arbeitsordner: {weg}\nEinstellungen: {basis.DATEI}')


def listen():
    """Spickzettel in die Materialordner: welcher Sound fehlt, wie er heisst, wo man ihn findet. Wird bei jedem Lauf neu geschrieben."""
    S = {k: v for k, v in json.load(open(f'{basis.HIER}/sfx.json', encoding='utf-8')).items() if k[0] != '_'}; M = json.load(open(f'{basis.HIER}/musik.json', encoding='utf-8')); hat = lambda k: bool(basis.sound(k, S[k])[0])
    basis.MAT = f'{basis.WURZEL}/02_Material'; wichtig = ('intro', 'vineboom', 'wink', 'weiss', 'pop'); zeile = lambda k: f"  [{'x' if hat(k) else ' '}] {k + '.mp3':18s} {S[k]['wann'].split('.')[0]}\n                         {S[k].get('link') or 'suchen nach: ' + S[k]['suche']}"
    text = ['SOUNDEFFEKTE', '', 'Diese Sounds gehoeren jemandem und liegen dem Skill deshalb nicht bei. Lade sie selbst und speichere sie hier unter genau diesem Namen.', 'Die Endung ist egal (mp3, wav, m4a, ogg). Stille am Anfang und den lauten Anschlag findet der Skill selbst.', '', 'Fuer den Anfang reichen diese fuenf:', *map(zeile, wichtig), '', 'Alle anderen, wenn du willst:', *[zeile(k) for k in S if k not in wichtig]]
    open(f'{basis.MAT}/sfx/LIES MICH.txt', 'w', encoding='utf-8').write('\n'.join(text) + '\n')
    da = lambda n: any(os.path.exists(f'{basis.MAT}/musik/{n}{e}') for e in ('.mp3', '.wav', '.m4a', '.flac', '.ogg', '.opus', '.webm', '.aac', '.mp4'))
    text = ['HINTERGRUNDMUSIK', '', 'Diese fuenf laufen leise unter den Clips, jedes Mal ein anderer. Auch sie gehoeren jemandem und liegen nicht bei. Speichere sie hier unter genau diesem', 'Namen, die Endung ist egal. Fehlt einer, nimmt der Skill die anderen. Fehlen alle, bleibt das Video ohne Musik.', ''] + [f"  [{'x' if da(n) else ' '}] {n + '.mp3':26s} {e['von_wem']}, {e['titel']}\n                                 {e['link']}" for n, e in M.items() if n[0] != '_'] + ['', 'Eigene Musik aufnehmen: python musik.py dazu <datei> --name mein_sound --titel "..." --von-wem "..." --stimmung cool']
    open(f'{basis.MAT}/musik/LIES MICH.txt', 'w', encoding='utf-8').write('\n'.join(text) + '\n'); fehlt = [k for k in wichtig if not hat(k)]
    return fehlt, [k for k in S if k not in wichtig and not hat(k)], [n for n in M if n[0] != '_' and not da(n)]


# ---------- 2. Laden ----------
def holen():
    """Laedt, was fehlt, in fester Reihenfolge. Jeder Schritt prueft vorher, ob er schon erledigt ist. -> False, wenn schon eine Einrichtung laeuft"""
    dran = basis.sperre(100)
    if not dran: sag('DIE EINRICHTUNG LAEUFT GERADE SCHON. Nicht noch einmal starten, einfach warten, bis sie fertig ist'); return False
    try: _holen(); return True
    finally: dran.close()


def _holen():
    w = basis.WURZEL; p = umgebung(); E = einstellungen(); eigen = E.get('python') if E.get('python') != p else None
    if WIN and not (shutil.which('ffmpeg') and shutil.which('ffprobe')):
        sag('  ffmpeg (120 MB)'); z = f'{w}/programme/ffmpeg.zip'; summe = urllib.request.urlopen(urllib.request.Request(FFMPEG + '.sha256', headers={'User-Agent': 'streamer-edit'}), timeout=60).read().decode().split()[0]
        if laden(FFMPEG, z, summe, 'ffmpeg'):
            with zipfile.ZipFile(z) as a:
                for n in a.namelist():
                    k = n.split('/')
                    if k[-1] in ('ffmpeg.exe', 'ffprobe.exe', 'LICENSE'):
                        q = f"{w}/programme/ffmpeg/{'bin/' if k[-1].endswith('.exe') else ''}{k[-1]}"; os.makedirs(os.path.dirname(q), exist_ok=True); open(q, 'wb').write(a.read(n))
            os.remove(z); basis._ffmpeg()
    if not eigen:
        if os.path.exists(p) and fehlende(p, []) is None: sag('  Die Python-Umgebung startet nicht mehr (wurde Python entfernt oder neu installiert?), sie wird neu angelegt'); shutil.rmtree(f'{w}/programme/python', ignore_errors=True)
        if not os.path.exists(p):
            sag('  eigene Python-Umgebung im Arbeitsordner'); r = subprocess.run([passendes_python(), '-m', 'venv', f'{w}/programme/python'])
            if r.returncode or not os.path.exists(p): sys.exit('Python-Umgebung laesst sich nicht anlegen. Unter Linux hilft: sudo apt install python3-venv')
        zw = f'{w}/programme/zwischenlager'                                     # hier statt auf dem Systemlaufwerk. Bricht das Laden ab, geht es damit weiter, am Ende kommt es weg (3 GB)
        pip = lambda *x: subprocess.run([p, '-m', 'pip', 'install', '--no-input', '--disable-pip-version-check', '--cache-dir', zw, '-q', *x]).returncode == 0
        weg = fehlende(p, {**PROBE, **PROBE_TON, 'yt_dlp': '', 'deno': ''}) or []
        if not laufzeit(): sag('  Laufzeit von Microsoft (Visual C++, 2 MB)'); pip('msvc-runtime') or sag('      ging nicht. Von Hand: winget install -e --id Microsoft.VCRedist.2015+.x64 (Windows fragt dabei einmal um Erlaubnis)')
        if 'torch' in weg:
            art, name = karte(); sag(f'  Rechenkern torch fuer: {name} ({"rund 3 GB, je nach Leitung 3 bis 20 Minuten" if art and art[:2] == "cu" else "rund 200 MB"})')
            if not pip(f'torch=={TORCH}', *(['--index-url', f'https://download.pytorch.org/whl/{art}'] if art else [])): sys.exit('torch liess sich nicht laden. Noch einmal versuchen, sonst die Meldung oben ansehen')
        if weg: sag('  Pakete fuer Bild, Ton und Clips'); pip(*PAKETE) or sys.exit('Pakete liessen sich nicht laden, die Meldung steht darueber')
        shutil.rmtree(zw, ignore_errors=True)
        neu = {'python': p, 'python_ton': p, 'ytdlp': [p, '-m', 'yt_dlp']}
        if not E.get('hf_home'): neu['hf_home'] = f'{w}/modelle/huggingface'
        if not E.get('kerne'): neu['kerne'] = max(1, min(3, (os.cpu_count() or 4) // 4))      # rechnet mit, ohne den Rechner lahmzulegen
        einstellungen(neu)
    for k, (datei, url, summe, mb, was, braucht) in MODELLE.items():
        if os.path.exists(modell(k)) or braucht and not nvidia(): continue
        sag(f'  Modell: {was}'); laden(url, modell(k), summe)
    if not basis.SCHRIFT and not os.path.exists(f'{w}/modelle/Anton-Regular.ttf'): sag('  ' + ANTON[1]); laden(ANTON[0], f'{w}/modelle/Anton-Regular.ttf')
    E = basis.E; um = {**os.environ, **({'HF_HOME': E['hf_home']} if E['hf_home'] else {}), 'HF_HUB_DISABLE_SYMLINKS_WARNING': '1', 'HF_HUB_DISABLE_TELEMETRY': '1', 'HF_HUB_VERBOSITY': 'error'}      # sonst verlangt es ein Token, das niemand braucht
    if not sprachmodell_da(): sag('  Spracherkennung Whisper (1,6 GB)'); subprocess.run([E['python_ton'], '-c', f"from huggingface_hub import snapshot_download; snapshot_download({E['whisper']!r}, allow_patterns=['*.json', '*.txt', 'model.safetensors'])"], env=um)
    if trennmodell_da(): return
    sag('  Trennmodell fuer Stimme und Rest (80 MB)'); s = f"import sys\nif {E['demucs_ordner']!r}: sys.path.append({E['demucs_ordner']!r})\nfrom demucs.pretrained import get_model\nget_model('htdemucs')"
    if subprocess.run([E['python_ton'], '-c', s], env=um).returncode: sag('      ging nicht, wird beim ersten Clip noch einmal versucht')


def ytdlp_neu():
    """Twitch und YouTube aendern sich staendig, ein paar Monate altes yt-dlp laedt dann nichts mehr. -> True, wenn es eine neuere Fassung gab. Nur in der eigenen Umgebung des Skills"""
    p = umgebung(); f = lambda: (fragen(p, ['yt_dlp']) or {}).get('ytdlp'); alt = f()
    if basis.E['ytdlp'][0] != p or alt is None: return False
    subprocess.run([p, '-m', 'pip', 'install', '--no-input', '--disable-pip-version-check', '-q', '-U', 'yt-dlp[default,deno]'], capture_output=True); neu = f()
    if neu != alt: sag(f'  yt-dlp erneuert: {alt} -> {neu}')
    return neu != alt


def modell(k): return basis.E[k] or f'{basis.WURZEL}/modelle/{MODELLE[k][0]}'


# ---------- 3. Pruefen ----------
def pruefen():
    fehlt = []

    def z(ok, was, hilfe='', wichtig=True):
        sag(('  ok      ' if ok else '  FEHLT   ' if wichtig else '  ohne    ') + was + ('' if ok or not hilfe else f'\n             {hilfe}'))
        if not ok and wichtig: fehlt.append(was)
    E = basis.E; holt = 'python einrichten.py --laden'; w = basis.WURZEL; sag(f'\nArbeitsordner {w}'); frei = shutil.disk_usage(w if os.path.isdir(w) else os.path.expanduser('~')).free / 1e9
    z(os.path.isdir(f'{w}/03_Produktion'), 'Ordner angelegt', f'python einrichten.py --arbeitsordner "{vorschlag() or w}"'); sag('Programme')
    z(sys.version_info >= (3, 11) or bool(E['python']), f'Python {sys.version.split()[0]}', f'Python 3.12 von python.org, unter Windows: {PY_HOLEN}')
    for p in ('ffmpeg', 'ffprobe'): z(basis.da(p), p, holt if WIN else 'Mac: brew install ffmpeg | Linux: sudo apt install ffmpeg')
    z(laufzeit(), 'Laufzeit von Microsoft (Visual C++)', holt); y = E['ytdlp']; yt = fragen(y[0], ['yt_dlp']) or {'fehlt': 1, 'ytdlp': ''}; rb = fragen(E['python_ton'], PROBE_TON) or {'fehlt': None, 'cuda': None}
    a, b = fehlende(E['python'] or sys.executable, PROBE), rb['fehlt']
    z(a == [], 'Bild und Schrift', f"es fehlt: {', '.join(a or ['das eingestellte Python'])}. {holt}"); z(b == [], 'Spracherkennung und Stimmentrennung', f"es fehlt: {', '.join(b or ['das eingestellte Python'])}. {holt}")
    z(not yt['fehlt'], f"yt-dlp {yt['ytdlp'] or ''}".strip(), holt); art, name = karte(); nv = bool(art) and art != 'cpu'; sag(f'  Karte   {name}'); da, luft = basis.speicher()
    if da: sag(f'  Speicher {da:.0f} GB' + (f', davon {luft:.1f} frei' if luft else '') + f'. Die Spracherkennung braucht kurz rund {basis.speicher_noetig():g} GB' + (', dafuer Browser und Spiele schliessen' if da < 12 or luft and luft < basis.speicher_noetig() else ''))
    if nv and b == [] and (not rb['cuda'] or treiber_alt()): z(False, 'torch benutzt die Grafikkarte nicht (es laeuft trotzdem, nur viel langsamer)', f'Der Grafiktreiber ist zu alt ({treiber_alt()}, gebraucht wird 528 oder neuer). Neuen von nvidia.de/drivers oder ueber die NVIDIA App installieren, dann noch einmal pruefen' if treiber_alt() else f'"{E["python_ton"]}" -m pip install --force-reinstall torch=={TORCH} --index-url https://download.pytorch.org/whl/{art}', False)
    sag('Modelle')
    for k, (datei, url, _, mb, was, braucht) in MODELLE.items():
        if braucht and not nv: sag(f'  ohne    {was}: braucht eine NVIDIA-Karte, alles andere geht')
        else: z(os.path.exists(modell(k)), was, f'{holt}\n             oder von Hand: {url}\n             speichern als {modell(k)}', not braucht)
    z(sprachmodell_da(), 'Spracherkennung Whisper', holt); z(trennmodell_da(), 'Modell, das Stimme und Rest trennt', holt, False); z(bool(basis.SCHRIFT) or os.path.exists(f'{w}/modelle/Anton-Regular.ttf'), 'Schrift Impact oder Anton', holt)
    if os.path.isdir(f'{w}/02_Material/sfx') and os.path.isdir(f'{w}/02_Material/musik'):
        f5, rest, mu = listen(); sag('Sounds (freiwillig, das Video entsteht auch ohne)')
        z(not f5, 'die fuenf wichtigsten Soundeffekte', f"es fehlen: {', '.join(f5)}. Was wohin gehoert, steht in {w}/02_Material/sfx/LIES MICH.txt", False); sag(f'          dazu {len(rest)} weitere, die noch fehlen' if rest else '  ok      alle weiteren Soundeffekte')
        z(not mu, 'Hintergrundmusik', f"es fehlen: {', '.join(mu)}. Links stehen in {w}/02_Material/musik/LIES MICH.txt", False)
    if fehlt: sag(f'\nNoch {len(fehlt)} Sachen offen: {", ".join(fehlt)}\nPlatz auf der Platte: {frei:.0f} GB frei, gebraucht werden rund {"9" if nv else "5"} GB (geladen: {"5" if nv else "2,5"} GB)'); return False
    q = E['python'] or sys.executable; geht = lambda p: basis.da(p) and subprocess.run([p, '-c', 'import sys; sys.exit(sys.version_info < (3, 11))'], capture_output=True).returncode == 0      # unter Windows ist "python" manchmal nur ein Platzhalter fuer den Store
    kurz = next((p for p in ('python', 'python3') if geht(p)), None); sag(f'\nALLES BEREIT.\nSkripte im Ordner {basis.HIER.replace(chr(92), "/")} starten:')
    sag(f'  {kurz} vorbereiten.py <kurzer-name> "<clip-link>"' if kurz else f'  Bash:        "{q}" vorbereiten.py <kurzer-name> "<clip-link>"\n  PowerShell:  & "{q}" vorbereiten.py <kurzer-name> "<clip-link>"\n(der kurze Befehl python geht in diesem Fenster noch nicht, nach einem Neustart meistens schon)'); return True


def testen():
    """Ganze Kette an einem Stueck Referenzvideo: Gesicht finden, Stimme trennen, Worte hoeren, Bild bauen, Ton mischen."""
    q = os.path.join(basis.HIER, '..', 'referenzen', 'videos', 'zitat', 'video.mp4'); E = basis.E; p = E['python'] or sys.executable; o = f'{basis.PROD}/_selbsttest'
    if not os.path.exists(q): sys.exit(f'Referenzvideo fehlt: {q}')
    if os.path.isdir(o): shutil.rmtree(o)                                      # eigener Testordner vom letzten Mal
    um = {**os.environ, 'SE_TEST': '1'}
    for name, befehl in (('Vorbereiten (Gesichter, Stimme, Worte)', ['vorbereiten.py', '_selbsttest', q, '--von', '7', '--bis', '15']), ('Bauen (Bild, Untertitel, Ton)', ['bauen.py', '_selbsttest'])):
        t = time.time(); r = subprocess.run([p, f'{basis.HIER}/{befehl[0]}', *befehl[1:]], capture_output=True, text=True, encoding='utf-8', errors='replace', env=um)
        if r.returncode: sag(f'  FEHLER  {name}\n' + (r.stdout + r.stderr)[-1800:]); return False
        sag(f'  ok      {name}: {time.time() - t:.0f} s')
    d = json.load(open(f'{o}/schnitt.json', encoding='utf-8')); v = f'{o}/ausgabe/_selbsttest.mp4'; l = basis.laenge(v); texte = ' '.join(w['text'] for w in d['worte'])
    sag(f"  {'ok     ' if d['worte'] else 'PRUEFEN'} gehoert: {texte[:110] or 'nichts, siehe arbeit/hoeren.log'}\n  {'ok     ' if d['gesicht_datei'] else 'PRUEFEN'} Gesicht gefunden\n  ok      Video: {v} ({l:.1f} s)\n\nSELBSTTEST BESTANDEN" if d['worte'] and d['gesicht_datei'] else f'  PRUEFEN Worte: {len(d["worte"])}, Gesicht: {bool(d["gesicht_datei"])}. Protokoll: {o}/arbeit/hoeren.log'); return True


def main():
    a = sys.argv[1:]; w = lambda k: a[a.index(k) + 1] if k in a and a.index(k) + 1 < len(a) else None
    if '-h' in a or '--help' in a: return sag(__doc__)
    if sys.version_info < (3, 11) and not basis.E['python']: sys.exit(f'Dieses Python ist {sys.version.split()[0]}, gebraucht wird 3.11 oder neuer (empfohlen 3.12). Windows: {PY_HOLEN}')
    neu = {k[2:].replace('-', '_'): (int(w(k)) if k == '--kerne' else w(k) if k in ('--sprache', '--aktualisieren') else w(k).replace('\\', '/')) for k in ('--python', '--python-ton', '--yunet', '--hf-home', '--demucs-ordner', '--kerne', '--sprache', '--aktualisieren') if w(k)}
    if neu: einstellungen(neu); sag('Gespeichert: ' + ', '.join(f'{k} = {v}' for k, v in neu.items()))
    if w('--arbeitsordner'): anlegen(w('--arbeitsordner'))
    alles = '--alles' in a
    if alles and (unmoeglich() or erst_noch()): sys.exit(unmoeglich() or 'Das zuerst installieren, danach denselben Befehl noch einmal:\n' + '\n'.join(f'  {was}\n    {b}' for was, b in erst_noch()))
    if alles and not angelegt():
        ort = vorschlag() or basis.WURZEL
        if wolke(ort): sys.exit(f'{ort} wird mit der Cloud abgeglichen, dort wuerden rund 7 GB hochgeladen. Sag das dem Nutzer und nimm einen Ordner ausserhalb: python einrichten.py --alles --arbeitsordner "C:/Clips"')
        anlegen(ort)
    if alles or '--laden' in a or '--installieren' in a:
        if not angelegt(): sys.exit(f'Erst den Arbeitsordner festlegen: python einrichten.py --arbeitsordner "{vorschlag() or "C:/Clips"}"')
        frei, noetig = shutil.disk_usage(basis.WURZEL).free / 1e9, sum(x[1] for x in fehlt()) * .0019 + .5      # ausgepackt und mit Zwischenlager knapp das Doppelte
        if frei < noetig: sys.exit(f'Zu wenig Platz: {frei:.1f} GB frei, gebraucht werden rund {noetig:.0f} GB. Sag dem Nutzer, dass er Platz machen oder einen Ordner auf einem anderen Laufwerk nennen soll: python einrichten.py --alles --arbeitsordner "<ordner>"')
        sag('Laden, was fehlt:'); t = time.time(); holen() or sys.exit(1); sag(f'  fertig nach {(time.time() - t) / 60:.0f} Minuten')
        for k, v in (('YUNET', modell('yunet')), ('SCHRIFT', basis.SCHRIFT or f'{basis.WURZEL}/modelle/Anton-Regular.ttf')): setattr(basis, k, v)
    if alles and any(x[2] for x in fehlt()): pruefen(); sys.exit(1)
    if alles or '--test' in a:
        sag('Selbsttest, 1 bis 10 Minuten'); ok = testen()
        if not alles or not ok: sys.exit(0 if ok else 1)
    sys.exit(0 if pruefen() else 1)


if __name__ == '__main__': main()
