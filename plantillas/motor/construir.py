#!/usr/bin/env python3
"""Motor de plantillas maestras (Web Light) de horiqo para todos los sectores.
Uso: python3 construir.py datos.json salida.html
Todo lo que varía entre clientes sale del JSON; lo que no venga, no se pinta (ni en la web ni en el schema).
CSS y JS viven en motor/base.css y motor/base.js; aquí solo se monta el HTML."""
import json, sys, html, os

AQUI = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(sys.argv[1], encoding="utf-8"))
OUT = sys.argv[2] if len(sys.argv) > 2 else "index.html"
e = lambda s: html.escape(str(s or ""), quote=True)

# ── Temas por sector: tipografía, forma de la portada y carácter ──
TEMAS = {
    "hosteleria": {"fuentes": "family=Gloock&family=Figtree:wght@400;500;700&family=Caveat:wght@600",
                   "fd": "Gloock,Georgia,serif", "fb": "Figtree,system-ui,sans-serif", "pd": "400",
                   "portada": "completa", "radio": "14px", "ink": "#1f1b18", "papel": "#ffffff"},
    "clinicas":   {"fuentes": "family=Albert+Sans:wght@400;500;600;700",
                   "fd": "'Albert Sans',system-ui,sans-serif", "fb": "'Albert Sans',system-ui,sans-serif", "pd": "600",
                   "portada": "dividida", "radio": "24px", "ink": "#10233a", "papel": "#ffffff"},
    "recambios":  {"fuentes": "family=Barlow+Condensed:wght@600;700&family=Barlow:wght@400;500;700",
                   "fd": "'Barlow Condensed',Impact,sans-serif", "fb": "Barlow,system-ui,sans-serif", "pd": "700",
                   "portada": "oscura", "radio": "6px", "ink": "#181818", "papel": "#fbfaf6"},
    "servicios":  {"fuentes": "family=Bricolage+Grotesque:opsz,wght@12..96,700&family=Figtree:wght@400;500;700",
                   "fd": "'Bricolage Grotesque',system-ui,sans-serif", "fb": "Figtree,system-ui,sans-serif", "pd": "700",
                   "portada": "panel", "radio": "10px", "ink": "#1c1917", "papel": "#ffffff"},
    "comercio":   {"fuentes": "family=Bodoni+Moda:ital,opsz,wght@0,6..96,500;1,6..96,500&family=Jost:wght@400;500;600",
                   "fd": "'Bodoni Moda',Didot,serif", "fb": "Jost,system-ui,sans-serif", "pd": "500",
                   "portada": "editorial", "radio": "0px", "ink": "#1d1418", "papel": "#ffffff"},
}
T = TEMAS.get(D.get("tema", "hosteleria"), TEMAS["hosteleria"])

DIAS = ["lunes", "martes", "miercoles", "jueves", "viernes", "sabado", "domingo"]
NOMBRE_DIA = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
SCHEMA_DIA = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

import re
hexok = lambda c, d: c if re.fullmatch(r"#[0-9a-fA-F]{6}", str(c or "")) else d  # nada que no sea un color entra en el CSS
c1 = hexok(D["colores"].get("principal"), "#16181d"); c2 = hexok(D["colores"].get("acento"), "#c6f432")
jsonseguro = lambda o: json.dumps(o, ensure_ascii=False).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")  # no se puede cerrar el <script>
dirc = D.get("direccion", {})
dir_txt = ", ".join(x for x in [dirc.get("calle"), f'{dirc.get("cp","")} {dirc.get("ciudad","")}'.strip()] if x)
maps = "https://www.google.com/maps/search/?api=1&query=" + "+".join((D["nombre"] + " " + dir_txt).split())
wa = D.get("whatsapp", "")
CTA = D.get("cta", {"texto": "Reservar por WhatsApp", "mensaje": "Hola, quería reservar mesa"})
wa_url = lambda msg: f"https://wa.me/{wa}?text=" + "%20".join(str(msg).split()) if wa else ""
wa_link = wa_url(CTA["mensaje"])
L = D.get("lista") or {"id": "carta", "titulo": "Nuestra carta", "nav": "Carta", "nota": "", "secciones": [{"seccion": s["seccion"], "items": s["platos"]} for s in D.get("carta", [])]}
P = D.get("protagonista") or {"modo": "pizarra", "titulo": "Hoy te recomendamos", "items": [{"texto": p["plato"], "valor": p["precio"]} for p in D.get("pizarra", [])]}
modo = P.get("modo") or ("pizarra" if P.get("estilo") == "pizarra" else "tarjeta")
tel = D.get("telefono", "")

# ── Horario ──
filas = []
for i, d in enumerate(DIAS):
    h = D.get("horario", {}).get(d, "")
    txt = " y ".join(t.replace("-", "–") for t in h.split(",") if t) if h else "Cerrado"
    filas.append(f'<tr data-dia="{i}"><th scope="row">{NOMBRE_DIA[i]}</th><td>{e(txt)}</td></tr>')

# ── Schema.org: solo con lo que existe ──
sch = {"@context": "https://schema.org", "@type": D.get("schema_tipo") or ("BarOrPub" if D.get("tipo") == "Bar o taberna" else "Restaurant"), "name": D["nombre"]}
if D.get("url"): sch["url"] = D["url"]
if tel: sch["telephone"] = tel
if D.get("email"): sch["email"] = D["email"]
if D.get("frase"): sch["description"] = D["frase"]
if D.get("cocina"): sch["servesCuisine"] = D["cocina"]
if D.get("precio"): sch["priceRange"] = D["precio"]
if dirc: sch["address"] = {"@type": "PostalAddress", "streetAddress": dirc.get("calle"), "postalCode": dirc.get("cp"), "addressLocality": dirc.get("ciudad"), "addressRegion": dirc.get("provincia"), "addressCountry": "ES"}
if L["id"] == "carta" and L["secciones"]:
    sch["hasMenu"] = (D.get("url") or "") + "#carta"; sch["acceptsReservations"] = bool(D.get("reservas"))
spec = []
for i, d in enumerate(DIAS):
    for t in filter(None, D.get("horario", {}).get(d, "").split(",")):
        a, b = t.split("-"); spec.append({"@type": "OpeningHoursSpecification", "dayOfWeek": SCHEMA_DIA[i], "opens": a, "closes": "23:59" if b == "24:00" else b})
if spec: sch["openingHoursSpecification"] = spec
if D.get("zonas"): sch["areaServed"] = D["zonas"]
if D.get("redes"): sch["sameAs"] = list(D["redes"].values())
if D.get("fotos", {}).get("portada") and D.get("url"): sch["image"] = D["url"].rstrip("/") + "/" + D["fotos"]["portada"]
# La valoración NO va al schema: Google no admite reseñas propias en el negocio.

# ── Lista principal ──
SECS = L["secciones"]
tabs = "".join(f'<button role="tab" id="t{i}" aria-controls="p{i}" aria-selected="{"true" if i == 0 else "false"}" tabindex="{0 if i == 0 else -1}">{e(x["seccion"])}</button>' for i, x in enumerate(SECS)) if len(SECS) > 1 else ""
def precio(p):
    v = str(p.get("precio") or "").strip()
    if not v: return ""
    if any(c.isdigit() for c in v) and "€" not in v: v += " €"
    return f'<span class="dots" aria-hidden="true"></span><span class="pr">{e(v)}</span>'
paneles = ""
for i, x in enumerate(SECS):
    items = "".join(f'<li><div class="pl"><span class="n">{e(p["nombre"])}</span>{precio(p)}</div>{f"<p>{e(p.get("desc"))}</p>" if p.get("desc") else ""}</li>' for p in x["items"])
    lab = f'aria-labelledby="t{i}"' if tabs else ""
    paneles += f'<div role="tabpanel" id="p{i}" {lab} {"hidden" if i else ""}><ul class="menu">{items}</ul></div>'

# ── Bloque protagonista (uno por sector) ──
LUPA = '<svg viewBox="0 0 24 24" fill="none" stroke-width="2.5" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></svg>'
items = P.get("items", [])
tit = e(P.get("titulo", ""))
if not items:
    prota = ""
elif modo == "pizarra":
    lis = "".join(f'<li style="--i:{i}"><span>{e(p["texto"])}</span><b>{e(p.get("valor",""))}</b></li>' for i, p in enumerate(items))
    prota = f'<aside class="prota pizarra" aria-label="{tit}"><h2 class="ph">{tit}</h2><ul>{lis}</ul></aside>'
elif modo == "citas":
    btns = "".join(f'<li style="--i:{i}"><button type="button" class="slot" aria-pressed="false" data-msg="{e(CTA["mensaje"] + " para " + p["texto"])}"><span>{e(p["texto"])}</span><b>{e(p.get("valor","Libre"))}</b></button></li>' for i, p in enumerate(items))
    prota = f'<aside class="prota tarjeta citas" aria-label="{tit}"><h2 class="ph">{tit}</h2><p class="pnota">{e(P.get("nota","Elige una hora y te la confirmamos por WhatsApp."))}</p><ul>{btns}</ul></aside>'
elif modo == "buscador":
    lis = "".join(f'<li data-q="{e((p["texto"] + " " + p.get("busca","")).lower())}"><span>{e(p["texto"])}</span><b>{e(p.get("valor",""))}</b></li>' for p in items)
    prota = (f'<aside class="prota tarjeta buscador" aria-label="{tit}"><h2 class="ph">{tit}</h2>'
             f'<label class="caja">{LUPA}<span class="sr">Busca una referencia</span><input id="busca" type="search" autocomplete="off" placeholder="Escribe una referencia" data-demo="{e(P.get("busqueda",""))}"></label>'
             f'<ul id="resultados" aria-live="polite">{lis}<li class="nada" hidden><span>No lo vemos aquí.</span><a href="{e(wa_url(CTA["mensaje"]))}" target="_blank" rel="noopener" data-base="{e(wa_url(CTA["mensaje"]))}">Pregúntanos</a></li></ul>'
             f'<p class="pnota">{e(P.get("nota",""))}</p></aside>')
elif modo == "pasos":
    lis = "".join(f'<li style="--i:{i}"><i aria-hidden="true">{i+1}</i><span>{e(p["texto"])}</span></li>' for i, p in enumerate(items))
    chips = "".join(f'<a class="chip" href="{e(wa_url(CTA["mensaje"] + " " + o.lower()))}" target="_blank" rel="noopener">{e(o)}</a>' for o in P.get("opciones", []))
    prota = (f'<aside class="prota tarjeta pasos" aria-label="{tit}"><h2 class="ph">{tit}</h2><ol>{lis}</ol>'
             + (f'<p class="pq">{e(P.get("pregunta","¿Qué quieres hacer?"))}</p><div class="chips">{chips}</div>' if chips else "") + '</aside>')
elif modo == "novedades":
    sl = "".join(f'<li class="sl{" on" if i == 0 else ""}" aria-hidden="{"false" if i == 0 else "true"}">{f"<img src=\"{e(p["foto"])}\" alt=\"{e(p["texto"])}\" width=\"600\" height=\"750\">" if p.get("foto") else ""}<div><span>{e(p["texto"])}</span><b>{e(p.get("valor",""))}</b></div></li>' for i, p in enumerate(items))
    dots = "".join(f'<button type="button" aria-label="Ver {e(p["texto"])}" aria-current="{"true" if i == 0 else "false"}"></button>' for i, p in enumerate(items))
    prota = f'<aside class="prota novedades" aria-label="{tit}" aria-roledescription="carrusel"><h2 class="ph">{tit}</h2><ul>{sl}</ul><div class="pdots">{dots}</div><div class="barra" aria-hidden="true"><i></i></div></aside>'
else:
    lis = "".join(f'<li style="--i:{i}"><span>{e(p["texto"])}</span><b>{e(p.get("valor",""))}</b></li>' for i, p in enumerate(items))
    prota = f'<aside class="prota tarjeta" aria-label="{tit}"><h2 class="ph">{tit}</h2><ul>{lis}</ul></aside>'

# ── Bloques propios de cada sector ──
def bloque(b, k):
    t = b.get("tipo")
    if (t == "equipo" and not b.get("personas")) or (t in ("chips", "marcas") and not b.get("items")): return ""
    h2 = f'<h2>{e(b["titulo"])}</h2>' if b.get("titulo") else ""
    nota = f'<p>{e(b["nota"])}</p>' if b.get("nota") else ""
    tint = " tint" if k % 2 == 0 else ""
    if t == "equipo":
        cards = "".join(f'<li><span class="av" aria-hidden="true">{e("".join(w[0] for w in p["nombre"].replace("Dra. ","").replace("Dr. ","").split()[:2]))}</span><b>{e(p["nombre"])}</b><span>{e(p.get("cargo",""))}</span>{f"<small>{e(p.get("dato"))}</small>" if p.get("dato") else ""}</li>' for p in b["personas"])
        return f'<section class="band{tint}"><div class="wrap rev"><div class="cab">{h2}{nota}</div><ul class="equipo">{cards}</ul></div></section>'
    if t == "chips":
        return f'<section class="band{tint}"><div class="wrap rev"><div class="cab">{h2}{nota}</div><ul class="chips grande">{"".join(f"<li>{e(x)}</li>" for x in b["items"])}</ul></div></section>'
    if t == "marcas":
        fila = "".join(f"<li>{e(x)}</li>" for x in b["items"])
        return f'<section class="band marcas{tint}" aria-label="{e(b.get("titulo","Marcas"))}"><div class="wrap rev"><div class="cab">{h2}{nota}</div></div><div class="cinta"><ul>{fila}</ul><ul aria-hidden="true">{fila}</ul></div></section>'
    if t == "antes_despues":
        return (f'<section class="band{tint}"><div class="wrap rev"><div class="cab">{h2}{nota}</div>'
                f'<div class="ad" style="--x:50%"><img src="{e(b["despues"])}" alt="Después: {e(b.get("pie",""))}" loading="lazy" width="1080" height="720">'
                f'<div class="antes"><img src="{e(b["antes"])}" alt="Antes: {e(b.get("pie",""))}" loading="lazy" width="1080" height="720"></div>'
                f'<span class="et a">Antes</span><span class="et d">Después</span><i class="tirador" aria-hidden="true"></i>'
                f'<input type="range" min="0" max="100" value="50" aria-label="Comparar antes y después"></div></div></section>')
    return ""
bloques = "".join(bloque(b, k) for k, b in enumerate(D.get("bloques", [])))

galeria = "".join(f'<figure><img src="{e(src)}" alt="{e(D["nombre"])}: foto {i+1}" loading="lazy" width="900" height="600"></figure>' for i, src in enumerate(D.get("fotos", {}).get("galeria", [])))
val = D.get("valoracion")
logo = f'<img src="{e(D["logo"])}" alt="{e(D["nombre"])}" class="logo-img">' if D.get("logo") else e(D["nombre"])
boton = lambda cls="", id_="": (f'<a class="btn{cls}"{f" id={chr(34)}{id_}{chr(34)}" if id_ else ""} href="{e(wa_link)}" target="_blank" rel="noopener" data-base="{e(CTA["texto"])}">{e(CTA["texto"])}</a>' if wa_link else (f'<a class="btn{cls}" href="tel:{e(tel)}">Llamar</a>' if tel else ""))
foto = D["fotos"]["portada"]; alt = e(D.get("portada_alt") or ("Interior de " + D["nombre"]))
HAY_H = any(D.get("horario", {}).values())
txt = ((f'<div class="txt"><div class="estado" id="estado"><i></i><span>Consultando horario…</span></div>' if HAY_H else '<div class="txt">') +
       f'<h1>{e(D["nombre"])}</h1><p class="lema">{e(D.get("frase",""))}</p>'
       f'<div class="acciones">{boton(" grande", "ctaHero")}<a class="btn alt" href="#{e(L["id"])}">{e(D.get("cta2", "Ver la carta"))}</a></div></div>')
img = f'<img class="hfoto" src="{e(foto)}" alt="{alt}" fetchpriority="high" width="1600" height="1067">'
pt = T["portada"]
if pt == "completa":
    hero = f'<section class="hero h-completa" aria-label="Portada">{img}<div class="wrap">{txt}{prota}</div></section>'
elif pt == "oscura":
    hero = f'<section class="hero h-oscura" aria-label="Portada">{img}<div class="wrap">{txt}{prota}</div></section><div class="cinta-obra" aria-hidden="true"></div>'
elif pt == "panel":
    hero = f'<section class="hero h-panel" aria-label="Portada"><div class="panel">{txt}</div><div class="hmedia">{img}{prota}</div></section>'
else:  # dividida / editorial
    hero = f'<section class="hero h-{pt}" aria-label="Portada"><div class="wrap">{txt}<div class="hmedia">{img}{prota}</div></div></section>'

nota = f'<div class="nota"><div class="wrap"><span><b>{str(val["nota"]).replace(".", ",")}</b> de 5 en {e(val["fuente"])}</span><span><b data-contar="{int(val["resenas"])}">{int(val["resenas"])}</b> opiniones</span></div></div>' if val else ""
WA_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.1l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.7.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.1 5.1 0 0 0 1.1 2.7 11.7 11.7 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6a2.7 2.7 0 0 0 1.8-1.3 2.2 2.2 0 0 0 .2-1.3c-.1-.1-.3-.2-.6-.3z"/></svg>'
css = open(os.path.join(AQUI, "base.css"), encoding="utf-8").read()
js = open(os.path.join(AQUI, "base.js"), encoding="utf-8").read()
vars_css = f':root{{--c1:{c1};--c2:{c2};--ink:{T["ink"]};--paper:{T["papel"]};--fd:{T["fd"]};--fb:{T["fb"]};--pd:{T["pd"]};--r:{T["radio"]}}}'
cfg = jsonseguro({"horario": D.get("horario", {}), "wa": re.sub(r"\D", "", str(wa))})
titulo = " · ".join(x for x in [D["nombre"], " ".join(x for x in [" y ".join(D.get("cocina", [])[:2]) or D.get("actividad", ""), ("en " + dirc["ciudad"]) if dirc.get("ciudad") else ""] if x)] if x)

page = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(titulo)}</title>
<meta name="description" content="{e(D.get("frase",""))} {e(D.get("meta_extra", "Carta, horario y reservas."))}">
{f'<link rel="canonical" href="{e(D["url"])}">' if D.get("url") else ""}
<meta property="og:title" content="{e(D["nombre"])}">
<meta property="og:description" content="{e(D.get("frase",""))}">
<meta property="og:type" content="{"restaurant" if L["id"] == "carta" else "business.business"}">
<meta property="og:image" content="{e(foto)}">
<meta name="theme-color" content="{e(c1)}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?{T["fuentes"]}&display=swap" rel="stylesheet">
<link rel="preload" as="image" href="{e(foto)}">
<script type="application/ld+json">{jsonseguro(sch)}</script>
<style>{vars_css}
{css}</style>
</head>
<body class="t-{e(D.get("tema","hosteleria"))}">
{f'<div class="demo">{e(D.get("aviso") or "Maqueta de ejemplo de horiqo · negocio y datos ficticios")}</div>' if D.get("demo") or D.get("aviso") else ""}
<header><div class="wrap bar">
  <a href="#" class="logo-txt" aria-label="{e(D["nombre"])}, inicio">{logo}</a>
  <nav aria-label="Principal"><a href="#{e(L["id"])}">{e(L.get("nav", L["titulo"]))}</a><a href="#galeria">Galería</a><a href="#horario">{"Horario" if HAY_H else "Contacto"}</a></nav>
  {boton(" peq")}
</div></header>
<main>
{hero}
{nota}
<section class="band" id="{e(L["id"])}"><div class="wrap rev">
  <div class="cab"><h2>{e(L["titulo"])}</h2>{f"<p>{e(L.get('nota'))}</p>" if L.get("nota") else ""}</div>
  {f'<div role="tablist" aria-label="{e(L["titulo"])}">{tabs}</div>' if tabs else ""}
  {paneles}
</div></section>
{bloques}
{f'<section class="band tint" id="galeria"><div class="wrap rev"><div class="cab"><h2>{e(D.get("galeria_titulo") or ("Así se está en " + D["nombre"]))}</h2><div class="galnav"><button type="button" id="gPrev" aria-label="Foto anterior">‹</button><button type="button" id="gNext" aria-label="Foto siguiente">›</button></div></div><div class="gal" id="gal">{galeria}</div></div></section>' if galeria else ""}
<section class="band" id="horario"><div class="wrap dos rev">
  {f'<div><h2>Horario</h2><table aria-label="Horario de apertura"><tbody>{"".join(filas)}</tbody></table></div>' if HAY_H else ""}
  <div class="donde"><h2>{"Cómo llegar" if dir_txt else "Contacto"}</h2>{f"<address>{e(dir_txt)}</address>" if dir_txt else ""}
    <div class="acciones">{f'<a class="btn" href="{e(maps)}" target="_blank" rel="noopener">Abrir en Google Maps</a>' if dir_txt else boton()}{f'<a class="btn alt" href="tel:{e(tel)}">Llamar</a>' if tel else ""}</div>
  </div>
</div></section>
</main>
<footer><div class="wrap">
  <div><strong>{e(D["nombre"])}</strong><br>{e(dir_txt)}<br>{f'<a href="tel:{e(tel)}">{e(tel)}</a>' if tel else ""}</div>
  <div>{"<br>".join(f'<a href="{e(u)}" target="_blank" rel="noopener">{e(k.capitalize())}</a>' for k, u in D.get("redes", {}).items())}</div>
  <div>Web hecha por <a href="https://horiqo.com" target="_blank" rel="noopener">horiqo</a><br><span class="creditos">{e(D.get("creditos_fotos",""))}</span></div>
</div></footer>
{f'<a class="wa" href="{e(wa_link)}" target="_blank" rel="noopener" aria-label="Escribir por WhatsApp">{WA_SVG}</a>' if wa_link else ""}
<script>const CFG = {cfg};
{js}</script>
</body>
</html>
"""
open(OUT, "w", encoding="utf-8").write(page)
print("ok", OUT, len(page))
