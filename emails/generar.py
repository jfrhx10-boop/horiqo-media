#!/usr/bin/env python3
"""Plantillas de email de horiqo (HTML de tablas, estilos en línea, compatible con Gmail/Outlook/móvil).
Variables con triple llave {{{VAR}}} para Resend; en el plugin PHP se sustituyen con str_replace."""
import json
INK="#16181d"; LIMA="#c6f432"; GRIS="#5d636e"; FONDO="#f3f4f6"; LINEA="#e5e7eb"
F="Arial, Helvetica, sans-serif"

def base(preheader, cuerpo):
    return f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><meta http-equiv="X-UA-Compatible" content="IE=edge"><title>horiqo</title></head>
<body style="margin:0;padding:0;background-color:{FONDO};">
<div style="display:none;max-height:0;overflow:hidden;font-size:1px;line-height:1px;color:{FONDO};">{preheader}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="{FONDO}" style="background-color:{FONDO};">
<tr><td align="center" style="padding-top:32px;padding-bottom:32px;padding-left:12px;padding-right:12px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="max-width:560px;">
<tr><td style="padding-bottom:18px;padding-left:4px;font-family:{F};font-size:24px;line-height:28px;font-weight:bold;color:{INK};letter-spacing:-0.5px;">horiqo<span style="color:{LIMA};">.</span></td></tr>
<tr><td bgcolor="#ffffff" style="background-color:#ffffff;border-radius:16px;padding-top:36px;padding-bottom:36px;padding-left:36px;padding-right:36px;">
{cuerpo}
</td></tr>
<tr><td style="padding-top:20px;padding-left:4px;padding-right:4px;font-family:{F};font-size:12px;line-height:18px;color:{GRIS};">
horiqo · Webs, SEO y GEO para negocios · <a href="https://horiqo.com" style="color:{GRIS};text-decoration:underline;">horiqo.com</a><br>
Recibes este correo porque has pedido una propuesta en horiqo.com. Si no has sido tú, ignóralo.
</td></tr>
</table></td></tr></table></body></html>"""

def h1(t): return f'<p style="margin:0;padding-bottom:14px;font-family:{F};font-size:24px;line-height:30px;font-weight:bold;color:{INK};">{t}</p>'
def p(t): return f'<p style="margin:0;padding-bottom:16px;font-family:{F};font-size:16px;line-height:24px;color:{INK};">{t}</p>'
def nota(t): return f'<p style="margin:0;padding-top:8px;font-family:{F};font-size:13px;line-height:20px;color:{GRIS};">{t}</p>'
def boton(texto, url):
    return f"""<table role="presentation" cellpadding="0" cellspacing="0" border="0" style="margin-top:8px;margin-bottom:20px;"><tr>
<td bgcolor="{INK}" style="background-color:{INK};border-radius:999px;">
<a href="{url}" style="display:inline-block;padding-top:14px;padding-bottom:14px;padding-left:28px;padding-right:28px;font-family:{F};font-size:16px;line-height:20px;font-weight:bold;color:#ffffff;text-decoration:none;">{texto}</a>
</td></tr></table>"""
def codigo_caja(c):
    return f"""<table role="presentation" cellpadding="0" cellspacing="0" border="0" style="margin-top:4px;margin-bottom:20px;"><tr>
<td bgcolor="{LIMA}" style="background-color:{LIMA};border-radius:12px;padding-top:16px;padding-bottom:16px;padding-left:28px;padding-right:28px;font-family:'Courier New', Courier, monospace;font-size:34px;line-height:38px;font-weight:bold;letter-spacing:8px;color:{INK};">{c}</td></tr></table>"""
def resumen(filas):
    tr="".join(f'<tr><td style="padding-top:10px;padding-bottom:10px;border-bottom:1px solid {LINEA};font-family:{F};font-size:14px;line-height:20px;color:{GRIS};">{a}</td><td align="right" style="padding-top:10px;padding-bottom:10px;border-bottom:1px solid {LINEA};font-family:{F};font-size:14px;line-height:20px;font-weight:bold;color:{INK};">{b}</td></tr>' for a,b in filas)
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin-bottom:22px;">{tr}</table>'

T={}
T["codigo"]=dict(asunto="Tu código de horiqo: {{{CODIGO}}}",
  html=base("Tu código para pedir tu propuesta. Caduca en 10 minutos.",
    h1("Tu código de verificación")+p("Hola {{{NOMBRE}}}, escribe este código en el cuestionario para seguir con tu propuesta:")+codigo_caja("{{{CODIGO}}}")+nota("Caduca en 10 minutos. Si no lo has pedido tú, ignora este correo.")),
  texto="Hola {{{NOMBRE}}},\n\nTu código para pedir tu propuesta es: {{{CODIGO}}}\n\nCaduca en 10 minutos. Si no lo has pedido tú, ignora este correo.\n\nhoriqo · horiqo.com",
  vars={"NOMBRE":"","CODIGO":""})
T["duplicado"]=dict(asunto="Ya tienes tu propuesta de horiqo",
  html=base("Ya nos pediste una propuesta con estos datos.",
    h1("Ya tienes tu propuesta")+p("Hola {{{NOMBRE}}}, ya nos pediste una propuesta con este email o este teléfono, así que no hace falta repetir el cuestionario.")+p("Si no la encuentras o quieres cambiar algo, responde a este correo y te la reenviamos.")),
  texto="Hola {{{NOMBRE}}},\n\nYa nos pediste una propuesta con este email o este teléfono. Si no la encuentras o quieres cambiar algo, responde a este correo y te la reenviamos.\n\nhoriqo · horiqo.com",
  vars={"NOMBRE":""})
T["propuesta"]=dict(asunto="{{{NEGOCIO}}}: tu propuesta de web está lista",
  html=base("Hemos preparado la primera versión de tu web. Échale un vistazo.",
    h1("Tu propuesta está lista")+p("Hola {{{NOMBRE}}}, hemos preparado la primera versión de la web de <strong>{{{NEGOCIO}}}</strong> con lo que nos contaste. Ábrela desde el móvil o el ordenador:")
    +boton("Ver mi propuesta","{{{MAQUETA_URL}}}")
    +resumen([("Tipo de web","{{{TIPO_WEB}}}"),("Extras","{{{EXTRAS}}}"),("Plazo","{{{PLAZO}}}"),("Precio","{{{PRECIO}}} € + IVA")])
    +p("¿Quieres cambiar algo? Responde a este correo con lo que sea: textos, colores, fotos o secciones. Si te encaja tal cual, dinos «adelante» y nos ponemos con ella.")
    +nota("Es una propuesta: los textos y fotos son de ejemplo hasta que nos pases los tuyos.")),
  texto="Hola {{{NOMBRE}}},\n\nHemos preparado la primera versión de la web de {{{NEGOCIO}}}:\n{{{MAQUETA_URL}}}\n\nTipo de web: {{{TIPO_WEB}}}\nExtras: {{{EXTRAS}}}\nPlazo: {{{PLAZO}}}\nPrecio: {{{PRECIO}}} € + IVA\n\n¿Quieres cambiar algo? Responde a este correo. Si te encaja, dinos «adelante».\n\nhoriqo · horiqo.com",
  vars={"NOMBRE":"","NEGOCIO":"tu negocio","MAQUETA_URL":"https://horiqo.com","TIPO_WEB":"Web Light","EXTRAS":"Ninguno","PLAZO":"A convenir","PRECIO":"249"})
T["recordatorio"]=dict(asunto="¿Has podido ver la web de {{{NEGOCIO}}}?",
  html=base("Tu propuesta sigue disponible.",
    h1("¿Le has echado un vistazo?")+p("Hola {{{NOMBRE}}}, hace unos días te mandamos la propuesta de web para <strong>{{{NEGOCIO}}}</strong>. Sigue disponible aquí:")
    +boton("Ver mi propuesta","{{{MAQUETA_URL}}}")
    +p("Si tienes dudas o quieres algún cambio, responde a este correo. Y si ahora no es el momento, también nos vale saberlo.")),
  texto="Hola {{{NOMBRE}}},\n\nHace unos días te mandamos la propuesta de web para {{{NEGOCIO}}}. Sigue disponible aquí:\n{{{MAQUETA_URL}}}\n\nSi tienes dudas o quieres algún cambio, responde a este correo.\n\nhoriqo · horiqo.com",
  vars={"NOMBRE":"","NEGOCIO":"tu negocio","MAQUETA_URL":"https://horiqo.com"})
json.dump(T,open("plantillas.json","w"),ensure_ascii=False,indent=1)
for k,v in T.items(): open(f"{k}.html","w").write(v["html"])
print("ok")
