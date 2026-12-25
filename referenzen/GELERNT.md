# Gelernt: Fehler aus echten Videos

Jede Regel in diesem Skill kommt aus einem Video, bei dem etwas nicht gestimmt hat. Hier steht, was war und was daraus wurde. Wer an einer Regel zweifelt, findet hier den Grund.

**So wird die Liste gepflegt:** Sagt der Nutzer nach einem Video, was ihn stört, gehört es zuerst in seinen eigenen Stil (`python stil.py regel "..."` oder `setzen`), damit es ab sofort gilt. Diese Datei gehört zum Skill und wird beim Update ersetzt.

## Schnitt und Inhalt

| Was war | Regel daraus |
|---|---|
| Ein Clip wurde nach Lautstärke gekürzt. Weg waren vier Sekunden, in denen alle stumm lachen, der beste Teil | Stille nie blind schneiden, immer `stille.jpg` ansehen |
| Der letzte Satz brach mitten im Wort ab, die Pointe war ja schon vorbei | Schluss erst, wenn niemand mehr redet. Nur an `Moegliche Schluesse` aufhören |
| Am Ende kam noch ein grüner Blitz, der Ton dazu war abgeschnitten | in den letzten 1,1 s beginnt kein Effekt |
| Man verstand nicht, warum alle lachen. Die Frage davor lag 16 s vor dem Clip | fehlt die Vorgeschichte: `--davor` |
| Der Ausraster war drin, der eine Satz danach nicht, der ihn überflüssig machte | die Pointe ist oft der letzte Satz, nicht der lauteste |
| Der zweite Höhepunkt kam erst 30 s nach dem Clip | Clip-Ende prüfen, `--danach` lohnt sich, wenn die Pointe oder die Reaktion abbricht |
| Nach dem Tor hielt er zwei Sekunden die Hand vors Gesicht. Der Vorschlag hieß `raus`, weil sich nichts bewegte | der Vorschlag misst nur Bewegung, was im Bild zu sehen ist, geht vor |
| Das Tor fiel zwischen zwei Bildern der Übersicht, der Blitz saß auf Verdacht | `lupe.py` zeigt zwölf Bilder aus dem Stück, darauf den Blitz setzen |

## Bild

| Was war | Regel daraus |
|---|---|
| Zu einem Stichwort wurde das Hollywood-Schild eingeblendet, genau über dem Gesicht, auf das alle warteten | nie Bilder, wenn zwei oder mehr Gesichter zu sehen sind |
| Emojis neben den Untertiteln | keine Emojis. Es sah billig aus |
| Eine weiße Überschrift erklärte am Anfang, worum es geht | kein erklärender Text. Untertitel reichen |
| Ständig gezoomt, ein ruheloses Hin und Her | ein langsamer Zoom, auf die Pointe |
| Nah herangeholte Cams waren verpixelt | `schaerfer.py` rechnet sie scharf |
| Die Cams wirkten wie 15 Bilder pro Sekunde | `fluessig.py` rechnet Zwischenbilder. Discord liefert oft nur 15 bis 30 echte Bilder |
| Bei schnellen Lachbewegungen verschmierten die Zwischenbilder das Gesicht | dann `"fluessig": false` für dieses Video |
| Der Chat ragte in den Ausschnitt | Ausschnitt enger, `sperren` |
| Im engen Ausschnitt fehlte der, der hinten grinst | so viele Gesichter wie möglich in einen Ausschnitt |
| Vor einer weißen Wand wurde der rote Blitz weiß | helle Flächen werden kaum noch aufgehellt, die Farbe bleibt |

## Effekte

| Was war | Regel daraus |
|---|---|
| Sounds lauter als die Leute | Sounds liegen unter der Stimme, `pruefen.py` misst nach |
| Eine traurige Geige unter einem Spruch | keine Melodien als Effekt |
| Ein Discord-Ton, und jeder griff zum Handy | keine Benachrichtigungstöne |
| Zu wenige rote und grüne Blitze, das Video wirkte flach | 2 bis 3 auf 30 s |
| Danach acht Blitze in 30 s, das war viel zu viel | nur bei etwas wirklich Krassem, Dummem, Richtigem. Mindestens 4 s Abstand |
| Der Vine Boom lag auf dem Pointenwort und deckte es zu | der Blitz sitzt am **Ende** des Worts |

## Ton und Musik

| Was war | Regel daraus |
|---|---|
| In jedem Video lief derselbe Sound | fünf Sounds im Wechsel, nie einer aus den letzten zwei Videos |
| Gleiche Einstellung, trotzdem war ein Stück viel lauter als das andere | gemessen wird jetzt, was das Ohr hört, nicht der Pegel der Datei |
| Am Handy war die Musik weg, über Kopfhörer zu laut | gemessen wird halb wie Kopfhörer, halb wie Handy |
| Bei Rocket League stimmte der Abstand, trotzdem hörte man die Musik nur in einem Hundertstel der Zeit: Das Spiel lärmt ohne Pause | das Spiel wird im Entwurf bis zu 6 dB leiser (`spielton`), und die Musik darf bis zu 6 näher kommen |
| Zwischen der geflüsterten Frage und dem Schrei lagen 27 dB, die Frage verstand niemand | Schreie und leises Reden werden angeglichen |

## Text

| Was war | Regel daraus |
|---|---|
| Die Spracherkennung schrieb „RGB-Mio“, gesagt wurde „RGB Mew“ | Titel und Chat zuerst lesen, dann die Wörter prüfen |
| Twitchs eigene Untertitel hatten das Pointenwort falsch | nie abschreiben, selbst hören, Chat fragen |
| Ein Name wurde nach Gefühl verbessert und war danach falsch | `wortprobe.py`, und bei Zweifel kein Untertitel |
| Die Wortprobe nannte zwei Zahlen, die sich widersprachen, also wurde doch geraten | darunter steht jetzt ein Urteil. Nur bei `KLAR` ist es entschieden |
| Die Erkennung schrieb „Kong sein“, der Clip hieß „das kann nicht sein“, also kam der Titel in den Untertitel. Am besten zum Ton passt „Kann sein, das ist wirklich das Schlimmste …“ | der Titel ist kein Zitat, nur eine Lesart. Jede wird gegen den Ton gerechnet |
| Die Wortprobe meldete `KLAR: 'Lang sein!'`, das ergab keinen Sinn | gewinnt etwas, das du nicht vorgeschlagen hast, nennt sie jetzt auch deine beste Lesart |
| Ein Untertitel stand zweieinhalb Sekunden zu früh da, die Spracherkennung hatte das Wort in die Stille davor gelegt | solche Wörter rücken jetzt von selbst an die hörbare Stimme |
| Das letzte Wort eines Satzes kam bis zu einer Viertelsekunde zu spät, die Stimme war schon fast still | auch das wird beim Vorbereiten berichtigt |
| Ein kurzes „Oh“ war schon vorbei, als sein Untertitel kam. Das erste Wort nach einer Pause kam oft zu spät, bis zu einer Drittelsekunde | es beginnt jetzt genau da, wo die Stimme einsetzt |
| In einem langen Clip standen ganze Sätze zehn Sekunden zu früh. Hört die Erkennung ein Stück in zwei Durchgängen ab, fing die Zeit beim zweiten wieder bei null an | die Zeiten laufen jetzt durch |
| Ganze Sätze auf einmal, niemand las mit | 1 bis 3 Wörter, höchstens 13 Zeichen |

## Technik

| Was war | Regel daraus |
|---|---|
| Zwei schwere Läufe zugleich, der Rechner ist eingefroren | nie zwei auf einmal. Die Skripte warten jetzt aufeinander |
| Windows blockierte von einem Tag auf den anderen eine einzelne Datei der Spracherkennung | der Skill lädt nur noch, was er wirklich braucht. Den Schutz von Windows nie abschalten |
| Der Clip wurde aus dem Stream verlängert, danach lagen die Chat-Zeiten elf Sekunden daneben | das längere Stück beginnt jetzt immer vor dem Clip, und passt der Ton nicht zusammen, bleibt es beim Clip |
| Ein Link zum Kanal statt zum Clip hätte einen Livestream endlos aufgenommen, ein Link zum ganzen Stream sieben Stunden geladen | beides wird vor dem Laden abgefangen, und die Meldung sagt, was zu kopieren ist |
| Ein roter Blitz blieb stumm, weil genau diese Sounddatei noch fehlte | dann kommt der Standardsound seiner Farbe |
| Pfade mit Umlauten brachen ab | alle Dateien werden so geöffnet, dass Umlaute gehen |
| Ein geändertes Wort dauerte länger als das ganze Video | das Bild liegt in Stücken von einer Sekunde, neu gerechnet werden nur die geänderten |
| Die Spracherkennung brach ab, weil der Arbeitsspeicher voll war. Sie hob Zwischenergebnisse auf, die niemand braucht | jetzt reichen rund 3,5 GB, ohne NVIDIA-Karte 6. Ist weniger frei, warnt der Skill vorher |
| Derselbe Clip ergab bei jedem Lauf etwas andere Wörter, mal „hab“, mal „habe“ | die Stimme wird jetzt immer gleich herausgetrennt, gleicher Clip heißt gleiche Mitschrift |
| Ein fremdes Programm war abgestürzt, seine Datei lag noch da, und jedes Stück wartete von vorn auf die Grafikkarte | auf jede Datei wird nur einmal gewartet, höchstens 15 Minuten, und die Vorbereitung sagt, dass sie wartet |
| Der Bau wurde kurz vor Schluss unterbrochen und fing wieder bei null an | jede fertige Sekunde zählt sofort, derselbe Befehl macht dort weiter |
