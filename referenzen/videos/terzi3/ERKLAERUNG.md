# terzi3: eine Kamera, vier Leute, 50 Sekunden

**Vorbild für:** IRL, Event, Besuch, Podcast. Alle stehen vor **einer** Kamera, der Ausschnitt springt von Person zu Person wie eine zweite Kamera (`modus: "voll"`). Außerdem Vorbild für lange Clips, die kräftig gekürzt werden müssen.

| | |
|---|---|
| Original | https://www.twitch.tv/papaplatte/clip/BusyAstuteLapwingHotPocket-IPTV-kUJxm6X0bSa (Titel „Trymacs Bruch“) |
| Vorbereitet mit | `--danach 30` (die Auflösung kam erst nach dem Clip), danach `python personen.py terzi3 trymacs=... kappe=... blond=... locke=...` |
| Behalten | 50,1 von 94 s |
| Zum Ansehen | [bilder-1.jpg](bilder-1.jpg), [bilder-2.jpg](bilder-2.jpg), [bilder-3.jpg](bilder-3.jpg), [quelle.jpg](quelle.jpg), [ton.jpg](ton.jpg), [schnitt.json](schnitt.json), [video.mp4](video.mp4) |

![Original und Ergebnis](quelle.jpg)

## Der Witz in einem Satz

Trymacs regt sich über einen Tee am Platz auf, erfährt nebenbei das Schlimmste („Dein Terzi ist tot, ne?“), legt sich beleidigt ins Bett, und dann stimmt es gar nicht.

## Wie man darauf kommt

- **Titel:** „Trymacs Bruch“. Der Ausraster ist also das Thema. **Aber die Pointe ist er nicht:** Die ist der Satz ganz am Ende, der ihn überflüssig macht („Der Terzi ist nicht tot“). Der fehlte im Clip und kam über `--danach` dazu.
- **Muss man das Spiel kennen?** Nein. „Terzi“ ist ein gezähmtes Tier in ARK. Wer das nicht weiß, sieht trotzdem: Jemand hat etwas verloren und geht. Deshalb wird nichts erklärt.
- **Bild:** Die drei anderen grinsen, während Trymacs schimpft. Das ist die halbe Komik.

## Sekunde für Sekunde

![Teil 1](bilder-1.jpg)
![Teil 2](bilder-2.jpg)
![Teil 3](bilder-3.jpg)

| Fertig | Zu sehen (`wer`) | Was passiert | Warum so |
|---|---|---|---|
| 0,0 bis 12,7 | Trymacs plus immer einer daneben | schimpft über Müll und einen Tee | mitten im Satz rein, kein Vorspann. Neben dem, der schimpft, steht jemand, der grinst |
| 12,7 bis 13,8 | die zwei anderen, nah (1,45) | „Der Tee ist doch lecker, hä?“ | wer redet, ist im Bild. Eigene Farbe |
| 13,8 bis 17,9 | wechselt zum jeweils Sprechenden | „Du bist richtig aggressiv“ | so ruhig wie möglich: jedes Bild mindestens 0,8 s |
| 17,9 bis 18,8 | beide | **„Dein Terzi ist tot, ne?“** | ganz beiläufig gesagt, das macht es schlimm |
| 18,8 | | **roter Blitz, Vine Boom** auf dem Ende von „tot, ne?“ | der Wendepunkt |
| 18,8 bis 20,3 | nur Trymacs, nah (1,4) | „Was?“ | sofort das Gesicht dessen, den es trifft |
| 20,3 bis 35,8 | wieder zu zweit | „Ich leg mich ins Bett“, Serie, Folge 7 | der Abgang in Etappen. Wiederholungen sind raus |
| 35,8 bis 47,4 | nur Trymacs, dunkler Raum, aufgehellt | „Der Progress vom Tag ist weg“, „Ich bin raus!“, langsamer Zoom auf 1,08 | jetzt allein. Kein Blitz auf „raus“, der lag zu dicht vor der Pointe und nahm ihr die Wirkung |
| 47,4 bis 50,1 | einer der anderen | „Warte mal, der Terzi ist **nicht** tot“, **grüner Blitz** auf 49,3 | die Pointe, danach sofort Schluss |

## Was rausflog, was blieb

- **Raus:** 44 von 94 s. Atempausen, dreimal derselbe Satz, Weglaufen ohne etwas zu sehen, und alles nach der Pointe.
- **Geblieben:** jedes Grinsen der anderen, die Frage vor der Antwort, jeder Schritt des Abgangs einmal.
- Bei langen Clips zuerst die Pointe suchen, dann rückwärts fragen: Welche Sätze braucht man, damit sie sitzt? Alles andere ist ein Kandidat zum Kürzen.

## Effekte

Zwei farbige Blitze auf 50 Sekunden, ein Zoom. Musik: `ts_pmo`, ein Schlaflied mit Spieluhr. Der Gegensatz zu einem schmollenden Erwachsenen im Bett ist der Witz.

![Lautstärken](ton.jpg)

## Kniffe im Plan

- **So viele Gesichter wie möglich.** `"wer": ["trymacs", "kappe"]` legt den Ausschnitt in die Mitte zwischen beide. Ein einsamer Kopf ist die Ausnahme für den Moment, der ihn trifft.
- **Volle Höhe:** Der Ausschnitt ist nur 1,8-fach vergrößert und bleibt scharf.
- `sperren` hält Chat und Logo draußen, `rect` beginnt deshalb erst bei x 540.
- **Dunkles Zimmer:** `"hell": 1.5` zusammen mit `"weisspunkt": 0.4`. `hell` allein macht das Bild nur grau.
- `tracking_ruhe` 0.5, weil eine Handkamera wackelt.
- Bei 40,6 s ist der Kopf oben angeschnitten. Das liegt am Original, die Kamera selbst zeigt ihn dort nicht ganz. Mehr als da ist, kann kein Ausschnitt zeigen.

## Das war in früheren Fassungen falsch

- Ein dritter Blitz auf „Ich bin raus“, zwei Sekunden vor der Pointe.
- Im dunklen Zimmer war am Handy nichts zu erkennen.
- Ein Ausschnitt wanderte kurz über den Chat. `pruefen.py` rechnet das jetzt nach.
