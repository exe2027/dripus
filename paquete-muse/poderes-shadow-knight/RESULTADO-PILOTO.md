# Piloto poderes Shadow Knight — estado 2026-12-18

Producido offline: manifiesto 10 poderes, iconos propios validados, efectos sprite, sonidos, instalador idempotente probado en copia, 10 clips Blender/glTF validados parseo+poses, SQL BD listo sin ejecutar, viabilidad servidor 9/10.

No validado en cliente real: VM ocupada por TripoSR de otros frentes (monstruos/personajes, ~2,1 GB, 2,3 GB disponibles; cliente ~2,9 GB). No se mataron procesos ajenos ni se pisaron archivos. Falta corrida serial: aplicar instalador a Data, SQL 00/01, mapear clips en ModelFiles, arrancar Postgres+servidor+un cliente, castear 10 poderes y grabar video movimiento real.

Bloqueadores: ultimate 344 sin vía aprendizaje maestra verificada ni AT_SKILL cliente; 19/23 skills de arma; efecto/sonido por poder exige enganche C++; iconos procedurales planos vs mockup; cuerpo animación low-poly caja (piloto personajes aparte).
