#!/usr/bin/env python3
"""Plantillas de email de horiqo (HTML de tablas, estilos en línea, compatible con Gmail/Outlook/móvil).
Variables con triple llave {{{VAR}}} para Resend; en el plugin PHP se sustituyen con str_replace."""
import json
INK="#16181d"; LIMA="#c6f432"; GRIS="#5d636e"; FONDO="#f3f4f6"; LINEA="#e5e7eb"
F="Sora, Arial, Helvetica, sans-serif"

def base(preheader, cuerpo, titular="", etiqueta=""):
    eti = f'<p style="margin:0;padding-bottom:10px;font-family:{F};font-size:13px;line-height:18px;font-weight:bold;color:{LIMA};">{etiqueta}</p>' if etiqueta else ""
    tit = f'<p style="margin:0;font-family:{F};font-size:30px;line-height:36px;font-weight:bold;color:#ffffff;letter-spacing:-0.5px;">{titular}</p>' if titular else ""
    return f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><meta http-equiv="X-UA-Compatible" content="IE=edge"><title>horiqo</title>
<link href="https://fonts.googleapis.com/css2?family=Sora:wght@400;700&display=swap" rel="stylesheet"></head>
<body style="margin:0;padding:0;background-color:{FONDO};">
<div style="display:none;max-height:0;overflow:hidden;font-size:1px;line-height:1px;color:{FONDO};">{preheader}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="{FONDO}" style="background-color:{FONDO};">
<tr><td align="center" style="padding-top:28px;padding-bottom:28px;padding-left:12px;padding-right:12px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="max-width:580px;">
<tr><td bgcolor="{INK}" style="background-color:{INK};border-top-left-radius:20px;border-top-right-radius:20px;padding-top:28px;padding-bottom:32px;padding-left:36px;padding-right:36px;">
<p style="margin:0;padding-bottom:26px;font-family:{F};font-size:22px;line-height:26px;font-weight:bold;color:#ffffff;letter-spacing:-0.5px;">horiqo<span style="color:{LIMA};">.</span></p>
{eti}{tit}
</td></tr>
<tr><td bgcolor="{LIMA}" style="background-color:{LIMA};height:6px;line-height:6px;font-size:6px;">&nbsp;</td></tr>
<tr><td bgcolor="#ffffff" style="background-color:#ffffff;border-bottom-left-radius:20px;border-bottom-right-radius:20px;padding-top:32px;padding-bottom:36px;padding-left:36px;padding-right:36px;">
{cuerpo}
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin-top:12px;"><tr><td style="border-top:1px solid {LINEA};padding-top:18px;font-family:{F};font-size:14px;line-height:20px;color:{INK};"><strong>El equipo de horiqo</strong><br><span style="color:{GRIS};">info@horiqo.com · horiqo.com</span></td></tr></table>
</td></tr>
<tr><td align="center" style="padding-top:22px;padding-left:8px;padding-right:8px;font-family:{F};font-size:12px;line-height:18px;color:{GRIS};">
<strong style="color:{INK};">Automatiza. Aparece. Crece.</strong><br>
Webs, SEO y GEO para negocios · <a href="https://horiqo.com" style="color:{GRIS};text-decoration:underline;">horiqo.com</a><br>
Recibes este correo porque has pedido una propuesta en horiqo.com. Si no has sido tú, ignóralo.
</td></tr>
</table></td></tr></table></body></html>"""

def h1(t): return f'<p style="margin:0;padding-bottom:14px;font-family:{F};font-size:24px;line-height:30px;font-weight:bold;color:{INK};">{t}</p>'
def p(t): return f'<p style="margin:0;padding-bottom:16px;font-family:{F};font-size:16px;line-height:24px;color:{INK};">{t}</p>'
def nota(t): return f'<p style="margin:0;padding-top:8px;font-family:{F};font-size:13px;line-height:20px;color:{GRIS};">{t}</p>'
def boton(texto, url):
    return f"""<table role="presentation" cellpadding="0" cellspacing="0" border="0" style="margin-top:8px;margin-bottom:20px;"><tr>
<td bgcolor="{LIMA}" style="background-color:{LIMA};border-radius:999px;">
<a href="{url}" style="display:inline-block;padding-top:16px;padding-bottom:16px;padding-left:32px;padding-right:32px;font-family:{F};font-size:16px;line-height:20px;font-weight:bold;color:{INK};text-decoration:none;">{texto} &rarr;</a>
</td></tr></table>"""
def codigo_caja(c):
    return f"""<table role="presentation" cellpadding="0" cellspacing="0" border="0" style="margin-top:4px;margin-bottom:20px;"><tr>
<td bgcolor="{LIMA}" style="background-color:{FONDO};border:2px solid {INK};border-radius:12px;padding-top:16px;padding-bottom:16px;padding-left:28px;padding-right:28px;font-family:'Courier New', Courier, monospace;font-size:34px;line-height:38px;font-weight:bold;letter-spacing:8px;color:{INK};">{c}</td></tr></table>"""
def resumen(filas):
    tr="".join(f'<tr><td style="padding-top:10px;padding-bottom:10px;border-bottom:1px solid {LINEA};font-family:{F};font-size:14px;line-height:20px;color:{GRIS};">{a}</td><td align="right" style="padding-top:10px;padding-bottom:10px;border-bottom:1px solid {LINEA};font-family:{F};font-size:14px;line-height:20px;font-weight:bold;color:{INK};">{b}</td></tr>' for a,b in filas)
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin-bottom:22px;">{tr}</table>'

T={}
T["codigo"]=dict(asunto="Tu código de horiqo: {{{CODIGO}}}",
  html=base("Tu código para pedir tu propuesta. Caduca en 10 minutos.", titular="Tu código de verificación", etiqueta="Paso 1 de 2", cuerpo=
    p("Hola {{{NOMBRE}}}, escribe este código en el cuestionario para seguir con tu propuesta:")+codigo_caja("{{{CODIGO}}}")+nota("Caduca en 10 minutos. Si no lo has pedido tú, ignora este correo.")),
  texto="Hola {{{NOMBRE}}},\n\nTu código para pedir tu propuesta es: {{{CODIGO}}}\n\nCaduca en 10 minutos. Si no lo has pedido tú, ignora este correo.\n\nhoriqo · horiqo.com",
  vars={"NOMBRE":"","CODIGO":""})
T["duplicado"]=dict(asunto="Ya tienes tu propuesta de horiqo",
  html=base("Ya nos pediste una propuesta con estos datos.", titular="Ya tienes tu propuesta", cuerpo=
    p("Hola {{{NOMBRE}}}, ya nos pediste una propuesta con este email o este teléfono, así que no hace falta repetir el cuestionario.")+p("Si no la encuentras o quieres cambiar algo, responde a este correo y te la reenviamos.")),
  texto="Hola {{{NOMBRE}}},\n\nYa nos pediste una propuesta con este email o este teléfono. Si no la encuentras o quieres cambiar algo, responde a este correo y te la reenviamos.\n\nhoriqo · horiqo.com",
  vars={"NOMBRE":""})
T["propuesta"]=dict(asunto="{{{NEGOCIO}}}: tu propuesta de web está lista",
  html=base("Hemos preparado la primera versión de tu web. Échale un vistazo.", titular="Tu web ya tiene cara", etiqueta="Propuesta para {{{NEGOCIO}}}", cuerpo=
    p("Hola {{{NOMBRE}}}, hemos preparado la primera versión de la web de <strong>{{{NEGOCIO}}}</strong> con lo que nos contaste. Ábrela desde el móvil o el ordenador:")
    +boton("Ver mi propuesta","{{{MAQUETA_URL}}}")
    +resumen([("Tipo de web","{{{TIPO_WEB}}}"),("Extras","{{{EXTRAS}}}"),("Plazo","{{{PLAZO}}}"),("Precio","{{{PRECIO}}} € + IVA")])
    +p("¿Quieres cambiar algo? Responde a este correo con lo que sea: textos, colores, fotos o secciones. Si te encaja tal cual, dinos «adelante» y nos ponemos con ella.")
    +nota("La propuesta está disponible durante 48 horas. Los textos y fotos son de ejemplo hasta que nos pases los tuyos.")),
  texto="Hola {{{NOMBRE}}},\n\nHemos preparado la primera versión de la web de {{{NEGOCIO}}}:\n{{{MAQUETA_URL}}}\n\nTipo de web: {{{TIPO_WEB}}}\nExtras: {{{EXTRAS}}}\nPlazo: {{{PLAZO}}}\nPrecio: {{{PRECIO}}} € + IVA\n\nEstá disponible durante 48 horas. ¿Quieres cambiar algo? Responde a este correo. Si te encaja, dinos «adelante».\n\nhoriqo · horiqo.com",
  vars={"NOMBRE":"","NEGOCIO":"tu negocio","MAQUETA_URL":"https://horiqo.com","TIPO_WEB":"Web Light","EXTRAS":"Ninguno","PLAZO":"A convenir","PRECIO":"249"})
T["recordatorio"]=dict(asunto="{{{NEGOCIO}}}: tu propuesta caduca mañana",
  html=base("Te quedan 24 horas para ver tu propuesta.", titular="Te quedan 24 horas", etiqueta="Propuesta para {{{NEGOCIO}}}", cuerpo=
    p("Hola {{{NOMBRE}}}, ayer te mandamos la propuesta de web para <strong>{{{NEGOCIO}}}</strong>. Estará disponible hasta mañana a esta hora:")
    +boton("Ver mi propuesta","{{{MAQUETA_URL}}}")
    +p("Si tienes dudas o quieres algún cambio, responde a este correo. Y si ahora no es el momento, también nos vale saberlo.")),
  texto="Hola {{{NOMBRE}}},\n\nAyer te mandamos la propuesta de web para {{{NEGOCIO}}}. Estará disponible hasta mañana a esta hora:\n{{{MAQUETA_URL}}}\n\nSi tienes dudas o quieres algún cambio, responde a este correo.\n\nhoriqo · horiqo.com",
  vars={"NOMBRE":"","NEGOCIO":"tu negocio","MAQUETA_URL":"https://horiqo.com"})
# Internos (para Juan)
T["revision"]=dict(asunto="Revisar: {{{NEGOCIO}}} · {{{PRECIO}}} €",
  html=base("Nueva propuesta lista para revisar.", titular="Nueva propuesta para revisar", etiqueta="{{{NEGOCIO}}} · {{{SECTOR}}}", cuerpo=
    p("Ha entrado una propuesta nueva. La maqueta tarda uno o dos minutos en estar publicada.")
    +boton("Ver la maqueta","{{{MAQUETA_URL}}}")
    +resumen([("Contacto","{{{NOMBRE}}}"),("Teléfono","{{{TELEFONO}}}"),("Email","{{{EMAIL}}}"),("Tipo de negocio","{{{DETALLE}}}"),("Tipo de web","{{{TIPO_WEB}}}"),("Extras","{{{EXTRAS}}}"),("Plazo","{{{PLAZO}}}"),("Fotos propias","{{{FOTOS}}}"),("Precio","{{{PRECIO}}} € + IVA")])
    +boton("Aprobar en Airtable","{{{AIRTABLE_URL}}}")
    +nota("Para enviarla, pon la fila en «Aprobada». Al cliente le llega el correo y empieza su cuenta atrás de 48 horas; después te mando el botón de WhatsApp.")),
  texto="Nueva propuesta: {{{NEGOCIO}}} ({{{SECTOR}}})\nMaqueta: {{{MAQUETA_URL}}}\nContacto: {{{NOMBRE}}} · {{{TELEFONO}}} · {{{EMAIL}}}\nPrecio: {{{PRECIO}}} € + IVA\n\nAprobar: {{{AIRTABLE_URL}}}",
  vars={"NEGOCIO":"","SECTOR":"","MAQUETA_URL":"https://horiqo.com","NOMBRE":"","TELEFONO":"","EMAIL":"","DETALLE":"","TIPO_WEB":"","EXTRAS":"","PLAZO":"","FOTOS":"","PRECIO":"249","AIRTABLE_URL":"https://airtable.com"})
T["enviada"]=dict(asunto="Enviada: {{{NEGOCIO}}} · mándala por WhatsApp",
  html=base("Propuesta enviada. Falta el WhatsApp.", titular="Propuesta enviada", etiqueta="{{{NEGOCIO}}}", cuerpo=
    p("{{{NOMBRE}}} ya tiene la propuesta en su correo. La cuenta atrás termina el <strong>{{{CADUCA}}}</strong>; a las 24 horas le llega el recordatorio y a las 48 la maqueta se borra.")
    +boton("Mandar por WhatsApp","{{{WHATSAPP_URL}}}")
    +nota("El botón abre WhatsApp con el mensaje ya escrito para {{{TELEFONO}}}. Solo tienes que pulsar enviar.")),
  texto="{{{NOMBRE}}} ({{{NEGOCIO}}}) ya tiene la propuesta. Caduca el {{{CADUCA}}}.\nMandar por WhatsApp: {{{WHATSAPP_URL}}}",
  vars={"NEGOCIO":"","NOMBRE":"","CADUCA":"","WHATSAPP_URL":"https://wa.me/","TELEFONO":""})
json.dump(T,open("plantillas.json","w"),ensure_ascii=False,indent=1)
for k,v in T.items(): open(f"{k}.html","w").write(v["html"])
print("ok")
