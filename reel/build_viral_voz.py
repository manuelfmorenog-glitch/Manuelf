#!/usr/bin/env python3
"""Reel VIRAL "Lo que pasa cuando pides una torta de cuajada" – Baruj Shefa (1080x1920, ~20 s).

Formato de tendencia: gancho POV, pasos 1→5 del horno a tu puerta, cortes al beat (128 BPM),
zoom-punch, destellos, subtítulos estilo TikTok, primera cucharada y CTA en bucle.

Versión con voz en off: escenas alineadas a las frases de la voz (sin recorte) y música andina.

Uso: python3 build_viral_voz.py <medios> <fuentes> <musica.wav> <final.mp4> <carpeta_fotogramas> <voz>
"""
import math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

MEDIA, FONTS, MUSIC, FINAL, SNAP, VOICE = sys.argv[1:7]
VOICE_TRIM = 0.0
os.makedirs(SNAP, exist_ok=True)
W, H, FPS = 1080, 1920, 30
B = 60 / 138  # pulso de la música andina (3/4)
HERE = os.path.dirname(os.path.abspath(__file__)); INV = os.path.join(HERE, "inversion", "assets")
def m(p): return next(os.path.join(MEDIA, f) for f in os.listdir(MEDIA) if f.startswith(p))
P = dict(spoon=m("e6bf323c"), tortas=m("483610ce"), horno=os.path.join(INV, "horno_dorado.jpg"),
         torta=os.path.join(INV, "torta_premium.jpg"), almo=os.path.join(INV, "almo_premium.jpg"),
         carrito=os.path.join(INV, "carrito_vendedores.jpg"), combo=os.path.join(HERE, "navidad", "assets", "combo_novena.jpg"))
OVEN_V, CLIP, DELIV, ABU = m("501b5a86"), m("8e192c8f"), m("bfe42352"), m("0ad72cb5")
LOGO = os.path.join(INV, "logo_hd.png")
F_FUN = os.path.join(FONTS, "luckiest-guy-latin-400-normal.ttf")
F_BLK = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
F_XB = "/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf"
WHT, BLK, YEL, TERRA, GOLD, GREEN = (255, 255, 255), (12, 8, 6), (255, 214, 64), (206, 84, 38), (232, 182, 82), (37, 211, 102)

def clamp(x, a=0., b=1.): return max(a, min(b, x))
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return 3 * x * x - 2 * x ** 3
def back(x, s=2.2): x = clamp(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def pulse(t): return math.exp(-((t / B) % 1) * 8)

def pop(im, sat=1.28):
    a = np.asarray(im).astype(np.float32)
    a = (a - 128) * 1.12 + 128 + np.array([8, 3, -6]); l = a.mean(2, keepdims=True); a = l + (a - l) * sat
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
IM = {k: pop(ImageOps.exif_transpose(Image.open(p)).convert("RGB")) for k, p in P.items()}
def view(img, z, cx, cy, w=W, h=H):
    iw, ih = img.size; s = max(w / iw, h / ih) * z; vw, vh = w / s, h / s
    l = clamp(cx * iw - vw / 2, 0, iw - vw); t = clamp(cy * ih - vh / 2, 0, ih - vh)
    return img.resize((int(w), int(h)), Image.BILINEAR, box=(l, t, l + vw, t + vh))

class Vid:
    def __init__(self, path, ss, sp, pre="", w=W, h=H):
        self.a = (path, ss, sp, pre, w, h); self.p = None; self.last = None
    def frame(self):
        path, ss, sp, pre, w, h = self.a
        if not self.p:
            vf = (pre + "," if pre else "") + f"setpts=PTS/{sp},fps={FPS},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}"
            self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-noautorotate", "-ss", str(ss), "-i", path, "-vf", vf,
                                       "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        buf = self.p.stdout.read(w * h * 3)
        if len(buf) == w * h * 3: self.last = pop(Image.frombuffer("RGB", (w, h), buf))
        return self.last
V = dict(oven=Vid(OVEN_V, .3, .45), pack=Vid(CLIP, 17.0, .8), abu=Vid(ABU, 0, .75, "transpose=2"),
         deliv=Vid(DELIV, 5.0, 1.0, "crop=1035:1030:30:270", 1080, 1075))

_c = {}
def cap(text, size=96, fill=WHT, stroke=12, font=F_FUN, maxw=960):
    """Subtítulo estilo TikTok: blanco con contorno negro grueso."""
    k = (text, size, fill, stroke, font, maxw)
    if k in _c: return _c[k]
    f = ImageFont.truetype(font, size); tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    rows, cur = [], ""
    for para in text.split("\n"):
        cur = ""
        for w_ in para.split():
            t2 = (cur + " " + w_).strip()
            if tmp.textlength(t2, font=f) + 2 * stroke <= maxw: cur = t2
            else: rows.append(cur); cur = w_
        rows.append(cur)
    a, d_ = f.getmetrics(); L = int((a + d_) * 1.02); ws = [tmp.textlength(r, font=f) for r in rows]; pad = stroke + 10
    img = Image.new("RGBA", (int(max(ws)) + 2 * pad, L * len(rows) + 2 * pad), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    for i, r in enumerate(rows):
        d.text((pad + (max(ws) - ws[i]) / 2, pad + i * L), r, font=f, fill=fill, stroke_width=stroke, stroke_fill=BLK)
    _c[k] = img; return img
def chip(text, bg, fg=WHT, size=46):
    t = cap(text, size, fg, 0, F_BLK); w, h = t.width + 50, t.height + 16
    c = Image.new("RGBA", (w + 8, h + 12), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle((6, 10, w + 6, h + 10), h // 2, fill=(0, 0, 0, 120)); d.rounded_rectangle((0, 0, w, h), h // 2, fill=bg)
    c.alpha_composite(t, (25, 8)); return c

def put(cv, img, cx, cy, sc=1., al=1., rot=0.):
    if sc < .02 or al < .02: return
    if abs(sc - 1) > 1e-3: img = img.resize((max(1, int(img.width * sc)), max(1, int(img.height * sc))), Image.BILINEAR)
    if rot: img = img.rotate(rot, Image.BICUBIC, expand=True)
    if al < 1: img = img.copy(); img.putalpha(img.getchannel("A").point(lambda v: int(v * al)))
    cv.alpha_composite(img, (int(cx - img.width / 2), int(cy - img.height / 2)))
def popin(cv, img, t, t0, cx, cy, rot=0.):
    if t >= t0: put(cv, img, cx, cy, back((t - t0) / .28), 1, rot)

def round_logo(size, ring=GOLD, rw=6):
    lg = Image.open(LOGO).convert("RGBA").resize((size - 2 * rw, size - 2 * rw), Image.LANCZOS)
    mk = Image.new("L", lg.size, 0); ImageDraw.Draw(mk).ellipse((2, 2, lg.width - 2, lg.height - 2), fill=255)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0)); ImageDraw.Draw(out).ellipse((0, 0, size - 1, size - 1), fill=ring)
    out.paste(lg, (rw, rw), mk); return out
LOGO_S, LOGO_L = round_logo(130), round_logo(300)

def shot(src, t, dur, z0, z1, cx=.5, cy=.5):
    base = V[src].frame() if src in V else IM[src]
    return view(base, (z0 + (z1 - z0) * eio(t / dur)) * (1 + .045 * pulse(t)), cx, cy).convert("RGBA")

def progress(cv, step, t):
    """Indicador de pasos tipo historia (5 barras arriba)."""
    d = ImageDraw.Draw(cv)
    for i in range(5):
        x0 = 60 + i * 196; d.rounded_rectangle((x0, 70, x0 + 180, 80), 5, fill=(255, 255, 255, 90))
        k = 1 if i < step else (clamp(t / STEP_DUR[step]) if i == step else 0)
        if k > 0: d.rounded_rectangle((x0, 70, x0 + 180 * k, 80), 5, fill=WHT)

# ---------- escenas ----------
def s_hook(t):  # 6 beats
    cv = shot("spoon", t, 6 * B, 1.45, 1.15, .5, .45)
    popin(cv, chip("POV:", BLK, YEL, 54), t, .1, 540, 520, -3)
    popin(cv, cap("LO QUE PASA\nCUANDO PIDES", 100), t, B * 1, 540, 720)
    popin(cv, cap("UNA TORTA\nDE CUAJADA", 130, YEL), t, B * 2.2, 540, 1000, -2)
    if t > B * 3.6:
        a = cap("↓", 160); put(cv, a, 540, 1290 + 25 * math.sin(t * 9), 1, 1)
    return cv

STEPS = [("SALE DEL HORNO", [("oven", 1.1, 1.0, .5, .5), ("horno", 1.25, 1.1, .5, .6)]),
         ("DORADITA POR FUERA, SUAVE POR DENTRO", [("torta", 1.35, 1.15, .45, .4), ("tortas", 1.3, 1.1, .5, .5)]),
         ("LA EMPACAMOS CON AMOR", [("pack", 1.05, 1.15, .5, .5), ("almo", 1.25, 1.1, .5, .45)]),
         ("SALE EN CARRITO…", [("abu", 1.0, 1.08, .5, .5), ("carrito", 1.15, 1.05, .5, .45)]),
         ("…Y LLEGA A TU PUERTA", [("deliv", 1.0, 1.0, .5, .5)])]
STEP_DUR = [2.4, 3.7, 1.8, 1.9, 2.3]
def make_step(i):
    label, cuts = STEPS[i]; dur = STEP_DUR[i]
    def f(t):
        if cuts[0][0] == "deliv":
            cv = view(IM["carrito"], 1.3, .5, .5).filter(ImageFilter.GaussianBlur(25)).convert("RGBA")
            cv.alpha_composite(Image.new("RGBA", (W, H), (20, 10, 4, 120)))
            fr = V["deliv"].frame().convert("RGBA"); z = 1 + .03 * pulse(t)
            put(cv, fr, 540, 1000, z, 1)
            d = ImageDraw.Draw(cv); d.rectangle((0, 1000 - 540 * z - 6, W, 1000 - 540 * z), fill=YEL)
        else:
            j = min(int(t / (dur / len(cuts))), len(cuts) - 1); lt = t - j * dur / len(cuts)
            src, z0, z1, cx, cy = cuts[j]; cv = shot(src, lt, dur / len(cuts), z0, z1, cx, cy)
            if lt < .1: cv = Image.blend(cv, Image.new("RGBA", (W, H), WHT), .7 * (1 - lt / .1))
        progress(cv, i, t)
        popin(cv, chip(f"PASO {i + 1}", TERRA, WHT, 44), t, .05, 540, 230, [-3, 3, -3, 3, -2][i])
        popin(cv, cap(label, 92 if len(label) < 22 else 80), t, .15, 540, 1560 if i != 4 else 1720)
        put(cv, LOGO_S, 950, 230, 1, 1, 8)
        return cv
    return f, dur

def s_bite(t):  # 5 beats
    cv = shot("spoon", t, 3.8, 1.0, 1.35, .45, .38)
    popin(cv, cap("Y CON LA PRIMERA", 92), t, .1, 540, 420)
    popin(cv, cap("CUCHARADA…", 120, YEL), t, B * 1, 540, 560, -2)
    popin(cv, cap("NO HAY VUELTA ATRÁS", 96), t, 2.15, 540, 1560, 2)
    return cv

GRID = [("torta", .45, .45), ("almo", .5, .45), ("combo", .45, .5), ("spoon", .5, .4)]
def s_cta(t):  # 10 beats
    cv = Image.new("RGBA", (W, H), (30, 14, 6))
    for i, (k, cx, cy) in enumerate(GRID):  # mosaico 2x2 que entra al beat
        t0 = i * B * .5
        if t < t0: continue
        x, y = (i % 2) * 540, (i // 2) * 700 + 120
        tile = view(IM[k], 1.1 + .04 * pulse(t), cx, cy, 540, 700).convert("RGBA")
        kk = eo((t - t0) / .25); cv.alpha_composite(tile.crop((0, 0, 540, int(700 * kk))), (x, y))
    d = ImageDraw.Draw(cv); d.rectangle((0, 1520, W, H), fill=(30, 14, 6))
    put(cv, LOGO_L, 540, 820, back((t - B * 2) / .35) if t > B * 2 else 0)
    if t > B * 3:
        k = back((t - B * 3) / .3); pul = 1 + .05 * pulse(t)
        btn = Image.new("RGBA", (920, 200), (0, 0, 0, 0)); bd = ImageDraw.Draw(btn)
        bd.rounded_rectangle((6, 14, 919, 199), 100, fill=(0, 0, 0, 140)); bd.rounded_rectangle((0, 0, 912, 186), 95, fill=YEL)
        v = cap("¡PÍDELA YA!", 110, BLK, 0); btn.alpha_composite(v, ((912 - v.width) // 2, (186 - v.height) // 2 + 4))
        put(cv, btn, 540, 1240, k * pul, 1, -2)
    if t > B * 4.5:
        wa = chip("WhatsApp 319 653 6874", GREEN, WHT, 58); put(cv, wa, 540, 1620, back((t - B * 4.5) / .3))
    popin(cv, cap("o con tu vendedor de confianza", 46, WHT, 6, F_XB), t, B * 5.5, 540, 1745)
    popin(cv, cap("barujshefa.com", 46, YEL, 6, F_XB), t, B * 6.5, 540, 1830)
    return cv

SCENES = [(s_hook, 4.0)] + [make_step(i) for i in range(5)] + [(s_bite, 3.8), (s_cta, 7.6)]
starts, acc = [], 0.
for _, d in SCENES: starts.append(acc); acc += d
DUR = acc

def zoom_blur(prev, cur, k):
    if k < .5:
        z = 1 + .4 * (k / .5) ** 2; im = prev
    else:
        z = 1.4 - .4 * eo((k - .5) / .5); im = cur
    im = im.resize((int(W * z), int(H * z)), Image.BILINEAR)
    im = im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width - W) // 2 + W, (im.height - H) // 2 + H))
    return im.filter(ImageFilter.GaussianBlur(16 * (1 - abs(2 * k - 1))))

MIX = os.path.join(SNAP, "mezcla.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", MUSIC, "-ss", str(VOICE_TRIM), "-i", VOICE, "-filter_complex",
                f"[1:a]aresample=44100,aformat=channel_layouts=stereo,highpass=f=70,loudnorm=I=-15,apad=whole_dur={DUR}[v];"
                "[v]asplit[v1][v2];[0:a]volume=0.85[mu];[mu][v1]sidechaincompress=threshold=0.03:ratio=7:attack=15:release=350[duck];"
                f"[duck][v2]amix=inputs=2:duration=first:weights=1 1.7:normalize=0,atrim=0:{DUR},alimiter=limit=0.95[a]",
                "-map", "[a]", MIX], check=True)
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                       "-r", str(FPS), "-i", "-", "-i", MIX, "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                       "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                       "-shortest", "-movflags", "+faststart", FINAL], stdin=subprocess.PIPE)
prev, cur, last = None, 0, None
N = int(DUR * FPS)
for fi in range(N):
    t = fi / FPS
    si = max(i for i, s in enumerate(starts) if s <= t + 1e-6)
    if si != cur: last.save(os.path.join(SNAP, f"escena_{cur + 1}.png")); prev, cur = last, si
    lt = t - starts[si]; fr = SCENES[si][0](lt).convert("RGB"); last = fr; out = fr
    if lt < .22 and prev is not None: out = zoom_blur(prev, fr, lt / .22)
    ff.stdin.write(out.tobytes())
last.save(os.path.join(SNAP, f"escena_{cur + 1}.png"))
ff.stdin.close(); ff.wait()
print(f"DUR={DUR:.2f}")
