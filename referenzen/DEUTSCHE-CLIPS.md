# Was bei deutschen Streamer-Clips auf TikTok funktioniert

Für die Recherche in Schritt 1. **Was** erzählt wird, wie viel stehen bleibt und wo Schluss ist, schaut man sich hier ab. **Wie** es aussieht, bleibt immer der eigene Stil ([STIL.md](STIL.md)). Grundlage: 13 Clips mit 90.000 bis 2,2 Millionen Aufrufen, angesehen am 23.12.2026.

## So recherchierst du in zwei Minuten

```
python recherche.py kanal peak.twitch.de eliasn97clips --suche rohat      neueste Videos dieser Kanäle, nach Aufrufen sortiert
python recherche.py ansehen <tiktok-link>                                 lädt eines und legt einen Bilderbogen an
```

1. Zwei passende Kanäle aus der Liste unten abfragen, mit dem Namen des Streamers als Suchwort.
2. Gibt es denselben Moment schon, höchstens eines davon ansehen: Wo fängt es an, wo hört es auf, was fehlt?
3. Zwei Sätze für dich notieren: „So machen es die anderen. Das mache ich anders.“ Dann weiter.

Kommt bei TikTok ein Bilderrätsel: nicht lösen, ohne weitermachen. Nur ansehen, nichts liken, nichts kommentieren.

## Startliste der Kanäle

Aufrufe: Mitte der letzten 25 Videos und bestes darunter, Stand 23.12.2026. Das ändert sich schnell, vor jedem Clip frisch nachsehen.

| Kanal | üblich | bestes | Themen |
|---|---|---|---|
| @papaplatte (sein eigener) | 111.000 | 2,0 Mio. | Papaplatte, Gaming |
| @eliasn97clips | rund 50.000 | 677.000 | Eli |
| @deutscheclips_de | 43.000 | 870.000 | Rohat, Marli, Trymacs, Reaktionen |
| @goty_eliasn97 | 39.000 | 340.000 | Eli, Willy, Fußball |
| @peak.twitch.de | 24.000 | 1,1 Mio. | Trymacs, Papaplatte, Hugo, draußen und auf Events, handwerklich der beste |
| @eliasn97.daily | 15.000 | 1,6 Mio. | Eli, Gespräche |
| @twitchleaksde | 14.000 | 2,2 Mio. | Rohat, Fibii, Rosemondy, kurze Situationskomik |
| @coachlimclips_ | 11.000 | 89.000 | CoachLim |
| @marli_zone, @marli.clips3 | 6.000 bis 9.000 | 815.000 | Marli |

Andere Streamer: im Browser `tiktok.com/tag/<name>` öffnen und die Kanäle nehmen, die dort mehrfach auftauchen. Bei anderen Sprachen genauso, der Rest des Skills gilt unverändert.

## Was die Erfolgreichen gemeinsam haben

1. **Der Dialog bleibt ganz.** Kein Zerhacken. Die Vorgeschichte ist drin, sonst versteht niemand, warum es lustig ist. 10 bis 76 s, die meisten 15 bis 45 s.
2. **Gesichter sind das Bild.** Reden Leute miteinander, wird nichts dazwischengeblendet. Kein Stockfoto, kein Logo, kein Aufkleber.
3. **Zu sehen ist, wer gerade wichtig ist.** Nach der Pointe kommt sofort das Gesicht dessen, den sie trifft.
4. **Es geht sofort los.** In 10 von 13 Clips ist schon in der ersten Viertelsekunde jemand zu hören.
5. **Der Schluss sitzt auf der Reaktion** oder dem letzten Satz, danach nichts mehr. Kein Abspann, kein Folgen-Aufruf.
6. **Wenig Effekte.** Schwarzweiß bei etwas gespielt Traurigem, ein langsamer Zoom, das war es meistens. Rote und grüne Blitze sind schon mehr als üblich, deshalb nur auf die eine oder andere Stelle.
7. **Untertitel in der Farbe der Person**, 1 bis 3 Wörter auf einmal.

## Was dieser Stil bewusst anders macht

- **Keine Überschrift.** Die meisten Kanäle legen ab dem ersten Bild einen weißen Kasten ins Video („Das ist schnell eskaliert“). Hier nie: Er verdeckt Gesichter und nimmt die Spannung. Was man wissen muss, sagt der Clip selbst. Fehlt etwas, holt man die Vorgeschichte mit `--davor`.
- **Leise Musik unter allem.** Viele lassen den Clip nackt. Mit Musik entsteht zwischen den Worten kein Loch.
- **Näher am Gesicht und schärfer.** Nahe Cams werden scharf und flüssig gerechnet.

## Aufbauten, die gut liefen

| Aufbau | Beispiel | Hier |
|---|---|---|
| Cam oben (rund 45 %), Spiel oder Video unten | Papaplatte in GTA, 2,0 Mio. | `gameplay` |
| zwei Gesichter übereinander, unten wechselt es | Eli und Gäste am Tisch, 1,6 Mio. | `call`, auch wenn alle in **einem** Raum sitzen |
| draußen oder Event: ein Ausschnitt springt von Person zu Person | „Traurige Szene“, 1,1 Mio. | `voll` |
| Cam, Bildschirm und zweiter Streamer | „Eli verarscht Coach“, 677.000 | `gameplay`, der zweite Streamer bei Bedarf unten |

## Was macht einen Clip zum guten Video?

Beim Aussuchen (`python finden.py <streamer>`) auf diese Punkte achten, je mehr, desto besser:

- Man versteht die Lage in zwei Sekunden, ohne den Stream zu kennen.
- Es gibt **eine** Pointe, nicht fünf halbe.
- Man sieht das Gesicht, wenn es passiert.
- Jemand reagiert darauf.
- Der ganze Stream ist noch online (Spalte ganz rechts), dann lässt sich der Clip verlängern.

Schlecht geeignet: Insider über Leute, die niemand kennt, lange Spielszenen ohne Kommentar, Streit mit echtem Ernst, alles mit Leuten, die offensichtlich nicht gefilmt werden wollen.
