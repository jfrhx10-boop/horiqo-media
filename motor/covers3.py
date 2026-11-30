from covers2 import *
import os
os.makedirs("covers3", exist_ok=True)
cover(9, "¿CUÁNTAS ESTRELLAS\nTIENES EN GOOGLE?", "Las reseñas venden\npor ti",
      [("lob:google-color", "Google", None), ("sim:googlemaps", "Maps", (52, 168, 83))],
      "covers3/portada-6-resenas.jpg", big_y=860, st_y=1450, front=True, big_size=230)
cover(10, "PREPARA TU NEGOCIO\nPARA NAVIDAD", "Que te encuentren en\nGoogle y en la IA",
      [("lob:google-color", "Google", None), ("sim:instagram", "Instagram", (225, 48, 108)), ("lob:openai", "ChatGPT", DARK)],
      "covers3/portada-7-navidad.jpg", big_y=880, st_y=1460, front=True, big_size=230, rot=3)
cover(11, "LO QUE NADIE TE\nCUENTA DEL SEO", "Psst… Google ya no es\nel único buscador",
      [("lob:google-color", "Google", None), ("lob:openai", "ChatGPT", DARK), ("lob:bing-color", "Bing", None)],
      "covers3/portada-8-secreto-seo.jpg", big_y=960, st_y=1500, front=True, big_size=230)
