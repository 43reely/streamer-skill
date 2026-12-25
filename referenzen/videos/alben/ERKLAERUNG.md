# alben: nur der Streamer im Bild, dann schaltet er um, 7,5 Sekunden

**Vorbild für:** `modus: "fullcam"` mit echten Bildern zum Thema, für das Umschalten mitten im Clip und dafür, dass ein guter Clip auch in sieben Sekunden erzählt ist.

| | |
|---|---|
| Original | https://www.twitch.tv/xrohat/clip/ZealousVastBorkTBTacoRight-Nzs2sPqqzXGZeiFT (Titel „hhjk“, sagt also nichts) |
| Behalten | 7,5 von 30 s |
| Zum Ansehen | [bilder-1.jpg](bilder-1.jpg), [quelle.jpg](quelle.jpg), [ton.jpg](ton.jpg), [schnitt.json](schnitt.json), [video.mp4](video.mp4) |

![Original und Ergebnis](quelle.jpg)

## Der Witz in einem Satz

Der Chat behauptet, Haftbefehl habe zwei neue Alben draußen, Rohat hält es für Quatsch („Was labert ihr?“), schaut nach, und es stimmt.

## Wie man darauf kommt

- **Titel** sagt nichts. **Chat im Bild:** „Hafte 2 neue Alben“. Darauf antwortet Rohat.
- **Umschaltstelle:** Bei 11,7 s wechselt das Bild von der großen Cam auf Spotify mit kleiner Cam. Ab dort sieht man den Beweis.

## Sekunde für Sekunde

![Das fertige Video](bilder-1.jpg)

| Fertig | Im Original | Unten | Was passiert | Warum so |
|---|---|---|---|---|
| 0,0 bis 2,6 | 0,2 bis 2,8 | Foto von Haftbefehl, fährt langsam heran | „Haft? Zwei neue Alben? Was labert ihr?“, Zoom auf 1,06 | wer gemeint ist, weiß nicht jeder. Das Foto kommt mit dem Namen |
| 2,6 bis 4,5 | 4,0 bis 5,9 | zweites Foto, dazu ploppen zwei Album-Cover auf | „Haftbefehl hat gerade zwei neue Alben gedroppt“ | ein Cover auf „zwei“, eins auf „neue“. Genau zum Wort, links und rechts |
| 4,5 bis 5,0 | 10,4 bis 10,9 | | „Wie?“ | |
| 5,0 | 11,7 | | **weißer Blitz** | hier schaltet der Stream um. Der Blitz verdeckt die Überblendung |
| 5,0 bis 6,1 | 11,7 bis 12,8 | Spotify, die Seite des Künstlers | „Er hat wirklich Alben gedroppt“, **grüner Blitz** auf 5,8 | es stimmt, also Grün |
| 6,1 bis 7,5 | 13,7 bis 15,1 | das Album „Gottlos“ | „Gottlos“ | der Titel ist zugleich der Kommentar. Danach Schluss |

## Was rausflog, was blieb

- **Raus:** drei Viertel des Clips. Suchen, Tippen, Laden, halbe Sätze.
- **Geblieben:** Behauptung, Zweifel, Nachsehen, Beweis. Mehr braucht die Geschichte nicht.

## Effekte

Ein farbiger Blitz (auf 7,5 s reicht einer), ein weißer an der Umschaltstelle, zweimal `pop` für die Cover, ein leises `weiss` beim Bildwechsel. Musik: `veridis_quo`, reihum gezogen, passt, blieb.

![Lautstärken](ton.jpg)

## Kniffe im Plan

- **Zwei Einträge in `szenen`:** bis 11,667 `fullcam` (Naht 1000), danach `gameplay` (Naht 780).
- **Bilder nur, weil Rohat allein im Bild ist** und über etwas redet, das man kennen muss. Ab dem Umschalten zeigt der Bildschirm selbst alles, also keine Bilder mehr.
- Hinter den Covern wird das Foto unscharf und dunkler, das passiert von selbst.

## Bildquellen

- Foto 1: Sven Mandel, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0), [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Haftbefehl_-_2020192204932_2020-07-10_Haftbefehl_-_Sven_-_1D_X_MK_II_-_158_-_B70I9581.jpg), zugeschnitten
- Foto 2: Dominik Lippe (Lipstar) und Yannic Lippe, [CC BY-SA 2.5](https://creativecommons.org/licenses/by-sa/2.5), [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Out4Fame-Festival_2016_-_Haftbefehl.jpg), zugeschnitten
- Cover: Apple Music

`bild.py` schreibt zu jedem geladenen Bild so eine Zeile nach `material/QUELLEN.txt`.
