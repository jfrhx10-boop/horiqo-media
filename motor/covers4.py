from covers2 import *
O="covers4/"
cover(5, "¿CHATGPT TE\nRECOMIENDA?", "Haz esta prueba\nhoy mismo",
      [("lob:openai","ChatGPT",DARK),("lob:gemini-color","Gemini",None),("lob:perplexity-color","Perplexity",None)],
      O+"portada-geo.jpg", big_y=880, st_y=1460, front=True, big_size=230)
cover(1, "¿SALES EN\nGOOGLE MAPS?", "3 claves para\nsalir en el mapa",
      [("lob:google-color","Google",None),("sim:googlemaps","Maps",(52,168,83))],
      O+"portada-seo.jpg", big_y=880, st_y=1460, front=True, big_size=230, rot=3)
cover(6, "EL ERROR MÁS CARO\nEN GOOGLE ADS", "¿Lo estás\nhaciendo?",
      [("sim:googleads","Google Ads",(66,133,244))],
      O+"portada-ads.jpg", big_y=900, st_y=1480, front=True, big_size=200)
cover(10, "3 TAREAS\nPARA LA IA", "Recupera horas\ncada semana",
      [("lob:openai","ChatGPT",DARK),("lob:claude-color","Claude",None),("sim:whatsapp","WhatsApp",(37,211,102))],
      O+"portada-ia.jpg", big_y=840, st_y=1560, front=True, big_size=240, rot=3)
cover(7, "¿TU WEB CARGA EN\n3 SEGUNDOS?", "Haz la prueba\nen tu móvil",
      [("sim:wordpress","WordPress",(33,117,155)),("lob:google-color","Google",None)],
      O+"portada-web.jpg", big_y=900, st_y=1480, front=True, big_size=200)
