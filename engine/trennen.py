"""Trennt Stimme und Rest (Spiel, Musik, Soundeffekte) mit HTDemucs auf der Grafikkarte.

  python trennen.py <datei> [<datei> ...]

Schreibt <name>.stimme.wav und <name>.rest.wav (44,1 kHz, gleiche Zeiten). Wird gebraucht, um Stillen nur an der Stimme
zu messen (Spielton laeuft weiter) und um in Referenzen die Soundeffekte freizulegen.
"""
import os, random, subprocess, sys
import basis
basis.ton_umgebung()
os.environ.setdefault('OMP_NUM_THREADS', '4')
import numpy as np, soundfile as sf, torch
if basis.E['demucs_ordner']: sys.path.append(basis.E['demucs_ordner'])
SR = 44100


def trennen(dateien):
    from demucs.apply import apply_model
    from demucs.pretrained import get_model
    ger = 'cuda' if torch.cuda.is_available() else 'cpu'
    m = get_model('htdemucs').to(ger).eval(); v = m.sources.index('vocals')
    for q in dateien:
        r = subprocess.run(['ffmpeg', '-v', 'error', '-i', q, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True)
        x = np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy()
        t = torch.from_numpy(x.T).to(ger); mi, st = t.mean(), t.std() + 1e-8
        random.seed(0)      # Demucs verschiebt den Ton zufaellig ein Stueck. Ohne festen Startwert hoerte die Spracherkennung bei jedem Lauf etwas andere Worte
        with torch.no_grad():
            o = apply_model(m, ((t - mi) / st)[None], shifts=1, overlap=0.25)[0][v] * st + mi
        s = o.cpu().numpy().T; b = os.path.splitext(q)[0]
        sf.write(b + '.stimme.wav', s, SR); sf.write(b + '.rest.wav', x - s, SR)
        print('getrennt:', os.path.basename(q), flush=True)


if __name__ == '__main__':
    with basis.Grafikkarte(): trennen(sys.argv[1:])
