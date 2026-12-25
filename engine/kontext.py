"""Worum geht es in dem Clip? Holt Titel, Kategorie, Ersteller und den ECHTEN Twitch-Chat genau zu dieser Stelle (nur lesen, ohne Anmeldung).

  python kontext.py <twitch-clip-link> [--json ziel.json]

Der Chat verraet, warum geclippt wurde: Wo auf einmal viele gleichzeitig schreiben ("HAHAHA", "??", Emotes), sitzt der Witz, auch wenn niemand redet.
Klappt nur, solange die Aufzeichnung des Streams (VOD) noch online ist. Sonst bleiben Titel und Angaben, und der Chat im Bild muss reichen.
"""
import collections, difflib, json, math, re, sys, urllib.request
import basis

ADR, KENNUNG = 'https://gql.twitch.tv/gql', 'kimne78kx3ncx6brgo4mv6wki5h1ko'       # oeffentliche Kennung der Twitch-Website, kein Schluessel
LACHT = re.compile(r'(ha){2,}|(he){2,}|\bx+d+\b|lo+l|lmao|kekw?|omegalul|lul|pepela|icant|💀|😂|🤣|aha{2,}|ahah|ajaj|auja', re.I)
SCHOCK = re.compile(r'^\?+$|\bwas\b.*\?|\bwtf\b|\bwhat\b|digga|junge|oha|omg|monka|😳|alter|hä+\b', re.I)


def frage(koerper):
    r = urllib.request.Request(ADR, json.dumps(koerper).encode(), {'Client-ID': KENNUNG, 'Content-Type': 'application/json'})
    return json.loads(urllib.request.urlopen(r, timeout=15).read())


def clip_info(link):
    m = re.search(r'(?:/clip/|clips\.twitch\.tv/)([\w-]+)', link)
    if not m: return None
    q = '{clip(slug:"%s"){title createdAt viewCount durationSeconds videoOffsetSeconds language curator{displayName} broadcaster{displayName} game{name} video{id title}}}' % m.group(1)
    return (frage({'query': q}).get('data') or {}).get('clip')


def chat(video, von, bis):
    """Alle Nachrichten zwischen zwei Stellen der Aufzeichnung. -> [[sekunde, name, text]]"""
    o, gesehen, t = [], set(), int(von)
    for _ in range(40):
        r = frage([{'operationName': 'VideoCommentsByOffsetOrCursor', 'variables': {'videoID': str(video), 'contentOffsetSeconds': t},
                    'extensions': {'persistedQuery': {'version': 1, 'sha256Hash': 'b70a3591ff0f4e0313d126c6a1502d79a1c02baebb288227c582044aa76adf6a'}}}])
        k = (((r[0].get('data') or {}).get('video') or {}).get('comments') or {}).get('edges') or []; neu = 0
        for e in k:
            n = e['node']
            if n['id'] in gesehen: continue
            gesehen.add(n['id']); neu += 1; s = n['contentOffsetSeconds']
            if von <= s <= bis: o.append([s, (n.get('commenter') or {}).get('displayName') or '?', ''.join(f['text'] for f in n['message']['fragments'])])
        if not k or k[-1]['node']['contentOffsetSeconds'] > bis: break
        t = k[-1]['node']['contentOffsetSeconds'] if neu and k[-1]['node']['contentOffsetSeconds'] > t else t + 1
    return o


def mit_chat(d, vod, a):
    """Haengt den Chat an: a = Sekunde im Stream, an der das Video beginnt. Die 45 s davor kommen mit, sie erklaeren oft die Lage."""
    d['chat'] = [[s - a, n, t] for s, n, t in chat(vod, max(0, a - 45), a + d['dauer'] + 12)]; z = collections.Counter(int(s) for s, _, _ in d['chat'])
    d['tempo'] = [[s, z.get(s, 0)] for s in range(-45, d['dauer'] + 12)]; return d


def strom(vod, von, bis):
    """Titel und Chat zu einer Stelle in einem ganzen Stream (Link twitch.tv/videos/...), wenn es keinen Clip davon gibt."""
    v = (frage({'query': '{video(id:"%s"){title createdAt viewCount game{name} owner{displayName}}}' % vod}).get('data') or {}).get('video')
    if not v: return {'hinweis': 'die Aufzeichnung ist nicht mehr da, Titel und Chat fehlen'}
    return mit_chat({'titel': v['title'], 'streamer': (v.get('owner') or {}).get('displayName'), 'kategorie': (v.get('game') or {}).get('name'), 'aufrufe': v['viewCount'], 'erstellt': v['createdAt'], 'dauer': int(round(bis - von)), 'genau': True}, vod, int(round(von)))


def kontext(link, start=None, davor=0, dauer=None):
    """start = genaue Stelle im Stream (stream.py), dann stimmt der Chat auf die Sekunde. davor/dauer, wenn der Clip verlaengert wurde."""
    c = clip_info(link)
    if not c: return {'hinweis': 'kein Twitch-Clip, Titel und Beschreibung von Hand ansehen'}
    d = {'titel': c['title'], 'streamer': (c.get('broadcaster') or {}).get('displayName'), 'geclippt_von': (c.get('curator') or {}).get('displayName'), 'aufrufe': c['viewCount'],
         'kategorie': (c.get('game') or {}).get('name'), 'stream_titel': (c.get('video') or {}).get('title'), 'erstellt': c['createdAt'], 'dauer': c['durationSeconds'], 'chat': [], 'tempo': []}
    if c.get('video') and c.get('videoOffsetSeconds') is not None:
        d['dauer'] = c['durationSeconds'] = int(dauer or c['durationSeconds']); a = int(round(start - davor)) if start is not None else max(0, c['videoOffsetSeconds'] - c['durationSeconds']); d['genau'] = start is not None      # Twitch nennt ungefaehr das Ende des Clips
        mit_chat(d, c['video']['id'], a)
    return d


def abgleich(d, worte):
    """Twitch nennt die Clip-Stelle oft 0 bis 40 s falsch. Probe: Bei welcher Verschiebung tauchen gesprochene Woerter 1 bis 8 s spaeter im Chat auf?"""
    if not d.get('chat') or not worte: return None
    if d.get('genau'): print('Chat und Clip liegen auf derselben Uhr (im Stream gefunden). Der Chat reagiert 2 bis 8 s spaeter.'); return 0
    def kern(x): return re.sub(r'[^a-zäöüß]', '', x.lower())
    def gleich(x, y): return x[:2] == y[:2] and difflib.SequenceMatcher(None, x, y).ratio() > .74
    rede = [(kern(w['w']), w['s']) for w in worte if len(kern(w['w'])) >= 6]; paare = [s - z for s, _, t in d['chat'] for x in {kern(x) for x in t.split()} if len(x) >= 6 for k, z in rede if gleich(k, x)]
    treffer = {v: sum(1 <= p + v <= 8 for p in paare) for v in range(-5, 46)}; v = max(treffer, key=lambda k: (treffer[k], -abs(k))); fern = max([n for k, n in treffer.items() if abs(k - v) > 8] or [0])
    if treffer[v] >= 3 and treffer[v] > fern * 1.4: print(f'Abgleich: die Nachrichten passen am besten mit {v:+d} s Verschiebung ({treffer[v]} gemeinsame Woerter)'); return v
    print('Abgleich: Verschiebung nicht eindeutig. An einem markanten Wort oder am eingeblendeten Chat selbst ausrichten (Twitch liegt 0 bis 40 s daneben)'); return None


def auswahl(d, worte=(), n=36):
    """Die Nachrichten, die etwas verraten: ganze Saetze, Lachen, Staunen, Woerter aus dem Clip. Befehle, Bots, Abos und reine Emotes fallen weg,
    Gleiches wird gezaehlt. -> [[Sekunde, Anzahl, Text]]"""
    kern = lambda x: re.sub(r'[^a-zäöüß]', '', x.lower()); rede = {kern(w['w']) for w in worte if len(kern(w['w'])) >= 5}; L, zuletzt = [], {}
    for s, wer, t in d.get('chat', []):
        if re.search(r'(bot|elements)$', wer, re.I) or t.startswith('!') or re.search(r'\b(subscribed|gifted|raiders)\b|^\[Werbung\]', t): continue
        if not (LACHT.search(t) or SCHOCK.search(t) or re.search(r'(?:^|\s)[A-ZÄÖÜ]?[a-zäöüß]{2,}[.,!?]*(?=\s|$)', t)): continue      # nur Emotes
        k = kern(t)[:24] or t[:8]; z = zuletzt.get(k)
        if z and s - z[0] <= 8: z[1] += 1; continue
        z = zuletzt[k] = [s, 1, t]; L.append(z)
    def wert(z):
        s, m, t = z; w = [kern(x) for x in t.split()]
        return 2 * bool(LACHT.search(t)) + 1.5 * bool(SCHOCK.search(t)) + min(len(w), 8) * .25 + 2 * sum(x in rede for x in set(w)) + 1.5 * math.log(m) + (1 if -4 <= s <= d['dauer'] + 8 else -1.5) - max(0, len(t) - 120) / 60
    return sorted(sorted(L, key=lambda z: -wert(z))[:n])


def kurz(d, worte=()):
    """Alles, was man zum Verstehen braucht, in wenigen Zeilen. Der ganze Chat liegt daneben in chat.txt."""
    if 'titel' not in d: return [d.get('hinweis', 'kein Titel und kein Chat')]
    o = [' | '.join(f"{k}: {d[k]}" for k in ('titel', 'streamer', 'kategorie', 'stream_titel', 'aufrufe', 'erstellt') if d.get(k) is not None)]
    if not d.get('chat'): return o + ['Chat: keiner da (Aufzeichnung weg). Ist er im Bild eingeblendet, dort lesen.']
    n = int(d['dauer']); mittel = len(d['chat']) / max(len(d['tempo']), 1); T = []
    for a in range(-20, n + 12, 4):
        m = [x for x in d['chat'] if a <= x[0] < a + 4]; la, sc = sum(bool(LACHT.search(x[2])) for x in m), sum(bool(SCHOCK.search(x[2])) for x in m); T.append((a, len(m), la, sc, len(m) > max(4, mittel * 4 * 1.7) or la >= max(3, len(m) * .3)))
    o += [f"Chat: {len(d['chat'])} Nachrichten, im Schnitt {mittel * 4:.0f} je 4 Sekunden. Der Chat reagiert 2 bis 8 s nach dem Ereignis.",
          '  je 4 s, erst die 20 s vor dem Clip: ' + ' '.join(f'({k})' if v else str(k) for a, k, _, _, v in T if a < 0) + '  dann ab 0 s: ' + ' '.join(f'({k})' if v else str(k) for a, k, _, _, v in T if a >= 0) + '   (in Klammern: auffaellig viel los)']
    for a, k, la, sc, v in sorted(sorted([x for x in T if x[4]], key=lambda x: -(x[1] / max(mittel * 4, 1) + x[2] + .5 * x[3]))[:4]): o.append(f'  {a:3d} bis {a + 4:3d} s: {k} Nachrichten, davon {la} lachen, {sc} staunen')
    return o + ['  Nachrichten, die etwas verraten (alle in chat.txt):'] + [f"  {int(s):4d} s  {t[:140]}" + (f'  (so oder aehnlich {m} mal)' if m > 1 else '') for s, m, t in auswahl(d, worte)]


def zeigen(d):
    print(' | '.join(f'{k}: {v}' for k, v in d.items() if k not in ('chat', 'tempo', 'genau') and v is not None))
    if not d.get('chat'): return print('Kein Chat verfuegbar (Aufzeichnung weg oder kein Twitch-Clip). Chat im Bild lesen, falls er eingeblendet ist.')
    mittel = len(d['chat']) / max(len(d['tempo']), 1); print(f"{len(d['chat'])} Nachrichten, im Schnitt {mittel:.1f} je Sekunde")
    for a in range(-44, int(d['dauer']) + 12, 4):
        m = [x for x in d['chat'] if a <= x[0] < a + 4]; la, sc = sum(bool(LACHT.search(x[2])) for x in m), sum(bool(SCHOCK.search(x[2])) for x in m)
        print(f'{a:4d} bis {a + 4:3d} s: {len(m):3d} Nachrichten, {la} lachen, {sc} staunen' + ('  <<< AUSSCHLAG' if len(m) > max(4, mittel * 4 * 1.7) or la >= max(3, len(m) * .3) else ''))
    for s, n, t in d['chat']: print(f'  {s:4d}  {n}: {t[:110]}')


if __name__ == '__main__':
    d = kontext(sys.argv[1]); zeigen(d)
    if '--json' in sys.argv: json.dump(d, open(sys.argv[sys.argv.index('--json') + 1], 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
