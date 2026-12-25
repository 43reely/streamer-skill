# mew2: Facecam oben, Geschehen unten, 30 Sekunden

**Vorbild für:** den häufigsten Fall, Cam plus etwas anderes (`modus: "gameplay"`): Spiel, Karten, Tisch, Bildschirm. Außerdem Vorbild für einen Clip, bei dem das Beste erst **nach** dem Clip kam.

| | |
|---|---|
| Original | https://www.twitch.tv/trymacs/clip/BlindingFragileDumplingsKAPOW-Dp4kNoIJrXBp6h5Y (Titel „RGB Mew“) |
| Vorbereitet mit | `--danach 40` (der zweite Höhepunkt kam 30 s nach dem Clip) |
| Behalten | 30,2 von 70 s |
| Zum Ansehen | [bilder-1.jpg](bilder-1.jpg), [bilder-2.jpg](bilder-2.jpg), [quelle.jpg](quelle.jpg), [ton.jpg](ton.jpg), [schnitt.json](schnitt.json), [video.mp4](video.mp4) |

Wie dieser Clip vom Link bis zum fertigen Video entstanden ist, mit allen Befehlen und Ausgaben: [BEISPIEL.md](../../BEISPIEL.md).

![Original und Ergebnis](quelle.jpg)

## Der Witz in einem Satz

Der Chat fragt, ob schon ein deutscher Streamer das RGB Mew gezogen hat, Trymacs sagt „Ich weiß es nicht“ und deckt es im selben Atemzug auf.

## Wie man darauf kommt

- **Titel:** „RGB Mew“, die Karte also. Der Stream-Titel erklärt den Rest: „Jagd nach dem RGB Mew“.
- **Chat:** Nach drei Sekunden steht dort die Frage, nach zehn liest er sie vor, vier Sekunden später schreit er. Danach explodiert der Chat: 40 Nachrichten in 4 Sekunden, vorher waren es höchstens 3. Und einer schreibt „Was ein TIMING“, damit ist der Witz benannt.
- **Bild:** Die Hand deckt die Karte auf, während Trymacs noch redet.

## Sekunde für Sekunde

![Teil 1](bilder-1.jpg)
![Teil 2](bilder-2.jpg)

| Fertig | Im Original | Was passiert | Warum so |
|---|---|---|---|
| 0,0 bis 2,6 | 10,4 bis 13,0 | „Hat ein deutscher Streamer schon RGB Mew gezogen?“ | die Frage zuerst, sie wird vorgelesen, also reicht der Untertitel |
| 2,6 bis 4,3 | 13,0 bis 14,7 | Pause, dann „Ich weiß es nicht“ | die Pause bleibt: Unten deckt die Hand gerade auf |
| 4,4 | 14,9 | **grüner Blitz** genau auf den Schrei, der Zoom läuft schon (1,08) | geschafft, das ist gut. Darum Grün |
| 4,4 bis 11,4 | 14,9 bis 22,9 | `*SCHREIT*`, „Oh Gott!“ | zwei Sekunden Schreien und die Hände im Gesicht bleiben ganz |
| 11,4 bis 22,7 | 23,7 bis 49,4 | „Ich hab losgelassen“, „Ich will die Karte nicht anfassen“ | unten fährt das Bild auf die Karte: Jetzt will man **sie** sehen |
| 22,7 bis 26,6 | 55,6 bis 59,5 | „Ich habe **63.000 €** ausgegeben“, **roter Blitz, Vine Boom** auf dem Ende von „ausgegeben“ | der zweite Höhepunkt. Zahl größer und lesbar geschrieben |
| 26,6 bis 30,2 | 62,0 bis 66,2 | „um die seltenste Pokémon-Karte zu ziehen aller Zeiten“ | der Satz wird zu Ende gesagt, dann Schluss |

## Was rausflog, was blieb

- **Raus:** gut 10 s Karten sortieren am Anfang, jedes dritte „Ach du Scheiße“, lange Pausen, in denen nur geatmet wird.
- **Geblieben:** Frage, Pause, Schrei, Hände im Gesicht, ein ungläubiger Satz nach dem anderen.

## Effekte

Zwei farbige Blitze, ein Zoom, eine Fahrt im unteren Bild. Musik: `kairi_crystal`, Teil `beat`. Chaos braucht Tempo.

![Lautstärken](ton.jpg)

## Kniffe im Plan

- **Kein Spiel, trotzdem `gameplay`:** oben der Kopf, unten die Hand mit der Karte. Die Erkennung hielt den Clip für `fullcam`, weil es nur ein einziges Kamerabild ist. In `uebersicht.jpg` sieht man sofort, dass es zwei Bereiche gibt.
- **Schrei gegen Flüstern:** Zwischen der leisesten und der lautesten Stelle liegen 27 dB. Die Engine gleicht das an, sonst versteht am Handy niemand die Frage, und ohne Frage gibt es keinen Witz.
- `gesicht_tiefer` -0.02: Beim Schreien geht der Kopf nach hinten, so bleibt oben Platz.
- **Der Chat läuft bei diesem Stream hinter dem Kopf durch.** Ganz weg bekommt man ihn nicht, ohne den Kopf anzuschneiden. Also so eng wie möglich: `sperren` hält den großen Block darüber draußen, `rect` beginnt knapp neben der Schulter. Liegt der Chat dagegen **neben** der Person, muss er ganz verschwinden.

## Das war in früheren Fassungen falsch

- **Fünf Blitze auf 30 Sekunden.** Zusätzlich lagen welche auf „Ach du Scheiße“, „Ich kann es nicht glauben“ und „losgelassen“. Die zwei echten Höhepunkte gingen darin unter. Zwei sind richtig.
- Andere Seiten hatten denselben Moment geschnitten, aber mit der Auflösung als Text im Bild („zieht SELTENSTE Karte“). Damit ist die Spannung weg, bevor es losgeht.
