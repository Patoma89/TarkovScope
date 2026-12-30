"""
TTC - Datos Puros de 'End of the Line' & Questline 'The Guiding Hand' (Patch 1.4.0.1)
Búnker subterráneo NODE-3 bajo Peak Likhapallo (2 tránsitos desde Woods) y boss Povodyr.
Módulo 100% puro (sin dependencias de UI).
"""
from typing import Any, Dict, List

END_OF_THE_LINE_META: Dict[str, Any] = {
    "eyebrow": "PATCH 1.4.0.1 · UNDERGROUND BUNKER NODE-3",
    "title": "End of the Line",
    "subtitle_es": (
        "Complejo subterráneo soviético NODE-3 bajo Peak Likhapallo (acceso inicial por 2 tránsitos desde Woods). "
        "Botín aumentado en todos los modos desde el hotfix 1.4.0.1. Hogar de Povodyr, sus guardias reales y fantasmas."
    ),
    "subtitle_en": (
        "Multi-story Soviet underground bunker NODE-3 beneath Peak Likhapallo (initial access via 2 transits from Woods). "
        "Increased loot across all game modes as of hotfix 1.4.0.1. Home to Povodyr, real guards, and phantoms."
    ),
    "patch": "1.4.0.1",
    "hero_stats": [
        {"label_es": "Tiempo de raid", "label_en": "Raid timer", "value_es": "40 minutos", "value_en": "40 minutes"},
        {"label_es": "Jugadores / Squad", "label_en": "Players / Squad", "value_es": "4–8 PMCs (Máx 4)", "value_en": "4–8 PMCs (Max 4)"},
        {"label_es": "Seguro (Insurance)", "label_en": "Insurance", "value_es": "Desactivado", "value_en": "Disabled"},
        {"label_es": "Spawn Povodyr", "label_en": "Povodyr spawn", "value_es": "100% (Todos modos)", "value_en": "100% (All modes)"},
    ],
}

END_OF_THE_LINE_PREREQS: List[Dict[str, str]] = [
    {
        "title_es": "Jaeger LL2",
        "title_en": "Jaeger LL2",
        "desc_es": "Alcanzá Nivel de Lealtad 2 con Jaeger para iniciar la cadena narrativa 'The Guiding Hand'.",
        "desc_en": "Reach Loyalty Level 2 with Jaeger to unlock 'The Guiding Hand' quest chain.",
    },
    {
        "title_es": "2 Tránsitos desde Woods (In Beast's Skin)",
        "title_en": "2 Woods Transits (In Beast's Skin)",
        "desc_es": "Completar 'In Beast's Skin' habilita el tránsito de búnker y el de montaña (Sniper Rock) en Woods. Basta que 1 miembro del grupo lo tenga desbloqueado para activar el tránsito para todo el lobby.",
        "desc_en": "Finishing 'In Beast's Skin' unlocks both the bunker and mountain (Sniper Rock) transits on Woods. Only 1 lobby member needs it unlocked to transit the whole squad.",
    },
    {
        "title_es": "Tunnel Map (Cola directa tras 'Invitation')",
        "title_en": "Tunnel Map (Direct Queue after 'Invitation')",
        "desc_es": "Tras completar 'Invitation', cada miembro del grupo necesita su propio Tunnel Map (se consume al entrar) para hacer cola directa desde el selector de mapas.",
        "desc_en": "After finishing 'Invitation', every player in a group needs their own Tunnel Map (consumed on entry) to queue directly from the map screen.",
    },
]

GUIDING_HAND_QUESTLINE: List[Dict[str, Any]] = [
    {
        "id": "gh_01_failed_retreat",
        "step": "01",
        "name": "The Guiding Hand – Failed Retreat",
        "map": "Reserve",
        "trader": "Jaeger",
        "summary_es": "Investigá la zona de tránsito hacia Woods y las dos barracas de guardia en el noroeste de Reserve (cerca de Train Station / Depot).",
        "summary_en": "Investigate the Woods transit area and both guard barracks in northwest Reserve (near Train Station / Depot).",
        "objectives": [
            {"id": "gh_01_a", "es": "Investigar el punto de tránsito a Woods en Reserve", "en": "Investigate the Woods transit area on Reserve"},
            {"id": "gh_01_b", "es": "Investigar la primera barraca de guardia y leer las notas", "en": "Investigate the first guard barracks and read notes"},
            {"id": "gh_01_c", "es": "Investigar la segunda barraca de guardia y extraer", "en": "Investigate the second guard barracks and extract"},
        ],
    },
    {
        "id": "gh_02_trails",
        "step": "02",
        "name": "The Guiding Hand – Trails",
        "map": "Lighthouse · Woods · Customs",
        "trader": "Jaeger",
        "summary_es": "Localizá cuerpos con cartas/rastros de Povodyr junto a tres puntos de tránsito entre mapas.",
        "summary_en": "Locate bodies carrying Povodyr's notes near three map-to-map transit crossings.",
        "objectives": [
            {"id": "gh_02_a", "es": "Rastro en el tránsito Lighthouse → Shoreline", "en": "Trail at Lighthouse → Shoreline transit"},
            {"id": "gh_02_b", "es": "Rastro en el tránsito Lighthouse → Woods (cerca de Scav House)", "en": "Trail at Lighthouse → Woods transit (near Scav House)"},
            {"id": "gh_02_c", "es": "Rastro en el tránsito Customs → Reserve", "en": "Trail at Customs → Reserve transit"},
        ],
    },
    {
        "id": "gh_03_beasts_skin",
        "step": "03",
        "name": "The Guiding Hand – In Beast's Skin (3 Pruebas)",
        "map": "Múltiples mapas",
        "trader": "Jaeger",
        "summary_es": "Misión hub que desbloquea 3 pruebas simultáneas; se pueden completar en cualquier orden. Habilita los 2 tránsitos de Woods hacia End of the Line.",
        "summary_en": "Hub task unlocking 3 concurrent trials that can be finished in any order. Unlocks both Woods transits to End of the Line.",
        "objectives": [
            {"id": "gh_03_mark_lh", "es": "The Mark: esconder Killer's Knife en Lighthouse (Mountain Pass, bolsas de arena)", "en": "The Mark: stash Killer's Knife at Lighthouse (Mountain Pass sandbags)"},
            {"id": "gh_03_mark_res", "es": "The Mark: esconder Killer's Knife en Reserve (Cliff Descent, contenedor rojo de arena)", "en": "The Mark: stash Killer's Knife at Reserve (Cliff Descent red sand container)"},
            {"id": "gh_03_mark_sh", "es": "The Mark: esconder Killer's Knife en Shoreline (Climber's Trail, junto al pino)", "en": "The Mark: stash Killer's Knife at Shoreline (Climber's Trail spruce tree)"},
            {"id": "gh_03_blind", "es": "Blind Ones: eliminar 2 PMCs sin morir en Woods, Lighthouse o Reserve", "en": "Blind Ones: kill 2 PMCs without dying on Woods, Lighthouse or Reserve"},
            {"id": "gh_03_dark", "es": "Master of The Dark: 12 bajas nocturnas (22:00–06:00) — 3 en Woods, 3 Interchange, 3 Lighthouse, 3 Customs", "en": "Master of The Dark: 12 night kills (22:00–06:00) — 3 Woods, 3 Interchange, 3 Lighthouse, 3 Customs"},
        ],
    },
    {
        "id": "gh_04_invitation",
        "step": "04",
        "name": "The Guiding Hand – Invitation (Unlock)",
        "map": "Woods → End of the Line",
        "trader": "Jaeger",
        "summary_es": "Entrá a End of the Line por uno de los 2 tránsitos en Woods, recuperá la intel de la Sala de Control y sobreviví para desbloquear el mapa y 5 misiones nuevas.",
        "summary_en": "Transit from Woods into End of the Line, retrieve Control Room intel, and extract alive to unlock direct queue and 5 follow-up quests.",
        "objectives": [
            {"id": "gh_04_a", "es": "Tomar un tránsito de Woods hacia End of the Line", "en": "Take a Woods transit to End of the Line"},
            {"id": "gh_04_b", "es": "Seguir los símbolos, encontrar a Boris y su último mensaje", "en": "Follow the symbols, find Boris and his last message"},
            {"id": "gh_04_c", "es": "Recuperar el reporte Rostekhnadzor y datos internos de TerraGroup y extraer vivo", "en": "Recover the Rostekhnadzor report and TerraGroup internal data and extract alive"},
        ],
    },
    {
        "id": "gh_05_price_discovery",
        "step": "05",
        "name": "The Guiding Hand – Price of Scientific Discovery",
        "map": "End of the Line",
        "trader": "Prapor",
        "summary_es": "Misión final de la cadena entregada por Prapor tras completar 'Invitation'. Recompensa destacada: 1× S I C C organizational pouch + 65.000 XP.",
        "summary_en": "Follow-up task from Prapor after 'Invitation'. Headline reward: 1× S I C C organizational pouch + 65,000 XP.",
        "objectives": [
            {"id": "gh_05_a", "es": "Eliminar 5 seguidores reales de Povodyr (los fantasmas no cuentan)", "en": "Eliminate 5 real Povodyr followers (phantoms do not count)"},
            {"id": "gh_05_b", "es": "Registrar el Lobby del laboratorio en End of the Line", "en": "Search the laboratory lobby on End of the Line"},
            {"id": "gh_05_c", "es": "Registrar el Checkpoint del laboratorio en End of the Line", "en": "Search the laboratory checkpoint on End of the Line"},
            {"id": "gh_05_d", "es": "Registrar la sala de operaciones (Operating Room) del laboratorio", "en": "Search the laboratory operating room"},
            {"id": "gh_05_e", "es": "Encontrar y entregar la pista sobre la ubicación de los documentos", "en": "Locate, obtain and hand over the clue about the documents"},
        ],
    },
]

END_OF_THE_LINE_BUNKER_QUESTS: List[Dict[str, Any]] = [
    {
        "quest_id": 1608,
        "title": "The Guiding Hand - Price of Scientific Discovery",
        "trader": "Prapor",
        "exp": 65000,
        "summary_es": "Eliminá 5 seguidores de Povodyr, inspeccioná Lobby, Checkpoint y Operating Room del laboratorio y entregá la pista.",
        "summary_en": "Kill 5 Povodyr followers, search Lab Lobby/Checkpoint/Operating Room, and hand over the clue.",
        "reward_es": "1× S I C C organizational pouch · 400.000 ₽",
        "reward_en": "1× S I C C organizational pouch · 400,000 ₽",
    },
    {
        "quest_id": 1609,
        "title": "Junction Station",
        "trader": "Ragman",
        "exp": 28000,
        "summary_es": "Encontrá en raid y entregá las facturas del hub logístico NODE-3 (NODE-3 logistics hub invoices).",
        "summary_en": "Find in raid and hand over the NODE-3 logistics hub invoices.",
        "reward_es": "1× Gruppa 99 T30 (Black) · 275.000 ₽",
        "reward_en": "1× Gruppa 99 T30 (Black) · 275,000 ₽",
    },
    {
        "quest_id": 1610,
        "title": "Risk Management",
        "trader": "Peacekeeper",
        "exp": 28000,
        "summary_es": "Encontrá en raid y entregá 2× NODE-3 facility server (cuidado: Flooded Basement no permite mochila).",
        "summary_en": "Find in raid and hand over 2× NODE-3 facility server (Flooded Basement allows no backpack).",
        "reward_es": "1× HK G36 5.56x45 · 1.650 €",
        "reward_en": "1× HK G36 5.56x45 · 1,650 €",
    },
    {
        "quest_id": 1611,
        "title": "Strategic Reserve - Reconnaissance",
        "trader": "Prapor",
        "exp": 28000,
        "summary_es": "Encontrá en raid y entregá 3× Tunnel map (los consumidos al entrar directo no cuentan).",
        "summary_en": "Find in raid and hand over 3× Tunnel map (maps consumed for direct queue do not count).",
        "reward_es": "1× KBP VSK-94 9x39 · 275.000 ₽",
        "reward_en": "1× KBP VSK-94 9x39 · 275,000 ₽",
    },
    {
        "quest_id": 1612,
        "title": "Suspicious Med History",
        "trader": "Therapist",
        "exp": 28000,
        "summary_es": "Encontrá en raid y entregá 6× NODE-3 patient medical records.",
        "summary_en": "Find in raid and hand over 6× NODE-3 patient medical records.",
        "reward_es": "1× LBT-2670 Slim Field Med Pack · 275.000 ₽",
        "reward_en": "1× LBT-2670 Slim Field Med Pack · 275,000 ₽",
    },
]

END_OF_THE_LINE_EXTRACTS: List[Dict[str, str]] = [
    {
        "name": "Povodyr's Path",
        "req_es": "Escalera superior en el hueco central (junto a la escalera de mano). Requiere Povodyr's Map del boss.",
        "req_en": "Top of the middle staircase at the ladder. Requires Povodyr's Map dropped by boss Povodyr.",
        "type": "Boss Key",
    },
    {
        "name": "Flooded Basement",
        "req_es": "Drenar el nivel del agua desde el interruptor en Train Station Control Room + sin mochila equipada. Al fondo de la escalera en un pequeño túnel desde la esquina de la zona logística de camiones.",
        "req_en": "Drain water via the switch inside Train Station Control Room + no backpack equipped. Bottom of stairs in a small tunnel off the truck logistics corner.",
        "type": "Conditional",
    },
    {
        "name": "Transit to Woods",
        "req_es": "Ubicado en el piso superior de la instalación. Disponible 1 minuto después del inicio de la raid.",
        "req_en": "Located at the top floor of the facility. Available 1 minute after raid start.",
        "type": "Transit",
    },
]

TUNNEL_MAP_SPAWNS: List[Dict[str, str]] = [
    {"loc_es": "Sobre Povodyr", "loc_en": "On Povodyr", "detail_es": "Drop directo al eliminar al boss.", "detail_en": "Dropped directly when eliminating the boss."},
    {"loc_es": "Train Station Control Room (×3)", "loc_en": "Train Station Control Room (×3)", "detail_es": "Sobre una silla, sobre un escritorio volcado o bajo la partición.", "detail_en": "On a chair, on a flipped desk, or under the partition."},
    {"loc_es": "Estación Central — Pallets", "loc_en": "Central Station — Pallets", "detail_es": "Sobre una pila de pallets en medio de la zona ferroviaria.", "detail_en": "On a pile of pallets in the middle of the train station."},
    {"loc_es": "Estación Central — Tráiler Dañado", "loc_en": "Central Station — Damaged Trailer", "detail_es": "Encima del tráiler dañado en la nave principal.", "detail_en": "On top of a damaged trailer in the main station hall."},
    {"loc_es": "Estación Central — Camión Azul", "loc_en": "Central Station — Blue Truck", "detail_es": "Encima de una caja junto al camión azul.", "detail_en": "On top of a box next to the blue truck."},
]

END_OF_THE_LINE_WARNINGS: List[Dict[str, str]] = [
    {
        "title_es": "Sin Seguro (No Insurance)",
        "title_en": "No Insurance",
        "desc_es": "Todo equipo asegurado que pierdas dentro de End of the Line se pierde permanentemente (los traders envían correo indicando que no recuperaron nada).",
        "desc_en": "Any insured gear lost inside End of the Line is permanently gone (traders report recovery teams could not reach it).",
    },
    {
        "title_es": "Seguidores Fantasma de Povodyr",
        "title_en": "Povodyr's Phantom Followers",
        "desc_es": "Hasta 5 alucinaciones acompañan al boss y sus guardias reales (665 HP). Desaparecen de un tiro para hacerte delatar tu posición.",
        "desc_en": "Up to 5 hallucination guards patrol alongside real followers (665 HP) and vanish when shot to bait your gunfire.",
    },
    {
        "title_es": "120 HP en Cabeza & 15 Slots de Bolsillo",
        "title_en": "120 Head HP & 15 Pocket Slots",
        "desc_es": "Povodyr no usa casco pero tiene 120 HP de cabeza, placas Clase 5 y Benelli M3 Super 90. Tiene 5 bolsillos de 3 slots.",
        "desc_en": "Povodyr wears no helmet but has 120 head HP, Class 5 plates, Benelli M3 Super 90, and five 3-slot pockets.",
    },
    {
        "title_es": "Límite de escuadra: 4 jugadores",
        "title_en": "4-Player Squad Cap",
        "desc_es": "Desde el parche 1.4.0.0 el máximo de grupo se redujo de 5 a 4 PMCs en todos los modos.",
        "desc_en": "Patch 1.4.0.0 caps maximum squad size at 4 PMCs (down from 5).",
    },
]
