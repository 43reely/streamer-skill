"""Was wurde wirklich gesagt? Rechnet mehrere Lesarten gegen den Ton und sagt, welche am besten passt.

  python wortprobe.py <ordner> "11.0-13.9: nicht auf jemanden verlassen | nicht auf jeden Fall" "20.4-21.4: Dein Terzi ist tot, ne? | Dein Tertia ist tot"
  python wortprobe.py <ordner> "11.0-13.9:"                         ohne Lesarten: nur noch einmal frei hoeren, fuenf Vorschlaege

Fuer Namen, Slang und jede Stelle, an der die Fassungen auseinandergehen. Niemandem Worte in den Mund legen, die nicht zu hoeren sind.
Unter jeder Stelle steht das Urteil: KLAR, UNENTSCHIEDEN oder UNSICHER. Bei den letzten beiden entscheiden Titel, Chat und Bild, sonst bleibt das Wort weg.
Punkte: 0 waere perfekt, je naeher an 0 desto besser. Die erste Zahl ist der Schnitt je Wortteil (bevorzugt lange Texte), die zweite die Summe (bevorzugt kurze).
Mindestens 2 s nehmen, am besten den ganzen Satz: bei kurzen Schnipseln kommt nur 'Vielen Dank' heraus. Mehrere Stellen in EINEM Aufruf, das Laden des Modells dauert am laengsten.
"""
import os, re, sys
import basis
basis.ton_umgebung()
os.environ.setdefault('OMP_NUM_THREADS', '2')
import numpy as np, torch
from hoeren import MODELL, SR, laden
from transformers import WhisperForConditionalGeneration, WhisperProcessor, logging
logging.set_verbosity_error(); logging.disable_progress_bar()


def urteil(P, L=()):
    """[(Schnitt, Summe, Text)] -> das Urteil. Klar ist es nur, wenn beide Zahlen dasselbe sagen und der Text ueberhaupt zum Ton passt.
    L sind die eigenen Lesarten. Gemessen wird der Klang, nicht der Sinn: Gewinnt etwas, das nur gehoert wurde, steht dabei, welche eigene am besten passt."""
    G, kern = {}, lambda t: re.sub(r'\W+', '', t.lower())                                              # Satzzeichen und Grossschreibung zaehlen nicht
    for x in sorted(P, reverse=True): G.setdefault(kern(x[2]), x)
    a, *rest = G.values(); nah = [x[2] for x in rest if a[0] - x[0] < .25 or x[1] > a[1]][:2]; eigen = [x for k, x in G.items() if k in map(kern, L)]
    if a[0] < -2: s = f"UNSICHER: Nicht einmal '{a[2]}' passt gut zum Ton. Titel, Chat und Bild fragen, sonst an dieser Stelle kein Untertitel"
    elif nah: s = f"UNENTSCHIEDEN: '{a[2]}' oder " + ' oder '.join(f"'{t}'" for t in nah) + '. Titel, Chat und Bild entscheiden, sonst an dieser Stelle kein Untertitel'
    else: s = f"KLAR: '{a[2]}'"
    if eigen and a not in eigen: s += f"\n     Das ist keine deiner Lesarten. Ergibt es im Satz keinen Sinn, passt von deinen am besten: '{eigen[0][2]}' ({eigen[0][0]:.2f}" + (f', die naechste hat {eigen[1][0]:.2f})' if eigen[1:] else ')')
    return s


def main():
    o, stellen = basis.ordner(sys.argv[1]), sys.argv[2:]; a = laden(os.path.join(o, 'arbeit', 'quelle_cfr.stimme.wav')); gpu = torch.cuda.is_available(); ger, typ = ('cuda', torch.float16) if gpu else ('cpu', torch.float32)
    pr = WhisperProcessor.from_pretrained(MODELL, local_files_only=True); mo = WhisperForConditionalGeneration.from_pretrained(MODELL, local_files_only=True, dtype=typ).to(ger); tk = pr.tokenizer
    kopf = tk.convert_tokens_to_ids(['<|startoftranscript|>', {'german': '<|de|>', 'english': '<|en|>', 'turkish': '<|tr|>'}.get(basis.E['sprache'], '<|de|>'), '<|transcribe|>', '<|notimestamps|>']); schluss = tk.convert_tokens_to_ids('<|endoftext|>')
    for s in stellen:
        zeit, _, rest = s.partition(':'); von, bis = map(float, zeit.split('-')); rand = np.zeros(SR // 2, np.float32); st = a[int(von * SR):int(bis * SR)]
        f = pr(np.r_[rand, st, rand], sampling_rate=SR, return_tensors='pt').input_features.to(ger, typ); print(f'\n{von:.1f} bis {bis:.1f} s')
        with torch.no_grad():
            r = mo.generate(f, language=basis.E['sprache'], task='transcribe', num_beams=5, num_return_sequences=5, max_new_tokens=60); frei = list(dict.fromkeys(x.strip() for x in tk.batch_decode(r, skip_special_tokens=True))); L = [x.strip() for x in rest.split('|') if x.strip()]; enc = mo.model.encoder(f); P = []
            for t in dict.fromkeys(L + frei):
                ids = torch.tensor([kopf + tk.encode(' ' + t, add_special_tokens=False) + [schluss]], device=ger); lp = mo(encoder_outputs=enc, decoder_input_ids=ids[:, :-1]).logits.float().log_softmax(-1)[0].gather(1, ids[0, 1:, None])[len(kopf) - 1:, 0]; P.append((float(lp.mean()), float(lp.sum()), t))
        for m, g, t in sorted(P, reverse=True): print(f"  {m:6.2f}  (gesamt {g:6.1f})  {'Lesart ' if t in L else 'gehoert'}  {t}")
        print('  => ' + urteil(P, L) if P else '  => nichts zu hoeren')


if __name__ == '__main__':
    with basis.Grafikkarte(): main()
