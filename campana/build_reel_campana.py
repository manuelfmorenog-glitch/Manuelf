#!/usr/bin/env python3
"""Reel de campaña "Hoy hay cuajada fresquita" – Baruj Shefa (1080x1920, ~22 s).

Uso: python3 build_reel_campana.py <fuentes> <musica.wav> <final.mp4>
"""
import math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONTS, MUSIC, FINAL = sys.argv[1:4]
HERE = os.path.dirname(os.path.abspath(__file__)); FOT = os.path.join(HERE, "fotos")
LOGO = os.path.join(HERE, "..", "reel", "inversion", "assets", "logo_hd.png")
W, H, FPS, B = 1080, 1920, 30, 60 / 116
F_PF = os.path.join(FONTS, "playfair-display-latin-700-normal.ttf")
F_HAND = os.path.join(FONTS, "caveat-latin-700-normal.ttf")
F_BLK = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
F_XB = "/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf"
CREAM, CHOC, TERRA, GOLD, YEL, RED, WHT, WA = (250, 241, 224), (62, 30, 14), (196, 86, 44), (214, 160, 62), (246, 196, 72), (170, 30, 38), (255, 255, 255), (37, 160, 90)

def clamp(x, a=0., b=1.): return max(a, min(b, x))
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return 3 * x * x - 2 * x ** 3
def back(x, s=2.0): x = clamp(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def pulse(t): return math.exp(-((t / B) % 1) * 8)
_im = {}
def img(k):
    if k not in _im:
        im = Image.open(os.path.join(FOT, k + ".jpg")).convert("RGB")
        a = np.asarray(im).astype(np.float32); a = (a - 128) * 1.04 + 130 + np.array([4, 2, -3])
        _im[k] = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return _im[k]
def view(k, z, cx, cy):
    im = img(k); iw, ih = im.size; s = max(W / iw, H / ih) * z; vw, vh = W / s, H / s
    l = clamp(cx * iw - vw / 2, 0, iw - vw); t = clamp(cy * ih - vh / 2, 0, ih - vh)
    return im.resize((W, H), Image.BILINEAR, box=(l, t, l + vw, t + vh)).convert("RGBA")
yb = np.arange(H)[:, None].astype(float)
def grad(top, bot):
    a = np.maximum(np.clip((yb - (H - bot)) / bot, 0, 1) ** 1.1 * 225, np.clip(1 - yb / top, 0, 1) ** 1.1 * 200)
    g = np.zeros((H, W, 4), np.uint8); g[..., :3] = (30, 14, 4); g[..., 3] = np.repeat(a, W, 1).astype(np.uint8); return Image.fromarray(g)
G = grad(560, 860)
_c = {}
def txt(s, f, size, fill, maxw=980, sh=True):
    k = (s, f, size, fill)
    if k in _c: return _c[k]
    fo = ImageFont.truetype(f, size); tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1))); rows, cur = [], ""
    for w_ in s.split():
        t2 = (cur + " " + w_).strip()
        if tmp.textlength(t2, font=fo) <= maxw: cur = t2
        else: rows.append(cur); cur = w_
    rows.append(cur); a, d_ = fo.getmetrics(); L = int((a + d_) * 1.05); ws = [tmp.textlength(r, font=fo) for r in rows]
    im = Image.new("RGBA", (int(max(ws)) + 40, L * len(rows) + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, r in enumerate(rows): d.text((20 + (max(ws) - ws[i]) / 2, 20 + i * L), r, font=fo, fill=fill)
    if sh:
        s_ = Image.new("RGBA", im.size, (0, 0, 0, 0)); k2 = Image.new("RGBA", im.size, (10, 4, 0, 255)); k2.putalpha(im.getchannel("A"))
        s_.alpha_composite(k2, (3, 6)); s_ = s_.filter(ImageFilter.GaussianBlur(8)); s_ = Image.alpha_composite(s_, s_); s_.alpha_composite(im); im = s_
    _c[k] = im; return im
def pill(s, size, bg, fg, outline=None):
    t = txt(s, F_BLK, size, fg, sh=False); w, h = t.width + 30, t.height - 6
    im = Image.new("RGBA", (w + 10, h + 14), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((5, 10, w + 5, h + 10), h // 2, fill=(0, 0, 0, 90)); d.rounded_rectangle((0, 0, w, h), h // 2, fill=bg, outline=outline, width=4 if outline else 0)
    im.alpha_composite(t, (15, -3)); return im
def put(cv, im, cx, cy, sc=1., al=1., rot=0.):
    if sc < .02 or al < .02: return
    if abs(sc - 1) > 1e-3: im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BILINEAR)
    if rot: im = im.rotate(rot, Image.BICUBIC, expand=True)
    if al < 1: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * al)))
    cv.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def pop(cv, im, t, t0, cx, cy, rot=0.):
    if t >= t0: put(cv, im, cx, cy, back((t - t0) / .3), eo((t - t0) / .12), rot)
def tag(scale=1.):
    w, h = int(520 * scale), int(250 * scale); t = Image.new("RGBA", (w + 30, h + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    d.rounded_rectangle((12, 18, w + 12, h + 18), 36, fill=(0, 0, 0, 90)); d.rounded_rectangle((0, 0, w, h), 36, fill=YEL, outline=CHOC, width=5)
    f = ImageFont.truetype(F_BLK, int(64 * scale))
    for i, s in enumerate(["HOY HAY", "CUAJADA", "FRESQUITA"]): d.text((w / 2 - d.textlength(s, font=f) / 2, (14 + i * 74) * scale), s, font=f, fill=CHOC)
    return t
TAG = tag()
lg = Image.open(LOGO).convert("RGBA").resize((300, 300), Image.LANCZOS); mk = Image.new("L", (300, 300), 0); ImageDraw.Draw(mk).ellipse((2, 2, 297, 297), fill=255); lg.putalpha(mk)
LOGO_L = Image.new("RGBA", (320, 320), (0, 0, 0, 0)); ImageDraw.Draw(LOGO_L).ellipse((0, 0, 319, 319), fill=GOLD); LOGO_L.alpha_composite(lg, (10, 10))

def shot(k, t, dur, z0, z1, cx, cy):
    cv = view(k, (z0 + (z1 - z0) * eio(t / dur)) * (1 + .03 * pulse(t)), cx, cy); cv.alpha_composite(G); return cv
def s1(t):
    cv = shot("abuela_nieta_carrito", t, 3.1, 1.2, 1.05, .5, .42)
    pop(cv, TAG, t, .2, 540, 1080, -6)
    pop(cv, txt("¿Ya la probaste?", F_HAND, 110, CREAM), t, 1.6, 540, 1450)
    return cv
def s2(t):
    cv = shot("manos_1", t, 2.6, 1.15, 1.02, .5, .5)
    pop(cv, txt("Receta de la abuela", F_HAND, 120, YEL), t, .1, 540, 1420)
    pop(cv, txt("más de 60 años de tradición", F_PF, 56, WHT), t, .7, 540, 1560)
    return cv
def s3(t):
    cv = shot("empujando_carrito", t, 2.6, 1.0, 1.1, .5, .45)
    pop(cv, txt("Abuela y nieta", F_PF, 84, WHT), t, .1, 540, 1400)
    pop(cv, txt("en las calles de Bogotá", F_HAND, 96, YEL), t, .5, 540, 1530)
    return cv
BURST = [("personal_cerca", "DORADITA"), ("familiar_etiqueta", "SUAVE"), ("tortas_vitrina", "CASERA"), ("tortas_carrito", "RECIÉN HECHA"),
         ("familiar_y_personal", "PERSONAL"), ("personales_115g", "O FAMILIAR")]
def s4(t):
    i = min(int(t / (2 * B)), 5); lt = t - i * 2 * B; k, w = BURST[i]
    cv = shot(k, lt, 2 * B, 1.25, 1.12, .5, .5)
    if lt < .08: cv = Image.blend(cv, Image.new("RGBA", (W, H), WHT), .6)
    put(cv, pill(w, 96, TERRA if i % 2 == 0 else YEL, WHT if i % 2 == 0 else CHOC, CHOC), 540, 1450, back(lt / .25), 1, [-4, 3, -3, 4, -3, 3][i])
    return cv
def s5(t):
    k = "nieta_combo" if t < 2.2 else "combo_mano"
    cv = shot(k, t if t < 2.2 else t - 2.2, 2.2, 1.12, 1.02, .5, .45)
    put(cv, pill("EDICIÓN NAVIDAD", 46, RED, WHT, GOLD), 540, 300, back(t / .3), 1)
    pop(cv, txt("Combo Novena", F_HAND, 150, CREAM), t, .3, 540, 1360)
    pop(cv, pill("$12.900", 104, YEL, CHOC, CHOC), t, 1.0, 540, 1560, -2)
    return cv
def s6(t):
    cv = view("tortas_carrito", 1.2, .5, .5).filter(ImageFilter.GaussianBlur(6)); cv.alpha_composite(Image.new("RGBA", (W, H), (40, 18, 6, 165)))
    put(cv, LOGO_L, 540, 470, back(t / .4))
    pop(cv, txt("Hoy hay cuajada fresquita", F_PF, 76, WHT), t, .4, 540, 790)
    pop(cv, txt("y te la llevamos", F_HAND, 100, YEL), t, .8, 540, 910)
    if t > 1.3: put(cv, pill("Pide por WhatsApp", 64, WA, WHT), 540, 1180, back((t - 1.3) / .3) * (1 + .04 * pulse(t)))
    pop(cv, txt("319 653 6874", F_BLK, 92, WHT), t, 1.8, 540, 1340)
    pop(cv, txt("barujshefa.com · @barujshefa", F_XB, 40, CREAM), t, 2.3, 540, 1460)
    return cv

SCENES = [(s1, 6 * B), (s2, 5 * B), (s3, 5 * B), (s4, 12 * B), (s5, 8.5 * B), (s6, 9.5 * B)]
starts, acc = [], 0.
for _, d in SCENES: starts.append(acc); acc += d
DUR = acc
def whip(prev, cur, k):
    e = eio(k); o = Image.new("RGB", (W, H)); o.paste(prev, (int(-e * W), 0)); o.paste(cur, (int(W - e * W), 0))
    return o.filter(ImageFilter.BoxBlur(int(22 * (1 - abs(2 * k - 1)))))
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-i", MUSIC, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p",
                       "-c:a", "aac", "-b:a", "160k", "-af", "loudnorm=I=-14:TP=-1.5", "-shortest", "-movflags", "+faststart", FINAL], stdin=subprocess.PIPE)
prev, cur, last = None, 0, None
for fi in range(int(DUR * FPS)):
    t = fi / FPS; si = max(i for i, s in enumerate(starts) if s <= t + 1e-6)
    if si != cur: prev, cur = last, si
    lt = t - starts[si]; fr = SCENES[si][0](lt).convert("RGB"); last = fr; out = fr
    if lt < .22 and prev is not None: out = whip(prev, fr, lt / .22)
    ff.stdin.write(out.tobytes())
ff.stdin.close(); ff.wait(); print(f"DUR={DUR:.2f}")
