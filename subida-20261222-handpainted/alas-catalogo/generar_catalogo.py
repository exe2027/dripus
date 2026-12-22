import json, csv, pathlib
out = pathlib.Path(__file__).parent
# pagina, nombre_ref (tal como se lee; * = parcial), nombre_propio, tipo, colores, forma, material, clase, tier, universal
rows = [
(5,"*gin Wings","Alas del Juramento Carmesí","alas","rojo oscuro/negro","plumas grandes en capas, puntas de garra","pluma y hueso oscuro","Shadow Knight",4,False),
(5,"Divine Of Wings","Alas del Eclipse Rojo","alas","negro/rojo","plumas afiladas simétricas, núcleo central","pluma oscura","Shadow Knight",5,False),
(5,"Wings Of Titanium","Alas del Titán Verde","alas","verde esmeralda/dorado","plumas anchas con armazón dorado central","pluma y metal dorado","Orc Brute",4,False),
(5,"Wings Divine M*","Alas del Crepúsculo Azul","alas","azul oscuro/violeta/rojo","plumas largas degradadas","pluma","Dark Sage",4,False),
(5,"Wing Angel King*","Alas del Rey Seráfico","alas","blanco/dorado","plumas blancas con centro dorado ornamentado","pluma y oro","Viking",5,False),
(5,"Avatar Purple Wings","Alas del Avatar Violeta","alas","violeta/negro","membrana de murciélago con garras","membrana","Witch",4,False),
(5,"Shigun Wings Pro","Alas del Shogun de Jade","alas","verde azulado/dorado","plumas en abanico por capas","pluma y jade","Ice Knight",4,False),
(5,"King Of Blue Wings","Alas del Rey Glacial","alas","azul hielo/blanco","cristales verticales estrechos","cristal de hielo","Ice Knight",5,False),
(5,"King Of Gold Wings","Alas del Rey Dorado","alas","dorado","plumas doradas densas en abanico","pluma dorada","Viking",4,True),
(6,"ProGreen Wings","Alas del Dragón Verde","alas","verde azulado","membrana de dragón con dedos óseos","membrana de dragón","Orc Brute",3,False),
(6,"Archangel Wings","Alas del Arcángel Lavanda","alas","lavanda/violeta","plumas suaves en capas","pluma","Elf Huntress",5,False),
(6,"Kristal Gold Wings","Alas de Cristal Dorado","alas","dorado/blanco","cristales-pluma radiantes","cristal dorado","Elf Huntress",4,True),
(6,"Wings Of Fenix*","Alas del Fénix Prisma","alas","multicolor rojo/azul/dorado","plumas de fénix en abanico","pluma ígnea","Universal",5,True),
(6,"Wings GoldPro V*","Alas del Fénix Solar","alas","naranja/dorado","plumas de llama ascendentes","pluma de fuego","Universal",5,True),
(6,"Wings God Knight","Alas del Caballero Caído","alas","bronce oscuro/negro","esqueléticas, huesos finos","hueso y bronce","Shadow Knight",3,False),
(6,"Wings Of Sony","Alas de la Flor Carmesí","alas","rojo/blanco/dorado","ornamentales con flores y filigrana","pluma y filigrana","Elf Huntress",5,True),
(6,"Wings Of Angel Pro","Alas del Ángel Blanco","alas","blanco","plumas blancas clásicas desplegadas","pluma","Elf Huntress",3,True),
(6,"Wings Of DarkRaven","Alas del Cuervo Carmesí","alas","rojo/negro","plumas de cuervo con ojo central","pluma","Witch",5,False),
(2,"Wings of Life","Alas de la Mariposa Ámbar","alas","beige/ámbar","mariposa de cuatro lóbulos","membrana de mariposa","Elf Huntress",2,False),
(2,"Cloak of Death","Manto de la Polilla Fúnebre","capa","marrón oscuro/negro","capa corta tipo polilla","tela oscura","Dark Sage",2,False),
(2,"Wings of Conqueror Blue","Alas del Conquistador Glacial","alas","azul hielo/blanco","cristales de hielo ramificados","hielo","Ice Knight",3,False),
(2,"Wings of Angel and Devil","Alas del Juicio Dual","alas","violeta/blanco","plumas asimétricas luz/sombra (vista con personaje)","pluma","Dark Sage",5,True),
(2,"Heavenly Wings","Alas Celestiales de Marfil","alas","marfil/dorado","plumas clásicas","pluma","Viking",3,True),
(2,"Avatar Wings","Alas del Avatar Ígneo","alas","rojo/naranja","membrana de murciélago de fuego","membrana ígnea","Orc Brute",5,False),
(2,"Orb Wings","Alas de la Mariposa Orbe","alas","violeta/blanco","mariposa grande con orbes","membrana luminosa","Witch",3,False),
(2,"Fall Wings","Alas de la Estrella Caída","alas","violeta/blanco","puntas radiales tipo estrella/araña","cristal violeta","Dark Sage",3,False),
(2,"Control Cloak","Manto del Dominio Azul","capa","azul/blanco","capa larga con hombreras de hielo (vista con personaje)","tela y hielo","Ice Knight",2,False),
(3,"The Wings","Alas Violeta Imperiales","alas","violeta/morado","plumas grandes desplegadas","pluma","Witch",2,True),
(3,"Referre Cloak","Manto del Árbitro Carmesí","capa","rojo/dorado","capa larga ceremonial con cadenas","tela bordada","Viking",2,False),
(3,"Cloak of Limit","Manto del Límite","capa","rojo oscuro","capa estrecha puntiaguda","tela oscura","Dark Sage",4,False),
(3,"Cloak of Transendence","Manto de la Trascendencia","capa","rojo/dorado","capa larga con mini alas superiores","tela bordada","Dark Sage",5,False),
(3,"Wings Of Conqueror","Alas del Conquistador de Hueso","alas","negro/dorado","huesos y placas ornamentadas","hueso y oro","Orc Brute",2,False),
(3,"Wings of Disillusionment","Alas del Desengaño Verde","alas","verde/blanco","cuchillas-pluma afiladas","pluma cristalina","Elf Huntress",1,False),
(3,"Wings of Fate","Alas del Destino Rosa","alas","rosa/violeta/blanco","mariposa-pluma suave","pluma luminosa","Witch",1,True),
(3,"Wings Of Conqueror Pro","Alas del Conquistador Ancestral","alas","gris/dorado","huesos grandes en capas","hueso y oro","Orc Brute",1,False),
(3,"Capa de luz","Manto de Luz Azul","capa","azul celeste luminoso","capa de energía translúcida","energía luminosa","Ice Knight",1,True),
(4,"Capa LemonPie","Manto del Juramento Dorado","capa","dorado/ámbar","capa ceremonial dorada con hombreras ornamentadas","tela bordada y oro","Viking",1,False),
(4,"Capa Mitologica","Manto del Oráculo Bicolor","capa","blanco/negro","capa larga bicolor con filigrana oscura","tela bordada","Dark Sage",1,False),
(4,"Capa del Angel Blanco","Manto del Ángel de Marfil","capa","blanco/dorado","capa luminosa con plumas en los hombros","tela y pluma","Universal",4,True),
(4,"Capa del Se7or Oscuro","Manto del Señor de la Brasa","capa","rojo oscuro/dorado","capa estrecha roja con broche dorado","tela oscura bordada","Shadow Knight",2,False),
(4,"Lava Wings Pro","Alas de Lava Negra","alas","negro/rojo lava","membrana ígnea con venas de lava","membrana volcánica","Shadow Knight",1,False),
(4,"IceBlue Wings Pro","Alas del Zafiro Glacial","alas","azul hielo/blanco","plumas-cristal anchas desplegadas","cristal de hielo","Ice Knight",4,True),
(4,"RoxiWings Pro","Alas de la Rosa Carmesí","alas","rosa/rojo","plumas largas afiladas degradadas","pluma luminosa","Witch",3,True),
(4,"Extremis Wings Pro","Alas del Juicio Dorado","alas","dorado/blanco","plumas doradas ornamentadas con ojos de gema","pluma dorada y gemas","Viking",5,True),
(4,"Origin Wings V1","Alas del Origen Ígneo","alas","naranja/rojo/dorado","plumas de fuego enormes en abanico","pluma de fuego","Universal",5,True),
]
base = ("hand-painted stylized dark fantasy game item, diffuse-only painted texture, thick readable silhouette for isometric camera, "
        "isolated on flat neutral grey background, no character, no body, no weapon, no text, no logo")
items=[]
for i,(pag,ref,propio,tipo,colores,forma,material,clase,tier,univ) in enumerate(rows,1):
    slug = propio.lower().replace(" ","-")
    for c in "áéíóúñ": slug = slug.replace(c, {"á":"a","é":"e","í":"i","ó":"o","ú":"u","ñ":"n"}[c])
    items.append({
        "id": f"ala-{i:02d}", "pagina_tienda": pag, "nombre_referencia": ref, "nombre_dripus": propio,
        "tipo": tipo, "colores": colores, "forma": forma, "material": material,
        "clase_sugerida": clase, "tier_sugerido": tier, "kit_universal": univ,
        "slot": "alas/capa (ítem equipable separado)",
        "prompt_espalda": f"{base}, back view of {tipo} fully spread, {forma}, colors {colores}, material {material}, symmetrical pair attached to a small central back mount, Dripus original design",
        "prompt_frontal": f"{base}, front view of {tipo} fully spread seen from the front, {forma}, colors {colores}, material {material}, symmetrical pair, central mount visible, Dripus original design",
        "archivo_imagen": f"imagenes/ala-{i:02d}-{slug}.png",
        "estado": "catalogada",
    })
(out/"catalogo.json").write_text(json.dumps({"total":len(items),"fuente":"5 capturas de tienda del usuario (páginas 2,3,4,5,6 de 9), solo referencia visual","items":items},ensure_ascii=False,indent=2))
with open(out/"catalogo.csv","w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(items[0].keys())); w.writeheader(); w.writerows(items)
from collections import Counter
print(len(items), Counter(i["clase_sugerida"] for i in items), Counter(i["tipo"] for i in items), sum(i["kit_universal"] for i in items))
