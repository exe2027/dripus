# Viking-01 piloto 5 piezas en cliente +13 — 2026-12-22

![Hoja cliente +13](hoja-viking01-mas13-cliente.jpg)
![Preview offline](preview-frente.png)

## Montaje
- 5 piezas pintadas Kaggle (casco/guantes/armadura/pantalón/botas) calzadas al rig Bip01 Shadow v3 por slot/zona, escala por pieza, material Metallic 0/Roughness 0.85, flotantes guantes (2 discos) y pieza suelta pantalón eliminados. GLB: `overlay/Data/Item/viking01_set.glb` (15,1 MB) como `MODEL_ITEM_8_29`; resto slots set29 malla vacía. Script `skinning_viking.py`, preview offline frente/perfil/espalda validado antes de cliente.
- Cliente real plaza Capital (124,114), equipo nivel 13 verificado por state, sin alas/arma/escudo (slots 0,1,7,8 fuera). Capturas reposo + caminando en `capturas/` (mas13-plaza-b, mas13-v2x..v6x paseo). BD restaurada hash igual, 0 ítems distintos, posición 128,110 (la que traía al entrar; otra corrida la había movido de 150,215).

## Honesto
- **+13 quema a blanco**: en cliente el set se lee blanco/dorado con gema turquesa, el gris/marrón/piel del diseño casi no se distingue a distancia MU. Mismo defecto conocido de Adamantine +9/+13; falta bajar brillo.
- Frente/perfil/espalda caminando capturados en paseo (v21/v31/v41/v51/v61), pero a esa distancia y con el quemado no se juzga detalle fino; el detalle se valida en preview offline.
- Gema/llama buff roja sobre cabeza y banner Capital persisten en captura.
- Captura +0 de comparación no se hizo: cliente ocupado por otra corrida al intentarlo (flock).
