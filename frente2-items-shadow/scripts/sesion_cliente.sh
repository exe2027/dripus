#!/bin/bash
# Sesion serial Frente 2: un solo cliente (flock externo), servidor local,
# fases base(+0, equipar/desequipar) -> glow9 -> glow13exc, restaura BD.
set -u
ROOT=$HOME/workspace/openmu-test
F2=$ROOT/frente2-items-shadow
export DRIPUS_TEST_PW=${DRIPUS_TEST_PW:?falta DRIPUS_TEST_PW}
mkdir -p "$F2/capturas"
SERVER_PID=""
start_server() {
  if ss -tln | grep -q ':44406'; then echo "servidor ya corriendo"; return; fi
  cd "$ROOT/rootfs-openmu/app"
  DBPW=$(grep -o 'DB_ADMIN_PW=[^ ]*' "$ROOT/FASE0-RESULTADO.md" | head -1 | cut -d= -f2)
  RESOLVE_IP=loopback DB_HOST=127.0.0.1 DB_ADMIN_USER=postgres DB_ADMIN_PW="$DBPW" \
    ASPNETCORE_URLS=http://127.0.0.1:8080 \
    nohup "$ROOT/tools/dotnet/dotnet" MUnique.OpenMU.Startup.dll -autostart \
    > "$F2/capturas/servidor.log" 2>&1 &
  SERVER_PID=$!
  echo "servidor pid $SERVER_PID"
  for i in $(seq 1 90); do
    ss -tln | grep -q ':44406' && { echo "servidor listo"; sleep 5; return; }
    sleep 2
  done
  echo "SERVIDOR NO ARRANCO"; tail -20 "$F2/capturas/servidor.log"
}
stop_server() {
  if [ -n "$SERVER_PID" ]; then kill "$SERVER_PID" 2>/dev/null; sleep 3; SERVER_PID=""; fi
}
run_phase() {
  local fase=$1
  python3 "$F2/scripts/bd_fases.py" "$fase" > "$F2/capturas/bd-$fase.log" 2>&1
  cat "$F2/capturas/bd-$fase.log"
  start_server
  pgrep -x Xvfb >/dev/null || (nohup Xvfb :97 -screen 0 1280x960x24 > /tmp/xvfb-f2.log 2>&1 & sleep 2)
  rm -f /tmp/dripus-frente2.sock
  cd "$F2/cliente"
  DISPLAY=:97 MU_CONTROL_SOCKET=/tmp/dripus-frente2.sock \
    LD_LIBRARY_PATH=$HOME/workspace/tools-bin/libs/usr/lib/x86_64-linux-gnu \
    VK_ICD_FILENAMES=$HOME/workspace/tools-bin/libs/usr/share/vulkan/icd.d/lvp_icd.json \
    nohup ./Main > "$F2/capturas/cliente-$fase.log" 2>&1 &
  local cpid=$!
  local vpid=""
  if command -v ffmpeg >/dev/null && [ "$fase" = "base" ]; then
    ffmpeg -y -f x11grab -video_size 1280x960 -framerate 12 -i :97 \
      -c:v libx264 -pix_fmt yuv420p -crf 26 -preset veryfast \
      "$F2/capturas/video-cliente-base.mp4" > "$F2/capturas/ffmpeg.log" 2>&1 &
    vpid=$!
  fi
  python3 "$F2/scripts/capturar.py" "$fase" > "$F2/capturas/capturar-$fase.log" 2>&1
  echo "capturar $fase exit $?"
  tail -5 "$F2/capturas/capturar-$fase.log"
  [ -n "$vpid" ] && kill -INT "$vpid" 2>/dev/null && sleep 2
  kill "$cpid" 2>/dev/null; sleep 3; kill -9 "$cpid" 2>/dev/null
  stop_server
}
run_phase base
run_phase glow9
run_phase glow13exc
python3 "$F2/scripts/bd_fases.py" restaurar
echo "SESION FIN"
ls -la "$F2/capturas"
