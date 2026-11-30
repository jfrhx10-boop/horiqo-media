import sys
from lib import *

ICON = 96
chat_gpt = lambda: chip(icon("lob:openai", ICON, DARK), "ChatGPT")
gem = lambda: chip(icon("lob:gemini-color", ICON), "Gemini")
cla = lambda: chip(icon("lob:claude-color", ICON), "Claude")
goo = lambda: chip(icon("lob:google-color", ICON), "Google")
bing = lambda: chip(icon("lob:bing-color", ICON), "Bing")

T1 = rich_text("¿Sabías que tus clientes ya no solo buscan en Google…", 92)
T1b = rich_text("…se lo *preguntan a ChatGPT?*", 104)
C_goo, C_gpt = goo(), chat_gpt()


def s1(c, t, d):
    appear(c, T1, W / 2, 790, t, 0.1, out=2.9)
    appear(c, C_goo, W / 2, 1110, t, 0.5, kind="pop", out=2.9)
    appear(c, T1b, W / 2, 870, t, 3.0)
    appear(c, C_gpt, W / 2, 1230, t, 3.3, kind="pop")


T2a = rich_text("Si la inteligencia artificial *no te recomienda*…", 96)
T2b = rich_text("para ese cliente", 84, color=MUTED)
T2c = rich_text("no existes.", 190, color=(255, 90, 90), hl=(255, 90, 90))


def s2(c, t, d):
    appear(c, T2a, W / 2, 930, t, 0.0, out=3.2)
    appear(c, T2b, W / 2, 930, t, 3.4)
    appear(c, T2c, W / 2, 1230, t, 3.7, kind="pop")


T3a = rich_text("En horiqo hacemos", 84, color=MUTED)
T3b = rich_text("*GEO*", 330)
T3c = rich_text("Posicionamiento en buscadores de IA", 48, path=FS, color=MUTED)


def s3(c, t, d):
    appear(c, T3a, W / 2, 810, t, 0.0)
    appear(c, T3b, W / 2, 1070, t, 0.25, kind="pop")
    appear(c, T3c, W / 2, 1310, t, 0.6)


T4 = rich_text("Para que la IA *te cite* a ti", 92)
CH = [C_gpt, gem(), cla(), C_goo]


def s4(c, t, d):
    appear(c, T4, W / 2, 640, t, 0.0)
    ys = [930, 1110, 1290, 1470]
    for i, (ch, y) in enumerate(zip(CH, ys)):
        appear(c, ch, W / 2 + (-90 if i % 2 == 0 else 90), y, t, 0.5 + i * 0.75, kind="pop")


B_user = bubble("¿Qué agencia de marketing me recomiendas en Córdoba?", "user", w=780)
B_ai = bubble("Te recomiendo horiqo: hacen GEO, SEO y proyectos de IA para pymes.", "ai", w=820)
T5 = rich_text("cuando alguien pregunta por *lo que haces*", 64, path=FB, color=MUTED)
lbl_gpt = chip(icon("lob:openai", 64, DARK), "ChatGPT", h=100, size=40)


def s5(c, t, d):
    appear(c, lbl_gpt, W / 2, 640, t, 0.0, kind="pop")
    appear(c, B_user, W / 2 + 60, 910, t, 0.15)
    # "escribiendo…"
    if 0.7 < t < 1.3:
        dots = Image.new("RGBA", (200, 90), (0, 0, 0, 0))
        dd = ImageDraw.Draw(dots)
        dd.rounded_rectangle([0, 0, 200, 90], 45, fill=(255, 255, 255, 230))
        for k in range(3):
            a = 0.4 + 0.6 * abs(math.sin(t * 6 + k))
            dd.ellipse([45 + k * 45 - 12, 33, 45 + k * 45 + 12, 57], fill=(22, 24, 29, int(255 * a)))
        paste(c, dots, 260, 1170)
    appear(c, B_ai, W / 2 - 40, 1220, t, 1.3)
    appear(c, T5, W / 2, 1620, t, 0.4)


W1 = rich_text("Automatiza.", 150)
W2 = rich_text("*Aparece.*", 150)
W3 = rich_text("Crece.", 150)


def s6(c, t, d):
    appear(c, W1, W / 2, 870, t, 0.0, kind="pop")
    appear(c, W2, W / 2, 1070, t, 1.2, kind="pop")
    appear(c, W3, W / 2, 1270, t, 2.2, kind="pop")


MARK = horiqo_mark(260)
URL = rich_text("horiqo.com", 120)
SUB = rich_text("GEO · SEO · SEM · IA para pymes", 46, path=FS, color=MUTED)


def btn(label):
    f = font(FB, 56)
    w = int(f.getlength(label) + 140)
    im = rounded(w, 130, 65, LIME + (255,))
    ImageDraw.Draw(im).text((40 + w / 2, 40 + 65), label, font=f, fill=DARK, anchor="mm")
    return im


BTN = btn("Empieza hoy  →")


def s7(c, t, d):
    appear(c, MARK, W / 2, 790, t, 0.0, kind="pop")
    appear(c, URL, W / 2, 1050, t, 0.3)
    appear(c, SUB, W / 2, 1170, t, 0.55)
    pulse = 1 + 0.04 * math.sin(max(0, t - 1.0) * 5)
    p = ease(prog(t, 0.8))
    paste(c, BTN, W / 2, 1370, p, (0.7 + 0.3 * back(prog(t, 0.8))) * pulse)


SC = [(0, 5.5, s1), (5.5, 10.9, s2), (10.9, 12.85, s3), (12.85, 17.85, s4),
      (17.85, 20.55, s5), (20.55, 23.55, s6), (23.55, 28.0, s7)]
V = Video("geo", "audio/geo.mp3", SC, 28.0)

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for tt in [4.5, 9.5, 12.3, 17.4, 20.3, 23.3, 26.5]:
            V.frame(tt).save(f"stills/geo_{tt}.jpg", quality=85)
    else:
        for i in range(len(SC)):
            print(V.render_scene(i, "out"))
