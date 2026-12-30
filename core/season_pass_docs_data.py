"""
TarkovScope - Datos Puros de Docs del Pase de Temporada (Season 1: Kord Breach)
Catálogo de los 8 tipos oficiales de documentación TerraGroup + Classified Documents,
límites diarios (Seasonal / PvP / PvE), matriz de mapas y rutas/llaves de farmeo
inspirado en kordmap.wiki y tarkovdocsmap.com.
Módulo 100% puro (sin dependencias de UI).
"""
from typing import Any, Dict, List


SEASON_PASS_META: Dict[str, Any] = {
    "season_name": "Season 1 — Kord Breach",
    "total_required_docs": 501,
    "exchange_rule_es": "Podés intercambiar cualquier combinación de 5 documentos por 1 documento a elección, o usar Classified Documents como comodín.",
    "exchange_rule_en": "You can trade any 5 documents for 1 document of your choice, or use Classified Documents as a wildcard.",
    "personal_loot_note_es": "Los documentos del Pase son loot personal instanciado: otros jugadores NO pueden robártelos ni lootearlos de tu cuerpo.",
    "personal_loot_note_en": "Battle Pass documents are personal instanced loot: other players cannot snatch them or loot them from your body.",
    "daily_limits": {
        "seasonal": {"label": "Seasonal", "limit": 40, "color": "#10b981"},
        "pvp": {"label": "PvP", "limit": 25, "color": "#38bdf8"},
        "pve": {"label": "PvE", "limit": 15, "color": "#f59e0b"},
    },
    "external_links": [
        {"label": "kordmap.wiki (Mapa Interactivo)", "url": "https://kordmap.wiki/"},
        {"label": "tarkovdocsmap.com (Spawns con Capturas)", "url": "https://tarkovdocsmap.com/"},
    ],
}


SEASON_PASS_DOC_TYPES: List[Dict[str, Any]] = [
    {
        "id": "blueprints_technical",
        "name": "Blueprints & Technical Documentation",
        "name_es": "Planos y Documentación Técnica",
        "color": "#38bdf8",
        "maps": ["Interchange", "Factory", "The Labyrinth"],
        "target_hint": 63,
        "hotspots_es": "Interchange (oficinas de OLI, IDEA, Power Station, salas de servidores) · Factory (Oficina 3F y pasarelas técnicas) · The Labyrinth.",
        "keys_hint": "Emercom Medical, KIBA, Factory Emergency Exit, Power Station",
    },
    {
        "id": "financial_docs",
        "name": "Financial Documents",
        "name_es": "Documentos Financieros",
        "color": "#f59e0b",
        "maps": ["Customs", "Streets of Tarkov", "Interchange"],
        "target_hint": 63,
        "hotspots_es": "Customs (Big Red / Tarcone Director's Office, Dorms 2F/3F cajas fuertes) · Streets (Tarbank, Beluga, Chekannaya, oficinas) · Interchange (cajas y oficinas administrativas).",
        "keys_hint": "Tarcone Director's Office, Dorm 114/105/110, Tarbank, Chekannaya 15",
    },
    {
        "id": "medical_docs",
        "name": "Medical Documents",
        "name_es": "Documentos Médicos",
        "color": "#10b981",
        "maps": ["The Lab", "Ground Zero", "The Labyrinth", "Icebreaker"],
        "target_hint": 63,
        "hotspots_es": "The Lab (Blue/Black Keycard, Quarantine, Medical Block) · Ground Zero (Emercom tent, TerraGroup Science Office) · The Labyrinth · Icebreaker.",
        "keys_hint": "Lab Black/Blue Keycard, TerraGroup Scientist Key",
    },
    {
        "id": "pmc_personnel",
        "name": "PMC Personnel Files",
        "name_es": "Expedientes de Personal PMC",
        "color": "#ef4444",
        "maps": ["Reserve", "Lighthouse", "Icebreaker"],
        "target_hint": 63,
        "hotspots_es": "Reserve (Búnker D-2, Black/White Pawn barracas, King Building) · Lighthouse (Water Treatment Plant edificios 1-3, Chalets) · Icebreaker.",
        "keys_hint": "RB-KPRL, RB-OB, RB-AM, Operating Room, Rogue Usec Stash",
    },
    {
        "id": "user_docs",
        "name": "User Documentation",
        "name_es": "Documentación de Usuario",
        "color": "#a855f7",
        "maps": ["Ground Zero", "Streets of Tarkov", "The Lab"],
        "target_hint": 63,
        "hotspots_es": "Ground Zero (Oficinas Empire, Capital Insight, Nakatani) · Streets (Concordia, Pinewood, LexOs, Post Office) · The Lab (Server Room, Manager's Office).",
        "keys_hint": "TerraGroup Science, Concordia 64/8, Lab Manager's Office",
    },
    {
        "id": "test_docs",
        "name": "Test Documentation",
        "name_es": "Documentación de Pruebas",
        "color": "#ec4899",
        "maps": ["Shoreline", "Woods", "Icebreaker"],
        "target_hint": 62,
        "hotspots_es": "Shoreline (Health Resort Admin, East/West Wings, Weather Station) · Woods (USEC Camp, Sawmill cabañas, Bunker) · Icebreaker.",
        "keys_hint": "West 301/216, East 226/306, Admin Office, Shturman Stash",
    },
    {
        "id": "technical_docs",
        "name": "Technical Documentation",
        "name_es": "Documentación Técnica",
        "color": "#06b6d4",
        "maps": ["Shoreline", "Woods", "Lighthouse"],
        "target_hint": 62,
        "hotspots_es": "Shoreline (Pier, Weather Station, Power Station, Resort) · Woods (Sawmill, Emercom Medical Camp, Old Sawmill) · Lighthouse (Water Treatment, Radar).",
        "keys_hint": "Cottage Back Door, Radar Station, Water Treatment Offices",
    },
    {
        "id": "project_docs",
        "name": "Project Documentation",
        "name_es": "Documentación de Proyecto",
        "color": "#d4b886",
        "maps": ["Factory", "Reserve", "Customs"],
        "target_hint": 62,
        "hotspots_es": "Factory (Oficina 3F, salas técnicas, subterráneo) · Reserve (Dome / Queen, White/Black Bishop, Command Bunker) · Customs (Stronghold, Dorms, Warehouse 4).",
        "keys_hint": "Factory Exit, RB-ST, RB-KSM, Dorm 206/303/314",
    },
    {
        "id": "classified_docs",
        "name": "Classified Documents (Wildcard)",
        "name_es": "Documentos Clasificados (Comodín)",
        "color": "#fbbf24",
        "maps": ["Expansion Hub / Intercambio 5→1"],
        "target_hint": 0,
        "hotspots_es": "Sustituyen cualquier tipo de documento requerido en el Pase. Se obtienen en el Expansion Hub o intercambiando 5 documentos sobrantes por 1 a elección.",
        "keys_hint": "Sin llave — Comodín universal del Pase",
    },
]


SEASON_PASS_MAP_SUMMARY: List[Dict[str, Any]] = [
    {"map": "Customs", "doc_ids": ["financial_docs", "project_docs"], "route_tip_es": "Ruta rápida: Big Red (Tarcone) → Dorms (cajas fuertes y escritorios) → Stronghold → Extract ZB-1011 / Smuggler's."},
    {"map": "Interchange", "doc_ids": ["blueprints_technical", "financial_docs"], "route_tip_es": "Ruta rápida: Power Station → Oficinas de IDEA → Oficinas administrativas centrales → Oficinas de OLI → Emercom/Railway."},
    {"map": "Factory", "doc_ids": ["blueprints_technical", "project_docs"], "route_tip_es": "Ruta ultra rápida (5 min): Oficina 3F (cajones, escritorio y estantes) → pasarelas técnicas → Gate 3."},
    {"map": "Streets of Tarkov", "doc_ids": ["financial_docs", "user_docs"], "route_tip_es": "Alta densidad: Tarbank → Post Office → Concordia → Beluga → Chekannaya."},
    {"map": "Ground Zero", "doc_ids": ["medical_docs", "user_docs"], "route_tip_es": "Excelente para farmear seguro: Nakatani → Capital Insight → TerraGroup Building (oficina científica) → Emercom."},
    {"map": "Shoreline", "doc_ids": ["test_docs", "technical_docs"], "route_tip_es": "Weather Station → Health Resort (Admin + East/West Wings) → Power Station → Path to Lighthouse."},
    {"map": "Woods", "doc_ids": ["test_docs", "technical_docs"], "route_tip_es": "USEC Camp → Bunker → Sawmill (cabañas 1-3 y galpón gris) → Emercom Camp → Outskirts."},
    {"map": "Reserve", "doc_ids": ["pmc_personnel", "project_docs"], "route_tip_es": "Dome (Queen) → Black/White Bishop → Command Bunker D-2 → Pawn buildings."},
    {"map": "Lighthouse", "doc_ids": ["pmc_personnel", "technical_docs"], "route_tip_es": "Chalets (Superior e Inferior) → Water Treatment Plant (Edificios 1, 2 y 3) → Northern Checkpoint."},
    {"map": "The Lab", "doc_ids": ["medical_docs", "user_docs"], "route_tip_es": "Manager's Office → Server Room → Black/Blue Keycard rooms → Medical Block."},
    {"map": "The Labyrinth", "doc_ids": ["blueprints_technical", "medical_docs"], "route_tip_es": "Salas de observación y puestos médicos centrales del Laberinto."},
    {"map": "Icebreaker", "doc_ids": ["medical_docs", "pmc_personnel", "test_docs"], "route_tip_es": "3 tipos en un mismo mapa: Enfermería, puente de mando y laboratorios de pruebas."},
]


# =====================================================================
# SEASON 2 — UNTAR CONTROL (ESCAPE FROM TARKOV PATCH 1.4.0.0)
# =====================================================================
SEASON_2_UNTAR_DATA: Dict[str, Any] = {
    "season_name": "Season 2 — UNTAR Control",
    "patch_version": "1.4.0.1",
    "release_date": "2026-12-26",
    "squad_limit": 4,
    "overview_es": (
        "El contingente de la ONU (UNTAR) toma el control de la región de Norvinsk para preparar "
        "una evacuación civil a gran escala. Nuevas reglas de enfrentamiento, 6 modificadores globales, "
        "23 modificadores personales nuevos, Battle Pass gratuito de 11 páginas y el navegador GPS ExfilTrack."
    ),
    "overview_en": (
        "The UNTAR contingent enforces strict rules across the Norvinsk region ahead of a large-scale "
        "civilian evacuation. New engagement rules, 6 global modifiers, 23 new personal modifiers, "
        "an 11-page free Battle Pass, and the ExfilTrack portable GPS navigator."
    ),
    "global_modifiers": [
        {
            "id": "untar_control",
            "title": "UNTAR Control",
            "color": "#38bdf8",
            "desc_es": (
                "Soldados de paz UNTAR patrullan los mapas, controlan zonas selladas, alijos y airdrops. "
                "Hostiles contra Scavs, bosses y PMCs que violen sus reglas. Equipá la UNTAR Radio para "
                "el sistema de investigación de bajas y evitar quedar marcado automáticamente."
            ),
            "desc_en": (
                "UNTAR peacekeepers patrol maps, guard sealed zones, caches and airdrops. Hostile to Scavs, "
                "bosses and rule-breaking PMCs. Equip the UNTAR Radio so kills are investigated instead of auto-flagging you."
            ),
        },
        {
            "id": "tough_times",
            "title": "Tough Times",
            "color": "#f59e0b",
            "desc_es": (
                "Acceso restringido dinámicamente a extracciones y enfriamiento (cooldown) muy aumentado "
                "para Player Scavs al inicio de la temporada."
            ),
            "desc_en": (
                "Dynamically restricted extraction access and heavily increased Player Scav cooldowns at season start."
            ),
        },
        {
            "id": "supply_shortage",
            "title": "Supply Shortage",
            "color": "#ef4444",
            "desc_es": (
                "Escasez de suministros médicos, provisiones, mochilas grandes y explosivos en la mayoría "
                "de traders estándar; Peacekeeper concentra gran parte del stock disponible."
            ),
            "desc_en": (
                "Medical items, provisions, large backpacks and explosives are scarce and removed from most "
                "standard traders, with Peacekeeper holding key stock."
            ),
        },
        {
            "id": "peace_market",
            "title": "Peace Market",
            "color": "#10b981",
            "desc_es": (
                "El Flea Market permanece bloqueado hasta completar la tarea global de Peacekeeper. "
                "Una vez abierto, todas las transacciones se realizan en Euros (€) con menos restricciones."
            ),
            "desc_en": (
                "Flea Market trading stays locked until completing Peacekeeper's global task. Once unlocked, "
                "all trades operate in Euros (€) with fewer listing restrictions."
            ),
        },
        {
            "id": "no_insurance",
            "title": "No Insurance",
            "color": "#a855f7",
            "desc_es": (
                "El seguro estándar de comerciantes está desactivado en toda la temporada, "
                "salvo mediante el modificador personal de seguro de Peacekeeper."
            ),
            "desc_en": (
                "Standard trader insurance is disabled across the season, except via Peacekeeper's personal modifier."
            ),
        },
        {
            "id": "smart_pmcs",
            "title": "Smart PMCs",
            "color": "#d7b981",
            "desc_es": (
                "La experiencia de habilidades (Skills) se gana un 25% más rápido de forma global, "
                "acumulable con otros modificadores personales de progreso."
            ),
            "desc_en": (
                "Skill experience gain is boosted by +25% globally, stacking with personal skill-leveling modifiers."
            ),
        },
    ],
    "personal_modifiers_summary": {
        "positive_total": 31,
        "negative_total": 25,
        "new_in_14": 23,
        "new_positive": 12,
        "new_negative": 11,
        "note_es": "Sistema balanceado por puntos con botón 'Randomize' y rebalanceo de modificadores heredados de Season 1 (Kord Breach).",
        "note_en": "Point-balanced modifier system with a 'Randomize' button and rebalanced Season 1 (Kord Breach) perks.",
    },
    "battle_pass": {
        "name": "UNTAR Control Battle Pass",
        "pages": 11,
        "rewards": 50,
        "shared_modes": ["PvP Season", "PvP Zone", "PvE Zone"],
        "archive_note_es": "Progreso gratuito compartido entre modos mediante entrega de documentos TerraGroup. Permite conmutar y archivar Season 1 (Kord Breach).",
        "archive_note_en": "Free progression shared across modes via TerraGroup document turn-ins. Allows switching back to archived Season 1 (Kord Breach).",
    },
    "gps_navigator": {
        "name": "Bushhell ExfilTrack Portable GPS Navigator",
        "trader": "Ragman LL1 (~125,100 ₽)",
        "slot": "Special Slot (no se pierde al morir)",
        "flea": False,
        "how_to_use_es": [
            "1. Recibís tu primer GPS gratis en la raid introductoria de temporada (reposiciones en Ragman LL1 por ~125.100 ₽; no se vende en Flea).",
            "2. Equipalo en uno de los Special Slots junto a los bolsillos: sobrevive a la muerte.",
            "3. En raid: clic derecho → Exits para ver extracciones disponibles y distancias.",
            "4. Doble toque en 'O' para activar la flecha direccional y contador de metros (extracts, BTR, quests).",
            "5. Atención: la señal puede sufrir interferencias (jamming) en ciertas zonas o mapas.",
        ],
        "how_to_use_en": [
            "1. First GPS is granted free in the intro raid (replacements sold by Ragman LL1 for ~125,100 ₽; banned on Flea).",
            "2. Equip it inside a Special Slot next to your pockets — it survives death.",
            "3. In raid: right-click → Exits to list available extracts and distances.",
            "4. Double-tap 'O' to show the directional arrow and meter distance counter (extracts, BTR, quests).",
            "5. Note: signal jamming disables readings in specific zones or maps.",
        ],
    },
    "patch_14_highlights": [
        {
            "kind": "HOTFIX",
            "es": "Hotfix 1.4.0.1.49629 (29 dic 2026): actos agresivos/granadas marcan temporalmente al PMC y su grupo como hostiles ante UNTAR; QRF solo ataca a hostiles o a <3 m; mayor cantidad y variedad de botín en End of the Line en todos los modos.",
            "en": "Hotfix 1.4.0.1.49629 (Dec 29, 2026): aggressive acts/grenades temporarily flag PMCs and their squad as hostile to UNTAR; QRF only attacks hostiles or within 3 m; increased loot amount and variety on End of the Line across all modes.",
        },
        {
            "kind": "MAP",
            "es": "Nuevo mapa subterráneo: End of the Line (NODE-3 bajo Peak Likhapallo, 40 min, 4–8 PMCs, Sin Seguro), con 2 tránsitos desde Woods y 5 quests post-Invitation (incl. 'Price of Scientific Discovery' → S I C C pouch).",
            "en": "New underground map: End of the Line (NODE-3 beneath Peak Likhapallo, 40 min, 4–8 PMCs, No Insurance), 2 Woods transits, and 5 post-Invitation quests (incl. 'Price of Scientific Discovery' → S I C C pouch).",
        },
        {
            "kind": "BOSS",
            "es": "Nuevo boss: Povodyr (990 HP, 120 cabeza, 5×3 bolsillos, 100% spawn en End of the Line) con Benelli M3, seguidores reales (665 HP) y hasta 5 seguidores fantasma.",
            "en": "New boss: Povodyr (990 HP, 120 head, 5×3 pockets, 100% spawn on End of the Line) with Benelli M3, real followers (665 HP) and up to 5 phantom hallucinations.",
        },
        {
            "kind": "WEAPONS",
            "es": "3 nuevas armas: GIAT FAMAS G2 (5.56x45, 1050 RPM), HK G3 SEF (7.62x51, 600 RPM) y HK 417A2 (7.62x51, 600 RPM, compatible con HK G28).",
            "en": "3 new weapons: GIAT FAMAS G2 (5.56x45, 1050 RPM), HK G3 SEF (7.62x51, 600 RPM) and HK 417A2 (7.62x51, 600 RPM, HK G28 cross-compatible).",
        },
        {
            "kind": "AMMO",
            "es": "Nueva munición 5.7x28mm SS201 FMJ (55 daño / 30 pen / 650 m/s) y rebalanceo general 5.7x28mm (SB193: 54 daño / 35 pen).",
            "en": "New 5.7x28mm SS201 FMJ round (55 dmg / 30 pen / 650 m/s) and broader 5.7x28mm rebalance (SB193: 54 dmg / 35 pen).",
        },
        {
            "kind": "QOL",
            "es": "Escuadras limitadas a un máximo de 4 jugadores (antes 5), multi-selección/movimiento simultáneo en el Stash y sway ADS desacoplado de FPS.",
            "en": "Maximum squad size capped at 4 players (down from 5), multi-item stash selection/moving, and framerate-decoupled ADS sway.",
        },
    ],
    "seasonal_quests": [
        # Cadena Principal Season 2: UNTAR Control (7)
        {"quest_id": 1614, "branch": "main", "title": "Reshaping the Market", "trader": "Peacekeeper", "map": "Cualquier Mapa", "exp": 0, "summary_es": "Entregá Expeditionary fuel tank (100%) + Metal fuel tank (100%). Desbloquea el Flea Market para toda la temporada y el logro Peace Market.", "summary_en": "Hand over Expeditionary + Metal fuel tank (100%). Unlocks Seasonal Flea Market and Peace Market achievement."},
        {"quest_id": 1615, "branch": "main", "title": "Peace Begins with Me", "trader": "Peacekeeper", "map": "Múltiples mapas", "exp": 8000, "summary_es": "Eliminá 5 Scavs sin atacar oficiales de UNTAR.", "summary_en": "Eliminate 5 Scavs without attacking UNTAR officers."},
        {"quest_id": 1616, "branch": "main", "title": "Lay the Cable", "trader": "Peacekeeper", "map": "Customs · Interchange", "exp": 13000, "summary_es": "Escondé Electronics/Energy Elements en 4 puestos UNTAR (2 Interchange, 2 Customs) sin atacarlos.", "summary_en": "Stash Electronics/Energy items at 4 UNTAR posts (Interchange & Customs) without attacking UNTAR."},
        {"quest_id": 1617, "branch": "main", "title": "Rerouting...", "trader": "Peacekeeper", "map": "Woods", "exp": 14000, "summary_es": "Recuperá los reportes de inteligencia de la unidad móvil UNTAR en Woods y eliminá 10 objetivos sin atacar UNTAR.", "summary_en": "Retrieve UNTAR mobile unit intelligence reports on Woods and eliminate 10 targets without attacking UNTAR."},
        {"quest_id": 1618, "branch": "main", "title": "Decapitate the Hydra", "trader": "Peacekeeper", "map": "Cualquier Mapa", "exp": 35000, "summary_es": "Eliminá 3 Bosses cualesquiera (sin contar a Santa Claus). Desbloquea AFAK y Surv12 en Peacekeeper LL1.", "summary_en": "Kill any 3 Bosses (excluding Santa Claus). Unlocks AFAK and Surv12 at Peacekeeper LL1."},
        {"quest_id": 1619, "branch": "main", "title": "In and Out (UNTAR Control)", "trader": "Peacekeeper", "map": "Reserve", "exp": 35000, "summary_es": "Escondé RB-PSP1/2 y RB-PSV1/2 en los depósitos de Reserve y extraé por Exit to Woods.", "summary_en": "Stash RB-PSP1/2 and RB-PSV1/2 keys at Reserve warehouses and extract via Exit to Woods."},
        {"quest_id": 1620, "branch": "main", "title": "Full Disclosure", "trader": "Peacekeeper", "map": "Cualquier Mapa", "exp": 35000, "summary_es": "Entregá 10× armas, armaduras, mochilas, rigs (no UNTAR) y máscaras FiR. Desbloquea GIAT FAMAS G2 en Peacekeeper LL3 y Propital en LL1.", "summary_en": "Hand over 10× Scav weapons, armor, backpacks, rigs (non-UNTAR) and face masks FiR. Unlocks FAMAS G2 at PK LL3 & Propital at LL1."},
        # Rama Winter Drops 2027 (7)
        {"quest_id": 1621, "branch": "winter_drops", "title": "Undesirable Elements", "trader": "Peacekeeper", "map": "Cualquier Mapa", "exp": 3000, "summary_es": "Eliminá 30 Scavs con armas calibre 5.56x45 (2× Twitch Case Rare).", "summary_en": "Eliminate 30 Scavs using 5.56x45 weapons (2× Rare Twitch Case)."},
        {"quest_id": 1622, "branch": "winter_drops", "title": "A Package for Good People", "trader": "Peacekeeper", "map": "Cualquier Mapa", "exp": 3000, "summary_es": "Armá y entregá un HK G36 (Hybrid 46, Walther MRS, RVG negro) + casco y chaleco UNTAR (3× Rare).", "summary_en": "Build & hand over an HK G36 + UNTAR helmet & armor (3× Rare Twitch Case)."},
        {"quest_id": 1623, "branch": "winter_drops", "title": "Supply Disruptions", "trader": "Prapor", "map": "Cualquier Mapa", "exp": 3000, "summary_es": "Entregá 5 paquetes de munición 5.45x39, 7.62x39 o 7.62x54R (2× Common).", "summary_en": "Hand over 5 ammo packs of 5.45x39, 7.62x39, or 7.62x54R (2× Common)."},
        {"quest_id": 1624, "branch": "winter_drops", "title": "Empty Shelves", "trader": "Therapist", "map": "Cualquier Mapa", "exp": 3000, "summary_es": "Entregá 10 ítems médicos Found in Raid (2× Common).", "summary_en": "Hand over 10 FiR medicine items (2× Common)."},
        {"quest_id": 1625, "branch": "winter_drops", "title": "Shortage (Winter Drops 2027)", "trader": "Ragman", "map": "Cualquier Mapa", "exp": 3000, "summary_es": "Entregá 7 mochilas Found in Raid (2× Common).", "summary_en": "Hand over 7 FiR backpacks (2× Common)."},
        {"quest_id": 1626, "branch": "winter_drops", "title": "Winter Stockpile", "trader": "Jaeger", "map": "Cualquier Mapa", "exp": 3000, "summary_es": "Entregá 5 comidas enlatadas Found in Raid (2× Common).", "summary_en": "Hand over 5 FiR canned food items (2× Common)."},
        {"quest_id": 1627, "branch": "winter_drops", "title": "Who's in Charge Here", "trader": "Peacekeeper", "map": "Streets of Tarkov", "exp": 10000, "summary_es": "Localizá y eliminá a Kaban en Streets of Tarkov (2× Twitch Case Epic).", "summary_en": "Locate and neutralize Kaban on Streets of Tarkov (2× Epic Twitch Case)."},
    ],
}
