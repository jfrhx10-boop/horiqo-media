from covers2 import *
from PIL import ImageEnhance
W2,H2=1080,1350
n=2
photo = Image.open(f"people/p{n}.jpg").convert("RGB").resize((1080, 1935), Image.LANCZOS)
top=-170
photo=photo.crop((0,top,1080,top+H2))
from PIL import ImageFilter as IF
fill=photo.crop((0,175,1080,420)).resize((1080,175)).filter(IF.GaussianBlur(30))
photo.paste(fill,(0,0))
photo = ImageEnhance.Contrast(photo).enhance(1.06)
bg = ImageEnhance.Brightness(photo).enhance(0.72).convert("RGBA")
g = Image.new("RGBA", (W2, H2), (0,0,0,0)); gd=ImageDraw.Draw(g)
for y in range(H2):
    a = int(185*(1-y/430)) if y<430 else (int(235*((y-820)/530)**1.2) if y>820 else 0)
    gd.line([(0,y),(W2,y)], fill=(10,11,14,a))
bg.alpha_composite(g)
person = Image.open(f"cut/p{n}.png").convert("RGBA").crop((0, top, 1080, top+H2))
# titular detrás de la cabeza
lay = Image.new("RGBA",(W2,H2),(0,0,0,0)); d=ImageDraw.Draw(lay)
f = fitf("YA PUEDES ANUNCIARTE", ANTON, 960, 200)
d.text((W2/2,120),"YA PUEDES ANUNCIARTE",font=f,fill=(255,255,255,255),anchor="mt")
f2 = fitf("EN CHATGPT", ANTON, 960, 330)
d.text((W2/2,120+int(f.size*1.08)),"EN CHATGPT",font=f2,fill=LIME+(255,),anchor="mt")
blur_shadow(bg, lay)
blur_shadow(bg, person, off=(0,0), blur=22, alpha=120)
# pegatina
st = sticker("Ya disponible\nen España 🇪🇸".replace(" 🇪🇸",""), size=70, rot=-3)
sl = Image.new("RGBA",(W2,H2),(0,0,0,0)); sl.alpha_composite(st,(int(W2/2-st.width/2), 960))
blur_shadow(bg, sl, off=(0,14), blur=20, alpha=190)
# chip ChatGPT
c = chip(icon("lob:openai", 60, DARK), "ChatGPT Ads", h=96, size=40)
bg.alpha_composite(c,(int(W2/2-c.width/2), 1175))
m = horiqo_mark(60); bg.alpha_composite(m,(50,1275))
ImageDraw.Draw(bg).text((124,1305),"horiqo",font=font(FB,42),fill=INK,anchor="lm")
ImageDraw.Draw(bg).text((W2-50,1305),"horiqo.com",font=font(FM,36),fill=MUTED,anchor="rm")
bg.convert("RGB").save("post/post-chatgpt-ads.jpg", quality=86)
