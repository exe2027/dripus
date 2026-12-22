#!/usr/bin/env python3
"""Append UI-nueva overrides to staging tema-nuevo (idempotente por marcador)."""
import os
T = os.path.expanduser('~/workspace/openmu-test/ui-nueva/tema-nuevo')
MARK = '/* ===== UI NUEVA 2026-12-22'

BLOCKS = {
'corner_minimap.rcss': '''
/* ===== UI NUEVA 2026-12-22: minimapa circular con marco dorado y gema. */
#ring {
	border-width: 4px;
	border-color: #c9a24b;
	box-shadow: 0 6px 18px rgba(0,0,0,200), 0 0 16px rgba(201,162,75,120),
		inset 0 0 0 2px #070a10, inset 0 0 18px rgba(0,0,0,160);
}
#clip { box-shadow: inset 0 0 24px rgba(0,0,0,180); }
''',
'tooltip.rcss': '''
/* ===== UI NUEVA 2026-12-22: tooltip oscuro/dorado con sombra y entrada. */
@keyframes dripus-tip-in {
	from { opacity: 0; transform: translateY(4dp); }
	to   { opacity: 1; transform: translateY(0dp); }
}
#tooltip_panel {
	decorator: linear-gradient(to bottom, rgba(24,30,42,248) 0%, rgba(8,10,15,250) 100%);
	background-color: rgba(8,10,15,250);
	border: 2dp #c9a24b;
	border-radius: 6dp;
	padding: 6dp 9dp;
	box-shadow: 0 8dp 24dp rgba(0,0,0,220), inset 0 1dp 0 rgba(240,208,128,90);
	animation: dripus-tip-in 0.18s ease-out;
}
.tt-line { color: #f2e7c9; }
''',
'chat_log.rcss': '''
/* ===== UI NUEVA 2026-12-22: chat piedra/dorado translúcido. */
#chat_backdrop {
	decorator: linear-gradient(to bottom, rgba(20,26,38,205) 0%, rgba(7,9,14,220) 100%);
	border: 1dp #8a6d2f;
	border-radius: 6dp;
	box-shadow: inset 0 1dp 0 rgba(240,208,128,60), 0 4dp 14dp rgba(0,0,0,160);
}
.chat-line { font-effect: shadow(0dp 1dp #000000); border-radius: 3dp; }
''',
'my_inventory.rcss': '''
/* ===== UI NUEVA 2026-12-22: inventario piedra/dorado, slots con glow. */
@keyframes dripus-panel-in {
	from { opacity: 0; transform: translateX(14px); }
	to   { opacity: 1; transform: translateX(0px); }
}
#panel { animation: dripus-panel-in 0.25s ease-out; }
.bg-panel {
	decorator: linear-gradient(to bottom, #1a2231 0%, #0c1018 55%, #070a10 100%);
	border: 2px #c9a24b;
	border-radius: 7px;
	box-shadow: 0 12px 34px rgba(0,0,0,225), inset 0 1px 0 rgba(240,208,128,100),
		inset 0 0 26px rgba(0,0,0,170);
}
.equip-slot {
	border: 1px #8a6d2f;
	border-radius: 4px;
	background-color: rgba(8,11,17,190);
	box-shadow: inset 0 2px 7px rgba(0,0,0,210), inset 0 -1px 0 rgba(240,208,128,55);
}
.rail-fill {
	decorator: linear-gradient(to bottom, #3a2a0e 0%, #171106 100%);
	border-color: #c9a24b;
}
''',
'main_frame_top.rcss': '''
/* ===== UI NUEVA 2026-12-22: barra superior piedra/dorado estilo LoL. */
#buttons_top {
	height: 22dp;
	background-color: rgba(10,13,19,225);
	decorator: linear-gradient(to bottom, #232b3a 0%, #0c1018 100%);
	border: 1dp #c9a24b;
	border-radius: 5dp;
	box-shadow: 0 4dp 14dp rgba(0,0,0,200), inset 0 1dp 0 rgba(240,208,128,90);
}
.frame-btn-top {
	top: 3dp; height: 15dp; line-height: 15dp;
	decorator: linear-gradient(to bottom, #2a3446 0%, #121722 100%);
	border: 1dp #8a6d2f;
	border-radius: 4dp;
	color: #ffe9b8;
	letter-spacing: 1dp;
	transition: transform 0.15s, border-color 0.15s, box-shadow 0.15s;
}
.frame-btn-top:hover {
	border-color: #f0d078;
	transform: translateY(-1dp);
	box-shadow: 0 0 12dp rgba(232,200,115,170);
}
.frame-btn-top.open {
	decorator: linear-gradient(to bottom, #a32414 0%, #5e1006 100%);
	border-color: #f0d078;
	color: #ffffff;
}
''',
'item_grid.rcss': '''
/* ===== UI NUEVA 2026-12-22: grilla de ítems dorada, celdas hundidas. */
.item-cell-art {
	border: 1px #6e5626;
	border-radius: 3px;
	background-color: rgba(8,11,17,150);
	box-shadow: inset 0 2px 6px rgba(0,0,0,200), inset 0 -1px 0 rgba(240,208,128,45);
}
.item-grid-frame {
	border: 2px #c9a24b;
	border-radius: 6px;
	box-shadow: inset 0 0 14px rgba(0,0,0,190), 0 0 10px rgba(201,162,75,70);
}
.item-grid-cells { background-color: rgba(10,13,19,235); }
''',
'docked_panel_frame.rcss': '''
/* ===== UI NUEVA 2026-12-22: marco de paneles acoplados oscuro/dorado. */
@keyframes dripus-dock-in {
	from { opacity: 0; transform: translateX(12px); }
	to   { opacity: 1; transform: translateX(0px); }
}
#panel { animation: dripus-dock-in 0.25s ease-out; }
.docked-header-rail-fill {
	decorator: linear-gradient(to bottom, #3a2a0e 0%, #171106 100%);
	border-color: #c9a24b;
}
''',
'character_info.rcss': '''
/* ===== UI NUEVA 2026-12-22: personaje oscuro/dorado (fork de modern). */
@keyframes dripus-panel-in2 {
	from { opacity: 0; transform: translateX(14px); }
	to   { opacity: 1; transform: translateX(0px); }
}
#panel { animation: dripus-panel-in2 0.25s ease-out; }
''',
'npc_shop.rcss': '''
/* ===== UI NUEVA 2026-12-22: tienda NPC oscuro/dorado (fork de modern). */
@keyframes dripus-shop-in {
	from { opacity: 0; transform: translateX(-14px); }
	to   { opacity: 1; transform: translateX(0px); }
}
#panel { animation: dripus-shop-in 0.25s ease-out; }
''',
'purchase_shop.rcss': '''
/* ===== UI NUEVA 2026-12-22: tienda de compra oscuro/dorado (fork). */
@keyframes dripus-shop-in2 {
	from { opacity: 0; transform: translateX(-14px); }
	to   { opacity: 1; transform: translateX(0px); }
}
#panel { animation: dripus-shop-in2 0.25s ease-out; }
''',
'item_help.rcss': '''
/* ===== UI NUEVA 2026-12-22: tooltip de ítem oscuro/dorado (fork). */
#tip_box {
	decorator: linear-gradient(to bottom, rgba(24,30,42,248) 0%, rgba(8,10,15,250) 100%);
	border: 2px #c9a24b;
	border-radius: 6px;
	box-shadow: 0 8px 24px rgba(0,0,0,220), inset 0 1px 0 rgba(240,208,128,90);
}
''',
'char_make.rcss': '''
/* ===== UI NUEVA 2026-12-22: crear héroe oscuro/dorado (fork). */
@keyframes dripus-make-in {
	from { opacity: 0; transform: translateY(16dp); }
	to   { opacity: 1; transform: translateY(0dp); }
}
#panel, #class_panel, #attributes_panel { animation: dripus-make-in 0.5s ease-out; }
''',
'server_select.rcss': '''
/* ===== UI NUEVA 2026-12-22: selección de servidor animada dorada. */
@keyframes dripus-srv-in {
	from { opacity: 0; transform: translateY(18dp); }
	to   { opacity: 1; transform: translateY(0dp); }
}
#panel { animation: dripus-srv-in 0.6s ease-out; }
.server-row, .group-btn {
	transition: transform 0.15s, border-color 0.15s, box-shadow 0.15s;
}
.server-row:hover, .group-btn:hover {
	transform: translateY(-1dp);
	box-shadow: 0 0 14dp rgba(232,200,115,170);
}
''',
'loading.rcss': '''
/* ===== UI NUEVA 2026-12-22: carga con brillo dorado. */
@keyframes dripus-load-glow {
	0% { opacity: 0.75; } 50% { opacity: 1; } 100% { opacity: 0.75; }
}
#logo, #cargando { animation: dripus-load-glow 2s ease-in-out infinite; }
''',
'chat_input.rcss': '''
/* ===== UI NUEVA 2026-12-22: entrada de chat piedra/dorado. */
#panel {
	decorator: linear-gradient(to bottom, rgba(24,30,42,235) 0%, rgba(8,10,15,240) 100%);
	border: 1dp #c9a24b;
	border-radius: 5dp;
	box-shadow: inset 0 1dp 0 rgba(240,208,128,70), 0 4dp 14dp rgba(0,0,0,180);
}
.cib-btn { border: 1dp #8a6d2f; border-radius: 4dp; transition: transform 0.15s, border-color 0.15s; }
.cib-btn:hover { border-color: #f0d078; transform: translateY(-1dp); }
''',
'mini_map.rcss': '''
/* ===== UI NUEVA 2026-12-22: minimapa Tab con marco dorado. */
@keyframes dripus-map-in {
	from { opacity: 0; transform: scale(0.985); }
	to   { opacity: 1; transform: scale(1); }
}
body { animation: dripus-map-in 0.25s ease-out; }
''',
}

for name, block in BLOCKS.items():
    p = os.path.join(T, name)
    if not os.path.exists(p):
        print('FALTA', name); continue
    s = open(p).read()
    if MARK in s:
        print('ya', name); continue
    open(p, 'a').write(block)
    print('ok', name)
