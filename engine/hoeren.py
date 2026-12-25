"""Wortgenaues Transkript mit Whisper auf der Grafikkarte (large-v3-turbo, lokal, kostenlos).

  python hoeren.py <sprache> [--trennen] <datei> [<datei> ...]
  --trennen: vorher Stimme und Rest trennen (trennen.py) und nur die Stimme abhoeren, alles in einem Prozess
  Liegt die Python-Umgebung auf einer Festplatte statt auf einer SSD, dauert der Start 1 bis 2 Minuten.
  sprache: german, english, turkish ... (ausgeschrieben)

Schreibt neben jede Datei <name>.worte.json: [{"w","s","e"}] in Sekunden, dazu <name>.fassungen.json.
Gehoert wird mehrmals: mit der angegebenen Sprache, ohne Vorgabe (gemischte Saetze), und wenn beides unsicher ist, noch einmal Satz fuer Satz.
Die sicherste Fassung, die auch wenig auslaesst, gewinnt. Die anderen stehen in fassungen.json, sie helfen bei Slang und bei Pointen in einer anderen Sprache.
Laengere Dateien werden an der leisesten Stelle in Stuecke bis 28 s geteilt. Das Modell wird nur einmal geladen.
Whisper verhoert sich bei Namen und Slang: Wortlaut immer gegen Kontext und Bild pruefen, die Zeiten stimmen auf rund 0,1 s.
"""
import json, os, re, subprocess, sys, time
T0 = time.time()
import basis
basis.ton_umgebung()
os.environ.setdefault('OMP_NUM_THREADS', '4')
import numpy as np, torch
from transformers import WhisperForConditionalGeneration, WhisperProcessor
from transformers.modeling_outputs import BaseModelOutput

SR, MODELL = 16000, basis.E['whisper']
ERFUNDEN = re.compile(r'sous-titrage|radio-canada|amara\.org|untertitel(ung)?\b|im auftrag des|fürs zuschauen|for watching|like and subscribe|abonne|altyaz', re.I)      # das schreibt Whisper, wenn niemand redet
GUT = -2.1                                    # ab hier lohnt keine zweite Fassung
UNSICHER = -2.6                               # mittlere Sicherheit je Wortteil: um -2 stimmt fast alles, unter -2.6 wird geraten


def laden(pfad):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', pfad, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).copy()


def modell():
    """-> (Vorbereiter, Modell, Geraet, Zahlentyp). Mit NVIDIA auf der Karte in halber Genauigkeit, sonst auf dem Prozessor."""
    gpu = torch.cuda.is_available(); ger, typ = ('cuda', torch.float16) if gpu else ('cpu', torch.float32)
    try: pr = WhisperProcessor.from_pretrained(MODELL, local_files_only=True); nur = True            # liegt das Modell schon da, nicht ins Netz
    except Exception: pr = WhisperProcessor.from_pretrained(MODELL); nur = False
    mo = WhisperForConditionalGeneration.from_pretrained(MODELL, local_files_only=nur, dtype=typ, attn_implementation='eager').to(ger); vorn, merk = mo.model.encoder.forward, {}

    def einmal(input_features, **kwargs):
        """Jedes Stueck Ton nur einmal abhoeren, egal wie viele Fassungen daraus entstehen. Und nicht aufheben, worauf der Encoder dabei geachtet hat:
        Fuer die Wortzeiten zaehlt nur der Decoder. Das andere waeren 3 GB auf der Karte, ohne NVIDIA 6 GB Arbeitsspeicher."""
        if 'x' not in merk or merk['x'].shape != input_features.shape or not torch.equal(merk['x'], input_features): merk.update(x=input_features, y=vorn(input_features, **{**kwargs, 'output_attentions': False})[0])
        return BaseModelOutput(last_hidden_state=merk['y'])
    mo.model.encoder.forward = einmal
    return pr, mo, ger, typ


def stuecke(a, laengstens=28.0):
    """Schnittstellen an den leisesten Stellen, damit kein Wort zerteilt wird."""
    teile, von = [], 0
    while len(a) - von > laengstens * SR:
        lo, hi = von + int(18 * SR), von + int(laengstens * SR)
        f = int(0.2 * SR); e = [float(np.sqrt((a[i:i + f] ** 2).mean())) for i in range(lo, hi - f, f // 4)]
        s = lo + int(np.argmin(e)) * (f // 4) + f // 2
        teile.append((von, s)); von = s
    return teile + [(von, len(a))]


def main():
    sprache, dateien = sys.argv[1], sys.argv[2:]; print(f'Start {time.time() - T0:.0f} s', flush=True)
    if dateien[0] == '--trennen':
        from trennen import trennen
        trennen(dateien[1:]); dateien = [os.path.splitext(q)[0] + '.stimme.wav' for q in dateien[1:]]; torch.cuda.empty_cache()
    pr, mo, ger, typ = modell(); print(f'Modell da nach {time.time() - T0:.0f} s', flush=True); ende_id = pr.tokenizer.convert_tokens_to_ids('<|endoftext|>')
    def hoer(a, spr):
        """Ein Stueck bis 28 s -> (Worte mit Zeiten, Sicherheit). Die halbe Sekunde Stille am Rand verhindert, dass das erste Wort verloren geht."""
        rand = np.zeros(SR // 2, np.float32); ein = pr(np.r_[rand, a, rand], sampling_rate=SR, return_tensors='pt', return_attention_mask=True); f = ein.input_features.to(ger, typ)
        with torch.no_grad():
            r = mo.generate(f, attention_mask=ein.attention_mask.to(ger), language=spr, task='transcribe', return_timestamps=True, return_token_timestamps=True, return_segments=True, max_new_tokens=min(300, 24 + int(len(a) / SR * 11)))      # schneller redet niemand, sonst fantasiert das Modell an leisen Stellen minutenlang
            ids = r['sequences'][:1]; zeiten = [t for x in r['segments'][0] for t in x['token_timestamps'].tolist()]; del r      # nicht r['token_timestamps']: dort zaehlt jeder Durchgang wieder ab null, ganze Saetze standen zehn Sekunden zu frueh
            w = mo(f, decoder_input_ids=ids[:, :-1]).logits.float().log_softmax(-1)[0].gather(1, ids[0, 1:, None])[:, 0]; w = w[ids[0, 1:] < ende_id]; sicher = float(w.mean()) if len(w) else -9.0
        teil, o, lang = [], [], len(a) / SR
        for tok, t in zip(ids[0].tolist(), zeiten):
            if tok >= ende_id: continue
            t = min(max(t - .5, 0.0), lang); st = pr.tokenizer.decode([tok])
            if st.startswith(' ') or not teil: teil.append({'ids': [tok], 's': t, 'e': t})
            else: teil[-1]['ids'].append(tok)
            teil[-1]['e'] = t
        for k, x in enumerate(teil): naechst = teil[k + 1]['s'] if k + 1 < len(teil) else lang; o.append({'w': pr.tokenizer.decode(x['ids']).strip(), 's': x['s'], 'e': min(naechst, x['e'] + .6)})
        o = [x for x in o if x['w']]; hinten = sum(x['s'] >= lang - .02 for x in o); o = o[:-hinten] if hinten > 2 else o      # mehrere Worte hinter dem Ende des Tons sind erfunden
        return ([], -9.0) if ERFUNDEN.search(' '.join(x['w'] for x in o)) else (o, sicher)

    def saetze(a):
        """An Pausen ab 0,45 s teilen, Stuecke unter 1,5 s bleiben beim Nachbarn, hoechstens 8 Stuecke."""
        k = int(.03 * SR); e = np.array([np.sqrt((a[i:i + k] ** 2).mean()) for i in range(0, len(a) - k, k)]); laut = np.where(e > e.max() * .06)[0]
        if not len(laut): return [(0, len(a))]
        g = [0] + [int((x + y) / 2) * k for x, y in zip(laut, laut[1:]) if (y - x) * .03 >= .45] + [len(a)]; o = [[g[0], g[1]]]
        for x, y in zip(g[1:], g[2:]):
            if o[-1][1] - o[-1][0] < max(1.5 * SR, len(a) / 8): o[-1][1] = y
            else: o.append([x, y])
        return o

    def luecke(a, w):
        """Anteil der hoerbaren Sprache, zu dem die Fassung gar kein Wort hat (0 = alles abgedeckt)."""
        k = int(.03 * SR); e = np.array([np.sqrt((a[i:i + k] ** 2).mean()) for i in range(0, len(a) - k, k)]); T = np.where(e > e.max() * .12)[0] * .03
        return float(np.mean([not any(x['s'] - .35 <= t <= min(x['e'], x['s'] + 1.0) + .35 for x in w) for t in T])) if len(T) else 0.0

    for q in dateien:
        a = laden(q); worte, fass = [], []
        for von, bis in stuecke(a):
            st = a[von:bis]; note = lambda x: x[2] - 2 * luecke(st, x[1]); f = [('vorgabe', *hoer(st, sprache))]
            if note(f[0]) < GUT: f.append(('ohne Vorgabe', *hoer(st, None)))
            if max(map(note, f)) < UNSICHER:                                 # beide raten oder lassen Saetze aus: Satz fuer Satz, je Satz die sicherere Sprache
                L, g = [], []
                for x, y in saetze(st):
                    w, s = hoer(st[x:y], sprache)
                    if s < GUT: w, s = max((w, s), hoer(st[x:y], None), key=lambda z: z[1])
                    g.append((s, len(w))) if w else None; L += [{'w': u['w'], 's': u['s'] + x / SR, 'e': u['e'] + x / SR} for u in w]
                f.append(('Satz fuer Satz', L, sum(s * n for s, n in g) / sum(n for _, n in g) if g else -9.0))
            n, w, s = max(f, key=note); worte += [{'w': x['w'], 's': round(x['s'] + von / SR, 2), 'e': round(x['e'] + von / SR, 2)} for x in w]
            fass += [{'ab': round(von / SR, 1), 'art': x[0], 'sicher': round(x[2], 2), 'luecke': round(luecke(st, x[1]), 2), 'text': ' '.join(u['w'] for u in x[1]), 'gewaehlt': x[0] == n} for x in f]
        json.dump(fass, open(os.path.splitext(q)[0] + '.fassungen.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        aus = os.path.splitext(q)[0] + '.worte.json'
        json.dump(worte, open(aus, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        print('==', os.path.basename(q), ' | '.join(f"{x['art']} {x['sicher']} Luecke {x['luecke']}" for x in fass), f'({time.time() - T0:.0f} s)'); print(' '.join(f"{w['w']}@{w['s']:.2f}" for w in worte), flush=True)


if __name__ == '__main__':
    with basis.Grafikkarte(): main()
