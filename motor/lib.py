"""Motor sencillo de vídeos de marca horiqo (1080x1920, 30 fps)."""
import io, math, os, re, subprocess
import numpy as np
import cairosvg
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
BG = (15, 17, 20)
INK = (255, 255, 255)
MUTED = (160, 166, 178)
LIME = (198, 244, 50)
BLUE = (37, 99, 235)
DARK = (22, 24, 29)

FB = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
FX = "/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf"
if not os.path.exists(FX):
    FX = FB
FM = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
FS = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
_fc = {}


def font(path, size):
    k = (path, size)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(path, size)
    return _fc[k]


LOB = "/home/claude/videos/npm/node_modules/@lobehub/icons-static-svg/icons/"
SIM = "/home/claude/videos/npm/node_modules/simple-icons/icons/"
_ic = {}


def icon(name, size, color=None):
    """Logo de marca como RGBA. name: 'lob:openai' o 'sim:googleads' o ruta."""
    k = (name, size, color)
    if k in _ic:
        return _ic[k]
    src, n = name.split(":", 1)
    path = (LOB if src == "lob" else SIM) + n + ".svg"
    svg = open(path).read()
    if color:
        hexc = "#%02x%02x%02x" % color
        svg = svg.replace("currentColor", hexc)
        if 'fill=' not in svg.split('>')[0]:
            svg = svg.replace("<svg ", f'<svg fill="{hexc}" ', 1)
    png = cairosvg.svg2png(bytestring=svg.encode(), output_width=size, output_height=size)
    im = Image.open(io.BytesIO(png)).convert("RGBA")
    _ic[k] = im
    return im


def horiqo_mark(size):
    svg = open("/home/claude/horiqo-logo/icon.svg").read()
    png = cairosvg.svg2png(bytestring=svg.encode(), output_width=size, output_height=size)
    return Image.open(io.BytesIO(png)).convert("RGBA")


# ---------- easing ----------
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def back(x):
    x = clamp(x)
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


def prog(t, start, dur=0.45):
    return clamp((t - start) / dur)


# ---------- background ----------
def make_bg(accent=BLUE):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    base = np.zeros((H, W, 3), np.float32) + np.array(BG, np.float32)
    g1 = np.exp(-(((xx - 900) / 700) ** 2 + ((yy - 300) / 700) ** 2))
    g2 = np.exp(-(((xx - 100) / 600) ** 2 + ((yy - 1700) / 600) ** 2))
    base += g1[..., None] * np.array(accent, np.float32) * 0.32
    base += g2[..., None] * np.array(LIME, np.float32) * 0.10
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(im)
    for y in range(60, H, 60):
        for x in range(60, W, 60):
            d.ellipse([x - 1.5, y - 1.5, x + 1.5, y + 1.5], fill=(255, 255, 255, 18))
    return im


# ---------- text ----------
def wrap(text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if f.getlength(re.sub(r"[\*]", "", test)) <= maxw or not cur:
            cur = test
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def rich_text(text, size, maxw=920, path=FX, color=INK, hl=LIME, lh=1.12, align="center"):
    """Texto con *palabras resaltadas* -> imagen RGBA."""
    f = font(path, size)
    lines = wrap(text, f, maxw)
    lh_px = int(size * lh)
    hgt = lh_px * len(lines) + int(size * 0.3)
    im = Image.new("RGBA", (maxw + 40, hgt), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    on = False
    for i, line in enumerate(lines):
        plain = line.replace("*", "")
        lw = f.getlength(plain)
        x = (im.width - lw) / 2 if align == "center" else 20
        y = i * lh_px
        for tok in re.split(r"(\*)", line):
            if tok == "*":
                on = not on
                continue
            if not tok:
                continue
            d.text((x, y), tok, font=f, fill=hl if on else color)
            x += f.getlength(tok)
    return im


def paste(canvas, im, cx, cy, alpha=1.0, scale=1.0, dy=0):
    if alpha <= 0.01:
        return
    if abs(scale - 1) > 0.002:
        nw, nh = max(1, int(im.width * scale)), max(1, int(im.height * scale))
        im = im.resize((nw, nh), Image.LANCZOS)
    if alpha < 0.999:
        a = im.getchannel("A").point(lambda v: int(v * alpha))
        im = im.copy()
        im.putalpha(a)
    canvas.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2 + dy)))


def appear(canvas, im, cx, cy, t, start, dur=0.45, kind="up", out=None, out_dur=0.3):
    p = prog(t, start, dur)
    a = ease(p)
    if out is not None:
        a *= 1 - ease(prog(t, out, out_dur))
    if kind == "up":
        paste(canvas, im, cx, cy, a, 1.0, dy=(1 - ease(p)) * 60)
    elif kind == "pop":
        paste(canvas, im, cx, cy, a, 0.6 + 0.4 * back(p))
    else:
        paste(canvas, im, cx, cy, a)


# ---------- UI pieces ----------
def rounded(w, h, r, fill, outline=None, width=0, shadow=True):
    pad = 40 if shadow else 0
    im = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([pad, pad + 14, pad + w, pad + h + 14], r, fill=(0, 0, 0, 120))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(18)))
    ImageDraw.Draw(im).rounded_rectangle([pad, pad, pad + w, pad + h], r, fill=fill, outline=outline, width=width)
    return im


def chip(icon_im, label, h=150, bg=(255, 255, 255, 255), fg=DARK, size=54):
    f = font(FB, size)
    tw = f.getlength(label)
    w = int(h * 0.28 + icon_im.width + 26 + tw + h * 0.32)
    im = rounded(w, h, h // 2, bg)
    pad = 40
    im.alpha_composite(icon_im, (pad + int(h * 0.28), pad + (h - icon_im.height) // 2))
    ImageDraw.Draw(im).text((pad + int(h * 0.28) + icon_im.width + 26, pad + h / 2), label, font=f, fill=fg, anchor="lm")
    return im


def bubble(text, who="user", w=820, size=44):
    f = font(FM, size)
    lines = wrap(text, f, w - 90)
    lh = int(size * 1.35)
    h = lh * len(lines) + 70
    fill = (37, 99, 235, 255) if who == "user" else (255, 255, 255, 255)
    col = INK if who == "user" else DARK
    im = rounded(w, h, 38, fill)
    d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        d.text((40 + 45, 40 + 35 + i * lh), l, font=f, fill=col)
    return im


def header(canvas, t):
    """Logo arriba + barra de progreso abajo (se dibuja en todos los frames)."""
    pass


class Video:
    def __init__(self, name, audio, scenes, total, accent=BLUE):
        self.name, self.audio, self.scenes, self.total = name, audio, scenes, total
        self.bg = make_bg(accent)
        m = horiqo_mark(84)
        top = Image.new("RGBA", (420, 120), (0, 0, 0, 0))
        top.alpha_composite(m, (0, 18))
        ImageDraw.Draw(top).text((104, 60), "horiqo", font=font(FB, 58), fill=INK, anchor="lm")
        self.top = top

    def frame(self, t):
        c = self.bg.copy()
        c.alpha_composite(self.top, (70, 70))
        for (s, e, fn) in self.scenes:
            if s - 0.05 <= t < e:
                fn(c, t - s, e - s)
        d = ImageDraw.Draw(c)
        d.rounded_rectangle([70, H - 70, W - 70, H - 62], 4, fill=(255, 255, 255, 40))
        d.rounded_rectangle([70, H - 70, 70 + (W - 140) * clamp(t / self.total), H - 62], 4, fill=LIME)
        return c.convert("RGB")

    def render_scene(self, i, outdir):
        s, e, _ = self.scenes[i]
        out = f"{outdir}/{self.name}_{i:02d}.mp4"
        tmp = out.replace(".mp4", ".tmp.mp4")
        n = int(round((e - s) * FPS))
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                              "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                              "-crf", "18", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        f0 = int(round(s * FPS))
        for k in range(n):
            p.stdin.write(self.frame((f0 + k) / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0:
            os.replace(tmp, out)
        return out
