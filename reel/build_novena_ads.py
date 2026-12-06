#!/usr/bin/env python3
"""Meta Ads – "¿Este año te tocó organizar la novena?" – Combo Novena Baruj Shefa (1080x1920, 29,5 s).

Gancho UGC con chat de grupo de la oficina, solución con material real de la marca,
deseo gastronómico (combo real con etiquetas), pedidos al por mayor y cierre con precio + CTA.
Subtítulos sincronizados al guion (reel/novena_ads/GUION_VOZ_EN_OFF_NOVENA.md). Textos dentro de zonas seguras de Meta.

Uso: python3 build_novena_ads.py <medios> <fuentes> <audio.wav> <final.mp4> <carpeta_fotogramas> [voz1] [voz2]
"""
import math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

MEDIA, FONTS, AUDIO, FINAL, SNAP = sys.argv[1:6]
VO1 = sys.argv[6] if len(sys.argv) > 6 else None
VO2 = sys.argv[7] if len(sys.argv) > 7 else None
os.makedirs(SNAP, exist_ok=True)
W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__)); INV = os.path.join(HERE, "inversion", "assets")
def m(p): return next(os.path.join(MEDIA, f) for f in os.listdir(MEDIA) if f.startswith(p))
P = dict(combo=os.path.join(HERE, "navidad", "assets", "combo_novena.jpg"), llenando=m("3ed9ad98"), crudas=m("7891d98b"),
         tortas=m("483610ce"), spoon=m("e6bf323c"), torta=os.path.join(INV, "torta_premium.jpg"),
         almo=os.path.join(INV, "almo_premium.jpg"), carrito=os.path.join(INV, "carrito_vendedores.jpg"),
         planta=os.path.join(INV, "planta_horno.jpg"), duo=m("a4fe69f9"))
CLIP, DELIV = m("8e192c8f"), m("bfe42352")
LOGO = os.path.join(INV, "logo_hd.png")
F_PF = os.path.join(FONTS, "playfair-display-latin-700-normal.ttf")
F_PFI = os.path.join(FONTS, "playfair-display-latin-400-italic.ttf")
F_SC = os.path.join(FONTS, "great-vibes-latin-400-normal.ttf")
F_BLK = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
F_XB = "/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf"
F_SB = "/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf"
if not os.path.exists(F_SB): F_SB = F_XB
CREAM, CREAM2, TERRA, RED, GOLD, WOOD = (250, 241, 226), (236, 222, 200), (196, 86, 44), (168, 26, 36), (222, 170, 72), (92, 56, 32)
INK, WHT, WA = (40, 22, 12), (255, 255, 255), (37, 160, 90)

def clamp(x, a=0., b=1.): return max(a, min(b, x))
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return 3 * x * x - 2 * x ** 3
def back(x, s=1.9): x = clamp(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2

def natural(im):  # color natural, sin sobresaturar
    a = np.asarray(im).astype(np.float32); a = (a - 128) * 1.04 + 128 + np.array([5, 2, -4])
    l = a.mean(2, keepdims=True); a = l + (a - l) * 1.06
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
IM = {k: natural(ImageOps.exif_transpose(Image.open(p)).convert("RGB")) for k, p in P.items()}
def view(img, z, cx, cy, w=W, h=H):
    iw, ih = img.size; s = max(w / iw, h / ih) * z; vw, vh = w / s, h / s
    l = clamp(cx * iw - vw / 2, 0, iw - vw); t = clamp(cy * ih - vh / 2, 0, ih - vh)
    return img.resize((int(w), int(h)), Image.BILINEAR, box=(l, t, l + vw, t + vh))
class Vid:
    def __init__(self, path, ss, sp, pre="", w=W, h=H): self.a = (path, ss, sp, pre, w, h); self.p = None; self.last = None
    def frame(self):
        path, ss, sp, pre, w, h = self.a
        if not self.p:
            vf = (pre + "," if pre else "") + f"setpts=PTS/{sp},fps={FPS},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}"
            self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(ss), "-i", path, "-vf", vf, "-f", "rawvideo",
                                       "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        buf = self.p.stdout.read(w * h * 3)
        if len(buf) == w * h * 3: self.last = natural(Image.frombuffer("RGB", (w, h), buf))
        return self.last
V = dict(pack=Vid(CLIP, 17.0, .8), deliv=Vid(DELIV, 5.0, 1.0, "crop=1035:1030:30:270", 1080, 1075))

_c = {}
def txt(text, font, size, fill, maxw=None, lh=1.12, align="center", shadow=False, stroke=0):
    k = (text, font, size, fill, maxw, lh, align, shadow, stroke)
    if k in _c: return _c[k]
    f = ImageFont.truetype(font, size); tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    rows = []
    for para in text.split("\n"):
        if not maxw: rows.append(para); continue
        cur = ""
        for w_ in para.split():
            t2 = (cur + " " + w_).strip()
            if tmp.textlength(t2, font=f) <= maxw: cur = t2
            else: rows.append(cur); cur = w_
        rows.append(cur)
    a, d_ = f.getmetrics(); L = int((a + d_) * lh); ws = [tmp.textlength(r, font=f) for r in rows]; pad = 24 + stroke
    img = Image.new("RGBA", (int(max(ws)) + 2 * pad, L * len(rows) + 2 * pad), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    for i, r in enumerate(rows):
        x = pad + ((max(ws) - ws[i]) / 2 if align == "center" else 0)
        d.text((x, pad + i * L), r, font=f, fill=fill, stroke_width=stroke, stroke_fill=(20, 10, 4))
    if shadow:
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); bk = Image.new("RGBA", img.size, (20, 8, 2, 255))
        bk.putalpha(img.getchannel("A")); sh.alpha_composite(bk, (2, 5)); sh = sh.filter(ImageFilter.GaussianBlur(8))
        sh = Image.alpha_composite(sh, sh); sh.alpha_composite(img); img = sh
    _c[k] = img; return img
def put(cv, img, cx, cy, sc=1., al=1., rot=0.):
    if sc < .02 or al < .02: return
    if abs(sc - 1) > 1e-3: img = img.resize((max(1, int(img.width * sc)), max(1, int(img.height * sc))), Image.BILINEAR)
    if rot: img = img.rotate(rot, Image.BICUBIC, expand=True)
    if al < 1: img = img.copy(); img.putalpha(img.getchannel("A").point(lambda v: int(v * al)))
    cv.alpha_composite(img, (int(cx - img.width / 2), int(cy - img.height / 2)))
def pop(cv, img, t, t0, cx, cy, rot=0.):
    if t >= t0: put(cv, img, cx, cy, back((t - t0) / .32), eo((t - t0) / .15), rot)
def rise(cv, img, t, t0, cx, cy):
    if t >= t0: k = eo((t - t0) / .4); put(cv, img, cx, cy + (1 - k) * 50, 1, k)
def pill(text, bg, fg=WHT, size=48, font=F_BLK, padx=40, h=None, border=None):
    tx = txt(text, font, size, fg); h = h or tx.height - 10; w = tx.width + 2 * padx - 30
    img = Image.new("RGBA", (w + 10, h + 14), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rounded_rectangle((5, 10, w + 5, h + 10), h // 2, fill=(0, 0, 0, 90))
    d.rounded_rectangle((0, 0, w, h), h // 2, fill=bg, outline=border, width=4 if border else 0)
    img.alpha_composite(tx, ((w - tx.width) // 2, (h - tx.height) // 2)); return img

# Subtítulos (voz en off) – caja oscura translúcida, zona segura (y≈1300–1450)
SUBS = [(1.1, 4.1, "Ay, no… ¿y ahora qué les doy a todos?"), (4.5, 7.35, "Tranquila, este año la abuela te resuelve."),
        (9.1, 14.05, "Torta de cuajada, almojábanas del campo, salsa de mora y melaíto artesanal."),
        (14.15, 17.0, "Todo el sabor de nuestras tradiciones en un solo combo."),
        (17.3, 19.8, "Para tu empresa, tu conjunto o tu familia."),
        (19.95, 22.4, "Pregunta por nuestros precios especiales al por mayor."),
        (22.9, 26.45, "Cuéntanos cuántos son… y nosotros nos encargamos del sabor.")]
def subtitle(cv, T, y=1420):
    for a, b, s in SUBS:
        if a <= T <= b:
            tx = txt(s, F_XB, 44, WHT, maxw=880, lh=1.2); al = min(eo((T - a) / .2), eo((b - T) / .2))
            box = Image.new("RGBA", (tx.width + 30, tx.height + 6), (0, 0, 0, 0))
            ImageDraw.Draw(box).rounded_rectangle((0, 0, box.width - 1, box.height - 1), 24, fill=(18, 10, 6, 170))
            box.alpha_composite(tx, (15, 3)); put(cv, box, 540, y, 1, al)

def round_logo(size, ring=GOLD, rw=8):
    lg = Image.open(LOGO).convert("RGBA").resize((size - 2 * rw, size - 2 * rw), Image.LANCZOS)
    mk = Image.new("L", lg.size, 0); ImageDraw.Draw(mk).ellipse((2, 2, lg.width - 2, lg.height - 2), fill=255)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0)); ImageDraw.Draw(out).ellipse((0, 0, size - 1, size - 1), fill=ring)
    out.paste(lg, (rw, rw), mk); return out
LOGO_S, LOGO_L = round_logo(118), round_logo(240)
def brand(cv): put(cv, LOGO_S, 110, 300)

def grad(top=0, bot=0):
    y = np.arange(H)[:, None].astype(float); a = np.zeros((H, 1))
    if bot: a = np.maximum(a, np.clip((y - (H - bot)) / bot, 0, 1) ** 1.1 * 225)
    if top: a = np.maximum(a, np.clip(1 - y / top, 0, 1) ** 1.1 * 200)
    g = np.zeros((H, W, 4), np.uint8); g[..., :3] = (24, 12, 6); g[..., 3] = np.repeat(a, W, 1).astype(np.uint8); return Image.fromarray(g)
G_BOT, G_TOP = grad(bot=900), grad(top=560)

# ---------- ESCENA 1: chat del grupo (0–4 s) ----------
BG1 = view(IM["planta"], 1.3, .5, .4).filter(ImageFilter.GaussianBlur(22)).convert("RGBA")
BG1.alpha_composite(Image.new("RGBA", (W, H), (40, 24, 14, 150)))
MSGS = [(.25, "Carolina · Contabilidad", "¿Y qué vamos a dar de comer?", (196, 86, 44)),
        (.7, "Andrés · Sistemas", "Somos como 80", (40, 120, 170)),
        (1.15, "Marta · Gerencia", "¿Quién organiza el refrigerio?", (130, 60, 150)),
        (1.6, "Marta · Gerencia", "@Tú te toca este año", (130, 60, 150))]
def bubble(name, text, col, mine=False):
    f1, f2 = ImageFont.truetype(F_XB, 26), ImageFont.truetype(F_SB, 38)
    tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1))); w = int(max(tmp.textlength(text, font=f2), 0 if mine else tmp.textlength(name, font=f1))) + 56
    h = 110 if not mine else 82
    b = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 26, fill=(220, 248, 198) if mine else WHT)
    if not mine: d.text((28, 12), name, font=f1, fill=col)
    d.text((28, 50 if not mine else 18), text, font=f2, fill=(30, 30, 30)); return b
def phone_chat(t):
    sw, sh, bw = 780, 1360, 22
    ph = Image.new("RGBA", (sw + 2 * bw, sh + 2 * bw), (0, 0, 0, 0)); d = ImageDraw.Draw(ph)
    d.rounded_rectangle((0, 0, sw + 2 * bw - 1, sh + 2 * bw - 1), 90, fill=(14, 14, 14))
    scr = Image.new("RGBA", (sw, sh), (236, 229, 221, 255)); sd = ImageDraw.Draw(scr)
    for yy in range(160, sh, 46):  # patrón suave de fondo
        for xx in range((yy // 46) % 2 * 23, sw, 46): sd.ellipse((xx, yy, xx + 4, yy + 4), fill=(224, 216, 206))
    sd.rectangle((0, 0, sw, 150), fill=(34, 94, 76))
    sd.ellipse((90, 66, 150, 126), fill=(200, 160, 90)); sd.text((108, 74), "N", font=ImageFont.truetype(F_BLK, 40), fill=WHT)
    sd.text((172, 66), "Novena Oficina 2026", font=ImageFont.truetype(F_XB, 34), fill=WHT)
    sd.text((172, 106), "Carolina, Andrés, Marta y 77 más", font=ImageFont.truetype(F_SB, 24), fill=(200, 230, 215))
    sd.text((36, 76), "<", font=ImageFont.truetype(F_XB, 44), fill=WHT)
    y = 200
    for t0, name, text, col in MSGS:
        if t < t0: continue
        b = bubble(name, text, col); k = back((t - t0) / .3); bb = b.resize((max(1, int(b.width * k)), max(1, int(b.height * k))))
        scr.alpha_composite(bb, (30, y)); y += b.height + 26
    if t > 1.9:  # ella responde
        b = bubble("", "Ay, no… ¿y ahora qué les doy a todos?", None, True); k = back((t - 1.9) / .3)
        b = b.resize((max(1, int(b.width * k)), max(1, int(b.height * k)))); scr.alpha_composite(b, (sw - 30 - b.width, y + 10))
    mk = Image.new("L", (sw, sh), 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, sw - 1, sh - 1), 70, fill=255); scr.putalpha(mk)
    ph.alpha_composite(scr, (bw, bw)); d.rounded_rectangle((sw / 2 + bw - 90, bw + 14, sw / 2 + bw + 90, bw + 50), 18, fill=(4, 4, 4))
    return ph
def s1(t):
    cv = BG1.copy(); shake = 6 * math.sin(t * 40) * math.exp(-((t - 1.6) % 10) * 6) if t > 1.6 else 0
    put(cv, phone_chat(t), 540 + shake, 1060, .9, 1, -2)
    pop(cv, pill("¿TE TOCÓ ORGANIZAR LA NOVENA?", RED, WHT, 54, F_BLK, 50, 120, GOLD), t, .15, 540, 330, -2)
    return cv

# ---------- ESCENA 2: la solución (4–9 s) ----------
def s2(t):
    T = t + 4.2
    if t < 1.3:  # llega mensaje de Baruj Shefa
        cv = BG1.copy(); ph = phone_chat(4.0); put(cv, ph, 540, 1060, .9 + .5 * eio(t / 1.3), 1, -2 * (1 - eio(t / 1.3)))
        n = Image.new("RGBA", (900, 150), (0, 0, 0, 0)); nd = ImageDraw.Draw(n)
        nd.rounded_rectangle((0, 0, 899, 149), 40, fill=(255, 255, 255, 245)); n.alpha_composite(round_logo(100), (24, 25))
        n.alpha_composite(txt("Baruj Shefa", F_XB, 34, INK, align="left"), (120, 0))
        n.alpha_composite(txt("Tranquila, este año la abuela te resuelve.", F_SB, 30, (80, 70, 60), align="left"), (120, 50))
        put(cv, n, 540, 260 + (1 - back(t / .35)) * -200, 1, 1)
    else:
        lt = t - 1.3; cuts = [("llenando", 1.25, 1.1, .5, .45), ("crudas", 1.2, 1.05, .5, .55), ("pack", 1.05, 1.12, .5, .5)]
        j = min(int(lt / 1.13), 2); k, z0, z1, cx, cy = cuts[j]; jt = lt - j * 1.13
        base = V["pack"].frame() if k == "pack" else IM[k]
        cv = view(base, z0 + (z1 - z0) * eio(jt / 1.13), cx, cy).convert("RGBA")
        if jt < .12: cv = Image.blend(cv, Image.new("RGBA", (W, H), WHT), .5 * (1 - jt / .12))
        cv.alpha_composite(G_TOP); cv.alpha_composite(G_BOT); brand(cv)
        pop(cv, pill("HECHO A MANO, COMO LO HACÍA LA ABUELA", TERRA, WHT, 40, F_BLK, 40, 100), t, 1.5, 540, 1640)
    subtitle(cv, T)
    return cv

# ---------- ESCENA 3: deseo gastronómico (9–16 s) ----------
CALL = [(9.1, "Torta de cuajada", (370, 735)), (10.33, "Almojábanas del campo", (930, 520)),
        (11.55, "Salsa de mora", (760, 830)), (12.78, "Melao artesanal", (1015, 810))]
def s3(t):
    T = t + 8.9
    if T < 14.1:
        foc = [(370, 735), (930, 520), (760, 830), (1015, 810)]
        idx = 0 if T < 10.33 else 1 if T < 11.55 else 2 if T < 12.78 else 3
        fx, fy = foc[idx]; z = 1.45 + .06 * ((T - CALL[idx][0]) / 1.2)
        cv = view(IM["combo"], z, fx / 1254, fy / 1254).convert("RGBA")
        cv.alpha_composite(G_BOT); brand(cv)
        lab = pill(CALL[idx][1].upper(), RED if idx != 1 else TERRA, WHT, 52, F_BLK, 44, 116, GOLD)
        put(cv, lab, 540, 1150, back(max(0, T - CALL[idx][0]) / .3), 1, [-2, 2, -2, 2][idx])
        for i in range(4):  # contador de ingredientes
            ImageDraw.Draw(cv).ellipse((450 + i * 60 - 12, 1270 - 12, 450 + i * 60 + 12, 1270 + 12), fill=GOLD if i <= idx else (120, 100, 80))
    else:
        lt = T - 14.1
        cv = view(IM["spoon"], 1.25 - .12 * eio(lt / 2.4), .5, .42).convert("RGBA"); cv.alpha_composite(G_BOT); brand(cv)
        rise(cv, txt("Todo en un solo combo", F_SC, 110, CREAM, shadow=True), t, 5.7, 540, 1130)
    subtitle(cv, T)
    return cv

# ---------- ESCENA 4: pedidos masivos (16–23 s) ----------
def s4(t):
    T = t + 17.1
    shots = [("tortas", 0, 1.4), ("pack", 1.4, 2.8), ("deliv", 2.8, 4.3), ("carrito", 4.3, 5.5)]
    for k, a, b in shots:
        if a <= t < b or (k == "carrito" and t >= a): break
    lt = t - a
    if k == "deliv":
        cv = view(IM["carrito"], 1.3, .5, .5).filter(ImageFilter.GaussianBlur(24)).convert("RGBA")
        cv.alpha_composite(Image.new("RGBA", (W, H), (30, 16, 8, 120))); put(cv, V["deliv"].frame().convert("RGBA"), 540, 960, 1, 1)
    else:
        base = V["pack"].frame() if k == "pack" else IM[k]
        cv = view(base, 1.15 - .08 * eio(lt / (b - a)), .5, .5).convert("RGBA")
    if lt < .12: cv = Image.blend(cv, Image.new("RGBA", (W, H), WHT), .5 * (1 - lt / .12))
    cv.alpha_composite(G_TOP); cv.alpha_composite(G_BOT); brand(cv)
    nums = [(0.2, "¿30"), (0.7, "50"), (1.2, "100"), (1.7, "o más")]
    x0 = [170, 400, 640, 900]
    for i, (t0, s) in enumerate(nums):
        pop(cv, txt(s, F_BLK, 104 if i < 3 else 64, WHT if i < 3 else GOLD, stroke=6), t, t0, x0[i], 470 if i < 3 else 480)
    pop(cv, txt("invitados?", F_BLK, 64, WHT, stroke=5), t, 2.1, 540, 590)
    if t > 2.85:
        pop(cv, pill("PRECIOS ESPECIALES AL POR MAYOR", RED, WHT, 50, F_BLK, 44, 118, GOLD), t, 2.85, 540, 1150)
    for i, s in enumerate(["Empresas", "Conjuntos", "Familias", "Eventos"]):
        pop(cv, pill(s, (255, 255, 255, 230), INK, 34, F_XB, 26, 76), t, .6 + .35 * i, 160 + i * 253, 1260)
    subtitle(cv, T)
    return cv

# ---------- ESCENA 5: cierre comercial (23–29,5 s) ----------
def wood_bg():
    bg = np.zeros((H, W, 3), np.float32); y = np.arange(H)[:, None]; x = np.arange(W)[None, :]
    grain = (np.sin(x / 7 + np.sin(y / 60) * 3) * .5 + .5) * 18 + np.random.default_rng(3).normal(0, 4, (H, W))
    bg[:] = np.array(CREAM, np.float32); top = np.clip((y - 1150) / 300, 0, 1)
    wood = np.array(WOOD, np.float32)[None, None, :] + grain[..., None]
    bg = bg * (1 - top[..., None]) + wood * top[..., None]
    return Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert("RGBA")
WOOD_BG = wood_bg()
def lights(cv, t):
    d = ImageDraw.Draw(cv); pts = [(x, 140 + 50 * math.sin(math.pi * x / W)) for x in range(0, W + 20, 20)]
    d.line(pts, fill=(80, 60, 40), width=4)
    gl = Image.new("RGBA", (W, 320), (0, 0, 0, 0)); g = ImageDraw.Draw(gl)
    for i in range(11):
        x = (i + .5) * W / 11; y = 140 + 50 * math.sin(math.pi * x / W) + 20; c = [RED, GOLD, (60, 150, 90)][i % 3]
        tw = .6 + .4 * math.sin(t * 5 + i); g.ellipse((x - 28, y - 28, x + 28, y + 28), fill=c + (int(90 * tw),)); d.ellipse((x - 11, y - 13, x + 11, y + 15), fill=c)
    cv.alpha_composite(gl.filter(ImageFilter.GaussianBlur(12)))
def s5(t):
    T = t + 22.6
    cv = WOOD_BG.copy(); lights(cv, t)
    sz = 760; ph = view(IM["combo"], 1.0, .5, .5, sz, sz).convert("RGBA")
    mk = Image.new("L", (sz, sz), 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, sz - 1, sz - 1), 44, fill=255); ph.putalpha(mk)
    fr = Image.new("RGBA", (sz + 40, sz + 50), (0, 0, 0, 0)); fd = ImageDraw.Draw(fr)
    fd.rounded_rectangle((14, 26, sz + 34, sz + 46), 50, fill=(0, 0, 0, 70)); fd.rounded_rectangle((0, 0, sz + 20, sz + 20), 52, fill=WHT)
    fr.alpha_composite(ph, (10, 10)); put(cv, fr, 540, 690, .85 + .15 * back(t / .6, 1.3), eo(t / .3))
    pop(cv, LOGO_L.resize((190, 190)), t, .5, 880, 340, 8)
    pop(cv, txt("COMBO NOVENA", F_BLK, 84, INK), t, .8, 540, 1150)
    if t > 1.2:
        k = back((t - 1.2) / .35); price = pill("$12.900", RED, WHT, 104, F_BLK, 50, 150, GOLD); put(cv, price, 540, 1280, k, 1, -2)
    rise(cv, txt("Precios especiales por volumen", F_XB, 42, WHT, shadow=True), t, 1.7, 540, 1385)
    if t > 2.3:
        pul = 1 + .035 * math.sin(max(0, t - 2.8) * 6)
        cta = pill("COTIZA TU NOVENA POR WHATSAPP", WA, WHT, 44, F_BLK, 40, 112); put(cv, cta, 540, 1500, back((t - 2.3) / .35) * pul)
    rise(cv, txt("319 653 6874", F_BLK, 60, WHT, shadow=True), t, 2.8, 540, 1600)
    if T >= 26.5:
        k = eo((T - 26.5) / .5)
        put(cv, txt("Baruj Shefa", F_SC, 92, TERRA), 540, 245, 1, k)
        put(cv, txt("Tradición que se disfruta hasta el final", F_PFI, 40, CREAM, shadow=True), 540, 1690, 1, k)
    else:
        subtitle(cv, T, 1010)
    return cv

def whip(prev, cur, k):
    e = eio(k); out = Image.new("RGB", (W, H)); out.paste(prev, (int(-e * W), 0)); out.paste(cur, (int(W - e * W), 0))
    return out.filter(ImageFilter.BoxBlur(int(24 * (1 - abs(2 * k - 1)))))
SCENES = [(0.0, s1), (4.2, s2), (8.9, s3), (17.1, s4), (22.6, s5)]
DUR = 30.0

AUD = AUDIO
if VO1 or VO2:
    mix = os.path.join(SNAP, "mezcla.wav"); ins = ["-i", AUDIO]; fl = ""; labs = []
    for i, (vo, at) in enumerate([(VO1, 0.0), (VO2, 0.0)]):
        if not vo: continue
        ins += ["-i", vo]; n = len(labs) + 1
        fl += f"[{n}:a]aresample=44100,aformat=channel_layouts=stereo,loudnorm=I=-15,adelay={int(at * 1000)}|{int(at * 1000)},apad=whole_dur={DUR}[v{n}];"
        labs.append(f"[v{n}]")
    fl += "".join(labs) + f"amix=inputs={len(labs)}:normalize=0[vo];[vo]asplit[vk][vm];[0:a]volume=0.8[mu];[mu][vk]sidechaincompress=threshold=0.03:ratio=7:attack=15:release=350[du];" \
          f"[du][vm]amix=inputs=2:duration=first:weights=1 1.6:normalize=0,atrim=0:{DUR},alimiter=limit=0.95[a]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fl, "-map", "[a]", mix], check=True); AUD = mix

ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                       "-i", "-", "-i", AUD, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "18", "-preset", "medium",
                       "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", FINAL], stdin=subprocess.PIPE)
prev, cur, last = None, 0, None
N = int(DUR * FPS)
for fi in range(N):
    t = fi / FPS; si = max(i for i, s in enumerate(SCENES) if s[0] <= t + 1e-6)
    if si != cur: last.save(os.path.join(SNAP, f"escena_{cur + 1}.png")); prev, cur = last, si
    lt = t - SCENES[si][0]; fr = SCENES[si][1](lt).convert("RGB"); last = fr; out = fr
    if lt < .25 and prev is not None: out = whip(prev, fr, lt / .25)
    ff.stdin.write(out.tobytes())
last.save(os.path.join(SNAP, f"escena_{cur + 1}.png"))
ff.stdin.close(); ff.wait()
print(f"DUR={DUR}")
