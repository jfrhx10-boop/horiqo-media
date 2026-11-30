"""5 Reels orgánicos (semana 30 nov – 4 dic)."""
import sys, subprocess, os
from lib import *
from tut import DynVideo, cursor, window, typed, bookmark
import seo as S
import vids as VV

RED = (255, 90, 90)
GREEN = (34, 197, 94)


# ---------- piezas comunes ----------
def kbadge(n, label, pre="CLAVE"):
    f1, f2 = font(FX, 120), font(FB, 58)
    w = int(140 + 40 + f2.getlength(label) + 70)
    im = Image.new("RGBA", (w + 40, 200), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 20, 180, 180], 40, fill=LIME)
    d.text((100, 100), str(n), font=f1, fill=DARK, anchor="mm")
    d.text((210, 70), f"{pre} {n}", font=font(FB, 34), fill=LIME, anchor="lm")
    d.text((210, 125), label, font=f2, fill=INK, anchor="lm")
    return im


def star(d, cx, cy, r, fill):
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.45
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    d.polygon(pts, fill=fill)


def stars(d, x, y, r, n=5, fill=(251, 188, 4)):
    for k in range(n):
        star(d, x + r + k * r * 2.3, y, r, fill)


def check(size=90, col=GREEN):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([0, 0, size - 1, size - 1], fill=col)
    d.line([(size * .27, size * .52), (size * .44, size * .69), (size * .74, size * .34)], fill=INK, width=int(size * .11), joint="curve")
    return im


def cross(size=90, col=RED):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([0, 0, size - 1, size - 1], fill=col)
    a, b = size * .32, size * .68
    d.line([(a, a), (b, b)], fill=INK, width=int(size * .11))
    d.line([(a, b), (b, a)], fill=INK, width=int(size * .11))
    return im


def card_row(ic, label, w=860, h=150, fill=(255, 255, 255, 255), fg=DARK, size=50, right=None):
    im = rounded(w, h, 36, fill)
    d = ImageDraw.Draw(im)
    x = 40 + 40
    if ic is not None:
        im.alpha_composite(ic, (x, 40 + (h - ic.height) // 2))
        x += ic.width + 30
    d.text((x, 40 + h / 2), label, font=font(FB, size), fill=fg, anchor="lm")
    if right is not None:
        im.alpha_composite(right, (40 + w - 40 - right.width, 40 + (h - right.height) // 2))
    return im


SLG = rich_text("Automatiza. Aparece. *Crece.*", 46, path=FB)
URLT = rich_text("horiqo.com", 38, path=FS, color=MUTED)


def endtag(c, t, start):
    appear(c, SLG, W / 2, 1660, t, start)
    appear(c, URLT, W / 2, 1730, t, start + 0.15)


def comment_box(txt):
    im = rounded(880, 130, 65, (255, 255, 255, 255))
    d = ImageDraw.Draw(im)
    d.ellipse([40 + 28, 40 + 25, 40 + 108, 40 + 105], fill=LIME)
    d.text((40 + 140, 40 + 65), txt, font=font(FM, 42), fill=(110, 116, 126), anchor="lm")
    d.text((40 + 820, 40 + 65), "Publicar", font=font(FB, 36), fill=BLUE, anchor="rm")
    return im


# ======================= 1 · GEO (Marta) =======================
G_CH = chip(icon("lob:openai", 96, DARK), "ChatGPT")
G_T1 = rich_text("¿Le has preguntado alguna vez a *ChatGPT* por tu negocio?", 100)
G_HZ = rich_text("Hazlo.", 200)


def chatbox(t, q, answers, t_q=0.0, t_a=1.8):
    w, h = 920, 1000
    im = rounded(w, h, 40, (33, 33, 33, 255))
    d = ImageDraw.Draw(im)
    ox, oy = 40, 40
    im.alpha_composite(icon("lob:openai", 44, INK), (ox + w // 2 - 120, oy + 38))
    d.text((ox + w / 2 + 24, oy + 60), "ChatGPT", font=font(FB, 38), fill=INK, anchor="mm")
    f = font(FM, 38)
    shown = typed(q, t, t_q, 1.3)
    if t > t_q:
        lines = wrap(q, f, 600)
        bh = 56 * len(lines) + 50
        d.rounded_rectangle([ox + w - 700, oy + 140, ox + w - 40, oy + 140 + bh], 36, fill=(52, 52, 52))
        k = 0
        for i, l in enumerate(lines):
            part = shown[k:k + len(l)]
            d.text((ox + w - 670, oy + 165 + i * 56), part, font=f, fill=INK)
            k += len(l) + 1
    y = oy + 380
    for i, (title, sub) in enumerate(answers):
        a = ease(prog(t, t_a + i * 0.35, 0.35))
        if a <= 0:
            continue
        col = tuple(int(v * a + 33 * (1 - a)) for v in (255, 255, 255))
        d.text((ox + 50, y + i * 170), f"{i + 1}. {title}", font=font(FB, 46), fill=col)
        stars(d, ox + 60, y + i * 170 + 85, 15)
        d.text((ox + 240, y + i * 170 + 85), sub, font=font(FM, 32), fill=(170, 170, 170) if a > .5 else (33, 33, 33), anchor="lm")
    return im


G_PILL = S.pill("¿Sales tú?")


def g1(c, t, d):
    appear(c, G_CH, W / 2, 470, t, 0.0, kind="pop")
    appear(c, G_T1, W / 2, 900, t, 0.5)


def g2(c, t, d):
    if t < 1.7:
        appear(c, G_HZ, W / 2, 900, t, 0.0, kind="pop", out=1.4)
        return
    tt = t - 1.6
    p = ease(prog(tt, 0, 0.3))
    paste(c, chatbox(tt, "¿Qué restaurante me recomiendas en Córdoba?",
                     [("Restaurante A", "Cocina cordobesa"), ("Taberna B", "Tapas y vinos"), ("Casa C", "Menú del día")],
                     t_q=0.3, t_a=2.2), W / 2, 960, p, dy=(1 - p) * 80)
    appear(c, G_PILL, W / 2, 1560, tt, 3.6, kind="pop")


G_T3a = rich_text("Si no sales *tú*…", 120)
G_T3b = rich_text("la IA no encuentra *información clara* sobre ti", 78, color=INK)
G_R = [card_row(icon("lob:google-color", 70), "Tu web"),
       card_row(None, "★ Tus reseñas".replace("★ ", ""), right=None),
       card_row(None, "Lo que otros dicen de ti")]


def _rev_card():
    im = card_row(None, "      Tus reseñas")
    stars(ImageDraw.Draw(im), 40 + 70, 40 + 75, 14, 1)
    return im


G_R[1] = _rev_card()


def g3(c, t, d):
    appear(c, G_T3a, W / 2, 480, t, 0.1)
    appear(c, G_T3b, W / 2, 720, t, 1.4)
    for i, r in enumerate(G_R):
        appear(c, r, W / 2, 1040 + i * 200, t, 6.3 + i * 0.9, kind="pop")


G_T4a = rich_text("A esto se le llama", 64, path=FB, color=MUTED)
G_T4b = rich_text("*GEO*", 300)
G_T4c = rich_text("el SEO de la *inteligencia artificial*", 76)
G_LOGOS = [icon("lob:openai", 110, INK), icon("lob:gemini-color", 110), icon("lob:perplexity-color", 110), icon("lob:claude-color", 110)]


def g4(c, t, d):
    appear(c, G_T4a, W / 2, 520, t, 0.0)
    appear(c, G_T4b, W / 2, 760, t, 0.2, kind="pop")
    appear(c, G_T4c, W / 2, 1090, t, 2.0)
    for i, lg in enumerate(G_LOGOS):
        appear(c, lg, W / 2 + (i - 1.5) * 190, 1340, t, 2.4 + i * 0.15, kind="pop")


G_T5a = rich_text("¿Has hecho la *prueba*?", 110)
G_T5b = comment_box("Cuéntame si sales…")


def g5(c, t, d):
    appear(c, G_T5a, W / 2, 700, t, 0.05, kind="pop")
    appear(c, G_T5b, W / 2, 1080, t, 1.4)
    if t > 1.5:
        cursor(c, [(1.5, 900, 1500, 0), (2.2, 560, 1090, 1), (9, 560, 1090, 0)], t)
    endtag(c, t, 1.9)


GEO = DynVideo("o_geo", "audio/geo4.mp3", [(0, 4.3, g1), (4.3, 11.0, g2), (11.0, 20.5, g3), (20.5, 25.0, g4), (25.0, 28.5, g5)], 28.5)
GEO.clicks = [6.1, 17.3, 18.2, 19.0, 22.9, 27.2]

# ======================= 2 · SEO local (Marta) =======================
S_T1 = rich_text("*3 cosas* que mira Google para sacarte en el mapa", 100)
S_PIN = icon("sim:googlemaps", 150, (234, 67, 53))


def s1(c, t, d):
    appear(c, S_PIN, W / 2, 430, t, 0.0, kind="pop")
    appear(c, S_T1, W / 2, 780, t, 0.3)
    p = ease(prog(t, 3.6, 0.35))
    paste(c, S.searchbar("cerca de mí", int(clamp((t - 3.9) / 1.0) * 11)), W / 2, 1200, p, dy=(1 - p) * 60)


S_B1, S_B2, S_B3 = kbadge(1, "Ficha completa"), kbadge(2, "Reseñas"), kbadge(3, "Mismos datos")


def gbp(t):
    w, h = 900, 860
    im = rounded(w, h, 40, (255, 255, 255, 255))
    d = ImageDraw.Draw(im)
    ox, oy = 40, 40
    d.rounded_rectangle([ox, oy, ox + w, oy + 260], 40, fill=(232, 240, 254))
    d.rectangle([ox, oy + 200, ox + w, oy + 260], fill=(232, 240, 254))
    im.alpha_composite(icon("lob:google-color", 70), (ox + 50, oy + 50))
    d.text((ox + 50, oy + 190), "Tu negocio", font=font(FX, 60), fill=DARK, anchor="lm")
    stars(d, ox + 50, oy + 310, 20)
    d.text((ox + 300, oy + 310), "4,8 · Ficha de Google", font=font(FM, 32), fill=(90, 96, 106), anchor="lm")
    for i, lab in enumerate(["Horario", "Fotos", "Categoría"]):
        y = oy + 420 + i * 130
        d.rounded_rectangle([ox + 50, y, ox + w - 50, y + 105], 24, fill=(246, 247, 249))
        d.text((ox + 90, y + 52), lab, font=font(FB, 46), fill=DARK, anchor="lm")
        a = prog(t, 2.9 + i * 0.6, 0.3)
        if a > 0:
            ck = check(70)
            sc = 0.6 + 0.4 * back(a)
            ck = ck.resize((int(70 * sc), int(70 * sc)), Image.LANCZOS)
            im.alpha_composite(ck, (int(ox + w - 90 - ck.width / 2 - 35), int(y + 52 - ck.height / 2)))
    return im


def s2(c, t, d):
    appear(c, S_B1, W / 2, 360, t, 0.0, kind="pop")
    p = ease(prog(t, 0.3, 0.35))
    paste(c, gbp(t), W / 2, 1050, p, dy=(1 - p) * 80)


def review(t):
    w, h = 900, 700
    im = rounded(w, h, 40, (255, 255, 255, 255))
    d = ImageDraw.Draw(im)
    ox, oy = 40, 40
    d.ellipse([ox + 50, oy + 50, ox + 150, oy + 150], fill=(124, 58, 237))
    d.text((ox + 100, oy + 100), "L", font=font(FB, 54), fill=INK, anchor="mm")
    d.text((ox + 180, oy + 80), "Laura M.", font=font(FB, 44), fill=DARK, anchor="lm")
    d.text((ox + 180, oy + 128), "hace 2 días", font=font(FM, 30), fill=(120, 126, 136), anchor="lm")
    stars(d, ox + 50, oy + 210, 20)
    d.text((ox + 50, oy + 260), "Muy buen servicio, volveremos.", font=font(FM, 40), fill=DARK)
    a = prog(t, 2.4, 0.35)
    if a > 0:
        y = oy + 360 + (1 - ease(a)) * 40
        d.rounded_rectangle([ox + 90, y, ox + w - 50, y + 230], 28, fill=(240, 244, 255))
        d.text((ox + 130, y + 50), "Respuesta del propietario", font=font(FB, 32), fill=BLUE, anchor="lm")
        d.text((ox + 130, y + 120), "¡Gracias, Laura! Os esperamos", font=font(FM, 38), fill=DARK, anchor="lm")
        d.text((ox + 130, y + 170), "pronto.", font=font(FM, 38), fill=DARK, anchor="lm")
    return im


def s3(c, t, d):
    appear(c, S_B2, W / 2, 360, t, 0.0, kind="pop")
    p = ease(prog(t, 0.3, 0.35))
    paste(c, review(t), W / 2, 1000, p, dy=(1 - p) * 80)


NAP = "Tu negocio · C/ Mayor 12"
S_N = [card_row(icon("lob:google-color", 64), "Google", right=None),
       card_row(icon("sim:facebook", 64, (24, 119, 242)), "Facebook"),
       card_row(icon("sim:wordpress", 64, (33, 117, 155)), "Tu web")]


def napcard(ic, name):
    im = rounded(860, 200, 36, (255, 255, 255, 255))
    d = ImageDraw.Draw(im)
    im.alpha_composite(ic, (80, 40 + 68))
    d.text((190, 40 + 65), name, font=font(FB, 34), fill=(120, 126, 136), anchor="lm")
    d.text((190, 40 + 130), "Tu negocio · C/ Mayor 12 · 957 00 00 00", font=font(FS, 36), fill=DARK, anchor="lm")
    return im


S_N = [napcard(icon("lob:google-color", 64), "Google"), napcard(icon("sim:facebook", 64, (24, 119, 242)), "Facebook"),
       napcard(icon("sim:instagram", 64, (225, 48, 108)), "Instagram")]
S_IG = S.pill("IGUALES en todas partes")


def s4(c, t, d):
    appear(c, S_B3, W / 2, 360, t, 0.0, kind="pop")
    for i, n in enumerate(S_N):
        appear(c, n, W / 2, 700 + i * 250, t, 0.9 + i * 0.45, kind="up")
        if t > 3.0 + i * 0.15:
            ck = check(80)
            appear(c, ck, W / 2 + 390, 700 + i * 250, t, 3.0 + i * 0.15, kind="pop")
    appear(c, S_IG, W / 2, 1490, t, 3.2, kind="pop")


S_T5a = rich_text("Revísalo *hoy*", 140)
S_T5b = rich_text("son 10 minutos", 70, path=FB, color=MUTED)
S_T5c = rich_text("Guárdatelo", 70, path=FB)
BM = bookmark()


def s5(c, t, d):
    appear(c, S_T5a, W / 2, 620, t, 0.05, kind="pop")
    appear(c, S_T5b, W / 2, 820, t, 0.6)
    appear(c, BM, W / 2, 1130, t, 2.2, kind="pop")
    appear(c, S_T5c, W / 2, 1340, t, 2.3)
    endtag(c, t, 2.5)


SEO = DynVideo("o_seo", "audio/seo4.mp3", [(0, 5.8, s1), (5.8, 10.8, s2), (10.8, 14.9, s3), (14.9, 20.0, s4), (20.0, 23.4, s5)], 23.4)
SEO.clicks = [8.7, 9.3, 9.9, 13.2, 17.9, 22.2]

# ======================= 3 · Ads (Rodrigo) =======================
A_CH = chip(icon("sim:googleads", 96, (66, 133, 244)), "Google Ads")
A_T1 = rich_text("El error *más caro* en Google Ads", 110)


def a1(c, t, d):
    appear(c, A_CH, W / 2, 520, t, 0.0, kind="pop")
    appear(c, A_T1, W / 2, 900, t, 0.3)


def homepage(t, url="tunegocio.com", title="Bienvenidos", sub="Somos tu empresa de confianza", btn=None):
    im, d, ox, oy = window(900, 880, url)
    d.rounded_rectangle([ox + 40, oy + 40, ox + 860, oy + 320], 26, fill=(232, 236, 242))
    d.text((ox + 450, oy + 150), title, font=font(FX, 64 if len(title) < 16 else 52), fill=DARK, anchor="mm")
    d.text((ox + 450, oy + 230), sub, font=font(FM, 34), fill=(100, 106, 116), anchor="mm")
    for k in range(3):
        d.rounded_rectangle([ox + 40 + k * 280, oy + 370, ox + 300 + k * 280, oy + 560], 20, fill=(240, 242, 246))
    if btn:
        d.rounded_rectangle([ox + 150, oy + 620, ox + 750, oy + 730], 55, fill=LIME)
        d.text((ox + 450, oy + 675), btn, font=font(FB, 44), fill=DARK, anchor="mm")
    else:
        for k in range(3):
            d.rounded_rectangle([ox + 40, oy + 610 + k * 50, ox + 860 - k * 160, oy + 640 + k * 50], 10, fill=(240, 242, 246))
    return im


A_T2 = rich_text("Mandar a la gente a tu *página de inicio*", 96)


def a2(c, t, d):
    appear(c, A_T2, W / 2, 420, t, 0.1)
    p = ease(prog(t, 1.4, 0.4))
    paste(c, homepage(t), W / 2, 1180, p, dy=(1 - p) * 80)


Q_A = "reparar persiana en Córdoba"
A_GO = S.pill("Se va")


def a3(c, t, d):
    p = ease(prog(t, 0.0, 0.3))
    paste(c, S.searchbar(Q_A, int(clamp((t - 0.2) / 1.6) * len(Q_A))), W / 2, 430, p, dy=(1 - p) * 60)
    if t > 2.7:
        q = ease(prog(t, 2.7, 0.4))
        sc = 1 - 0.25 * q
        paste(c, homepage(t), W / 2, 1120, q, 0.8)
        if t > 3.95:
            fade = ease(prog(t, 3.95, 0.5))
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            paste(c, cross(170), W / 2, 1120, fade, 0.6 + 0.4 * back(prog(t, 3.95, 0.4)))
            appear(c, A_GO, W / 2, 1560, t, 4.0, kind="pop")


A_T4 = rich_text("El truco:", 90, color=MUTED)
A_T4b = rich_text("cada anuncio → una página que hable *EXACTAMENTE* de eso", 76)


def a4(c, t, d):
    appear(c, A_T4, W / 2, 330, t, 0.05)
    appear(c, A_T4b, W / 2, 520, t, 1.4)
    p = ease(prog(t, 1.9, 0.4))
    paste(c, homepage(t, "tunegocio.com/reparar-persianas", "Reparación de persianas", "En Córdoba · Hoy mismo", "Pedir presupuesto"),
          W / 2, 1200, p, dy=(1 - p) * 80, scale=0.9)
    if t > 2.6:
        cursor(c, [(2.6, 900, 1700, 0), (3.6, 700, 1440, 1), (9, 700, 1440, 0)], t)
    if t > 3.7:
        appear(c, check(140), W / 2 + 330, 1430, t, 3.7, kind="pop")


A_T5 = rich_text("Lo que pagas por cada cliente…", 84)
A_T5b = rich_text("*puede bajar un montón*", 96)


def a5(c, t, d):
    appear(c, A_T5, W / 2, 430, t, 0.05)
    bw, base = 230, 1450
    d0 = ImageDraw.Draw(c)
    hA = 620 * ease(prog(t, 0.4, 0.5))
    d0.rounded_rectangle([W / 2 - 290, base - hA, W / 2 - 290 + bw, base], 26, fill=(90, 96, 110))
    hB = 620 - 400 * ease(prog(t, 1.2, 0.9))
    hB *= ease(prog(t, 0.6, 0.5))
    d0.rounded_rectangle([W / 2 + 60, base - hB, W / 2 + 60 + bw, base], 26, fill=LIME)
    if t > 0.4:
        d0.text((W / 2 - 290 + bw / 2, base + 60), "Home", font=font(FB, 44), fill=MUTED, anchor="mm")
        d0.text((W / 2 + 60 + bw / 2, base + 60), "Página a medida", font=font(FB, 44), fill=INK, anchor="mm")
    appear(c, A_T5b, W / 2, 640, t, 1.3, kind="pop")


A_T6 = rich_text("¿Lo estabas haciendo?", 110)
A_T6b = comment_box("Te leo en comentarios…")


def a6(c, t, d):
    appear(c, A_T6, W / 2, 720, t, 0.05, kind="pop")
    appear(c, A_T6b, W / 2, 1080, t, 1.1)
    endtag(c, t, 0.9)


ADS = DynVideo("o_ads", "audio/ads4.mp3", [(0, 2.8, a1), (2.8, 7.3, a2), (7.3, 12.1, a3), (12.1, 17.3, a4), (17.3, 20.6, a5), (20.6, 22.8, a6)], 22.8)
ADS.clicks = [11.3, 15.7, 15.8]

# ======================= 4 · IA (Marta) =======================
I_T1 = rich_text("*3 tareas* que ya puedes dejarle a la IA", 108)
I_LG = [icon("lob:openai", 100, INK), icon("lob:claude-color", 100), icon("lob:gemini-color", 100)]


def i1(c, t, d):
    appear(c, I_T1, W / 2, 760, t, 0.05)
    for i, lg in enumerate(I_LG):
        appear(c, lg, W / 2 + (i - 1) * 180, 1130, t, 0.7 + i * 0.15, kind="pop")


I_B1, I_B2, I_B3 = kbadge(1, "WhatsApp", "TAREA"), kbadge(2, "Presupuestos", "TAREA"), kbadge(3, "Resumen semanal", "TAREA")


def wa(t):
    w, h = 900, 900
    im = rounded(w, h, 40, (236, 229, 221, 255))
    d = ImageDraw.Draw(im)
    ox, oy = 40, 40
    d.rounded_rectangle([ox, oy, ox + w, oy + 130], 40, fill=(7, 94, 84))
    d.rectangle([ox, oy + 90, ox + w, oy + 130], fill=(7, 94, 84))
    im.alpha_composite(icon("sim:whatsapp", 64, INK), (ox + 40, oy + 33))
    d.text((ox + 130, oy + 65), "Tu negocio", font=font(FB, 42), fill=INK, anchor="lm")
    f = font(FM, 38)
    if t > 0.6:
        d.rounded_rectangle([ox + 40, oy + 190, ox + 560, oy + 300], 26, fill=(255, 255, 255))
        d.text((ox + 70, oy + 245), "¿A qué hora abrís mañana?", font=f, fill=DARK, anchor="lm")
    if 1.3 < t < 1.9:
        d.rounded_rectangle([ox + w - 220, oy + 340, ox + w - 40, oy + 420], 26, fill=(220, 248, 198))
        for k in range(3):
            yy = oy + 380 - 8 * abs(math.sin(t * 9 + k))
            d.ellipse([ox + w - 180 + k * 45, yy - 10, ox + w - 160 + k * 45, yy + 10], fill=(120, 140, 120))
    if t > 1.9:
        a = ease(prog(t, 1.9, 0.3))
        y = oy + 340 + (1 - a) * 30
        d.rounded_rectangle([ox + 220, y, ox + w - 40, y + 230], 26, fill=(220, 248, 198))
        d.text((ox + 250, y + 55), "¡Hola! Abrimos de 9:00 a 14:00", font=f, fill=DARK, anchor="lm")
        d.text((ox + 250, y + 110), "y de 17:00 a 20:00. ¿Te reservo", font=f, fill=DARK, anchor="lm")
        d.text((ox + 250, y + 165), "cita?", font=f, fill=DARK, anchor="lm")
        d.rounded_rectangle([ox + 220, y + 260, ox + 600, y + 320], 30, fill=LIME)
        d.text((ox + 410, y + 290), "Respuesta automática", font=font(FB, 28), fill=DARK, anchor="mm")
    return im


def i2(c, t, d):
    appear(c, I_B1, W / 2, 360, t, 0.0, kind="pop")
    p = ease(prog(t, 0.2, 0.35))
    paste(c, wa(t), W / 2, 1060, p, dy=(1 - p) * 80)


def quote(t):
    w, h = 820, 980
    im = rounded(w, h, 30, (255, 255, 255, 255))
    d = ImageDraw.Draw(im)
    ox, oy = 40, 40
    d.text((ox + 60, oy + 90), "PRESUPUESTO", font=font(FX, 56), fill=DARK, anchor="lm")
    d.text((ox + 60, oy + 150), typed("Cliente: Reforma cocina", t, 0.4, 0.8), font=font(FM, 34), fill=(100, 106, 116), anchor="lm")
    rows = [("Mano de obra", "850 €"), ("Materiales", "1.240 €"), ("Desplazamiento", "40 €")]
    for i, (a, b) in enumerate(rows):
        y = oy + 260 + i * 110
        d.line([ox + 60, y + 80, ox + w - 60, y + 80], fill=(230, 232, 236), width=2)
        if t > 1.0 + i * 0.4:
            d.text((ox + 60, y + 40), a, font=font(FS, 40), fill=DARK, anchor="lm")
            d.text((ox + w - 60, y + 40), b, font=font(FB, 40), fill=DARK, anchor="rm")
    if t > 2.4:
        d.rounded_rectangle([ox + 60, oy + 640, ox + w - 60, oy + 760], 24, fill=LIME)
        d.text((ox + 100, oy + 700), "TOTAL", font=font(FX, 46), fill=DARK, anchor="lm")
        d.text((ox + w - 100, oy + 700), "2.130 €", font=font(FX, 46), fill=DARK, anchor="rm")
    d.text((ox + w / 2, oy + 860), "Hecho con tu plantilla en segundos", font=font(FM, 30), fill=(140, 146, 156), anchor="mm")
    return im


def i3(c, t, d):
    appear(c, I_B2, W / 2, 360, t, 0.0, kind="pop")
    p = ease(prog(t, 0.2, 0.35))
    paste(c, quote(t), W / 2, 1080, p, dy=(1 - p) * 80)


def weekly(t):
    w, h = 900, 820
    im = rounded(w, h, 40, (255, 255, 255, 255))
    d = ImageDraw.Draw(im)
    ox, oy = 40, 40
    d.text((ox + 60, oy + 80), "Lunes · 8:00", font=font(FS, 34), fill=(120, 126, 136), anchor="lm")
    d.text((ox + 60, oy + 150), "Tu semana en 1 minuto", font=font(FX, 54), fill=DARK, anchor="lm")
    rows = ["Ventas: +12 % frente a la anterior", "18 presupuestos enviados", "3 clientes sin responder"]
    cols = [GREEN, BLUE, (245, 158, 11)]
    for i, r in enumerate(rows):
        a = prog(t, 0.8 + i * 0.5, 0.35)
        if a <= 0:
            continue
        y = oy + 260 + i * 150
        d.rounded_rectangle([ox + 50, y, ox + w - 50, y + 120], 24, fill=(246, 247, 249))
        d.ellipse([ox + 80, y + 40, ox + 120, y + 80], fill=cols[i])
        d.text((ox + 150, y + 60), r, font=font(FS, 40), fill=DARK, anchor="lm")
    d.text((ox + w - 60, oy + h - 50), "Ejemplo", font=font(FM, 26), fill=(160, 166, 176), anchor="rm")
    return im


def i4(c, t, d):
    appear(c, I_B3, W / 2, 360, t, 0.0, kind="pop")
    p = ease(prog(t, 0.2, 0.35))
    paste(c, weekly(t), W / 2, 1040, p, dy=(1 - p) * 80)


I_T5a = rich_text("No es ciencia ficción…", 104, color=MUTED)
I_T5b = rich_text("es lo que ya usan *muchas pymes*", 110)


def i5(c, t, d):
    appear(c, I_T5a, W / 2, 640, t, 0.05)
    appear(c, I_T5b, W / 2, 960, t, 1.7, kind="pop")


I_T6 = rich_text("¿Cuál te quitaría *más horas*?", 104)
I_OPT = [S.pill("1"), S.pill("2"), S.pill("3")]
I_T6b = comment_box("Dímelo y te cuento cómo…")


def i6(c, t, d):
    appear(c, I_T6, W / 2, 600, t, 0.05)
    for i, o in enumerate(I_OPT):
        appear(c, o, W / 2 + (i - 1) * 240, 920, t, 0.4 + i * 0.15, kind="pop")
    appear(c, I_T6b, W / 2, 1200, t, 1.9)
    endtag(c, t, 2.2)


IA = DynVideo("o_ia", "audio/ia4.mp3", [(0, 3.6, i1), (3.6, 7.6, i2), (7.6, 11.3, i3), (11.3, 15.0, i4), (15.0, 18.8, i5), (18.8, 22.6, i6)], 22.6)
IA.clicks = [5.5, 9.0, 9.4, 9.8, 12.1, 12.6, 13.1, 19.2, 19.35, 19.5]

# ======================= 5 · Web (Rodrigo) =======================
W_T1 = rich_text("Haz esta *prueba*", 140)


def w1(c, t, d):
    appear(c, W_T1, W / 2, 880, t, 0.0, kind="pop")


W_T2 = rich_text("Abre tu web *en el móvil*", 90)
W_T2b = rich_text("…y cuenta conmigo", 64, path=FB, color=MUTED)
NUMS = [(3.0, "1"), (3.82, "2"), (4.9, "3")]


def w2(c, t, d):
    appear(c, W_T2, W / 2, 330, t, 0.05)
    appear(c, W_T2b, W / 2, 470, t, 1.7)
    p = ease(prog(t, 0.3, 0.4))
    paste(c, VV.phone(max(0, t - 0.3), "slow"), W / 2, 1150, p, 0.85, dy=(1 - p) * 80)
    for k, (tn, n) in enumerate(NUMS):
        nxt = NUMS[k + 1][0] if k + 1 < len(NUMS) else 99
        if tn <= t < nxt:
            im = rich_text(n, 330, color=LIME)
            q = prog(t, tn, 0.3)
            paste(c, im, W / 2 + 330, 760, ease(q), 0.6 + 0.4 * back(q))


W_T3a = rich_text("Si a los *3 segundos* no se ve…", 96)
W_T3b = rich_text("estás perdiendo visitas *antes de que lleguen*", 82, hl=RED)


def person(col):
    im = Image.new("RGBA", (120, 160), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([30, 0, 90, 60], fill=col)
    d.rounded_rectangle([10, 70, 110, 160], 40, fill=col)
    return im


PPL = person((200, 206, 216))


def w3(c, t, d):
    appear(c, W_T3a, W / 2, 420, t, 0.05)
    for k in range(5):
        x = W / 2 + (k - 2) * 170
        a = ease(prog(t, 0.4 + k * 0.08, 0.3))
        gone = ease(prog(t, 2.1 + k * 0.25, 0.4))
        paste(c, PPL, x - gone * 40 * (k - 2), 900 - gone * 120, a * (1 - gone))
    appear(c, W_T3b, W / 2, 1300, t, 1.9)


W_T4 = rich_text("¿Qué la *frena*?", 120)
W_R = [card_row(None, "Imágenes ENORMES", right=cross(80)),
       card_row(icon("sim:wordpress", 70, (33, 117, 155)), "Demasiados plugins", right=cross(80)),
       card_row(None, "Hosting barato", right=cross(80))]


def w4(c, t, d):
    appear(c, W_T4, W / 2, 470, t, 0.05, kind="pop")
    for i, r in enumerate(W_R):
        appear(c, r, W / 2, 850 + i * 220, t, [1.8, 3.2, 4.75][i], kind="pop")


W_T5 = rich_text("Pásaselo a quien te *lleva la web*", 104)


def plane(size=220):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = size
    d.polygon([(s * .08, s * .45), (s * .92, s * .1), (s * .62, s * .9), (s * .46, s * .58)], fill=LIME)
    d.polygon([(s * .46, s * .58), (s * .92, s * .1), (s * .5, s * .78)], fill=(150, 190, 30))
    return im


PL = plane()


def w5(c, t, d):
    q = prog(t, 0.0, 0.6)
    paste(c, PL, W / 2 - 200 + 200 * ease(q), 620 + 80 * (1 - ease(q)), ease(q))
    appear(c, W_T5, W / 2, 1000, t, 0.3)
    endtag(c, t, 1.0)


WEB = DynVideo("o_web", "audio/web4.mp3", [(0, 2.0, w1), (2.0, 7.6, w2), (7.6, 11.8, w3), (11.8, 17.85, w4), (17.85, 20.7, w5)], 20.7)
WEB.clicks = [5.0, 5.82, 6.9, 13.6, 15.0, 16.55]

VIDEOS = {"geo": GEO, "seo": SEO, "ads": ADS, "ia": IA, "web": WEB}
VOL = {"geo": 0.11, "seo": 0.11, "ads": 0.12, "ia": 0.11, "web": 0.12}


def mux(k, out):
    v = VIDEOS[k]
    parts = [f"out/{v.name}_{i:02d}.mp4" for i in range(len(v.scenes))]
    open(f"out/{v.name}_list.txt", "w").write("".join(f"file '{os.path.basename(p)}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"out/{v.name}_list.txt", "-c", "copy", f"out/{v.name}_v.mp4"], check=True)
    cuts = [s for (s, e, f) in v.scenes[1:]]
    ins = ["-i", f"out/{v.name}_v.mp4", "-i", v.audio, "-i", "audio/musica.mp3"]
    fc, labs, n = [], [], 3
    for s in cuts:
        ins += ["-i", "sfx/whoosh.wav"]
        ms = int((s - 0.12) * 1000)
        fc.append(f"[{n}:a]volume=0.8,adelay={ms}|{ms}[s{n}]"); labs.append(f"[s{n}]"); n += 1
    for s in v.clicks:
        ins += ["-i", "sfx/click.wav"]
        ms = int(s * 1000)
        fc.append(f"[{n}:a]volume=0.7,adelay={ms}|{ms}[s{n}]"); labs.append(f"[s{n}]"); n += 1
    T = v.total
    fc.append("[1:a]apad[vo]")
    fc.append(f"[2:a]volume={VOL[k]},atrim=0:{T},afade=t=in:d=0.6,afade=t=out:st={T - 1.6}:d=1.6[mu]")
    fc.append("[vo][mu]" + "".join(labs) + f"amix=inputs={2 + len(labs)}:duration=first:normalize=0,alimiter=limit=0.95[a]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + ins + ["-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[a]",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", str(T), out], check=True)


if __name__ == "__main__":
    cmd, k = sys.argv[1], sys.argv[2]
    v = VIDEOS[k]
    if cmd == "stills":
        for (s, e, f) in v.scenes:
            tt = s + (e - s) * 0.85
            v.frame(tt).save(f"stills/{v.name}_{tt:.1f}.jpg", quality=80)
    elif cmd == "scene":
        print(v.render_scene(int(sys.argv[3]), "out"))
    else:
        for i in range(len(v.scenes)):
            v.render_scene(i, "out")
        mux(k, f"final/o-{k}.mp4")
        print("ok", k)
