#!/usr/bin/env python3
"""De las respuestas del cuestionario a la maqueta en borrador.
Uso: python3 propuesta.py respuestas.json carpeta_salida/
- Elige el perfil por sector + detalle (perfiles.json) y lo completa con lo que mandó el cliente.
- Si el cliente subió fotos, las usa (la primera es la portada); si no, usa las fotos de banco del sector.
- Lo que no sabemos (dirección, horario, precios) se queda vacío o como hueco para que Juan lo revise."""
import json, sys, os, re, shutil, subprocess

AQUI = os.path.dirname(os.path.abspath(__file__))
A = json.load(open(sys.argv[1], encoding="utf-8"))
OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
PERF = json.load(open(os.path.join(AQUI, "perfiles.json"), encoding="utf-8"))

sector = A.get("sector") or "Otro"
grupo = PERF.get(sector) or PERF["Otro"]
perfil = grupo.get(A.get("detalle", "")) or grupo.get("Otro") or next(iter(grupo.values()))
D = json.loads(json.dumps(perfil))  # copia

# Colores: los que eligió; si no, los del primer color de la paleta del tema
c1 = A.get("colorPrincipal") or "#16181d"
c2 = A.get("colorAcento") or "#c6f432"
D["colores"] = {"principal": c1, "acento": c2}

D["nombre"] = A.get("negocio", "Tu negocio").strip()
tel = re.sub(r"\D", "", A.get("telefono", ""))
if len(tel) == 9: tel = "34" + tel
if tel: D["telefono"] = "+" + tel; D["whatsapp"] = tel
D["frase"] = A.get("frase") or f'{D.get("actividad", "")}. Escríbenos por WhatsApp y te respondemos en el día.'
if A.get("url"): D["web_actual"] = A["url"]
if re.fullmatch(r"[a-z0-9-]+(\.[a-z0-9-]+)+", str(A.get("dominioNombre", "")).lower()): D["url"] = "https://" + A["dominioNombre"].lower()
url_ok = lambda u: isinstance(u, str) and (re.match(r"^https://[\w.-]+/[\w./%-]+$", u) or re.match(r"^fotos/(c\d+|logo)\.(jpg|png|webp)$", u))  # https normales o copias locales
if url_ok(A.get("logo_url")): D["logo"] = A["logo_url"]

# Fotos: las suyas primero; si no hay, las de banco del sector
suyas = A.get("fotos_urls") or []
if isinstance(suyas, str): suyas = suyas.split()
suyas = [u for u in suyas if url_ok(u)]
if suyas:
    D["fotos"] = {"portada": suyas[0], "galeria": suyas[1:7] or suyas[:1]}
    nov = D.get("protagonista", {})
    if nov.get("modo") == "novedades" and len(suyas) >= 2:
        for k, item in enumerate(nov["items"]): item["foto"] = suyas[1 + k % (len(suyas) - 1)]
    D["creditos_fotos"] = ""
else:
    carpeta = D.get("fotos_carpeta", "hosteleria")
    src = os.path.join(AQUI, "..", carpeta, "fotos")
    dst = os.path.join(OUT, "fotos"); os.makedirs(dst, exist_ok=True)
    for f in ("hero.jpg", "g1.jpg", "g2.jpg", "g3.jpg"):
        if os.path.exists(os.path.join(src, f)): shutil.copy(os.path.join(src, f), dst)
    D["fotos"] = {"portada": "fotos/hero.jpg", "galeria": ["fotos/g1.jpg", "fotos/g2.jpg", "fotos/g3.jpg"]}
    ej = json.load(open(os.path.join(AQUI, "..", carpeta, "datos-ejemplo.json"), encoding="utf-8"))
    D["creditos_fotos"] = ej.get("creditos_fotos", "Fotos de Unsplash")
    pb = D.get("portada_banco")
    if pb and os.path.exists(os.path.join(AQUI, "..", pb)):
        shutil.copy(os.path.join(AQUI, "..", pb), os.path.join(dst, "hero.jpg"))
        D["creditos_fotos"] = D["creditos_fotos"].replace("Fotos: ", f'Fotos: {D["credito_portada"]}, ')
    # En las novedades sin fotos propias no se ponen fotos de banco de productos que no son suyos
D["aviso"] = f'Propuesta de horiqo para {D["nombre"]} · los textos y fotos son de ejemplo'
D["horario"] = A.get("horario") or {}
# Sin dirección todavía: el bloque de «Cómo llegar» se queda con el botón de Maps por nombre
D["direccion"] = A.get("direccion") or {}

json.dump(D, open(os.path.join(OUT, "datos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
subprocess.run([sys.executable, os.path.join(AQUI, "construir.py"), os.path.join(OUT, "datos.json"), os.path.join(OUT, "index.html")], check=True)
# Cuenta atrás de 48 h: el bloque solo se ve cuando el Zap crea caduca.json al enviar la propuesta
idx = os.path.join(OUT, "index.html"); html = open(idx, encoding="utf-8").read()
html = html.replace("</body>", open(os.path.join(AQUI, "caduca.html"), encoding="utf-8").read() + "</body>", 1)
open(idx, "w", encoding="utf-8").write(html)
