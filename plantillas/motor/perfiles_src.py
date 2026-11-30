#!/usr/bin/env python3
"""Genera motor/perfiles.json: una ficha por cada opción de «detalle» del cuestionario.
Cada ficha da los valores por defecto de la maqueta; lo que manda el cliente (nombre, frase, colores, fotos, logo…) los pisa.
Las listas son orientativas, sin precios inventados: se sustituyen por la carta/tarifa/listado que suba el cliente."""
import json, os

def it(*nombres): return [{"nombre": n} for n in nombres]
def sec(nombre, *items): return {"seccion": nombre, "items": it(*items)}
def pasos(tit, items, pregunta=None, opciones=None):
    p = {"modo": "pasos", "titulo": tit, "items": [{"texto": x} for x in items]}
    if opciones: p.update(pregunta=pregunta, opciones=opciones)
    return p
def citas(tit="Próximas citas libres", nota="Elige una hora y te la confirmamos por WhatsApp."):
    return {"modo": "citas", "titulo": tit, "nota": nota, "items": [{"texto": "Mañana · 10:30"}, {"texto": "Jueves · 17:00"}, {"texto": "Viernes · 9:15"}]}
def buscador(demo, refs, nota="Si no está en la lista, mándanos la referencia o una foto."):
    return {"modo": "buscador", "titulo": "Búscalo por referencia", "busqueda": demo, "nota": nota,
            "items": [{"texto": t, "valor": v, "busca": b} for t, v, b in refs]}
def pizarra(tit, items): return {"modo": "pizarra", "titulo": tit, "items": [{"texto": t, "valor": ""} for t in items]}
def tarjeta(tit, items): return {"modo": "tarjeta", "titulo": tit, "items": [{"texto": t, "valor": v} for t, v in items]}
def chips(tit, items, nota=""): return {"tipo": "chips", "titulo": tit, "nota": nota, "items": items}
def marcas(tit, items): return {"tipo": "marcas", "titulo": tit, "items": items}
def equipo(tit, nota=""): return {"tipo": "equipo", "titulo": tit, "nota": nota, "personas": []}  # se rellena con el equipo real

WA_CITA = {"texto": "Pedir cita por WhatsApp", "mensaje": "Hola, quería pedir cita"}
WA_PRESU = {"texto": "Pedir presupuesto", "mensaje": "Hola, quería un presupuesto para"}
WA_REF = {"texto": "Pedir por WhatsApp", "mensaje": "Hola, busco esta referencia:"}
WA_RESERVA = {"texto": "Reservar por WhatsApp", "mensaje": "Hola, quería reservar mesa"}
WA_TIENDA = {"texto": "Preguntar por WhatsApp", "mensaje": "Hola, quería preguntar por"}

P = {}
# ── Hostelería ──
H = {"tema": "hosteleria", "fotos_carpeta": "hosteleria", "cta": WA_RESERVA, "cta2": "Ver la carta", "meta_extra": "Carta, horario y reservas."}
P["Restaurante o bar"] = {
  "Restaurante": {**H, "schema_tipo": "Restaurant", "actividad": "Restaurante",
    "protagonista": pizarra("Hoy te recomendamos", ["Plato del día", "Pescado de lonja", "Postre casero"]),
    "lista": {"id": "carta", "titulo": "Nuestra carta", "nav": "Carta", "nota": "Pregunta por los platos fuera de carta.", "secciones": [sec("Entrantes", "Entrante 1", "Entrante 2"), sec("Principales", "Principal 1", "Principal 2"), sec("Postres", "Postre 1")]},
    "bloques": [chips("Antes de venir", ["Reservas para grupos", "Menú del día", "Opciones sin gluten", "Terraza", "Accesible"])]},
  "Bar o taberna": {**H, "schema_tipo": "BarOrPub", "actividad": "Bar de tapas",
    "protagonista": pizarra("Tapas de hoy", ["Tapa del día", "Montadito de la casa", "Vino de la tierra"]),
    "lista": {"id": "carta", "titulo": "Tapas y raciones", "nav": "Carta", "nota": "Todas nuestras tapas también en ración.", "secciones": [sec("Tapas", "Tapa 1", "Tapa 2", "Tapa 3"), sec("Raciones", "Ración 1", "Ración 2"), sec("Bebidas", "Vinos de la tierra", "Cervezas")]},
    "bloques": [chips("En la barra", ["Fútbol en directo", "Terraza", "Reservas para grupos", "Tapa con cada consumición"])]},
  "Cafetería": {**H, "schema_tipo": "CafeOrCoffeeShop", "actividad": "Cafetería", "cta": {"texto": "Encargar por WhatsApp", "mensaje": "Hola, quería encargar"}, "cta2": "Ver desayunos",
    "protagonista": pizarra("Desayunos de hoy", ["Tostada con tomate y aceite", "Café y bollería", "Zumo natural"]),
    "lista": {"id": "carta", "titulo": "Desayunos y meriendas", "nav": "Carta", "nota": "", "secciones": [sec("Desayunos", "Tostadas", "Bollería"), sec("Cafés", "Café con leche", "Cortado", "Bebidas vegetales"), sec("Meriendas", "Tartas caseras")]},
    "bloques": [chips("Además", ["Tartas por encargo", "Para llevar", "Wifi", "Leche sin lactosa y vegetal"])]},
  "Varios locales": {**H, "schema_tipo": "Restaurant", "actividad": "Grupo de hostelería",
    "protagonista": tarjeta("Nuestros locales", [("Local 1", "Centro"), ("Local 2", "Zona norte"), ("Local 3", "Terraza")]),
    "lista": {"id": "carta", "titulo": "La carta de la casa", "nav": "Carta", "nota": "Cada local tiene alguna especialidad propia.", "secciones": [sec("Para compartir", "Plato 1", "Plato 2"), sec("Principales", "Plato 3", "Plato 4")]},
    "bloques": [chips("Para grupos y eventos", ["Comidas de empresa", "Celebraciones", "Menús cerrados", "Reserva en cualquier local"])]},
}
# ── Clínicas ──
C = {"tema": "clinicas", "fotos_carpeta": "clinicas", "cta": WA_CITA, "cta2": "Ver tratamientos", "meta_extra": "Tratamientos, equipo y cita."}
def clinica(tipo, actividad, lista_tit, secs, chips_items, prota=None):
    return {**C, "schema_tipo": tipo, "actividad": actividad, "protagonista": prota or citas(),
            "lista": {"id": "tratamientos", "titulo": lista_tit, "nav": "Tratamientos", "nota": "", "secciones": secs},
            "bloques": [equipo("Quién te atiende", "Siempre el mismo equipo, desde la primera visita."), chips("Facilidades", chips_items, "Pregúntanos por tu aseguradora.")]}
P["Clínica o salud"] = {
  "Fisioterapia": clinica("Physiotherapy", "Fisioterapia", "Tratamientos", [sec("Fisioterapia", "Fisioterapia general", "Deportiva", "Suelo pélvico"), sec("Técnicas", "Punción seca", "Ejercicio terapéutico")], ["Bonos de sesiones", "Mutuas deportivas", "A domicilio", "Accesible"]),
  "Dental": clinica("Dentist", "Clínica dental", "Tratamientos", [sec("General", "Primera visita", "Limpieza", "Empastes"), sec("Estética", "Blanqueamiento", "Carillas"), sec("Ortodoncia e implantes", "Ortodoncia invisible", "Implantes")], ["Financiación", "Urgencias", "Aseguradoras", "Accesible"]),
  "Podología": clinica("MedicalClinic", "Podología", "Tratamientos", [sec("Podología", "Quiropodia", "Estudio de la pisada", "Plantillas a medida"), sec("Especialidades", "Pie diabético", "Uñas", "Podología infantil")], ["Estudio biomecánico", "Plantillas en el día", "Aseguradoras", "Accesible"]),
  "Estética o dermatología": clinica("MedicalClinic", "Dermatología y estética", "Tratamientos", [sec("Dermatología", "Revisión de lunares", "Acné", "Dermatología infantil"), sec("Estética", "Láser", "Tratamientos faciales")], ["Primera valoración", "Financiación", "Aseguradoras"]),
  "Psicología": clinica("MedicalBusiness", "Psicología", "En qué te ayudamos", [sec("Terapia", "Ansiedad y estrés", "Terapia de pareja", "Infanto-juvenil"), sec("Formatos", "Presencial", "Online")], ["Primera sesión de valoración", "Sesiones online", "Confidencialidad"],
                        citas("Próximas horas libres", "Presencial u online. Te confirmamos por WhatsApp.")),
  "Otra": clinica("MedicalClinic", "Clínica", "Tratamientos", [sec("Servicios", "Primera consulta", "Tratamiento 1", "Tratamiento 2")], ["Aseguradoras", "Financiación", "Accesible"]),
}
# ── Distribución y recambios ──
R = {"tema": "recambios", "fotos_carpeta": "recambios", "cta": WA_REF, "cta2": "Ver catálogo", "meta_extra": "Catálogo, marcas y pedidos por WhatsApp."}
def dist(tipo, actividad, demo, refs, secs, marcas_items, chips_items):
    return {**R, "schema_tipo": tipo, "actividad": actividad, "protagonista": buscador(demo, refs),
            "lista": {"id": "catalogo", "titulo": "Catálogo", "nav": "Catálogo", "nota": "¿No lo ves? Mándanos la referencia o una foto de la pieza.", "secciones": secs},
            "bloques": [marcas("Marcas con las que trabajamos", marcas_items), chips("Cómo te lo hacemos llegar", chips_items)]}
ENVIO = ["Recogida en mostrador", "Envío 24-48 h", "Pedido por WhatsApp con foto", "Factura a empresa"]
P["Distribución o recambios"] = {
  "Maquinaria industrial": dist("Store", "Recambios industriales", "6205",
     [("Rodamiento SKF 6205-2RS1", "En stock", "rodamiento"), ("Rodamiento FAG 6205-2RSR", "En stock", "rodamiento"), ("Correa Gates SPZ 1250", "En stock", "correa"), ("Retén 35x52x7 NBR", "En stock", "reten")],
     [sec("Rodamientos", "Rodamientos de bolas", "Rodamientos de rodillos"), sec("Transmisión", "Correas", "Cadenas y piñones"), sec("Hidráulica", "Latiguillos", "Filtros")],
     ["SKF", "FAG", "NSK", "Gates", "Optibelt", "Parker", "Donaldson"], ENVIO),
  "Agrícola": dist("Store", "Recambios agrícolas", "cuchilla",
     [("Cuchilla de desbrozadora", "En stock", "cuchilla"), ("Punta de cultivador", "En stock", "punta reja"), ("Filtro de aceite tractor", "24-48 h", "filtro"), ("Cardán homocinético", "24-48 h", "cardan transmision")],
     [sec("Laboreo", "Puntas y rejas", "Cuchillas"), sec("Tractor", "Filtros", "Iluminación", "Asientos"), sec("Transmisión", "Cardanes", "Cadenas")],
     ["John Deere", "New Holland", "Kverneland", "Bondioli & Pavesi", "Hifi Filter"], ENVIO + ["Reparto a fincas"]),
  "Automóvil": dist("AutoPartsStore", "Recambios de automóvil", "pastillas",
     [("Pastillas de freno delanteras", "En stock", "freno pastillas"), ("Discos de freno", "En stock", "freno discos"), ("Kit de distribución", "24 h", "correa distribucion"), ("Batería 70 Ah", "En stock", "bateria")],
     [sec("Frenos", "Pastillas", "Discos"), sec("Motor", "Filtros", "Distribución", "Aceites"), sec("Eléctrico", "Baterías", "Lámparas")],
     ["Bosch", "Brembo", "Valeo", "Mann-Filter", "Varta", "Castrol"], ["Recogida en tienda", "Reparto a talleres", "Precios para profesionales", "Búsqueda por matrícula"]),
  "Electrodomésticos": dist("Store", "Recambios de electrodomésticos", "resistencia",
     [("Resistencia de lavadora", "En stock", "resistencia lavadora"), ("Bomba de desagüe", "En stock", "bomba lavadora lavavajillas"), ("Junta de puerta de frigorífico", "48 h", "junta frigorifico"), ("Mando universal de aire", "En stock", "mando aire acondicionado")],
     [sec("Lavado", "Resistencias", "Bombas", "Correas"), sec("Frío", "Juntas", "Termostatos"), sec("Clima", "Mandos", "Filtros")],
     ["Bosch", "Balay", "Samsung", "LG", "Whirlpool", "Daikin"], ENVIO + ["Te ayudamos a identificar la pieza"]),
  "Otro": dist("Store", "Distribución", "referencia",
     [("Producto 1", "En stock", "producto"), ("Producto 2", "En stock", "producto"), ("Producto 3", "24-48 h", "producto")],
     [sec("Familia 1", "Producto 1", "Producto 2"), sec("Familia 2", "Producto 3")], ["Marca 1", "Marca 2", "Marca 3"], ENVIO),
}
# ── Autónomos y servicios ──
S = {"tema": "servicios", "fotos_carpeta": "servicios", "cta": WA_PRESU, "cta2": "Ver servicios", "meta_extra": "Servicios, trabajos y presupuesto gratis."}
def serv(tipo, actividad, prota, secs, bloques, cta=None, galeria="Trabajos realizados"):
    return {**S, "schema_tipo": tipo, "actividad": actividad, "protagonista": prota, "cta": cta or WA_PRESU, "galeria_titulo": galeria,
            "lista": {"id": "servicios", "titulo": "Lo que hacemos", "nav": "Servicios", "nota": "", "secciones": secs}, "bloques": bloques}
P["Autónomo o servicios"] = {
  "Reformas y oficios": serv("HomeAndConstructionBusiness", "Reformas",
     pasos("Tu presupuesto en 24 h", ["Nos cuentas qué necesitas", "Vamos a verlo sin compromiso", "Precio cerrado por escrito"], "¿Qué quieres reformar?", ["Baño", "Cocina", "Piso completo", "Otra cosa"]),
     [sec("Reformas", "Baños", "Cocinas", "Reforma integral"), sec("Oficios", "Fontanería", "Electricidad", "Pintura", "Pladur")],
     [chips("Dónde trabajamos", ["Tu ciudad", "Pueblos de alrededor"], "Sin coste de desplazamiento para el presupuesto.")]),
  "Asesoría o gestoría": serv("AccountingService", "Asesoría",
     pasos("Empezamos en 3 pasos", ["Nos cuentas tu caso", "Te decimos qué necesitas y cuánto cuesta", "Nos encargamos de todo"], "¿Qué necesitas?", ["Soy autónomo", "Tengo una sociedad", "La renta", "Empezar un negocio"]),
     [sec("Autónomos", "Alta y cuota", "Impuestos trimestrales", "Facturación"), sec("Empresas", "Contabilidad", "Sociedades", "Nóminas"), sec("Particulares", "Renta", "Herencias")],
     [chips("Trabajamos con", ["Factura electrónica", "Verifactu", "Atención por WhatsApp", "Online o en la oficina"])],
     cta={"texto": "Consultar por WhatsApp", "mensaje": "Hola, quería consultar"}, galeria="Nuestra oficina"),
  "Abogados": serv("LegalService", "Despacho de abogados",
     pasos("Primera consulta", ["Nos explicas tu caso", "Te decimos qué opciones tienes", "Presupuesto claro antes de empezar"], "¿De qué se trata?", ["Laboral", "Familia", "Herencias", "Reclamaciones"]),
     [sec("Áreas", "Derecho laboral", "Familia y divorcios", "Herencias", "Reclamaciones y deudas")],
     [equipo("El despacho"), chips("Cómo trabajamos", ["Presupuesto cerrado", "Consulta online", "Confidencialidad"])],
     cta={"texto": "Consultar mi caso", "mensaje": "Hola, quería consultar un caso de"}, galeria="El despacho"),
  "Formación o coaching": serv("EducationalOrganization", "Formación",
     tarjeta("Próximas convocatorias", [("Curso 1", "Plazas libres"), ("Taller 2", "Últimas plazas"), ("Sesión individual", "A tu ritmo")]),
     [sec("Cursos", "Curso 1", "Curso 2"), sec("Individual", "Sesiones 1 a 1", "Mentoría")],
     [chips("Formatos", ["Presencial", "Online en directo", "Grupos reducidos", "Bonificable FUNDAE"])],
     cta={"texto": "Reservar plaza", "mensaje": "Hola, quería información de"}, galeria="Así son las clases"),
  "Otro": serv("ProfessionalService", "Servicios profesionales",
     pasos("Cómo trabajamos", ["Nos cuentas qué necesitas", "Te mandamos propuesta y precio", "Nos ponemos con ello"]),
     [sec("Servicios", "Servicio 1", "Servicio 2", "Servicio 3")], [chips("Por qué nosotros", ["Presupuesto sin compromiso", "Respuesta en 24 h", "Trato directo"])]),
}
# ── Comercio ──
T = {"tema": "comercio", "fotos_carpeta": "comercio", "cta": WA_TIENDA, "cta2": "Ver novedades", "meta_extra": "Novedades, horario y cómo llegar."}
def tienda(tipo, actividad, prota, secs, chips_items, lista_tit="Lo que vas a encontrar"):
    return {**T, "schema_tipo": tipo, "actividad": actividad, "protagonista": prota,
            "lista": {"id": "productos", "titulo": lista_tit, "nav": "Productos", "nota": "Te lo reservamos por WhatsApp.", "secciones": secs},
            "bloques": [chips("Comprar con nosotros", chips_items)]}
NOV = lambda tit, xs: {"modo": "novedades", "titulo": tit, "items": [{"texto": t, "valor": ""} for t in xs]}
P["Comercio o tienda"] = {
  "Moda y complementos": tienda("ClothingStore", "Moda", NOV("Esta semana ha llegado", ["Novedad 1", "Novedad 2", "Novedad 3"]),
     [sec("Ropa", "Vestidos", "Abrigos", "Pantalones"), sec("Complementos", "Bolsos", "Pañuelos")], ["Tallas S a XL", "Te lo reservamos 48 h", "Cambios en 30 días", "Tarjeta regalo"]),
  "Hogar y decoración": tienda("HomeGoodsStore", "Hogar y decoración", NOV("Recién llegado", ["Novedad 1", "Novedad 2", "Novedad 3"]),
     [sec("Decoración", "Cojines y textil", "Lámparas", "Cuadros"), sec("Menaje", "Vajilla", "Cocina")], ["Lista de bodas", "Envío a domicilio", "Envolvemos para regalo"]),
  "Alimentación": tienda("GroceryStore", "Alimentación", tarjeta("Hoy tenemos", [("Producto de temporada", "Fresco"), ("Pan del día", "Recién hecho"), ("Oferta de la semana", "")]),
     [sec("Frescos", "Fruta y verdura", "Carnes", "Quesos"), sec("Despensa", "Aceite", "Conservas", "Vinos")], ["Pedido por WhatsApp", "Reparto en el barrio", "Producto local"], "Nuestros productos"),
  "Electrónica": tienda("ElectronicsStore", "Electrónica", buscador("funda", [("Funda de móvil", "En tienda", "funda movil"), ("Cargador rápido", "En tienda", "cargador"), ("Cambio de pantalla", "Reparación 24 h", "pantalla reparacion")], "¿Buscas otra cosa? Pregúntanos."),
     [sec("Móviles", "Accesorios", "Reparación"), sec("Informática", "Portátiles", "Periféricos")], ["Reparación en el día", "Garantía", "Te lo configuramos"]),
  "Otro": tienda("Store", "Tienda", NOV("Novedades", ["Novedad 1", "Novedad 2", "Novedad 3"]), [sec("Productos", "Producto 1", "Producto 2")], ["Te lo reservamos", "Envío a domicilio", "Tarjeta regalo"]),
}
# ── Pymes en general (sector «Otro» del cuestionario) ──
P["Otro"] = {"": serv("LocalBusiness", "Empresa", pasos("Cómo trabajamos", ["Nos cuentas qué necesitas", "Te mandamos propuesta", "Lo ponemos en marcha"]),
     [sec("Servicios", "Servicio 1", "Servicio 2", "Servicio 3")], [chips("Por qué nosotros", ["Respuesta en 24 h", "Trato directo", "Presupuesto sin compromiso"])],
     cta={"texto": "Contactar por WhatsApp", "mensaje": "Hola, quería información sobre"}, galeria="Así trabajamos")}

# Portada de banco propia para los tipos que no encajan con la foto general del sector
PORTADAS = {("Clínica o salud","Fisioterapia"):("fisioterapia","Kimiya Sabbaghan"),("Clínica o salud","Podología"):("podologia","Toralf Thomassen"),
 ("Clínica o salud","Estética o dermatología"):("dermatologia","Karelys Ruiz"),("Clínica o salud","Psicología"):("psicologia","Amelia Lowell"),
 ("Autónomo o servicios","Asesoría o gestoría"):("asesoria","Jakub Żerdzicki"),("Autónomo o servicios","Abogados"):("abogados","Vitaly Gariev"),
 ("Autónomo o servicios","Formación o coaching"):("formacion","Wonderlane"),("Autónomo o servicios","Otro"):("pymes","Redd Francisco"),("Otro",""):("pymes","Redd Francisco"),
 ("Distribución o recambios","Agrícola"):("agricola","Randy Fath"),("Distribución o recambios","Automóvil"):("automovil","Benjamin Brunner"),
 ("Distribución o recambios","Electrodomésticos"):("electrodomesticos","PlanetCare"),("Restaurante o bar","Cafetería"):("cafeteria","Joshua Rodriguez")}
for (a,b),(f,autor) in PORTADAS.items(): P[a][b].update(portada_banco=f"perfiles-fotos/{f}.jpg", credito_portada=autor)

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "perfiles.json")
json.dump(P, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("perfiles:", sum(len(v) for v in P.values()))
