# DRIPUS — respaldo completo 2026-12-18

Este repo guarda el respaldo completo de DRIPUS en 10 partes, porque GitHub
limita la subida web a 25 MB por archivo. El respaldo incluye todo lo nuestro:
personajes, monstruos, NPC, equipo por capas, ítems, audio propio, los 8 mapas
256×256, interfaz, renombrado, documentos, video concepto y
`ESTADO-Y-PLAN.md` con la memoria y la planificación. No incluye material de
Webzen ni fuentes filtradas: el cliente y el servidor se reconstruyen desde
sus repos originales siguiendo el README dentro del respaldo.

- Archivo completo: `dripus-respaldo-2026-12-18.tar.gz`
- Tamaño completo: 227.250.528 bytes
- Archivos dentro: 1.790
- SHA256 completo: `a5e86202d09a2c6ed9e41595057fa03b08c0581cd98cdd4ef23e0b3ae27736aa`

## Partes

| Parte | Bytes | SHA256 |
|---|---:|---|
| dripus-respaldo-2026-12-18.tar.gz.part-01 | 24.000.000 | dcf5d86ac5b860e4df6e09e3fc11faf02cda049afb0df7ba772a6f38bfc19644 |
| dripus-respaldo-2026-12-18.tar.gz.part-02 | 24.000.000 | 655b6caed64506dc709883cb9a6e109edf6cd92e84f077e3029a98571dd772e7 |
| dripus-respaldo-2026-12-18.tar.gz.part-03 | 24.000.000 | ac37ebedb32053c6d48ed96f3ab45c0fc9b9d33b564310bf6535a3708a866a8b |
| dripus-respaldo-2026-12-18.tar.gz.part-04 | 24.000.000 | 6adb8bf5b4ab61f21a2a00ff5e0d6865904db1f616253bb74409fa05ab83f7a7 |
| dripus-respaldo-2026-12-18.tar.gz.part-05 | 24.000.000 | 46858462993077715456b750ae0772ab68607fabd62095d0914d58039518da0b |
| dripus-respaldo-2026-12-18.tar.gz.part-06 | 24.000.000 | 0ec6b855371b9b6961d88c814d7005335f64de117919c15f8395aeaed6fd1de4 |
| dripus-respaldo-2026-12-18.tar.gz.part-07 | 24.000.000 | 83092002958fe7f1b84070b8a645f971621ec800993e16c256be82dec5b3e565 |
| dripus-respaldo-2026-12-18.tar.gz.part-08 | 24.000.000 | 474ab89ac750d5c265523fc9a293ebdb927bc2844663d2ba300481ab5f566c13 |
| dripus-respaldo-2026-12-18.tar.gz.part-09 | 24.000.000 | 42864a3ed89ade27464e958dcb65e68e1798cdf3bdf17e2c4b9b5a757cc4e1e3 |
| dripus-respaldo-2026-12-18.tar.gz.part-10 | 11.250.528 | 4544a23156b5f2af1b2f30d5311a3afd43f6513cd862ed375fd97dd5b029c500 |

## Rearmar en Linux o Mac

Descarga las 10 partes en una misma carpeta y ejecuta:

```bash
cat dripus-respaldo-2026-12-18.tar.gz.part-* > dripus-respaldo-2026-12-18.tar.gz
shasum -a 256 dripus-respaldo-2026-12-18.tar.gz
# debe dar a5e86202d09a2c6ed9e41595057fa03b08c0581cd98cdd4ef23e0b3ae27736aa
tar -xzf dripus-respaldo-2026-12-18.tar.gz
```

En Linux también sirve `sha256sum dripus-respaldo-2026-12-18.tar.gz`.

## Rearmar en Windows (PowerShell)

Descarga las 10 partes en una misma carpeta, abre PowerShell ahí y ejecuta:

```powershell
$partes = Get-ChildItem dripus-respaldo-2026-12-18.tar.gz.part-* | Sort-Object Name
$salida = [IO.File]::Create("dripus-respaldo-2026-12-18.tar.gz")
foreach ($p in $partes) { $b = [IO.File]::ReadAllBytes($p.FullName); $salida.Write($b, 0, $b.Length) }
$salida.Close()
Get-FileHash dripus-respaldo-2026-12-18.tar.gz -Algorithm SHA256
# debe dar A5E86202D09A2C6ED9E41595057FA03B08C0581CD98CDD4EF23E0B3AE27736AA
tar -xzf dripus-respaldo-2026-12-18.tar.gz
```

Al descomprimir queda la carpeta `dripus-repo/` con los 1.790 archivos.
Empieza por `dripus-repo/ESTADO-Y-PLAN.md` y `dripus-repo/README.md`.
