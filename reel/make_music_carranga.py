#!/usr/bin/env python3
"""Pista ORIGINAL de carranga navideña suave (Cundinamarca/Boyacá): guitarra marcando bajos,
tiple rasgueado en contratiempo, requinto con la melodía, guacharaca y campanitas navideñas.
2/4 a 116 BPM, Sol mayor. Incluye efectos: notificaciones de chat (sonido genérico propio),
"whoosh" de transición y crujido de empaque.

Uso: python3 make_music_carranga.py <segundos> <salida.wav> <pings_s,..> <whoosh_s,..> <empaque_s,..>
"""
import sys, wave
import numpy as np

DUR, OUT = float(sys.argv[1]), sys.argv[2]
def lst(i): return [float(x) for x in sys.argv[i].split(",")] if len(sys.argv) > i and sys.argv[i] else []
PINGS, WHOOSH, RUSTLE = lst(3), lst(4), lst(5)
SR, BPM = 44100, 116
B = 60 / BPM
N = int(SR * (DUR + 3)); L, R = np.zeros(N), np.zeros(N)
rng = np.random.default_rng(31)
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def tt(d): return np.arange(int(SR * d)) / SR
def put(s, t, g=1., pan=0.):
    i = int(t * SR); j = min(N, i + len(s))
    if 0 <= i < N: L[i:j] += s[:j - i] * g * (1 - pan); R[i:j] += s[:j - i] * g * (1 + pan)
def ks(m, d, bright=.5, decay=3.0):
    f = hz(m); n = int(SR * d); p = max(2, int(SR / f))
    buf = rng.uniform(-1, 1, p); out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]; buf[i % p] = (1 - bright) * buf[i % p] + bright * .5 * (buf[i % p] + buf[(i + 1) % p])
    return out * np.exp(-tt(d) * decay)
_c = {}
def note(m, d, kind):
    k = (m, round(d, 2), kind)
    if k not in _c:
        _c[k] = {"tiple": lambda: ks(m, d, .55, 6) + .6 * ks(m + 12, d, .6, 7),
                 "req": lambda: ks(m, d, .3, 6), "guit": lambda: ks(m, d, .6, 2.5)}[kind]()
    return _c[k]
def strum(ch, t, g):
    for j, n in enumerate(ch): put(note(n, .4, "tiple"), t + j * .01, g / len(ch) * 2.2, -.2)
def guach(t, g=.16):
    d = tt(.08); n = np.diff(rng.standard_normal(len(d) + 1)) * (1 + np.sign(np.sin(2 * np.pi * 75 * d))) * .5
    put(n * np.exp(-d * 28), t, g, .35)
def bell(m, d=1.2):
    t = tt(d); f = hz(m)
    return (np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 6)) * np.exp(-t * 3.5)

CH = [[55, 59, 62, 67], [50, 54, 57, 62], [50, 54, 57, 62], [55, 59, 62, 67],
      [60, 64, 67, 72], [55, 59, 62, 67], [50, 54, 57, 62], [55, 59, 62, 67]]
BS = [43, 38, 38, 43, 48, 43, 38, 43]
MEL = [[71, 74, 76, 74], [72, 71, 69, None], [69, 72, 74, 72], [71, None, 67, None],
       [76, 79, 76, 72], [74, 71, 67, None], [69, 71, 72, 74], [71, None, None, None]]
bar = 2 * B; nb = int(DUR / bar) + 1
for i in range(nb):
    t0 = i * bar
    if t0 > DUR - 2.2: break
    k = (i // 2) % 8 if True else 0; ch = CH[k]
    put(note(BS[k] - 12, .5, "guit"), t0, .55); put(note(BS[k] - 12 + 7, .5, "guit"), t0 + B, .45)
    strum(ch, t0 + B / 2, .42); strum(ch, t0 + 1.5 * B, .42)
    for q in range(4): guach(t0 + q * B / 2, .18 if q % 2 else .1)
    if i >= 2:
        mel = MEL[(i // 2) % 8]
        for q in range(2):
            mn = mel[(i % 2) * 2 + q]
            if mn: put(note(mn + 12, .45, "req"), t0 + q * B, .2, .2)
    if i % 4 == 0 and i >= 2: put(bell(91 if (i // 4) % 2 else 86), t0, .07, .3)
tend = DUR - 2.0
put(note(31, 2, "guit"), tend, .6); strum([55, 59, 62, 67], tend, .6); put(bell(91, 2), tend, .12)

# efectos
def ping():  # notificación genérica (dos tonos suaves, propia)
    t = tt(.32); s = np.sin(2 * np.pi * 1320 * t) * np.exp(-t * 18) + .8 * np.sin(2 * np.pi * 1760 * np.maximum(t - .09, 0)) * np.exp(-np.maximum(t - .09, 0) * 16) * (t > .09)
    return s * .5
def whoosh(d=.45):
    t = tt(d); n = np.convolve(rng.standard_normal(len(t)), np.ones(12) / 12, "same"); return n * np.sin(np.pi * t / d) ** 2 * 1.4
def rustle(d=.7):
    t = tt(d); n = np.diff(rng.standard_normal(len(t) + 1)) * (rng.random(len(t)) > .7) * np.sin(np.pi * t / d); return n * .35
for p in PINGS: put(ping(), p, .9)
for w in WHOOSH: put(whoosh(), w - .2, .5)
for r in RUSTLE: put(rustle(), r, .8, -.3)

st = np.stack([L, R], 1)[:int(SR * DUR)]
fo = int(SR * 1.5); st[-fo:] *= np.linspace(1, 0, fo)[:, None]
st = np.tanh(st * 1.2); st /= np.abs(st).max() / .85
with wave.open(OUT, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())
print("ok")
