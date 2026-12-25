# Einrichtung

Einmal pro Computer, **20 bis 40 Minuten**, fast alles davon ist Laden. Claude macht alles, der Nutzer legt am Ende nur fünf Sounds ab. Kein Git, keine Administratorrechte, keine Anmeldung.

---

# Teil 1: So richtet Claude den Skill ein

Du machst das selbst, von vorn bis hinten. Der Nutzer ist oft kein Techniker: Er soll nichts herunterladen, nichts suchen und nichts entscheiden müssen. Vor jedem Schritt ein Satz in einfachen Worten, was jetzt passiert.

## 1. Nachsehen, was fehlt

Im Ordner `engine` dieses Skills:

```
python start.py
```

Der Befehl sagt genau, was auf diesem Computer schon da ist, was fehlt und wie viel zu laden ist. Gibt es noch kein Python, steht in [SKILL.md](SKILL.md#immer-zuerst-bei-jedem-clip), wie du es installierst. Nimm 3.12: Für die allerneuesten Fassungen gibt es den Rechenkern oft noch nicht, beide vertragen sich nebeneinander.

| Computer | Geht es? |
|---|---|
| Windows 10 oder 11 | ja, dort erprobt |
| Mac mit M-Prozessor, Linux | vorgesehen, aber **nicht erprobt**: das vorher sagen |
| Mac mit Intel-Prozessor | nein, den Rechenkern gibt es dafür nicht mehr |
| Platz auf der Platte | rund 10 GB. 5 GB werden geladen, ausgepackt sind es knapp 7 GB, der Rest ist für Clips |
| Arbeitsspeicher | am besten 16 GB. Die Spracherkennung braucht ein paar Minuten lang rund 3,5 GB davon, ohne NVIDIA-Karte rund 6 GB. Mit 8 GB geht es nur, wenn Browser und Spiele zu sind |
| NVIDIA-Grafikkarte | hilft, muss nicht. Ohne sie dauert ein Clip deutlich länger, und zwei Schritte entfallen: Facecams scharf und flüssig rechnen |

## 2. Alles einrichten

Ein Satz an den Nutzer, dann im **Hintergrund** starten:

> „Ich richte jetzt alles ein: rund 5 GB, ein Programm für Videos und die Modelle für Sprache und Gesichter. Kostenlos, alles liegt in deinem Ordner. Das dauert 20 bis 40 Minuten, du musst nichts tun.“

```
python einrichten.py --alles
```

Der Befehl legt die Ordner an, lädt nur, was wirklich fehlt, und baut zum Schluss aus einem Referenzvideo acht Sekunden neu, von der Spracherkennung bis zum fertigen MP4. Fertig ist es erst mit `SELBSTTEST BESTANDEN` und `ALLES BEREIT`. Bricht etwas ab: denselben Befehl noch einmal, Fertiges bleibt.

**Der Arbeitsordner** ist der Ordner, in dem die Sitzung läuft, also der, in dem `.claude/skills/` liegt. Dort landen Clips, Sounds, Programme und die fertigen Videos. Zwei Fälle meldet der Befehl von selbst und nennt die Lösung: Der Ordner liegt in OneDrive, iCloud oder Dropbox (dann wanderten 7 GB in die Cloud), oder er liegt so tief, dass Windows dort nicht alle Dateien anlegen kann. Beide Male nimmst du einen anderen und sagst dem Nutzer, wo seine Videos jetzt liegen:

```
python einrichten.py --alles --arbeitsordner "C:/Clips"
```

| Was geladen wird | Woher | Größe | Lizenz |
|---|---|---|---|
| ffmpeg (nur Windows) | gyan.dev, die Fassung, auf die ffmpeg.org verweist | 120 MB | GPL |
| torch, der Rechenkern | pytorch.org, passend zur Grafikkarte | 200 MB bis 3 GB | BSD |
| opencv, numpy, pillow, soundfile, transformers, demucs, yt-dlp, deno | pypi.org | 450 MB | frei |
| Whisper large-v3-turbo, Spracherkennung | huggingface.co | 1,6 GB | MIT |
| HTDemucs, trennt Stimme und Rest | huggingface.co | 80 MB | MIT |
| YuNet, findet Gesichter | OpenCV | 0,2 MB | MIT |
| Real-ESRGAN, macht Facecams scharf | GitHub | 5 und 64 MB | BSD-3 |
| RIFE 4.25, macht Facecams flüssig | GitHub | 24 MB | MIT |

Jede Modelldatei wird mit ihrer Prüfsumme verglichen. Einzeln gehen die Schritte auch: `--arbeitsordner <ordner>`, `--laden`, `--test`.

## 3. Dem Nutzer sagen, was noch fehlt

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

Sie stehen in `~/.streamer-edit.json` im Benutzerordner, nicht im Skill. Was fehlt, nimmt den Standard. Die ersten drei gehen auch direkt: `python einrichten.py --kerne 2 --sprache english --aktualisieren fragen`.

| Schlüssel | Bedeutung |
|---|---|
| `kerne` | so viele Teile rendern gleichzeitig. Wird der Rechner zäh: 1 |
| `sprache` | Sprache der Clips: `german`, `english`, `turkish` und so weiter. Für einen einzelnen Clip `--sprache english` hinter `vorbereiten.py` |
| `aktualisieren` | `selbst` (Standard): vor jedem Clip nachsehen und eine neue Fassung gleich holen. `fragen`: erst Bescheid sagen. `nie`: gar nicht nachsehen |
| `musik` | `"wechsel"` (Standard), `{"track": "veridis_quo"}` für immer denselben, `null` für keine |
| `schaerfer_art` | `"schnell"` (Standard) oder `"fein"`: rund zehnmal so lange, Augen und Haare etwas genauer |
| `schaerfer_pause` | `[30, 8]` heißt: nach 30 s Rechnen 8 s Pause für die Grafikkarte. Wird sie heiß oder stürzt der Rechner ab, die Pause vergrößern |
| `arbeitsordner` | Ablage für alles |
| `python`, `python_ton` | eigene Umgebungen, falls schon welche da sind (Bild, Ton) |
| `yunet`, `realesrgan_schnell`, `realesrgan`, `rife`, `hf_home`, `demucs_ordner`, `whisper` | eigene Ablageorte der Modelle |
| `karte_belegt` | Dateimuster anderer Programme, auf die beim Rechnen gewartet wird (je Datei höchstens 15 Minuten) |

Schrift, Farben, Sounds, Zoom und eigene Regeln stehen **nicht** hier, sondern in `mein-stil.json`: siehe SKILL.md, „Eigener Stil“.

## Updates

Vor jedem Clip sieht der Skill auf GitHub nach, ob es eine neue Fassung gibt, und holt sie von selbst. Übertragen wird dabei nichts, es wird nur eine kleine Datei gelesen. Von Hand geht es auch:

```
python aktualisieren.py              gibt es etwas Neues, und was?
python aktualisieren.py --holen      laden. Die alte Fassung wird vorher ganz gesichert
python aktualisieren.py --zurueck    die alte wieder einsetzen. Danach wird vor jedem Update gefragt
```

Ein Update ersetzt den Ordner des Skills, jede Datei wird vorher mit ihrer Prüfsumme verglichen. Eigener Stil, Sounds, Musik, Clips und Einstellungen liegen außerhalb und bleiben unberührt. Hat jemand die Dateien des Skills selbst geändert, wird nichts von selbst ersetzt, sondern erst gefragt.

Wer lieber selbst entscheidet: `python einrichten.py --aktualisieren fragen`. Der Preis dafür, dass alles von selbst aktuell bleibt: Man vertraut dem GitHub-Konto, von dem der Skill kommt, so wie bei jeder App, die sich selbst aktualisiert.

## Fehlermeldungen

| Meldung oder Problem | Was tun |
|---|---|
| `NICHT EINGERICHTET`, `ES FEHLT NOCH`, `No module named …` | `python einrichten.py --alles` holt alles, was fehlt |
| `Python was not found`, der Microsoft Store geht auf | es gibt noch kein Python, siehe [SKILL.md](SKILL.md#immer-zuerst-bei-jedem-clip) |
| `DIE EINRICHTUNG LAEUFT GERADE SCHON` | warten, nicht noch einmal starten |
| `DLL load failed while importing cv2` | dem Windows fehlen die Medienteile (Windows N). Einstellungen, System, Optionale Features, „Media Feature Pack“ hinzufügen, neu starten |
| `WinError 4551`, „Eine Anwendungssteuerungsrichtlinie hat diese Datei blockiert“ | Der Windows-Schutz „Smart App Control“ kennt eine Datei noch nicht. **Den Schutz nie abschalten und das auch nie empfehlen**, er lässt sich danach nicht einfach wieder einschalten. Erst prüfen, ob Internet da ist (Windows fragt online nach), dann in ein paar Stunden noch einmal. Hilft das nicht, das blockierte Paket in einer etwas älteren Fassung nehmen: `"<python aus den Einstellungen>" -m pip install "<paket>==<ältere Nummer>"` |
| `Die Spracherkennung ist gescheitert` | der Grund steht darunter und ganz in `arbeit/hoeren.log`. `out of memory`: Browser, Spiele und OBS schließen, dann denselben Befehl noch einmal |
| `ACHTUNG: nur … GB Arbeitsspeicher frei` | der Lauf geht weiter, kann aber sehr lange dauern. Besser Browser und Spiele schließen und neu starten |
| `Download gescheitert` | der Skill hat yt-dlp dabei schon selbst erneuert. Stimmt der Link, und gibt es den Clip noch? Sonst das MP4 herunterladen lassen und den Dateiweg statt des Links angeben |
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
