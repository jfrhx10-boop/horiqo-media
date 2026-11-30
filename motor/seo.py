import sys
from lib import *
import geo as G

ICON = 96


def searchbar(text, shown):
    im = rounded(900, 140, 70, (255, 255, 255, 255))
    d = ImageDraw.Draw(im)
    g = icon("lob:google-color", 64)
    im.alpha_composite(g, (40 + 40, 40 + 38))
    d.text((40 + 140, 40 + 70), text[:shown], font=font(FM, 50), fill=DARK, anchor="lm")
    if shown < len(text) or True:
        x = 40 + 140 + font(FM, 50).getlength(text[:shown]) + 6
        d.rectangle([x, 40 + 40, x + 4, 40 + 100], fill=BLUE)
    return im


Q = "restaurante cerca de mí"
T1b = rich_text("¿Sales *tú*… o sale *tu competencia?*", 96)


def s1(c, t, d):
    p = ease(prog(t, 0.0, 0.4))
    paste(c, searchbar(Q, int(clamp((t - 0.3) / 1.4) * len(Q))), W / 2, 700, p, dy=(1 - p) * 60)
    appear(c, T1b, W / 2, 1050, t, 2.6, kind="pop")


def mapcard(t):
    w, h = 900, 880
    im = rounded(w, h, 44, (236, 240, 245, 255))
    d = ImageDraw.Draw(im)
    ox, oy = 40, 40
    # calles
    for (x1, y1, x2, y2, wd) in [(0, 150, 900, 260, 26), (220, 0, 320, 420, 22), (600, 0, 520, 420, 18), (0, 340, 900, 300, 14)]:
        d.line([ox + x1, oy + y1, ox + x2, oy + y2], fill=(255, 255, 255), width=wd)
    d.rectangle([ox, oy + 400, ox + w, oy + h - 1], fill=(255, 255, 255))
    pins = [(180, 120), (470, 220), (720, 110)]
    for i, (px, py) in enumerate(pins):
        a = ease(prog(t, 0.3 + i * 0.25, 0.35))
        if a > 0:
            col = (234, 67, 53) if i else LIME
            r = 26 * (0.5 + 0.5 * back(prog(t, 0.3 + i * 0.25, 0.35)))
            d.ellipse([ox + px - r, oy + py - r - 30, ox + px + r, oy + py + r - 30], fill=col)
            d.polygon([(ox + px - r * 0.7, oy + py - 18), (ox + px + r * 0.7, oy + py - 18), (ox + px, oy + py + 14)], fill=col)
            d.text((ox + px, oy + py - 30), str(i + 1), font=font(FB, 30), fill=DARK if i == 0 else (255, 255, 255), anchor="mm")
    names = ["Tu negocio", "La competencia", "Otro competidor"]
    for i, n in enumerate(names):
        a = ease(prog(t, 1.0 + i * 0.3, 0.35))
        if a <= 0:
            continue
        y = oy + 440 + i * 140
        d.text((ox + 50, y + 20), f"{i + 1}. {n}", font=font(FB, 46), fill=DARK)
        d.text((ox + 50, y + 80), "★★★★★  4,9 · Abierto", font=font(FM, 34), fill=(245, 158, 11) if i == 0 else (130, 136, 146))
        if i < 2:
            d.line([ox + 40, y + 132, ox + w - 40, y + 132], fill=(225, 228, 234), width=2)
    return im


T2 = rich_text("Los 3 primeros del mapa *se llevan los clientes*", 76)


def s2(c, t, d):
    appear(c, T2, W / 2, 420, t, 0.0)
    p = ease(prog(t, 0.1, 0.45))
    paste(c, mapcard(t), W / 2, 1060, p, dy=(1 - p) * 80)


T3 = rich_text("En horiqo te ponemos *arriba en tu ciudad*", 84)
C3 = [chip(icon("lob:google-color", ICON), "Google Business"), chip(icon("sim:googlemaps", ICON, (52, 168, 83)), "Google Maps"),
      chip(icon("lob:bing-color", ICON), "Bing Places")]


def s3(c, t, d):
    appear(c, T3, W / 2, 560, t, 0.0)
    for i, ch in enumerate(C3):
        appear(c, ch, W / 2, 900 + i * 190, t, 0.6 + i * 0.8, kind="pop")


def pill(label):
    f = font(FB, 64)
    w = int(f.getlength(label) + 120)
    im = rounded(w, 140, 70, LIME + (255,))
    ImageDraw.Draw(im).text((40 + w / 2, 40 + 70), label, font=f, fill=DARK, anchor="mm")
    return im


P4 = [pill("★ Reseñas"), pill("Fotos reales"), pill("Info que convence")]
T4 = rich_text("con…", 84, color=MUTED)


def s4(c, t, d):
    appear(c, T4, W / 2, 620, t, 0.0)
    for i, p in enumerate(P4):
        appear(c, p, W / 2, 860 + i * 200, t, 0.2 + i * 0.75, kind="pop")


def s5(c, t, d):
    appear(c, G.W1, W / 2, 870, t, 0.25, kind="pop")
    appear(c, G.W2, W / 2, 1070, t, 1.45, kind="pop")
    appear(c, G.W3, W / 2, 1270, t, 2.5, kind="pop")


SUB2 = rich_text("y deja de ser *invisible*", 64, path=FB, color=INK)


def s6(c, t, d):
    appear(c, G.MARK, W / 2, 700, t, 0.0, kind="pop")
    appear(c, G.URL, W / 2, 960, t, 0.3)
    appear(c, SUB2, W / 2, 1090, t, 0.55)
    pulse = 1 + 0.04 * math.sin(max(0, t - 1.0) * 5)
    paste(c, G.BTN, W / 2, 1300, ease(prog(t, 0.8)), (0.7 + 0.3 * back(prog(t, 0.8))) * pulse)


SC = [(0, 5.6, s1), (5.6, 10.55, s2), (10.55, 16.0, s3), (16.0, 19.2, s4), (19.2, 22.35, s5), (22.35, 27.5, s6)]
V = Video("seo", "audio/seo.mp3", SC, 27.5)

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for tt in [1.2, 4.5, 9.5, 15.5, 18.9, 22.0, 25.5]:
            V.frame(tt).save(f"stills/seo_{tt}.jpg", quality=85)
    else:
        for i in range(len(SC)):
            print(V.render_scene(i, "out"))
