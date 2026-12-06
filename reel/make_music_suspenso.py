#!/usr/bin/env python3
"""Apertura de SUSPENSO original (0–4,2 s) para el anuncio del Combo Novena:
dron grave disonante, pulso tipo latido, tic-tac de reloj, trémolo tenso, notificaciones de chat
y una subida (riser) que corta en seco justo antes de la solución.

Uso: python3 make_music_suspenso.py <segundos> <salida.wav> <pings_s,...>
"""
import sys, wave
import numpy as np

DUR, OUT = float(sys.argv[1]), sys.argv[2]
PINGS = [float(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 and sys.argv[3] else []
SR = 44100; N = int(SR * DUR); L, R = np.zeros(N), np.zeros(N)
rng = np.random.default_rng(5)
t_all = np.arange(N) / SR
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def tt(d): return np.arange(int(SR * d)) / SR
def put(s, t, g=1., pan=0.):
    i = int(t * SR); j = min(N, i + len(s))
    if 0 <= i < N: L[i:j] += s[:j - i] * g * (1 - pan); R[i:j] += s[:j - i] * g * (1 + pan)
CUT = DUR - .35  # silencio dramático antes de la solución
env = np.clip(t_all / 1.2, 0, 1) * (t_all < CUT)
drone = sum(np.sin(2 * np.pi * hz(m) * t_all + p) for m, p in [(38, 0), (39, 1.3), (45, .4), (50, 2.1)]) / 4
drone *= .35 * env * (1 + .25 * np.sin(2 * np.pi * .7 * t_all))
L += drone; R += drone * .95
trem = (np.sin(2 * np.pi * hz(74) * t_all) + np.sin(2 * np.pi * hz(75) * t_all)) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 14 * t_all)))
trem *= .05 * np.clip((t_all - 1.0) / 2.5, 0, 1) * (t_all < CUT); L += trem * .8; R += trem
def thump():
    t = tt(.35); f = 42 + 50 * np.exp(-t * 25); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
beat = .62
for k in range(int(CUT / beat) + 1):
    t0 = .2 + k * beat * (1 - .06 * k)
    if t0 < CUT - .15: put(thump(), t0, .7); put(thump(), t0 + .16, .45)
def tick():
    t = tt(.03); return np.diff(rng.standard_normal(len(t) + 1)) * np.exp(-t * 200) * .6
for k in range(int(CUT / .5)):
    put(tick(), .1 + k * .5, .5 if k % 2 else .35, .4 if k % 2 else -.4)
rd = 1.5; tr = tt(rd)
riser = np.convolve(rng.standard_normal(len(tr)), np.ones(10) / 10, "same") * (tr / rd) ** 2.5 * .8 \
        + np.sin(2 * np.pi * (180 + 1400 * (tr / rd) ** 2) * tr) * (tr / rd) ** 3 * .25
put(riser, CUT - rd, 1.0)
def ping():
    t = tt(.32); a = np.sin(2 * np.pi * 1320 * t) * np.exp(-t * 18)
    b = np.sin(2 * np.pi * 1760 * np.maximum(t - .09, 0)) * np.exp(-np.maximum(t - .09, 0) * 16) * (t > .09)
    return (a + .8 * b) * .5
for p in PINGS: put(ping(), p, .9)
st = np.stack([L, R], 1); st = np.tanh(st * 1.2); st /= np.abs(st).max() / .85
with wave.open(OUT, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())
print("ok")
