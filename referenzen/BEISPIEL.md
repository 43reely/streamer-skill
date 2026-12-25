# Ein Clip von Anfang bis Ende

Derselbe Weg, den jeder Clip nimmt, hier einmal ganz: jeder Befehl, was er ausgibt (gekürzt mit `…`), und jede Entscheidung mit Grund. Heraus kommt das Referenzvideo [mew2](videos/mew2/ERKLAERUNG.md), der fertige Plan dazu ist [videos/mew2/schnitt.json](videos/mew2/schnitt.json).

Es ist mit Absicht kein glatter Fall. Die Erkennung liegt beim Aufbau daneben, die Mitschrift hat Fehler, und das Beste kommt erst nach dem Ende des Clips. Genau an solchen Stellen entscheidet sich, ob ein Video gut wird.

1. [Nachricht und erster Befehl](#1-nachricht-und-erster-befehl)
2. [Lesen: `kontext.txt`](#2-lesen-kontexttxt)
3. [Ansehen: drei Bilder](#3-ansehen-drei-bilder)
4. [Der Witz in einem Satz](#4-der-witz-in-einem-satz)
5. [Den Plan schreiben](#5-den-plan-schreiben)
6. [Vorschau](#6-vorschau)
7. [Bauen und prüfen](#7-bauen-und-prüfen)
8. [Die Antwort](#8-die-antwort)
9. [Eine Änderung nachträglich](#9-eine-änderung-nachträglich)

---

## 1. Nachricht und erster Befehl

> „Benutz den Streamer-Skill und mach aus diesem Link einen Clip: https://www.twitch.tv/trymacs/clip/BlindingFragileDumplingsKAPOW-Dp4kNoIJrXBp6h5Y“

Zuerst wie vor jedem Clip `python start.py`. Es dauert ein paar Sekunden: neueste Fassung, alle Programme da, kein eigener Stil gespeichert.

```
Fassung 1.1 vom 25.12.2026, das ist die neueste
Programme und Modelle: alles da
Eigener Stil: noch keiner, es gilt der Standard

ALLES BEREIT. Weiter mit:  python vorbereiten.py <kurzer-name> "<clip-link>"
```

Der Streamer steht im Link. Als Ordnername reicht etwas Kurzes: `trymacs-mew`. Der Befehl läuft im Hintergrund:

```
python vorbereiten.py trymacs-mew "https://www.twitch.tv/trymacs/clip/BlindingFragileDumplingsKAPOW-Dp4kNoIJrXBp6h5Y" --danach 40
```

**Warum `--danach 40`?** Der Clip bei Twitch ist 30 Sekunden lang und hört auf, während der Streamer mit den Händen im Gesicht dasitzt. Was er sagt, sobald er wieder reden kann, fehlt. Der Stream ist noch online, also 40 Sekunden mehr. Meistens merkt man so etwas erst beim Ansehen. Dann unter neuem Namen noch einmal vorbereiten: Das kostet drei Minuten und hat hier den zweiten Höhepunkt gebracht.

```
  [69 s] geladen und umgerechnet
  [81 s] Einblendungen
  [178 s] Bild erkannt
  [178 s] Worte gehoert
  [190 s] Boegen
Fertig in 194 s. Alles liegt in …/03_Produktion/trymacs-mew/
  lesen:    arbeit/kontext.txt
  ansehen:  arbeit/uebersicht.jpg, arbeit/stille.jpg, arbeit/mund.jpg
  aendern:  schnitt.json
```

**In den drei Minuten: kurz recherchieren.** Zwei Suchen haben gereicht:

- Trymacs öffnet Pokémon-Karten im Stream, das RGB Mew ist die seltenste davon. Damit ist klar, warum jemand deswegen schreit.
- Andere Seiten hatten denselben Moment schon geschnitten, mit der Auflösung als Text im Bild („zieht SELTENSTE Karte“). Damit ist die Spannung weg, bevor es losgeht. Wir verraten nichts.

## 2. Lesen: `kontext.txt`

Die Datei hat eine Seite. Das hier steht darin, und das macht man daraus:

| In `kontext.txt` | Was es heißt |
|---|---|
| `titel: RGB Mew` | es geht um eine Karte, und so schreibt man sie |
| `stream_titel: 5.000€ Opening Jagd nach dem RGB Mew!` | er sucht sie den ganzen Abend. Das erklärt den Schrei |
| `Szene 0.00 bis 70.03 s: fullcam … Cam [0, 0, 1920, 1080]` | die Erkennung hält alles für eine große Cam. **Verdächtig**, gleich im Bild nachsehen |
| `10.62 bis 13.46 Hat ein deutscher Streamer schon RGB-Mio gezogen?` | „Mio“ ist verhört, der Titel sagt `MEW` |
| `14.02 bis 18.88 Ich weiß es nicht Oh mein Gott Oh Gott` | Antwort und Fund in einem Atemzug |
| `56.90 bis 66.30 Ich habe 63.000 Euro ausgegeben, um die seltenste, um die seltenste Pokémon-Karte zu ziehen aller Zeiten.` | der zweite Höhepunkt, samt Versprecher |
| Chat, `3 s: Hat ein deutscher Streamer schon RGB Mew gezogen?` | die Frage kam aus dem Chat, er liest sie nur vor |
| Chat, `je 4 s: … 1 3 3 0 (40) 36 (41) …` | ab Sekunde 16 schreiben plötzlich alle. Der Chat hängt 2 bis 8 s hinterher, das Ereignis liegt also zwischen 10 und 15 |
| Chat, `37 s: Was ein TIMING HAHAHA` | **der Schlüssel.** Nicht die Karte ist der Witz, sondern dass sie genau auf die Frage kommt |
| `Am Ende wird noch geredet, wie immer im Stream` | nicht bis zum Schluss laufen lassen, eine der genannten Stellen nehmen |
| `== MUSIK == zelda_title_theme, Teil ocarina … (reihum gezogen)` | eine ruhige Ocarina unter lautem Geschrei. Das beißt sich, später wechseln |

## 3. Ansehen: drei Bilder

**`uebersicht.jpg`, jede Sekunde ein Bild.** Links liegt ein Tisch mit Karten, rechts unten sitzt der Streamer ohne Rahmen davor. Das sind zwei Bereiche, also `gameplay` und nicht `fullcam`. Außerdem sieht man: Bei 15 s ist die grüne Karte da, ab 24 s hat er die Hände im Gesicht, ab 44 s liegt sie allein auf dem Tisch.

**`raster.jpg`, dasselbe Bild mit Pixelgitter.** Nur nötig, wenn der Aufbau falsch erkannt wurde, so wie hier. Die Werte liest man einfach ab:

![Raster mit den drei Ausschnitten](videos/mew2/raster.jpg)

| Ausschnitt | Abgelesen | Worauf es ankommt |
|---|---|---|
| `cam`, rot | `[1230, 420, 690, 660]` | Kopf ganz, Luft darüber für den Schrei. Je enger, desto weniger Chat |
| `spiel`, gelb | `[400, 75, 900, 950]` | hierhin hält er jede Karte. Fast quadratisch, die Cam ist nicht mit drauf |
| `spielfahrt`, weiß | `[610, 150, 620, 654]` | dort liegt die Karte am Ende. Gleiches Seitenverhältnis, nur näher |

**`stille.jpg`, alle Stellen ohne Worte.** Grün heißt „da bewegt sich etwas“, nicht „das ist gut“. Entscheiden musst du:

| Stelle | Im Bild | Entscheidung |
|---|---|---|
| 0,0 bis 10,6 | er sortiert Karten | raus, das ist Anlauf |
| 12,7 bis 14,0 | er blättert, noch weiß niemand etwas | **bleibt**, das ist die Pause zwischen Frage und Antwort |
| 26,6 bis 30,6 | Hände im Gesicht, vier Sekunden lang | eine Sekunde bleibt, danach passiert nichts Neues |
| 41,5 bis 56,0 | er beugt sich zur Karte, sagt ab und zu etwas | nur der Satz bei 48 s bleibt |
| 58,8 bis 59,9 | er schaut stumm geradeaus | raus. Nur 0,4 s bleiben, damit der Blitz ausklingt |

`mund.jpg` war hier nicht nötig. Es redet nur einer.

## 4. Der Witz in einem Satz

> „Aus dem Chat kommt die Frage, ob schon ein deutscher Streamer das RGB Mew gezogen hat. Trymacs sagt ‚Ich weiß es nicht‘ und deckt es im selben Satz auf (14,4 s), dann schreit er zwei Sekunden lang.“

Das kommt so in `witz`. Aus dem Satz folgt alles Weitere: Frage, Antwort und Fund dürfen nicht zerschnitten werden. Die Frage muss als Untertitel lesbar sein. Der erste Blitz gehört auf den Schrei.

## 5. Den Plan schreiben

`schnitt.json` ist schon da und lässt sich bauen. Geändert wird nur, was nicht stimmt, alles in einem Durchgang.

### Aufbau

Vorher, so erkannt:

```json
"szenen": [{"von": 0.0, "bis": 70.033, "modus": "fullcam", "naht": 1000,
            "cam": [0, 0, 1920, 1080], "cam_zoom": 1.71, "spiel": null}]
```

Danach:

```json
"szenen": [{"von": 0.0, "bis": 70.033, "modus": "gameplay", "naht": 780,
            "cam": [1230, 420, 690, 660], "cam_zoom": 1.2, "spiel": [400, 75, 900, 950]}],
"spielfahrt": [{"von": 23.65, "bis": 70.033, "rect": [610, 150, 620, 654]}],
"gesicht_tiefer": -0.02
```

`gesicht_tiefer` ist hier leicht negativ, weil er beim Schreien den Kopf nach hinten wirft. So bleibt oben Platz.

### Was bleibt: `teile`

Aus 70 Sekunden werden 30:

| Bleibt | Was | Warum |
|---|---|---|
| 10,42 bis 18,75 | Frage, Pause, „Ich weiß es nicht“, Karte, Schrei | der ganze Witz am Stück, **kein einziger Schnitt darin** |
| 19,3 bis 20,75 | „Oh Gott!“ | |
| 21,3 bis 22,9 | „Ach du Scheiße!“ | einmal. Er sagt es noch dreimal, das fliegt raus |
| 23,65 bis 27,7 | Hände im Gesicht, er kann es nicht fassen | eine Sekunde ohne Worte bleibt am Ende stehen |
| 32,6 bis 35,1 | „Ich hätte nicht gedacht, dass es die wirklich gibt. Ich kann es nicht glauben.“ | |
| 36,35 bis 38,35 und 40,3 bis 41,6 | „Ich hab losgelassen.“ „Ich hab's losgelassen.“ | das zweite Mal leiser und ungläubiger, es trägt noch |
| 47,95 bis 49,4 | „Ich will die Karte nicht anfassen.“ | der leiseste, lustigste Satz |
| 55,55 bis 59,5 | „Es ist da. Ich habe 63.000 € ausgegeben“ | zweiter Höhepunkt |
| 61,95 bis 63,15 | „um die seltenste“ | er sagt es zweimal, nur das zweite bleibt |
| 63,85 bis 66,19 | „Pokémon-Karte zu ziehen aller Zeiten.“ | Satz zu Ende, Schluss |

**Der Anfang** liegt 0,2 s vor dem ersten Wort der Frage. **Der Schluss** liegt auf dem Ende des Satzes. Danach sagt er dasselbe noch zweimal mit anderen Worten.

### Untertitel: `worte`

| Im Entwurf | Geändert auf | Grund |
|---|---|---|
| `SCHON RGB-MIO` | `STREAMER SCHON` / `RGB MEW` | verhört. Und der Name bekommt eine eigene Einblendung |
| `ICH WEISS ES` / `NICHT OH` | `ICH WEISS` / `ES NICHT` | sinnvoll geteilt |
| `MEIN GOTT` / `OH GOTT` während des Schreis | `*SCHREIT*`, türkis, 150 px | die Worte gehen im Schrei unter |
| `OH GOTT` | `OH GOTT!`, 150 px | er ruft es |
| `63000 EURO` | `63.000 €`, 160 px | schnell lesbar, und es ist die Pointe |
| `UM DIE SELTENSTE` zweimal | einmal | der Versprecher ist herausgeschnitten |

### Betonen

```json
"blitze": [{"t": 14.86, "art": "gruen", "sound": "wink"},
           {"t": 59.36, "art": "rot", "sound": "vineboom"}],
"zoom": [{"von": 13.9, "bis": 16.9, "auf": 1.08}]
```

- **Grün auf den Schrei:** Er hat es geschafft, das ist etwas Gutes. Der Blitz sitzt auf dem ersten Moment des Schreis, `ES NICHT` ist da gerade zu Ende.
- **Rot auf das Ende von „ausgegeben“:** 63.000 € für eine Karte ist der Schock. Nicht auf die Zahl selbst, sonst deckt der Sound sie zu.
- **Ein Zoom,** er beginnt schon beim „Ich weiß es nicht“ und ist oben, wenn der Schrei kommt.
- **Was nicht betont wird:** „Ach du Scheiße“, „Ich kann es nicht glauben“, „losgelassen“. Alles gute Sätze, aber mit fünf Blitzen gingen die zwei echten Höhepunkte unter.

### Musik

```
python musik.py waehlen trymacs-mew --stimmung chaos
```

```
Kairi The Maid, Crystal of Faded Childhood, Teil beat, ab 42.685 s (passt zur Stimmung chaos)
```

Zu `chaos` passen Kairi Crystal und Veridis Quo, gezogen wurde das erste: schnell genug für den Ausraster. Der Befehl trägt es selbst in den Plan ein. Am Abstand von 25 zur Stimme ändert sich nichts, auch ein schneller Beat bleibt leise im Hintergrund.

## 6. Vorschau

```
python fertig.py trymacs-mew --vorschau
```

```
30.2 von 70.0 s des Clips behalten (43%)
Zooms: 1, ab 3.5 s auf das 1.08-fache
Blitze: gruen bei 4.4 s, rot bei 26.5 s
  PRUEFEN: Stille 0.44 s ab 16.94 s im fertigen Video, passiert da etwas?
  PRUEFEN: Ohne Worte, aber mit viel Bewegung, und weggeschnitten: 0.0 bis 8.5, 23.0 bis 23.8, … In stille.jpg nachsehen: Leerlauf oder passiert da etwas?
  PRUEFEN: SCHLUSS: 0.11 s spaeter geht es im Clip weiter mit 'Die'. Ist der Satz davor wirklich zu Ende?
  PRUEFEN: Einblendung [1320, 0, 320, 680] ragt in den Ausschnitt cam ab 0.0
Bilder: …/ausgabe/bilder.jpg
[  38 s] Vorschau fertig. bilder.jpg ansehen, Meldungen klaeren, dann  python fertig.py trymacs-mew
```

**Vier Meldungen, vier Antworten.** Eine Meldung ist kein Fehler, sondern eine Frage. Sie wird behoben oder begründet, nie übergangen:

| Meldung | Nachgesehen | Ergebnis |
|---|---|---|
| Stille ab 16,94 s | er ringt nach Worten, das Gesicht sagt alles | bleibt |
| viel Bewegung weggeschnitten | in `stille.jpg`: Karten sortieren, vorbeugen, zurücklehnen | Leerlauf, bleibt draußen |
| nach dem Schluss geht es weiter | der Satz „… aller Zeiten.“ ist fertig, danach wiederholt er sich | bleibt |
| Einblendung ragt in die Cam | der Chat läuft hinter seinem Kopf durch | geht nicht anders, ohne den Kopf anzuschneiden ([Fall 13](FAELLE.md#13-einblendungen-die-nicht-ins-video-gehören)) |

**Dann `bilder.jpg` ansehen**, 15 Bilder auf einem Blatt. Hier geprüft: Kopf überall ganz, auch beim Schreien. Die Karte unten vollständig, kein Finger der Cam im unteren Feld. Kein Untertitel über Augen oder Mund. Alles gut, also bauen.

## 7. Bauen und prüfen

```
python fertig.py trymacs-mew
```

Läuft im Hintergrund, je nach Rechner 2 bis 8 Minuten. Die wichtigen Zeilen:

```
Cams scharf gerechnet: 1 Abschnitte neu, der Rest war schon da
Alles schon fluessig, nichts zu tun.
  Lautstaerke angeglichen: 27 dB zwischen leise und laut, Aenderung -12 bis +6 dB
  Musik: Kairi The Maid, Crystal of Faded Childhood, ab 42.685 s, 25 unter der Stimme
  Ton: -12.1 LUFS, Spitze -1.8 dBTP, Stimme -22.2 dB, SFX: 0.00s intro, 4.44s wink, 26.49s vineboom
  Bild: 31 von 31 Sekunden neu gerechnet
  …/04_Fertig/trymacs-mew.mp4
  30.2 s, 60 fps, 47.4 MB, gebaut in 151 s
…
Sounds -6.6 dB gegen die Stimme
Musik kairi_crystal: 25 leiser als die Stimme (Ziel 25, je groesser desto leiser), zu hoeren in 74% der Zeit
  PRUEFEN: … (dieselben vier wie in der Vorschau)
```

- **Scharf gerechnet:** ja, denn der Kopf wird stark vergrößert. **Flüssig gerechnet:** nein, diese Cam hat schon 60 echte Bilder. Beides wird gemessen, du musst nichts entscheiden.
- **27 dB angeglichen:** So weit lagen die geflüsterte Frage und der Schrei auseinander.
- **Die vier Meldungen** sind dieselben wie in der Vorschau und schon beantwortet. Eine neue wäre ein Grund, noch einmal hinzusehen.

**`bogen.jpg` ansehen:** jede halbe Sekunde ein Bild, 61 Stück. Der Text sitzt überall auf der Naht, der Blitz bei 4,5 s liegt auf dem aufgerissenen Mund, der zweite auf „AUSGEGEBEN“, der Kopf ist nirgends angeschnitten.

**`ton.jpg` ansehen:** Blau, die Musik, läuft ohne Lücke durch und bleibt gut 20 unter Grau, der Stimme. Orange, die zwei Sounds, ragt nirgends über Grau hinaus. So soll es aussehen:

![Lautstärken](videos/mew2/ton.jpg)

## 8. Die Antwort

Kurz, mit dem Video. So zum Beispiel:

> Der Clip ist fertig, 30 Sekunden.
>
> Der Chat fragt, ob schon ein deutscher Streamer das RGB Mew gezogen hat, und Trymacs deckt es in derselben Sekunde auf. Ich habe 40 Sekunden aus dem Stream dazugeholt, weil er erst danach sagt, dass er 63.000 € dafür ausgegeben hat.
>
> Im Hintergrund läuft leise Crystal of Faded Childhood. Hinter seinem Kopf sieht man ein Stück vom Chat, das ließ sich nicht vermeiden, ohne ihn anzuschneiden.

Keine Liste aller Schritte, kein Eigenlob. Was unsicher ist, steht drin.

## 9. Eine Änderung nachträglich

Drei typische Nachfragen: Einmal bleibt alles, einmal ändert sich ein Wort, einmal nur der Ton.

### „Bei Sekunde 13 steht ‚im Leben nicht mehr wirklich gehalten‘. Heißt das nicht ‚für möglich gehalten‘?“

Der Satz ist wirklich schief. Trotzdem nicht nach Gefühl verbessern, sondern den Ton fragen. Der ganze Satz liegt im Original bei 24,6 bis 27,2 s:

```
python wortprobe.py trymacs-mew "24.6-27.2: Ich hab es nicht im Leben mehr wirklich gehalten | Ich hab es nicht im Leben für möglich gehalten"
```

```
24.6 bis 27.2 s
   -0.09  (gesamt   -1.1)  gehoert  Ich habe es nicht im Leben nicht mehr wirklich gehalten.
   -0.74  (gesamt   -8.1)  Lesart   Ich hab es nicht im Leben mehr wirklich gehalten
   -1.38  (gesamt  -15.2)  Lesart   Ich hab es nicht im Leben für möglich gehalten
  => KLAR: 'Ich habe es nicht im Leben nicht mehr wirklich gehalten.'
     Das ist keine deiner Lesarten. Ergibt es im Satz keinen Sinn, passt von deinen am besten: 'Ich hab es nicht im Leben mehr wirklich gehalten' (-0.74, die naechste hat -1.38)
```

Je näher an 0, desto besser passt der Text zum Ton, und am Ende steht das Urteil. Hier ist es eindeutig: Er verhaspelt sich, und genau so steht es im Untertitel. Also bleibt es, und das sagst du auch:

> Ich habe die Stelle noch einmal gegen den Ton gerechnet. Er sagt es wirklich so schief, vor Aufregung. Ich lasse es deshalb stehen, sonst stünde da etwas, das er nicht gesagt hat. Soll es trotzdem weg, nehme ich den Untertitel an der Stelle ganz raus.

### „Mach die 63.000 € gelb.“

Ein Feld in `schnitt.json`:

```json
{"von": 57.12, "bis": 58.38, "text": "63.000 €", "px": 160, "farbe": "gelb"}
```

Dann derselbe Befehl wie beim ersten Mal:

```
python fertig.py trymacs-mew
```

```
  Bild: 2 von 31 Sekunden neu gerechnet
  …/04_Fertig/trymacs-mew.mp4
  30.2 s, 60 fps, 47.5 MB, gebaut in 63 s
```

Mehr ist nicht zu tun. Welche Sekunden sich geändert haben, findet das Skript selbst heraus, der Rest des Bildes wird wiederverwendet.

### „Kannst du eine andere Musik nehmen?“

```
python musik.py waehlen trymacs-mew
python fertig.py trymacs-mew
```

```
  Bild: unveraendert, nur der Ton ist neu
```

---

**Das war der ganze Weg.** Bei den meisten Clips fällt die Hälfte davon weg, weil der Aufbau richtig erkannt wird und nichts nachgeholt werden muss.
