from lib import *
from PIL import ImageEnhance

LORA = "/usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf"


def lora(size):
    f = ImageFont.truetype(LORA, size)
    f.set_variation_by_axes([700])
    return f


def shadow_text(canvas, xy, text, f, fill, anchor="mm", blur=14, sh=(0, 0, 0, 150)):
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).text((xy[0], xy[1] + 6), text, font=f, fill=sh, anchor=anchor)
    canvas.alpha_composite(layer.filter(ImageFilter.GaussianBlur(blur)))
    ImageDraw.Draw(canvas).text(xy, text, font=f, fill=fill, anchor=anchor)


def fit(text, path, maxw, start):
    s = start
    while font(path, s).getlength(text) > maxw and s > 40:
        s -= 4
    return font(path, s)


def cover(n, big, italic, chips, out, big_y=470, it_y=1260, yoff=0, front=False):
    photo = Image.open(f"people/p{n}.jpg").convert("RGB").resize((1080, 1935), Image.LANCZOS)
    photo = photo.crop((0, 15 - yoff if yoff < 15 else 0, 1080, 1935))
    photo = photo.crop((0, 0, 1080, 1920)) if photo.height >= 1920 else photo.resize((1080, 1920))
    bg = ImageEnhance.Brightness(photo).enhance(0.82).convert("RGBA")
    # degradados oscuros arriba y abajo
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(g)
    for y in range(H):
        a = 0
        if y < 420:
            a = int(150 * (1 - y / 420))
        if y > 1250:
            a = int(210 * ((y - 1250) / 670) ** 1.2)
        gd.line([(0, y), (W, y)], fill=(10, 11, 14, a))
    bg.alpha_composite(g)
    # titular grande DETRÁS de la persona
    person = Image.open(f"cut/p{n}.png").convert("RGBA").crop((0, 15, 1080, 1935))
    def bigtext():
        for i, l in enumerate(big.split("\n")):
            f = fit(l, FX, 980, 260)
            shadow_text(bg, (W / 2, big_y + i * int(f.size * 0.95)), l, f, (255, 255, 255, 255), sh=(0, 0, 0, 190))
    if front:
        bg.alpha_composite(person); bigtext()
    else:
        bigtext(); bg.alpha_composite(person)
    # cursiva lima DELANTE
    for i, l in enumerate(italic.split("\n")):
        f = lora(118)
        while f.getlength(l) > 960:
            f = lora(f.size - 6)
        shadow_text(bg, (W / 2, it_y + i * 128), l, f, LIME + (255,), blur=12, sh=(0, 0, 0, 200))
    # logos de marca
    ims = [chip(icon(k, 60, col), lab, h=96, size=38) for k, lab, col in chips]
    tot = sum(im.width - 80 for im in ims) + 18 * (len(ims) - 1)
    x = (W - tot) / 2
    y0 = it_y + 128 * len(italic.split("\n")) + 40
    for im in ims:
        bg.alpha_composite(im, (int(x - 40), int(y0 - 40)))
        x += im.width - 80 + 18
    # marca horiqo
    m = horiqo_mark(70)
    bg.alpha_composite(m, (60, 70))
    ImageDraw.Draw(bg).text((146, 105), "horiqo", font=font(FB, 50), fill=INK, anchor="lm")
    bg.convert("RGB").save(out, quality=92)


if __name__ == "__main__":
    import os
    os.makedirs("covers", exist_ok=True)
    cover(5, "CHATGPT", "¿te recomienda\na ti?",
          [("lob:openai", "ChatGPT", DARK), ("lob:gemini-color", "Gemini", None), ("lob:claude-color", "Claude", None)],
          "covers/portada-1-geo.jpg", big_y=440)
    cover(1, "GOOGLE\nMAPS", "¿sales tú o tu\ncompetencia?",
          [("lob:google-color", "Google", None), ("sim:googlemaps", "Maps", (52, 168, 83))],
          "covers/portada-2-seo-local.jpg", big_y=330, front=True)
    cover(6, "ANUNCIOS", "¿estás tirando\nel dinero?",
          [("sim:googleads", "Google Ads", (66, 133, 244)), ("lob:meta-color", "Meta Ads", None)],
          "covers/portada-3-publicidad.jpg", big_y=900, front=True)
    cover(4, "IA", "que trabaja\npor ti 24/7",
          [("lob:claude-color", "Claude", None), ("lob:openai", "ChatGPT", DARK), ("sim:zapier", "Zapier", (255, 79, 0))],
          "covers/portada-4-ia.jpg", big_y=330)
    cover(7, "TU WEB", "¿vende o espanta\nclientes?",
          [("lob:google-color", "Google", None), ("sim:wordpress", "WordPress", (33, 117, 155))],
          "covers/portada-5-webs.jpg", big_y=1000, front=True)
