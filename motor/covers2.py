from lib import *
from PIL import ImageEnhance

FD = "/home/claude/videos/npm/node_modules/@fontsource/"
ANTON = FD + "anton/files/anton-latin-400-normal.woff"
BRIC = FD + "bricolage-grotesque/files/bricolage-grotesque-latin-800-normal.woff"


def fitf(text, path, maxw, start):
    s = start
    while font(path, s).getlength(text) > maxw and s > 40:
        s -= 4
    return font(path, s)


def blur_shadow(canvas, layer, off=(0, 10), blur=18, alpha=170):
    a = layer.getchannel("A").point(lambda v: v * alpha // 255)
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    sh.putalpha(a)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    canvas.alpha_composite(sh, off)
    canvas.alpha_composite(layer)


def headline(lines, y, maxw=940, size=330):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    fs = min((fitf(l, ANTON, maxw, size) for l in lines), key=lambda f: f.size)
    for l in lines:
        d.text((W / 2, y), l, font=fs, fill=(255, 255, 255, 255), anchor="mt")
        y += int(fs.size * 1.14)
    return layer


def sticker(text, size=78, rot=-3, bg=LIME, fg=DARK):
    f = font(BRIC, size)
    lines = text.split("\n")
    pad_x, pad_y = 38, 22
    lw = max(f.getlength(l) for l in lines)
    lh = int(size * 1.12)
    w, h = int(lw + pad_x * 2), lh * len(lines) + pad_y * 2
    im = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([40, 40, 40 + w, 40 + h], 22, fill=bg + (255,))
    for i, l in enumerate(lines):
        d.text((40 + w / 2, 40 + pad_y + i * lh + lh / 2), l, font=f, fill=fg, anchor="mm")
    return im.rotate(rot, resample=Image.BICUBIC, expand=True)


def cover(n, big, stick, chips, out, big_y=180, st_y=1250, front=False, rot=-3, big_size=330):
    photo = Image.open(f"people/p{n}.jpg").convert("RGB").resize((1080, 1935), Image.LANCZOS).crop((0, 15, 1080, 1935))
    photo = ImageEnhance.Contrast(photo).enhance(1.08)
    bg = ImageEnhance.Brightness(photo).enhance(0.78).convert("RGBA")
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(g)
    for y in range(H):
        a = int(170 * (1 - y / 520)) if y < 520 else (int(230 * ((y - 1200) / 720) ** 1.3) if y > 1200 else 0)
        gd.line([(0, y), (W, y)], fill=(10, 11, 14, a))
    bg.alpha_composite(g)
    person = Image.open(f"cut/p{n}.png").convert("RGBA").crop((0, 15, 1080, 1935))
    head = headline(big.split("\n"), big_y, size=big_size)
    if front:
        bg.alpha_composite(person)
        blur_shadow(bg, head)
    else:
        blur_shadow(bg, head)
        # sombra suave de la persona sobre el texto para dar profundidad
        blur_shadow(bg, person, off=(0, 0), blur=22, alpha=120)
    st = sticker(stick, rot=rot)
    sl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sl.alpha_composite(st, (int(W / 2 - st.width / 2), int(st_y - st.height / 2)))
    blur_shadow(bg, sl, off=(0, 14), blur=20, alpha=190)
    ims = [chip(icon(k, 60, col), lab, h=96, size=38) for k, lab, col in chips]
    tot = sum(im.width - 80 for im in ims) + 18 * (len(ims) - 1)
    x = (W - tot) / 2
    y0 = st_y + st.height / 2 + 70
    for im in ims:
        bg.alpha_composite(im, (int(x - 40), int(y0 - 40)))
        x += im.width - 80 + 18
    m = horiqo_mark(70)
    bg.alpha_composite(m, (60, 70))
    ImageDraw.Draw(bg).text((146, 105), "horiqo", font=font(FB, 50), fill=INK, anchor="lm")
    bg.convert("RGB").save(out, quality=92)


if __name__ == "__main__":
    import os
    os.makedirs("covers2", exist_ok=True)
    cover(5, "¿CHATGPT\nTE RECOMIENDA?", "¿O recomienda a\ntu competencia?",
          [("lob:openai", "ChatGPT", DARK), ("lob:gemini-color", "Gemini", None), ("lob:claude-color", "Claude", None)],
          "covers2/portada-1-geo.jpg", big_y=820, st_y=1390, front=True, big_size=280)
    cover(1, "¿SALES EN\nGOOGLE MAPS?", "Si no estás en el top 3,\nno existes",
          [("lob:google-color", "Google", None), ("sim:googlemaps", "Maps", (52, 168, 83)), ("lob:bing-color", "Bing", None)],
          "covers2/portada-2-seo-local.jpg", big_y=770, st_y=1420, front=True, rot=3, big_size=250)
    cover(6, "ANUNCIOS\nQUE NO VENDEN", "¿Estás tirando\nel dinero?",
          [("sim:googleads", "Google Ads", (66, 133, 244)), ("lob:meta-color", "Meta Ads", None)],
          "covers2/portada-3-publicidad.jpg", big_y=800, st_y=1430, front=True, big_size=260)
    cover(4, "LA IA", "trabaja mientras tú\nte tomas un café",
          [("lob:claude-color", "Claude", None), ("lob:openai", "ChatGPT", DARK), ("sim:zapier", "Zapier", (255, 79, 0))],
          "covers2/portada-4-ia.jpg", big_y=150, st_y=1260, rot=3, big_size=420)
    cover(7, "¿TU WEB VENDE\nO ESPANTA?", "Una web lenta\nte cuesta clientes",
          [("lob:google-color", "Google", None), ("sim:wordpress", "WordPress", (33, 117, 155))],
          "covers2/portada-5-webs.jpg", big_y=800, st_y=1430, front=True, big_size=250)
