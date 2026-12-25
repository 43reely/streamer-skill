# Einrichtung

Einmal pro Computer, **20 bis 40 Minuten**, fast alles davon ist Laden. Claude macht es, der Nutzer stimmt zu und legt am Ende fünf Sounds ab. Kein Git, keine Administratorrechte, keine Anmeldung.

---

# Teil 1: So richtet Claude den Skill ein

Reihenfolge einhalten, nichts überspringen. Alle Befehle im Ordner `engine` dieses Skills ausführen. Der Nutzer ist oft kein Techniker: vor jedem Schritt ein Satz in einfachen Worten, was jetzt passiert.

## 1. Passt der Computer?

| Was | Nötig | Bemerkung |
|---|---|---|
| Windows 10 oder 11 | ja | dort erprobt. Mac und Linux sind vorgesehen, aber **nicht erprobt**: das vorher sagen |
| rund 10 GB frei | ja | 5 GB werden geladen, ausgepackt sind es knapp 7 GB, der Rest ist Platz für Clips. Alles liegt im Arbeitsordner, nichts davon auf einem anderen Laufwerk |
| 16 GB Arbeitsspeicher | empfohlen | die Spracherkennung braucht ein paar Minuten lang rund 3,5 GB davon, ohne NVIDIA-Karte rund 6 GB. Mit 8 GB geht es nur, wenn Browser und Spiele zu sind |
| NVIDIA-Grafikkarte | nein | ohne sie dauert ein Clip deutlich länger, und zwei Schritte entfallen: Facecams scharf und flüssig rechnen. Alles andere ist gleich |
| Git | nein | wird nirgends gebraucht |

## 2. Python ab 3.11

```
python --version
```

Kommt nichts, eine ältere Zahl oder der Microsoft Store auf: den Nutzer fragen, dann

```
winget install -e --id Python.Python.3.12
```

Das offene Fenster kennt den neuen Befehl noch nicht. Bis zum Neustart den vollen Weg nehmen: `& "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe" einrichten.py`. Mac: `brew install python@3.12 ffmpeg`. Linux: `sudo apt install python3 python3-venv ffmpeg`.

## 3. Arbeitsordner festlegen

Dort landen Clips, Sounds, Programme und die fertigen Videos. **Es ist der Ordner, in dem die Sitzung läuft**, also der, in dem `.claude/skills/` liegt. `python einrichten.py` schlägt ihn selbst vor.

```
python einrichten.py --arbeitsordner "C:/Clips"
```

Das legt nur Ordner an und zeigt, was noch fehlt und wie groß es ist. Geladen wird noch nichts. Liegt der Ordner in OneDrive, iCloud oder Dropbox, warnt der Befehl: dann besser einen anderen nehmen, sonst wandern 7 GB in die Cloud. Liegt er sehr tief (mehr als 90 Zeichen im Weg), bricht der Befehl ab, weil Windows dort nicht alle Dateien anlegen kann: dann einen Ordner weiter oben nehmen, zum Beispiel `C:/Clips`, und die Sitzung dort neu öffnen.

## 4. Laden, aber erst fragen

Sag dem Nutzer, was kommt und wie viel, und warte auf sein Ja:

> „Ich lade jetzt rund 5 GB: ein Programm für Videos, eine eigene Python-Umgebung und die Modelle für Spracherkennung, Gesichter, Schärfe und flüssige Bilder. Alles kostenlos, alles landet in deinem Ordner und geht mit ihm auch wieder weg. Passt das?“

```
python einrichten.py --laden
```

Das dauert je nach Leitung 5 bis 30 Minuten, also **im Hintergrund starten**. Abgebrochen? Denselben Befehl noch einmal, Fertiges bleibt. Jede Modelldatei wird mit ihrer Prüfsumme verglichen.

| Was | Woher | Größe | Lizenz |
|---|---|---|---|
| ffmpeg (nur Windows) | gyan.dev, die Fassung, auf die ffmpeg.org verweist | 120 MB | GPL |
| torch, der Rechenkern | pytorch.org, passend zur Grafikkarte | 200 MB bis 3 GB | BSD |
| opencv, numpy, pillow, soundfile, transformers, demucs, yt-dlp | pypi.org | 400 MB | frei |
| Whisper large-v3-turbo, Spracherkennung | huggingface.co | 1,6 GB | MIT |
| HTDemucs, trennt Stimme und Rest | Meta | 80 MB | MIT |
| YuNet, findet Gesichter | OpenCV | 0,2 MB | MIT |
| Real-ESRGAN, macht Facecams scharf | GitHub | 5 und 64 MB | BSD-3 |
| RIFE 4.25, macht Facecams flüssig | GitHub | 24 MB | MIT |

## 5. Selbsttest

```
python einrichten.py --test
```

Baut aus einem Referenzvideo acht Sekunden neu, von der Spracherkennung bis zum fertigen MP4. Dauert 1 bis 5 Minuten, ohne NVIDIA-Karte bis zu 10, und muss mit `SELBSTTEST BESTANDEN` enden. Erst dann ist es fertig eingerichtet.

## 6. Dem Nutzer sagen, was noch fehlt

Sounds und Musik darf der Skill nicht mitliefern, sie gehören jemandem. Sag es genau so konkret:

> „Fertig eingerichtet. Es fehlen nur noch ein paar Sounds, die du dir selbst holst. Fünf reichen für den Anfang: **intro, vineboom, wink, weiss, pop**. Speichere sie unter genau diesen Namen als mp3 in **<Arbeitsordner>/02_Material/sfx**. In der Datei LIES MICH.txt dort stehen alle Namen mit Link. Für die leise Hintergrundmusik gibt es dieselbe Liste in **02_Material/musik**. Danach reicht: *Benutz den Streamer-Skill und mach aus diesem Link einen Clip*, und dein Link.“

`python einrichten.py` zeigt jederzeit, was da ist und was fehlt. Fehlt ein Sound, wird das Video trotzdem gebaut: Rote Blitze nehmen dann den Vine Boom, grüne das Bing, alles andere bleibt still.

---

# Teil 2: Zum Nachschlagen

## Die Ordner

| Ordner | Inhalt |
|---|---|
| **`04_Fertig`** | **hier liegen die fertigen Videos** |
| `00_Eingang` | selbst heruntergeladene Clips |
| `02_Material/sfx`, `/musik`, `/bilder` | Sounds, Hintergrundmusik, eigene Bilder |
| `03_Produktion/<name>` | Arbeitsdateien, je Clip ein Ordner von 0,2 bis 1,5 GB. Ist das Video abgenommen, macht `python fertig.py <name> --aufraeumen` ihn wieder klein. Original, Plan und Video bleiben |
| `modelle`, `programme` | Modelle, Python, ffmpeg |
| `mein-stil.json` | der eigene Stil. Bleibt bei jedem Update, wie er ist |

## Einstellungen

Sie stehen in `~/.streamer-edit.json` im Benutzerordner, nicht im Skill. Was fehlt, nimmt den Standard. Die ersten drei gehen auch direkt: `python einrichten.py --kerne 2 --sprache english --aktualisieren selbst`.

| Schlüssel | Bedeutung |
|---|---|
| `kerne` | so viele Teile rendern gleichzeitig. Wird der Rechner zäh: 1 |
| `sprache` | Sprache der Clips: `german`, `english`, `turkish` und so weiter. Für einen einzelnen Clip `--sprache english` hinter `vorbereiten.py` |
| `aktualisieren` | `fragen` (Standard), `selbst` oder `nie` |
| `musik` | `"wechsel"` (Standard), `{"track": "veridis_quo"}` für immer denselben, `null` für keine |
| `schaerfer_art` | `"schnell"` (Standard) oder `"fein"`: rund zehnmal so lange, Augen und Haare etwas genauer |
| `schaerfer_pause` | `[30, 8]` heißt: nach 30 s Rechnen 8 s Pause für die Grafikkarte. Wird sie heiß oder stürzt der Rechner ab, die Pause vergrößern |
| `arbeitsordner` | Ablage für alles |
| `python`, `python_ton` | eigene Umgebungen, falls schon welche da sind (Bild, Ton) |
| `yunet`, `realesrgan_schnell`, `realesrgan`, `rife`, `hf_home`, `demucs_ordner`, `whisper` | eigene Ablageorte der Modelle |
| `karte_belegt` | Dateimuster anderer Programme, auf die beim Rechnen gewartet wird (je Datei höchstens 15 Minuten) |

Schrift, Farben, Sounds, Zoom und eigene Regeln stehen **nicht** hier, sondern in `mein-stil.json`: siehe SKILL.md, „Eigener Stil“.

## Updates

Einmal am Tag sieht `vorbereiten.py` nach, ob es eine neue Fassung gibt, und sagt Bescheid. Übertragen wird dabei nichts, es wird nur eine kleine Datei gelesen.

```
python aktualisieren.py              gibt es etwas Neues, und was?
python aktualisieren.py --holen      laden. Die alte Fassung wird vorher ganz gesichert
python aktualisieren.py --zurueck    die alte wieder einsetzen
```

Ein Update ersetzt den Ordner des Skills. Eigener Stil, Sounds, Musik, Clips und Einstellungen liegen außerhalb und bleiben unberührt. Hat jemand die Dateien des Skills selbst geändert, meldet sich der Befehl vorher und legt die geänderte Fassung beiseite.

## Fehlermeldungen

| Meldung oder Problem | Was tun |
|---|---|
| `Einrichtung fehlt` | `python einrichten.py` sagt, was fehlt, `--laden` holt es |
| `WinError 4551`, „Eine Anwendungssteuerungsrichtlinie hat diese Datei blockiert“ | Der Windows-Schutz „Smart App Control“ kennt eine Datei noch nicht. **Den Schutz nie abschalten und das auch nie empfehlen**, er lässt sich danach nicht einfach wieder einschalten. Erst prüfen, ob Internet da ist (Windows fragt online nach), dann in ein paar Stunden noch einmal. Hilft das nicht, das blockierte Paket in einer etwas älteren Fassung nehmen: `"<python aus den Einstellungen>" -m pip install "<paket>==<ältere Nummer>"` |
| `Die Spracherkennung ist gescheitert` | der Grund steht darunter und ganz in `arbeit/hoeren.log`. `out of memory`: Browser, Spiele und OBS schließen, dann denselben Befehl noch einmal |
| `ACHTUNG: nur … GB Arbeitsspeicher frei` | der Lauf geht weiter, kann aber sehr lange dauern. Besser Browser und Spiele schließen und neu starten |
| `Download gescheitert` | `"<python>" -m pip install -U "yt-dlp[default]"`. Sonst das MP4 selbst herunterladen und den Dateiweg statt des Links angeben |
| `Kein Chat verfuegbar` | die Aufzeichnung des Streams ist gelöscht oder es ist kein Twitch-Clip. Alles läuft weiter, der Witz muss dann aus Bild und Ton kommen |
| `Stelle im Stream nicht gefunden` | wie oben, dann gehen auch `--davor` und `--danach` nicht |
| `Mehr aus dem Stream zu holen hat nicht geklappt` | die Aufzeichnung ist weg oder dort stummgeschaltet, das macht Twitch bei Musik. Es geht mit dem Clip weiter, sein Ton stimmt |
| `Sound ... fehlt`, `Hintergrundmusik fehlt` | nur ein Hinweis, das Video entsteht ohne |
| `torch benutzt die Grafikkarte nicht` | die Abhilfe steht direkt darunter: ein neuer Grafiktreiber oder ein Befehl |
| `Warte auf die Grafikkarte` | ein anderer Lauf dieses Skills rechnet noch. Sobald er fertig ist, geht es von allein weiter, nichts löschen |
| der erste Lauf nach dem Einschalten ist sehr langsam | normal: Windows lädt den Rechenkern einmal von der Platte, das dauert bis zu zwei Minuten |
| der Rechner wird zäh oder laut | `python einrichten.py --kerne 1` |
| der Rechner stürzt beim Rechnen ab | `schaerfer_pause` auf `[15, 15]`, danach denselben Befehl noch einmal: Fertiges bleibt |
| Cam, Person oder Aufbau falsch erkannt | [referenzen/FAELLE.md](referenzen/FAELLE.md), „Wenn die Erkennung danebenliegt“ |

## Ganz wieder entfernen

Den Arbeitsordner löschen und im Benutzerordner die Datei `.streamer-edit.json`. Vorher `04_Fertig` retten.

## Recht, kurz und ehrlich

- **Clips** gehören dem Streamer. Viele erlauben Clip-Kanäle ausdrücklich, manche nur mit Nennung, manche gar nicht. Vorher nachsehen oder fragen und den Streamer immer im Text nennen.
- **Bekannte Songs** können auf YouTube, TikTok und Instagram erkannt werden. Dann wird stummgeschaltet, gesperrt, oder das Video verdient nichts. Der Ausweg steht in [referenzen/MUSIK-UND-SOUNDS.md](referenzen/MUSIK-UND-SOUNDS.md).
- **Fotos:** `bild.py` schreibt zu jedem Bild die Quelle nach `material/QUELLEN.txt`. Verlangt die Lizenz eine Nennung, gehört sie in den Text zum Video.
- **Nichts geht von allein online.** Der Skill endet mit einer Videodatei.
