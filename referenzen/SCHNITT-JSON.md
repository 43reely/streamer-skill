# schnitt.json: der Schnittplan, jedes Feld

`vorbereiten.py` legt einen Entwurf an, der sich sofort bauen lässt. Du überarbeitest ihn, `fertig.py` baut ihn. Fünf fertige Pläne zum Nachlesen liegen bei den [Referenzvideos](videos/), zum Beispiel [traum](videos/traum/schnitt.json).

## Die eine Regel zu Zeiten

**Alle Zeiten in dieser Datei sind Sekunden im Originalclip.** Schneidest du etwas heraus, musst du nichts umrechnen: Untertitel, Blitze und Bilder rutschen von selbst mit, Cam und Spiel bleiben immer synchron. Liegt etwas in einer herausgeschnittenen Stelle, verschwindet es.

Im **fertigen** Video zählen nur die Zeiten in `bilder.jpg`, `bogen.jpg`, in den Meldungen und bei `python bauen.py <name> --bilder 1.2,3.4` (einzelne Bilder ansehen).

Bereiche werden als `[x, y, breite, höhe]` in Pixeln des Originals angegeben, gezählt von links oben. Das Original ist meist 1920 x 1080. **Ablesen lassen sie sich in `arbeit/raster.jpg`:** Dort liegt ein Gitter mit den echten Pixelwerten über dem Bild, umrechnen muss man nichts.

## Ein vollständiges kleines Beispiel

```json
{
 "name": "rohat-traum",
 "link": "https://www.twitch.tv/...",
 "witz": "Sie erzählt ernst von ihrem Traum, er macht ihn mit einem Wort kaputt: 'Outshallah', 21,4 s.",
 "cams": {
  "sie": {"rect": [648, 74, 636, 460], "zoom": 1.1, "farbe": "gelb"},
  "er":  {"rect": [0, 74, 640, 460], "zoom": 1.0, "farbe": "weiss"}
 },
 "szenen": [
  {"von": 0, "bis": 18.2, "modus": "call", "naht": 960, "oben": "er", "unten": "sie"},
  {"von": 18.2, "bis": 30, "modus": "call", "naht": 960, "oben": "sie", "unten": "er", "zoom_unten": 1.2}
 ],
 "teile": [[2.1, 9.4], [10.0, 26.8]],
 "worte": [
  {"von": 2.1, "bis": 2.7, "text": "MEIN TRAUM", "wer": "sie"},
  {"von": 20.6, "bis": 21.4, "text": "OUTSHALLAH", "wer": "er", "px": 156}
 ],
 "blitze": [{"t": 21.4, "art": "rot"}],
 "zoom": [{"von": 18.4, "bis": 21.6, "auf": 1.08}],
 "musik": {"track": "intervallo_ii", "teil": "streicher", "von": 111.65, "abstand": 25, "grund": "nimmt den Traum ernst"}
}
```

Alles, was fehlt, bekommt einen guten Standardwert.

---

# Was bleibt: `teile`, `stille`

| Feld | Bedeutung |
|---|---|
| `teile` | `[[von, bis], ...]` was im Video bleibt, in dieser Reihenfolge. Kein Stück kürzer als 0,25 s. Der letzte Wert ist der Schluss: nur an einer Stelle aus `Moegliche Schluesse` |
| `stille` | Beurteilung jeder Stelle ohne Stimme: `{"von", "bis", "bewegung", "bleibt"}`. Entscheidest du anders als der Vorschlag, hier `bleibt` ändern, sonst fragt die Prüfung nach. Schneiden musst du trotzdem in `teile` |

# Das Bild: `szenen`, `cams`

## `szenen`

Lückenlos von 0 bis zum Ende des Clips. Ein neuer Eintrag heißt: hier wird umgeschaltet.

| Feld | Für | Bedeutung und gute Werte |
|---|---|---|
| `von`, `bis` | alle | Zeitraum |
| `modus` | alle | `gameplay`, `fullcam`, `call`, `voll` |
| `naht` | alle außer `voll` | Höhe der Trennlinie im 1920 hohen Bild: `gameplay` 780, `fullcam` 1000, `call` 960. Die Untertitel sitzen darauf |
| `cam` | `gameplay`, `fullcam`, `voll` | Bereich der Facecam im Original. Das Gesicht wird darin verfolgt |
| `cam_zoom` | `gameplay`, `fullcam`, `voll` | wie nah: 1.0 ist die ganze Cam. Bei zwei Feldern soll das Gesicht 34 bis 40 % der Feldhöhe füllen, meist 1.1 bis 1.7. Bei `voll` 1.0 bis 1.3 |
| `spiel` | `gameplay` | Bereich für unten, Seitenverhältnis 1080 : 1140, also fast quadratisch. Alles andere wird passend beschnitten |
| `oben`, `unten` | `call` | Namen aus `cams` |
| `zoom_oben`, `zoom_unten` | `call` | Zoom dieser Person nur hier, zum Beispiel weil sie sich nach hinten lehnt |
| `wer` | `voll`, mehrere Leute | ein Name aus `cams` oder zwei: `["anna", "ben"]`, dann liegt die Mitte zwischen beiden. Ist nur eine Person da, weglassen, dann gelten `cam` und `cam_zoom` |
| `zoom` | `voll` mit `wer` | 1.0 ist die volle Bildhöhe, bis 1.6 bleibt es scharf |
| `tiefer` | `voll` | schiebt das Gesicht nach oben (Standard 0.12) |
| `text_y` | `voll` | Höhe der Untertitel, Standard 1290. Ändern, wenn dort ein Gesicht ist |
| `reaktion` | `call`, `voll` | `true`: Hier ist absichtlich nicht der Sprechende zu sehen. Dann fragt die Prüfung nicht nach |
| `hell` | alle | hellt dunkle Räume auf: 1.3 leicht, 2.0 kräftig. Nur für ein Feld: `hell_oben`, `hell_unten` |
| `weisspunkt` | alle, mit `hell` | für sehr dunkle Szenen, 0.6 bei Dämmerung, 0.4 fast schwarz. Ohne ihn wird es nur grau |
| `unten_voll` | `fullcam` | `true`: Das untere Feld bleibt absichtlich ohne Bild (zeigt den unscharfen Hintergrund) |

## `cams` (nur bei mehreren Personen)

| Feld | Bedeutung |
|---|---|
| `rect` | Ausschnitt der Person im Original, ohne Namensschild, ohne Rahmen |
| `zoom` | 1.0 bis 1.5 |
| `farbe` | Farbe ihrer Untertitel |
| `weg` | nur wenn dieselbe Person zweimal in `cams` steht (zwei Ausschnitte): Name des ersten Eintrags, dessen Verfolgung benutzt wird |

## Verfolgung, für alle Szenen

| Feld | Standard | Ändern, wenn |
|---|---|---|
| `gesicht_tiefer` | 0.06 | das Gesicht zu tief sitzt: größer. Haare oben abgeschnitten: kleiner, auch negativ (-0.02) |
| `tracking_ruhe` | 0.30 | das Bild mit dem Kopf wackelt: 0.5 bis 0.8 |
| `sperren` | erkannt | Bereiche, die nie im Bild sein sollen: Chat, eingebrannte Untertitel |
| `gesicht_datei` | `arbeit/gesicht.json` | nie anfassen |

# Der Text: `worte`

| Feld | Bedeutung |
|---|---|
| `von`, `bis` | wann das Wort gesprochen wird. Kommt aus der Spracherkennung, stimmt auf 0,1 s |
| `text` | Großbuchstaben, 1 bis 3 Wörter, höchstens 13 Zeichen. Handlungen in Sternchen: `*LACHT*` |
| `wer` | Name aus `cams`, bestimmt die Farbe |
| `farbe` | ohne `cams`: `weiss`, `gelb`, `orange`, `rosa`, `gruen`, `tuerkis`, `rot` oder `#rrggbb` |
| `px` | Größe nur für dieses Wort, Pointe 150 bis 168. Zu breite Wörter werden von selbst kleiner |

# Betonen: `blitze`, `zoom`, `grau`, `sfx`

**`blitze`** färben das ganze Bild kurz ein und bringen einen Sound mit.

| Feld | Bedeutung |
|---|---|
| `t` | der Moment. Bei einer Pointe das **Ende** des Worts |
| `art` | `rot`, `gruen`, `weiss` |
| `sound` | Name aus der Soundliste. Ohne Angabe: rot `vineboom`, grün `wink`, weiß `weiss`. `"keiner"` macht ihn stumm |
| `db` | nur dieser Sound lauter oder leiser, zum Beispiel -3 |
| `staerke` | 0.5 bis 1.0, wie kräftig die Farbe ist |

**`zoom`**: `{"von": 14.2, "bis": 16.8, "auf": 1.08}`

| Feld | Bedeutung |
|---|---|
| `auf` | 1.05 bis 1.10. Über 1.12 meldet sich die Prüfung, über 1.18 geht nichts |
| `rein` | Dauer der Fahrt heran in Sekunden. Nie unter 0,7, das ist Absicht |
| `hart` | `true`: springt am Ende zurück statt zu fahren. Nur, wenn genau dort geschnitten wird |

**`grau`**: `{"von": 9.1, "bis": 10.1, "teil": "alles"}`. `teil` ist `alles`, `oben` oder `unten`.

**`sfx`** ist ein Sound ohne Blitz: `{"t": 12.4, "sound": "bruh", "db": 0, "laenge": 0.5}`. Alle Namen in [MUSIK-UND-SOUNDS.md](MUSIK-UND-SOUNDS.md).

**`stumm`**: `[[4.1, 4.4]]` macht den Ton des Clips an dieser Stelle stumm (schwere Beleidigung). Musik und Sounds laufen weiter.

# Bilder und Einblendungen (nur, wenn ein Streamer allein im Bild ist)

**`unten`** füllt bei `fullcam` das untere Feld:

| Feld | Bedeutung |
|---|---|
| `von`, `bis` | das Bild kommt genau dann, wenn das Wort fällt, und bleibt mindestens 2 s |
| `datei` | Bild (jpg, png, webp) oder Video (mp4, mov, webm), Weg ab dem Ordner des Clips: `material/cover.jpg`. Es füllt das ganze Feld (1080 x 920), was übersteht, fällt weg. Hochkante Plakate deshalb als `kleber` über ein breites Bild legen |
| `fahrt` | langsame Bewegung: `rein`, `raus`, `links`, `rechts` |
| `rein` | Standard: schiebt sich weich von unten herein. `"hart"`: ist sofort da |
| `start` | bei Videos: ab welcher Sekunde |

**`kleber`** ist ein Aufkleber, zum Beispiel ein Album-Cover: `{"von": 5.3, "bis": 7.8, "datei": "material/cover.jpg", "b": 0.40, "x": 0.27, "y": 0.42}`

| Feld | Bedeutung |
|---|---|
| `b` | Breite als Anteil des Bildes, 0.24 bis 0.40 |
| `x`, `y` | Mitte als Anteil des unteren Feldes. Zwei Cover: `x` 0.27 und 0.73 |
| `feld` | `"oben"` legt ihn auf die Cam. Nie auf das Gesicht |
| `rund`, `rahmen` | rundes Porträt, farbiger Rand |
| `scharf` | `true`: Der Hintergrund dahinter bleibt scharf. Sonst wird er unscharf und etwas dunkler |
| `sound` | Standard `pop`, `"keiner"` = stumm |

**`chat`** zeigt eine Chat-Nachricht als Kärtchen: `{"von": 3, "bis": 5, "name": "Chat", "text": "echter Wortlaut", "x": 0.5, "y": 0.45}`. Nur wenn der Witz ohne die Nachricht nicht verständlich ist und der Streamer sie nicht selbst vorliest. Echter Wortlaut, nie der Name des Zuschauers.

**`spielfahrt`** fährt im unteren Feld langsam auf etwas zu, zum Beispiel auf eine Zahl oder eine Karte: `{"von": 14, "bis": 17, "rect": [610, 150, 620, 654]}`. 0,3 s hin, am Ende 0,3 s zurück. Seitenverhältnis wie `spiel`.

**`unscharf`**: `[{"von": 3, "bis": 5}]` macht das untere Feld unscharf, auch ohne Aufkleber.

# Der Ton: `musik` und Lautstärke

`"musik": {"track": "ts_pmo", "teil": "spieluhr", "von": 11.35, "abstand": 25, "grund": "reihum gezogen"}`

| Feld | Bedeutung |
|---|---|
| `track`, `teil`, `von` | Sound, Abschnitt und Einstieg. Am besten mit `python musik.py waehlen <name>` setzen, dann passt der Einstieg |
| `abstand` | so weit liegt die Musik unter der Stimme. 25 ist richtig, 28 leiser, 22 lauter. Bis 25 rückt sie von selbst bis zu 6 näher, wenn ein lautes Spiel sie zudeckt. Über 25 nie, dann soll sie ja leise sein |
| `grund` | warum dieser Sound, zum Nachlesen |

Ohne Musik: `"musik": null`.

| Feld | Standard | Bedeutung |
|---|---|---|
| `lufs` | -12 | Lautheit des ganzen Videos. So lassen |
| `spielton` | 0 | alles, was nicht Stimme ist, leiser oder lauter: `-6` = Spiel deutlich leiser, `-60` = fast weg, `3` = lauter. Die Stimme bleibt genau gleich. Der Entwurf setzt bis zu -6, wenn das Spiel die Musik zudecken würde. Auf 0, wenn ein Geräusch oder die Musik im Clip der Witz ist |
| `angleichen` | `true` | gleicht Schreie und leises Reden an, damit man alles versteht |

# Selten gebraucht

| Feld | Standard | Bedeutung |
|---|---|---|
| `witz` | leer | **Pflicht:** der Witz in einem Satz, mit Sekunde. Ohne ihn meldet sich die Prüfung |
| `kontext` | erkannt | Titel, Streamer, Aufrufe. Nur zur Erinnerung |
| `intro` | `true` | `false`: ohne Zoom-Knall am Anfang |
| `atmen` | 1.0 | 0: Das Bild steht völlig still |
| `schaerfer` | `true` | `false`: Gesichter nicht scharf rechnen |
| `fluessig` | `true` | `false`: ohne Zwischenbilder, wenn eine Bewegung verschmiert |
| `cam_schaerfe` | passend | Nachschärfen von Hand, 0 bis 0.6 |
| `titel` | leer | Überschrift im weißen Kasten: `{"text": "...", "bis": 4}`. **Gehört nicht zu diesem Stil**, nur wenn der Nutzer sie ausdrücklich will |

Gilt etwas für alle Videos (Schrift, Farben, Lautstärken), gehört es nicht hierher, sondern in den eigenen Stil: `python stil.py`.
