# Der Stil, genau vermessen

Alles hier baut die Engine von selbst so. Diese Datei ist zum Nachschlagen: wenn etwas anders aussehen soll, wenn der Nutzer fragt „warum ist das so“, oder wenn du ein fertiges Bild gegen den Sollwert prüfst.
Vermessen wurde an erfolgreichen Streamer-Clips auf TikTok (Bild für Bild und Tonspur für Tonspur), danach in mehreren Runden nach Rückmeldung angepasst.

## 1. Format

| Was | Wert |
|---|---|
| Bild | 1080 x 1920, hochkant, 60 Bilder je Sekunde (30, wenn die Quelle nur 30 hat) |
| Länge | 7 bis 60 s, die meisten 15 bis 45 s. So lang, wie der Witz trägt, nie gestreckt |
| Datei | MP4 (H.264, AAC), unter 50 MB, damit sie überall hochgeladen werden kann |
| Lautheit | -12 LUFS, Spitzen unter -1 dBTP |
| Freie Zone | unten rund 400 Pixel und rechts rund 130 Pixel verdeckt die App mit Knöpfen und Text. Dort liegt nie etwas, das man lesen muss |

## 2. Die vier Aufbauten

![Die vier Aufbauten](bilder/aufbauten.jpg)

| `modus` | Oben | Unten | Naht | Wann |
|---|---|---|---|---|
| `gameplay` | Facecam, 1080 x 780 | Spiel, Video oder Bildschirm, 1080 x 1140 | 780 | Cam plus irgendetwas anderes. Der häufigste Fall |
| `fullcam` | Streamer, 1080 x 1000 | echtes Bild zum Thema, 1080 x 920 | 1000 | er ist allein im Bild und redet über etwas, das man sehen sollte |
| `call` | wer redet, 1080 x 960 | wen es betrifft, 1080 x 960 | 960 | mehrere Streamer, jeder mit eigener Cam |
| `voll` | eine Kamera füllt alles, der Ausschnitt folgt der Person | | keine | IRL, Event, Besuch, oder ein Streamer allein ohne Thema zum Zeigen |

**Das Gesicht in der Cam:** ganz im Bild, mit etwas Luft über den Haaren. Die Gesichtshöhe liegt bei 34 bis 40 Prozent der Feldhöhe. Der Ausschnitt fährt weich mit (0,3 s geglättet), die Augen bleiben knapp über der Mitte.

## 3. Der Einstieg: 0,3 Sekunden, immer gleich

![Intro Bild für Bild](bilder/intro.jpg)

Das ganze Bild knallt heran, strahlenförmig verwischt, schwingt einmal über und steht. Der erste Untertitel ist schon da, der Sound (`intro`) sitzt auf Bild 0.

| Zeit | Größe | Verwischt | Versatz |
|---|---|---|---|
| 0,00 s | 40 % | sehr stark | |
| 0,03 s | 62 % | stark | |
| 0,07 s | 82 % | deutlich | 40 px tiefer |
| 0,10 s | 99 % | kaum | 125 px tiefer |
| 0,13 s | 112 % | leicht | 90 px tiefer |
| 0,17 s | 106 % | keine | 75 px höher |
| 0,30 s | 100 % | keine | |

Danach nie wieder so etwas im Video. Der Knall ist nur für den Daumen, der gerade weiterwischen will.

## 4. Untertitel

![Ein Untertitel springt auf](bilder/untertitel.jpg)

- **Schrift:** Impact, Großbuchstaben, **132 Pixel**, bei Pointenwörtern 150 bis 168. Weiß oder Personenfarbe, schwarze Kontur mit 10,5 % der Schriftgröße (rund 14 Pixel), dazu ein weicher Schatten.
- **Platz:** genau auf der Naht, waagerecht mittig. Bei `voll` auf Höhe 1290.
- **Breite:** höchstens 960 Pixel. Was breiter wäre, wird von selbst kleiner. Darum lieber teilen als quetschen.
- **Menge:** 1 bis 3 Wörter, gut sind höchstens 13 Zeichen, ab 19 meldet sich die Prüfung.
- **Aufspringen:** 0,00 s bei 84 % und leicht unscharf, 0,05 s bei 111 %, 0,13 s bei 100 %. Danach steht das Wort still.
- **Takt:** Jeder Block steht so lange, wie er gesprochen wird. Lücken unter 0,28 s werden geschlossen, damit nichts flackert.
- **Farben:** Streamer weiß. Zweite Person gelb, dritte orange, vierte rosa, dann Grün. Türkis gehört den Handlungen in Sternchen (`*SCHREIT*`). Rot nur in Ausnahmen, es liest sich schlecht neben dem roten Blitz.

## 5. Blitze

| Rot (Pointe, Schock, falsch) | Grün (richtig, gut, geschafft) | Weiß (Umschalten, Zeitsprung) |
|---|---|---|
| ![](bilder/blitz-rot.jpg) | ![](bilder/blitz-gruen.jpg) | ![](bilder/blitz-weiss.jpg) |

- Die Farbe liegt über dem **ganzen** Bild, auch über dem Text.
- 0,00 s: nur gefärbt. 0,05 bis 0,08 s: Höhepunkt, das Bild ist überstrahlt und weich. 0,15 s: wieder scharf, die Farbe klingt bis 0,6 s aus (Weiß schon bis 0,25 s).
- Dazu ein winziger Rückstoß der Kamera (1,6 %).
- Rot ist `#d61a22`, Grün ist `#1ecd32`. Helle Flächen, zum Beispiel eine weiße Wand, werden kaum aufgehellt, sonst wäre der Blitz dort weiß.
- **Wie oft:** 1 in kurzen Clips, 2 bis 3 auf 30 s, mindestens 4 s auseinander. Weiße Blitze zählen nicht mit, sie sind nur der Kleber an einer Umschaltstelle.

## 6. Kamera

- **Das Bild atmet.** Es wächst in 7 s um knapp 3 Prozent und geht in 7 s wieder zurück. Man sieht es nicht, aber ohne wirkt das Video tot.
- **Gezielte Zooms:** selten, auf 1,05 bis 1,10, mindestens 0,7 s heran, 0,6 s zurück. Einer je 7 s ist die Obergrenze, die meisten Videos haben einen einzigen: auf die Pointe zu.
- Der Zoom nimmt alles mit: beide Felder, Naht und Text. Nie zoomt nur ein Feld.
- Kein Wackeln, kein Hüpfen auf einzelne Wörter, keine Zoom-Stufen nacheinander.

## 7. Bilder unten (nur `fullcam`)

![Ein Bild kommt herein](bilder/bild-kommt.jpg)

- Das Bild schiebt sich in 0,22 s weich von unten herein und bewegt sich dann langsam (8 bis 10 % über seine ganze Dauer): heran, zurück, nach links oder rechts.
- Bilder wechseln nicht schneller als alle 2 s.
- Cover und Logos ploppen als Aufkleber auf (0,13 s), dahinter wird das Feld unscharf und 22 % dunkler. Zwei Cover stehen links und rechts.
- Kam das Wort, kommt das Bild. Nicht vorher, nicht eine Sekunde später.

## 8. Ton

Alle Werte gegen die Stimme gemessen. `ausgabe/ton.jpg` zeigt sie als Kurven.

| Spur | Pegel | Woran man es merkt |
|---|---|---|
| Stimme und Clip | das Lauteste | jedes Wort verständlich, auch am Handy |
| Soundeffekte | 5 bis 9 dB leiser | man hört sie klar, sie übertönen kein Wort |
| Hintergrundmusik | 25 leiser | leise, aber hörbar. Sie füllt die Pausen, niemand muss gegen sie anhören |

- Schreit jemand und redet danach leise, gleicht die Engine das an. Der Schrei bleibt der lauteste Moment.
- Die Musik läuft vom ersten bis zum letzten Bild durch und weicht der Stimme ein wenig aus.
- Ein Effekt klingt immer ganz aus. In den letzten 1,1 s beginnt keiner mehr.

## 9. Was dieser Stil nie macht

Viele Clip-Seiten machen das anders, hier ist es bewusst weggelassen:

| Nie | Warum |
|---|---|
| Überschrift oder erklärender Text am Anfang | nimmt Spannung und verdeckt Gesichter. Was man wissen muss, sagt der Clip selbst |
| Emojis, Pfeile, rote Kreise | sieht billig aus |
| Bilder oder Aufkleber, wenn zwei oder mehr Gesichter zu sehen sind | man will die Gesichter sehen |
| Stockfotos, Symbolbilder zu einzelnen Wörtern | lenkt vom Witz ab |
| Melodien als Effekt (traurige Geige, Jubelmusik) | macht aus einem Lacher einen Sketch |
| Benachrichtigungstöne (Discord, WhatsApp, iPhone) | jeder greift zum eigenen Handy |
| schnelle oder viele Zooms, ständiges Hin und Her | man wird seekrank und verliert den Faden |
| Abspann, „Folgt für mehr“ | nach der Pointe ist Schluss |

## 10. So nicht, sondern so

![Falsch und richtig nebeneinander](bilder/falsch-richtig.jpg)

Vergleiche damit deine `ausgabe/bilder.jpg`, bevor du baust.

## Bildnachweise

- Hollywood-Schild in „falsch und richtig“: Gnaphron, [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/), [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Hollywood_sign_%288485145044%29.jpg), zugeschnitten.
- Konzertfotos in „Aufbauten“, „Ein Bild kommt herein“ und „falsch und richtig“: siehe [alben](videos/alben/ERKLAERUNG.md).
- Alle anderen Bilder sind Ausschnitte aus den fünf Referenzvideos. Die Clips gehören den Streamern, die dort genannt sind.
