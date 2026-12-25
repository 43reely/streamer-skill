---
name: streamer-skill
description: Macht aus einem Twitch-Clip (Link oder Videodatei) ein fertiges Hochkant-Video für TikTok, Instagram Reels und YouTube Shorts. Facecam oben, Spiel, zweite Cam oder passendes Bild unten, große Untertitel Wort für Wort, Zoom-Einstieg, roter oder grüner Blitz mit Meme-Sound auf der Pointe, wechselnde leise Hintergrundmusik. Benutzen, sobald jemand einen Streamer-Clip oder Clip-Link schickt ("mach aus diesem Link einen Clip", "schneid den Clip", "mach ein TikTok draus", "Streamer-Skill", "Streamer-Edit", "Twitch-Clip"), wissen will, welche Clips eines Streamers gerade gut laufen, oder den Stil dieser Videos ändern will (Schrift, Farben, Sounds, Musik, Zoom). Auch für die erste Einrichtung des Streamer-Skills.
---

# Streamer-Skill: aus einem Clip-Link wird ein fertiges Video

Jemand schickt einen Twitch-Clip. Du verstehst, warum er lustig ist, schneidest ihn, setzt Untertitel, Effekte und Musik und gibst ein fertiges MP4 zurück. Es soll genau so aussehen wie die fünf Videos in [referenzen/videos](referenzen/videos/).

**Nicht nachfragen, einfach machen.** Aufbau, Witz, Schnitt, Effekte und Musik entscheidest du selbst. Nennt der Nutzer eine Stelle („ab Sekunde 20“), gilt die. Sonst entscheidest du, was vom Clip bleibt.

## Der Stil in Zahlen

Das baut die Engine von selbst so. Ändern lässt sich alles, siehe [Eigener Stil](#eigener-stil).

- **Textgröße:** 132 Pixel, Impact, Großbuchstaben, weiß mit schwarzer Kontur, 1 bis 3 Wörter auf einmal, genau auf der Naht zwischen den zwei Bildern.
- **Zoom:** langsam und selten. Mindestens 0,7 Sekunden heran, höchstens 1,12-fach, 0,6 Sekunden zurück, und nur auf die Pointe zu.
- **Sound:** Pointe = Vine Boom, etwas Falsches = Fehlerton, etwas Starkes oder Richtiges = Bing, Umschalten = kurzer Blitz-Sound. Nie lauter als die Stimme.
- **Musik:** ein leiser Sound im Hintergrund, bei jedem Video ein anderer, läuft ohne Pause durch und liegt weit unter der Stimme.
- **Aufbau:** oben das Gesicht, unten Spiel, zweites Gesicht oder ein echtes Bild. 1080 x 1920, 60 Bilder pro Sekunde.
- **Blitze:** rot auf die Pointe, grün auf etwas Gutes. Einer in kurzen Clips, 2 bis 3 auf 30 Sekunden.
- **Einstieg:** in 0,3 Sekunden knallt das Bild heran, dann redet sofort jemand. Keine Überschrift, kein erklärender Text.
- **Länge und Schluss:** meist 15 bis 45 Sekunden, ein kurzer Witz darf nach 7 Sekunden fertig sein. Schluss auf der Reaktion, wenn niemand mehr redet. Kein Abspann.

Bild für Bild vermessen steht alles in [referenzen/STIL.md](referenzen/STIL.md).

## Fünf Grundsätze

1. **Erst verstehen, dann schneiden.** Ein Clip wurde geklippt, weil ein bestimmter Moment lustig, krass oder dumm war. Wer den nicht benennen kann, schneidet daran vorbei.
2. **Der Inhalt bleibt ganz.** Vorgeschichte, Pointe, Reaktion. Wer den Stream nicht kennt, muss es trotzdem verstehen.
3. **Gesichter sind das Bild.** Nichts verdeckt sie, nichts lenkt von ihnen ab.
4. **Unterhaltsam, aber ruhig.** Wenige Effekte an der richtigen Stelle schlagen viele.
5. **Schluss erst, wenn niemand mehr redet.** Kein Satz und kein Sound wird abgeschnitten.

---

# Immer zuerst, bei jedem Clip

Bevor du irgendetwas anderes tust, auch wenn der Skill gestern noch lief:

```
python start.py
```

Der Befehl dauert ein paar Sekunden, läuft im Ordner `engine` neben dieser Datei und erledigt drei Dinge:

1. **Neueste Fassung.** Er schaut auf GitHub nach. Gibt es eine neuere, holt er sie und macht gleich mit ihr weiter. Eigener Stil, Sounds, Musik und Clips bleiben dabei unberührt.
2. **Alles da?** Er prüft ffmpeg, die Python-Umgebung mit allen Paketen und die Modelle für Sprache, Gesichter, Schärfe und flüssige Bilder. Kleines lädt er gleich nach.
3. **Eigener Stil.** Er zeigt, was der Nutzer sich gemerkt hat. Das geht allem in dieser Datei vor.

| Er sagt | Du tust |
|---|---|
| `ALLES BEREIT` | mit dem Clip anfangen |
| `NEUE FASSUNG GELADEN` | diese Datei noch einmal lesen, denn sie kann sich geändert haben. Dem Nutzer in einem Satz sagen, was neu ist |
| `NICHT EINGERICHTET` oder `ES FEHLT NOCH` | **selbst installieren, nicht den Nutzer schicken.** Der Befehl dafür steht dabei: `python einrichten.py --alles`, im Hintergrund. Vorher ein Satz an den Nutzer: wie viel, wie lange, kostenlos. Danach gleich mit seinem Clip weitermachen |
| `NICHT von selbst geladen` | jemand hat Dateien des Skills von Hand geändert. Dem Nutzer sagen, was neu ist, und fragen, ob die neue Fassung sie ersetzen darf |

**Gibt es noch gar kein Python** (es kommt nichts, `Python was not found`, eine Zahl unter 3.11, oder der Microsoft Store geht auf), installierst du auch das selbst:

```
winget install -e --id Python.Python.3.12 --scope user --accept-source-agreements --accept-package-agreements
```

Sag dem Nutzer vorher in einem Satz, dass du Python installierst und damit dessen Lizenz (kostenlos, frei) angenommen wird. Das offene Fenster kennt den neuen Befehl noch nicht, darum bis zum nächsten Neustart der volle Weg, in PowerShell `& "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe" start.py`, in Bash `"$LOCALAPPDATA/Programs/Python/Python312/python.exe" start.py`. Mac: `brew install python@3.12 ffmpeg`.

**Mehr braucht der Skill nicht**, also auch nichts weiter installieren: kein Remotion, kein earshot, kein Node, kein Git, kein Schnittprogramm, keine Anmeldung. Bild, Schnitt und Tonmessung macht die eigene Engine mit ffmpeg.

---

# Der schnelle Weg

So läuft jeder Clip. Ziel: 10 bis 15 Minuten, das meiste davon rechnet der Computer. Alle Befehle laufen im Ordner `engine` neben dieser Datei, also zuerst dorthin wechseln. `python` reicht immer, die Skripte finden die richtige Umgebung selbst. `<name>` ist ein kurzer Name ohne Leerzeichen, zum Beispiel `rohat-traum`.

| | Befehl | Dauer | Danach |
|---|---|---|---|
| 0 | `python start.py` | 5 s | [neueste Fassung, alles installiert?](#immer-zuerst-bei-jedem-clip) Weiter erst bei `ALLES BEREIT` |
| 1 | `python vorbereiten.py <name> "<link>"` | 2 bis 5 min | im Hintergrund starten, in der Zeit die kurze [Recherche](#1-kurz-recherchieren) |
| 2 | kein Befehl: lesen, ansehen, entscheiden | | `arbeit/kontext.txt` lesen, `uebersicht.jpg` und `stille.jpg` ansehen, dann `schnitt.json` bearbeiten |
| 3 | `python fertig.py <name> --vorschau` | 10 bis 30 s | Meldungen lesen, `ausgabe/bilder.jpg` ansehen, Fehler beheben, noch einmal |
| 4 | `python fertig.py <name>` | 2 bis 8 min | im Hintergrund starten |
| 5 | kein Befehl: ansehen | | `ausgabe/bogen.jpg` und `ausgabe/ton.jpg` ansehen, Meldungen lesen |
| 6 | Video zeigen | | es liegt in `04_Fertig/<name>.mp4` im Arbeitsordner |

Alles zu einem Clip liegt in `<arbeitsordner>/03_Produktion/<name>/`: der Plan `schnitt.json`, die Vorarbeit in `arbeit/`, das Ergebnis in `ausgabe/`.

**Statt eines Clip-Links geht auch** eine Stelle aus einem ganzen Stream, einem YouTube-Video oder einer eigenen Aufnahme. Dann gehört die Stelle dazu: `--von 1:02:03 --bis 1:02:48` ([Fall 14](referenzen/FAELLE.md#14-eine-stelle-aus-einem-langen-video)).

**Vor dem ersten Clip einer Sitzung** die passende Referenz ansehen: Lies die `ERKLAERUNG.md` und sieh dir `bilder-1.jpg` an. Eine reicht.

| Der Clip zeigt | Vorbild |
|---|---|
| Facecam plus Spiel, Tisch, Karten, Bildschirm | [mew2](referenzen/videos/mew2/ERKLAERUNG.md) (Aufbau `gameplay`) |
| Streamer schaut ein Video und reagiert | [zitat](referenzen/videos/zitat/ERKLAERUNG.md) (`gameplay`) |
| mehrere Streamer, jeder mit eigener Cam | [traum](referenzen/videos/traum/ERKLAERUNG.md) (`call`) |
| mehrere Leute vor einer Kamera, draußen, Event, Besuch | [terzi3](referenzen/videos/terzi3/ERKLAERUNG.md) (`voll`) |
| Streamer allein und groß im Bild, redet über ein Thema | [alben](referenzen/videos/alben/ERKLAERUNG.md) (`fullcam`) |

Wer den Ablauf einmal ganz an einem echten Clip sehen will, mit jeder Ausgabe und jeder Entscheidung: [referenzen/BEISPIEL.md](referenzen/BEISPIEL.md).

**So bleibt es schnell und sparsam:**

- Lange Befehle (1 und 4) im Hintergrund laufen lassen und nicht ständig nachsehen. Nie zwei auf einmal.
- Nur die Bilder ansehen, die in der Tabelle stehen. Einzelbilder aus dem Clip zu ziehen ist fast nie nötig, und wenn doch, macht das `lupe.py` (siehe [Schritt 2](#2-verstehen-warum-das-geklippt-wurde)).
- `schnitt.json` in einem Rutsch bearbeiten statt Feld für Feld.
- **Höchstens zwei Vorschauen, dann bauen. Danach höchstens eine Korrektur, dann zeigen.** Was dann noch unsicher ist, kommt als ein Satz in die Antwort. Der Nutzer sieht das Video ohnehin an, und eine Änderung nach seinem Urteil geht schneller als fünf Runden auf Verdacht.
- Etwas geändert? Denselben Befehl noch einmal: `python fertig.py <name>`. Er rechnet nur die Sekunden neu, in denen sich etwas geändert hat.

---

# Schritt für Schritt

## 1. Kurz recherchieren

Höchstens zwei Suchen, zwei Minuten, während die Vorbereitung läuft. Ziel ist nur, den Clip zu verstehen und ihn nicht schlechter zu machen als andere.

- **Wer ist das?** Name des Streamers steht im Link. Kennst du ihn nicht: eine kurze Websuche. Worum geht es gerade bei ihm, mit wem streamt er, gibt es einen Insider?
- **Wie machen es andere?** `python recherche.py kanal peak.twitch.de eliasn97clips --suche <streamer>` zeigt, welche Clips zu diesem Streamer gerade laufen. Welche Kanäle gut sind und was deutsche Clips gemeinsam haben, steht in [referenzen/DEUTSCHE-CLIPS.md](referenzen/DEUTSCHE-CLIPS.md).
- **Hat jemand genau diesen Moment schon geschnitten?** Dann nicht denselben Schnitt noch einmal, sondern besser: Vorgeschichte dazu, Reaktion länger, Auflösung nicht vorher verraten.

Abschauen heißt: was wird erzählt, wie viel bleibt stehen, wo ist Schluss. Der Look bleibt unserer. Nur ansehen, nichts liken, nichts kommentieren, kein Bilderrätsel lösen.

## 2. Verstehen, warum das geklippt wurde

Der wichtigste Schritt. Vier Quellen, in dieser Reihenfolge:

**a) Titel.** Steht in `kontext.txt`. Ein Titel wie „TERZI IST TOT“ nennt die Pointe. Ein Titel wie „lol“ oder „dawd“ heißt: Es ist etwas zu sehen oder zu hören, das nicht in Worten steckt.

**b) Chat.** Der Zuschauerchat verrät die Stelle. Er reagiert 2 bis 8 Sekunden nach dem Ereignis.
- Wo plötzlich viele schreiben (Zahlen in Klammern), ist kurz davor etwas passiert.
- Schreiben mehrere dasselbe Wort nach, ist das die Pointe.
- „ohne Sound mies lustig“ heißt: Der Witz ist im Bild.
- Der Chat zeigt Stimmung, keine Fakten. Gerüchte und Beleidigungen nie übernehmen.
- Steht unter dem Chat `auf derselben Uhr`, stimmen die Zeiten auf die Sekunde. Sonst können sie bis zu 40 Sekunden daneben liegen, dann an einem markanten Wort ausrichten.

**c) Bild.** `uebersicht.jpg` zeigt jede Sekunde. Auch den Hintergrund ansehen und die, die gerade nicht reden. Oft ist deren Gesicht der Witz.

Geht es schnell (ein Tor, ein Treffer, ein kurzer Blick), reicht ein Bild je Sekunde nicht. Dann genauer hinsehen, das dauert ein paar Sekunden:

```
python lupe.py <name> 7.5-10
```

`arbeit/lupe.jpg` zeigt zwölf große Bilder aus diesem Stück, jedes mit seiner Zeit. So findest du auch das genaue Bild für einen Blitz. Mit `--nah 600,0,900,700` siehst du nur einen Ausschnitt (x, y, Breite, Höhe im Original), dafür größer.

**d) Worte.** Die Mitschrift in `kontext.txt` ist maschinell gehört. Namen und Slang sind oft falsch, siehe [Untertitel](#5-untertitel).

**Dann den Witz in einen Satz schreiben**, in `schnitt.json` unter `witz`: Worüber lacht man, wer löst es aus, in welcher Sekunde?

> „Der Chat fragt, ob schon ein deutscher Streamer diese Karte gezogen hat. Er sagt ‚Ich weiß es nicht‘ und deckt sie im selben Satz auf (14,4 s).“

Kannst du den Satz nicht schreiben, hast du den Clip nicht verstanden. Dann noch einmal Chat und Bild, nicht weiterschneiden. Gegenprobe: Würde jemand lachen, der den Streamer nicht kennt? Falls nein, fehlt die Vorgeschichte.

**Fehlt etwas im Clip, hol es dir.** Clips fangen oft zu spät an oder brechen mitten im Satz ab. Solange der Stream online ist (7 bis 60 Tage), geht unter einem **neuen** Namen:

```
python vorbereiten.py <neuer name> "<link>" --davor 20 --danach 15
```

Das kostet die ganze Vorbereitung noch einmal, also erst entscheiden:

- Man versteht nicht, worum es geht: `--davor`.
- Der Clip bricht mitten in der Pointe, in der Reaktion oder im wichtigen Satz ab: `--danach`.
- Pointe und Reaktion sind da, danach redet er nur weiter: **nichts holen**, an einem der `Moeglichen Schluesse` aufhören. Im Stream redet immer jemand weiter, die Meldung dazu ist deshalb allein kein Grund.

## 3. Schneiden: was bleibt, was geht

In `teile` steht, was bleibt. Alles andere fliegt raus. Der Entwurf hat die Sprechstellen schon drin, du entscheidest über den Rest.

**Zuerst grob:** Von wo bis wo geht die Geschichte? Aufhänger, Vorgeschichte, Pointe, Reaktion. Wiederholungen, Abschweifungen und ein neues Thema am Ende gehören nicht hinein.

**Dann die Stellen ohne Worte.** Nie blind herausschneiden, immer `stille.jpg` ansehen:

| In der Stille passiert | Dann |
|---|---|
| nichts, Warten, Ladebildschirm, Luftholen | raus, ab 0,3 s |
| stummes Lachen, Umkippen, Gesicht in den Händen | **bleibt**, das ist oft der beste Teil |
| jemand tanzt, kommt herein, fällt um, auch im Hintergrund | **bleibt** |
| peinliche Pause nach einem Spruch | bleibt 0,5 bis 1 s, sie macht den Spruch besser |
| Spannung vor einer Auflösung | bleibt, höchstens 2 s |
| Wort fällt, das Gesicht reagiert noch | Reaktion bleibt, mindestens 0,5 s |

**Der Vorschlag in `kontext.txt` (`BLEIBT` oder `raus`) misst nur, wie viel sich bewegt.** Was du in `stille.jpg` siehst, geht vor: Eine Hand vor dem Gesicht bewegt sich kaum und ist trotzdem die Reaktion. Auf einen Höhepunkt folgen meistens 1 bis 2 s Reaktion, auch wenn dort `raus` steht.

**Anfang:** In der ersten Viertelsekunde ist etwas zu hören, am besten der Satz, der neugierig macht. Kein Anlauf, keine Begrüßung.

**Schluss:** Auf der stärksten Reaktion oder dem letzten vollständigen Satz, und dort erst in der nächsten Pause. `kontext.txt` nennt unter `Moegliche Schluesse` alle Stellen, an denen niemand redet. Nur dort aufhören.

**Länge:** so lang, wie der Witz trägt. 7 Sekunden sind in Ordnung, 60 sind die Grenze. Kein Stück kürzer als 0,25 s.

## 4. Aufbau und Gesichter

Der Aufbau wird erkannt und steht in `kontext.txt` unter `AUFBAU`. In `uebersicht.jpg` ist die Cam rot umrandet, das untere Feld gelb, Verbotenes blau. **Immer nachsehen, ob das stimmt.** Die Erkennung irrt sich zum Beispiel, wenn der Streamer ohne Rahmen vor einem Tisch mit Karten sitzt. Dann `arbeit/raster.jpg` ansehen: Dort liegt ein Gitter mit den echten Pixelwerten über dem Bild, `cam` und `spiel` lassen sich direkt ablesen.

| `modus` | Wann | Oben | Unten |
|---|---|---|---|
| `gameplay` | Cam plus Spiel, Video, Tisch, Bildschirm | Facecam | der wichtige Teil des Restes |
| `fullcam` | nur der Streamer, er redet über etwas, das man sehen sollte | Streamer | echtes Bild dazu |
| `call` | mehrere Streamer mit eigener Cam | wer redet | wen es betrifft |
| `voll` | eine Kamera, mehrere Leute, oder allein ohne Thema | | eine Person füllt alles |

Alle Sonderfälle (Umschalten mitten im Clip, Hochkant-Quelle, keine Cam, Tanz im Hintergrund, Dunkelheit) und die Abhilfe bei falscher Erkennung stehen in [referenzen/FAELLE.md](referenzen/FAELLE.md).

**Worauf es bei Gesichtern ankommt:**

- Ganz im Bild, etwas Luft über den Haaren, Kinn nie abgeschnitten.
- Kein Chat, kein Spendenziel, keine eingebrannten Untertitel im Ausschnitt. Geht es nicht anders, geht das Gesicht vor.
- Vor der Pointe darf der, der gleich zuschlägt, schon still im Bild sein. Das baut Spannung auf.
- **Während der Pointe wird nicht umgeschaltet.** Danach das Gesicht, das sie trifft, dann die stärksten Lacher.
- Nie schneller umschalten als alle 0,9 s. Bleibt eine Person stehen und nur die andere wechselt, wirkt es ruhiger.

## 5. Untertitel

Der Entwurf ist fertig geteilt, du korrigierst den Text. Große Buchstaben, die Zeiten bleiben.

- **Nur was wirklich gesagt wird.** Füllwörter („ähm“, „so“) dürfen fehlen, umgeschrieben wird nichts.
- **Jeden Namen und jedes seltsame Wort prüfen.** Unter `UNSICHERE STELLEN` steht, wo die Spracherkennung beim zweiten Hören etwas anderes verstanden hat. Titel, Chat und Bild klären das meiste. (`RGB-MIO` war `RGB MEW`, das stand im Titel.)
- **Bleibt es unklar:** `python wortprobe.py <name> "11.0-13.9: erste Lesart | zweite Lesart"` rechnet aus, was besser zum Ton passt, und schreibt ein Urteil darunter. Gemessen wird der Klang, nicht der Sinn: `KLAR` nimmst du, wenn es im Satz auch Sinn ergibt. Bei `UNENTSCHIEDEN` oder `UNSICHER` entscheiden Titel, Chat und Bild.
- **Der Titel ist kein Zitat.** Er kommt von dem, der geklippt hat. Er bringt dich auf Lesarten, aber gerechnet wird trotzdem. Ein Clip hieß „das kann nicht sein“, die Erkennung schrieb „Kong sein“, und schon stand der Titel im Untertitel. Im Ton steckt „Kann sein, das ist wirklich das Schlimmste, was ich je gesehen habe“, für „das“ und „nicht“ ist gar kein Platz. Gib immer auch die kürzeste Lesart mit, die im Satz Sinn ergibt.
- **Die Probe lohnt sich nur für Wörter, auf die es ankommt** (Pointe, Namen). Sie dauert 1 bis 2 Minuten, fast alles davon ist das Laden: also alle Stellen in **einen** Aufruf, im Hintergrund starten und so lange weiterplanen. Mindestens 2 s nehmen, am besten den ganzen Satz.
- **Immer noch unklar?** Dann kein Untertitel an der Stelle, und in der Antwort sagen. Niemandem Worte in den Mund legen.
- Steht in `kontext.txt` `ACHTUNG: Die Spracherkennung raet`, ist die Mitschrift nur ein grober Anhalt. Dann jede Zeile prüfen.
- **1 bis 3 Wörter, höchstens 13 Zeichen** je Block, sinnvoll geteilt: „ICH WILL DIE / KARTE NICHT / ANFASSEN“, nicht „ICH WILL / DIE KARTE NICHT AN“.
- Zahlen so, wie man sie schnell liest: `63.000 €`.
- **Jede Person hat eine Farbe:** Streamer weiß, zweite Person gelb, dritte orange.
- **Handlungen** in Sternchen und Türkis, wenn sonst niemand redet: `*KIPPT UM*`, `*SCHREIT*`. Höchstens drei im Video.
- **Das Pointenwort** darf größer sein: `"px": 156`.
- Kraftausdrücke dürfen stehen bleiben. Schwere Beleidigungen gegen Gruppen werden stumm geschaltet (`stumm`) und in der Antwort erwähnt.

## 6. Betonen: Blitze, Sounds, Zoom

Erst die Pointe suchen, dann eine oder zwei Stellen, an denen man laut „boah“, „was redet der“ oder „stimmt“ sagen würde. Mehr nicht.

| Was passiert | Blitz | Sound |
|---|---|---|
| die Pointe, etwas Dreistes, ein Schock | `rot` | `vineboom` |
| etwas ist falsch, dumm, wird widerlegt | `rot` | `fehler` |
| ein starker Satz, ein Sieg, es stimmt wirklich | `gruen` | `wink` oder `richtig` |
| er schaltet um, Zeitsprung | `weiss` | `weiss` |

- **Der Blitz sitzt am Ende des Pointenworts**, nicht am Anfang. `t` ist also ungefähr das `bis` des Untertitels.
- **Wie viele:** einer unter 12 s, zwei bis 20 s, 2 bis 3 auf 30 s, höchstens 4 auf 45 s. Mindestens 4 s Abstand. Weiße zählen nicht mit.
- **Zoom:** ein einziger, langsam auf die Pointe zu: `{"von": 14.2, "bis": 16.8, "auf": 1.08}`.
- **Kurz schwarzweiß** (`grau`), wenn alles stehen bleibt oder jemand gespielt traurig ist. Höchstens einmal, rund 1 s.
- Kein neuer Sound und kein Blitz in den letzten 1,1 s, er wäre abgeschnitten.
- Ironie zählt nach der Wirkung: „Gut gemacht“ nach einem Fehler ist rot.
- Politik, Herkunft, Religion, echtes Leid: den Moment zeigen, nicht verstärken. Nichts, das eine Gruppe oder eine einzelne Person lächerlich macht.

Alle 23 Sounds mit Anlass und Pegel: [referenzen/MUSIK-UND-SOUNDS.md](referenzen/MUSIK-UND-SOUNDS.md), Teil 2. Schreib immer den Sound in den Plan, der am besten passt, auch wenn seine Datei noch fehlt: Ein Blitz nimmt dann von selbst den Standardsound seiner Farbe (Rot den Vine Boom, Grün das Bing). Andere Sounds ohne Datei werden übersprungen. Sag in der Antwort, welche fehlen.

## 7. Hintergrundmusik

**Jedes Video hat leise Musik, und jedes eine andere.** `vorbereiten.py` zieht einen der fünf Sounds per Zufall und nimmt nie einen, der in den letzten zwei Videos lief. Welcher es ist, steht unten in `kontext.txt`.

Du fragst dich nur eins: **Beißt er sich mit dem Ton des Clips?** Ein Schlaflied unter wildem Geschrei, ein schneller Beat unter einer leisen Geschichte. Nur dann wechseln:

```
python musik.py waehlen <name> --stimmung ruhig
```

| `--stimmung` | So klingt der Clip | Sounds, die dann in Frage kommen |
|---|---|---|
| `cool` | dreist, trocken, eine Ansage | Veridis Quo, Kairi Crystal |
| `drama` | übertrieben beleidigt, verliebt, verraten | Intervallo II, Zelda |
| `albern` | Quatsch, peinlich, unschuldig getan | Ts Pmo, Veridis Quo |
| `ruhig` | jemand erzählt, gemütlich, herzlich | Zelda, Intervallo II, Ts Pmo |
| `nachdenklich` | tiefsinnig, spät nachts, bitterernst | Zelda, Kairi Crystal, Veridis Quo |
| `chaos` | Geschrei, Ausraster, großer Gewinn | Kairi Crystal, Veridis Quo |

- **Leise, aber hörbar.** Die Musik liegt fest 25 unter der Stimme, egal wie laut die Datei ist. Du stellst nichts ein. `pruefen.py` misst nach.
- **Lautes Spiel deckt sie zu.** Dann steht im Entwurf `"spielton": -6`: Das Spiel wird leiser, die Stimme bleibt genau gleich. Reicht das nicht, rückt die Musik von selbst bis zu 6 näher. Ist ein Geräusch aus dem Spiel der Witz, `spielton` auf 0.
- **Sie setzt nie aus**, auch nicht beim Lachen oder vor der Pointe.
- **Ohne Musik**, wenn der Nutzer das will, im Clip selbst Musik läuft oder es um echtes Leid geht: `python musik.py waehlen <name> --keine`.
- **Fehlen die Dateien**, wird das Video ohne Musik gebaut. `python musik.py liste` zeigt Titel, Link und Dateinamen.

Jeder Sound im Einzelnen, warum er in den Referenzvideos liegt, eigene Musik und das Urheberrecht: [referenzen/MUSIK-UND-SOUNDS.md](referenzen/MUSIK-UND-SOUNDS.md), Teil 1.

## 8. Bilder (nur bei `fullcam`)

**Nur wenn ein Streamer allein im Bild ist und über etwas redet, das man kennen muss:** ein Album, ein Spiel, eine bekannte Person, ein Post. Sind zwei oder mehr Gesichter zu sehen, kommt nie ein Bild hinein.

```
python bild.py cover "Künstler Album" <ordner>/material      echte Cover
python bild.py wiki "Seitentitel" <ordner>/material          Fotos zu Personen, Orten, Dingen
python bild.py spiel "Titel" <ordner>/material               Spiele-Artwork
python bild.py film "Titel" <ordner>/material                Plakat zu Film oder Serie
python bild.py logo spotify <ordner>/material/logo.png       Markenlogo
```

- Jedes Bild ansehen, bevor es benutzt wird: richtige Person, richtiges Ding, scharf? Bei Personen nur nehmen, wenn sicher ist, wer es ist.
- Es kommt genau dann, wenn das Wort fällt, und bleibt mindestens 2 s.
- Nur echte Bilder vom echten Gegenstand. Keine Symbolbilder, keine Stockfotos, keine Emojis.
- Das untere Feld ist fast quadratisch und wird ganz gefüllt. Breite und quadratische Bilder passen hinein, ein hochkantes Plakat verliert oben und unten etwas. Es kommt deshalb als `kleber` auf ein breites Bild.
- Nichts Passendes da? Dann `"modus": "voll"`, die Person füllt das ganze Bild. Das ist besser als ein Bild, das nur die Lücke füllt.
- Bei Fotos aus Wikipedia steht der Fotograf in `QUELLEN.txt`. Er gehört in die Beschreibung des Videos.

## 9. Vorschau, bauen, prüfen

**Vorschau:** `python fertig.py <name> --vorschau` prüft den Plan und legt `ausgabe/bilder.jpg` an: Anfang, jeder Aufbau, jeder Blitz, jedes Bild, Schluss. Darauf achten:

- Gesichter ganz im Bild? Chat oder Namen im Ausschnitt? Text über einem Gesicht?
- Sieht man unten wirklich das, worum es geht?
- Vergleich mit [falsch und richtig nebeneinander](referenzen/bilder/falsch-richtig.jpg).

**Bauen:** `python fertig.py <name>`. Rechnet nahe Gesichter scharf, macht ruckelige Cams flüssig, baut Bild und Ton, prüft alles und legt das Video nach `04_Fertig`. Beim ersten Clip nach dem Einschalten dauert es länger, weil die Modelle erst geladen werden. Unterbrochen, weil der Rechner ausging oder das Fenster zu war? Derselbe Befehl macht dort weiter, jede fertige Sekunde zählt.

**Prüfen:** Drei Dinge ansehen, bevor der Nutzer es sieht:

1. **Die Meldungen.** Jede ist eine Frage: beheben oder begründen, nicht übergehen.
2. **`ausgabe/bogen.jpg`**, jede halbe Sekunde ein Bild. Stimmen Text, Gesichter, Übergänge?
3. **`ausgabe/ton.jpg`**, die Lautstärke als Kurven. Grau ist die Stimme, Orange sind die Sounds, Blau ist die Musik. Blau läuft durch und liegt deutlich unter Grau, Orange ragt nie über Grau hinaus. [So sieht es richtig aus.](referenzen/videos/traum/ton.jpg)

## 10. Zeigen und ändern

**Das fertige Video zeigen**, nicht nur beschreiben. Hast du ein Werkzeug, das dem Nutzer Dateien schickt, dann damit. Sonst mit einem Link auf `04_Fertig/<name>.mp4`.

**Die Antwort ist kurz:** worum es geht in einem Satz, was du herausgeschnitten hast, welche Musik läuft, was unsicher ist (Wörter, fehlende Sounds). Keine Aufzählung aller Schritte.

**Der Nutzer will etwas anders?** Den Plan ändern, dann immer derselbe Befehl:

```
python fertig.py <name>
```

Er merkt selbst, was neu ist, und rechnet nur das: bei einem anderen Wort ein, zwei Sekunden Bild, bei anderer Musik nur den Ton. Das dauert ungefähr eine Minute. Länger wird es erst wieder, wenn sich der Anfang, ein Schnitt in der Mitte oder ein Ausschnitt ändert.

| Er sagt | Du änderst in `schnitt.json` |
|---|---|
| „Das Wort ist falsch“ | `worte`, den `text` |
| „Der Effekt kommt zu früh“ | `blitze`, `t` um 0,1 bis 0,3 größer |
| „Weniger Effekte“ | `blitze`, die schwächsten raus |
| „Die Musik ist zu laut“ | `musik`, `abstand` um 3 größer |
| „Ich höre die Musik gar nicht“ | `spielton` auf -6. Steht das schon da, bei `musik` den `abstand` um 3 kleiner |
| „Das Spiel ist zu laut, ich verstehe ihn nicht“ | `spielton` auf -6, notfalls -10. Die Stimme bleibt gleich |
| „Andere Musik“ | nichts von Hand, `python musik.py waehlen <name>` trägt sie ein |
| „Fang später an“, „Hör früher auf“ | `teile` |
| „Der Kopf ist abgeschnitten“ | `cam`, `cam_zoom` kleiner, `gesicht_tiefer`. Erst mit `--vorschau` ansehen |

**Welche Sekunde meint er?** Er sieht das fertige Video, im Plan stehen Sekunden im Originalclip. Such die Stelle in `ausgabe/bogen.jpg`: Dort steht die Zeit im fertigen Video, und über den Untertitel im Bild findest du den Eintrag im Plan.

Jedes Feld der `schnitt.json` mit Bedeutung und guten Werten: [referenzen/SCHNITT-JSON.md](referenzen/SCHNITT-JSON.md).

---

# Eigener Stil

Der Nutzer kann alles ändern: Schrift, Farben, Größe, Blitze, Sounds, Musik, Zoom. Sagt er **„ab jetzt immer“, „merk dir das“, „nie wieder“ oder „trag das im Skill ein“**, kommt es in seine eigene Datei `mein-stil.json` im Arbeitsordner. Dafür gibt es `stil.py`:

| Er sagt | Befehl |
|---|---|
| „Nimm ab jetzt diese Schrift“ | `python stil.py schrift "Luckiest Guy"` (Name bei Google Fonts oder eine .ttf-Datei) |
| „Text kleiner“ | `python stil.py setzen schriftgroesse=110` |
| „Untertitel gelb“ | `python stil.py setzen farbe=#ffd400` |
| „Sounds leiser“ | `python stil.py setzen sounds_db=-3` |
| „Nie wieder den Vine Boom“ | `python stil.py setzen sound_rot=fehler sounds_nie=vineboom` |
| „Mehr Effekte“ | `python stil.py setzen blitze_auf_30s=5` |
| „Musik leiser“ | `python stil.py setzen musik_abstand=28` |
| „Nur diesen Sound als Musik“ | `python stil.py setzen musik_nur=veridis_quo` |
| „Zooms stärker“ | `python stil.py setzen zoom=1.5` |
| „Kein Zoom am Anfang“ | `python stil.py setzen intro=nein` |
| etwas ohne eigenes Feld | `python stil.py regel "Reaktionen immer zwei Sekunden länger stehen lassen"` |
| „Mach das rückgängig“ | `python stil.py zurueck farbe` oder `zurueck alles` |

- **Zeig ihm, wie es aussieht:** `python stil.py bild` macht ein Musterbild.
- **Zeig ihm die Zeile, die sich geändert hat.** `stil.py` nennt sie, sie steht in `mein-stil.json`.
- **Ändere dafür nie die Dateien des Skills.** Sie werden beim nächsten Update ersetzt, `mein-stil.json` bleibt immer.
- Gilt etwas nur für ein Video, gehört es in dessen `schnitt.json`, nicht in den eigenen Stil.
- `python stil.py` ohne Zusatz zeigt alle Felder und was gerade gilt.

---

# Clips finden

„Welche Clips von Rohat liefen diese Woche am besten?“ Der Name ist der aus der Twitch-Adresse:

```
python finden.py xrohat eliasn97 --zeit woche
```

Zeigt Aufrufe, Dauer, Titel und Link. Antworte mit einer kurzen Auswahl von drei bis fünf und sag zu jedem, was daran gut sein könnte. Viele Aufrufe heißen bei Twitch oft nur, dass jemand den Link geteilt hat. Gut sind Clips mit klarer Pointe, Gesichtern und einer Lage, die man ohne den Stream versteht.

# Hochladen

Nur wenn der Nutzer es ausdrücklich will und eine Verbindung zum Hochladen eingerichtet ist (zum Beispiel ein Connector wie Zernio). Dann:

1. Er sieht das fertige Video, bevor es online geht. Hat er eine Uhrzeit genannt, darfst du es gleich einplanen und zeigst es ihm danach: Sag dazu, bis wann er noch etwas ändern oder es stoppen kann. Soll es sofort raus, erst zeigen, dann hochladen.
2. Du nennst Konto, Text und Uhrzeit und wartest auf sein Ja. Hat er alles schon gesagt („lad ihn morgen um 16 Uhr auf TikTok hoch“), reicht das.
3. Im Text steht immer der Name des Streamers, ein kurzer Satz, höchstens fünf Hashtags. Nicht die Pointe verraten.

Passwörter gibst du nie ein. Ohne Verbindung: Datei zeigen, Text vorschlagen, er lädt selbst hoch.

**Ehrlich sein, wenn er fragt:** Der Clip gehört dem Streamer. Viele erlauben Clip-Kanäle, manche nicht, manche verlangen einen Anteil. Die Musik gehört den Künstlern und kann erkannt werden. Beides einmal erwähnen, nicht bei jedem Clip.

# Updates

Du musst an nichts denken: `start.py` schaut vor jedem Clip auf GitHub nach und holt eine neue Fassung von selbst, und falls das vergessen wurde, macht es `vorbereiten.py`. Ohne Internet geht es mit der vorhandenen Fassung weiter. Rechnet gerade noch ein anderer Clip, kommt die neue Fassung beim nächsten Mal.

- **Was bleibt:** eigener Stil, eigene Sounds, Musik, Clips und Einstellungen. Sie liegen außerhalb des Skill-Ordners.
- **Zurück zur alten Fassung:** `python aktualisieren.py --zurueck`. Danach fragt der Skill vor jedem Update.
- **Lieber selbst entscheiden:** `python einrichten.py --aktualisieren fragen`, ganz aus mit `nie`.
- **Änderungswünsche gehören in den eigenen Stil** (`stil.py`), nicht in die Dateien des Skills. Sonst kann er sich nicht mehr von selbst aktualisieren.

---

# Letzte Kontrolle vor dem Abgeben

- [ ] Der Witz steht in einem Satz in `schnitt.json`, und das Video erzählt genau den.
- [ ] Jemand ohne Vorwissen versteht es.
- [ ] Kein Text am Anfang, der etwas erklärt.
- [ ] Alle Gesichter ganz, kein Chat und kein Name im Ausschnitt, wo es sich vermeiden lässt.
- [ ] Jedes Wort im Untertitel wurde wirklich gesagt, Namen stimmen.
- [ ] Höchstens 2 bis 3 farbige Blitze auf 30 s, der wichtigste auf der Pointe.
- [ ] Kein Bild, sobald zwei Gesichter zu sehen sind.
- [ ] Musik läuft durch und liegt weit unter der Stimme.
- [ ] Der Schluss schneidet niemandem das Wort ab, kein Sound bricht ab.
- [ ] Alle Meldungen aus `pruefen.py` behoben oder begründet.

# Wenn etwas hakt

| Problem | Ursache und Abhilfe |
|---|---|
| `Warte auf die Grafikkarte` | Ein anderer Lauf rechnet noch. Es geht von selbst weiter: nichts abbrechen, nicht doppelt starten, keine Datei löschen |
| Der erste Lauf nach dem Einschalten dauert Minuten länger | normal, die Modelle kommen von der Festplatte |
| `ACHTUNG: nur … GB Arbeitsspeicher frei` oder `out of memory` | Browser und Spiele schließen, dann denselben Befehl noch einmal. Was schon fertig ist, bleibt liegen |
| Die Spracherkennung schreibt Unsinn | Musik ist lauter als die Stimme, oder es wird eine andere Sprache gesprochen: `--sprache english`, einzelne Sätze mit `wortprobe.py` |
| Ein Gesicht sieht beim Bewegen verschmiert aus | in `schnitt.json` `"fluessig": false`, dann `python fertig.py <name>` |
| Ein Gesicht wirkt wie gemalt | in `schnitt.json` `"schaerfer": false` oder `cam_zoom` kleiner |
| Namensschild taucht mittendrin auf (Discord) | Ausschnitt dieser Person unten 36 Pixel kürzer |
| Der Computer wird laut oder langsam | `python einrichten.py --kerne 1` |
| Die Festplatte wird voll | `python fertig.py <name> --aufraeumen` löscht bei fertigen Clips die großen Zwischendateien. Original, Plan und Video bleiben |
| Etwas ist nicht installiert (`No module named`, `ffmpeg` nicht gefunden) | `python start.py`, es findet und lädt, was fehlt |
| Ein Programm wird von Windows blockiert | siehe [EINRICHTUNG.md](EINRICHTUNG.md), „Fehlermeldungen“. Den Schutz nie ausschalten |

# Alle Dateien

| Datei | Wofür | Wann lesen |
|---|---|---|
| [EINRICHTUNG.md](EINRICHTUNG.md) | erste Einrichtung, Ordner, Einstellungen, Fehlermeldungen | einmal am Anfang, und wenn etwas nicht startet |
| [referenzen/BEISPIEL.md](referenzen/BEISPIEL.md) | ein Clip vom Link bis zum fertigen Video, mit allen Ausgaben | vor dem allerersten Clip |
| [referenzen/videos](referenzen/videos/) | fünf fertige Videos: Video, Bilderbogen, Original gegen Ergebnis, Tonkurven, Plan, Erklärung | die passende vor dem ersten Clip der Sitzung |
| [referenzen/STIL.md](referenzen/STIL.md) | der Look Bild für Bild vermessen | wenn etwas anders aussieht als erwartet |
| [referenzen/SCHNITT-JSON.md](referenzen/SCHNITT-JSON.md) | jedes Feld des Schnittplans | beim Bearbeiten |
| [referenzen/FAELLE.md](referenzen/FAELLE.md) | alle Arten von Clips und die Abhilfe bei falscher Erkennung | wenn der Clip nicht ins Schema passt |
| [referenzen/MUSIK-UND-SOUNDS.md](referenzen/MUSIK-UND-SOUNDS.md) | jeder Sound einzeln, Pegel, Besorgen, Rechte | bei Fragen zu Ton und Musik |
| [referenzen/DEUTSCHE-CLIPS.md](referenzen/DEUTSCHE-CLIPS.md) | was bei deutschen Streamer-Clips funktioniert | bei der Recherche |
| [referenzen/GELERNT.md](referenzen/GELERNT.md) | Fehler aus echten Videos und die Regel, die daraus wurde | wenn du an einer Regel zweifelst |
