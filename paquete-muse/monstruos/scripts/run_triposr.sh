#!/bin/bash
# Espera a que el frente mapas libere cliente+RAM, luego TripoSR serial 20 criaturas mc128
B=~/workspace/openmu-test/hibrido-monstruos
PY=~/workspace/openmu-test/image-to-3d/venv/bin/python
RP=~/workspace/openmu-test/hibrido-local/run_pieza.py
while pgrep -x Main >/dev/null; do echo "$(date +%T) esperando cliente mapas..."; sleep 30; done
sleep 20
while pgrep -x Main >/dev/null; do echo "$(date +%T) cliente mapas volvio, esperando..."; sleep 30; done
echo "$(date +%T) cliente libre, arranca TripoSR serial"
for slug in golem_piedra golem_lava caballero_esqueleto arquero_esqueleto orco_guerrero goblin trol ogro minotauro hombre_lobo vampiro dragon_joven arana_gigante escorpion_gigante slime murcielago_gigante herrero mercader guardia sacerdote; do
  out=$B/$slug/triposr; mkdir -p "$out"
  if [ -s "$out/pieza.glb" ]; then echo "SKIP $slug"; continue; fi
  while pgrep -x Main >/dev/null; do echo "$(date +%T) pausa: cliente mapas activo"; sleep 30; done
  echo "=== $(date +%T) START $slug ==="
  flock /tmp/dripus-triposr.lock -c "$PY $RP $B/$slug/input-gray.png $out 96" > "$out/triposr.log" 2>&1
  echo "=== $(date +%T) DONE $slug rc=$? ==="; tail -2 "$out/triposr.log"
done
echo "ALL TRIPOSR MONSTRUOS DONE"; ls -lh $B/*/triposr/pieza.glb
