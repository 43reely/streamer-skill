"""Genauer hinsehen: zwoelf Bilder aus einem kurzen Stueck des Clips, gross und mit Uhrzeit.

  python lupe.py <name> 7.5-10                       zwoelf Bilder zwischen 7,5 und 10 s
  python lupe.py <name> 7.5-10 22-23.5               zwei Stellen, je eine Datei
  python lupe.py <name> 7.5-10 --nah 600,0,900,700   nur dieser Ausschnitt im Original (x,y,Breite,Hoehe), dafuer groesser

Schreibt arbeit/lupe.jpg (bei mehreren Stellen lupe1.jpg, lupe2.jpg ...). Fuer schnelle Spielszenen, kleine Gesichter und alles, was in
uebersicht.jpg mit einem Bild je Sekunde untergeht. Die Zeiten sind Sekunden im Originalclip, wie ueberall in schnitt.json.
"""
import os, sys
import basis
import cv2
import numpy as np


def main():
    a = sys.argv[1:]; nah = None
    if '--nah' in a: i = a.index('--nah'); nah = [int(x) for x in a[i + 1].split(',')]; del a[i:i + 2]
    if len(a) < 2: sys.exit(__doc__)
    arb = os.path.join(basis.ordner(a[0]), 'arbeit'); q = os.path.join(arb, 'quelle_cfr.mp4'); c = cv2.VideoCapture(q); fps, n = c.get(5), int(c.get(7))
    if not n: sys.exit(f'{q} fehlt, erst vorbereiten.py laufen lassen')
    for nr, s in enumerate(a[1:], 1):
        von, bis = (float(x.replace(',', '.')) for x in s.split('-'))
        if von >= n / fps or bis <= von: print(f'{s}: so eine Stelle gibt es nicht, der Clip ist {n / fps:.1f} s lang'); continue
        B = sorted({min(n - 1, max(0, int(round(t * fps)))) for t in np.linspace(von, bis, 12)}); K = []
        c.set(cv2.CAP_PROP_POS_FRAMES, B[0]); i = B[0]
        for z in B:                                                              # vorwaerts durchlaufen ist schneller als zwoelfmal springen
            while i < z: c.grab(); i += 1
            ok, f = c.read(); i += 1
            if not ok: break
            if nah: f = f[max(0, nah[1]):nah[1] + nah[3], max(0, nah[0]):nah[0] + nah[2]]
            b = 480; h = int(round(f.shape[0] * b / f.shape[1])); f = cv2.resize(f, (b, h), interpolation=cv2.INTER_AREA if f.shape[1] > b else cv2.INTER_CUBIC)
            for farbe, dick in (((0, 0, 0), 5), ((0, 255, 255), 2)): cv2.putText(f, f'{z / fps:.2f}', (10, 32), 0, .95, farbe, dick, cv2.LINE_AA)
            K.append(cv2.copyMakeBorder(f, 0, 6, 0, 6, cv2.BORDER_CONSTANT))
        if not K: print(f'{s}: ließ sich nicht lesen'); continue
        K += [np.zeros_like(K[0])] * (-len(K) % 4); ziel = os.path.join(arb, f"lupe{nr if len(a) > 2 else ''}.jpg")
        basis.bild(ziel, np.vstack([np.hstack(K[k:k + 4]) for k in range(0, len(K), 4)]), 88); print(f'{von:g} bis {bis:g} s: {ziel}')


if __name__ == '__main__': main()
