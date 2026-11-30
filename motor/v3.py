import sys, numpy as np
from lib import *
import geo as G, seo as S, vids as V

def warp(fn, old, new):
    def f(c, t, d):
        return fn(c, float(np.interp(t, new, old)), d)
    return f

GEO = Video("geo3", "audio/geo3.mp3", [
    (0, 6.6, warp(G.s1, [0, 2.9, 3.0, 5.5], [0, 3.6, 3.8, 6.6])),
    (6.6, 12.8, warp(G.s2, [0, 3.2, 3.4, 3.7, 5.4], [0.2, 2.8, 2.9, 4.9, 6.2])),
    (12.8, 15.0, warp(G.s3, [0, 1.95], [0.2, 2.2])),
    (15.0, 19.6, warp(G.s4, [0, 5], [0, 4.6])),
    (19.6, 22.5, warp(G.s5, [0, 2.7], [0, 2.9])),
    (22.5, 25.4, warp(G.s6, [0, 1.2, 2.2, 3.0], [0.1, 1.1, 2.05, 2.9])),
    (25.4, 29.6, G.s7)], 29.6)

SEO = Video("seo3", "audio/seo3.mp3", [
    (0, 6.4, warp(S.s1, [0, 0.3, 1.7, 2.6, 5.6], [0, 0.3, 2.0, 3.1, 6.4])),
    (6.4, 10.5, warp(S.s2, [0, 4.95], [0, 4.1])),
    (10.5, 16.0, S.s3),
    (16.0, 19.4, warp(S.s4, [0, 3.2], [0.1, 3.3])),
    (19.4, 22.4, warp(S.s5, [0, 0.25, 1.45, 2.5, 3.15], [0, 0.19, 1.31, 2.29, 3.0])),
    (22.4, 27.2, S.s6)], 27.2)

IA = Video("ia3", "audio/ia3.mp3", [
    (0, 8.4, warp(V.i1, [0, 1.6, 3.1, 5.4], [0.3, 3.3, 5.0, 8.4])),
    (8.4, 11.5, warp(V.i2, [0, 3], [0.2, 3.1])),
    (11.5, 15.6, warp(V.i3, [0, 4.4], [0, 4.1])),
    (15.6, 23.0, warp(V.i4, [0, 2.7, 4.4, 6.8], [0, 2.1, 3.9, 7.4])),
    (23.0, 26.0, V.slogan((0.22, 1.32, 2.32))),
    (26.0, 30.6, V.cta("y *recupera tu tiempo*"))], 30.6)

ADS = Video("ads3", "audio/ads3.mp3", [
    (0, 4.1, warp(V.a1, [0, 3.5], [0, 4.1])),
    (4.1, 6.0, warp(V.a2, [0, 1.9], [0.2, 1.9])),
    (6.0, 11.5, V.a3),
    (11.5, 13.9, warp(V.a4, [0, 2.4], [0.1, 2.4])),
    (13.9, 17.6, warp(V.a5, [0, 3.5], [0, 3.7])),
    (17.6, 20.45, warp(V.slogan((0.23, 1.32, 2.28)), [0, 0.23, 1.32, 2.28, 3.0], [0, 0.21, 1.24, 2.17, 2.85])),
    (20.45, 25.0, V.cta("y haz que tu publicidad *rinda*"))], 25.0)

WEB = Video("web3", "audio/web3.mp3", [
    (0, 4.9, warp(V.w1, [0, 2.1, 2.3, 4.6], [0, 2.3, 2.6, 4.9])),
    (4.9, 9.0, warp(V.w2, [0, 4.3], [0.1, 4.1])),
    (9.0, 14.9, warp(V.w3, [0, 6.1], [0, 5.9])),
    (14.9, 17.45, warp(V.w4, [0, 2.6], [0.1, 2.55])),
    (17.45, 20.2, warp(V.slogan((0.3, 1.42, 2.41)), [0, 0.3, 1.42, 2.41, 3.1], [0, 0.19, 1.23, 2.08, 2.75])),
    (20.2, 25.0, V.cta("y estrena la web *que mereces*"))], 25.0)

# ---------------- ChatGPT Ads ----------------
TAG = S.pill("¡Atención!")
C1 = rich_text("Ya puedes anunciarte en *ChatGPT*", 120)
CH = chip(icon("lob:openai", 96, DARK), "ChatGPT Ads")

def c1(c, t, d):
    appear(c, TAG, W / 2, 560, t, 0.0, kind="pop")
    appear(c, C1, W / 2, 860, t, 1.1)
    appear(c, CH, W / 2, 1180, t, 2.2, kind="pop")

C2 = rich_text("Sí, sí… *DENTRO* de ChatGPT", 92)
QB = bubble("¿Dónde arreglo el aire acondicionado en Córdoba?", "user", w=760)

def adcard():
    w, h = 820, 300
    im = rounded(w, h, 36, (255, 255, 255, 255))
    d = ImageDraw.Draw(im)
    d.text((40 + 40, 40 + 46), "Patrocinado", font=font(FM, 32), fill=(120, 126, 136), anchor="lm")
    d.text((40 + 40, 40 + 115), "Tu negocio aquí", font=font(FX, 56), fill=DARK, anchor="lm")
    d.text((40 + 40, 40 + 180), "Reparación de climatización · Córdoba", font=font(FM, 34), fill=(90, 96, 106), anchor="lm")
    d.rounded_rectangle([40 + w - 260, 40 + 210, 40 + w - 40, 40 + 270], 30, fill=LIME)
    d.text((40 + w - 150, 40 + 240), "Visitar", font=font(FB, 32), fill=DARK, anchor="mm")
    return im
AD = adcard()
LBL = chip(icon("lob:openai", 64, DARK), "ChatGPT", h=100, size=40)

def c2(c, t, d):
    appear(c, C2, W / 2, 380, t, 0.0)
    appear(c, LBL, W / 2, 560, t, 0.1, kind="pop")
    appear(c, QB, W / 2 + 60, 790, t, 0.3)
    appear(c, AD, W / 2 - 20, 1120, t, 1.0, kind="pop")

C3 = rich_text("Desde agosto, ya funciona en *España*", 96)
C3b = S.pill("Cualquier negocio")
C3c = rich_text("puede crear sus propias campañas", 60, path=FB, color=MUTED)
C3d = chip(icon("lob:openai", 96, DARK), "Gestor de anuncios")

def c3(c, t, d):
    appear(c, C3, W / 2, 560, t, 0.2)
    appear(c, C3b, W / 2, 860, t, 3.3, kind="pop")
    appear(c, C3c, W / 2, 1010, t, 3.6)
    appear(c, C3d, W / 2, 1220, t, 4.2, kind="pop")

C4 = rich_text("Aparecen justo cuando la gente…", 88)
C4p = [S.pill("Busca"), S.pill("Compara"), S.pill("Decide qué comprar")]

def c4(c, t, d):
    appear(c, C4, W / 2, 560, t, 0.1)
    for i, (p, tt) in enumerate(zip(C4p, [0.6, 2.2, 3.9])):
        appear(c, p, W / 2, 860 + i * 200, t, tt, kind="pop")

C5 = rich_text("¿Quieres ser de los *PRIMEROS* de tu sector?", 116)
C5b = rich_text("en anunciarte en ChatGPT", 60, path=FB, color=MUTED)

def c5(c, t, d):
    appear(c, C5, W / 2, 820, t, 0.15, kind="pop")
    appear(c, C5b, W / 2, 1150, t, 1.6)
    appear(c, CH, W / 2, 1340, t, 2.2, kind="pop")

CG = Video("cgpt", "audio/cgpt.mp3", [(0, 4.0, c1), (4.0, 6.6, c2), (6.6, 12.9, c3), (12.9, 18.4, c4),
                                     (18.4, 22.2, c5), (22.2, 27.0, V.cta("y te ayudamos a *montarlo*"))], 27.0)

ALL = {"geo3": GEO, "seo3": SEO, "ia3": IA, "ads3": ADS, "web3": WEB, "cgpt": CG}
if __name__ == "__main__":
    which = sys.argv[1:] or list(ALL)
    if which[0] == "stills":
        v = CG
        for (s, e, _) in v.scenes:
            tt = round(min(e - 0.3, s + (e - s) * 0.85), 2)
            v.frame(tt).save(f"stills/cg_{tt}.jpg", quality=85)
    else:
        for k in which:
            v = ALL[k]
            for i in range(len(v.scenes)):
                v.render_scene(i, "out")
            print(k)
