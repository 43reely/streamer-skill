# Fremde Teile und Bildnachweise

Die eigene Arbeit an diesem Skill (Anleitungen und Programme) steht unter der MIT-Lizenz, siehe [LICENSE](LICENSE). Einige Teile gehen auf andere zurück oder gehören anderen. Das hier sind sie.

## Netze, die in den Programmen nachgebaut sind

| Datei | Beruht auf | Lizenz |
|---|---|---|
| `engine/netz.py` | [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN) von Xintao Wang | BSD-3-Clause |
| `engine/fluss_netz.py` | [Practical-RIFE 4.25](https://github.com/hzwer/Practical-RIFE) von hzwer und [vs-rife](https://github.com/HolyWu/vs-rife) von HolyWu | MIT |

### Real-ESRGAN

```
BSD 3-Clause License

Copyright (c) 2021, Xintao Wang
All rights reserved.

Redistribution and use in source and binary forms, with or without
modification, are permitted provided that the following conditions are met:

1. Redistributions of source code must retain the above copyright notice, this
   list of conditions and the following disclaimer.

2. Redistributions in binary form must reproduce the above copyright notice,
   this list of conditions and the following disclaimer in the documentation
   and/or other materials provided with the distribution.

3. Neither the name of the copyright holder nor the names of its
   contributors may be used to endorse or promote products derived from
   this software without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE
FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL
DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR
SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER
CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY,
OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
```

### Practical-RIFE und vs-rife

```
MIT License

Copyright (c) 2021 hzwer
Copyright (c) 2021 HolyWu

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Was bei der Einrichtung geladen wird

Nichts davon liegt hier bei. `einrichten.py` lädt es von den Stellen, an denen es veröffentlicht ist: ffmpeg (GPL), PyTorch (BSD), OpenCV (Apache 2.0), NumPy (BSD), Pillow (MIT-CMU), SoundFile (BSD), Transformers (Apache 2.0), Demucs mit HTDemucs (MIT), yt-dlp (Unlicense), Whisper large-v3-turbo von OpenAI (MIT), YuNet von Shiqi Yu (MIT), dazu die Gewichte von Real-ESRGAN und RIFE. Unter Linux ohne Impact kommt die Schrift Anton dazu (OFL).

## Referenzvideos

Die fünf Videos in `referenzen/videos` sind Bearbeitungen von Twitch-Clips. Sie zeigen, wie das Ergebnis aussehen soll, und sind **nicht** Teil der MIT-Lizenz. Die Clips gehören den Streamern. Der Link zum Original steht in jeder `ERKLAERUNG.md`. Im Hintergrund läuft leise Musik, sie gehört den Künstlern (Titel in `engine/musik.json`).

Wer etwas davon nicht hier sehen will: eine kurze Nachricht genügt, dann kommt es heraus.

## Fotos

| Foto | Von | Lizenz |
|---|---|---|
| Konzertfotos in `referenzen/videos/alben` und in `referenzen/bilder` | Sven Mandel, Dominik Lippe und Yannic Lippe | CC BY-SA 4.0 und 2.5, Links in [alben](referenzen/videos/alben/ERKLAERUNG.md#bildquellen) |
| Hollywood-Schild in `referenzen/bilder/falsch-richtig.jpg` | Gnaphron | CC BY-SA 2.0, Link in [STIL.md](referenzen/STIL.md#bildnachweise) |
