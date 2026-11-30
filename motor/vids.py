import sys
from lib import *
import geo as G
import seo as S

ICON = 96
mk = lambda key, lab, col=None: chip(icon(key, ICON, col), lab)


def slogan(offs):
    def f(c, t, d):
        appear(c, G.W1, W / 2, 870, t, offs[0], kind="pop")
        appear(c, G.W2, W / 2, 1070, t, offs[1], kind="pop")
        appear(c, G.W3, W / 2, 1270, t, offs[2], kind="pop")
    return f


def cta(sub):
    SUBI = rich_text(sub, 60, path=FB, color=INK)

    def f(c, t, d):
        appear(c, G.MARK, W / 2, 700, t, 0.0, kind="pop")
        appear(c, G.URL, W / 2, 960, t, 0.3)
        appear(c, SUBI, W / 2, 1090, t, 0.55)
        pulse = 1 + 0.04 * math.sin(max(0, t - 1.0) * 5)
        paste(c, G.BTN, W / 2, 1300, ease(prog(t, 0.8)), (0.7 + 0.3 * back(prog(t, 0.8))) * pulse)
    return f


# ======================= PUBLICIDAD =======================
A1 = rich_text("¿Pagas publicidad y *no sabes si te trae clientes?*", 92)
A1c = [mk("sim:googleads", "Google Ads", (66, 133, 244)), mk("lob:meta-color", "Meta Ads")]


def a1(c, t, d):
    appear(c, A1, W / 2, 720, t, 0.0)
    for i, ch in enumerate(A1c):
        appear(c, ch, W / 2, 1060 + i * 190, t, 0.6 + i * 0.4, kind="pop")


A2 = rich_text("Eso es *tirar el dinero*", 120, color=INK, hl=(255, 90, 90))


def coin(size):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([0, 0, size - 1, size - 1], fill=(250, 204, 21), outline=(202, 138, 4), width=6)
    d.text((size / 2, size / 2), "€", font=font(FX, int(size * 0.6)), fill=(161, 98, 7), anchor="mm")
    return im


COIN = coin(110)


def a2(c, t, d):
    random_xs = [140, 330, 520, 720, 900, 240, 620, 840]
    for i, x in enumerate(random_xs):
        y = -150 + ((t * 900 + i * 260) % 2300)
        paste(c, COIN.rotate((t * 200 + i * 40) % 360), x, y, 0.85)
    appear(c, A2, W / 2, 960, t, 0.0, kind="pop")


A3 = rich_text("Creamos y gestionamos *tus campañas*", 88)
A3c = [mk("sim:googleads", "Google Ads", (66, 133, 244)), mk("lob:meta-color", "Meta Ads"),
       mk("sim:instagram", "Instagram", (225, 48, 108)), mk("sim:facebook", "Facebook", (24, 119, 242))]


def a3(c, t, d):
    appear(c, A3, W / 2, 520, t, 0.0)
    for i, ch in enumerate(A3c):
        appear(c, ch, W / 2 + (-80 if i % 2 == 0 else 80), 820 + i * 180, t, 0.5 + i * 0.8, kind="pop")


A4 = rich_text("con objetivos claros", 80, color=MUTED)
A4p = [S.pill("Llamadas"), S.pill("Mensajes"), S.pill("Ventas")]


def a4(c, t, d):
    appear(c, A4, W / 2, 640, t, 0.0)
    for i, p in enumerate(A4p):
        appear(c, p, W / 2, 880 + i * 200, t, 0.15 + i * 0.6, kind="pop")


A5 = rich_text("Medimos *cada euro*", 104)


def dash(t):
    w, h = 860, 640
    im = rounded(w, h, 40, (255, 255, 255, 255))
    d = ImageDraw.Draw(im)
    d.text((40 + 50, 40 + 60), "Rendimiento de campaña", font=font(FB, 40), fill=DARK, anchor="lm")
    vals = [0.25, 0.35, 0.3, 0.5, 0.62, 0.78, 0.95]
    bw = 80
    for i, v in enumerate(vals):
        p = ease(prog(t, 0.3 + i * 0.12, 0.5))
        bh = 400 * v * p
        x = 40 + 70 + i * 105
        col = LIME if i == len(vals) - 1 else (37, 99, 235)
        d.rounded_rectangle([x, 40 + 580 - bh, x + bw, 40 + 580], 12, fill=col)
    roi = int(ease(prog(t, 0.5, 1.6)) * 100)
    d.text((40 + w - 50, 40 + 60), f"+{roi}% clics", font=font(FB, 40), fill=(22, 163, 74), anchor="rm")
    return im


def a5(c, t, d):
    appear(c, A5, W / 2, 470, t, 0.0)
    p = ease(prog(t, 0.1, 0.45))
    paste(c, dash(t), W / 2, 1050, p, dy=(1 - p) * 80)


ADS = Video("ads", "audio/ads.mp3", [(0, 3.5, a1), (3.5, 5.4, a2), (5.4, 10.9, a3), (10.9, 13.3, a4),
                                    (13.3, 16.8, a5), (16.8, 19.8, slogan((0.23, 1.32, 2.28))),
                                    (19.8, 24.8, cta("y haz que tu publicidad *rinda*"))], 24.8)

# ======================= IA =======================
I1 = rich_text("¿Cuántas horas pierdes *cada semana* en…", 90)
I1p = [S.pill("Presupuestos"), S.pill("Correos"), S.pill("Tareas repetitivas")]


def i1(c, t, d):
    appear(c, I1, W / 2, 560, t, 0.0)
    for i, p in enumerate(I1p):
        appear(c, p, W / 2, 870 + i * 200, t, 1.6 + i * 0.75, kind="pop")


I2 = rich_text("La IA puede *hacerlo por ti*", 110)
I2c = [mk("lob:claude-color", "Claude"), mk("lob:openai", "ChatGPT", DARK), mk("lob:gemini-color", "Gemini")]


def i2(c, t, d):
    appear(c, I2, W / 2, 560, t, 0.0)
    for i, ch in enumerate(I2c):
        appear(c, ch, W / 2, 880 + i * 190, t, 0.4 + i * 0.5, kind="pop")


I3 = rich_text("Proyectos de IA y *automatizaciones a medida*", 88)
I3c = [mk("sim:zapier", "Zapier", (255, 79, 0)), mk("sim:gmail", "Gmail", (234, 67, 53)),
       mk("sim:whatsapp", "WhatsApp", (37, 211, 102)), mk("sim:googlesheets", "Sheets", (15, 157, 88))]


def i3(c, t, d):
    appear(c, I3, W / 2, 520, t, 0.0)
    for i, ch in enumerate(I3c):
        appear(c, ch, W / 2 + (-80 if i % 2 == 0 else 80), 820 + i * 180, t, 0.5 + i * 0.65, kind="pop")


IB_user = bubble("Hola, ¿tenéis cita para mañana?", "user", w=700)
IB_ai = bubble("¡Claro! Te queda libre a las 10:30. ¿Te la reservo?", "ai", w=760)
I4t = rich_text("Asistentes que *responden a tus clientes*", 70, path=FB)
I4b = rich_text("Informes automáticos", 70, path=FB)
I4c = rich_text("*24/7*", 300)
I4d = rich_text("procesos que funcionan solos", 64, path=FB, color=MUTED)


def i4(c, t, d):
    # 0-2.6 asistente, 2.6-4.3 informe, 4.3-6.8 24/7
    if t < 2.7:
        appear(c, I4t, W / 2, 480, t, 0.0, out=2.45)
        appear(c, IB_user, W / 2 + 70, 820, t, 0.2, out=2.45)
        appear(c, IB_ai, W / 2 - 50, 1080, t, 0.9, out=2.45)
    elif t < 4.4:
        appear(c, I4b, W / 2, 480, t, 2.7, out=4.15)
        p = ease(prog(t, 2.75, 0.4)) * (1 - ease(prog(t, 4.15, 0.25)))
        paste(c, dash(t - 2.7), W / 2, 1000, p, dy=(1 - p) * 60)
    else:
        appear(c, I4c, W / 2, 850, t, 4.4, kind="pop")
        appear(c, I4d, W / 2, 1120, t, 4.8)


IA = Video("ia", "audio/ia.mp3", [(0, 5.4, i1), (5.4, 8.4, i2), (8.4, 12.8, i3), (12.8, 19.6, i4),
                                  (19.6, 22.6, slogan((0.22, 1.32, 2.32))),
                                  (22.6, 27.4, cta("y *recupera tu tiempo*"))], 27.4)

# ======================= WEBS =======================
W1a = rich_text("Tu web es tu *mejor comercial*…", 100)
W1b = rich_text("…o tu *peor carta de presentación*", 100, hl=(255, 90, 90))


def w1(c, t, d):
    appear(c, W1a, W / 2, 760, t, 0.0, out=2.1)
    appear(c, W1b, W / 2, 900, t, 2.3, kind="pop")


def phone(t, mode):
    w, h = 520, 1000
    im = rounded(w, h, 70, (20, 22, 27, 255))
    d = ImageDraw.Draw(im)
    ox, oy = 40, 40
    d.rounded_rectangle([ox + 22, oy + 22, ox + w - 22, oy + h - 22], 54, fill=(248, 249, 251))
    if mode == "slow":
        cx, cy = ox + w / 2, oy + h / 2 - 40
        for k in range(12):
            a = k * math.pi / 6 + t * 6
            al = int(255 * ((k / 12)))
            d.line([cx + math.cos(a) * 40, cy + math.sin(a) * 40, cx + math.cos(a) * 75, cy + math.sin(a) * 75],
                   fill=(150, 156, 166, al), width=10)
        d.text((cx, cy + 140), "Cargando…", font=font(FM, 40), fill=(120, 126, 136), anchor="mm")
        d.text((cx, cy + 200), f"{t:0.1f} s", font=font(FB, 48), fill=(220, 60, 60), anchor="mm")
    else:
        p = ease(prog(t, 0.2, 0.5))
        d.rounded_rectangle([ox + 22, oy + 22, ox + w - 22, oy + 330], 54, fill=DARK)
        d.rectangle([ox + 22, oy + 200, ox + w - 22, oy + 330], fill=DARK)
        d.text((ox + 70, oy + 150), "Tu negocio", font=font(FX, 52), fill=INK, anchor="lm")
        d.text((ox + 70, oy + 220), "Rápida · Moderna", font=font(FM, 32), fill=LIME, anchor="lm")
        for k in range(3):
            y = oy + 380 + k * 150
            a = int(255 * ease(prog(t, 0.3 + k * 0.2, 0.4)))
            d.rounded_rectangle([ox + 60, y, ox + w - 60, y + 120], 24, fill=(230, 234, 240, a))
        d.rounded_rectangle([ox + 60, oy + h - 170, ox + w - 60, oy + h - 70], 50, fill=LIME)
        d.text((ox + w / 2, oy + h - 120), "Llamar ahora", font=font(FB, 40), fill=DARK, anchor="mm")
        d.text((ox + w / 2, oy + 60), "0,8 s", font=font(FB, 30), fill=(22, 163, 74), anchor="mm")
    return im


W2 = rich_text("Si tarda en cargar… *el cliente se va*", 80, hl=(255, 90, 90))


def w2(c, t, d):
    appear(c, W2, W / 2, 400, t, 0.0)
    p = ease(prog(t, 0.1, 0.4))
    paste(c, phone(t, "slow"), W / 2, 1150, p, 0.9, dy=(1 - p) * 80)


W3 = rich_text("Webs *rápidas y modernas*", 92)
W3s = rich_text("preparadas para Google y la IA", 54, path=FB, color=MUTED)
W3c = [chip(icon("lob:google-color", 64), "Google", h=100, size=40), chip(icon("lob:openai", 64, DARK), "ChatGPT", h=100, size=40)]


def w3(c, t, d):
    appear(c, W3, W / 2, 300, t, 0.0)
    appear(c, W3s, W / 2, 500, t, 2.5)
    p = ease(prog(t, 0.2, 0.4))
    paste(c, phone(t, "fast"), W / 2, 1110, p, 0.82, dy=(1 - p) * 80)
    appear(c, W3c[0], 200, 900, t, 2.8, kind="pop")
    appear(c, W3c[1], 880, 1250, t, 3.3, kind="pop")


W4 = rich_text("pensadas para que", 80, color=MUTED)
W4p = [S.pill("Te llamen"), S.pill("Te escriban")]
W4w = mk("sim:whatsapp", "WhatsApp", (37, 211, 102))


def w4(c, t, d):
    appear(c, W4, W / 2, 640, t, 0.0)
    for i, p in enumerate(W4p):
        appear(c, p, W / 2, 880 + i * 200, t, 0.2 + i * 0.6, kind="pop")
    appear(c, W4w, W / 2, 1320, t, 1.3, kind="pop")


WEB = Video("web", "audio/web.mp3", [(0, 4.6, w1), (4.6, 8.9, w2), (8.9, 15.0, w3), (15.0, 17.6, w4),
                                     (17.6, 20.7, slogan((0.3, 1.42, 2.41))),
                                     (20.7, 25.6, cta("y estrena la web *que mereces*"))], 25.6)

VIDS = {"ads": ADS, "ia": IA, "web": WEB}

if __name__ == "__main__":
    v = VIDS[sys.argv[1]]
    if sys.argv[2] == "stills":
        for (s, e, _) in v.scenes:
            tt = round(min(e - 0.3, s + (e - s) * 0.8), 2)
            v.frame(tt).save(f"stills/{v.name}_{tt}.jpg", quality=85)
    else:
        for i in range(len(v.scenes)):
            print(v.render_scene(i, "out"))
