# Musik und Sounds

Zwei völlig verschiedene Dinge, nie verwechseln:

| | Hintergrundmusik | Soundeffekt |
|---|---|---|
| Was | eines von fünf ruhigen Stücken | kurzer Meme-Sound, 0,2 bis 1,6 s |
| Wann | vom ersten bis zum letzten Bild | genau auf einer Stelle |
| Wie laut | 25 unter der Stimme: leise, aber hörbar | 5 bis 9 dB unter der Stimme: klar zu hören |
| Aufgabe | Stimmung, kein Loch zwischen den Worten | Betonung einer Pointe |
| Melodie | ja | **nie** |

---

# Teil 1: Hintergrundmusik

## Die Regeln

1. **Jedes Video hat Musik im Hintergrund.** Ausnahmen: Im Clip läuft selbst Musik, um die es geht. Jemand erzählt von echtem Leid. Oder der Nutzer will keine.
2. **Sie wechselt von selbst.** `vorbereiten.py` zieht bei jedem Clip per Zufall einen der fünf Sounds, aber nie einen, der in den letzten beiden Videos dran war. So klingt ein Kanal nicht nach Endlosschleife. Welcher es geworden ist, steht unten in `kontext.txt`.
3. **Der Zufall ist der Normalfall.** Erst wenn du den Witz verstanden hast, einmal fragen: Beißt sich der Sound mit dem Ton des Clips? Nur dann wechseln (Tabelle unten). „Ein anderer wäre vielleicht noch schöner“ ist kein Grund.
4. **Nie zu laut.** Fest eingestellt sind 25 unter der Stimme. Gemessen wird, was das Ohr hört, halb wie über Kopfhörer, halb wie über einen Handy-Lautsprecher. Deshalb ist jeder Sound gleich leise, egal wie laut die Datei ist. Du musst nichts regeln.
5. **Sie setzt nie aus.** Nicht beim Lachen, nicht vor der Pointe, nicht am Schluss. Sie weicht der Stimme nur ein wenig aus und blendet mit dem letzten Bild aus.
6. **Nie Gesang.** Eine zweite Stimme macht die erste unverständlich. Die Einstiege in `musik.json` sind so gewählt, dass keiner kommt.
7. **Kein Einsatz auf der Pointe.** Die Musik hat keinen Drop, keinen Stopp, keinen Wechsel im Video. Dafür sind die Effekte da.

## Die fünf Sounds

| Name im Skill | Titel | So klingt er | Dafür | Dafür nicht |
|---|---|---|---|---|
| `veridis_quo` | Daft Punk, Veridis Quo | ruhiger elektronischer Beat mit Orgelmelodie, sehr gleichmäßig | **der Allrounder.** Lässige oder dreiste Ansagen, Konter, jemand bleibt bei etwas Verrücktem ganz ruhig | herzliche, wirklich ruhige Geschichten |
| `intervallo_ii` | Ennio Morricone, Intervallo II | Streicher und Klavier, langsam, wehmütig, wie eine alte Liebesszene | **gespieltes Drama.** Herzschmerz, Verrat, beleidigt sein, eine Kleinigkeit viel zu ernst nehmen | Geschrei, Hektik, echtes Leid |
| `ts_pmo` | Bedtime Baby Lullabies, Ts Pmo | Schlaflied mit Spieluhr, weich | **Quatsch im ernsten Ton.** Unschuldig getan, peinlich, genervt wegen nichts. Der Witz ist der Gegensatz | große Triumphe, alles richtig Laute |
| `zelda_title_theme` | Koji Kondo, Title Theme (Ocarina of Time) | Ocarina und Klavier, weit, ohne Schlagzeug, nostalgisch | **Geschichten.** Jemand erzählt, erinnert sich, sagt etwas Ehrliches, stille Komik | Hektik, Beleidigungen, schnelle Wortwechsel |
| `kairi_crystal` | Kairi The Maid, Crystal of Faded Childhood | zwei Teile: `ruhig` = dunkle, hallige Gitarren, `beat` = schneller, gebrochener Beat | `beat`: **Chaos**, Schreie, großer Gewinn, alle durcheinander. `ruhig`: tiefsinnige Sätze, nachts um drei | `beat` nie unter leises Erzählen |

## Passt er zum Clip? Die sechs Stimmungen

Hör auf den **Ton** des Clips, nicht auf das Thema. Ein trauriges Thema, über das alle lachen, ist `albern`.

| `--stimmung` | Woran du sie erkennst | Diese Sounds kommen in Frage |
|---|---|---|
| `cool` | dreist, trocken, selbstsicher, ein Konter, eine Ansage | `veridis_quo`, `kairi_crystal` |
| `drama` | jemand leidet übertrieben, ist beleidigt, verraten, verliebt | `intervallo_ii`, `zelda_title_theme` |
| `albern` | Quatsch, peinlich, unschuldig getan, kindisch | `ts_pmo`, `veridis_quo` |
| `ruhig` | jemand erzählt, es ist gemütlich oder herzlich | `zelda_title_theme`, `intervallo_ii`, `ts_pmo` |
| `nachdenklich` | tiefsinnig gemeint, spät in der Nacht, bitterernst | `zelda_title_theme`, `kairi_crystal`, `veridis_quo` |
| `chaos` | Geschrei, Ausraster, Gewinn, alle durcheinander | `kairi_crystal`, `veridis_quo` |

**Wann es sich beißt und du wechselst:** Schlaflied oder Ocarina unter zwei Minuten Geschrei. Schneller Beat unter einer leise erzählten Geschichte. Streicher unter einer lässigen Ansage, die ohne Drama gemeint ist. In allen anderen Fällen lassen.

```
python musik.py waehlen <name> --stimmung ruhig          Zufall, aber nur aus denen, die passen
python musik.py waehlen <name> --track kairi_crystal --teil beat --grund "er rastet aus"
python musik.py waehlen <name> --keine                   dieses Video ohne Musik
python fertig.py <name>                                  danach wie immer. War das Video schon fertig, bleibt das Bild, nur der Ton wird neu
```

## So wurde in den Referenzvideos entschieden

| Video | Ton des Clips | Sound | Warum |
|---|---|---|---|
| [traum](videos/traum/ERKLAERUNG.md) | sie erzählt ernst von ihrem Traum, er macht ihn trocken kaputt | `intervallo_ii` | alte Filmmusik nimmt den Traum ernst, dadurch fällt die Pointe tiefer |
| [terzi3](videos/terzi3/ERKLAERUNG.md) | er ist wegen nichts beleidigt und legt sich ins Bett | `ts_pmo` | ein Schlaflied für einen schmollenden Erwachsenen |
| [zitat](videos/zitat/ERKLAERUNG.md) | ein Rap-Zitat wird vorgetragen, als wäre es Goethe | `zelda_title_theme` | ruhig und feierlich, der Ernst macht es lustig |
| [mew2](videos/mew2/ERKLAERUNG.md) | er zieht die seltenste Karte und schreit | `kairi_crystal`, Teil `beat` | Chaos braucht Tempo |
| [alben](videos/alben/ERKLAERUNG.md) | lässige Ansage, dann stimmt es doch | `veridis_quo` | der Allrounder, reihum gezogen und passend, also gelassen |

## Ist sie leise genug? So prüfst du es ohne Ohren

`pruefen.py` misst nach und schreibt zum Beispiel `Musik ...: 25 leiser als die Stimme (Ziel 25), zu hoeren in 28% der Zeit`. In den Referenzvideos sind es 25 bis 74 % der Zeit, unter 8 % kommt eine Meldung. Dazu `ausgabe/ton.jpg`: Die **blaue** Linie ist die Musik. Sie muss durchlaufen, ungefähr waagerecht, und deutlich unter der grauen Fläche der Stimme liegen.

![So sieht ein richtiger Mix aus](videos/traum/ton.jpg)

| Der Nutzer sagt | Du machst |
|---|---|
| „Musik zu laut“ | `python stil.py setzen musik_abstand=28`, dann `python fertig.py <name>`. 3 mehr ist gut hörbar leiser |
| „man hört die Musik gar nicht“ | nur in diesem Video: `"spielton": -6` in `schnitt.json`, das Spiel hat sie zugedeckt. In allen Videos: `python stil.py setzen musik_abstand=22` |
| „nur in diesem Video leiser“ | in `schnitt.json` bei `musik` den Wert `abstand` ändern, dann `python fertig.py <name>` |
| „den Sound nie wieder“ | `python stil.py setzen musik_nie=ts_pmo` |
| „immer nur diesen“ | `python stil.py setzen musik_nur=veridis_quo` |
| „nie Musik“ | `"musik": null` in `~/.streamer-edit.json` |

**Wenn das Spiel laut ist:** Rennspiel, Shooter, Rocket League, da läuft ohne Pause Lärm. Die Musik liegt dann zwar richtig, aber man hört sie nie. Deshalb passieren zwei Dinge von selbst:

1. Liegt das Spiel weniger als 26 dB unter der Stimme, steht im Entwurf `spielton`, höchstens -6. In `kontext.txt` sagt der Abschnitt `SPIELTON`, warum.
2. Hört man die Musik danach immer noch kaum, rückt sie bis zu 6 näher an die Stimme.

Beides hat eine Grenze, damit die Musik nie auffällt und das Spiel nicht verschwindet.

## Die Dateien besorgen

Die Stücke gehören ihren Künstlern und liegen dem Skill **nicht** bei. `python musik.py liste` zeigt zu jedem Titel, Link, Dateinamen und ob er schon da ist. Hinein gehören sie nach `<arbeitsordner>/02_Material/musik/`, zum Beispiel `veridis_quo.mp3` (Endung egal: mp3, wav, m4a, ogg, webm).

- Es müssen nicht alle fünf sein. Gewechselt wird unter denen, die da sind. Ist keiner da, entsteht das Video ohne Musik.
- Die gemessenen Einstiege gelten für die Fassung hinter dem Link. Bei einer anderen Fassung (Live, Remix, verlangsamt) den Sound lieber mit `dazu` als eigenen aufnehmen.
- **Eigene Musik aufnehmen:** `python musik.py dazu mein-track.mp3 --name nachtfahrt --titel "Nachtfahrt" --von-wem "Künstler" --stimmung cool,nachdenklich`. Pausen, Gesang und gute Einstiege werden gemessen, danach ist er im Wechsel dabei. Ein Update fasst eigene Sounds nie an.
- Gut geeignet ist: ruhig, gleichmäßig, ohne Gesang, erkennbar, 60 bis 110 Schläge pro Minute.

**Ehrlich dazu:** Es ist bekannte, geschützte Musik. YouTube und Instagram können sie erkennen, dann wird das Video stummgeschaltet, gesperrt oder verdient nichts. Wer sichergehen will, baut ohne Musik (`--keine`), legt den Sound beim Hochladen in der App selbst dazu und stellt ihn dort auf rund 5 Prozent. Dann läuft er über die Lizenz der Plattform.

---

# Teil 2: Soundeffekte

## Die Regeln

1. **Erst der Witz, dann der Sound.** Ein Effekt betont eine Stelle, die ohne ihn schon gut ist. Er rettet keine schwache.
2. **Er sitzt am Ende des Worts.** Der Blitz kommt auf das Ende des Pointenworts, sonst deckt der Sound genau das Wort zu, auf das alle warten. Den lauten Anschlag der Datei legt die Engine selbst auf diesen Moment.
3. **Leise genug.** Alle Effekte zusammen liegen 5 bis 9 dB unter der Stimme, die kleinen noch darunter. `pruefen.py` schreibt den Wert hin.
4. **Abwechseln.** Derselbe Effekt möglichst einmal, Vine Boom höchstens zweimal in Videos über 20 s.
5. **Keine Melodien, keine Benachrichtigungstöne, keine Lacher vom Band.**
6. **Klingt er nicht mehr aus, kommt er weg.** In den letzten 1,1 s beginnt kein Sound.
7. **Ironie zählt nach der Wirkung.** Ein „gut gemacht“ nach einem Fehler ist rot.

## Welcher Sound zu welcher Stelle passt

Von oben nach unten lesen, der erste Treffer gilt.

| Was gerade passiert | Blitz | Sound | Pegel |
|---|---|---|---|
| die Pointe, eine dreiste Aussage, ein Schock | rot | `vineboom` | -2 |
| jemand sagt etwas Falsches, wird widerlegt, „Nein!“ | rot | `fehler` | -4 |
| falsche Antwort im Quiz | rot | `buzzer` | -8 |
| Entsetzen, alle schweigen, es eskaliert | rot | `gong` | -5 |
| Drohung, ertappt, plötzlich ernst | rot | `dramatisch` | -6 |
| ein starker Satz, ein Lob, ein Sieg, es stimmt wirklich | grün | `wink` | -7 |
| richtige Antwort, geschafft | grün | `richtig` | -6 |
| er schaltet um, Zeitsprung, neues Thema | weiß | `weiss` | -6 |
| ein Bild oder Cover erscheint (nur `fullcam`) | keiner | `pop`, `wusch` | -6, -8 |
| zweite kleine Betonung, der Boom lief schon | keiner | `dumpf` | -7 |
| dumme Aktion, Kopfschütteln | keiner | `bruh` | -4 |
| der Witz kommt nicht an, peinliche Pause | keiner | `grillen` | -9 |
| „Moment mal“, alles hält an | keiner, Bild kurz grau | `schallplatte` | -6 |
| etwas fällt um, geht kaputt | keiner | `rohr` | -7 |
| Kopfnuss, Treffer | keiner | `bonk` | -6 |
| Geld, Spende, Preis | keiner | `geld` | -7 |
| Foto, Screenshot, Standbild | keiner | `kamera` | -7 |
| er wird hart gedisst, danach redet niemand | keiner | `schmerz` | -5 |
| übertrieben schön, Staunen | keiner | `wow` | -8 |
| albern, ein Hüpfer | keiner | `boing` | -8 |
| Bildstörung, völlige Verwirrung | keiner | `stoerung` | -8 |
| Zoom auf dem allerersten Bild | keiner | `intro`, kommt von selbst | -2 |

Die Pegel stehen in `engine/sfx.json` gegen die Stimme, dazu kommen noch einmal 4 dB weniger für alle. Lauter oder leiser für immer: `python stil.py setzen sounds_db=-3`. Nur in einem Video: `"db": -3` beim Blitz oder Sound in `schnitt.json`.

**Mit diesen vier kommt man fast immer aus:** `vineboom`, `fehler`, `wink`, `weiss`. Alle fünf Referenzvideos benutzen nur diese (und `pop` für die zwei Album-Cover).

## Die Dateien besorgen

Auch die Meme-Sounds gehören jemandem und liegen nicht bei. **Fünf reichen für den Anfang:**

| Datei | Suchbegriff | Wofür |
|---|---|---|
| `intro.mp3` | cinematic impact whoosh short | der Knall auf dem ersten Bild |
| `vineboom.mp3` | vine boom | die Pointe |
| `wink.mp3` | sparkle wink anime | etwas Starkes oder Richtiges |
| `weiss.mp3` | camera flash whoosh | Umschalten |
| `pop.mp3` | comment pop up | ein Bild erscheint |

Ordner: `<arbeitsordner>/02_Material/sfx/`. Dort liegt auch eine `LIES MICH.txt` mit allen Namen und Links. Endung egal, Stille am Anfang und den lauten Anschlag findet die Engine selbst. Fehlt ein Sound, wird das Video trotzdem gebaut: Ein roter Blitz nimmt dann `vineboom`, ein grüner `wink`, andere Sounds bleiben still. Mit den fünf Startsounds hat also jeder Blitz einen Ton.

**Eigener neuer Sound:** Datei unter einem kurzen Namen in denselben Ordner legen (`hupe.mp3`) und in `schnitt.json` benutzen: `{"t": 12.4, "sound": "hupe"}`. Mehr ist nicht nötig.
