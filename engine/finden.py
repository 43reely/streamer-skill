"""Findet gerade gut laufende Clips bei Twitch, sortiert nach Aufrufen. Zum Aussuchen, geladen wird hier nichts.

  python finden.py xrohat eliasn97 trymacs                 beste Clips der letzten 7 Tage
  python finden.py xrohat --zeit tag|woche|monat           anderer Zeitraum
  python finden.py xrohat --min 1000 --anzahl 10           nur ab 1000 Aufrufen, 10 je Kanal
Spalten: Aufrufe, Dauer, Datum, Kategorie, Kanal, Titel, Link, und ob der ganze Stream noch da ist (dann laesst sich der Clip verlaengern).
Viele Aufrufe heissen bei Twitch oft nur: jemand hat den Link geteilt. Ob der Clip lustig ist, sagen Titel, Chat und Ansehen.
"""
import sys
import basis, kontext

ZEIT = {'tag': 'LAST_DAY', 'woche': 'LAST_WEEK', 'monat': 'LAST_MONTH', 'immer': 'ALL_TIME'}


def holen(login, zeit='woche', anzahl=20):
    q = 'query($l:String!,$n:Int!,$z:ClipsPeriod!){user(login:$l){displayName clips(first:$n,criteria:{period:$z,sort:VIEWS_DESC}){edges{node{slug title viewCount durationSeconds createdAt videoOffsetSeconds game{name} video{id} curator{displayName}}}}}}'
    u = ((kontext.frage({'query': q, 'variables': {'l': login, 'n': anzahl, 'z': ZEIT[zeit]}}).get('data') or {}).get('user'))
    return None if u is None else [{**e['node'], 'kanal': u['displayName'], 'login': login} for e in (u['clips'] or {}).get('edges', [])]


def main():
    a = sys.argv[1:]; w = lambda k, s: a[a.index(k) + 1] if k in a else s; werte = {a[i + 1] for i, x in enumerate(a) if x.startswith('--')}
    L = []
    for l in [x for x in a if not x.startswith('--') and x not in werte]:
        c = holen(l.lower(), w('--zeit', 'woche'), int(w('--anzahl', 20)))
        if c is None: print('Kanal gibt es nicht:', l)
        else: L += c
    for n in sorted((x for x in L if x['viewCount'] >= int(w('--min', 0))), key=lambda x: -x['viewCount']):
        print(f"{n['viewCount']:7d} | {n['durationSeconds']:2d} s | {n['createdAt'][:10]} | {((n['game'] or {}).get('name') or '-')[:18]:18s} | {n['kanal'][:14]:14s} | {n['title'][:70]:70s} | https://www.twitch.tv/{n['login']}/clip/{n['slug']}" + (' | Stream da' if n['video'] and n['videoOffsetSeconds'] is not None else ''))


if __name__ == '__main__': main()
