# Gorro Witch sobre la cabeza — 2026-12-24

![Cliente](hoja-gorro-bruja-cliente.jpg)
![Antes/después offline](render-witch-antes-despues.jpg)
![7 cascos después](render-7-cascos-despues.jpg)

## Causa (medida)
El skinning de sets normalizó **todo casco a la misma caja**
(`sets-completos-cliente/skinning.py`: casco z156–194; en glTF con
contorno y151–195), mientras la cabeza mide y159–188 y los hombros
quedan ~y152–164. Resultado: el borde inferior del gorro/casco caía
en cuello/hombros y tapaba la cara. Era el mismo error en las 7
clases, no solo Witch.

## Arreglo
`corregir-cascos.py` remapea la caja del casco (malla + contorno) por
clase en espacio bind; pesos al hueso Head y animaciones intactos,
materiales con textura embebida (sin trazo blanco):

| Clase | Antes y | Después y | Lectura |
|---|---|---|---|
| Witch gorro | 151–195 | **176–210**, ala ancho 47 | ala en la frente, punta alta, cara debajo |
| Elf diadema | 151–195 | 173–203 | sobre la frente, cuernos arriba |
| Dark Sage capucha | 151–195 | 163–197 | abertura deja cara |
| Shadow casco | 151–195 | 161–197 | borde en barbilla |
| Ice casco | 151–195 | 160–198 | borde en barbilla/gola |
| Viking casco | 151–195 | 165–197 | cubrenuca, cara libre |
| Orc casco | 151–195 | 161–198 | colgajos de hueso a barbilla |

Salidas: `glb-piezas/<clase>-casco.glb` (7, para slot
MODEL_ITEM_7_29) y `glb-sets/<clase>-completo-v10-gorro.glb` (7 sets
completos desde v9 sin trazo). Medidas en `medidas.json`.

## Validado en cliente real
1920×1080 plaza Capital +0 (`capturas/`, hoja
`hoja-gorro-bruja-cliente.jpg`): Witch con set frente/caminando/
orbital y sin set (solo gorro) frente/caminando/orbital — el gorro
va puesto sobre la cabeza, ala sobre la frente, ya no sobre los
hombros; Elf con set frente/caminando con diadema sobre la frente.
BD restaurada: hash igual, 0 ítems distintos, posición 124,114
(`corrida3.log`).

## Honesto
- La cara que se ve debajo es la del cuerpo plantilla (piel sin
  rasgos de su imagen); el gorro ya no la tapa, pero rostro/pelo
  propios siguen pendientes del frente personaje-igual-imagen.
- En capturas frente una hoja/banner cruza la cara; caminando y
  orbital se ve el gorro sentado en la cabeza.
- Solo Witch y Elf con captura en cliente; las otras 5 clases llevan
  la misma corrección medida y render offline
  (`render-7-cascos-despues.jpg`).
- Los GLB corregidos están en esta carpeta; falta instalarlos sobre
  `inventario-gira-20261224/glb-piezas/` cuando el lock de cliente
  quede libre de otros frentes, para que toda corrida futura los use.
- Regla para masa 140: ningún casco con borde inferior bajo y160;
  gorros/diademas borde ≥173.
