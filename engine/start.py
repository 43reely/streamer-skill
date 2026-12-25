"""Immer zuerst, vor jedem Clip. Ein Befehl, ein paar Sekunden:

  python start.py

1. Gibt es auf GitHub eine neuere Fassung? Dann holt er sie, und ab sofort gilt die neue. Eigener Stil, Sounds, Musik und Clips bleiben, wie sie sind.
2. Ist alles da, was der Skill braucht (ffmpeg, Python-Pakete, Modelle)? Kleines laedt er gleich nach, fuer Grosses nennt er den einen Befehl dafuer.
3. Zeigt, was der Nutzer sich als eigenen Stil gemerkt hat.

Weiter geht es erst, wenn ALLES BEREIT dasteht. vorbereiten.py prueft 1 und 2 noch einmal von selbst, falls das hier vergessen wurde.
"""
import json, os, subprocess, sys
import basis

if sys.version_info < (3, 11):                                                   # altes Python erwischt: mit dem eigenen des Skills weiter, wenn es schon da ist
    if basis.E['python'] and os.path.exists(basis.E['python']): sys.exit(subprocess.call([basis.E['python'], os.path.abspath(__file__), *sys.argv[1:]]))
    sys.exit(f'Dieses Python ist {sys.version.split()[0]}, gebraucht wird 3.12. Installiere es jetzt selbst, wie das geht, steht in SKILL.md unter "Immer zuerst". Danach start.py mit dem neuen Python noch einmal')
import aktualisieren, einrichten

GROSS = 150                                                                     # MB: bis hierhin wird gleich nachgeladen, darueber im Hintergrund (Claude bricht lange Befehle sonst ab)


def fassung(immer=False):
    """Neueste Fassung holen. Kam eine, laeuft derselbe Befehl gleich mit den neuen Dateien noch einmal von vorn."""
    text, neu = aktualisieren.nachsehen(immer)
    if immer or neu or 'NEUE FASSUNG' in text: print(text, flush=True)
    if neu:
        print(f'\nDIE ANLEITUNG IST NEU: Lies jetzt {aktualisieren.SKILL.replace(chr(92), "/")}/SKILL.md noch einmal ganz und arbeite danach. Der Befehl laeuft schon mit der neuen Fassung weiter.\n', flush=True)
        sys.exit(subprocess.call([sys.executable, *sys.argv], env={**os.environ, 'SE_FRISCH': '1'}))


def anweisung(L, mb):
    """Was Claude tun soll, wenn etwas Grosses fehlt. So genau, dass auch ohne EINRICHTUNG.md nichts schiefgeht."""
    ort = basis.WURZEL if einrichten.angelegt() else einrichten.vorschlag() or basis.WURZEL; was = ', '.join(x[0] for x in L); gb = f'{mb / 1000:.1f}'.replace('.', ',')
    if einrichten.unmoeglich(): return einrichten.unmoeglich() + '. Sag das dem Nutzer'
    if not basis.sperre(100): return f'DIE EINRICHTUNG LAEUFT GERADE SCHON. Nicht noch einmal starten, einfach warten, bis sie fertig ist. Es fehlt noch: {was}'
    wohin = einrichten.zu_lang(ort) or (f'{ort} wird mit der Cloud abgeglichen, dort wuerden rund 7 GB hochgeladen. Einen Ordner ausserhalb nehmen, zum Beispiel C:/Clips' if einrichten.wolke(ort) and not einrichten.angelegt() else '')
    if wohin: return f'ES FEHLT NOCH: {was}\n{wohin}.\nSag das dem Nutzer, dann im Hintergrund starten:  python einrichten.py --alles --arbeitsordner "C:/Clips"'
    vorher = ''.join(f'     Davor noch {w}:  {b}\n' for w, b in einrichten.erst_noch())
    return (f'{"ES FEHLT NOCH" if einrichten.angelegt() else "DIESER COMPUTER IST NOCH NICHT EINGERICHTET. Es fehlt"}: {was}\n'
            f'Das erledigst du jetzt selbst, der Nutzer muss nichts herunterladen und nichts wissen:\n'
            f'  1. Sag ihm in einem Satz, was kommt: rund {gb} GB, alles kostenlos, alles in {ort}, {"je nach Internet 20 bis 40 Minuten" if mb > 1500 else "ein paar Minuten"}. Danach machst du gleich mit seinem Clip weiter.\n'
            f'{vorher}  2. Im Hintergrund starten:  python einrichten.py --alles\n'
            f'  3. Endet das mit ALLES BEREIT, geht es mit dem Clip weiter. Hakt etwas, steht die Abhilfe in EINRICHTUNG.md unter Fehlermeldungen.')


def vollstaendig():
    """Ist alles da? Kleines wird gleich nachgeladen. -> True, wenn der Skill arbeiten kann"""
    L = einrichten.fehlt(); mb = sum(x[1] for x in L)
    if not L: return True
    if mb > GROSS or not einrichten.angelegt(): print(anweisung(L, mb), flush=True); return False
    print(f"Es fehlt: {', '.join(x[0] for x in L)}. Wird jetzt nachgeladen (rund {max(1, round(mb))} MB)", flush=True)
    if not einrichten.holen(): return False
    L = einrichten.fehlt(); schlimm = [x[0] for x in L if x[2]]
    if schlimm: print(f"DAS GING NICHT, es fehlt weiter: {', '.join(schlimm)}. Der Grund steht darueber, die Abhilfe in EINRICHTUNG.md unter Fehlermeldungen", flush=True)
    elif L: print(f"Nicht geladen: {', '.join(x[0] for x in L)}. Es geht auch so, der naechste Lauf versucht es wieder", flush=True)
    else: print('Nachgeladen, jetzt ist alles da', flush=True)
    return not schlimm


def vor_dem_clip():
    """Ganz oben in vorbereiten.py: Auch wer start.py vergisst, arbeitet mit der neuesten Fassung und mit allem, was dazugehoert."""
    if os.environ.get('SE_TEST'): return                                          # der Selbsttest gehoert zur Einrichtung
    fassung()
    if not vollstaendig(): sys.exit(1)


def stil():
    q = f'{basis.WURZEL}/mein-stil.json'; d = json.load(open(q, encoding='utf-8')) if os.path.exists(q) else {}
    L = [f'  {k} = {json.dumps(v, ensure_ascii=False)}' for k, v in d.items() if k not in ('_hinweis', 'regeln')] + [f'  Regel: {r}' for r in d.get('regeln', [])]
    return 'Eigener Stil des Nutzers, geht allem im Skill vor:\n' + '\n'.join(L) if L else 'Eigener Stil: noch keiner, es gilt der Standard'


def main():
    if '-h' in sys.argv or '--help' in sys.argv: return print(__doc__)
    fassung(True)
    if not vollstaendig(): sys.exit(1)
    print('Programme und Modelle: alles da'); f5, _, mu = einrichten.listen()
    if f5: print(f"Sounds: es fehlen {', '.join(f5)}. Das Video entsteht auch ohne, aber sag dem Nutzer, dass er sie noch holen kann: {basis.MAT}/sfx/LIES MICH.txt")
    if len(mu) > 4: print(f'Hintergrundmusik: noch keine da, die Liste steht in {basis.MAT}/musik/LIES MICH.txt')
    print(stil()); print('\nALLES BEREIT. Weiter mit:  python vorbereiten.py <kurzer-name> "<clip-link>"')


if __name__ == '__main__': main()
