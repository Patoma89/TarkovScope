"""
TTC - Datos Puros de 'Terminal' (The Ticket & 4 Finales)
Replica 1:1 la estructura, etapas 01-12 e imágenes verificadas de TarkovIndex para #terminal.
"""
from typing import Any, Dict, List

TERMINAL_META: Dict[str, Any] = {
    "eyebrow": "FINAL RAID",
    "title": "Terminal",
    "subtitle_en": (
        "The final escape from Tarkov. Enter the fortified seaport through Shoreline, "
        "recover your equipment, restore power and reach the Zubr Boat. The raid is shared by all four story endings."
    ),
    "subtitle_es": (
        "El escape final de Tarkov. Ingresá al puerto fortificado desde Shoreline, "
        "recuperá tu equipo en la armería, restablecé la energía y llegá al barco Zubr. La incursión es compartida por los cuatro finales."
    ),
    "banner_url": "/cache/story_chapters/the_ticket_banner.png",
    "entry_map_url": "/cache/story_chapters/gallery/Tour_Shoreline_Map_fa09caa2.jpg",
    "hero_stats": [
        {
            "label_en": "Squad size",
            "label_es": "Escuadra",
            "value_en": "1–5 players",
            "value_es": "1–5 jugadores",
        },
        {
            "label_en": "Raid timer",
            "label_es": "Duración",
            "value_en": "50 minutes",
            "value_es": "50 minutos",
        },
        {
            "label_en": "Story paths",
            "label_es": "Rutas finales",
            "value_en": "4 story endings",
            "value_es": "4 finales de historia",
        },
    ],
    "access_window_en": (
        "Approach the Shoreline port watchtower intercom during 21:00–06:00 and carry ONLY the access item matching your chosen ending."
    ),
    "access_window_es": (
        "Acercate al intercomunicador de la torre de vigilancia del puerto en Shoreline entre 21:00 y 06:00 llevando SOLO el ítem de acceso de tu final elegido."
    ),
}

TERMINAL_TOC_STAGES: List[Dict[str, Any]] = [
    {"num": "01", "anchor": "term-sec-01", "title_en": "Prepare for Terminal", "title_es": "Preparación para Terminal", "savior_only": False},
    {"num": "02", "anchor": "term-sec-02", "title_en": "Enter from Shoreline", "title_es": "Entrar desde Shoreline", "savior_only": False},
    {"num": "03", "anchor": "term-sec-03", "title_en": "Pass security and recover initial supplies", "title_es": "Control de seguridad y equipo inicial", "savior_only": False},
    {"num": "04", "anchor": "term-sec-04", "title_en": "Find the armory key and recover gear", "title_es": "Llave de armería y recuperar tu equipo", "savior_only": False},
    {"num": "05", "anchor": "term-sec-05", "title_en": "Recover Alpha-1 inside Terminal", "title_es": "Recuperar Alpha-1 en Terminal", "savior_only": True},
    {"num": "06", "anchor": "term-sec-06", "title_en": "Retrieve the Black Division pass", "title_es": "Conseguir tarjeta Black Division", "savior_only": False},
    {"num": "07", "anchor": "term-sec-07", "title_en": "Open the administration passage", "title_es": "Abrir paso de administración", "savior_only": False},
    {"num": "08", "anchor": "term-sec-08", "title_en": "Open the fuel depot gate", "title_es": "Abrir compuerta del depósito", "savior_only": False},
    {"num": "09", "anchor": "term-sec-09", "title_en": "Restore pump station power", "title_es": "Restablecer estación de bombeo", "savior_only": False},
    {"num": "10", "anchor": "term-sec-10", "title_en": "Collect the pier key and choose a route", "title_es": "Llave del muelle y elegir ruta", "savior_only": False},
    {"num": "11", "anchor": "term-sec-11", "title_en": "Escape on the Zubr Boat", "title_es": "Escapar en el barco Zubr", "savior_only": False},
    {"num": "12", "anchor": "term-sec-12", "title_en": "Confirm your ending", "title_es": "Confirmar tu final", "savior_only": False},
]

TERMINAL_ENDINGS_META: List[Dict[str, Any]] = [
    {
        "id": "savior",
        "title": "Saviour",
        "badge_en": "Good Ending · Mr. Kerman",
        "badge_es": "Buen Final · Mr. Kerman",
        "achievement": "Savior",
        "ach_id_pvp": "ach_wiki_savior",
        "ach_id_pve": "ach_wiki_savior_pve_zone",
        "color": "#91ad7b",
        "tag": "[SAVIOR]",
        "entry_item_name": "Reprogrammed RFID keycard with Mr. Kerman's hash codes",
        "entry_item_icon": "/cache/gear/craft_rfid.png",
        "req_en": "Side with Mr. Kerman, recover Alpha-1 in the armory room (Stage 05), and extract on the Zubr Boat.",
        "req_es": "Colaborá con Mr. Kerman, recogé Alpha-1 en la sala de armería (Etapa 05) y extraé en el barco Zubr.",
        "route_en": "Kerman hash decryption -> Alpha-1 required in Armory -> Terminal walkthrough -> Southern Pier Zubr.",
        "route_es": "Descifrado con Kerman -> Alpha-1 obligatorio en Armería -> Recorrido Terminal -> Muelle Sur Zubr.",
    },
    {
        "id": "survivor",
        "title": "Survivor",
        "badge_en": "Independent Survival Ending",
        "badge_es": "Final Superviviente",
        "achievement": "Survivor",
        "ach_id_pvp": "ach_wiki_survivor",
        "ach_id_pve": "ach_wiki_survivor_pve_zone",
        "color": "#a9c8df",
        "tag": "[SURVIVOR]",
        "entry_item_name": "Prapor's letter for the port checkpoint",
        "entry_item_icon": "/cache/gear/case_document_case.png",
        "req_en": "Bypass Kerman's path using Prapor's port letter at the Shoreline intercom call button (21:00–06:00).",
        "req_es": "Usá la carta de Prapor en el botón de llamada del intercomunicador de Shoreline (21:00–06:00).",
        "route_en": "Prapor's checkpoint letter -> Shoreline intercom call -> Armory gear recovery -> Panels & Pump -> Zubr Boat.",
        "route_es": "Carta de Prapor -> Llamada en intercomunicador Shoreline -> Recuperar equipo -> Bombeo -> Zubr Boat.",
    },
    {
        "id": "debtor",
        "title": "Debtor",
        "badge_en": "Neutral Ending · Faction Debt",
        "badge_es": "Final Neutral · Deuda",
        "achievement": "Debtor",
        "ach_id_pvp": "ach_wiki_debtor",
        "ach_id_pve": "ach_wiki_debtor_pve_zone",
        "color": "#d7b981",
        "tag": "[DEBTOR]",
        "entry_item_name": "RFID keycard with unknown name",
        "entry_item_icon": "/cache/gear/craft_rfid.png",
        "req_en": "Follow the unnamed RFID / topographical search line and swipe at the Shoreline watchtower.",
        "req_es": "Completá la ruta topográfica de RFID sin nombre y pasala en la torre de Shoreline.",
        "route_en": "Unnamed RFID keycard -> Shoreline intercom swipe -> Armory -> Fuel depot & Pump -> Zubr Boat.",
        "route_es": "RFID sin nombre -> Lector de Shoreline -> Armería -> Depósito y Bombeo -> Zubr Boat.",
    },
    {
        "id": "fallen",
        "title": "Fallen",
        "badge_en": "Bad / Consequence Ending",
        "badge_es": "Final Oscuro / Consecuencia",
        "achievement": "Fallen",
        "ach_id_pvp": "ach_wiki_fallen",
        "ach_id_pve": "ach_wiki_fallen_pve_zone",
        "color": "#d96b6b",
        "tag": "[FALLEN]",
        "entry_item_name": "Reprogrammed RFID keycard with Prapor's hash codes",
        "entry_item_icon": "/cache/gear/craft_rfid.png",
        "req_en": "Use Prapor's reprogrammed hash keycard at the Terminal gate and fight through heavy pursuit.",
        "req_es": "Ingresá con la tarjeta RFID reprogramada con los códigos hash de Prapor hacia el desenlace oscuro.",
        "route_en": "Prapor hash RFID -> Shoreline port entry -> Armory recovery -> Terminal clear -> Zubr Boat.",
        "route_es": "RFID con hashes de Prapor -> Entrada puerto Shoreline -> Armería -> Terminal completo -> Zubr Boat.",
    },
]

TERMINAL_WARNINGS: Dict[str, Any] = {
    "loadout_items": [
        {
            "name": "Toolset",
            "icon_url": "/cache/gear/rew_toolset.png",
            "note_en": "Required for the electrical panel repairs (also has 3 backup spawns past the metal gate).",
            "note_es": "Requerido para reparar los tableros eléctricos (hay 3 spawns de respaldo tras la compuerta).",
        },
        {
            "name": "Surv12 field surgical kit",
            "icon_url": "/cache/medical/surv12_field_surgical_kit.png",
            "note_en": "Recommended medical equipment for prolonged Black Division and RUAF fights.",
            "note_es": "Cirugía recomendada para combates prolongados contra Black Division y RUAF.",
        },
        {
            "name": "SZ-1 explosive charge — Terminal",
            "icon_url": "/cache/story_chapters/gallery/Terminalexplosivespawn1close_caa9ddb5.jpg",
            "note_en": "Found ONLY inside Terminal (7 fixed spawns). The Icebreaker SZ-1 explosive does NOT work in Terminal.",
            "note_es": "Se consigue SOLO dentro de Terminal (7 spawns fijos). La carga SZ-1 de Icebreaker NO funciona en Terminal.",
        },
        {
            "name": "Secure container Alpha-1",
            "icon_url": "/cache/gear/sec_secure_container_alpha.png",
            "note_en": "Savior only: must be recovered from the armory desk under the window during Stage 05.",
            "note_es": "Solo Savior: debés recogerlo del escritorio bajo la ventana en la armería (Etapa 05).",
        },
    ],
    "savior_banner_en": "Saviour only — Alpha-1 required: only the Saviour route needs to collect Secure container Alpha-1 inside the armory room before leaving Terminal.",
    "savior_banner_es": "Solo Saviour — Alpha-1 obligatorio: únicamente la ruta Saviour necesita recoger el contenedor seguro Alpha-1 dentro de la armería.",
    "sz1_title_en": "SZ-1 Explosive Warning & Confiscation",
    "sz1_title_es": "Advertencia SZ-1 y Confiscación de Equipo",
    "sz1_detail_en": (
        "All equipped gear is confiscated upon entering the checkpoint and stored in a random Armory locker. "
        "Do NOT bring Icebreaker's SZ-1 explosive — pick up Terminal's own SZ-1 charge in Stage 08."
    ),
    "sz1_detail_es": (
        "Todo tu equipo queda retenido en un locker aleatorio de la Armería al entrar. "
        "NO lleves el explosivo SZ-1 de Icebreaker: recogé el SZ-1 propio de Terminal en la Etapa 08."
    ),
    "solo_note_en": (
        "Solo players — important: group guides show multiple panels, whereas solo players only need to repair 1 electrical panel to power the pumping station."
    ),
    "solo_note_es": (
        "Jugadores Solo — importante: en escuadra se reparan varios tableros, pero jugando Solo únicamente necesitás reparar 1 tablero eléctrico para dar energía al bombeo."
    ),
}

TERMINAL_ZUBR_TABLE: List[Dict[str, str]] = [
    {"entrants": "1–3", "seats": "3", "notes_en": "Guaranteed boat capacity for all solo, duo and trio squads.", "notes_es": "Capacidad garantizada para escuadras de 1 a 3 PMC."},
    {"entrants": "4", "seats": "3–4", "notes_en": "Randomly spawns 3 or 4 seats; keep backup extraction coordination ready.", "notes_es": "Puede aparecer con 3 o 4 asientos disponibles."},
    {"entrants": "5", "seats": "4–5", "notes_en": "Spawns 4 or 5 seats for full 5-player parties.", "notes_es": "Aparece con 4 o 5 asientos para grupos completos."},
]

TERMINAL_KEYS: List[Dict[str, Any]] = [
    {
        "name": "Black Division keycard",
        "spawn_rate": "Weapon box on ATM (Seaport Building)",
        "icon_url": "/cache/keys/terminal_black_division_keycard.png",
        "desc_en": "Looted inside the weapon box perched on the ATM inside the Seaport Terminal (MS) building.",
        "desc_es": "Dentro de la caja de armas sobre el cajero ATM del edificio Seaport Terminal (MS).",
        "images": [
            "/cache/story_chapters/gallery/Black_Division_keycard_Spawn_0e735426.jpg",
            "/cache/story_chapters/gallery/Black_Division_keycard_Lock_6a01a3af.jpg",
        ],
    },
    {
        "name": "SZ-1 explosive charge (Terminal)",
        "spawn_rate": "7 spawns near Metal Gate",
        "icon_url": "/cache/story_chapters/gallery/Terminalexplosivespawn1close_caa9ddb5.jpg",
        "desc_en": "Terminal-specific breach charge required for the fuel depot metal gate.",
        "desc_es": "Carga explosiva exclusiva de Terminal necesaria para abrir la compuerta del depósito.",
        "images": [
            "/cache/story_chapters/gallery/TerminalExplosiveSpawnsMap_074d253c.jpg",
            "/cache/story_chapters/gallery/Terminalexplosivegate_b21181c7.jpg",
        ],
    },
    {
        "name": "Pier door key",
        "spawn_rate": "Guaranteed Safe Spawn",
        "icon_url": "/cache/keys/factory_terragroup_storage_room_keycard.png",
        "desc_en": "Found inside the safe in the Pier Control building; unlocks the door leading to the southern pier.",
        "desc_es": "Dentro de la caja fuerte de la sala de control; abre la puerta hacia el muelle sur.",
        "images": [
            "/cache/story_chapters/gallery/TerminalPierDoorKeyRooom_a3c7c1f3.jpg",
            "/cache/story_chapters/gallery/Pier_door_key_Spawn_01991cb4.jpg",
        ],
    },
    {
        "name": "Armory key",
        "spawn_rate": "100% spawn: dead RUAF soldier outside the armory",
        "icon_url": "/cache/keys/streets_of_tarkov_terragroup_security_armory_key.png",
        "desc_en": "Always found on the dead RUAF soldier just outside the armory (plus 3 backup spawns).",
        "desc_es": "Spawn 100% asegurado en el soldado RUAF abatido frente a la armería (+ 3 respaldos).",
        "images": [
            "/cache/story_chapters/gallery/Armory_key_Spawn_Map_ecb5d6a9.jpg",
            "/cache/story_chapters/gallery/Armory_key_Spawn_1_e0259375.jpg",
        ],
    },
]

TERMINAL_WALKTHROUGH_STAGES: List[Dict[str, Any]] = [
    {
        "num": "01",
        "anchor": "term-sec-01",
        "location_tag": "Hideout",
        "savior_only": False,
        "title_en": "Prepare for Terminal",
        "title_es": "Preparación para Terminal",
        "summary_en": "Pack ONLY your ending's entry keycard/letter, Toolset, and Surv12 kit. Do not bring the Icebreaker SZ-1 explosive.",
        "summary_es": "Equipá únicamente la tarjeta/carta correspondiente a tu final, un Toolset y tu kit quirúrgico Surv12. No lleves el explosivo de Icebreaker.",
        "bullets_en": [
            "Time entry for Shoreline port intercom: 21:00–06:00.",
            "Saviour path requires collecting Secure container Alpha-1 inside Terminal.",
        ],
        "bullets_es": [
            "Horario del intercomunicador portuario en Shoreline: 21:00–06:00.",
            "La ruta Saviour exige recuperar el contenedor seguro Alpha-1 dentro de Terminal.",
        ],
        "callout": {
            "tone": "warn",
            "title_en": "Saviour-only entry requirement",
            "title_es": "Requisito exclusivo de la ruta Saviour",
            "body_en": "Only Saviour players pick up Alpha-1 in Stage 05. All other endings skip the container.",
            "body_es": "Solo los jugadores en ruta Saviour recogen Alpha-1 en la Etapa 05; los demás finales lo omiten.",
        },
        "maps": [],
        "screenshots": [],
    },
    {
        "num": "02",
        "anchor": "term-sec-02",
        "location_tag": "Shoreline",
        "savior_only": False,
        "title_en": "Enter from Shoreline",
        "title_es": "Entrar desde Shoreline",
        "summary_en": "Head to the Shoreline harbor watchtower between 21:00 and 06:00, use the intercom (swipe RFID or press call for Survivor), then run down the road behind the blockade to the transit zone.",
        "summary_es": "Andá a la torre de vigilancia portuaria de Shoreline entre 21:00 y 06:00, usá el intercomunicador y seguí el camino tras el bloqueo hasta la zona de tránsito.",
        "bullets_en": [
            "Cross behind the concrete blockade and switch left onto the inner port road.",
            "Hold inside the highlighted transit gate zone until loading Terminal.",
        ],
        "bullets_es": [
            "Pasá detrás del bloqueo de hormigón y tomá el desvío izquierdo.",
            "Esperá dentro de la zona de tránsito hasta entrar a Terminal.",
        ],
        "maps": [
            {"file": "Tour_Shoreline_Map_fa09caa2.jpg", "caption_en": "Location of the port watchtower intercom on Shoreline", "caption_es": "Ubicación de la torre de vigilancia en Shoreline"},
        ],
        "screenshots": [
            {"file": "Tour_Shoreline_Tower_c5b0e04b.jpg", "caption_en": "Watchtower housing the intercom", "caption_es": "Torre de vigilancia con el intercomunicador"},
            {"file": "Tour_Shoreline_Intercom_ada288d8.jpg", "caption_en": "Intercom reader / Survivor call button", "caption_es": "Intercomunicador RFID / botón Survivor"},
            {"file": "Path_to_terminal_transit_1_dda9ba45.jpg", "caption_en": "Step 1: Get behind the blockade", "caption_es": "Paso 1: Pasar detrás del bloqueo"},
            {"file": "Path_to_terminal_transit_2_0c4ab09d.jpg", "caption_en": "Step 2: Switch to the left road", "caption_es": "Paso 2: Tomar el camino izquierdo"},
            {"file": "Path_to_terminal_transit_3_6e7ed32e.jpg", "caption_en": "Step 3: Terminal transit gate zone", "caption_es": "Paso 3: Zona de tránsito a Terminal"},
        ],
    },
    {
        "num": "03",
        "anchor": "term-sec-03",
        "location_tag": "Terminal",
        "savior_only": False,
        "title_en": "Pass security and recover initial supplies",
        "title_es": "Control de seguridad y equipo inicial",
        "summary_en": "After passing the security check, your main loadout is confiscated into the Armory. Scavenge a fallback firearm and meds in the reception building to fight the first RUAF soldiers.",
        "summary_es": "Al pasar el control de seguridad tu equipo queda confiscado en la Armería. Recogé un arma y curación básica en recepción para neutralizar a los primeros soldados RUAF.",
        "bullets_en": [
            "Avoid wide peeks before grabbing armor/rifle inside the entry wing.",
        ],
        "bullets_es": [
            "Evitá asomarte sin cobertura hasta recoger arma básica en el ala de entrada.",
        ],
        "maps": [],
        "screenshots": [],
    },
    {
        "num": "04",
        "anchor": "term-sec-04",
        "location_tag": "Terminal",
        "savior_only": False,
        "title_en": "Find the armory key and recover gear",
        "title_es": "Llave de armería y recuperar tu equipo",
        "summary_en": "Grab the Armory key from the dead RUAF soldier outside the armory (100% spawn) or check backup spawns, unlock the door, and loot your confiscated kit from a random locker inside.",
        "summary_es": "Tomá la llave de Armería del soldado RUAF abatido frente al edificio (spawn 100%) o de los spawns de respaldo, abrí la puerta y recuperá tu equipo en el locker correspondiente.",
        "bullets_en": [
            "Equipment sits inside a random green security locker within the Armory room.",
            "Equip plates, helmet, rig and reload immediately.",
        ],
        "bullets_es": [
            "Tu equipamiento aparece en un locker aleatorio dentro de la Armería.",
            "Revisá cargadores y placas balísticas antes de salir.",
        ],
        "callout": {
            "tone": "gold",
            "title_en": "100% guaranteed spawn",
            "title_es": "Spawn 100% garantizado",
            "body_en": "Always check the dead RUAF soldier outside the armory building first for the Armory key.",
            "body_es": "Revisá siempre primero el cuerpo del soldado RUAF frente a la armería para obtener la Armory key.",
        },
        "maps": [
            {"file": "Armory_key_Map_f6514d1f.jpg", "caption_en": "Armory building location marked on map", "caption_es": "Ubicación de la Armería en mapa"},
            {"file": "Armory_key_Spawn_Map_ecb5d6a9.jpg", "caption_en": "All 4 Armory key spawn locations marked on map", "caption_es": "Los 4 spawns de la llave de Armería"},
        ],
        "screenshots": [
            {"file": "Armory_key_Spawn_1_e0259375.jpg", "caption_en": "100% Spawn: Dead RUAF soldier outside the armory", "caption_es": "Spawn 100%: Soldado RUAF fuera de la armería"},
            {"file": "Armory_key_Spawn_2_b3762c53.jpg", "caption_en": "Armory key backup spawn on table inside building", "caption_es": "Spawn respaldo sobre mesa interior"},
            {"file": "Armory_key_Spawn_3_7dba8ca9.jpg", "caption_en": "Armory key backup in left hand of dead RUAF", "caption_es": "Spawn en mano izquierda de soldado RUAF"},
            {"file": "Armory_key_Spawn_4_ca5fd1e9.jpg", "caption_en": "Armory key right outside spawn building", "caption_es": "Spawn junto al edificio inicial"},
            {"file": "Armory_Equipment_locker_e0673f11.jpg", "caption_en": "Confiscated equipment locker inside Armory", "caption_es": "Locker con tu equipo confiscado"},
        ],
    },
    {
        "num": "05",
        "anchor": "term-sec-05",
        "location_tag": "Terminal · Saviour only",
        "savior_only": True,
        "title_en": "Recover Alpha-1 inside Terminal",
        "title_es": "Recuperar Alpha-1 en Terminal",
        "summary_en": "Required ONLY for the Saviour ending: pick up Secure container Alpha-1 sitting on the desk under the window inside the Armory room before leaving.",
        "summary_es": "Obligatorio SOLO en la ruta Saviour: recogé el contenedor seguro Alpha-1 sobre el escritorio debajo de la ventana dentro de la Armería antes de irte.",
        "bullets_en": [
            "Do not leave the Armory without Alpha-1 if unlocking the Saviour ending.",
        ],
        "bullets_es": [
            "No salgas de la Armería sin Alpha-1 si vas por el final Saviour.",
        ],
        "callout": {
            "tone": "warn",
            "title_en": "Required for Saviour only",
            "title_es": "Obligatorio únicamente para Saviour",
            "body_en": "Missing Alpha-1 voids the Saviour ending even if you escape on the Zubr Boat.",
            "body_es": "Omitir Alpha-1 invalida el final Saviour aunque logres extraer en el barco.",
        },
        "maps": [],
        "screenshots": [
            {"file": "Secure_container_Alpha-1_Spawn_3d413ff7.jpg", "caption_en": "Secure container Alpha-1 on the desk under the window inside Armory", "caption_es": "Contenedor Alpha-1 en el escritorio bajo la ventana en Armería"},
        ],
    },
    {
        "num": "06",
        "anchor": "term-sec-06",
        "location_tag": "Terminal",
        "savior_only": False,
        "title_en": "Retrieve the Black Division pass",
        "title_es": "Conseguir la tarjeta Black Division",
        "summary_en": "Push to the Seaport Terminal (MS) building, enter the main lobby, and loot the Black Division keycard inside the weapon box sitting on the ATM.",
        "summary_es": "Avanzá al edificio Seaport Terminal (MS) y tomá la tarjeta de Black Division dentro de la caja de armas ubicada sobre el cajero ATM.",
        "bullets_en": [
            "Watch elevated walkways around the MS building atrium.",
        ],
        "bullets_es": [
            "Cuidá las pasarelas superiores del hall del edificio MS.",
        ],
        "maps": [
            {"file": "Seaport_terminal_building_Map_1ad7eeb7.jpg", "caption_en": "Seaport Terminal (MS) building marked on map", "caption_es": "Edificio Seaport Terminal (MS) en mapa"},
        ],
        "screenshots": [
            {"file": "Seaport_terminal_building_outer_91ad933a.jpg", "caption_en": "Exterior of Seaport Terminal (MS)", "caption_es": "Exterior del edificio Seaport Terminal (MS)"},
            {"file": "Seaport_terminal_building_interior_344f64b4.jpg", "caption_en": "Interior hall leading to weapon box", "caption_es": "Interior hacia la caja de armas"},
            {"file": "Black_Division_keycard_Spawn_0e735426.jpg", "caption_en": "Black Division keycard inside weapon box on ATM", "caption_es": "Tarjeta en la caja de armas sobre el ATM"},
        ],
    },
    {
        "num": "07",
        "anchor": "term-sec-07",
        "location_tag": "Terminal",
        "savior_only": False,
        "title_en": "Open the administration passage",
        "title_es": "Abrir paso de administración",
        "summary_en": "Move to the Terminal Administration building and swipe the Black Division keycard on the locked security door to reach the inner loading sector.",
        "summary_es": "Dirigite al edificio de Administración y pasá la tarjeta Black Division en la puerta sellada para acceder al sector de carga.",
        "bullets_en": [
            "Expect Black Division riflemen holding tight corners past the swipe door.",
        ],
        "bullets_es": [
            "Esperá operadores de Black Division defendiendo el sector tras abrir.",
        ],
        "maps": [
            {"file": "Black_Division_keycard_Lock_Map_3ecbe480.jpg", "caption_en": "Administration lock location marked on map", "caption_es": "Puerta Black Division marcada en mapa"},
        ],
        "screenshots": [
            {"file": "Terminal_administration_building_af4a8d32.jpg", "caption_en": "Terminal administration building", "caption_es": "Edificio de administración de Terminal"},
            {"file": "Black_Division_keycard_Lock_6a01a3af.jpg", "caption_en": "Keycard reader security door", "caption_es": "Puerta con lector de tarjeta Black Division"},
        ],
    },
    {
        "num": "08",
        "anchor": "term-sec-08",
        "location_tag": "Terminal",
        "savior_only": False,
        "title_en": "Open the fuel depot gate",
        "title_es": "Abrir compuerta del depósito de combustible",
        "summary_en": "Find Terminal's SZ-1 explosive charge at one of the 7 depot spawns, plant it on the chained metal gate leading into the fuel depot, and clear the blast.",
        "summary_es": "Recogé la carga explosiva SZ-1 de Terminal en cualquiera de los 7 spawns, plantala en la compuerta metálica del depósito y aléjate antes de la detonación.",
        "bullets_en": [
            "Detonation alerts nearby squads along the fuel tanks.",
        ],
        "bullets_es": [
            "La explosión alerta a las patrullas cercanas a los tanques.",
        ],
        "maps": [
            {"file": "Terminal_Metal_Gate_Map_3f1495fb.jpg", "caption_en": "Fuel depot metal gate marked on map", "caption_es": "Compuerta metálica marcada en mapa"},
            {"file": "TerminalExplosiveSpawnsMap_074d253c.jpg", "caption_en": "All 7 SZ-1 Terminal explosive spawn locations", "caption_es": "Los 7 spawns del explosivo SZ-1 en mapa"},
        ],
        "screenshots": [
            {"file": "Terminalexplosivegate_b21181c7.jpg", "caption_en": "Sealed metal gate into the fuel depot", "caption_es": "Compuerta metálica del depósito"},
            {"file": "Terminalexplosivespawn6close_a5a99d9e.jpg", "caption_en": "Spawn No. 1: Explosive in open crate", "caption_es": "Spawn N°1: En caja abierta"},
            {"file": "Terminalexplosivespawn3close_c687cfd3.jpg", "caption_en": "Spawn No. 2: On desk inside tent", "caption_es": "Spawn N°2: Escritorio en carpa"},
            {"file": "Terminalexplosivespawn5close_7fdf862a.jpg", "caption_en": "Spawn No. 3: On barrels", "caption_es": "Spawn N°3: Sobre barriles"},
            {"file": "Terminalexplosivespawn7close_5de2b8ba.jpg", "caption_en": "Spawn No. 4: On a table", "caption_es": "Spawn N°4: Sobre mesa"},
            {"file": "Terminalexplosivespawn2close_7f64b6a6.jpg", "caption_en": "Spawn No. 5: On wooden crates", "caption_es": "Spawn N°5: Sobre cajas"},
            {"file": "Terminalexplosivespawn4close_156bca64.jpg", "caption_en": "Spawn No. 6: Desk under canopy", "caption_es": "Spawn N°6: Bajo toldo"},
            {"file": "Terminalexplosivespawn1close_caa9ddb5.jpg", "caption_en": "Spawn No. 7: Corner of trailer", "caption_es": "Spawn N°7: Esquina de tráiler"},
        ],
    },
    {
        "num": "09",
        "anchor": "term-sec-09",
        "location_tag": "Terminal",
        "savior_only": False,
        "title_en": "Restore pump station power",
        "title_es": "Restablecer energía de estación de bombeo",
        "summary_en": "Repair electrical panels using your Toolset (or loot backup Toolsets past the metal gate), enter the Pumping Station, and press the drain button.",
        "summary_es": "Repará los tableros eléctricos con el Toolset, ingresá a la Estación de Bombeo y presioná el botón de drenaje.",
        "bullets_en": [
            "Solo repairs 1 active electrical panel; groups split across panels 1–10.",
            "3 backup Toolsets spawn immediately after blowing the metal gate.",
        ],
        "bullets_es": [
            "Jugando Solo solo reparás 1 tablero activo; grupos reparten los 10.",
            "Hay 3 Toolsets de respaldo justo tras abrir la compuerta metálica.",
        ],
        "callout": {
            "tone": "gold",
            "title_en": "Pump repairs — solo vs groups",
            "title_es": "Reparación — Solo vs Escuadra",
            "body_en": "Solo players only repair 1 panel before the Pumping Station drain button activates.",
            "body_es": "En solitario basta reparar 1 único tablero antes de activar el botón de bombeo.",
        },
        "maps": [
            {"file": "TerminalElectricalPanelsMap_f21755f4.jpg", "caption_en": "All 10 electrical panels marked on map", "caption_es": "Los 10 tableros eléctricos en mapa"},
            {"file": "TerminalToolsetsMap_905641ba.jpg", "caption_en": "Backup Toolset spawns marked on map", "caption_es": "Spawns de respaldo de Toolset en mapa"},
            {"file": "TerminalPumpingStationMap_4156ba54.jpg", "caption_en": "Pumping station location on map", "caption_es": "Estación de Bombeo en mapa"},
        ],
        "screenshots": [
            {"file": "TerminalPumpingStation_cf9800d8.jpg", "caption_en": "Entrance door to Pumping Station", "caption_es": "Puerta de Estación de Bombeo"},
            {"file": "TerminalIMPumpingStationButton_fba8b20d.jpg", "caption_en": "Drain button inside Pumping Station", "caption_es": "Botón de drenaje en Estación de Bombeo"},
            {"file": "TerminalToolsetSpawn1_3b444c50.jpg", "caption_en": "Backup Toolset 1 near BRDM barricade", "caption_es": "Toolset 1 junto al BRDM"},
            {"file": "TerminalToolsetSpawn2_d9826df0.jpg", "caption_en": "Backup Toolset 2 at pillar base", "caption_es": "Toolset 2 en base del pilar"},
            {"file": "TerminalToolsetSpawn3_82b6b5a0.jpg", "caption_en": "Backup Toolset 3 on barrels", "caption_es": "Toolset 3 sobre barriles"},
        ],
        "extra_gallery": [
            {"file": "TerminalPanelNo1_dfd6ee33.jpg", "caption_en": "Panel No. 1 (near collapsed crane)", "caption_es": "Tablero N°1"},
            {"file": "TerminalPanelNo2_68370a0a.jpg", "caption_en": "Panel No. 2 (tower east of armory)", "caption_es": "Tablero N°2"},
            {"file": "TerminalPanelNo3_5be3f8a5.jpg", "caption_en": "Panel No. 3 (alleyway east)", "caption_es": "Tablero N°3"},
            {"file": "TerminalPanelNo4_d4e70417.jpg", "caption_en": "Panel No. 4 (two metal towers)", "caption_es": "Tablero N°4"},
            {"file": "TerminalPanelNo5_c3f85c5a.jpg", "caption_en": "Panel No. 5 (admin D3 tower)", "caption_es": "Tablero N°5"},
            {"file": "TerminalPanelNo6_f8f618c0.jpg", "caption_en": "Panel No. 6 (past Black Division gate)", "caption_es": "Tablero N°6"},
            {"file": "TerminalPanelNo7_0b1eb7fb.jpg", "caption_en": "Panel No. 7 (past Black Division gate)", "caption_es": "Tablero N°7"},
            {"file": "TerminalPanelNo8_54d67126.jpg", "caption_en": "Panel No. 8 (past metal gate tower)", "caption_es": "Tablero N°8"},
            {"file": "TerminalPanelNo9_6427c979.jpg", "caption_en": "Panel No. 9 (building corner past gate)", "caption_es": "Tablero N°9"},
            {"file": "TerminalPanelNo10_7b658858.jpg", "caption_en": "Panel No. 10 (outside pumping station)", "caption_es": "Tablero N°10"},
        ],
    },
    {
        "num": "10",
        "anchor": "term-sec-10",
        "location_tag": "Terminal",
        "savior_only": False,
        "title_en": "Collect the pier key and choose a route",
        "title_es": "Recoger llave del muelle y elegir ruta",
        "summary_en": "Enter the Pier Control office to open the safe for the Pier door key, pick your safest approach route on the pier path map, and unlock the Pier exit door.",
        "summary_es": "Entrá en la oficina de control para abrir la caja fuerte con la Pier door key, elegí una de las rutas hacia el muelle y abrí la puerta final del embarcadero.",
        "bullets_en": [
            "Open the safe inside the control room for the Pier door key.",
            "Choose left/right container routes avoiding crane and RUAF angles.",
        ],
        "bullets_es": [
            "Abrí la caja fuerte de la sala de control para conseguir la Pier door key.",
            "Elegí la ruta de avance hacia la puerta del muelle evitando ángulos expuestos.",
        ],
        "maps": [
            {"file": "Terminal_Pier_Building_Map_bb0165dd.jpg", "caption_en": "Pier door and building location on map", "caption_es": "Ubicación de la puerta y edificio del muelle"},
            {"file": "TheTicketTerminalReachingPierPathMap_8a8cd4db.jpg", "caption_en": "Possible routes to reach the Pier door", "caption_es": "Rutas posibles para llegar al muelle"},
        ],
        "screenshots": [
            {"file": "TerminalPierDoorKeyRooom_a3c7c1f3.jpg", "caption_en": "Room containing the safe with Pier door key", "caption_es": "Sala donde se encuentra la caja fuerte"},
            {"file": "Pier_door_key_Spawn_01991cb4.jpg", "caption_en": "The safe holding Pier door key", "caption_es": "Caja fuerte con la Pier door key"},
            {"file": "Pier_door_key_door_818ff94a.jpg", "caption_en": "Locked Pier door leading out to the Zubr Boat", "caption_es": "Puerta del muelle hacia el Zubr Boat"},
        ],
    },
    {
        "num": "11",
        "anchor": "term-sec-11",
        "location_tag": "Terminal",
        "savior_only": False,
        "title_en": "Escape on the Zubr Boat",
        "title_es": "Escapar en el barco Zubr",
        "summary_en": "Sprint onto the Southern Pier and board the docked Zubr hovercraft. Verify your squad's seat count and ensure Saviour players carry Alpha-1.",
        "summary_es": "Avanzá por el Muelle Sur y subí al aerodeslizador Zubr. Verificá los asientos según tu grupo y que los jugadores Saviour lleven Alpha-1 encima.",
        "bullets_en": [
            "Squadmates on the boat wait out the departure window together.",
        ],
        "bullets_es": [
            "Los integrantes del grupo deben embarcar juntos en el Zubr.",
        ],
        "callout": {
            "tone": "warn",
            "title_en": "Before extracting",
            "title_es": "Antes de extraer",
            "body_en": "Confirm Alpha-1 is in your inventory if completing Saviour, and check seats if running 4–5 PMCs.",
            "body_es": "Verificá llevar Alpha-1 si hacés el final Saviour y revisá la tabla de asientos si van 4–5 PMC.",
        },
        "maps": [],
        "screenshots": [
            {"file": "Zubr_Boat_64004143.jpg", "caption_en": "The Zubr Boat extraction craft at the pier", "caption_es": "Barco de extracción Zubr en el muelle"},
        ],
    },
    {
        "num": "12",
        "anchor": "term-sec-12",
        "location_tag": "Post-raid",
        "savior_only": False,
        "title_en": "Confirm your ending",
        "title_es": "Confirmar tu final",
        "summary_en": "Extracting awards the matching Story Ending Achievement (Savior, Survivor, Debtor or Fallen). Your character returns cleanly afterward; mark it achieved above to sync Main Story.",
        "summary_es": "Extraer otorga el logro del final elegido (Savior, Survivor, Debtor o Fallen). Marcalo como completado arriba para actualizar tu progreso en Main Story.",
        "bullets_en": [
            "Tracked per mode (PvP / PvE / Seasonal) and reflected in Main Story -> Endings achieved.",
        ],
        "bullets_es": [
            "Se guarda por perfil (PvP / PvE / Seasonal) y sincroniza en Historia Principal.",
        ],
        "maps": [
            {"file": "The_Ticket_Flowchart_by_Callsign_Smokey_d6737b7e.jpg", "caption_en": "Complete The Ticket / Terminal Story Flowchart", "caption_es": "Diagrama completo de rutas de The Ticket"},
        ],
        "screenshots": [
            {"file": "RFID_Keycard_Encryption_Device_-_The_Ticket_b811d01f.jpg", "caption_en": "RFID Encryption completion milestone", "caption_es": "Hito de encriptación RFID de The Ticket"},
        ],
    },
]
