# Coordinación plan aprobado — 2026-12-18 20:15

Usuario aprobó: a) Plan aprobado, sigue.

## Estado verificado al coordinar
- RAM casi llena (~217 MB disponibles de 8 GB): NO lanzar cliente ni TripoSR nuevos.
- Servidor OpenMU + Postgres locales corriendo.
- Frente video cliente YA corriendo (grabar.py, video-cliente-corregido): no duplicar.
- Piloto Shadow Knight (piloto-dk/definitivo) con captura de cliente en curso bajo flock /tmp/dripus-triposr.lock: no duplicar cliente.
- TripoSR monstruos serial en cola tras el mismo lock: no lanzar otro.
- Dos agentes viejos de corrección lobo Viking siguen marcados corriendo: no lanzar un tercero; la regla ya está en planes/mockups.

## Cola serial de cliente (uno a la vez, con lock)
1. Video cliente real corregido (en curso): entrar → seleccionar → caminar, Dripus actual, personaje visible, fotogramas validados.
2. Piloto personaje Shadow Knight→Blade Warden→Blade Sovereign en cliente (captura en curso): comparar contra mockup aprobado, sin alas/arma/escudo/set/mascota pegados.
3. Piloto poderes Shadow Knight: castear los 10 en cliente, video movimiento real.
4. Piloto ítems/sets Shadow Knight: equipar/desequipar capa por capa, brillo +9→+13 en armadura, excelente/opciones.
5. Kit universal Despertar Solar (alas invisibles + aura + círculo) equipado en cliente.
6. Monstruos/NPC + mapas poblados: validación rendimiento en cliente.
7. Captura limpia 7 clases a pie.

## Frentes offline en paralelo (sin cliente, livianos)
- Sets/kits: catálogo de producción 105 sets únicos multicolor + 21 kits universales, datos/stats/nombres/lore, sin producir masa 3D hasta piloto validado.
- Monstruos/mapas: plan de población 8 mapas (55 tipos, spawns por nivel/lore, NPC), SQL/scripts offline sin ejecutar contra BD viva sin respaldo.
- GitHub: paquete de respaldo actualizado solo con lo propio, inventario y verificación; sin MuMain/Data Webzen, sin secretos.

## Reglas que mandan en todo frente
- Validar imagen por imagen / fotograma antes de mostrar; defectos se arreglan, no solo se nombran.
- Personajes sin alas/arma/escudo/set/mascota pegados; ítems solo equipados; ropa de verdad en base.
- Sets únicos por raza, multicolor, ninguno pobre; kits universales para cualquier personaje.
- +0 a +13, excelente y opciones; desde +9 la armadura misma brilla animada estilo MU.
- Solo local, nada público; arte local gratis; identidad propia sin assets MU/Dragon Ball.
- No afirmar final sin evidencia en cliente real.
