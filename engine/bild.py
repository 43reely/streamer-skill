"""Holt Material fuer das untere Feld und fuer Aufkleber. Nur Standardbibliothek plus Pillow.

  python bild.py wiki "<Seitentitel>" <zielordner> [de|en]     alle Fotos einer Wikipedia-Seite (Personen, Orte, Autos, Tiere ...), dazu QUELLEN.txt
  python bild.py logo <spotify|twitch|youtube|...> <ziel.png> [farbe ohne #]     Markenlogo (Simple Icons ueber Iconify), 900 px
  python bild.py cover "<Kuenstler Album>" <zielordner> [anzahl]     echte Album- und Single-Cover (Apple Music Suche, 1000 px)
  python bild.py film "<Titel>" <zielordner>                   Plakat zu Film oder Serie (IMDb)
  python bild.py spiel "<Titel>" <zielordner>                  Spiele-Artwork, breit (Steam), sonst das Cover (IMDb)

Danach IMMER ansehen: richtige Person, richtiges Motiv, scharf genug (mindestens 1080 px breit fuer das untere Feld)?
"""
import io, json, os, re, shutil, subprocess, sys, urllib.error, urllib.parse, urllib.request
import basis      # als Erstes: nimmt das richtige Python, findet ffmpeg, stellt Umlaute ein
from PIL import Image

UA = {'User-Agent': 'Mozilla/5.0'}


def hol(u): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=20).read()


def wiki(titel, ziel, sprache='de'):
    os.makedirs(ziel, exist_ok=True); d = json.loads(hol(f'https://{sprache}.wikipedia.org/api/rest_v1/page/media-list/{urllib.parse.quote(titel.replace(" ", "_"), safe="")}')); n = 0
    for i in d.get('items', []):
        s = (i.get('srcset') or [{}])[-1].get('src')
        if not s or not re.search(r'\.jpe?g', i['title'], re.I): continue
        try: im = Image.open(io.BytesIO(hol('https:' + s if s.startswith('//') else s))).convert('RGB')
        except Exception as e: print('ging nicht:', i['title'], e); continue
        if im.width < 900: continue                                       # zu klein fuer das untere Feld
        if n == 12: break
        n += 1; q = os.path.join(ziel, f'{re.sub(r"[^a-z0-9]+", "_", titel.lower()).strip("_")}_{n}.jpg'); im.save(q, quality=93); print(q, im.size, '|', i['title'])
        open(os.path.join(ziel, 'QUELLEN.txt'), 'a', encoding='utf-8').write(f'{os.path.basename(q)}: Wikimedia Commons, {i["title"]} (Lizenz auf der Dateiseite)\n')
    if not n: print('Kein Foto auf der Seite. Anderen Titel (genau wie in der Wikipedia-Adresse) oder "en" versuchen.')


def speichern(url, ziel, name, quelle):
    os.makedirs(ziel, exist_ok=True); im = Image.open(io.BytesIO(hol(url))).convert('RGB'); q = os.path.join(ziel, re.sub(r'[^a-z0-9]+', '_', name.lower()).strip('_')[:60] + '.jpg'); im.save(q, quality=93); print(q, im.size, '|', name)
    open(os.path.join(ziel, 'QUELLEN.txt'), 'a', encoding='utf-8').write(f'{os.path.basename(q)}: {quelle}\n')


def apple(wort, ziel, art, n):
    L = json.loads(hol(f'https://itunes.apple.com/search?term={urllib.parse.quote(wort)}&country=de&entity={art}&limit={n}'))['results']
    if not L: print(f'Nichts gefunden zu "{wort}". Kuerzer suchen (nur Kuenstler, nur Titel) oder die englische Schreibweise nehmen')
    for r in L:
        speichern(re.sub(r'/\d+x\d+bb', '/1000x1000bb', r['artworkUrl100']), ziel, f"{r['artistName']} {r.get('collectionName') or r.get('trackName')}", 'Apple Music / iTunes')


def imdb(wort, ziel, arten):
    """Plakate zu Filmen, Serien und Spielen, dieselbe Suche wie im Suchfeld von IMDb. -> Anzahl"""
    d = json.loads(hol(f"https://v3.sg.media-imdb.com/suggestion/x/{urllib.parse.quote(wort.lower(), safe='')}.json?includeVideos=0")).get('d', []); L = [r for r in d if r.get('i') and r.get('qid') in arten][:2]
    for r in L: speichern(re.sub(r'\._V1_.*\.(\w+)$', r'._V1_UX1400_.\1', r['i']['imageUrl']), ziel, f"{r['l']} {r.get('y', '')}", f"IMDb, {r['id']}")
    return len(L)


def steam(wort, ziel):
    L = json.loads(hol(f'https://store.steampowered.com/api/storesearch/?term={urllib.parse.quote(wort)}&cc=de&l=german'))['items'][:2]
    if not L and not imdb(wort, ziel, ('videoGame',)): print(f'Nichts gefunden zu "{wort}". Ein Bild von der Website des Spiels nehmen und die Quelle nach QUELLEN.txt schreiben')      # Rocket League, Fortnite und Minecraft gibt es nicht auf Steam
    for r in L:
        try: speichern(f"https://cdn.cloudflare.steamstatic.com/steam/apps/{r['id']}/library_hero.jpg", ziel, r['name'], f"Steam, App {r['id']}")
        except Exception as e: print('ging nicht:', r['name'], e)


def browser():
    """Ein Chromium-Browser zeichnet das Logo (SVG) als PNG."""
    q = [f'{r}/{x}' for r in (os.environ.get('PROGRAMFILES', 'C:/Program Files'), os.environ.get('PROGRAMFILES(X86)', 'C:/Program Files (x86)'), os.environ.get('LOCALAPPDATA', '')) for x in ('Google/Chrome/Application/chrome.exe', 'Microsoft/Edge/Application/msedge.exe')]
    q += ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'] + [shutil.which(x) or '' for x in ('google-chrome', 'chromium', 'chromium-browser', 'msedge')]
    return next((x for x in q if x and os.path.exists(x)), None) or sys.exit('Fuer Logos wird Chrome, Edge oder Chromium gebraucht')


def main():
    a = sys.argv[1:]
    if len(a) < 3 or a[0] not in ('wiki', 'logo', 'cover', 'film', 'spiel'): sys.exit(__doc__)
    if a[0] == 'wiki': wiki(*a[1:4])
    elif a[0] == 'cover': apple(a[1], a[2], 'album', int(a[3]) if len(a) > 3 else 3)
    elif a[0] == 'film': imdb(a[1], a[2], ('movie', 'tvSeries', 'tvMiniSeries', 'tvMovie')) or print(f'Nichts gefunden zu "{a[1]}". Den englischen Titel versuchen')
    elif a[0] == 'spiel': steam(a[1], a[2])
    elif a[0] == 'logo':
        import tempfile
        svg = hol(f'https://api.iconify.design/simple-icons/{a[1]}.svg?height=900' + (f'&color=%23{a[3]}' if len(a) > 3 else '')); t = os.path.join(tempfile.gettempdir(), 'logo.html'); z = os.path.abspath(a[2])
        open(t, 'wb').write(b'<style>html,body{margin:0;background:transparent}</style>' + svg)
        subprocess.run([browser(), '--headless', '--disable-gpu', '--default-background-color=00000000', f'--screenshot={z}', '--window-size=900,900', t], check=True, capture_output=True); print(z)


if __name__ == '__main__':
    try: main()
    except urllib.error.HTTPError as x: sys.exit(f'{sys.argv[2]}: gibt es dort nicht ({x.code}). Schreibweise pruefen: Seitentitel genau wie in der Wikipedia-Adresse, Logos klein geschrieben' if x.code == 404 else f'Die Seite antwortet nicht richtig ({x.code}), spaeter noch einmal versuchen')
    except urllib.error.URLError as x: sys.exit(f'Keine Verbindung: {x.reason}')
