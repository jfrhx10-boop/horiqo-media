#!/usr/bin/env python3
"""Motor de plantillas maestras (Web Light) de horiqo para todos los sectores.
Uso: python3 construir.py datos.json salida.html
Todo lo que varía entre clientes sale del JSON; lo que no venga, no se pinta (ni en la web ni en el schema)."""
import json, sys, html
from datetime import date

D = json.load(open(sys.argv[1], encoding="utf-8"))
OUT = sys.argv[2] if len(sys.argv) > 2 else "index.html"
e = lambda s: html.escape(str(s or ""), quote=True)

DIAS = ["lunes", "martes", "miercoles", "jueves", "viernes", "sabado", "domingo"]
NOMBRE_DIA = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
SCHEMA_DIA = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

c1 = D["colores"]["principal"]; c2 = D["colores"]["acento"]
dirc = D.get("direccion", {})
dir_txt = ", ".join(x for x in [dirc.get("calle"), f'{dirc.get("cp","")} {dirc.get("ciudad","")}'.strip()] if x)
maps = "https://www.google.com/maps/search/?api=1&query=" + "+".join((D["nombre"] + " " + dir_txt).split())
wa = D.get("whatsapp", "")
CTA = D.get("cta", {"texto": "Reservar por WhatsApp", "mensaje": "Hola, quería reservar mesa"})
wa_link = f"https://wa.me/{wa}?text=" + "%20".join(CTA["mensaje"].split()) if wa else ""
L = D.get("lista") or {"id": "carta", "titulo": "Nuestra carta", "nav": "Carta", "nota": "", "secciones": [{"seccion": s["seccion"], "items": s["platos"]} for s in D.get("carta", [])]}
P = D.get("protagonista") or {"estilo": "pizarra", "titulo": "Hoy te recomendamos", "items": [{"texto": p["plato"], "valor": p["precio"]} for p in D.get("pizarra", [])]}
tel = D.get("telefono", "")

# ── Horario: tabla + datos para "abierto ahora" ──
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
        a, b = t.split("-"); spec.append({"@type": "OpeningHoursSpecification", "dayOfWeek": SCHEMA_DIA[i], "opens": a, "closes": "23:59" if b in ("24:00",) else b})
if spec: sch["openingHoursSpecification"] = spec
if D.get("redes"): sch["sameAs"] = list(D["redes"].values())
if D.get("fotos", {}).get("portada") and D.get("url"): sch["image"] = D["url"].rstrip("/") + "/" + D["fotos"]["portada"]
# La valoración NO va al schema: Google no admite reseñas propias en el negocio.

# ── Lista principal (carta, tratamientos, catálogo, servicios, productos) ──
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
    paneles += f'<div role="tabpanel" id="p{i}" {f"aria-labelledby=\"t{i}\"" if tabs else ""} {"hidden" if i else ""}><ul class="menu">{items}</ul></div>'

pizarra = "".join(f'<li style="--i:{i}"><span>{e(p["texto"])}</span><b>{e(p.get("valor",""))}</b></li>' for i, p in enumerate(P.get("items", [])))
busca = P.get("busqueda", "")
galeria = "".join(f'<figure><img src="{e(src)}" alt="{e(D["nombre"])}: foto {i+1}" loading="lazy" width="900" height="600"></figure>' for i, src in enumerate(D.get("fotos", {}).get("galeria", [])))
val = D.get("valoracion")
logo = f'<img src="{e(D["logo"])}" alt="{e(D["nombre"])}" class="logo-img">' if D.get("logo") else f'<span class="logo-txt">{e(D["nombre"])}</span>'
reservar = f'<a class="btn" href="{e(wa_link)}" target="_blank" rel="noopener">{e(CTA["texto"])}</a>' if wa_link else (f'<a class="btn" href="tel:{e(tel)}">Llamar</a>' if tel else "")
horario_json = json.dumps(D.get("horario", {}), ensure_ascii=False)

page = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(D["nombre"])} · {e(" y ".join(D.get("cocina", [])[:2]))} en {e(dirc.get("ciudad",""))}</title>
<meta name="description" content="{e(D.get("frase",""))} {e(D.get("meta_extra", "Carta, horario y reservas."))}">
{f'<link rel="canonical" href="{e(D["url"])}">' if D.get("url") else ""}
<meta property="og:title" content="{e(D["nombre"])}">
<meta property="og:description" content="{e(D.get("frase",""))}">
<meta property="og:type" content="{"restaurant" if L["id"] == "carta" else "business.business"}">
{f'<meta property="og:image" content="{e(D["fotos"]["portada"])}">' if D.get("fotos",{}).get("portada") else ""}
<meta name="theme-color" content="{e(c1)}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Gloock&family=Figtree:wght@400;500;700&family=Caveat:wght@600&display=swap" rel="stylesheet">
<link rel="preload" as="image" href="{e(D["fotos"]["portada"])}">
<script type="application/ld+json">{json.dumps(sch, ensure_ascii=False)}</script>
<style>
:root{{--c1:{c1};--c2:{c2};--ink:#1f1b18;--muted:#6d655e;--paper:#ffffff;--tint:color-mix(in srgb,var(--c2) 14%,#fff);--chalk:#2d2f2c}}
*{{box-sizing:border-box;min-width:0}}
html{{scroll-behavior:smooth;scroll-padding-top:76px}}
body{{margin:0;background:var(--paper);color:var(--ink);font:17px/1.6 Figtree,system-ui,sans-serif}}
a{{color:inherit}}
img{{max-width:100%;display:block}}
h1,h2{{font-family:Gloock,Georgia,serif;font-weight:400;line-height:1.05;margin:0}}
h2{{font-size:clamp(34px,5vw,52px);color:var(--c1)}}
.wrap{{max-width:1160px;margin:0 auto;padding:0 max(5vw,18px)}}
.demo{{background:#111;color:#fff;text-align:center;font-size:14px;padding:6px 12px}}
/* Cabecera */
header{{position:sticky;top:0;z-index:20;background:color-mix(in srgb,var(--paper) 92%,transparent);backdrop-filter:blur(8px);border-bottom:1px solid #eee7df}}
.bar{{display:flex;align-items:center;justify-content:space-between;gap:16px;height:68px}}
.logo-txt{{font-family:Gloock,serif;font-size:26px;color:var(--c1);text-decoration:none}}
.logo-img{{height:46px;width:auto}}
nav{{display:flex;gap:22px;align-items:center}}
nav a{{text-decoration:none;font-weight:500}}
nav a:hover{{color:var(--c1)}}
.btn{{display:inline-flex;align-items:center;min-height:48px;padding:12px 24px;border-radius:999px;background:var(--c1);color:#fff;text-decoration:none;font-weight:700;transition:transform .15s,box-shadow .15s}}
.btn:hover{{transform:translateY(-2px);box-shadow:0 8px 20px color-mix(in srgb,var(--c1) 35%,transparent)}}
.btn.alt{{background:transparent;color:var(--c1);box-shadow:inset 0 0 0 2px var(--c1)}}
a:focus-visible,button:focus-visible{{outline:3px solid var(--c2);outline-offset:3px}}
/* Portada */
.hero{{position:relative;min-height:min(88vh,760px);display:grid;align-items:end;overflow:hidden;color:#fff}}
.hero>img{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;animation:kb 18s ease-out both}}
.hero::after{{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.15) 30%,rgba(0,0,0,.72))}}
@keyframes kb{{from{{transform:scale(1.12)}}to{{transform:scale(1)}}}}
.hero .wrap{{position:relative;z-index:1;display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr);gap:40px;align-items:end;padding-bottom:56px;width:100%}}
.hero h1{{font-size:clamp(46px,8vw,96px)}}
.hero p{{font-size:clamp(18px,2vw,21px);max-width:34ch;margin:14px 0 24px}}
.estado{{display:inline-flex;align-items:center;gap:10px;background:rgba(0,0,0,.45);border-radius:999px;padding:6px 14px 6px 10px;font-size:15px;margin-bottom:18px}}
.estado i{{width:10px;height:10px;border-radius:50%;background:#9ca3af}}
.estado.on i{{background:#34d399;box-shadow:0 0 0 0 rgba(52,211,153,.7);animation:pulse 2s infinite}}
@keyframes pulse{{70%{{box-shadow:0 0 0 10px rgba(52,211,153,0)}}100%{{box-shadow:0 0 0 0 rgba(52,211,153,0)}}}}
.acciones{{display:flex;flex-wrap:wrap;gap:12px}}
.hero .btn.alt{{color:#fff;box-shadow:inset 0 0 0 2px #fff}}
/* La pizarra: el elemento protagonista */
.pizarra{{background:var(--chalk);color:#f4f1ea;border:12px solid #6b4a2f;border-radius:10px;padding:22px 26px 26px;box-shadow:0 24px 50px rgba(0,0,0,.45);transform:rotate(-1.5deg)}}
.pizarra h3{{font-family:Caveat,cursive;font-size:34px;margin:0 0 6px;font-weight:600;color:var(--c2)}}
.pizarra ul{{list-style:none;margin:0;padding:0}}
.pizarra li b{{white-space:nowrap}}
.pizarra.tarjeta li{{animation-delay:calc(1.2s + var(--i)*.4s)}}
.pizarra li{{display:flex;justify-content:space-between;gap:16px;font-family:Caveat,cursive;font-size:27px;padding:4px 0;border-bottom:1px dashed rgba(255,255,255,.18);clip-path:inset(0 100% 0 0);animation:tiza .9s ease-out forwards;animation-delay:calc(.6s + var(--i)*.55s)}}
@keyframes tiza{{to{{clip-path:inset(0 0 0 0)}}}}
.pizarra.tarjeta{{background:#fff;color:var(--ink);border:0;border-radius:22px;transform:none;box-shadow:0 30px 60px rgba(0,0,0,.35)}}
.pizarra.tarjeta h3{{font-family:Figtree,sans-serif;font-size:20px;font-weight:700;color:var(--c1)}}
.pizarra.tarjeta li{{font-family:Figtree,sans-serif;font-size:18px;border-bottom:1px solid #eee;padding:12px 0}}
.pizarra.tarjeta li b{{color:var(--c1)}}
.caja{{display:flex;align-items:center;gap:10px;border:2px solid var(--c1);border-radius:14px;padding:12px 14px;margin:4px 0 12px;font-size:18px;min-height:52px}}
.caja svg{{width:20px;height:20px;flex:none;stroke:var(--c1)}}
.caja span::after{{content:"";display:inline-block;width:2px;height:1.1em;background:var(--c1);margin-left:2px;vertical-align:-3px;animation:cursor 1s steps(1) infinite}}
@keyframes cursor{{50%{{opacity:0}}}}
/* Valoración */
.nota{{background:var(--c1);color:#fff}}
.nota .wrap{{display:flex;flex-wrap:wrap;gap:12px 34px;align-items:center;justify-content:center;padding-block:22px;font-size:18px}}
.nota b{{font-family:Gloock,serif;font-size:34px;font-weight:400}}
/* Secciones */
section.band{{padding:clamp(56px,8vw,96px) 0}}
.tint{{background:var(--tint)}}
.cab{{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:end;gap:16px;margin-bottom:28px}}
.cab p{{margin:0;color:var(--muted);max-width:44ch}}
/* Carta */
[role=tablist]{{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:26px}}
[role=tab]{{min-height:44px;padding:8px 20px;border-radius:999px;border:2px solid var(--c1);background:transparent;color:var(--c1);font:inherit;font-weight:700;cursor:pointer}}
[role=tab][aria-selected=true]{{background:var(--c1);color:#fff}}
.menu{{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:4px 48px}}
.menu li{{padding:14px 0;border-bottom:1px solid color-mix(in srgb,var(--c2) 40%,transparent)}}
.pl{{display:flex;align-items:baseline;gap:10px}}
.n{{font-weight:700;font-size:18px}}
.dots{{flex:1;border-bottom:2px dotted color-mix(in srgb,var(--ink) 30%,transparent);transform:translateY(-4px)}}
.pr{{font-family:Gloock,serif;font-size:21px;color:var(--c1);white-space:nowrap}}
.menu p{{margin:2px 0 0;color:var(--muted);font-size:15px}}
[role=tabpanel]{{animation:aparece .35s ease-out}}
@keyframes aparece{{from{{opacity:0;transform:translateY(8px)}}}}
/* Galería */
.gal{{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(260px,38%);gap:16px;overflow-x:auto;scroll-snap-type:x mandatory;padding-bottom:10px}}
.gal figure{{margin:0;scroll-snap-align:start;border-radius:14px;overflow:hidden;aspect-ratio:4/3}}
.gal img{{width:100%;height:100%;object-fit:cover;transition:transform .5s}}
.gal figure:hover img{{transform:scale(1.05)}}
.galnav{{display:flex;gap:10px}}
.galnav button{{width:48px;height:48px;border-radius:50%;border:2px solid var(--c1);background:transparent;color:var(--c1);font-size:22px;cursor:pointer}}
/* Horario y cómo llegar */
.dos{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:40px;align-items:start}}
table{{width:100%;border-collapse:collapse;font-size:17px}}
th,td{{text-align:left;padding:11px 0;border-bottom:1px solid #e8e1d9}}
th{{font-weight:500}}
tr.hoy th,tr.hoy td{{color:var(--c1);font-weight:700}}
.donde address{{font-style:normal;font-size:19px;margin:10px 0 20px}}
.donde .acciones .btn.alt{{color:var(--c1)}}
/* Pie */
footer{{background:var(--ink);color:#d9d2ca;padding:44px 0;font-size:15px}}
footer .wrap{{display:flex;flex-wrap:wrap;gap:18px 40px;justify-content:space-between}}
footer a{{color:#fff}}
.creditos{{color:#9a928a;font-size:13px}}
/* WhatsApp flotante */
.wa{{position:fixed;right:18px;bottom:18px;z-index:30;width:60px;height:60px;border-radius:50%;background:#25d366;display:grid;place-items:center;box-shadow:0 10px 24px rgba(0,0,0,.25);animation:late 6s ease-in-out 3s infinite}}
.wa svg{{width:32px;height:32px;fill:#fff}}
@keyframes late{{0%,90%,100%{{transform:scale(1)}}93%{{transform:scale(1.14)}}96%{{transform:scale(.96)}}}}
/* Aparición al hacer scroll (una vez por sección) */
.rev{{opacity:0;transform:translateY(24px);transition:opacity .7s ease,transform .7s ease}}
.rev.vis{{opacity:1;transform:none}}
@media (max-width:820px){{nav{{display:none}}.logo-txt{{font-size:22px}}.hero{{min-height:auto;padding-top:120px}}.hero .wrap,.dos{{grid-template-columns:minmax(0,1fr)}}.pizarra{{transform:none;border-width:8px;padding:16px 18px}}.pizarra h3{{font-size:28px}}.pizarra li{{font-size:22px}}.pizarra li b{{white-space:nowrap}}.gal{{grid-auto-columns:80%}}.demo{{font-size:12px}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important;transition:none!important}}.pizarra li{{clip-path:none}}.rev{{opacity:1;transform:none}}}}
</style>
</head>
<body>
{'<div class="demo">Maqueta de ejemplo de horiqo · negocio y datos ficticios</div>' if D.get("demo") else ""}
<header><div class="wrap bar">
  <a href="#" class="logo-txt" aria-label="{e(D["nombre"])}, inicio">{logo}</a>
  <nav aria-label="Principal"><a href="#{e(L["id"])}">{e(L.get("nav", L["titulo"]))}</a><a href="#galeria">Galería</a><a href="#horario">Horario</a>{reservar}</nav>
</div></header>

<main>
<section class="hero" aria-label="Portada">
  <img src="{e(D["fotos"]["portada"])}" alt="{e(D.get("portada_alt") or ("Interior de " + D["nombre"]))}" fetchpriority="high">
  <div class="wrap">
    <div>
      <div class="estado" id="estado"><i></i><span>Consultando horario…</span></div>
      <h1>{e(D["nombre"])}</h1>
      <p>{e(D.get("frase",""))}</p>
      <div class="acciones">{reservar}<a class="btn alt" href="#{e(L["id"])}">{e(D.get("cta2", "Ver la carta"))}</a></div>
    </div>
    {f'<aside class="pizarra{"" if P.get("estilo") == "pizarra" else " tarjeta"}" aria-label="{e(P.get("titulo",""))}"><h3>{e(P.get("titulo",""))}</h3>{f'<div class="caja" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke-width="2.5"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></svg><span id="busca" data-t="{e(busca)}"></span></div>' if busca else ""}<ul>{pizarra}</ul></aside>' if pizarra else ""}
  </div>
</section>

{f'<div class="nota"><div class="wrap"><span><b>{str(val["nota"]).replace(".", ",")}</b> de 5 en {e(val["fuente"])}</span><span><b data-contar="{int(val["resenas"])}">{int(val["resenas"])}</b> opiniones</span></div></div>' if val else ""}

<section class="band" id="{e(L["id"])}"><div class="wrap rev">
  <div class="cab"><h2>{e(L["titulo"])}</h2>{f"<p>{e(L.get('nota'))}</p>" if L.get("nota") else ""}</div>
  {f'<div role="tablist" aria-label="{e(L["titulo"])}">{tabs}</div>' if tabs else ""}
  {paneles}
</div></section>

{f'<section class="band tint" id="galeria"><div class="wrap rev"><div class="cab"><h2>{e(D.get("galeria_titulo") or ("Así se está en " + D["nombre"]))}</h2><div class="galnav"><button type="button" id="gPrev" aria-label="Foto anterior">‹</button><button type="button" id="gNext" aria-label="Foto siguiente">›</button></div></div><div class="gal" id="gal">{galeria}</div></div></section>' if galeria else ""}

<section class="band" id="horario"><div class="wrap dos rev">
  <div><h2>Horario</h2><table aria-label="Horario de apertura"><tbody>{"".join(filas)}</tbody></table></div>
  <div class="donde"><h2>Cómo llegar</h2><address>{e(dir_txt)}</address>
    <div class="acciones"><a class="btn" href="{e(maps)}" target="_blank" rel="noopener">Abrir en Google Maps</a>{f'<a class="btn alt" href="tel:{e(tel)}">Llamar</a>' if tel else ""}</div>
  </div>
</div></section>
</main>

<footer><div class="wrap">
  <div><strong style="color:#fff">{e(D["nombre"])}</strong><br>{e(dir_txt)}<br>{f'<a href="tel:{e(tel)}">{e(tel)}</a>' if tel else ""}</div>
  <div>{"<br>".join(f'<a href="{e(u)}" target="_blank" rel="noopener">{e(k.capitalize())}</a>' for k, u in D.get("redes", {}).items())}</div>
  <div>Web hecha por <a href="https://horiqo.com" target="_blank" rel="noopener">horiqo</a><br><span class="creditos">{e(D.get("creditos_fotos",""))}</span></div>
</div></footer>

{f'<a class="wa" href="{e(wa_link)}" target="_blank" rel="noopener" aria-label="Escribir por WhatsApp"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.1l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.7.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.1 5.1 0 0 0 1.1 2.7 11.7 11.7 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6a2.7 2.7 0 0 0 1.8-1.3 2.2 2.2 0 0 0 .2-1.3c-.1-.1-.3-.2-.6-.3z"/></svg></a>' if wa_link else ""}

<script>
{{
  // Abierto ahora / cerrado, calculado con el horario del JSON (hora de España)
  const H = {horario_json};
  const DIAS = ["domingo","lunes","martes","miercoles","jueves","viernes","sabado"];
  const ahora = new Date(new Date().toLocaleString("en-US", {{ timeZone: "Europe/Madrid" }}));
  const min = (t) => {{ const [h, m] = t.split(":").map(Number); return h * 60 + m; }};
  const tramos = (d) => (H[d] || "").split(",").filter(Boolean).map((t) => t.split("-").map(min));
  const m = ahora.getHours() * 60 + ahora.getMinutes();
  const hoy = DIAS[ahora.getDay()], ayer = DIAS[(ahora.getDay() + 6) % 7];
  let abierto = null;
  for (const [a, b] of tramos(hoy)) {{ const fin = b <= a ? b + 1440 : b; if (m >= a && m < fin) abierto = fin; }}
  for (const [a, b] of tramos(ayer)) {{ if (b <= a && m < b) abierto = b; }}
  const fmt = (x) => `${{String(Math.floor(x / 60) % 24).padStart(2, "0")}}:${{String(x % 60).padStart(2, "0")}}`;
  const est = document.getElementById("estado");
  if (abierto !== null) {{ est.classList.add("on"); est.lastElementChild.textContent = `Abierto ahora · cierra a las ${{fmt(abierto)}}`; }}
  else {{ const sig = tramos(hoy).find(([a]) => a > m); est.lastElementChild.textContent = sig ? `Cerrado · abrimos a las ${{fmt(sig[0])}}` : "Cerrado ahora"; }}
  const fila = document.querySelector(`tr[data-dia="${{(ahora.getDay() + 6) % 7}}"]`); if (fila) fila.classList.add("hoy");

  // Buscador que se escribe solo (recambios)
  const bu = document.getElementById("busca");
  if (bu) {{ const t = bu.dataset.t; if (matchMedia("(prefers-reduced-motion: reduce)").matches) bu.textContent = t; else {{ let k = 0; const w = () => {{ bu.textContent = t.slice(0, ++k); if (k < t.length) setTimeout(w, 90); }}; setTimeout(w, 500); }} }}

  // Carta por pestañas (con teclado)
  const tabs = [...document.querySelectorAll("[role=tab]")];
  const sel = (t) => {{ tabs.forEach((x) => {{ const on = x === t; x.setAttribute("aria-selected", on); x.tabIndex = on ? 0 : -1; document.getElementById(x.getAttribute("aria-controls")).hidden = !on; }}); t.focus(); }};
  tabs.forEach((t, i) => {{ t.addEventListener("click", () => sel(t)); t.addEventListener("keydown", (ev) => {{ if (ev.key === "ArrowRight") sel(tabs[(i + 1) % tabs.length]); if (ev.key === "ArrowLeft") sel(tabs[(i - 1 + tabs.length) % tabs.length]); }}); }});

  // Galería
  const g = document.getElementById("gal");
  if (g) {{ const paso = () => g.clientWidth * 0.8; document.getElementById("gNext").onclick = () => g.scrollBy({{ left: paso(), behavior: "smooth" }}); document.getElementById("gPrev").onclick = () => g.scrollBy({{ left: -paso(), behavior: "smooth" }}); }}

  // Aparición al hacer scroll + contador de opiniones
  const io = new IntersectionObserver((es) => es.forEach((x) => {{ if (!x.isIntersecting) return; x.target.classList.add("vis"); io.unobserve(x.target); }}), {{ threshold: 0.15 }});
  document.querySelectorAll(".rev").forEach((x) => io.observe(x));
  const quieto = matchMedia("(prefers-reduced-motion: reduce)").matches;
  document.querySelectorAll("[data-contar]").forEach((el) => {{
    if (quieto) return; const fin = +el.dataset.contar; el.textContent = "0";
    const co = new IntersectionObserver(([x]) => {{ if (!x.isIntersecting) return; co.disconnect(); const t0 = performance.now();
      const f = (t) => {{ const p = Math.min(1, (t - t0) / 1200); el.textContent = Math.round(fin * (1 - Math.pow(1 - p, 3))); if (p < 1) requestAnimationFrame(f); }}; requestAnimationFrame(f); }});
    co.observe(el);
  }});
}}
</script>
</body>
</html>
"""
open(OUT, "w", encoding="utf-8").write(page)
print("ok", OUT, len(page))
