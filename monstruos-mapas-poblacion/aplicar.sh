#!/usr/bin/env bash
# Aplica la poblacion v3 (avisos corregidos) + safezone Sumergida a la BD local de OpenMU. NO correr sin decision
# explicita: exige CONFIRMAR_APLICAR=SI y hace respaldo pg_dump antes.
# Conexion por variables libpq estandar (PGHOST/PGPORT/PGUSER/PGDATABASE);
# revisar que apuntan a la BD local correcta antes de confirmar.
set -euo pipefail
cd "$(dirname "$0")"

if [ "${CONFIRMAR_APLICAR:-}" != "SI" ]; then
    echo "No aplicado. Para aplicar: CONFIRMAR_APLICAR=SI ./aplicar.sh" >&2
    echo "Antes: servidor detenido o en ventana sin jugadores, y cliente serial libre para validar." >&2
    exit 1
fi

export PGHOST="${PGHOST:-127.0.0.1}"
export PGPORT="${PGPORT:-5432}"
export PGDATABASE="${PGDATABASE:-openmu}"
export PGUSER="${PGUSER:-postgres}"
echo "Destino: $PGUSER@$PGHOST:$PGPORT/$PGDATABASE"

respaldo="respaldo-monsterspawnarea-$(date +%Y%m%d-%H%M%S).sql"
pg_dump -t 'config."MonsterSpawnArea"' -t 'config."MonsterDefinition"' \
        -t 'config."MonsterAttribute"' -t 'config."GameMapDefinition"' > "$respaldo"
echo "Respaldo previo: $respaldo ($(wc -c < "$respaldo") bytes)"

psql -v ON_ERROR_STOP=1 -f aplicar-poblacion.sql
psql -v ON_ERROR_STOP=1 -f aplicar-safezone-sumergida.sql
echo "Aplicado. Siguiente: reiniciar servidor OpenMU y validar en cliente"
echo "serial por mapa (spawns, NPC nuevos, bosses, rendimiento, conectividad)."
echo "Reversion: psql -v ON_ERROR_STOP=1 -f revertir-poblacion.sql"
echo "           psql -v ON_ERROR_STOP=1 -f revertir-safezone-sumergida.sql"
