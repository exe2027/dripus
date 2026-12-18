# Respaldo Dripus 2026-12-18 noche — rearmado

23 partes `dripus-respaldo-2026-12-18-noche.tar.gz.part-00` a
`part-22` (24.000.000 bytes salvo la última), contenido de
`dripus-repo/`: 2.345 archivos, 712.159.393 bytes, solo creación
propia (sin MuMain/Data Webzen, sin secretos, sin BD local).

Rearmar (Linux/Mac):
`cat dripus-respaldo-2026-12-18-noche.tar.gz.part-* > dripus.tar.gz`
SHA256 esperado:
`760e025bf9688f36866b9c40d8d7bae883e6d0c05b1d2c967bbef20593be069d`
Luego: `mkdir dripus-repo && tar -xzf dripus.tar.gz -C dripus-repo`
Verificar: `python3 dripus-repo/scripts/verificar_respaldo.py`
(2.345 archivos; secretos solo 7 falsos positivos conocidos).

Windows: `copy /b dripus-respaldo-2026-12-18-noche.tar.gz.part-* dripus.tar.gz`
y descomprimir con 7-Zip.

Continuar en otra máquina/IA: `CONTINUAR-CON-GEMINI-ANTIGRAVITY.md`
y `HANDOFF-RECONSTRUCCION.md` dentro del paquete.
