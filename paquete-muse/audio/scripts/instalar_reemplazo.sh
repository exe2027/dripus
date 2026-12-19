#!/usr/bin/env bash
# DRIPUS - instala el audio nuevo propio sobre la carpeta del juego.
# Uso: instalar_reemplazo.sh [carpeta-del-juego]   (defecto: MuMain/src/bin)
# Reemplaza TODO el audio: borra cualquier .wav/.mp3/.ogg heredado bajo
# Data/Sound y Data/music que no este en el overlay, y copia el overlay.
set -euo pipefail
AUDIO="$(cd "$(dirname "$0")/.." && pwd)"
OVERLAY="$AUDIO/overlay-dripus"
DEST="${1:-$AUDIO/../MuMain/src/bin}"
[ -d "$OVERLAY/Data/Sound" ] || { echo "Falta el overlay: corre generar_reemplazo.py"; exit 1; }
mkdir -p "$DEST/Data/Sound" "$DEST/Data/music"
# 1) fuera audio heredado que no sea nuestro
find "$DEST/Data/Sound" "$DEST/Data/music" -type f \( -iname '*.wav' -o -iname '*.mp3' -o -iname '*.ogg' \) | while read -r f; do
  rel="${f#$DEST/}"
  [ -f "$OVERLAY/$rel" ] || { echo "borrando heredado: $rel"; rm -f "$f"; }
done
# 2) copiar todo el audio nuevo en las rutas exactas que pide el cliente
cp -r "$OVERLAY/Data/Sound/." "$DEST/Data/Sound/"
cp -r "$OVERLAY/Data/music/." "$DEST/Data/music/"
echo "Audio Dripus instalado en $DEST/Data (Sound + music)"
find "$DEST/Data/Sound" -iname '*.wav' | wc -l
find "$DEST/Data/music" -type f | wc -l
