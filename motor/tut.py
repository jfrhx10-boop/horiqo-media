import sys
from lib import *
import seo as S

ACC = (16, 163, 127)  # verde ChatGPT para detalles de interfaz


class DynVideo(Video):
    """Vídeo con zoom continuo y entrada en latigazo en cada escena."""

    def frame(self, t):
        c = self.bg.copy()
        c.alpha_composite(self.top, (70, 70))
        for (s, e, fn) in self.scenes:
            if s <= t < e:
                lt, d = t - s, e - s
                layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                fn(layer, lt, d)
                sc = 1 + 0.04 * (lt / d)
                if abs(sc - 1) > 0.001:
                    nw, nh = int(W * sc), int(H * sc)
                    layer = layer.resize((nw, nh), Image.BILINEAR).crop(((nw - W) // 2, (nh - H) // 2, (nw - W) // 2 + W, (nh - H) // 2 + H))
                if lt < 0.22:
                    p = ease(lt / 0.22)
                    dx = int(300 * (1 - p))
                    a = layer.getchannel("A").point(lambda v: int(v * p))
                    layer.putalpha(a)
                    c.alpha_composite(layer, (dx, 0)) if dx < W else None
                else:
                    c.alpha_composite(layer)
                # destello de corte
                if lt < 0.08 and s > 0:
                    fl = Image.new("RGBA", (W, H), (255, 255, 255, int(90 * (1 - lt / 0.08))))
                    c.alpha_composite(fl)
        d = ImageDraw.Draw(c)
        d.rounded_rectangle([70, H - 70, W - 70, H - 62], 4, fill=(255, 255, 255, 40))
        d.rounded_rectangle([70, H - 70, 70 + (W - 140) * clamp(t / self.total), H - 62], 4, fill=LIME)
        return c.convert("RGB")


# ---------- piezas ----------
def badge(n, label):
    f1, f2 = font(FX, 120), font(FB, 58)
    w = int(140 + 40 + f2.getlength(label) + 70)
    im = Image.new("RGBA", (w + 40, 200), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 20, 180, 180], 40, fill=LIME)
    d.text((100, 100), str(n), font=f1, fill=DARK, anchor="mm")
    d.text((210, 70), "PASO " + str(n), font=font(FB, 34), fill=LIME, anchor="lm")
    d.text((210, 125), label, font=f2, fill=INK, anchor="lm")
    return im


def cursor_img():
    im = Image.new("RGBA", (60, 80), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = [(4, 4), (4, 62), (18, 48), (30, 74), (40, 69), (28, 44), (48, 44)]
    d.polygon(pts, fill=(255, 255, 255), outline=(0, 0, 0))
    d.line(pts + [pts[0]], fill=(0, 0, 0), width=3)
    return im


CUR = cursor_img()


def cursor(c, path, t):
    """path: lista de (t, x, y, click)"""
    if t < path[0][0]:
        return
    pts = path
    x, y = pts[-1][1], pts[-1][2]
    for i in range(len(pts) - 1):
        t0, x0, y0, _ = pts[i]
        t1, x1, y1, _ = pts[i + 1]
        if t0 <= t < t1:
            p = ease((t - t0) / (t1 - t0))
            x, y = x0 + (x1 - x0) * p, y0 + (y1 - y0) * p
            break
    for (tc, xc, yc, click) in pts:
        if click and 0 <= t - tc < 0.35:
            r = 20 + 60 * (t - tc) / 0.35
            ring = Image.new("RGBA", (200, 200), (0, 0, 0, 0))
            ImageDraw.Draw(ring).ellipse([100 - r, 100 - r, 100 + r, 100 + r], outline=LIME + (int(255 * (1 - (t - tc) / 0.35)),), width=6)
            c.alpha_composite(ring, (int(xc - 100), int(yc - 100)))
    c.alpha_composite(CUR, (int(x), int(y)))


def window(w, h, url, t_type=None, t=0):
    im = rounded(w, h, 34, (255, 255, 255, 255))
    d = ImageDraw.Draw(im)
    ox, oy = 40, 40
    d.rounded_rectangle([ox, oy, ox + w, oy + 80], 34, fill=(238, 240, 244))
    d.rectangle([ox, oy + 50, ox + w, oy + 80], fill=(238, 240, 244))
    for i, col in enumerate([(255, 95, 87), (254, 188, 46), (40, 200, 64)]):
        d.ellipse([ox + 28 + i * 34, oy + 28, ox + 50 + i * 34, oy + 50], fill=col)
    d.rounded_rectangle([ox + 150, oy + 18, ox + w - 30, oy + 62], 22, fill=(255, 255, 255))
    shown = url if t_type is None else url[:int(clamp((t - t_type) / 1.2) * len(url))]
    d.text((ox + 175, oy + 40), shown, font=font(FM, 30), fill=(60, 64, 72), anchor="lm")
    # sello «recreación»
    d.rounded_rectangle([ox + w - 210, oy + h - 60, ox + w - 20, oy + h - 20], 20, fill=(245, 246, 248))
    d.text((ox + w - 115, oy + h - 40), "Recreación", font=font(FM, 24), fill=(140, 146, 156), anchor="mm")
    return im, d, ox, oy + 80


def field(d, x, y, w, label, value, active=False):
    d.text((x, y), label, font=font(FS, 30), fill=(90, 96, 106))
    d.rounded_rectangle([x, y + 44, x + w, y + 124], 18, fill=(248, 249, 251), outline=ACC if active else (220, 224, 230), width=4 if active else 2)
    d.text((x + 24, y + 84), value, font=font(FM, 38), fill=DARK, anchor="lm")


def typed(txt, t, t0, dur=0.9):
    return txt[:int(clamp((t - t0) / dur) * len(txt))]


def oa_logo(size):
    return icon("lob:openai", size, DARK)


# ---------- escenas ----------
H1 = rich_text("¿Sabías que ya puedes anunciarte *DENTRO* de ChatGPT?", 110)
H1b = rich_text("Te enseño cómo se hace 👇".replace(" 👇", ""), 76, path=FB, color=MUTED)
CHG = chip(oa_logo(96), "ChatGPT")


def t1(c, t, d):
    appear(c, CHG, W / 2, 420, t, 0.0, kind="pop")
    # pequeño temblor del chip al decir DENTRO
    appear(c, H1, W / 2, 860, t, 0.25)
    appear(c, H1b, W / 2, 1300, t, 3.4)
    if t > 3.9:
        a = Image.new("RGBA", (80, 100), (0, 0, 0, 0))
        ImageDraw.Draw(a).polygon([(10, 20), (70, 20), (40, 80)], fill=LIME)
        paste(c, a, W / 2, 1430 + 18 * math.sin(t * 8), 1.0)


B1 = badge(1, "Crea tu cuenta")


def t2(c, t, d):
    appear(c, B1, W / 2, 360, t, 0.0, kind="pop")
    win, dr, ox, oy = window(900, 760, "ads.openai.com", 0.4, t)
    lg = oa_logo(90)
    win.alpha_composite(lg, (ox + 405, oy + 90))
    dr.text((ox + 450, oy + 230), "Ads Manager", font=font(FX, 64), fill=DARK, anchor="mm")
    dr.text((ox + 450, oy + 300), "Anúnciate en ChatGPT", font=font(FM, 34), fill=(110, 116, 126), anchor="mm")
    pressed = t > 2.9
    dr.rounded_rectangle([ox + 250, oy + 390, ox + 650, oy + 480], 45, fill=DARK if not pressed else ACC)
    dr.text((ox + 450, oy + 435), "Crear cuenta", font=font(FB, 40), fill=INK, anchor="mm")
    appear(c, win, W / 2, 1000, t, 0.15)
    cursor(c, [(1.0, 900, 1500, False), (2.6, 560, 1130, False), (2.9, 560, 1130, True)], t)


B2 = badge(2, "La campaña")


def t3(c, t, d):
    appear(c, B2, W / 2, 330, t, 0.0, kind="pop")
    win, dr, ox, oy = window(900, 1000, "ads.openai.com/campaigns/new")
    x = ox + 60
    field(dr, x, oy + 50, 780, "Nombre de la campaña", typed("Climatización Córdoba", t, 2.3, 1.0), 2.2 < t < 3.4)
    field(dr, x, oy + 220, 780, "Presupuesto diario", typed("15 €", t, 3.6, 0.6), 3.5 < t < 5.3)
    if t > 3.9:
        dr.text((x + 780, oy + 230), "mínimo 15 €", font=font(FM, 26), fill=ACC, anchor="ra")
    dr.text((x, oy + 400), "Objetivo", font=font(FS, 30), fill=(90, 96, 106))
    opts = ["Visualizaciones", "Clics", "Conversiones"]
    ts = [6.5, 7.4, 8.1]
    xs = x
    sel = -1
    for i, tt in enumerate(ts):
        if t >= tt:
            sel = i
    for i, o in enumerate(opts):
        f = font(FB, 32)
        w = int(f.getlength(o) + 56)
        on = i == sel
        dr.rounded_rectangle([xs, oy + 450, xs + w, oy + 530], 40, fill=ACC if on else (240, 242, 245))
        dr.text((xs + w / 2, oy + 490), o, font=f, fill=INK if on else DARK, anchor="mm")
        xs += w + 18
    dr.rounded_rectangle([x, oy + 620, x + 780, oy + 720], 50, fill=DARK)
    dr.text((x + 390, oy + 670), "Continuar", font=font(FB, 40), fill=INK, anchor="mm")
    appear(c, win, W / 2, 1080, t, 0.15)
    cursor(c, [(1.6, 900, 1600, False), (2.2, 400, 765, True), (3.5, 400, 935, True), (6.3, 330, 1205, True),
               (7.2, 560, 1205, True), (8.0, 760, 1205, True)], t)


B3 = badge(3, "Grupo de anuncios")


def t4(c, t, d):
    appear(c, B3, W / 2, 330, t, 0.0, kind="pop")
    win, dr, ox, oy = window(900, 900, "ads.openai.com/ad-groups/new")
    x = ox + 60
    dr.text((x, oy + 50), "¿De qué va tu negocio?", font=font(FS, 32), fill=(90, 96, 106))
    dr.rounded_rectangle([x, oy + 100, x + 780, oy + 380], 22, fill=(248, 249, 251), outline=ACC, width=4)
    txt = typed("Reparación e instalación de aire acondicionado en Córdoba. Servicio urgente en 24 h.", t, 2.4, 1.8)
    lines = wrap(txt, font(FM, 36), 720)
    for i, l in enumerate(lines):
        dr.text((x + 28, oy + 130 + i * 52), l, font=font(FM, 36), fill=DARK)
    tags = ["climatización", "reparación", "Córdoba", "urgente"]
    xs = x
    for i, tg in enumerate(tags):
        if t > 3.0 + i * 0.3:
            f = font(FB, 30)
            w = int(f.getlength(tg) + 50)
            dr.rounded_rectangle([xs, oy + 430, xs + w, oy + 494], 32, fill=(220, 244, 236))
            dr.text((xs + w / 2, oy + 462), tg, font=f, fill=ACC, anchor="mm")
            xs += w + 14
    appear(c, win, W / 2, 1060, t, 0.15)


B4 = badge(4, "El anuncio")


def ad_preview(t, base):
    """tarjeta de anuncio que se va construyendo"""
    w, h = 820, 420
    im = rounded(w, h, 30, (255, 255, 255, 255))
    d = ImageDraw.Draw(im)
    ox, oy = 40, 40
    d.text((ox + 30, oy + 36), "Patrocinado", font=font(FM, 26), fill=(130, 136, 146), anchor="lm")
    if t > base[0]:
        d.rounded_rectangle([ox + 30, oy + 70, ox + 110, oy + 150], 18, fill=(37, 99, 235))
        d.text((ox + 70, oy + 110), "C", font=font(FX, 50), fill=INK, anchor="mm")
        d.text((ox + 130, oy + 92), "ClimaFrío Córdoba", font=font(FB, 30), fill=(90, 96, 106), anchor="lm")
    if t > base[1]:
        d.text((ox + 130, oy + 135), typed("Reparamos tu aire hoy", t, base[1], 0.5), font=font(FX, 40), fill=DARK, anchor="lm")
    if t > base[2]:
        d.text((ox + 30, oy + 200), typed("Técnicos en 24 h · Presupuesto sin compromiso", t, base[2], 0.6), font=font(FM, 30), fill=(80, 86, 96), anchor="lm")
    if t > base[3]:
        p = ease(prog(t, base[3], 0.4))
        d.rounded_rectangle([ox + 30, oy + 245, ox + 30 + int(500 * p), oy + 360], 20, fill=(200, 225, 250))
        if p > 0.9:
            d.text((ox + 280, oy + 302), "Imagen", font=font(FM, 28), fill=(80, 120, 180), anchor="mm")
    if t > base[4]:
        d.rounded_rectangle([ox + 560, oy + 290, ox + 790, oy + 350], 30, fill=LIME)
        d.text((ox + 675, oy + 320), "Visitar web", font=font(FB, 28), fill=DARK, anchor="mm")
    return im


def t5(c, t, d):
    appear(c, B4, W / 2, 330, t, 0.0, kind="pop")
    labels = [("Logo", 2.2), ("Título", 2.7), ("Texto", 3.3), ("Imagen", 3.9), ("Tu web", 4.9)]
    for i, (lb, tt) in enumerate(labels):
        f = font(FB, 36)
        w = int(f.getlength(lb) + 60)
        im = Image.new("RGBA", (w + 20, 90), (0, 0, 0, 0))
        dd = ImageDraw.Draw(im)
        dd.rounded_rectangle([10, 10, 10 + w, 80], 35, fill=LIME)
        dd.text((10 + w / 2, 45), lb, font=f, fill=DARK, anchor="mm")
        pos = [(250, 600), (540, 600), (830, 600), (395, 710), (685, 710)][i]
        appear(c, im, pos[0], pos[1], t, tt, kind="pop")
    appear(c, ad_preview(t, [2.2, 2.7, 3.3, 3.9, 4.9]), W / 2, 1120, t, 0.4)
    lbl = rich_text("Vista previa en tiempo real", 40, path=FS, color=MUTED)
    appear(c, lbl, W / 2, 1400, t, 1.0)


R1 = rich_text("OpenAI lo revisa…", 100)
R2 = rich_text("*¡Y listo!*", 160)


def t6(c, t, d):
    appear(c, R1, W / 2, 640, t, 0.1)
    cx, cy = W / 2, 1000
    if t < 1.75:
        sp = Image.new("RGBA", (240, 240), (0, 0, 0, 0))
        dd = ImageDraw.Draw(sp)
        for k in range(12):
            a = k * math.pi / 6 + t * 7
            dd.line([120 + math.cos(a) * 60, 120 + math.sin(a) * 60, 120 + math.cos(a) * 100, 120 + math.sin(a) * 100],
                    fill=(255, 255, 255, int(255 * k / 12)), width=12)
        paste(c, sp, cx, cy, ease(prog(t, 0.2)))
    else:
        p = back(prog(t, 1.75, 0.35))
        ck = Image.new("RGBA", (260, 260), (0, 0, 0, 0))
        dd = ImageDraw.Draw(ck)
        dd.ellipse([10, 10, 250, 250], fill=LIME)
        dd.line([(70, 135), (115, 180), (195, 85)], fill=DARK, width=26, joint="curve")
        paste(c, ck, cx, cy, ease(prog(t, 1.75, 0.2)), 0.5 + 0.5 * p)
        appear(c, R2, W / 2, 1280, t, 1.8, kind="pop")


Q1 = rich_text("¿Y cómo se ve?", 130)


def chat_mock(t):
    w, h = 940, 1180
    im = rounded(w, h, 40, (33, 33, 33, 255))
    d = ImageDraw.Draw(im)
    ox, oy = 40, 40
    d.text((ox + w / 2, oy + 60), "ChatGPT", font=font(FB, 38), fill=INK, anchor="mm")
    q = "¿Quién me arregla el aire acondicionado en Córdoba?"
    if t > 1.5:
        f = font(FM, 34)
        lines = wrap(q, f, 560)
        bh = 52 * len(lines) + 50
        d.rounded_rectangle([ox + w - 660, oy + 140, ox + w - 40, oy + 140 + bh], 36, fill=(48, 48, 48))
        for i, l in enumerate(lines):
            d.text((ox + w - 630, oy + 165 + i * 52), l, font=f, fill=INK)
    if t > 2.3:
        ans = ["Aquí tienes algunas opciones para reparar", "tu aire acondicionado en Córdoba: revisa", "reseñas, tiempos de respuesta y si dan", "presupuesto sin compromiso…"]
        n = int(clamp((t - 2.3) / 1.2) * 4 + 0.999)
        for i in range(n):
            d.text((ox + 50, oy + 330 + i * 52), ans[i], font=font(FM, 33), fill=(220, 220, 220))
    return im


def t7(c, t, d):
    if t < 1.5:
        appear(c, Q1, W / 2, 900, t, 0.05, kind="pop")
        return
    tt = t - 1.4
    paste(c, chat_mock(tt), W / 2, 1000, ease(prog(tt, 0, 0.3)))
    if tt > 4.0:
        p = ease(prog(tt, 4.0, 0.45))
        card = ad_preview(99, [0, 0, 0, 0, 0])
        paste(c, card, W / 2, 1330 + (1 - p) * 300, p, 0.95 + 0.08 * back(prog(tt, 4.0, 0.5)))
        # flecha y etiqueta
        if tt > 4.6:
            lab = S.pill("Tu anuncio")
            appear(c, lab, W / 2, 1640, tt, 4.6, kind="pop")


E1 = rich_text("Ahora mismo hay *muy poca competencia*…", 104)
E2 = rich_text("Guárdate este vídeo para cuando lo montes", 64, path=FB, color=INK)


def bookmark():
    im = Image.new("RGBA", (200, 240), (0, 0, 0, 0))
    ImageDraw.Draw(im).polygon([(30, 10), (170, 10), (170, 230), (100, 170), (30, 230)], fill=LIME)
    return im


BM = bookmark()
SLG = rich_text("Automatiza. Aparece. *Crece.*", 54, path=FB)


def t8(c, t, d):
    appear(c, E1, W / 2, 700, t, 0.15)
    appear(c, BM, W / 2, 1060, t, 2.8, kind="pop")
    appear(c, E2, W / 2, 1290, t, 3.0)
    appear(c, SLG, W / 2, 1560, t, 5.1)


SC = [(0, 6.65, t1), (6.65, 10.7, t2), (10.7, 19.85, t3), (19.85, 24.45, t4), (24.45, 30.0, t5),
      (30.0, 32.5, t6), (32.5, 39.5, t7), (39.5, 46.2, t8)]
V = DynVideo("tut", "audio/tut.mp3", SC, 46.2)
SFX = [s for (s, e, f) in SC[1:]]  # golpes de corte

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for tt in [2.5, 5.5, 9.8, 18.9, 23.8, 29.6, 32.2, 38.8, 45.5]:
            V.frame(tt).save(f"stills/tut_{tt}.jpg", quality=85)
    else:
        for i in range(len(SC)):
            print(V.render_scene(i, "out"))
