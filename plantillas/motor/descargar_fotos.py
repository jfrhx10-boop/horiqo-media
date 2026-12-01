#!/usr/bin/env python3
"""Baja las fotos y el logo del cliente dentro de la carpeta de su maqueta.
Uso: python3 descargar_fotos.py pedido.json carpeta_maqueta/
Las fotos se suben a horiqo.com, pero su antirrobots bloquea mostrarlas desde otra web,
así que la maqueta lleva su propia copia (fotos/c0.jpg, c1.jpg… y fotos/logo.png).
Reescribe el pedido con las rutas locales. Lo que no se pueda bajar se quita (y se usan las de banco)."""
import json, os, re, sys, time, urllib.request

PEDIDO, OUT = sys.argv[1], sys.argv[2]
A = json.load(open(PEDIDO, encoding="utf-8"))
dst = os.path.join(OUT, "fotos"); os.makedirs(dst, exist_ok=True)
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
HOSTS = ("horiqo.com", "www.horiqo.com")  # solo de nuestra web: nada de URLs arbitrarias

def tipo(b):
    if b[:3] == b"\xff\xd8\xff": return "jpg"
    if b[:8] == b"\x89PNG\r\n\x1a\n": return "png"
    if b[:4] == b"RIFF" and b[8:12] == b"WEBP": return "webp"
    return None

def bajar(url, nombre):
    # Ya subida por el Zap junto a la maqueta: se usa tal cual
    if re.fullmatch(r"fotos/(c\d+|logo)\.(jpg|png|webp)", str(url or "")) and os.path.exists(os.path.join(OUT, url)): return url
    m = re.match(r"^https://([^/]+)/wp-content/uploads/[\w./-]+$", str(url or ""))
    if not m or m.group(1) not in HOSTS: return None
    for intento in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "image/avif,image/webp,image/*,*/*"})
            with urllib.request.urlopen(req, timeout=20) as r:
                b = r.read(8 * 1024 * 1024 + 1)
            ext = tipo(b)
            if ext and len(b) <= 8 * 1024 * 1024:
                ruta = f"fotos/{nombre}.{ext}"
                open(os.path.join(OUT, ruta), "wb").write(b)
                print("ok", url, "->", ruta, len(b)); return ruta
            print("no es imagen (¿antirrobots?)", url, len(b))
        except Exception as e:
            print("fallo", url, e)
        time.sleep(3 * (intento + 1))
    return None

fotos = A.get("fotos_urls") or []
if isinstance(fotos, str): fotos = fotos.split()
locales = [r for i, u in enumerate(fotos[:12]) if (r := bajar(u, f"c{i}"))]
A["fotos_urls"] = locales
logo = bajar(A.get("logo_url"), "logo")
A["logo_url"] = logo or ""
A.pop("portada_url", None)  # la portada es la primera foto
json.dump(A, open(PEDIDO, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{len(locales)} fotos, logo: {'sí' if logo else 'no'}")
