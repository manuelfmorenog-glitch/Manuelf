#!/usr/bin/env python3
"""Pista instrumental ORIGINAL de aire andino colombiano (pasillo/bambuco campesino):
tiple rasgueado, bandola en trémolo con la melodía, guitarra marcando bajos y
una suave guacharaca. 3/4 a 138 BPM, Re mayor. Sensación: abuela, campo, tradición.

Uso: python3 make_music_andina.py <segundos> <salida.wav>
"""
import sys, wave
import numpy as np

DUR, OUT = float(sys.argv[1]), sys.argv[2]
SR, BPM = 44100, 138
B = 60 / BPM; BAR = 3 * B
N = int(SR * (DUR + 3)); L, R = np.zeros(N), np.zeros(N)
rng = np.random.default_rng(21)
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def tt(d): return np.arange(int(SR * d)) / SR
def put(s, t, g=1., pan=0.):
    i = int(t * SR); j = min(N, i + len(s))
    if 0 <= i < N: L[i:j] += s[:j - i] * g * (1 - pan); R[i:j] += s[:j - i] * g * (1 + pan)
def ks(m, d, bright=.5, decay=3.0):
    """Cuerda pulsada (Karplus-Strong simple)."""
    f = hz(m); n = int(SR * d); p = max(2, int(SR / f))
    buf = rng.uniform(-1, 1, p); out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = (1 - bright) * buf[i % p] + bright * .5 * (buf[i % p] + buf[(i + 1) % p])
    return out * np.exp(-tt(d) * decay)
_cache = {}
def note(m, d, kind):
    k = (m, round(d, 2), kind)
    if k not in _cache:
        if kind == "tiple": _cache[k] = ks(m, d, .55, 5.0) + .6 * ks(m + 12, d, .6, 6.0)
        elif kind == "bandola": _cache[k] = ks(m, d, .35, 7.0)
        else: _cache[k] = ks(m, d, .6, 2.2)
    return _cache[k]
def strum(ch, t, g, down=True):
    order = ch if down else ch[::-1]
    for j, n in enumerate(order): put(note(n, .5, "tiple"), t + j * .011, g / len(ch) * 2.2, -.2)
def guach(t, g=.18):
    d = tt(.09); n = np.diff(rng.standard_normal(len(d) + 1)) * (1 + np.sign(np.sin(2 * np.pi * 70 * d))) * .5
    put(n * np.exp(-d * 25), t, g, .35)

# D - A - Bm - G - D - Em - A - D
CH = [[62, 66, 69, 74], [61, 64, 69, 73], [59, 62, 66, 71], [59, 62, 67, 71],
      [62, 66, 69, 74], [59, 64, 67, 71], [61, 64, 69, 73], [62, 66, 69, 74]]
BASS = [50, 45, 47, 43, 50, 40, 45, 50]
# melodía (negras de 3/4): None = silencio
MEL = [[78, 76, 74], [73, 76, 81], [78, None, 74], [79, 78, 76],
       [78, 81, 83], [79, 76, 79], [76, 73, 69], [74, None, None],
       [81, 79, 78], [76, 78, 81], [83, 81, 78], [79, None, 76],
       [74, 78, 81], [79, 76, 74], [73, 76, 73], [74, None, None]]
nb = int(DUR / BAR) + 1
for i in range(nb):
    t0 = i * BAR
    if t0 > DUR - 2.4: break
    k = i % 8; ch = CH[k]
    put(note(BASS[k] - 12, 1.2, "guit"), t0, .55)                  # bajo en el 1
    put(note(BASS[k] - 12 + 7, .8, "guit"), t0 + 2 * B, .3)          # quinta en el 3
    strum(ch, t0 + B, .5, True); strum(ch, t0 + 1.5 * B, .3, False); strum(ch, t0 + 2 * B, .45, True)  # pasillo
    guach(t0 + B); guach(t0 + 2 * B); guach(t0 + 2.5 * B, .1)
    if i >= 1:  # bandola con trémolo
        for q, mn in enumerate(MEL[(i - 1) % 16]):
            if mn is None: continue
            for r in range(4): put(note(mn, .22, "bandola"), t0 + q * B + r * B / 4, .16 if r == 0 else .1, .25)
tend = DUR - 2.2
put(note(38, 2.2, "guit"), tend, .6); strum([62, 66, 69, 74], tend, .7)
for r in range(6): put(note(74, .3, "bandola"), tend + r * .07, .12 * (1 - r / 7), .25)

ir = rng.standard_normal(int(SR * 1.6)) * np.exp(-tt(1.6) * 3.5); ir[:600] = 0
def verb(x):
    size = 1 << (len(x) + len(ir) - 1).bit_length()
    return np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(ir, size), size)[:len(x)]
L = L + .015 * verb(L); R = R + .015 * verb(R)
st = np.stack([L, R], 1)[:int(SR * DUR)]
fo = int(SR * 1.8); st[-fo:] *= np.linspace(1, 0, fo)[:, None]
st[:int(SR * .3)] *= np.linspace(0, 1, int(SR * .3))[:, None]
st = np.tanh(st * 1.2); st /= np.abs(st).max() / .85
with wave.open(OUT, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())
print("ok")
