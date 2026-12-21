#!/usr/bin/env python3
"""Campaña de activación "Hoy hay cuajada fresquita" – Baruj Shefa.
Genera historias (1080x1920), carruseles (1080x1350) e imágenes de pauta (1080x1080 y 1080x1350).

Uso: python3 build_piezas.py <carpeta_fuentes>
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONTS = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__)); FOT = os.path.join(HERE, "fotos"); OUT = os.path.join(HERE, "piezas")
LOGO = os.path.join(HERE, "..", "reel", "inversion", "assets", "logo_hd.png")
F_PF = os.path.join(FONTS, "playfair-display-latin-700-normal.ttf")
F_PFI = os.path.join(FONTS, "playfair-display-latin-400-italic.ttf")
F_HAND = os.path.join(FONTS, "caveat-latin-700-normal.ttf")
F_BLK = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
F_XB = "/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf"
F_SB = "/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf"
if not os.path.exists(F_SB): F_SB = F_XB
CREAM, CHOC, TERRA, GOLD, YEL, RED = (250, 241, 224), (62, 30, 14), (196, 86, 44), (214, 160, 62), (246, 196, 72), (170, 30, 38)
WHT, WA = (255, 255, 255), (37, 160, 90)
WAPP = "319 653 6874"

def clamp(x, a, b): return max(a, min(b, x))
def photo(name, w, h, cx=.5, cy=.5, z=1.0):
    im = Image.open(os.path.join(FOT, name + ".jpg")).convert("RGB")
    a = np.asarray(im).astype(np.float32); a = (a - 128) * 1.03 + 130 + np.array([4, 2, -3]); im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    iw, ih = im.size; s = max(w / iw, h / ih) * z; vw, vh = w / s, h / s
    l = clamp(cx * iw - vw / 2, 0, iw - vw); t = clamp(cy * ih - vh / 2, 0, ih - vh)
    return im.resize((w, h), Image.LANCZOS, box=(l, t, l + vw, t + vh)).convert("RGBA")

def font(p, s): return ImageFont.truetype(p, s)
def text(d, xy, s, f, fill, anchor="la", maxw=None, lh=1.12, align="left"):
    """Texto con salto de línea automático; devuelve la y final."""
    rows = []
    for para in s.split("\n"):
        cur = ""
        for w_ in para.split():
            t2 = (cur + " " + w_).strip()
            if maxw is None or d.textlength(t2, font=f) <= maxw: cur = t2
            else: rows.append(cur); cur = w_
        rows.append(cur)
    a, dd = f.getmetrics(); L = int((a + dd) * lh); x, y = xy
    for r in rows:
        if align == "center": d.text((x - d.textlength(r, font=f) / 2, y), r, font=f, fill=fill)
        else: d.text((x, y), r, font=f, fill=fill)
        y += L
    return y

def shadow_text(cv, xy, s, f, fill, maxw=None, align="left", lh=1.1):
    lay = Image.new("RGBA", cv.size, (0, 0, 0, 0)); sh = Image.new("RGBA", cv.size, (0, 0, 0, 0))
    text(ImageDraw.Draw(sh), (xy[0] + 3, xy[1] + 5), s, f, (10, 4, 0, 200), maxw=maxw, align=align, lh=lh)
    y = text(ImageDraw.Draw(lay), xy, s, f, fill, maxw=maxw, align=align, lh=lh)
    cv.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8))); cv.alpha_composite(lay); return y

def grad(w, h, top=0, bot=0, color=(30, 14, 4), amax=225):
    y = np.arange(h)[:, None].astype(float); a = np.zeros((h, 1))
    if bot: a = np.maximum(a, np.clip((y - (h - bot)) / bot, 0, 1) ** 1.15 * amax)
    if top: a = np.maximum(a, np.clip(1 - y / top, 0, 1) ** 1.15 * amax)
    g = np.zeros((h, w, 4), np.uint8); g[..., :3] = color; g[..., 3] = np.repeat(a, w, 1).astype(np.uint8); return Image.fromarray(g)

def pill(cv, cx, cy, s, f, bg, fg, padx=40, h=None, outline=None, anchor="c"):
    d = ImageDraw.Draw(cv); tw = d.textlength(s, font=f); a, dd = f.getmetrics(); h = h or int((a + dd) * 1.55); w = int(tw + 2 * padx)
    x0 = cx - w / 2 if anchor == "c" else cx
    sh = Image.new("RGBA", cv.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x0 + 4, cy - h / 2 + 8, x0 + w + 4, cy + h / 2 + 8), h // 2, fill=(0, 0, 0, 80))
    cv.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6))); d = ImageDraw.Draw(cv)
    d.rounded_rectangle((x0, cy - h / 2, x0 + w, cy + h / 2), h // 2, fill=bg, outline=outline, width=4 if outline else 0)
    d.text((x0 + padx, cy - (a + dd) / 2 + 2), s, font=f, fill=fg); return w

def logo(size, ring=CREAM, rw=6):
    lg = Image.open(LOGO).convert("RGBA").resize((size - 2 * rw, size - 2 * rw), Image.LANCZOS)
    mk = Image.new("L", lg.size, 0); ImageDraw.Draw(mk).ellipse((2, 2, lg.width - 2, lg.height - 2), fill=255)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0)); ImageDraw.Draw(out).ellipse((0, 0, size - 1, size - 1), fill=ring)
    out.paste(lg, (rw, rw), mk); return out

def tag_fresquita(cv, x, y, scale=1.0, rot=-6):
    """Sello de campaña: 'HOY HAY CUAJADA FRESQUITA' en el estilo del carrito."""
    w, h = int(520 * scale), int(250 * scale); t = Image.new("RGBA", (w + 30, h + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    d.rounded_rectangle((12, 18, w + 12, h + 18), int(36 * scale), fill=(0, 0, 0, 90))
    d.rounded_rectangle((0, 0, w, h), int(36 * scale), fill=YEL, outline=CHOC, width=max(3, int(5 * scale)))
    f = font(F_BLK, int(64 * scale))
    for i, s in enumerate(["HOY HAY", "CUAJADA", "FRESQUITA"]):
        d.text((w / 2 - d.textlength(s, font=f) / 2, int((14 + i * 74) * scale)), s, font=f, fill=CHOC)
    t = t.rotate(rot, Image.BICUBIC, expand=True); cv.alpha_composite(t, (int(x - t.width / 2), int(y - t.height / 2)))

def footer(cv, y, light=True):
    d = ImageDraw.Draw(cv); W = cv.width
    lg = logo(96); cv.alpha_composite(lg, (60, y)); col = WHT if light else CHOC
    d.text((172, y + 14), "Baruj Shefa", font=font(F_PF, 40), fill=col)
    d.text((172, y + 60), "Receta de la abuela", font=font(F_PFI, 26), fill=GOLD if light else TERRA)

def save(cv, name):
    os.makedirs(os.path.dirname(os.path.join(OUT, name)), exist_ok=True)
    cv.convert("RGB").save(os.path.join(OUT, name), quality=93); print(name)

# ======================= HISTORIAS 1080x1920 =======================
def historias():
    W, H = 1080, 1920
    # 1. Gancho
    cv = photo("abuela_nieta_carrito", W, H, .5, .45); cv.alpha_composite(grad(W, H, top=600, bot=900))
    tag_fresquita(cv, 790, 1020, .85, -6)
    y = shadow_text(cv, (70, 1260), "La receta de la abuela", font(F_HAND, 104), CREAM)
    shadow_text(cv, (70, y), "ahora en tu barrio.", font(F_PF, 74), WHT)
    pill(cv, 540, 1700, "Desliza para conocernos  →", font(F_XB, 40), (255, 255, 255, 235), CHOC)
    footer(cv, 120); save(cv, "historias/historia_01_gancho.jpg")
    # 2. Producto y tamaños
    cv = Image.new("RGBA", (W, H), CREAM); d = ImageDraw.Draw(cv)
    text(d, (540, 140), "Elige tu torta", font(F_PF, 88), CHOC, align="center")
    text(d, (540, 260), "Doradita por fuera, suave por dentro", font(F_HAND, 62), TERRA, align="center")
    for i, (k, nm, info, cy) in enumerate([("personales_115g", "Personal", "115 g · 1–2 porciones", .55), ("familiar_etiqueta", "Familiar", "545 g · 9 porciones", .45)]):
        y0 = 400 + i * 700; ph = photo(k, 940, 560, .5, cy, 1.05)
        mk = Image.new("L", ph.size, 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, 939, 559), 40, fill=255); ph.putalpha(mk)
        cv.alpha_composite(ph, (70, y0)); d = ImageDraw.Draw(cv)
        pw = pill(cv, 70, y0 + 610, nm.upper(), font(F_BLK, 46), TERRA, WHT, anchor="l"); d = ImageDraw.Draw(cv)
        d.text((70 + pw + 24, y0 + 586), info, font=font(F_SB, 40), fill=CHOC)
    pill(cv, 540, 1830, f"Pídela por WhatsApp · {WAPP}", font(F_XB, 40), WA, WHT); save(cv, "historias/historia_02_tamanos.jpg")
    # 3. Tradición (manos)
    cv = photo("manos_2", W, H, .5, .5); cv.alpha_composite(grad(W, H, bot=1000))
    y = shadow_text(cv, (70, 1220), "Manos que llevan años", font(F_PF, 76), WHT, maxw=940)
    y = shadow_text(cv, (70, y), "empujando el mismo sueño.", font(F_HAND, 92), YEL, maxw=940)
    shadow_text(cv, (70, y + 30), "Abuela y nieta, cada día, en las calles de Bogotá.", font(F_SB, 40), CREAM, maxw=900)
    footer(cv, 120); save(cv, "historias/historia_03_tradicion.jpg")
    # 4. Combo Novena
    cv = photo("nieta_combo", W, H, .5, .42); cv.alpha_composite(grad(W, H, top=520, bot=820, color=(60, 10, 14)))
    pill(cv, 540, 200, "EDICIÓN NAVIDAD", font(F_BLK, 44), RED, WHT, outline=GOLD)
    y = shadow_text(cv, (540, 1300), "Combo Novena", font(F_HAND, 140), CREAM, align="center")
    shadow_text(cv, (540, y - 10), "Torta + almojábanas + salsa de mora + melao", font(F_SB, 38), CREAM, align="center", maxw=940)
    pill(cv, 540, 1640, "$12.900", font(F_BLK, 96), YEL, CHOC, outline=CHOC)
    shadow_text(cv, (540, 1760), "Precios especiales por volumen", font(F_XB, 36), WHT, align="center"); save(cv, "historias/historia_04_combo_novena.jpg")
    # 5. CTA
    cv = photo("tortas_carrito", W, H, .5, .5).filter(ImageFilter.GaussianBlur(3)); cv.alpha_composite(Image.new("RGBA", (W, H), (40, 18, 6, 150)))
    lg = logo(300, GOLD, 10); cv.alpha_composite(lg, (390, 260))
    shadow_text(cv, (540, 640), "¿Se te antojó?", font(F_PF, 100), WHT, align="center")
    shadow_text(cv, (540, 790), "Escríbenos y te la llevamos", font(F_HAND, 84), YEL, align="center")
    d = ImageDraw.Draw(cv)  # zona para sticker de enlace / encuesta
    d.rounded_rectangle((140, 1000, 940, 1300), 40, outline=(255, 255, 255, 200), width=4)
    text(d, (540, 1110), "Coloca aquí el sticker de enlace", font(F_SB, 36), (255, 255, 255, 220), align="center")
    text(d, (540, 1160), "de WhatsApp o la encuesta", font(F_SB, 36), (255, 255, 255, 220), align="center")
    pill(cv, 540, 1460, f"WhatsApp {WAPP}", font(F_BLK, 60), WA, WHT)
    shadow_text(cv, (540, 1580), "barujshefa.com · @barujshefa", font(F_XB, 38), CREAM, align="center")
    save(cv, "historias/historia_05_cta_whatsapp.jpg")

# ======================= CARRUSELES 1080x1350 =======================
def carrusel_historia():
    W, H = 1080, 1350; n = 6
    def num(cv, i):
        d = ImageDraw.Draw(cv); d.text((960, 60), f"{i}/{n}", font=font(F_XB, 32), fill=(255, 255, 255, 220))
    # 1 portada
    cv = photo("empujando_carrito", W, H, .5, .45); cv.alpha_composite(grad(W, H, top=420, bot=650))
    y = shadow_text(cv, (70, 820), "Detrás de cada torta", font(F_PF, 80), WHT, maxw=940)
    shadow_text(cv, (70, y), "hay una historia de familia", font(F_HAND, 92), YEL, maxw=940)
    pill(cv, 70, 1220, "Desliza  →", font(F_XB, 38), (255, 255, 255, 235), CHOC, anchor="l"); num(cv, 1); footer(cv, 60)
    save(cv, "carruseles/historia/slide_1.jpg")
    # 2 la receta
    cv = Image.new("RGBA", (W, H), CREAM); ph = photo("logo_carrito", 520, 1350, .5, .35); cv.alpha_composite(ph, (560, 0)); d = ImageDraw.Draw(cv)
    text(d, (60, 200), "01", font(F_PF, 120), GOLD); y = text(d, (60, 380), "Una receta de más de 60 años", font(F_PF, 62), CHOC, maxw=460)
    text(d, (60, y + 30), "Nació en el campo de Cundinamarca, en la cocina de la abuela.", font(F_SB, 36), TERRA, maxw=460, lh=1.3)
    num(cv, 2); save(cv, "carruseles/historia/slide_2.jpg")
    # 3 manos
    cv = photo("manos_1", W, H, .5, .5); cv.alpha_composite(grad(W, H, bot=700))
    text(ImageDraw.Draw(cv), (60, 120), "02", font(F_PF, 120), YEL)
    y = shadow_text(cv, (60, 900), "Abuela y nieta", font(F_PF, 74), WHT); shadow_text(cv, (60, y), "empujan juntas cada día", font(F_HAND, 84), YEL)
    num(cv, 3); save(cv, "carruseles/historia/slide_3.jpg")
    # 4 producto
    cv = photo("tortas_abuela", W, H, .45, .5); cv.alpha_composite(grad(W, H, bot=650))
    text(ImageDraw.Draw(cv), (60, 120), "03", font(F_PF, 120), YEL)
    y = shadow_text(cv, (60, 900), "Horneada fresca para ti", font(F_PF, 66), WHT, maxw=960)
    shadow_text(cv, (60, y + 10), "Con registro sanitario INVIMA", font(F_SB, 38), CREAM); num(cv, 4); save(cv, "carruseles/historia/slide_4.jpg")
    # 5 nieta
    cv = photo("abuela_nieta_carrito", W, H, .5, .4); cv.alpha_composite(grad(W, H, bot=650))
    text(ImageDraw.Draw(cv), (60, 120), "04", font(F_PF, 120), YEL)
    y = shadow_text(cv, (60, 920), "Hoy la tradición", font(F_PF, 70), WHT); shadow_text(cv, (60, y), "sigue en sus manos", font(F_HAND, 88), YEL)
    num(cv, 5); save(cv, "carruseles/historia/slide_5.jpg")
    # 6 CTA
    cv = Image.new("RGBA", (W, H), CHOC); lg = logo(260, GOLD, 8); cv.alpha_composite(lg, (410, 150)); d = ImageDraw.Draw(cv)
    text(d, (540, 470), "Hoy hay cuajada fresquita", font(F_PF, 66), CREAM, align="center")
    text(d, (540, 570), "y queremos que la pruebes", font(F_HAND, 78), YEL, align="center")
    pill(cv, 540, 820, f"Pide por WhatsApp · {WAPP}", font(F_BLK, 46), WA, WHT)
    text(d, (540, 940), "Domicilios en Bogotá · Empresas y eventos", font(F_SB, 36), CREAM, align="center")
    text(d, (540, 1180), "Tradición que se disfruta hasta el final", font(F_PFI, 38), GOLD, align="center"); num(cv, 6)
    save(cv, "carruseles/historia/slide_6.jpg")

def carrusel_menu():
    W, H = 1080, 1350; n = 5
    def frame(cv, i):
        ImageDraw.Draw(cv).text((960, 60), f"{i}/{n}", font=font(F_XB, 32), fill=CHOC)
    # 1 portada
    cv = Image.new("RGBA", (W, H), YEL); d = ImageDraw.Draw(cv)
    text(d, (540, 140), "¿Cuál es tu torta?", font(F_PF, 92), CHOC, align="center")
    text(d, (540, 270), "Guía rápida para tu antojo", font(F_HAND, 72), TERRA, align="center")
    ph = photo("familiar_y_personal", 900, 820, .5, .5); mk = Image.new("L", ph.size, 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, 899, 819), 44, fill=255); ph.putalpha(mk)
    cv.alpha_composite(ph, (90, 420)); frame(cv, 1); save(cv, "carruseles/menu/slide_1.jpg")
    items = [("personal_cerca", "PERSONAL", "115 g · 1–2 porciones", "Tu antojo de media tarde, solo para ti.", .5, .5),
             ("familiar_etiqueta", "FAMILIAR", "545 g · 9 porciones", "Para la mesa de la casa, la oficina o la visita.", .5, .45),
             ("combo_2", "COMBO NOVENA", "Torta + almojábanas + mora + melao", "El sabor de la abuela para tus novenas. $12.900", .5, .5)]
    for i, (k, nm, info, desc, cx, cy) in enumerate(items, start=2):
        cv = photo(k, W, H, cx, cy); cv.alpha_composite(grad(W, H, bot=620))
        pill(cv, 60, 920, nm, font(F_BLK, 52), TERRA if i < 4 else RED, WHT, anchor="l", outline=None if i < 4 else GOLD)
        shadow_text(cv, (60, 1000), info, font(F_XB, 44), YEL, maxw=960); shadow_text(cv, (60, 1075), desc, font(F_SB, 38), CREAM, maxw=960)
        ImageDraw.Draw(cv).text((960, 60), f"{i}/{n}", font=font(F_XB, 32), fill=WHT); save(cv, f"carruseles/menu/slide_{i}.jpg")
    cv = Image.new("RGBA", (W, H), CREAM); d = ImageDraw.Draw(cv); cv.alpha_composite(logo(220, GOLD, 8), (430, 120))
    text(d, (540, 400), "¿Ya escogiste?", font(F_PF, 90), CHOC, align="center")
    text(d, (540, 520), "Escríbenos y te la llevamos", font(F_HAND, 80), TERRA, align="center")
    pill(cv, 540, 760, f"WhatsApp {WAPP}", font(F_BLK, 62), WA, WHT)
    for j, s in enumerate(["Domicilios en Bogotá", "Pedidos para empresas y eventos", "Con registro sanitario INVIMA"]):
        pill(cv, 540, 930 + j * 110, "✓  " + s, font(F_SB, 38), WHT, CHOC, outline=(230, 214, 190))
    frame(cv, 5); save(cv, "carruseles/menu/slide_5.jpg")

# ======================= PAUTA (Meta / TikTok) =======================
def pauta():
    # 1:1 producto
    W = H = 1080
    cv = photo("tortas_carrito", W, H, .5, .55); cv.alpha_composite(grad(W, H, top=380, bot=480))
    tag_fresquita(cv, 870, 330, .72, 6)
    shadow_text(cv, (60, 120), "Receta de la abuela", font(F_HAND, 80), CREAM)
    y = shadow_text(cv, (60, 800), "Torta de cuajada artesanal", font(F_PF, 60), WHT, maxw=980)
    pill(cv, 60, y + 60, f"Pide por WhatsApp · {WAPP}", font(F_XB, 38), WA, WHT, anchor="l"); save(cv, "pauta/pauta_1x1_producto.jpg")
    # 1:1 combo
    cv = photo("combo_mano", W, H, .5, .55, 1.05); cv.alpha_composite(grad(W, H, top=330, bot=430, color=(60, 10, 14)))
    pill(cv, 540, 110, "EDICIÓN NAVIDAD", font(F_BLK, 40), RED, WHT, outline=GOLD)
    shadow_text(cv, (540, 790), "Combo Novena", font(F_HAND, 112), CREAM, align="center")
    pill(cv, 540, 980, "$12.900 · Cotiza tu novena", font(F_BLK, 50), YEL, CHOC, outline=CHOC); save(cv, "pauta/pauta_1x1_combo_novena.jpg")
    # 4:5 marca
    W, H = 1080, 1350
    cv = photo("abuela_nieta_carrito", W, H, .5, .42); cv.alpha_composite(grad(W, H, top=360, bot=640))
    footer(cv, 60); tag_fresquita(cv, 830, 720, .75, -6)
    y = shadow_text(cv, (60, 900), "Abuela y nieta horneando", font(F_PF, 66), WHT, maxw=980)
    shadow_text(cv, (60, y), "el sabor de tu infancia", font(F_HAND, 84), YEL)
    pill(cv, 60, 1255, f"Pide por WhatsApp · {WAPP}", font(F_XB, 38), WA, WHT, anchor="l"); save(cv, "pauta/pauta_4x5_marca.jpg")
    # 4:5 empresas
    cv = photo("entrega_combos", W, H, .45, .45); cv.alpha_composite(grad(W, H, top=420, bot=600))
    shadow_text(cv, (60, 80), "¿Novena en la oficina?", font(F_PF, 72), WHT)
    shadow_text(cv, (60, 190), "Llevamos el sabor de la abuela", font(F_HAND, 70), YEL)
    for j, s in enumerate(["30, 50 o 100 combos", "Precios especiales por volumen", "Entregas en Bogotá"]):
        pill(cv, 60, 960 + j * 95, "✓  " + s, font(F_XB, 36), (255, 255, 255, 235), CHOC, anchor="l")
    pill(cv, 60, 1265, "Cotiza por WhatsApp", font(F_BLK, 42), WA, WHT, anchor="l"); save(cv, "pauta/pauta_4x5_empresas.jpg")
    # 9:16 TikTok / historias pagadas
    W, H = 1080, 1920
    cv = photo("personal_cerca", W, H, .5, .5); cv.alpha_composite(grad(W, H, top=600, bot=800))
    shadow_text(cv, (540, 300), "POV:", font(F_BLK, 70), YEL, align="center")
    shadow_text(cv, (540, 400), "encontraste la torta de cuajada de la abuela", font(F_PF, 70), WHT, align="center", maxw=940)
    pill(cv, 540, 1500, "Doradita · suave · casera", font(F_XB, 44), (255, 255, 255, 235), CHOC)
    pill(cv, 540, 1630, f"WhatsApp {WAPP}", font(F_BLK, 54), WA, WHT); save(cv, "pauta/pauta_9x16_tiktok.jpg")

historias(); carrusel_historia(); carrusel_menu(); pauta()
