"""Pfade und Programme an EINER Stelle. Nichts davon steht fest im Rest der Engine, deshalb laeuft der Skill auf jedem Rechner.

Reihenfolge: Standardwerte unten, darueber die persoenliche Datei ~/.streamer-edit.json (legt einrichten.py an, gehoert nicht ins Repo und
wird beim Weitergeben des Ordners nicht mitgegeben). Eine andere Datei geht ueber die Umgebungsvariable STREAMER_EDIT.
Wird von jedem Skript als Erstes geladen. Darum reicht ueberall  python skript.py : Ist es das falsche Python, startet sich das Skript mit dem
richtigen neu, ffmpeg wird auch ohne PATH gefunden, und Umlaute kommen in jeder Konsole heil an.
"""
import glob, importlib.util, json, os, shutil, subprocess, sys, time

for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(encoding='utf-8', errors='replace')
    except (AttributeError, ValueError): pass
os.environ['PYTHONIOENCODING'] = 'utf-8'; os.environ.setdefault('OPENCV_LOG_LEVEL', 'ERROR')      # sonst meldet OpenCV Belangloses, das nach Fehler aussieht

HIER = os.path.dirname(os.path.abspath(__file__))
DATEI = os.environ.get('STREAMER_EDIT') or os.path.join(os.path.expanduser('~'), '.streamer-edit.json')
E = {
    'arbeitsordner': os.path.join(os.path.expanduser('~'), 'StreamerEdits').replace('\\', '/'),   # hier liegen Clips, Sounds und fertige Videos
    'python': '',                            # Python mit opencv, numpy, pillow, soundfile (legt einrichten.py an)
    'python_ton': sys.executable,            # Python mit torch, transformers und demucs (meistens dasselbe)
    'ytdlp': [sys.executable, '-m', 'yt_dlp'],
    'yunet': '',                             # Gesichtsmodell, leer = <arbeitsordner>/modelle/yunet.onnx
    'realesrgan_schnell': '',                # Modell zum Schaerfen der Facecams, leer = <arbeitsordner>/modelle/realesr-general-x4v3.pth
    'realesrgan': '',                        # das grosse, genauere fuer --fein, leer = <arbeitsordner>/modelle/RealESRGAN_x4plus.pth
    'schaerfer_art': 'schnell',              # 'schnell' oder 'fein' (rund zehnmal so lange, Augen und Haare etwas genauer)
    'rife': '',                              # Modell fuer die Zwischenbilder, leer = <arbeitsordner>/modelle/flownet_v4.25.pkl
    'schaerfer_pause': [30, 8],              # nach so vielen Sekunden Rechnen so viele Sekunden Pause fuer die Grafikkarte
    'karte_belegt': [],                      # Dateimuster anderer Programme: gibt es so eine Datei, rechnet dort gerade jemand auf der Grafikkarte, und wir warten (hoechstens 15 Minuten)
    'schrift': '',                           # leer = Impact suchen, sonst Anton
    'schrift_chat': '',                      # leer = Segoe UI, Arial oder DejaVu
    'whisper': 'openai/whisper-large-v3-turbo',
    'hf_home': '',                           # Ablage der Sprachmodelle, leer = Standard von Hugging Face
    'demucs_ordner': '',                     # nur wenn demucs neben der Umgebung liegt
    'kerne': 3,                              # so viele Teile rendern gleichzeitig, auf schwachen Rechnern 1 oder 2
    'sprache': 'german',
    'musik': 'wechsel',                      # Hintergrundmusik: 'wechsel' = die Sounds aus musik.json reihum, {"track": "veridis_quo"} = immer derselbe, null = keine
    'aktualisieren': 'selbst',               # neue Fassungen des Skills: 'selbst' = vor jedem Clip nachsehen und gleich laden, 'fragen' = nur Bescheid sagen, 'nie'
}
if os.path.exists(DATEI): E.update({k: v for k, v in json.load(open(DATEI, encoding='utf-8')).items() if v not in ('', None) or k == 'musik'})

WURZEL = E['arbeitsordner']
MAT, PROD = f'{WURZEL}/02_Material', f'{WURZEL}/03_Produktion'
YUNET = E['yunet'] or f'{WURZEL}/modelle/yunet.onnx'


def _ffmpeg():
    """ffmpeg liegt oft auf dem Rechner, aber nicht im PATH (frisch installiert, eigener Ordner). Dann hier nachtragen."""
    if shutil.which('ffmpeg') and shutil.which('ffprobe'): return
    l = os.environ.get('LOCALAPPDATA', ''); x = 'ffmpeg.exe' if os.name == 'nt' else 'ffmpeg'
    for o in [f'{WURZEL}/programme/ffmpeg/bin', f'{l}/Microsoft/WinGet/Links', *glob.glob(f'{l}/Microsoft/WinGet/Packages/*FFmpeg*/*/bin'), 'C:/ffmpeg/bin', '/opt/homebrew/bin', '/usr/local/bin']:
        if os.path.isfile(f'{o}/{x}'): os.environ['PATH'] = o + os.pathsep + os.environ.get('PATH', ''); return


_ffmpeg()


def _hilfe():
    """Mit --help, oder ohne Angaben, wo welche noetig sind: den Kopf des Skripts zeigen statt abzustuerzen."""
    s = os.path.abspath(sys.argv[0] or ''); n = os.path.basename(s)
    if os.path.normcase(os.path.dirname(s)) != os.path.normcase(HIER) or not os.path.isfile(s): return
    if {'-h', '--help', '--hilfe'} & set(sys.argv[1:]) or len(sys.argv) < 2 and n not in ('start.py', 'einrichten.py', 'aktualisieren.py', 'stil.py', 'musik.py'):
        import ast
        sys.exit(print(ast.get_docstring(ast.parse(open(s, encoding='utf-8').read()))))


def _richtiges_python():
    """Hat jemand ein Python ohne die noetigen Pakete erwischt, laeuft das Skript mit dem eingestellten noch einmal von vorn."""
    s = os.path.abspath(sys.argv[0] or ''); n = os.path.basename(s)
    if os.path.normcase(os.path.dirname(s)) != os.path.normcase(HIER) or not os.path.isfile(s) or n in ('start.py', 'einrichten.py', 'aktualisieren.py') or os.environ.get('SE_NEU') == n: return
    art, paket = ('python_ton', 'torch') if n in ('hoeren.py', 'trennen.py', 'wortprobe.py') else ('python', 'cv2'); p = E[art]
    if importlib.util.find_spec(paket) is None and p and os.path.exists(p): sys.exit(subprocess.call([p, s, *sys.argv[1:]], env={**os.environ, 'SE_NEU': n}))


_hilfe(); _richtiges_python()


def sperre(ab, wie_viele=1):
    """Haelt ein Stueck von <arbeitsordner>/laeuft.lock, bis die Datei geschlossen wird oder das Skript endet. -> die Datei, oder None, wenn gerade ein anderes Skript es haelt.
    Byte 0 bis 63: eines fuer jedes Skript, das an einem Clip arbeitet. Byte 100: Einrichtung oder Update. So tauscht kein Update Dateien aus, mit denen gerade gerechnet wird."""
    if not os.path.isdir(WURZEL): return open(os.devnull)
    f = open(f'{WURZEL}/laeuft.lock', 'ab+')
    try:
        if os.name == 'nt': import msvcrt; f.seek(ab); msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, wie_viele)
        else: import fcntl; fcntl.lockf(f, fcntl.LOCK_EX | fcntl.LOCK_NB, wie_viele, ab)
        return f
    except OSError: f.close(); return None


def arbeitet(): return next((f for f in map(sperre, range(64)) if f), None)


LAEUFT = None if os.path.basename(sys.argv[0] or '') in ('start.py', 'einrichten.py', 'aktualisieren.py') else arbeitet()


def _suche(wunsch, liste):
    for q in ([wunsch] if wunsch else []) + liste:
        if os.path.exists(q): return q
    return None


SCHRIFT = _suche(E['schrift'], ['C:/Windows/Fonts/impact.ttf', '/System/Library/Fonts/Supplemental/Impact.ttf', '/usr/share/fonts/truetype/msttcorefonts/Impact.ttf', f'{WURZEL}/modelle/Anton-Regular.ttf'])
CHATFETT = _suche('', ['C:/Windows/Fonts/segoeuib.ttf', '/System/Library/Fonts/Supplemental/Arial Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'])
TITEL = _suche('', ['C:/Windows/Fonts/seguibl.ttf', '/System/Library/Fonts/Supplemental/Arial Black.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf']) or CHATFETT
CHATNORMAL = _suche(E['schrift_chat'], ['C:/Windows/Fonts/segoeui.ttf', '/System/Library/Fonts/Supplemental/Arial.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'])


def ordner(x):
    """Arbeitsverzeichnis eines Clips: ganzer Weg oder einfach der Name aus 03_Produktion."""
    q = next((q for q in (x, f'{PROD}/{x}') if os.path.isfile(os.path.join(q, 'schnitt.json'))), None)
    if q: return os.path.abspath(q)
    da = sorted(os.path.basename(os.path.dirname(d)) for d in glob.glob(f'{glob.escape(PROD)}/*/schnitt.json')); sys.exit(f"Kein Clip '{x}' gefunden (gesucht in {PROD}). Vorhanden: {', '.join(da) or 'noch keiner'}")


def ton_umgebung():
    """Vor transformers und demucs aufrufen. Diese Zusatzpakete braucht hier niemand, sie wuerden aber mitgeladen: das dauert, und Windows (Smart App
    Control) blockiert manchmal eine ihrer Dateien, dann startet gar nichts mehr. Mit None gelten sie als nicht vorhanden."""
    if E['hf_home']: os.environ.setdefault('HF_HOME', E['hf_home'])
    for m in ('torchaudio', 'torchcodec', 'torchvision', 'librosa'): sys.modules.setdefault(m, None)


def laenge(q):
    """Laenge einer Ton- oder Videodatei in Sekunden."""
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', q], capture_output=True, text=True, encoding='utf-8', errors='replace', check=True).stdout)


def bild(q, im, guete=86):
    """Bild speichern. cv2.imwrite scheitert unter Windows still, sobald ein Umlaut im Weg steht (C:/Users/Joerg mit oe), darum ueber den Speicher."""
    import cv2
    os.makedirs(os.path.dirname(os.path.abspath(q)), exist_ok=True); cv2.imencode(os.path.splitext(q)[1], im, [1, guete])[1].tofile(q)


def speichern(q, d):
    """schnitt.json schreiben: ein Eintrag je Zeile. So liest sie sich schnell, und jede Zeile laesst sich einzeln aendern."""
    z = lambda x: json.dumps(x, ensure_ascii=False)
    def feld(v):
        if isinstance(v, list) and v and isinstance(v[0], dict): return '[\n  ' + ',\n  '.join(map(z, v)) + '\n ]'
        if isinstance(v, dict) and v and all(isinstance(x, dict) for x in v.values()): return '{\n  ' + ',\n  '.join(f'{z(k)}: {z(x)}' for k, x in v.items()) + '\n }'
        return z(v)
    t = '{\n' + ',\n'.join(f' {z(k)}: {feld(v)}' for k, v in d.items()) + '\n}\n'
    with open(q, 'w', encoding='utf-8') as f: f.write(t)


def sound(name, s):
    """Weg zur Sounddatei: <name>.mp3/.wav/... im Soundordner, sonst der Originalname aus sfx.json. -> (weg, gemessen?)
    Die Zeiten in sfx.json gelten nur fuer genau die Datei, an der gemessen wurde (gleiche Groesse). Bei jeder anderen findet bauen.py Anfang und Anschlag selbst."""
    for q in [f'{MAT}/sfx/{name}{e}' for e in ('.mp3', '.wav', '.ogg', '.m4a', '.flac')] + [f"{MAT}/sfx/{s.get('datei', name)}"]:
        if os.path.isfile(q): return q, os.path.getsize(q) == s.get('groesse')
    return None, False


class Grafikkarte:
    """Nie zwei schwere Laeufe zugleich auf der Grafikkarte: wer sie hat, haelt eine Sperrdatei, alle anderen warten. Das Betriebssystem gibt sie beim Beenden von selbst frei.
    Programme, die die Sperre nicht kennen, zeigen mit einer Datei an, dass sie rechnen ("karte_belegt"). Auf sie warten wir nie ewig, siehe _fremd."""
    GEDULD, gewartet = 900, 0.0
    def __enter__(s):
        s.f = open(f'{WURZEL}/grafikkarte.lock', 'a+'); gemeldet = False
        while True:
            try:
                s.f.seek(0)
                if os.name == 'nt': import msvcrt; msvcrt.locking(s.f.fileno(), msvcrt.LK_NBLCK, 1)
                else: import fcntl; fcntl.flock(s.f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                if s._fremd(): s._frei(); Grafikkarte.gewartet += 1.5; raise OSError            # erst wieder freigeben, sonst warten beide aufeinander
                if gemeldet: print('Die Grafikkarte ist frei, es geht weiter', flush=True)
                return s
            except OSError:
                if not gemeldet: print('Warte auf die Grafikkarte, ein anderer Lauf ist noch dran', flush=True); gemeldet = True
                time.sleep(1.5)
    def _fremd(s):
        """Rechnet gerade ein Programm, das die Sperre nicht kennt? Jede seiner Dateien zaehlt nur 15 Minuten ab dem ersten Blick darauf, auch ueber mehrere Skripte hinweg: Nach einem
        Absturz bleibt sie liegen, und sonst wartete jedes Stueck wieder von vorn. Dazu wartet ein Skript insgesamt hoechstens 15 Minuten, sonst kaeme es neben einer langen Reihe nie dran."""
        da, t, p = {}, time.time(), f'{WURZEL}/grafikkarte.gesehen'
        for q in (q for m in E['karte_belegt'] for q in glob.glob(m)):
            try: da[f'{q}|{os.path.getmtime(q):.0f}'] = t
            except OSError: pass                         # gerade eben fertig geworden
        if not da: return False
        try: alt = json.load(open(p, encoding='utf-8'))
        except (OSError, ValueError): alt = {}
        neu = {k: min(alt.get(k, t), t) for k in da}
        try: neu == alt or json.dump(neu, open(p, 'w', encoding='utf-8'))
        except OSError: pass
        return s.gewartet < s.GEDULD and any(t - x < s.GEDULD for x in neu.values())
    def _frei(s):
        s.f.seek(0)
        if os.name == 'nt': import msvcrt; msvcrt.locking(s.f.fileno(), msvcrt.LK_UNLCK, 1)
        else: import fcntl; fcntl.flock(s.f, fcntl.LOCK_UN)
    def __exit__(s, *_): s._frei(); s.f.close()


def nvidia():
    """Steckt eine NVIDIA-Karte im Rechner? Ohne sie laeuft alles, nur Scharf- und Fluessigrechnen fallen weg."""
    try: return subprocess.run(['nvidia-smi', '-L'], capture_output=True, timeout=20).returncode == 0
    except (OSError, subprocess.TimeoutExpired): return False


def speicher():
    """(eingebauter, gerade freier) Arbeitsspeicher in GB. 0, wo das System es nicht verraet."""
    try:
        if os.name == 'nt':
            import ctypes
            class M(ctypes.Structure): _fields_ = [('l', ctypes.c_ulong), ('last', ctypes.c_ulong), *[(k, ctypes.c_ulonglong) for k in ('ganz', 'frei', 'a', 'b', 'c', 'd', 'e')]]
            m = M(); m.l = ctypes.sizeof(M); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.ganz / 2**30, m.frei / 2**30
        if os.path.exists('/proc/meminfo'): z = dict(x.split(':') for x in open('/proc/meminfo') if ':' in x); return tuple(int(z[k].split()[0]) / 2**20 for k in ('MemTotal', 'MemAvailable'))
        return os.sysconf('SC_PAGE_SIZE') * os.sysconf('SC_PHYS_PAGES') / 2**30, 0
    except (OSError, AttributeError, ValueError, KeyError): return 0, 0


def speicher_noetig(): return 3.5 if nvidia() else 6      # gemessen: so viel nimmt sich die Spracherkennung fuer ein bis zwei Minuten


def encoder(bit):
    """Grafikkarte zum Kodieren, wenn eine NVIDIA-Karte da ist, sonst Prozessor. Beides liefert dieselbe Qualitaet."""
    t = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'color=s=256x256:d=0.1', '-c:v', 'h264_nvenc', '-f', 'null', '-'], capture_output=True)
    if t.returncode == 0: return ['-c:v', 'h264_nvenc', '-preset', 'p5', '-profile:v', 'high', '-rc', 'vbr', '-b:v', str(bit), '-maxrate', str(int(bit * 1.4)), '-bufsize', str(bit * 2)]
    return ['-c:v', 'libx264', '-preset', 'medium', '-profile:v', 'high', '-b:v', str(bit), '-maxrate', str(int(bit * 1.4)), '-bufsize', str(bit * 2)]


def da(programm): return shutil.which(programm) is not None
