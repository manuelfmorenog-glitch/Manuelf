#!/usr/bin/env python3
"""Reel de AGRADECIMIENTO de fin de año – Baruj Shefa (1080x1920, ~36 s).

Estilo humano: solo tomas reales a pantalla completa, fundidos lentos, grano de película,
texto manuscrito que aparece palabra por palabra y tarjeta escrita a mano al final.

Uso: python3 build_gracias.py <medios> <fuentes> <musica.wav> <final.mp4> <carpeta_fotogramas>
"""
import math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

MEDIA, FONTS, MUSIC, FINAL, SNAP = sys.argv[1:6]
os.makedirs(SNAP, exist_ok=True)
W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__)); INV = os.path.join(HERE, "inversion", "assets")
def m(p): return next(os.path.join(MEDIA, f) for f in os.listdir(MEDIA) if f.startswith(p))
P = dict(duo=m("a4fe69f9"), llenando=m("3ed9ad98"), spoon=m("e6bf323c"), combo=os.path.join(HERE, "navidad", "assets", "combo_novena.jpg"),
         carrito=os.path.join(INV, "carrito_vendedores.jpg"), horno=os.path.join(INV, "horno_dorado.jpg"))
LOGO = os.path.join(INV, "logo_hd.png")
F_HAND = os.path.join(FONTS, "caveat-latin-700-normal.ttf")
F_HAND2 = os.path.join(FONTS, "caveat-latin-500-normal.ttf")
CREAM, INK, WHT = (250, 243, 230), (70, 40, 22), (255, 255, 255)

def clamp(x, a=0., b=1.): return max(a, min(b, x))
def eio(x): x = clamp(x); return 3 * x * x - 2 * x ** 3
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3

def film(im):
    """Color cálido y suave, como foto de celular con buena luz."""
    a = np.asarray(im).astype(np.float32)
    a = a * .96 + 8 + np.array([7, 3, -5]); l = a.mean(2, keepdims=True); a = l + (a - l) * 1.02
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
IM = {k: film(ImageOps.exif_transpose(Image.open(p)).convert("RGB")) for k, p in P.items()}
def view(img, z, cx, cy, w=W, h=H):
    iw, ih = img.size; s = max(w / iw, h / ih) * z; vw, vh = w / s, h / s
    l = clamp(cx * iw - vw / 2, 0, iw - vw); t = clamp(cy * ih - vh / 2, 0, ih - vh)
    return img.resize((int(w), int(h)), Image.BILINEAR, box=(l, t, l + vw, t + vh))
class Vid:
    def __init__(self, path, ss, sp, pre=""): self.a = (path, ss, sp, pre); self.p = None; self.last = None
    def frame(self):
        path, ss, sp, pre = self.a
        if not self.p:
            vf = (pre + "," if pre else "") + f"setpts=PTS/{sp},fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
            self.p = subprocess.Popen(["ffmpeg", "-v", "error"] + (["-noautorotate"] if "transpose" in pre else []) + ["-ss", str(ss), "-i", path, "-vf", vf,
                                       "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        buf = self.p.stdout.read(W * H * 3)
        if len(buf) == W * H * 3: self.last = film(Image.frombuffer("RGB", (W, H), buf))
        return self.last
V = dict(abu=Vid(m("0ad72cb5"), 0, .5, "transpose=2"), horno=Vid(m("501b5a86"), .3, .4),
         empaque=Vid(m("8e192c8f"), 17.0, .7), entrega=Vid(m("bfe42352"), 4.0, 1.0, "crop=1035:1030:30:270"),
         carrito=Vid(m("8d34adfa"), 0, .5))

# grano y viñeta (estáticos, se desplazan para que el grano "viva")
rng = np.random.default_rng(1)
GRAIN = Image.fromarray(np.clip(128 + rng.normal(0, 14, (H + 64, W + 64)), 0, 255).astype(np.uint8))
yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / (W * .75)) ** 2 + ((yy - H / 2) / (H * .75)) ** 2)
VIG = np.zeros((H, W, 4), np.uint8); VIG[..., :3] = (20, 10, 4); VIG[..., 3] = (np.clip((r - .6) * 1.4, 0, 1) * 150).astype(np.uint8)
VIG = Image.fromarray(VIG)
yb = np.arange(H)[:, None].astype(float)
SHADE = np.zeros((H, W, 4), np.uint8); SHADE[..., :3] = (18, 8, 2)
SHADE[..., 3] = np.repeat(np.clip((yb - 1000) / 920, 0, 1) ** 1.3 * 190, W, 1).astype(np.uint8); SHADE = Image.fromarray(SHADE)
def finish(cv, t):
    cv = cv.convert("RGB"); ox, oy = int(t * 97) % 64, int(t * 53) % 64
    g = GRAIN.crop((ox, oy, ox + W, oy + H))
    a = np.asarray(cv).astype(np.int16) + (np.asarray(g).astype(np.int16)[..., None] - 128) // 6
    cv = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA"); cv.alpha_composite(VIG); return cv

def hand_line(cv, text, t, t0, y, size=88, color=WHT, wps=3.2):
    """Texto manuscrito que aparece palabra por palabra, centrado y con sombra suave."""
    if t < t0: return
    f = ImageFont.truetype(F_HAND, size); words = text.split(); d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    rows, cur = [], ""
    for w_ in words:
        t2 = (cur + " " + w_).strip()
        if d0.textlength(t2, font=f) <= 940: cur = t2
        else: rows.append(cur); cur = w_
    rows.append(cur)
    lay = Image.new("RGBA", (W, int(size * 1.15 * len(rows)) + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    sh = Image.new("RGBA", lay.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    shown = (t - t0) * wps; k = 0
    for i, row in enumerate(rows):
        x = (W - d0.textlength(row, font=f)) / 2; yy_ = 20 + i * size * 1.15
        for w_ in row.split():
            a = clamp(shown - k); k += 1
            if a > 0:
                sd.text((x + 3, yy_ + 5), w_, font=f, fill=(0, 0, 0, int(170 * a)))
                d.text((x, yy_), w_, font=f, fill=color + (int(255 * a),))
            x += d0.textlength(w_ + " ", font=f)
    cv.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)), (0, int(y))); cv.alpha_composite(lay, (0, int(y)))

def shot(src, t, dur, z0, z1, cx=.5, cy=.5):
    base = V[src].frame() if src in V else IM[src]
    return view(base, z0 + (z1 - z0) * eio(t / dur), cx, cy).convert("RGBA")

# (inicio, duración, toma, z0, z1, cx, cy)
SHOTS = [(0.0, 5.0, "abu", 1.0, 1.06, .5, .5), (5.0, 2.4, "llenando", 1.12, 1.04, .55, .4), (7.4, 2.4, "horno", 1.0, 1.06, .5, .5),
         (9.8, 2.2, "empaque", 1.0, 1.05, .5, .5), (12.0, 4.8, "entrega", 1.05, 1.0, .5, .5), (16.8, 2.6, "spoon", 1.12, 1.02, .5, .45),
         (19.4, 2.8, "combo", 1.18, 1.05, .45, .5), (22.2, 4.6, "carrito", 1.0, 1.05, .5, .5), (26.8, 3.4, "duo", 1.1, 1.02, .5, .35)]
TEXTS = [(.6, 4.6, "Antes de que termine el año…", 1150), (2.0, 4.6, "queremos decirte algo.", 1300),
         (5.4, 9.6, "Esta temporada horneamos más que nunca…", 1240), (8.0, 11.8, "y sí, a veces te tocó esperar un poquito.", 1240),
         (12.4, 16.6, "Gracias por tu paciencia en cada entrega.", 1300),
         (17.2, 22.0, "Gracias por escoger el verdadero sabor", 1080), (18.6, 22.0, "para tus novenas, celebraciones y eventos.", 1330),
         (22.6, 26.6, "Detrás de cada torta hay una familia que te agradece.", 1260),
         (27.2, 30.1, "Gracias por ser parte de nuestra historia.", 1240)]
def card(t):
    """Tarjeta escrita a mano sobre papel crema."""
    cv = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    paper = np.clip(np.array(CREAM, np.float32)[None, None, :] + np.random.default_rng(7).normal(0, 4, (1300, 900, 1)), 0, 255).astype(np.uint8)
    p = Image.fromarray(paper).convert("RGBA"); d = ImageDraw.Draw(p)
    for y in range(330, 1180, 78): d.line((70, y, 830, y), fill=(225, 210, 186), width=2)
    sh = Image.new("RGBA", (980, 1380), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((40, 50, 940, 1350), fill=(0, 0, 0, 120))
    cv.alpha_composite(sh.filter(ImageFilter.GaussianBlur(22)), (50, 230)); cv.alpha_composite(p.rotate(-1.5, Image.BICUBIC, expand=False), (90, 260))
    f1, f2, f3 = ImageFont.truetype(F_HAND, 92), ImageFont.truetype(F_HAND2, 64), ImageFont.truetype(F_HAND, 70)
    lines = [(0.2, "¡Gracias!", f1, (150, 40, 34), 380), (.7, "Por cada pedido, cada espera", f2, INK, 540),
             (1.1, "y cada sonrisa en sus mesas.", f2, INK, 618), (1.6, "¡Feliz Navidad", f3, (40, 100, 60), 760),
             (2.0, "y un próspero 2027!", f3, (40, 100, 60), 840), (2.5, "Con cariño,", f2, INK, 990),
             (2.8, "la abuela, su nieta", f2, INK, 1068), (3.1, "y todo el equipo Baruj Shefa", f2, INK, 1146)]
    d = ImageDraw.Draw(cv)
    for t0, s, f, col, y in lines:
        if t < t0: continue
        a = eo((t - t0) / .7); tw = d.textlength(s, font=f); x = (W - tw) / 2
        n = max(1, int(len(s) * clamp((t - t0) / .6)))  # se "escribe" letra a letra
        d.text((x, y), s[:n], font=f, fill=col + (int(255 * a),))
    if t > 3.7:
        lg = Image.open(LOGO).convert("RGBA").resize((210, 210), Image.LANCZOS)
        mk = Image.new("L", (210, 210), 0); ImageDraw.Draw(mk).ellipse((2, 2, 207, 207), fill=255); lg.putalpha(mk)
        lg.putalpha(lg.getchannel("A").point(lambda v: int(v * eo((t - 3.7) / .8)))); cv.alpha_composite(lg, (W // 2 - 105, 1270))
    return cv

DUR = 36.0
def frame_at(t):
    if t < 30.2:
        i = max(j for j, s in enumerate(SHOTS) if s[0] <= t); a0, du, k, z0, z1, cx, cy = SHOTS[i]
        cv = shot(k, t - a0, du + .8, z0, z1, cx, cy)
        if k in ("entrega",):  # video cuadrado: fondo desenfocado de la misma toma
            fr = V["entrega"].last if V["entrega"].last is not None else IM["carrito"]
            bg = fr.resize((W, H)).filter(ImageFilter.GaussianBlur(30)).convert("RGBA"); bg.alpha_composite(Image.new("RGBA", (W, H), (30, 16, 8, 90)))
            sq = fr.resize((W, int(fr.height * W / fr.width))).convert("RGBA"); bg.alpha_composite(sq, (0, (H - sq.height) // 2 - 80)); cv = bg
        nxt = i + 1
        if nxt < len(SHOTS) and t > SHOTS[nxt][0] - .7:  # fundido lento al siguiente
            b0, bd, bk, bz0, bz1, bcx, bcy = SHOTS[nxt]
            nb = view(V[bk].frame() if bk in V else IM[bk], bz0, bcx, bcy).convert("RGBA")
            cv = Image.blend(cv, nb, eio((t - (SHOTS[nxt][0] - .7)) / .7))
        cv.alpha_composite(SHADE)
        for a, b, s, y in TEXTS:
            if a <= t <= b + .5:
                lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); hand_line(lay, s, t, a, y)
                if t > b: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * (1 - (t - b) / .5))))
                cv.alpha_composite(lay)
    else:
        lt = t - 30.2
        cv = view(IM["duo"], 1.02 + .02 * lt / 6, .5, .35).filter(ImageFilter.GaussianBlur(8 * eio(lt / 1.2))).convert("RGBA")
        cv.alpha_composite(Image.new("RGBA", (W, H), (30, 16, 8, int(110 * eio(lt / 1.2)))))
        if lt > .3:
            c = card(lt - .3); k = eio((lt - .3) / .9)
            c = c.resize((W, H)); c.putalpha(c.getchannel("A").point(lambda v: int(v * k))); cv.alpha_composite(c, (0, int((1 - k) * 60)))
    return finish(cv, t)

ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                       "-i", "-", "-i", MUSIC, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "18", "-preset", "medium",
                       "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-af", "loudnorm=I=-14:TP=-1.5",
                       "-shortest", "-movflags", "+faststart", FINAL], stdin=subprocess.PIPE)
N = int(DUR * FPS)
for fi in range(N):
    t = fi / FPS; fr = frame_at(t)
    if fi < 15: fr = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), fr, fi / 15)
    if fi > N - 20: fr = Image.blend(fr, Image.new("RGBA", (W, H), (0, 0, 0, 255)), (fi - (N - 20)) / 20)
    if abs(t - 4) < .02 or abs(t - 14) < .02 or abs(t - 20) < .02 or abs(t - 35) < .02: fr.save(os.path.join(SNAP, f"t{int(t)}.png"))
    ff.stdin.write(fr.convert("RGB").tobytes())
ff.stdin.close(); ff.wait()
print(f"DUR={DUR}")
