# Streamer-Skill

Twitch-Link rein, fertiges Hochkant-Video raus. Ein Skill für Claude Code.

Claude lädt den Clip, versteht mit Titel, Chat und Bild, worum es geht, schneidet ihn, setzt Untertitel, Effekte und leise Musik und legt ein fertiges MP4 für TikTok, Shorts und Reels in deinen Ordner. Alles läuft auf deinem eigenen Computer.

![Vier Aufbauten: Cam mit Spiel, Cam mit Bild, zwei Streamer, eine Person im ganzen Bild](referenzen/bilder/aufbauten.jpg)

**Fassung 1.1**, letztes Update 25.12.2026

## So bekommst du ihn

Den Text zum Einrichten findest du auf unserem Discord unter **Ressourcen**: [paidperview.net/discord](https://paidperview.net/discord). Du fügst ihn in Claude Code ein, den Rest macht Claude: Es sieht nach, welche Programme schon da sind, und installiert selbst, was fehlt. Wenn etwas hakt, kannst du dort fragen.

**Er bleibt von selbst aktuell.** Vor jedem Clip schaut der Skill hier nach, ob es eine neue Fassung gibt, holt sie und benutzt sie gleich. Dein eigener Stil, deine Sounds und deine Clips bleiben dabei, wie sie sind. Wer lieber gefragt wird, sagt das einmal zu Claude.

## Was du brauchst

- Claude Code (in der Claude-App für Windows oder im Terminal). Dafür brauchst du ein Abo, das kleinste (Pro) reicht
- Windows 10 oder 11. Mac und Linux sind vorgesehen, aber noch nicht erprobt
- rund 10 GB Platz. Die Einrichtung dauert 20 bis 40 Minuten, das meiste davon ist Laden
- am besten 16 GB Arbeitsspeicher und eine NVIDIA-Grafikkarte. Ohne die Karte geht es auch, es dauert nur länger

Kein Git, keine Anmeldung, keine Rechte als Administrator.

## Was er kann

- **Vier Aufbauten:** Facecam mit Spiel, Facecam mit passendem Bild, zwei Streamer übereinander, eine Person im ganzen Bild
- **Untertitel** Wort für Wort, mit einer Farbe je Person
- **Effekte nur auf der Pointe,** dazu ruhige Zooms und Meme-Sounds, die nie lauter sind als die Stimme
- **Leise Hintergrundmusik,** bei jedem Video eine andere
- **Unscharfe und ruckelige Facecams** werden scharf und flüssig gerechnet
- **Änderungen in rund einer Minute:** „Das Wort ist falsch“, „andere Musik“, „der Effekt kommt zu früh“. Neu gerechnet werden nur die Sekunden, in denen sich etwas ändert
- **Dein eigener Stil:** Schrift, Farben, Sounds, Musik und Zooms änderst du mit einem Satz, und kein Update überschreibt das
- **Clips finden:** „Welche Clips von diesem Streamer liefen diese Woche am besten?“

## Zum Ansehen

Fünf fertige Videos mit Erklärung zu jeder Entscheidung liegen in [referenzen/videos](referenzen/videos). Wie ein Clip vom Link bis zum fertigen Video entsteht, steht in [referenzen/BEISPIEL.md](referenzen/BEISPIEL.md).

## Bitte beachten

- Clips gehören dem Streamer. Frag nach oder schau nach, ob er Clip-Kanäle erlaubt, und nenn ihn immer.
- Sounds und Musik liegen nicht bei. Der Skill sagt dir, welche du brauchst und wohin sie gehören. Bekannte Songs können auf den Plattformen erkannt werden.
- Der Skill lädt nichts von sich aus hoch und gibt nie Passwörter ein. Einplanen geht nur, wenn du selbst einen Dienst dafür mit Claude verbunden hast und es ausdrücklich sagst.

Lizenz: MIT, siehe [LICENSE](LICENSE). Fremde Teile und Bildnachweise: [HINWEISE.md](HINWEISE.md).
