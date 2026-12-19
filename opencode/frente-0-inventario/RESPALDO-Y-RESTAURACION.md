# Respaldo verificable del cliente jugable - 2026-12-19

Hecho **antes** de tocar el cliente `MuMain/` y su configuracion de usuario.

## Respaldo local (ignorado por git)

- Origen: `C:\Users\2026\Desktop\dripus\MuMain` + `%APPDATA%\MuMain`.
- Destino: `respaldo-antes-opencode-20261219/MuMain` + `.../AppData-MuMain`
  (carpeta ignorada por `.gitignore: respaldo-antes*/`; no se sube ningun binario ni Data).
- Resultado (`respaldo-cliente-2026-12-19.json`): **15.240/15.240 archivos verificados**,
  4.242.304.182 bytes (4.045,8 MiB), 0 errores, 577 s.
- SHA-256 agregado del manifiesto ordenado:
  `e24546796533037c3f4cedf1f6e94c07570a42c9c057940ae9cd7e0bcf1e176a`.
- Manifiesto completo (ruta relativa, bytes, SHA-256, verificado):
  `respaldo-cliente-2026-12-19.jsonl` (en esta rama; solo metadatos, sin contenido).

El script `respaldar_cliente.py` copia cada archivo, calcula SHA-256 del origen y
vuelve a leer la copia para comprobar bytes y hash.

## Prueba de restauracion (ejecutada)

```
python opencode/frente-0-inventario/restaurar_cliente.py --si
Respaldo integro: 15240/15240 archivos verificados por SHA-256.
RESTAURADO Y VERIFICADO: 15240/15240 archivos.
```

La restauracion se probo antes de cualquier cambio de cliente: primero valida el
respaldo completo y solo despues sobrescribe y verifica cada archivo restaurado.

## Procedimiento de restauracion manual

1. Cerrar cualquier `Main.exe` abierto.
2. Simular sin tocar nada: `python opencode/frente-0-inventario/restaurar_cliente.py`.
3. Restaurar de verdad: `python opencode/frente-0-inventario/restaurar_cliente.py --si`.
   El script vuelve a comprobar el SHA-256 del respaldo antes de copiar y el de
   cada archivo restaurado; si algo no coincide, aborta sin restaurar.
4. Verificar que el cliente abre con el servidor local (`127.127.127.127:44406`).

## Notas

- El respaldo es local y pesa ~4 GB; no se publica. Solo se versionan scripts,
  manifiesto de hashes y este documento.
- Cualquier cambio posterior al cliente hechos por este frente se hizo despues
  de este respaldo y de su prueba de restauracion.
