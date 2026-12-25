# Alle Fälle: welcher Clip bekommt welchen Aufbau

`vorbereiten.py` erkennt den Aufbau von selbst. Hier steht für jede Art von Clip, woran man sie erkennt, worauf es ankommt und was zu tun ist, wenn die Erkennung danebenliegt. Die Erkennung ist gut, aber nicht unfehlbar: **`uebersicht.jpg` immer ansehen.**

**Schnell finden:**

| Der Clip zeigt | Fall |
|---|---|
| kleine Facecam in einer Ecke, dazu Spiel oder Bildschirm | [1](#1-facecam-und-spiel) |
| Streamer vor Tisch, Karten, Essen, ohne Rahmen um die Cam | [2](#2-streamer-und-tisch-ohne-rahmen) |
| Streamer schaut ein Video, einen Podcast, ein TikTok | [3](#3-streamer-schaut-ein-video) |
| nur der Streamer, groß | [4](#4-nur-der-streamer-im-bild) |
| schaltet mitten im Clip um | [5](#5-umschalten-mitten-im-clip) |
| mehrere Kacheln, Discord-Call | [6](#6-mehrere-streamer-jeder-mit-eigener-cam) |
| mehrere Leute vor einer Kamera, draußen, Event | [7](#7-mehrere-leute-in-einer-kamera) |
| kaum jemand redet, der Witz ist zu sehen | [8](#8-der-witz-ist-nur-zu-sehen) |
| etwas passiert hinter dem Streamer | [9](#9-etwas-passiert-im-hintergrund) |
| Quelle ist schon hochkant | [10](#10-die-quelle-ist-schon-hochkant) |
| gar keine Cam | [11](#11-gar-keine-cam) |
| Bild ist sehr dunkel | [12](#12-dunkle-räume) |
| Twitch-Untertitel, Chat, Spendenziel im Bild | [13](#13-einblendungen-die-nicht-ins-video-gehören) |
| gar kein Clip, sondern ein ganzer Stream oder eine lange Aufnahme | [14](#14-eine-stelle-aus-einem-langen-video) |

---

## 1. Facecam und Spiel

`gameplay`, Vorbild [mew2](videos/mew2/ERKLAERUNG.md). Oben die Cam groß und nah, unten das Spiel, Naht bei 780.

- Unten gehört das hin, worum es gerade geht, nicht das ganze Spielbild. Ein Ausschnitt von rund 900 x 950 Pixeln ist am Handy gut zu erkennen, das ganze Bild nicht.
- Das Spielbild darf weder die Cam noch Einblendungen am Rand zeigen (Kill-Liste, Minimap, Spendenziel, Chat). Schmale Reste: den Ausschnitt ein paar Pixel enger.
- Zeigt der Streamer auf etwas Bestimmtes (Zahl, Gegner, Nachricht), fährt `spielfahrt` langsam dorthin.
- Gezeichnete Figuren im Spielmenü sind keine Cam. Die Erkennung verlangt ein Gesicht, das sich bewegt.
- **Wer redet?** Oft ist es ein Mitspieler im Voice-Chat. In `mund.jpg` ist der Mund des Streamers dann zu. Mitspieler bekommen gelbe Untertitel.

## 2. Streamer und Tisch ohne Rahmen

Karten-Openings, Kochen, Basteln: Eine Kamera filmt den Tisch, die Facecam liegt ohne Rahmen darüber. Die Erkennung sieht ein großes Gesicht und sagt oft fälschlich `fullcam`.

- Auf `gameplay` ändern: `cam` um den Kopf, `spiel` um die Hände. Beide Bereiche in `arbeit/raster.jpg` ablesen.
- Liegt der Moment, um den es geht, später an einer anderen Stelle des Tisches, fährt `spielfahrt` dorthin.
- Genau so gelöst in [BEISPIEL.md](BEISPIEL.md), Schritt für Schritt mit allen Zahlen.

## 3. Streamer schaut ein Video

`gameplay`, Vorbild [zitat](videos/zitat/ERKLAERUNG.md). Oben der Streamer, unten das Video.

- **Unten nur die Leute aus dem Video**, nicht der ganze Player mit Rand, Titel und Zeitleiste.
- Zwei Sprecher, zwei Farben: Streamer weiß, Video gelb. Sonst weiß niemand, wer gerade redet.
- Der Satz aus dem Video, auf den er reagiert, muss vollständig drin sein. Ohne ihn gibt es keinen Witz.
- Er hält an und spult zurück? Die Wiederholung fliegt raus, seine Reaktion bleibt.
- Im Video läuft Musik, um die es geht: dann ohne Hintergrundmusik (`python musik.py waehlen <name> --keine`) und `"spielton": 0`.

## 4. Nur der Streamer im Bild

Ein großes Gesicht, kein Spiel. Zwei Wege:

- **Er redet über etwas, das man sehen sollte** (Album, Spiel, Person, Post): `fullcam`, Naht 1000, unten echte Bilder, genau wenn das Wort fällt. Vorbild [alben](videos/alben/ERKLAERUNG.md).
- **Alles andere** (Geschichte, Ausraster, Reaktion): `"modus": "voll"`, er füllt das ganze Bild. Nie ein Bild suchen, nur damit unten etwas ist.

Von `fullcam` auf `voll` umstellen heißt nur: in der Szene `"modus": "voll"` schreiben und `cam_zoom` auf 1.0 bis 1.3 setzen. `cam` und die Gesichtsverfolgung bleiben, wie sie sind.

## 5. Umschalten mitten im Clip

Der Streamer wechselt von der großen Cam auf den Bildschirm oder zurück. Jeder Abschnitt ist ein eigener Eintrag in `szenen`, die Umschaltstelle ist erkannt und hat schon einen weißen Blitz.

- **Der weiße Blitz bleibt.** Viele Streamer blenden rund 0,3 s über, dann liegen beide Bilder ineinander. Der Blitz verdeckt das.
- Stelle nicht gefunden oder erfunden: neu vorbereiten mit `--wechsel 12.4` (mehrere mit Komma).

## 6. Mehrere Streamer, jeder mit eigener Cam

`call`, Vorbild [traum](videos/traum/ERKLAERUNG.md). Ein Raster aus Kacheln, meist Discord. Jede Person wird erkannt und einzeln verfolgt. Im Video stehen immer zwei übereinander, Naht 960.

**Die Regie, in dieser Reihenfolge:**

1. Wer redet, ist im Bild, und zwar oben.
2. Unten steht, wer angesprochen ist oder gleich reagiert. Eine gute Reaktion schlägt die passende Rolle.
3. Kommt die Pointe, bleibt das Paar stehen, bis das letzte Wort gesagt ist.
4. Danach die Lacher: jedes Paar 1,3 bis 1,8 s, die stärksten zuerst (umkippen, Gesicht verdecken, unter den Tisch rutschen).
5. Selten umschalten, nie schneller als alle 0,9 s. Sagt jemand nur ein Wort dazwischen und ist unten schon zu sehen, bleibt das Bild stehen.
6. Wer nichts beiträgt, muss nicht vorkommen.
7. Der stille Dritte: Wer die Pointe gleich bringt, darf vorher schon einmal stumm zu sehen sein, gelangweilt oder abwesend. Das baut sie auf, ohne etwas zu verraten.

**Wer spricht?** Discord zeichnet einen farbigen Rahmen um den, der redet, dazu wird die Mundbewegung gemessen. Der Rahmen kommt 0,2 bis 0,5 s zu spät und springt bei Gelächter hin und her. Ein Fragezeichen hinter dem Namen in `kontext.txt` heißt unsicher: `personen.jpg` ansehen (jede Person eine Zeile, grün umrandet = spricht) und `wer` in `worte` berichtigen.

**Namen:** Ohne Angabe heißen sie `person1`, `person2` und so weiter, in Leserichtung. Mit `--namen anna,ben,...` gleich richtig. Namen nur, wenn sie im Bild stehen oder im Clip fallen, nie nach dem Aussehen raten.

**Namensschilder** unten links werden weggeschnitten. Taucht eines erst mittendrin auf (jemand bewegt die Maus), diese Person ein zweites Mal in `cams` anlegen, unten 36 Pixel kürzer, mit `"weg": "name"`.

**Nie Bilder im Call.** Auch nicht kurz zu einem Stichwort. Man will beide Gesichter sehen, die ganze Zeit.

## 7. Mehrere Leute in einer Kamera

`voll`, Vorbild [terzi3](videos/terzi3/ERKLAERUNG.md). Jemand filmt, oder mehrere sitzen vor derselben Cam: Event, Besuch, Podcast, draußen.

```
python personen.py <name>                       findet alle Gesichter, legt arbeit/spuren.jpg an (jede Zeile eine Person)
python personen.py <name> max=1,4,7 rewi=2,3    benennt sie und schreibt Personen und Szenen in schnitt.json
```

- `voll`: ein Ausschnitt über das ganze Bild, der von Person zu Person springt wie eine zweite Kamera. Der Normalfall.
- `call`: zwei Personen übereinander, obwohl beide aus derselben Kamera kommen. Gut, wenn einer redet und der andere reagiert.
- **So viele Gesichter wie möglich in einem Ausschnitt.** Steht jemand grinsend neben dem, der ausrastet, gehört er mit ins Bild: `"wer": ["max", "rewi"]`. Nur Leute zusammen nehmen, die wirklich nebeneinander stehen, sonst ist am Rand einer halbiert.
- Wackelt die Handkamera: `tracking_ruhe` auf 0.5 bis 0.8.
- Verliert die Verfolgung jemanden (dunkel, von hinten): die Szene dort auf eine andere Person oder auf beide legen.
- Schwenkt die Originalkamera selbst über einen Kopf hinweg, lässt sich das nicht retten. Kurz genug ist es kein Problem.

## 8. Der Witz ist nur zu sehen

`kontext.txt` meldet `ACHTUNG: nur 21 % des Clips sind Sprache`. Dann wird **nichts** von selbst herausgeschnitten.

- Der Chat löst es meistens auf: „ohne Sound mies lustig“, „schau mal hinten“, „die Bewegung“.
- `stille.jpg` ansehen, den lustigen Teil finden, von Hand kürzen.
- Untertitel beschreiben hier, was passiert: `*TANZT*`, `*MERKT NICHTS*`. Höchstens drei. Die Leute sollen hinschauen, nicht lesen.
- Lange Strecken ohne Worte sind hier in Ordnung, 10 Sekunden und mehr.

## 9. Etwas passiert im Hintergrund

Jemand tanzt, kommt herein, fällt hin, während der Streamer nichts merkt. Der enge Ausschnitt um sein Gesicht wäre falsch, er würde den Witz abschneiden.

- **Oben die Reaktion, unten das Geschehen:** `gameplay`, `cam` um den Streamer, `spiel` um die Person hinten. Meist die beste Lösung.
- Oder `cam_zoom` auf 1.0 und `cam` so breit, dass beide zu sehen sind.

## 10. Die Quelle ist schon hochkant

Die Kante zwischen Cam und Spiel wird gesucht, beide Teile werden neu zugeschnitten. Gibt es keine Kante, behandeln wie Fall 4. Eingebrannte Untertitel einer anderen App müssen draußen bleiben: `--sperre x,y,b,h`.

## 11. Gar keine Cam

Meistens ist sie nur sehr klein oder ohne Rahmen. In `raster.jpg` suchen, dann `--cam x,y,b,h`. Gibt es wirklich keine: oben ein naher Ausschnitt des Geschehens, unten das ganze Bild.

## 12. Dunkle Räume

In der Szene `"hell": 1.4` bis `1.6` und `"weisspunkt": 0.6` (Dämmerung) bis `0.4` (fast schwarz). Es soll noch nach dunklem Raum aussehen, nur das Gesicht muss man erkennen. Ohne `weisspunkt` wird das Bild nur grau.

## 13. Einblendungen, die nicht ins Video gehören

| Was | Was geschieht |
|---|---|
| automatische Untertitel, die Twitch in den Clip brennt | werden als Band erkannt und aus jedem Ausschnitt gehalten. Mit `--danach 5` kommt das Bild aus dem Stream, dort sind sie nicht eingebrannt |
| Chat im Bild | wird erkannt, der Ausschnitt weicht aus |
| Namensschilder im Call | werden abgeschnitten |
| Spendenziel, Kill-Liste, Werbung | von Hand: `--sperre x,y,b,h` (mehrere mit Strichpunkt) |

**Das Gesicht geht vor.** Ein kleines Stück Rand stört nicht, ein abgeschnittenes Kinn schon. Läuft der Chat direkt hinter dem Kopf durch, eng um den Kopf schneiden und den Rest hinnehmen. Nicht versuchen, ihn herauszurechnen: Das verschmiert das Gesicht, und an echten Gesichtern wird nichts verändert.

## 14. Eine Stelle aus einem langen Video

| Quelle | hinter `vorbereiten.py <name>` | Titel und Chat |
|---|---|---|
| Twitch-Clip | `"<link>"` | ja |
| ganzer Twitch-Stream (`twitch.tv/videos/...`) | `"<link>" --von 1:02:03 --bis 1:02:48` | ja, auf die Sekunde |
| YouTube und andere Seiten | `"<link>" --von 12:34 --bis 13:15` | nein |
| eigene Datei, zum Beispiel aus OBS | `"C:/Aufnahmen/stream.mp4" --von 12:34 --bis 13:15` | nein |

- Ohne `--von` und `--bis` geht alles bis 3 Minuten. Bei Längerem bricht der Befehl ab, bevor er etwas lädt.
- Geholt wird nur das Stück, auch wenn der Stream sieben Stunden lang ist.
- Nennt der Nutzer nur den Anfang („ab 1:02:03“) oder steckt der im Link (`?t=1h2m3s`), nimm 45 bis 60 Sekunden und entscheide beim Verstehen, was davon bleibt.
- Ohne Titel und Chat fehlt dir oft der Zusammenhang. Frag dann in einem Satz, was an der Stelle passiert.
- „Irgendwo in der zweiten Stunde“ reicht nicht, ganze Streams durchsucht der Skill nicht. Frag nach der Zeit, oder such mit `finden.py`, ob jemand die Stelle schon geclippt hat.
- Ein Link zum Kanal ist kein Clip. Der Befehl sagt dann, was der Nutzer kopieren muss.

---

# Wenn die Erkennung danebenliegt

Kleine Korrekturen gehen direkt in `schnitt.json` (`cam`, `spiel`, `modus`, `naht`). Ist der ganze Aufbau falsch, neu vorbereiten, dann stimmen auch Verfolgung und Bögen. Das geht schnell, geladen und gehört wird nichts noch einmal:

| Problem | Abhilfe |
|---|---|
| falscher Kasten für die Cam | `--cam x,y,b,h` (Werte in `arbeit/raster.jpg` ablesen) |
| `fullcam` statt `gameplay` oder umgekehrt | `--modus gameplay`, `--modus fullcam`, `--modus call` |
| Umschaltstelle nicht gefunden oder erfunden | `--wechsel 12.4,20.1` |
| Personen heißen person1, person2 | `--namen anna,ben,...` in Leserichtung |
| Einblendung übersehen | `--sperre x,y,b,h` |
| Gesicht sitzt zu hoch oder zu tief | in `schnitt.json` `gesicht_tiefer`: größer schiebt das Gesicht hoch, kleiner oder negativ gibt mehr Luft über den Haaren |
| Bild wackelt mit dem Kopf | in `schnitt.json` `tracking_ruhe` von 0.30 auf 0.6 |

Gibt es `schnitt.json` schon, bleibt sie beim neuen Vorbereiten unberührt, der frische Entwurf heißt dann `schnitt.entwurf.json`. Umbenennen, wenn du mit ihm weiterarbeiten willst.
