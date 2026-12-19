# Reconstruir el servidor Dripus (OpenMU)

## Referencia

- OpenMU oficial (MIT): https://github.com/MUnique/OpenMU
- Commit usado en el prototipo: `4e4156949a065f7b905b3699bc676f98a3170127`
  (2026-12-17). Imagen Docker oficial: `munique/openmu`.
- Sin cambios de código al servidor: todo lo nuestro es configuración,
  datos (SQL) y renombrado en el cliente. Por eso el respaldo no trae
  código OpenMU: se clona del oficial.

## Opción A: Docker Desktop (PC)

```bash
git clone https://github.com/MUnique/OpenMU.git
cd OpenMU/deploy/all-in-one
docker compose up -d --no-build
# panel: http://localhost/
```

Puertos: 80 panel, 44405 cliente original, 44406 cliente MuMain,
45901-45906 game servers, 45980 chat. Inicializa solo en Season 6.

## Opción B: directo sin Docker (como corrió el prototipo)

1. PostgreSQL 16 local, solo `127.0.0.1:5432`, BD `openmu`
   (se autoinicializa en el primer arranque con cuentas de prueba de
   plantilla).
2. .NET SDK/runtime 10.
3. Extraer la imagen oficial `munique/openmu` o compilar OpenMU del clon.
4. Arrancar con variables de entorno (valores de ejemplo, poner los
   propios; NUNCA subir claves reales al repo):

```bash
RESOLVE_IP=loopback \
DB_HOST=127.0.0.1 \
DB_ADMIN_USER=postgres \
DB_ADMIN_PW=<clave-local-propia> \
ASPNETCORE_URLS=http://127.0.0.1:8080 \
dotnet MUnique.OpenMU.Startup.dll -autostart
```

`RESOLVE_IP=loopback` es clave: sin eso el servidor anuncia IP pública
y el cliente se desconecta tras elegir servidor. Equivalente en panel:
Configuration -> System -> IP resolver = `Loopback`.
Cliente en la misma máquina: IP `127.127.127.127`, puerto 44406
(nunca 127.0.0.1, el cliente lo bloquea).

## Aplicar lo nuestro (datos, con respaldo previo)

Orden, sobre la BD ya inicializada; cada script crea tablas
`*_backup_20261218*` antes de tocar y es idempotente:

1. `aplicar_reglas.sql` — rates generosos (XP x100, maestra x50, drop
   x2), PvP libre con castigo (karma PlayerKiller), todos los eventos
   renombrados (Castillo Carmesí, Plaza del Juicio, Castillo del Caos,
   La Caída de la Gota, Torre de la Fragua, Guardia Imperial), resets
   nivel 400 (costo 1.000.000 Oro x n°, 1500 puntos x n°).
2. `alas_evolucion.sql` — poda de warps 40->8 con nombres Dripus
   (respaldo `config."WarpInfo_backup_20261218"`) + 14 ítems de alas de
   evolución ligados al personaje como recompensa de quest.
   **La quest entrega el ítem al inventario; NO equipa alas ni hace
   aparecer al personaje con alas. Las alas solo se ven con el ítem
   equipado.** Alas crafteables ya existen en la máquina de mezcla.
3. Renombrado visible (monstruos/ítems/skills/mapas en español) va en el
   cliente por datos: scripts en `cliente-overlay/` del respaldo.
4. Reiniciar el servidor para recargar configuración y verificar:
   panel HTTP 200 en localhost, puertos 44405/44406 y 45901-45906
   escuchando, login y personaje dentro del mundo, ventana M con solo
   los 8 mapas.

## No incluido

Credenciales/claves reales, BD local, cuentas, servidor corriendo.
Todo eso se crea de nuevo en la máquina de quien reconstruya.
Solo local: nada expuesto a internet sin sí expreso del dueño.
