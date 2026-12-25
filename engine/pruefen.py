"""Prueft einen fertigen Streamer-Edit und legt einen Bogen zum Ansehen an.

  python pruefen.py <ordner>          Meldungen, ausgabe/bogen.jpg (alle 0,5 s ein Bild), ausgabe/ton.jpg (Stimme, Sounds und Musik als Kurven)
  python pruefen.py <ordner> --plan   nur den Schnittplan, vor dem Bauen, dauert ein paar Sekunden (macht auch  fertig.py --vorschau)

Gemeldet wird: fehlender Witz-Satz, Stille im Schnitt, weggeschnittene Bewegung, Worte ohne Untertitel, zu lange oder zu kurze
Untertitel, Sprecher nicht im Bild, zu schnelles Umschalten, Reste von Chat und Untertiteln im Ausschnitt, zu viele oder zu starke
Zooms, zu viele oder zu dichte Blitze, zu laute Sounds, zu laute, kaum hoerbare oder aussetzende Hintergrundmusik, leeres Feld unten
bei Fullcam, Lautheit, Spitzen, Groesse, Standbilder. Die Grenzen folgen dem eigenen Stil des Nutzers (mein-stil.json).
Eine Meldung ist eine Frage, kein Urteil. Ansehen und Hinhoeren ersetzt das nicht.
"""
import json, os, re, subprocess, sys
import basis      # als Erstes: nimmt das richtige Python, findet ffmpeg, stellt Umlaute ein
import cv2
import numpy as np
import soundfile as sf
import bauen as b, musik, stil


def _pegel(o):
    """Pegel der Stimme im Clip an einer Stelle (60 ms, dB). Whisper zieht Wortenden in die Pause hinein, deshalb zaehlt bei Schnitten der echte Ton."""
    q = os.path.join(o, 'arbeit', 'quelle_cfr.stimme.wav'); r = subprocess.run(['ffmpeg', '-v', 'error', '-i', q, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout if os.path.exists(q) else b''; s = np.frombuffer(r, np.float32)
    return lambda t: 20 * np.log10(np.sqrt((s[int((t - .03) * 16000):int((t + .03) * 16000)] ** 2).mean()) + 1e-6) if 0 < t and len(s) > (t + .03) * 16000 else 0.0


def tonbild(ziel, spuren, d, dauer):
    """Zeichnet, wie laut Stimme, Sounds und Musik im Video liegen: So sieht auch jemand, der nicht hoeren kann, ob die Musik leise genug ist und durchlaeuft."""
    from PIL import Image, ImageDraw, ImageFont
    f = lambda px: ImageFont.truetype(basis.CHATFETT, px) if basis.CHATFETT else ImageFont.load_default(px)
    b0, h, l, u, r, o_ = 1600, 620, 74, 70, 20, 74; im = Image.new('RGB', (b0, h), (17, 19, 24)); z = ImageDraw.Draw(im); X = lambda t: l + t / dauer * (b0 - l - r); Y = lambda v: o_ + (0 - max(-62, min(0, v))) / 62 * (h - o_ - u)
    for v in range(-60, 1, 10): z.line((l, Y(v), b0 - r, Y(v)), fill=(44, 48, 58)); z.text((l - 10, Y(v)), str(v), font=f(17), fill=(140, 146, 160), anchor='rm')
    for t in range(0, int(dauer) + 1, 1 if dauer < 25 else 2 if dauer < 50 else 5): z.text((X(t), h - u + 10), f'{t} s', font=f(17), fill=(140, 146, 160), anchor='ma')
    for k, (name, x, farbe) in enumerate(spuren):
        e = np.convolve(musik._bloecke(np.asarray(x, np.float32)), np.ones(3) / 3, 'same'); v = -.691 + 10 * np.log10(e + 1e-9); P = [(X(i / 10 + .05), Y(w)) for i, w in enumerate(v)]
        if len(P) > 1:
            if k == 0: z.polygon([(P[0][0], Y(-62)), *P, (P[-1][0], Y(-62))], fill=tuple(c // 3 for c in farbe))
            z.line(P, fill=farbe, width=4 if k else 2, joint='curve')
        z.rectangle((l + k * 250, h - 30, l + k * 250 + 26, h - 16), fill=farbe); z.text((l + k * 250 + 36, h - 23), name, font=f(19), fill=(225, 228, 236), anchor='lm')
    for x in sorted(d.get('blitze', []), key=lambda e: e['a0']):
        c = b.TON[x['art']]; name, _, q, _ = b.klang(x.get('sound') or b.SFX['_standard'].get(x['art'], ''), x['art']); name = '' if x.get('sound') == 'keiner' else name if q else name + ' fehlt'; z.line((X(x['a0']), o_, X(x['a0']), h - u), fill=c, width=3); z.text((min(X(x['a0']), b0 - 90), o_ - 8), name, font=f(19), fill=c, anchor='mb')
    z.text((l, 14), 'Lautheit im fertigen Mix, 0 ist oben (LUFS je 0,1 s)', font=f(20), fill=(225, 228, 236)); im.save(ziel, quality=90)


def main():
    nur_plan = '--plan' in sys.argv; o = basis.ordner(next(x for x in sys.argv[1:] if not x.startswith('--'))); S = stil.S; p = b.Plan(o); roh = json.load(open(os.path.join(o, 'schnitt.json'), encoding='utf-8')); b.zeiten(p); d = p.d; mist, gut = [], []
    v = os.path.join(o, 'ausgabe', (d.get('name') or os.path.basename(o)) + '.mp4')
    if not (roh.get('witz') or '').strip(): mist.append("Feld 'witz' ist leer: erst in einem Satz aufschreiben, warum das geklippt wurde")
    # 1. Stille: im fertigen Schnitt nur die Stimme messen. Was in "stille" als BLEIBT steht, ist Absicht (da passiert etwas im Bild)
    gewollt = [(x['von'] - .35, x['bis'] + .35) for x in roh.get('stille', []) if x.get('bleibt')]; wach = lambda t: any(a <= t <= b_ for a, b_ in gewollt)
    s, sr = sf.read(os.path.join(o, 'arbeit', 'quelle_cfr.stimme.wav')); s = s.mean(1); a = np.concatenate([s[int(x / p.fps * sr):int(y / p.fps * sr)] for x, y in p.bt]); k = int(.02 * sr)
    db = 20 * np.log10(np.array([np.sqrt((a[i:i + k] ** 2).mean()) for i in range(0, len(a) - k, k)]) + 1e-7); leise = db < max(np.percentile(db, 90) - 24, -48); lauf = 0
    for i, x in enumerate(np.r_[leise, False]):
        if x: lauf += 1; continue
        mitte = p.quellbild(min(p.n - 1, int((i - lauf / 2) * .02 * p.fps)))[0] / p.fps
        if lauf * .02 > .42 and not wach(mitte): mist.append(f'Stille {lauf * .02:.2f} s ab {(i - lauf) * .02:.2f} s im fertigen Video, passiert da etwas?')
        lauf = 0
    weg = []
    for x in roh.get('stille', []):
        fehlt = (x['bis'] - x['von']) - sum(max(0, min(x['bis'], t[1]) - max(x['von'], t[0])) for t in roh['teile'])
        if x.get('bleibt') and fehlt > .6 and x['bis'] < roh['teile'][-1][1]: weg = weg[:-1] + [[weg[-1][0], x['bis']]] if weg and x['von'] - weg[-1][1] < .1 else weg + [[x['von'], x['bis']]]
    if weg: mist.append('Ohne Worte, aber mit viel Bewegung, und weggeschnitten: ' + ', '.join(f'{x:.1f} bis {y:.1f}' for x, y in weg) + ' s im Clip. In stille.jpg nachsehen: Leerlauf oder passiert da etwas?')
    # 1b. Schluss und Schnitte: nie mitten im Wort oder Satz, am Ende ist Ruhe
    wq = os.path.join(o, 'arbeit', 'quelle_cfr.stimme.worte.json'); gehoert = json.load(open(wq, encoding='utf-8')) if os.path.exists(wq) else []; ganz = b.ffprobe(p.quelle)[3]; E = roh['teile'][-1][1]
    laut = np.percentile(db, 90) - 20; rest = db[-9:]; pegel = _pegel(o)
    auslauf = np.median(db[-3:]) < laut + 6 and pegel(E) < pegel(E + .15) - 10       # Lachen, das genau in einem Tal endet, ist in Ordnung
    if rest.max() > laut and not auslauf: mist.append(f'SCHLUSS: in den letzten 0,2 s ist noch Stimme zu hoeren ({rest.max():.0f} dB, Grenze {laut:.0f}). Bis zur naechsten Pause verlaengern oder frueher enden')
    for w in gehoert:
        if w['s'] + .04 < E < w['s'] + min(w['e'] - w['s'], .6) - .04 and max(pegel(E), pegel(E - .06)) > max(-40, laut): mist.append(f"SCHLUSS mitten im Wort '{w['w']}'")
    danach = [w for w in gehoert if E <= w['s'] < E + .7]
    if danach: mist.append(f"SCHLUSS: {danach[0]['s'] - E:.2f} s spaeter geht es im Clip weiter mit '{danach[0]['w']}'. Ist der Satz davor wirklich zu Ende?")
    for (x, y), (x2, y2) in zip(roh['teile'], roh['teile'][1:]):
        if x2 - y < .25: mist.append(f'Schnitt bei {y:.2f} s nimmt nur {x2 - y:.2f} s heraus: lohnt nicht und klingt abgehackt, zusammenlassen')
        if min(pegel(x2), pegel(x2 - .06)) > max(-30, laut + 6): mist.append(f'Teil ab {x2:.2f} s im Clip beginnt mitten im Ton ({pegel(x2):.0f} dB), ein Stueck frueher anfangen')
    for x, y in roh['teile'][:-1]:
        if pegel(y) < max(-36, laut): continue
        for w in gehoert:
            if w['s'] + .08 < y < w['s'] + min(w['e'] - w['s'], .6) - .08: mist.append(f"Schnitt bei {y:.2f} s im Clip mitten im Wort '{w['w']}'")
    f = os.path.join(o, 'arbeit', '' if nur_plan else 'spur_sfx.wav'); nach = None                         # klingt am letzten Bild noch ein Sound? Gemessen, nicht geraten
    if os.path.isfile(f):
        fx, r2 = sf.read(f); fx = fx.mean(1); q = int(.1 * r2); spitze = max((np.sqrt((fx[i:i + q] ** 2).mean()) for i in range(max(0, len(fx) - 20 * q), max(1, len(fx) - q), q)), default=0)
        nach = 20 * np.log10(np.sqrt((fx[int(-.2 * r2):int(-.1 * r2)] ** 2).mean()) / max(spitze, 1e-6) + 1e-9)
    for x in [*d.get('blitze', []), *d.get('sfx', [])]:
        if p.dauer - x['a0'] < .5 or p.dauer - x['a0'] < 1.1 and (nach is None or nach > -18): mist.append(f"Sound oder Blitz {p.dauer - x['a0']:.1f} s vor dem Ende wird abgeschnitten, weglassen oder frueher setzen")
    # 1c. Geschmack: keine Emojis, keine Bilder ueber Gesichter, kein Benachrichtigungston
    if any('apple_' in str(x.get('datei', '')) or 'emoji' in str(x.get('datei', '')).lower() for x in d.get('kleber', []) + d.get('unten', [])): mist.append('Emoji als Aufkleber: raus damit')
    if any(not (32 <= ord(c) < 592 or c in '\u20ac\u2026\u201e\u201c') for x in d['worte'] + ([d['titel']] if d.get('titel') else []) for c in x['text']): mist.append('Emoji oder Sonderzeichen in einem Text')
    for x in d.get('unten', []):
        if p.szene((x['von'] + x['bis']) / 2)['modus'] == 'call': mist.append(f"Bild {os.path.basename(x['datei'])} verdeckt im Call ein Gesicht: raus, man will beide sehen")
    gut.append(f'{p.dauer:.1f} von {ganz:.1f} s des Clips behalten ({p.dauer / ganz:.0%})')
    # 2. Untertitel
    for w in d['worte']:
        t = w['a1'] - w['a0']
        if t < .12: mist.append(f"Untertitel '{w['text']}' nur {t:.2f} s zu sehen")
        if t > 1.3 and '*' not in w['text']: mist.append(f"Untertitel '{w['text']}' steht {t:.1f} s, zu lang fuer den Stil")
        if len(w['text']) > 18 and '*' not in w['text']: mist.append(f"Untertitel '{w['text']}' ist zu lang, teilen")
        if any(c in w['text'] for c in '\u2013\u2014'): mist.append('Langer Gedankenstrich im Untertitel')
    ohne = [f"{w['w']}@{w['s']:.2f}" for w in gehoert if p.aus((w['s'] + w['e']) / 2, True) is not None and not any(u['von'] - .15 <= (w['s'] + min(w['e'], w['s'] + .3)) / 2 <= u['bis'] + .15 for u in roh['worte'])]
    if ohne: mist.append('Gehoert, aber ohne Untertitel (Absicht?): ' + ' '.join(ohne))
    # 2b. Mehrere Cams: wer redet, muss zu sehen sein, und das Umschalten bleibt ruhig
    if d.get('cams'):
        for z in d['szenen']:
            if z['modus'] != 'call': continue
            if z['oben'] == z['unten']: mist.append(f"Szene ab {z['von']}: zweimal dieselbe Person ({z['oben']})")
            if any(k not in d['cams'] for k in (z['oben'], z['unten'])): mist.append(f"Szene ab {z['von']}: unbekannte Person")
        for w in d['worte']:
            m = (w['von'] + w['bis']) / 2; z = p.szene(m); bild_unten = any(e['a0'] <= (w['a0'] + w['a1']) / 2 < e['a1'] for e in d.get('unten', []))
            if z['modus'] == 'voll' and w.get('wer') and z.get('wer'):
                L = z['wer'] if isinstance(z['wer'], list) else [z['wer']]
                if w['wer'] not in L and not z.get('reaktion'): mist.append(f"'{w['text']}': {w['wer']} redet, zu sehen ist {', '.join(L)} (Absicht? dann reaktion: true)")
                continue
            if z['modus'] != 'call' or not w.get('wer'): continue
            if w['wer'] not in d['cams']: mist.append(f"'{w['text']}': Sprecher {w['wer']} steht nicht in cams")
            elif w['wer'] != z['oben'] and (w['wer'] != z['unten'] or bild_unten): mist.append(f"'{w['text']}': {w['wer']} redet, ist aber nicht im Bild")
        gr = sorted({round(p.aus(z['von']), 2) for z in d['szenen']} | {p.dauer}); mist += [f'Umschalten bei {x:.1f} s schon nach {y - x:.1f} s, unruhig' for x, y in zip(gr, gr[1:]) if y - x < .88]
    # 2c. Eingebrannte Untertitel, Chat und andere Sperrzonen duerfen in keinem Ausschnitt liegen
    def ueber(r, q): return max(0, min(r[0] + r[2], q[0] + q[2]) - max(r[0], q[0])) * max(0, min(r[1] + r[3], q[1] + q[3]) - max(r[1], q[1]))
    for q in roh.get('sperren', []):                                         # ganzes Bild: der Ausschnitt wandert, deshalb alle 0,1 s wirklich nachrechnen
        t = [round(k / p.fps, 1) for k in range(0, p.n, max(1, int(p.fps / 10))) for tq in [p.quellbild(k)[0] / p.fps] for z in [p.szene(tq)] if z['modus'] == 'voll' and ueber(b.cam_rechteck(p, tq, z)[:4], q) > 40]
        if t: mist.append(f'Einblendung {q} ist zu sehen bei {t[0]} bis {t[-1]} s im fertigen Video ({len(t)} Stellen). rect in cams enger fassen')
        for n, r in [(k, c['rect']) for k, c in d.get('cams', {}).items() if any(k in (z.get('oben'), z.get('unten')) for z in d['szenen'])] + [(f"{x} ab {z['von']:.1f}", z[x]) for z in d['szenen'] for x in ('cam', 'spiel') if z.get(x)]:
            if ueber(r, q) > .02 * min(r[2] * r[3], q[2] * q[3]): mist.append(f'Einblendung {q} ragt in den Ausschnitt {n}')
    # 2d. Ruhige Kamera
    z = sorted(d.get('zoom', []), key=lambda e: e['a0']); gut.append(f'Zooms: {len(z)}' + ''.join(f", ab {e['a0']:.1f} s auf das {e['auf']}-fache" for e in z))
    if len(z) > max(2, p.dauer / 7): mist.append(f'{len(z)} Zooms auf {p.dauer:.0f} s, zu viel Hin und Her')
    if d.get('titel'): mist.append('Ueberschrift ist gesetzt: dieser Stil hat keine, nur Untertitel. titel aus schnitt.json loeschen')
    if not nur_plan and not os.path.exists(os.path.join(o, 'arbeit', 'fluss.json')) and basis.nvidia(): mist.append('fluessig.py lief noch nicht: Cams aus Calls haben oft nur 15 bis 30 echte Bilder und ruckeln')
    mist += [f"Zoom bei {e['a0']:.1f} s auf {e['auf']}, ruhiger ist hoechstens 1.12" for e in z if e['auf'] > 1.12] + [f"Zooms bei {x['a0']:.1f} und {y['a0']:.1f} s zu dicht" for x, y in zip(z, z[1:]) if y['a0'] - x['a1'] < 1.5]
    # 3. Blitze
    f = sorted((x for x in d['blitze'] if x['art'] != 'weiss'), key=lambda x: x['a0']); gut.append('Blitze: ' + (', '.join(f"{x['art']} bei {x['a0']:.1f} s" for x in f) or 'keine'))
    if not f and S['blitze_auf_30s']: mist.append('Kein roter oder gruener Blitz: gibt es wirklich keine Pointe?')
    if len(f) > max(min(2, S['blitze_auf_30s']), p.dauer * S['blitze_auf_30s'] / 30 + .35): mist.append(f"{len(f)} farbige Blitze auf {p.dauer:.0f} s sind zu viele (hoechstens {S['blitze_auf_30s']} auf 30 s)")
    mist += [f"Sound '{x}' soll nach mein-stil.json nie benutzt werden" for x in sorted({e.get('sound') or b.SFX['_standard'].get(e.get('art'), '') for e in d.get('blitze', []) + d.get('sfx', []) + d.get('kleber', []) + d.get('chat', [])} & set(S['sounds_nie']))]
    mist += [f"Blitze bei {x['a0']:.1f} und {y['a0']:.1f} s zu dicht" for x, y in zip(f, f[1:]) if y['a0'] - x['a0'] < 4]
    # 4. Fullcam: unten darf nie leer sein
    leer = [n / p.fps for n in range(0, p.n, 6) if p.szene(p.quellbild(n)[0] / p.fps)['modus'] == 'fullcam' and not any(e['a0'] <= n / p.fps < e['a1'] for e in d.get('unten', []))]
    if leer and not any(z.get('unten_voll') for z in d['szenen']): mist.append(f'Fullcam ohne Bild unten: {len(leer) * 6 / p.fps:.1f} s, zuerst bei {leer[0]:.1f} s')
    if nur_plan: print('\n'.join(gut)); print('\n'.join('  PRUEFEN: ' + m for m in mist) if mist else 'PLAN IN ORDNUNG'); return
    # 5. Datei
    if os.path.exists(v):
        W, H, fps, dauer = b.ffprobe(v); l, tp = b.lautheit(v); mb = os.path.getsize(v) / 1e6; gut.append(f'{W}x{H}, {fps:.0f} fps, {dauer:.1f} s, {mb:.1f} MB, {l:.1f} LUFS, Spitze {tp:.1f} dBTP')
        if (W, H) != (1080, 1920): mist.append('Falsches Format')
        if abs(l - d.get('lufs', -12)) > 1: mist.append(f'Lautheit {l:.1f} statt {d.get("lufs", -12)} LUFS')
        if tp > -.5: mist.append(f'Spitze {tp:.1f} dBTP, uebersteuert nach dem Hochladen')
        if mb > 50: mist.append('Ueber 50 MB')
        if dauer < 6: mist.append(f'Laenge {dauer:.0f} s: so kurz fehlt meistens die Vorgeschichte oder die Reaktion')
        if dauer > 60: mist.append(f'Laenge {dauer:.0f} s: mehr als eine Minute traegt kaum ein Clip, meistens reichen 15 bis 45 s')
        c = cv2.VideoCapture(v); n, L, alt, still = 0, [], None, 0
        while True:
            ok, bi = c.read()
            if not ok: break
            kl = cv2.resize(bi, (54, 96), interpolation=cv2.INTER_AREA).astype(np.int16); still = still + 1 if alt is not None and np.abs(kl - alt).mean() < .02 else 0; alt = kl
            if still == int(fps * .5): mist.append(f'Standbild bei {n / fps:.1f} s')
            if n % round(fps / 2) == 0: x = cv2.resize(bi, (216, 384), interpolation=cv2.INTER_AREA); cv2.putText(x, f'{n / fps:.1f}', (5, 18), 0, .55, (0, 255, 255), 2); L.append(x)
            n += 1
        while len(L) % 9: L.append(L[0] * 0)
        z = os.path.join(o, 'ausgabe', 'bogen.jpg'); basis.bild(z, np.vstack([np.hstack(L[i:i + 9]) for i in range(0, len(L), 9)]), 88); gut.append('Bogen: ' + z)
    # 6. Verhaeltnisse der Tonspuren
    try:
        st, fx, mu = [sf.read(os.path.join(o, 'arbeit', f'spur_{x}.wav'))[0] for x in ('stimme', 'sfx', 'musik')]; ps = b.pegel(st)
        if b.pegel(fx) > -98 and b.pegel(fx) - ps > -4: mist.append(f'Sounds zu laut ({b.pegel(fx) - ps:+.1f} dB gegen die Stimme, Ziel -5 bis -9)')
        gut.append(f'Sounds {b.pegel(fx) - ps:+.1f} dB gegen die Stimme' if b.pegel(fx) > -98 else 'Ohne Soundeffekte'); e = 10 * np.log10(musik._bloecke(mu)[:-4] + 1e-12); M = d.get('musik') or {}
        if b.pegel(mu) < -90: gut.append('Ohne Hintergrundmusik'); mist += [f"Hintergrundmusik '{M.get('track') or M.get('datei')}' ist eingestellt, aber nicht im Ton: Datei fehlt (python musik.py liste)"] if M else []
        else:
            ab, soll, da = musik.laut(st) - musik.laut(mu), M.get('abstand', S['musik_abstand']), musik.hoerbar(mu, st + fx); leer = e < np.median(e) - 22; gut.append(f"Musik {M.get('track') or M.get('datei')}: {ab:.0f} leiser als die Stimme (Ziel {soll:.0f}, je groesser desto leiser), zu hoeren in {da:.0%} der Zeit" + ('. Naeher als sonst, weil der Spielton sie zudeckt' if soll - ab > .8 else ''))
            if ab < min(soll, 25) - 2.5 - (musik.MEHR if da < .3 else 0): mist.append(f'Musik zu laut: nur {ab:.0f} unter der Stimme, man soll sie nur nebenbei hoeren (abstand in schnitt.json groesser)')
            if ab > 31: mist.append(f'Musik kaum zu hoeren: {ab:.0f} unter der Stimme')
            elif da < .08 and soll <= 25: mist.append(f'Musik nur in {da:.0%} der Zeit zu hoeren, der Clip-Ton deckt sie zu. In schnitt.json ' + ('"spielton": -6 eintragen (Spiel leiser, Stimme bleibt)' if (d.get('spielton') or 0) > -6 else '"spielton" noch um 3 kleiner, oder bei musik "abstand" um 3 kleiner'))
            if max((len(x) for x in ''.join('x' if v else ' ' for v in leer).split()), default=0) > 4: mist.append(f'Musik setzt aus, zuerst bei {np.argmax(leer) / 10:.1f} s')
        tonbild(os.path.join(o, 'ausgabe', 'ton.jpg'), [('Stimme und Clip', st, (232, 236, 244)), ('Soundeffekte', fx, (255, 150, 40)), ('Hintergrundmusik', mu, (64, 156, 255))], d, p.dauer); gut.append('Tonbild: ' + os.path.join(o, 'ausgabe', 'ton.jpg'))
    except Exception as x: mist.append(f'Tonspuren fehlen: {x}')
    print('\n'.join(gut)); print('\n'.join('  PRUEFEN: ' + m for m in mist) if mist else 'IN ORDNUNG')


if __name__ == '__main__': main()
